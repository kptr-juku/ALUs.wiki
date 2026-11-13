#!/usr/bin/env python3
"""Run the production-like GPU chain for only geocoded wrapped coherence."""

from __future__ import annotations

from argparse import ArgumentParser, Namespace
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import time
from typing import Any, Callable

import isce3
from nisar.workflows import (
    bandpass_insar,
    crossmul,
    dense_offsets,
    geocode_insar,
    geo2rdr,
    prepare_insar_hdf5,
    rdr2geo,
    resample_slc_v2,
    rubbersheet,
)
from nisar.workflows.geocode_insar import InputProduct
from nisar.workflows.insar_runconfig import InsarRunConfig


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("runconfig")
    args = parser.parse_args()
    config_path = Path(args.runconfig).resolve()
    root = config_path.parent
    timing_path = root / "stage-timings.json"
    disk_path = root / "disk-usage.json"
    records: list[dict[str, Any]] = []
    disk_records: list[dict[str, Any]] = []

    cfg = InsarRunConfig(
        Namespace(
            run_config_path=str(config_path),
            log_file=True,
            restart=False,
        )
    ).cfg
    if not isce3.core.gpu_check.use_gpu(
        cfg["worker"]["gpu_enabled"], cfg["worker"]["gpu_id"]
    ):
        raise RuntimeError("GPU execution was requested but ISCE3 cannot use the GPU")

    scratch = Path(cfg["product_path_group"]["scratch_path"])
    gunw = Path(cfg["product_path_group"]["sas_output_file"])
    rifg = scratch / "RIFG.h5"
    scratch.mkdir(parents=True, exist_ok=True)
    gunw.parent.mkdir(parents=True, exist_ok=True)

    # Added by runconfig expansion but rejected as an input by this schema.
    cfg["processing"]["geocode"]["wrapped_datasets"].update(
        {
            "coherence_magnitude": True,
            "wrapped_interferogram": False,
            "mask": False,
            "valid_data_mask": False,
        }
    )

    def save() -> None:
        timing_path.write_text(json.dumps({"stages": records}, indent=2) + "\n")
        disk_path.write_text(json.dumps({"samples": disk_records}, indent=2) + "\n")

    def sample_disk(stage: str, event: str) -> None:
        usage = shutil.disk_usage(root)
        disk_records.append(
            {
                "stage": stage,
                "event": event,
                "utc": utc_now(),
                "free_bytes": usage.free,
                "scratch_bytes": sum(
                    p.stat().st_size for p in scratch.rglob("*") if p.is_file()
                ),
                "output_bytes": sum(
                    p.stat().st_size for p in gunw.parent.rglob("*") if p.is_file()
                ),
            }
        )

    def stage(name: str, function: Callable[[], Any]) -> Any:
        record: dict[str, Any] = {
            "stage": name,
            "started_utc": utc_now(),
        }
        sample_disk(name, "start")
        started = time.perf_counter()
        try:
            result = function()
        except BaseException as error:
            record.update(
                {
                    "seconds": time.perf_counter() - started,
                    "status": "failed",
                    "error": f"{type(error).__name__}: {error}",
                    "finished_utc": utc_now(),
                }
            )
            records.append(record)
            sample_disk(name, "failed")
            save()
            raise
        record.update(
            {
                "seconds": time.perf_counter() - started,
                "status": "success",
                "finished_utc": utc_now(),
            }
        )
        records.append(record)
        sample_disk(name, "success")
        save()
        return result

    def remove_paths(*relative_paths: str) -> None:
        for relative_path in relative_paths:
            path = scratch / relative_path
            if path.is_dir():
                shutil.rmtree(path)
            elif path.exists():
                path.unlink()

    workflow_started = time.perf_counter()
    stage("bandpass", lambda: bandpass_insar.run(cfg))
    stage("rdr2geo", lambda: rdr2geo.run(cfg))
    stage("geo2rdr", lambda: geo2rdr.run(cfg))
    stage(
        "prepare RIFG and GUNW",
        lambda: (
            prepare_insar_hdf5.prepare_insar_hdf5(cfg, str(rifg), "RIFG"),
            prepare_insar_hdf5.prepare_insar_hdf5(cfg, str(gunw), "GUNW"),
        ),
    )
    stage("coarse resample", lambda: resample_slc_v2.run(cfg, "coarse"))
    stage("dense offsets", lambda: dense_offsets.run(cfg))
    stage("rubbersheet", lambda: rubbersheet.run(cfg, str(rifg)))
    stage("cleanup dense offsets", lambda: remove_paths("dense_offsets"))
    stage("fine resample", lambda: resample_slc_v2.run(cfg, "fine"))
    stage("cleanup coarse resample", lambda: remove_paths("coarse_resample_slc"))
    stage("5x6 crossmul", lambda: crossmul.run(cfg, str(rifg), "fine"))
    stage(
        "cleanup coregistration scratch",
        lambda: remove_paths(
            "fine_resample_slc",
            "crossmul",
            "rubbersheet_offsets",
            "geo2rdr",
        ),
    )
    stage(
        "geocode RIFG coherence",
        lambda: geocode_insar.run(
            cfg, str(rifg), str(gunw), InputProduct.RIFG
        ),
    )
    stage(
        "cleanup geocode scratch",
        lambda: remove_paths("rdr2geo", "geocode_corrections", "bandpass"),
    )
    (root / "workflow-wall-time.json").write_text(
        json.dumps(
            {
                "seconds": time.perf_counter() - workflow_started,
                "finished_utc": utc_now(),
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
