#!/usr/bin/env python3
"""Compare the GPU geocoded wrapped coherence with the official GUNW."""

from __future__ import annotations

from argparse import ArgumentParser
import json
import math
from pathlib import Path

import h5py
import numpy as np


ROOT = Path(__file__).resolve().parent
OFFICIAL = Path(
    "/home/foo/JRC/ds-garden/NISAR-L2-GUNW/"
    "NISAR_L2_PR_GUNW_030_084_D_072_031_4000_SH_"
    "20260912T005254_20260912T005329_20260924T005254_"
    "20260924T005329_P05023_N_F_J_001.h5"
)
BASE = "/science/LSAR/GUNW/grids/frequencyA/wrappedInterferogram/HH"


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("local", nargs="?", default=str(ROOT / "output/product.h5"))
    parser.add_argument("--output", default=str(ROOT / "coherence-validation.json"))
    args = parser.parse_args()
    local_path = Path(args.local)
    with h5py.File(local_path, "r") as local, h5py.File(OFFICIAL, "r") as official:
        a = local[f"{BASE}/coherenceMagnitude"]
        b = official[f"{BASE}/coherenceMagnitude"]
        if a.shape != b.shape:
            raise ValueError(f"shape mismatch: {a.shape} != {b.shape}")

        count = local_only = official_only = 0
        sum_a = sum_b = sum_d = sum_abs = sum_sq = 0.0
        sum_aa = sum_bb = sum_ab = 0.0
        maximum = 0.0
        for start in range(0, a.shape[0], 256):
            stop = min(start + 256, a.shape[0])
            av = np.asarray(a[start:stop], dtype=np.float64)
            bv = np.asarray(b[start:stop], dtype=np.float64)
            va = np.isfinite(av)
            vb = np.isfinite(bv)
            common = va & vb
            local_only += int((va & ~vb).sum())
            official_only += int((vb & ~va).sum())
            if not common.any():
                continue
            x = av[common]
            y = bv[common]
            difference = x - y
            count += x.size
            sum_a += float(x.sum(dtype=np.float64))
            sum_b += float(y.sum(dtype=np.float64))
            sum_d += float(difference.sum(dtype=np.float64))
            sum_abs += float(np.abs(difference).sum(dtype=np.float64))
            sum_sq += float(np.dot(difference, difference))
            sum_aa += float(np.dot(x, x))
            sum_bb += float(np.dot(y, y))
            sum_ab += float(np.dot(x, y))
            maximum = max(maximum, float(np.abs(difference).max()))

        mean_a = sum_a / count
        mean_b = sum_b / count
        covariance = sum_ab - count * mean_a * mean_b
        variance_a = sum_aa - count * mean_a * mean_a
        variance_b = sum_bb - count * mean_b * mean_b
        result = {
            "local": str(local_path),
            "official": str(OFFICIAL),
            "shape": list(a.shape),
            "x_coordinates_equal": bool(
                np.array_equal(
                    local[f"{BASE}/xCoordinates"][...],
                    official[f"{BASE}/xCoordinates"][...],
                )
            ),
            "y_coordinates_equal": bool(
                np.array_equal(
                    local[f"{BASE}/yCoordinates"][...],
                    official[f"{BASE}/yCoordinates"][...],
                )
            ),
            "common_finite": count,
            "local_only_finite": local_only,
            "official_only_finite": official_only,
            "local_mean": mean_a,
            "official_mean": mean_b,
            "bias": sum_d / count,
            "mae": sum_abs / count,
            "rmse": math.sqrt(sum_sq / count),
            "max_abs_difference": maximum,
            "correlation": covariance / math.sqrt(variance_a * variance_b),
            "local_bytes": local_path.stat().st_size,
        }
    Path(args.output).write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
