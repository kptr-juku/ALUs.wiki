#!/usr/bin/env python3
"""Extract the map-projected A/HH wrapped coherence for rastcomp."""

from __future__ import annotations

from argparse import ArgumentParser
from pathlib import Path

import h5py
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.transform import from_origin


DATASET = (
    "/science/LSAR/GUNW/grids/frequencyA/"
    "wrappedInterferogram/HH/coherenceMagnitude"
)
GROUP = DATASET.rsplit("/", 1)[0]


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("gunw", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rows", type=int, default=256)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)

    with h5py.File(args.gunw, "r") as source:
        coherence = source[DATASET]
        x = source[f"{GROUP}/xCoordinates"]
        y = source[f"{GROUP}/yCoordinates"]
        dx = float(source[f"{GROUP}/xCoordinateSpacing"][()])
        dy = float(source[f"{GROUP}/yCoordinateSpacing"][()])
        epsg = int(source[f"{GROUP}/projection"][()])
        transform = from_origin(
            float(x[0]) - abs(dx) / 2,
            float(y[0]) + abs(dy) / 2,
            abs(dx),
            abs(dy),
        )
        profile = {
            "driver": "GTiff",
            "width": coherence.shape[1],
            "height": coherence.shape[0],
            "count": 1,
            "dtype": "float32",
            "crs": CRS.from_epsg(epsg),
            "transform": transform,
            "nodata": 0.0,
            "tiled": True,
            "blockxsize": 512,
            "blockysize": 512,
            "compress": "zstd",
            "predictor": 3,
            "bigtiff": "if_safer",
        }
        with rasterio.open(args.output, "w", **profile) as destination:
            for start in range(0, coherence.shape[0], args.rows):
                stop = min(start + args.rows, coherence.shape[0])
                values = np.asarray(coherence[start:stop], dtype=np.float32)
                values[~np.isfinite(values)] = 0.0
                destination.write(
                    values,
                    1,
                    window=((start, stop), (0, coherence.shape[1])),
                )


if __name__ == "__main__":
    main()
