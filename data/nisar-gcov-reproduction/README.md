# NISAR Frequency-A GCOV reproduction

The 12 September 2026 RSLC and matching official GCOV are identified in
`run-summary.json`. The official production sidecar was localized and restricted
to Frequency A / HH only at 10 m, retaining the exact MOE orbit, TEC product and
mission DEM v1.2. No schema compatibility changes were needed. Optional nlooks,
mask, RTC ANF and gamma-to-sigma outputs were disabled. The GPU flag was enabled,
but code inspection and monitoring established CPU-only execution. Geocoding used
geogrid_and_radargrid memory mode and 8/32 MiB minimum/maximum block sizes.

## Reproduce

1. Provide the RSLC and ancillary files named in `local-gcov.yaml`.
2. Replace `/data` and `/work/nisar-20260912-gcov-reproduction` in that YAML with
   your input and workspace paths. The DEM VRT must resolve all source rasters.
3. Place `run.sh`, `sample_disk.py`, and the YAML in the workspace. Set
   `ISCE3_ROOT`, `ISCE3_ENV`, and `GCOV_RUN` for the local ISCE3 build, dependency
   environment, and workspace, then run `bash run.sh`. This overwrites the local
   output; use a fresh workspace for an additional trial.
4. In the same Python environment, run
   `python validate_gcov.py OFFICIAL.h5 output/gcov.h5 --run .`.

The launcher selects the locally built modules and libraries, records GNU time
resources, and samples scratch/free-space use every 15 seconds. The published
launcher is a thin equivalent of the measured launcher; machine-specific
preflight bookkeeping was omitted. Local filesystem paths are obfuscated.

## Interpret

`statistics.json` contains full-resolution chunked statistics. Per-product
moments use each layer's own finite footprint (population standard deviation);
paired errors/correlation use only pixels finite in both products. Zeros are
retained, NaNs are never substituted with zero, and footprint/mask differences
are separate. Relative-error bins exclude official magnitudes below 1e-8 and
report that excluded population. `defaults-audit.json` records exposed
production metadata checked against local defaults; `resolved-settings.json`
also includes runtime-only enum/geogrid descriptions and is not a runconfig.

Quicklooks use 32x32 finite-sample means in linear power before 10 log10 for dB
display, with the same -25 to +5 dB range. Nonpositive display means are masked.
The difference map is block-mean absolute linear-power error over common finite
pixels; the companion coverage map shows local-only minus official-only
fractions per block. Display reductions are not used for numerical statistics.

RTC, geocoding, frequency, and workflow timings are nested; do not add them.
The scratch peak is a sampled maximum. CPU processing used eight OpenMP threads
and one OpenBLAS thread; no GPU acceleration or speed-up is claimed.
