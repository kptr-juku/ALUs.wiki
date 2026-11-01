See the [30 October development note](Development-notes#30102026) for the experiment,
phase-correction rationale, graphs and conclusions.

## Processing parameters

Both runs used **ALUs 1.8.1** with the settings below. The ETAD run added
`--etad_ref` and `--etad_sec` for the matching correction products; all other processing
arguments were identical apart from the output directory.

| Parameter | Argument or setting |
|---|---|
| Reference / secondary | `-r` / `-s`, chronological neighbouring IW SLC pair |
| Polarization | `-p VV` |
| Precise orbits | `--orbit_dir`, POEORB files; orbit interpolation degree 3 |
| Elevation | 17 repeated `--dem` arguments, COPDEM30 GeoTIFF tiles |
| Logging | `--ll info` |
| Swaths / bursts / AOI | No subset arguments; full scenes, IW1/IW2/IW3 |
| Coherence range window | Default; 15 pixels for each of IW1/IW2/IW3 |
| Coherence azimuth window | Default; 5 / 4 / 4 pixels for IW1/IW2/IW3 |
| Flat-earth phase subtraction | Enabled |
| Flat-earth polynomial / sample points | Default: Degree 5 / 501 points |
| Missing-elevation mask | Enabled |

COPDEM30 supplied the 30 m elevation model for back-geocoding and terrain correction.
The same 17 tiles covered N47–N49/E035–E039 and N50/E037–E038 in both runs.

## Performance

On an NVIDIA L40S-24Q, the 34 pairs took ~**2** hours with ETAD and
~**42** minutes for non-ETAD (median per pair: **211 s / 81 s**).

About **98% of the additional processing time** is spent in back-geocoding/coregistration.
ETAD adds SLC metadata reads, correction-layer loading for both acquisitions,
and preparation and application of the correction grids.
The loader reopens the same NetCDF file for each of four layers per burst.
Inputs were read from `/eodata` (S3FS).

### Same pair on two platforms

Full-scene VV, **S1C 2 April → S1A 8 April 2026**, with the same COPDEM30 and
POEORB inputs:

| Platform / input storage | ETAD | Non-ETAD | ETAD overhead |
|---|---:|---:|---:|
| CREODIAS VM: NVIDIA L40S-24Q (24 GB), `/eodata` S3FS | 188.27 s | 57.80 s | +130.46 s (+226%) |
| PC: RTX 5060 Laptop GPU (8 GB), NVMe SSD | **37.10 s** | **30.39 s** | **+6.71 s (+22%)** |

PC measurements on **1 November 2026** used an i7-13650HX, 32 GB RAM and
ALUs 1.8.1 freshly built from `86e39f94` (RelWithDebInfo, CUDA 12.9).
Times are medians of three runs, alternating variant order: ETAD **36.95–45.73 s**,
non-ETAD **30.18–32.90 s**. Caches were not cleared. CREODIAS VM times are the original
single-run measurements. This compares the complete platforms, including storage
and caching, rather than GPU speed alone.

This pair has about **32.6% overlap**, versus roughly **68.5%** for C/D pairs.
The smaller overlap reduces back-geocoding work and helps explain its shorter
non-ETAD time: CREODIAS VM medians were **61.2 s for S1A-involving pairs** and
**83.6 s for C/D pairs**. ETAD group medians were similar, so overlap alone does
not explain ETAD runtime. Both platforms process the same pair and footprint.

### Cost of ETAD

On the PC, enabling ETAD added **6.71 s** to the median pair runtime, with **6.60 s**
of additional coregistration time for ETAD loading, preparation and correction.
A separate Nsight Systems run measured **0.66 s in the ETAD correction GPU kernel**;
this excludes host-side ETAD preparation. Profiling was excluded from the benchmark.
The much larger CREODIAS VM overhead is consistent with the repeated ETAD NetCDF opens
over S3FS described above; the platform comparison does not isolate I/O from compute.

## ETAD raster statistics

Statistics use full-resolution pixels, excluding NoData and invalid values. Means are
pixel-weighted. Values below are rounded; [CSV](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/etad-raster-stats.csv)
retains full precision. Temporal baselines are calculated from acquisition times.

| Pair | Reference → secondary (2026) | Satellites | Days | Min | Mean | Max | Overlap % |
|---:|---|---|---:|---:|---:|---:|---:|
| 1 | 04-02 → 04-08 | S1C-S1A | 6.001 | 5.676e-06 | 0.475593 | 0.991940 | 32.57 |
| 2 | 04-08 → 04-14 | S1A-S1C | 5.999 | 1.151e-05 | 0.436616 | 0.993191 | 32.05 |
| 3 | 04-14 → 04-20 | S1C-S1A | 6.001 | 5.346e-06 | 0.376488 | 0.993838 | 32.57 |
| 4 | 04-20 → 04-26 | S1A-S1C | 5.999 | 6.177e-06 | 0.402014 | 0.993294 | 32.05 |
| 5 | 04-26 → 04-27 | S1C-S1D | 1.000 | 7.356e-07 | 0.456527 | 0.997216 | 68.49 |
| 6 | 04-27 → 05-02 | S1D-S1A | 5.000 | 6.858e-07 | 0.401342 | 0.993056 | 32.57 |
| 7 | 05-02 → 05-08 | S1A-S1C | 6.000 | 1.291e-06 | 0.378580 | 0.987397 | 32.05 |
| 8 | 05-08 → 05-09 | S1C-S1D | 1.000 | 1.257e-05 | 0.601855 | 0.993012 | 68.48 |
| 9 | 05-09 → 05-14 | S1D-S1A | 5.000 | 6.736e-07 | 0.333155 | 0.986175 | 32.56 |
| 10 | 05-14 → 05-20 | S1A-S1C | 6.000 | 3.319e-06 | 0.328862 | 0.989338 | 32.05 |
| 11 | 05-20 → 05-21 | S1C-S1D | 1.000 | 2.931e-06 | 0.499314 | 0.994937 | 68.47 |
| 12 | 05-21 → 05-26 | S1D-S1A | 5.000 | 1.860e-07 | 0.293706 | 0.986487 | 32.56 |
| 13 | 05-26 → 06-01 | S1A-S1C | 6.000 | 1.785e-06 | 0.320772 | 0.991301 | 32.06 |
| 14 | 06-01 → 06-02 | S1C-S1D | 1.000 | 7.809e-06 | 0.425580 | 0.996435 | 68.49 |
| 15 | 06-02 → 06-07 | S1D-S1A | 5.000 | 1.197e-07 | 0.337354 | 0.994375 | 32.58 |
| 16 | 06-07 → 06-14 | S1A-S1D | 7.000 | 1.097e-07 | 0.285151 | 0.989877 | 32.06 |
| 17 | 06-14 → 06-19 | S1D-S1A | 5.000 | 2.325e-06 | 0.308431 | 0.993177 | 32.58 |
| 18 | 06-19 → 06-26 | S1A-S1D | 7.000 | 3.376e-07 | 0.270456 | 0.993319 | 32.07 |
| 19 | 06-26 → 07-02 | S1D-S1C | 6.000 | 9.941e-06 | 0.278690 | 0.997060 | 68.49 |
| 20 | 07-02 → 07-08 | S1C-S1D | 6.000 | 4.321e-06 | 0.257374 | 0.997423 | 68.48 |
| 21 | 07-08 → 07-14 | S1D-S1C | 6.000 | 7.112e-06 | 0.283690 | 0.993770 | 68.49 |
| 22 | 07-14 → 07-20 | S1C-S1D | 6.000 | 3.700e-07 | 0.300860 | 0.996166 | 68.49 |
| 23 | 07-20 → 07-26 | S1D-S1C | 6.000 | 1.419e-06 | 0.268667 | 0.995535 | 68.49 |
| 24 | 07-26 → 08-01 | S1C-S1D | 6.000 | 3.297e-06 | 0.275121 | 0.997014 | 68.50 |
| 25 | 08-01 → 08-07 | S1D-S1C | 6.000 | 6.666e-06 | 0.327217 | 0.995095 | 68.49 |
| 26 | 08-07 → 08-13 | S1C-S1D | 6.000 | 3.239e-06 | 0.334723 | 0.995893 | 68.49 |
| 27 | 08-13 → 08-19 | S1D-S1C | 6.000 | 5.216e-07 | 0.348555 | 0.996233 | 68.49 |
| 28 | 08-19 → 08-25 | S1C-S1D | 6.000 | 2.256e-06 | 0.345956 | 0.996444 | 68.49 |
| 29 | 08-25 → 08-31 | S1D-S1C | 6.000 | 3.317e-06 | 0.376923 | 0.995901 | 68.49 |
| 30 | 08-31 → 09-06 | S1C-S1D | 6.000 | 2.763e-06 | 0.325212 | 0.998665 | 68.49 |
| 31 | 09-06 → 09-12 | S1D-S1C | 6.000 | 1.381e-06 | 0.352588 | 0.995168 | 68.50 |
| 32 | 09-12 → 09-18 | S1C-S1D | 6.000 | 8.393e-09 | 0.434357 | 0.994152 | 68.48 |
| 33 | 09-18 → 09-24 | S1D-S1C | 6.000 | 3.253e-06 | 0.397685 | 0.995061 | 68.49 |
| 34 | 09-24 → 09-30 | S1C-S1D | 6.000 | 1.191e-08 | 0.457768 | 0.997161 | 68.49 |

## ETAD and non-ETAD mean coherence

Pairs use the same acquisitions and output grids. Differences below compare each
raster's own valid-pixel mean, rather than pixelwise differences on a common mask.

Downloads: [paired means](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/coherence-means.csv)
and [non-ETAD raster statistics](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/non-ETAD-raster-stats.csv).

| Pair | Reference → secondary (2026) | Non-ETAD | With ETAD | Difference (ETAD − non-ETAD) |
|---:|---|---:|---:|---:|
| 1 | 04-02 → 04-08 | 0.475588709 | 0.475592692 | +3.983e-06 |
| 2 | 04-08 → 04-14 | 0.436616807 | 0.436616498 | -3.087e-07 |
| 3 | 04-14 → 04-20 | 0.376493531 | 0.376488124 | -5.406e-06 |
| 4 | 04-20 → 04-26 | 0.402020902 | 0.402014121 | -6.781e-06 |
| 5 | 04-26 → 04-27 | 0.456529604 | 0.456526627 | -2.977e-06 |
| 6 | 04-27 → 05-02 | 0.401329748 | 0.401342052 | +1.230e-05 |
| 7 | 05-02 → 05-08 | 0.378614244 | 0.378580208 | -3.404e-05 |
| 8 | 05-08 → 05-09 | 0.601855139 | 0.601855449 | +3.090e-07 |
| 9 | 05-09 → 05-14 | 0.333123546 | 0.333155445 | +3.190e-05 |
| 10 | 05-14 → 05-20 | 0.328887836 | 0.328862064 | -2.577e-05 |
| 11 | 05-20 → 05-21 | 0.499286321 | 0.499314195 | +2.787e-05 |
| 12 | 05-21 → 05-26 | 0.293648583 | 0.293705627 | +5.704e-05 |
| 13 | 05-26 → 06-01 | 0.320779194 | 0.320772281 | -6.912e-06 |
| 14 | 06-01 → 06-02 | 0.425579295 | 0.425580292 | +9.969e-07 |
| 15 | 06-02 → 06-07 | 0.337335404 | 0.337353747 | +1.834e-05 |
| 16 | 06-07 → 06-14 | 0.285161791 | 0.285151448 | -1.034e-05 |
| 17 | 06-14 → 06-19 | 0.308425677 | 0.308431084 | +5.407e-06 |
| 18 | 06-19 → 06-26 | 0.270457825 | 0.270455848 | -1.978e-06 |
| 19 | 06-26 → 07-02 | 0.278691415 | 0.278690047 | -1.368e-06 |
| 20 | 07-02 → 07-08 | 0.257373578 | 0.257373865 | +2.869e-07 |
| 21 | 07-08 → 07-14 | 0.283669994 | 0.283689648 | +1.965e-05 |
| 22 | 07-14 → 07-20 | 0.300819158 | 0.300860196 | +4.104e-05 |
| 23 | 07-20 → 07-26 | 0.268652818 | 0.268666522 | +1.370e-05 |
| 24 | 07-26 → 08-01 | 0.275121839 | 0.275121138 | -7.005e-07 |
| 25 | 08-01 → 08-07 | 0.327211479 | 0.327216963 | +5.484e-06 |
| 26 | 08-07 → 08-13 | 0.334739635 | 0.334723475 | -1.616e-05 |
| 27 | 08-13 → 08-19 | 0.348583928 | 0.348554804 | -2.912e-05 |
| 28 | 08-19 → 08-25 | 0.345958124 | 0.345956285 | -1.839e-06 |
| 29 | 08-25 → 08-31 | 0.376926519 | 0.376922522 | -3.997e-06 |
| 30 | 08-31 → 09-06 | 0.325213770 | 0.325212392 | -1.378e-06 |
| 31 | 09-06 → 09-12 | 0.352592637 | 0.352587670 | -4.967e-06 |
| 32 | 09-12 → 09-18 | 0.434346534 | 0.434356886 | +1.035e-05 |
| 33 | 09-18 → 09-24 | 0.397674739 | 0.397685034 | +1.030e-05 |
| 34 | 09-24 → 09-30 | 0.457766818 | 0.457767684 | +8.659e-07 |
