# 30.10.2026

## Operation Vivaldi: does ETAD phase correction improve coherence?

The earlier working hypothesis was that ETAD-corrected phase should increase coherence.
That is worth testing, but it is **not a general consequence of applying ETAD**. This note
records the ETAD-only baseline first; the matching run without ETAD is still in progress.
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

![ETAD coherence statistics, coverage and baseline](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/images/vivaldi-etad-raster-stats.png)

Download the [full-precision per-raster CSV](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/vivaldi-etad-raster-stats.csv).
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

These ETAD-only statistics establish a descriptive baseline, **not evidence that ETAD
increases coherence**. The default comparison is pending.

### Paired comparison when the default run completes

1. Match by both reference and secondary SLC product names, not by directory order.
2. Verify identical grid dimensions, CRS, geotransform, coherence windows, polarization,
   DEM/orbit inputs, masking and flat-earth settings; ETAD should be the intended change.
3. Compare masks and compute differences only on mutually valid pixels. A difference of
   independent whole-scene means is insufficient when valid populations differ.
4. Report mean/median difference, spread/quantiles and fractions increasing/decreasing,
   with a documented numerical tolerance and unchanged-pixel fraction.
5. Plot paired means, common-mask mean difference against acquisition date and baseline,
   scatter and difference histograms; inspect maps and stable land-cover ROIs.

The null expectation is not necessarily a large positive change: a small or negligible
effect is consistent with a correction that is nearly constant within each window.
Treat pairs/independent spatial regions as experimental units; millions of spatially
correlated coherence pixels do not constitute millions of independent observations.

The statistics format is CSV for plots and JSONL for metadata/provenance. Python with
Matplotlib provides reproducible PNG/SVG figures; Pandas is optional for paired joins.
