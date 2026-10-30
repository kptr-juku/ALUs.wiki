# 30.10.2026

## Does ETAD phase correction improve coherence?

The earlier working hypothesis was that ETAD-corrected phase should increase coherence.
That is worth testing, but it is **not a general consequence of applying ETAD**. This note
records full-scene statistics from matching runs with and without ETAD phase correction.
An increase, decrease or negligible change must be established with matched results.

### What ALUs actually corrects

The [coherence README](https://github.com/kptr-juku/ALUs/blob/750883f16ca867d4e88bf45e33710373b3b2b3bc/algs/coherence-estimation-routine/README.md#etad-phase-correction-experimental)
documents phase-only correction: ALUs does not apply ETAD geometric resampling or ETAD
azimuth corrections. The pair-specific correction in reference geometry is:

```text
etad_ifg = reference_phase - secondary_phase
           - secondary_gradient * (reference_height - secondary_height)
secondary_corrected = secondary * exp(+j * etad_ifg)
```

This rotation happens before flat-earth correction and coherence-window accumulation.
It preserves each finite sample's power. Ignoring other processing steps for clarity,
the magnitude estimator over a fixed window W is:

```text
gamma = abs(sum_W(reference * conj(secondary)))
        / sqrt(sum_W(abs(reference)^2) * sum_W(abs(secondary)^2))
```

If `etad_ifg` is constant across W, it factors out as a unit-magnitude complex scalar:
**coherence magnitude is unchanged**. A spatially varying correction changes the vector
sum. If it removes a genuine residual phase gradient within the window, coherence can
increase. If it adds or overcorrects that gradient, coherence can decrease. It cannot
restore temporal decorrelation caused by changes in the scattering scene. A large
absolute atmospheric phase offset alone is not a reason to expect higher coherence;
the variation *within the coherence window* is what matters.

Thus the more precise hypothesis is: **ETAD phase correction may improve coherence
where a modeled, spatially varying phase error materially reduces the local coherent
sum; smooth corrections may leave coherence almost unchanged.** This experiment tests
the implemented phase-only path, not the potential benefit of complete geometric ETAD
correction. Non-finite ETAD corrections can also change the valid-sample support, so
masks must be compared explicitly.

The README also notes that the classical SNAP coherence branch reloads uncorrected
complex samples, even though its interferogram branch applies ETAD. Consequently,
SNAP's ETAD-labelled coherence is not a direct numerical reference for this ALUs path.

### Experiment

- 35 Sentinel-1 IW SLC scenes: 7 S1A, 14 S1C, 14 S1D; relative orbit 43.
- 34 chronological-neighbour pairs, spanning 2 April–30 September 2026.
- VV, full scenes, IW1/IW2/IW3; the discovery AOI is not a processing crop.
- Temporal baselines round to 1 day (4 pairs), 5 days (5), 6 days (23), 7 days (2).
- ALUs 1.8.1 is recorded in output metadata. Copernicus DEM 30 m and POEORB inputs.
- Recorded coherence windows: range `15 15 15`, azimuth `5 4 4` for IW1/IW2/IW3.
- The ETAD run has 34 successful completion records and 34 final GeoTIFFs.
- Outputs are terrain-corrected Float32 coherence in EPSG:4326, with zero declared NoData.

### Processing arguments and COPDEM30

Output metadata identifies **ALUs 1.8.1**. The recorded commands for all 34 pairs use VV, the same
POEORB directory and the same **17 Copernicus DEM GLO-30 (COPDEM30)** tiles. COPDEM30
provides the nominal 30 m elevation model for DEM-assisted back-geocoding and terrain
correction. This is the DEM resolution, not a claim that the output grid has 30 m spacing.
The output is geographic EPSG:4326, with approximately 0.0001251533° pixel spacing.

Equivalent Bash command, with portable input/output paths:

```bash
DEM_DIR=/path/to/copdem-30
ORBIT_DIR=/path/to/poeorb
REFERENCE=/path/to/reference.SAFE
SECONDARY=/path/to/secondary.SAFE
OUTPUT=/path/to/non-ETAD-results

# The directory contains exactly the 17 tiles listed below.
dem_args=()
for tile in "$DEM_DIR"/Copernicus_DSM_COG_10_*_DEM.tif; do
    dem_args+=(--dem "$tile")
done

alus-coh -r "$REFERENCE" -s "$SECONDARY" -o "$OUTPUT" \
    -p VV --orbit_dir "$ORBIT_DIR" "${dem_args[@]}" --ll info
```

For the ETAD run, the otherwise matching command also supplies
`--etad_ref /path/to/reference-ETAD.SAFE --etad_sec /path/to/secondary-ETAD.SAFE`
and a separate output directory. These enable the phase-only correction described above.
All 34 paired command lines were checked: the output path and these two ETAD arguments
are their only differences.

| Parameter | Recorded argument or effective setting |
|---|---|
| Reference / secondary | `-r` / `-s`, chronological neighbouring IW SLC pair |
| Polarization | `-p VV` |
| Precise orbits | `--orbit_dir`, POEORB files; orbit interpolation degree 3 |
| Elevation | 17 repeated `--dem` arguments, COPDEM30 GeoTIFF tiles |
| Logging | `--ll info` |
| Swaths / bursts / AOI | No subset arguments; full scenes, IW1/IW2/IW3 |
| Coherence range window | No explicit override; metadata records `15 15 15` pixels |
| Coherence azimuth window | No explicit override; metadata records `5 4 4` pixels |
| Flat-earth phase subtraction | Enabled; metadata `SUBTRACT_FLAT_EARTH_PHASE=YES` |
| Flat-earth polynomial / sample points | Metadata `SRP_POLYNOMIAL_DEGREE=5`, `SRP_NUMBER_POINTS=501` |
| Missing-elevation mask | Metadata `BACKGEOCODING_NO_ELEVATION_MASK=YES` |
| Output | Terrain-corrected Float32 coherence, EPSG:4326, NoData = 0 |

The effective settings above come from all output metadata records; only the arguments
shown in the command were explicitly passed. The 17 DEM tiles have filenames of the form
`Copernicus_DSM_COG_10_N47_00_E035_00_DEM.tif` and cover:

- N47: E035, E036, E037, E038, E039
- N48: E035, E036, E037, E038, E039
- N49: E035, E036, E037, E038, E039
- N50: E037, E038

### Statistics and interpretation

Statistics are computed from **every full-resolution pixel**, not sampled overviews.
Declared NoData, masked pixels and non-finite values are excluded. Min/max/mean and
population standard deviation are accumulated in Float64; valid counts and fractions
are retained. Means are pixel-weighted, not geographic-area-weighted. Each raster is
read-only and checked for size/modification-time changes during its scan.

Whole-scene means mix different land covers and different common footprints. Especially
for A/C/D pairs, differences in overlap and the 1/5/6/7-day temporal baselines can dominate
the mean. Minima and maxima are useful sanity checks but weak indicators of improvement.
A near-one maximum somewhere in a scene does not establish better coherence overall.

### ETAD-only measurements

All 34 rasters were scanned: **16,716,525,722 total pixels**, of which
**8,947,579,194 are valid** under the declared mask/NoData convention. No non-finite
pixels were found, and no valid value falls outside [0,1]. Per-raster mean coherence
ranges from **0.257374 to 0.601855**. Across all valid samples, the minimum is
**8.392543549e-09** and the maximum **0.998665035**.

Pairs involving S1A have approximately **32% valid pixels** in their output rectangles;
C/D pairs have approximately **68.5%**. This is consistent with their different common
footprints and demonstrates why coverage must accompany the mean. It is not, by itself,
an ETAD-induced mask comparison. The highest mean belongs to the 8–9 May C–D one-day
pair; that does not isolate an ETAD effect from temporal baseline or scene content.

Download the [full-precision per-raster CSV](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/etad-raster-stats.csv).
The CSV includes both SLC product identifiers, the result filename, valid counts and
standard deviations. The following table is rounded for readability. Baselines use
acquisition times, so nominal six-day gaps can round to 5.999 or 6.001 days.

| Pair | Reference → secondary (2026) | Satellites | Days | Min | Mean | Max | Valid % |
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

### Mean coherence with and without ETAD over time

The non-ETAD run has now also been scanned at full resolution for all 34 pairs. It has
the same total and valid-pixel counts and no non-finite pixels or valid values outside
[0,1]. Its per-raster means range from 0.25737357814349854 to 0.6018551394784263.

![Mean coherence with and without ETAD over time](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/images/coherence-means.png)

This single graph connects the average of each raster in chronological order. The
horizontal axis is the reference acquisition date; each point represents a pair.
Blue circles show the non-ETAD run, and dashed orange diamonds show ETAD phase correction.
The lines nearly overlap; no artificial offsets or separate scales are applied.

Download the [matched mean-coherence CSV](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/coherence-means.csv)
and [non-ETAD per-raster statistics](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/non-ETAD-raster-stats.csv).
The matched CSV preserves full precision for both means and their difference.

Both SLC identifiers were used for the join. All pairs have identical grid dimensions,
CRS, geotransforms and checked processing metadata (ALUs version, swath selection,
coherence windows, orbit source/degree, SRP settings, flat-earth and elevation-mask flags).
Valid counts match for all 34 pairs. Each mean still uses its raster's own valid pixels;
equal counts alone do not establish identical valid-mask locations.

ETAD minus non-ETAD mean ranges from **−3.403619238e-05 to +5.704459040e-05**.
There are **17 positive and 17 negative** differences, counted by strict sign, not a
significance threshold. The unweighted average difference across pairs is **+3.111580438e-06**.
The largest absolute change is the 21–26 May pair. These are differences of whole-raster
means, not mean absolute pixelwise differences.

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

At this summary level there is **no substantial or consistently positive mean-coherence
increase** in this dataset. Small mixed-sign changes are compatible with a phase
correction that is nearly constant within each estimation window. Local changes may
still exist; a scene mean can hide compensating increases and decreases.

### Non-ETAD raster timeline

![Non-ETAD coherence raster timeline](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/images/non-ETAD-coherence-timeline.gif)

The 1600 × 1200 animation shows all 34 non-ETAD pairs in chronological order, with
both dates, satellite combination and temporal baseline. A moving marker follows the
full-resolution raster mean on the lower timeline. The fixed extent covers the union
of output grids; the 0–1 colour scale is identical in every frame. Grey denotes NoData.
Preview cells are valid-pixel averages resampled to a common geographic grid, not
full-resolution samples. The source rasters are read-only, and the displayed mean comes
from the full-resolution statistics rather than the averaged preview. Each pair gets
0.85 seconds, with 2.2 seconds on the final pair before looping. This is illustrative
playback, not acquisition-time-proportional timing.

### Interpreting the paired comparison

1. Pair identities, recorded grid/settings checks and paired processing-command checks
   have passed. The auxiliary input paths match between the two variants.
2. Compare masks and compute differences only on mutually valid pixels. A difference of
   independent whole-scene means is insufficient when valid populations differ.
3. Report mean/median difference, spread/quantiles and fractions increasing/decreasing,
   with a documented numerical tolerance and unchanged-pixel fraction.
4. Plot common-mask mean difference against acquisition date and baseline,
   scatter and difference histograms; inspect maps and stable land-cover ROIs.

The null expectation is not necessarily a large positive change: a small or negligible
effect is consistent with a correction that is nearly constant within each window.
Treat pairs/independent spatial regions as experimental units; millions of spatially
correlated coherence pixels do not constitute millions of independent observations.

The statistics format is CSV for plots and JSONL for metadata/provenance. Python with
Matplotlib provides reproducible PNG/SVG figures; Pandas is optional for paired joins.
