# 30.10.2026

## Does ETAD phase correction improve coherence?

The earlier hypothesis was that ETAD-corrected phase should increase coherence. The
current ALUs implementation makes this a more specific question: **does the correction
remove a phase variation within the coherence estimation window?**

As described in the [coherence README](https://github.com/kptr-juku/ALUs/blob/750883f16ca867d4e88bf45e33710373b3b2b3bc/algs/coherence-estimation-routine/README.md#etad-phase-correction-experimental),
ALUs applies ETAD phase corrections to secondary complex samples before coherence
accumulation. It does not perform ETAD geometric resampling or azimuth correction:

```text
etad_ifg = reference_phase - secondary_phase
           - secondary_gradient * (reference_height - secondary_height)
secondary_corrected = secondary * exp(+j * etad_ifg)
```

The rotation preserves sample power. A correction constant across a coherence window
only rotates the coherent sum and **cannot change coherence magnitude**. A spatially
varying correction can increase coherence if it removes a real residual phase gradient,
but it can also decrease it. It cannot recover temporal decorrelation from scene changes.
Therefore, higher coherence is a hypothesis to test, not an automatic consequence of ETAD.
The classical SNAP coherence branch uses uncorrected complex samples, unlike its ETAD
interferogram branch, so it is not a direct numerical reference for this ALUs path.

### Temporal mean-coherence comparison

This regression uses 35 S1A/C/D IW SLC scenes on relative orbit 43, forming 34 chronological
pairs from 2 April through 30 September 2026. Processing is full-scene VV, IW1/IW2/IW3,
with Copernicus DEM 30 m, POEORB and ALUs 1.8.1. Recorded coherence windows are range
`15 15 15` and azimuth `5 4 4`. Both runs have 34 completed raster results.

All output pixels were scanned at full resolution, excluding masks, non-finite values
and declared NoData (zero). The 34 rasters contain 16,716,525,722 pixels, of which
8,947,579,194 are valid. Per-raster means range from **0.257374 to 0.601855**;
the overall valid minimum/maximum are **8.392543549e-09 / 0.998665035**.
The non-ETAD run has the same total and valid-pixel counts, with means spanning
**0.257373578–0.601855139**. Neither variant has non-finite pixels or valid values outside [0,1].

![Mean coherence with and without ETAD over time](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/images/coherence-means.png)

The valid fraction is about 32% for pairs involving S1A and 68.5% for C/D pairs,
consistent with different common footprints. Means also mix different land covers and
1/5/6/7-day baselines. Neither the differences between these pairs nor their maxima prove
an ETAD benefit. Means here are pixel-weighted, not geographic-area-weighted.

The graph connects each pair's average coherence in chronological order, using the
reference acquisition date on the horizontal axis. Blue is without ETAD; dashed orange
is with ETAD phase correction. The curves nearly overlap because the changes are small:

- ETAD mean minus non-ETAD mean ranges from **−0.0000340362 to +0.0000570446**.
- **17 pairs increase and 17 decrease** (strict signs, not a significance test).
- The unweighted average of the 34 mean differences is **+0.00000311158**.
- The largest absolute difference is the 21–26 May pair: **+0.0000570446**.

Pairs were joined by both SLC identifiers. Grid dimensions, CRS, geotransforms and the
recorded processing settings match; valid-pixel counts match in all 34 pairs. Each
plotted mean uses that raster's own valid pixels. Equal counts do not establish identical
mask locations: this is not yet a common-mask pixelwise comparison.

These results show **no substantial or consistently positive whole-scene mean change**
for this dataset, consistent with a correction that is smooth within the estimation
window. They do not prove that every pixel is unchanged, nor rule out local effects.
Follow-up analysis should compute **ETAD-minus-non-ETAD differences on mutually valid
pixels**, inspect difference distributions and stable land-cover ROIs, and group by
satellite combination and baseline. Spatially correlated pixels are not independent replicates.

- [Full reasoning and per-raster statistics](ETAD-coherence-comparison)
- [Matched mean-coherence CSV for plotting](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/data/coherence-means.csv)
- [ALUs processing arguments and COPDEM30 usage](ETAD-coherence-comparison#processing-arguments-and-copdem30)

### Non-ETAD raster timeline

![Non-ETAD coherence raster timeline](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/images/non-ETAD-coherence-timeline.gif)

[Open the large 1600 × 1200 animation](https://raw.githubusercontent.com/wiki/kptr-juku/ALUs/images/non-ETAD-coherence-timeline.gif).
The 34 frames follow acquisition-pair chronology. Each frame shows both acquisition dates,
satellites, temporal baseline and the full-resolution valid-pixel mean. The moving marker
on the lower timeline identifies the current pair.

All maps use the same geographic extent and coherence colour scale (0–1). Grey is NoData.
Display pixels are downsampled using valid-pixel averaging, so this is an illustrative
overview, not the original raster resolution. Changing footprints reflect pair coverage.
Playback gives each pair equal time, apart from a pause at the end; it does not represent
elapsed acquisition time. The source products were read without modification.

Statistics are stored locally as JSONL with provenance and flat CSV for plotting.
The single temporal comparison graph uses Matplotlib (PNG/SVG). Full-precision differences
are retained in the CSV rather than exaggerated through offsets or separate vertical scales.

# 20.09.2026

Terrain correction/geo-coordinates fix has been found.
The SNAP commit that fixes this - https://gitlab.com/senbox-org/microwave-toolbox/-/commit/1315cb49091ef3f1eec59845be742520ba194dca
All the fix can be contained to topsar_deburst_op.cc only

For example the Surat scene (in the post below) GT before:
```
Size is 13479, 15339
Corner Coordinates:
Upper Left  ( 149.7435795, -26.4428071) (149d44'36.89"E, 26d26'34.11"S)
Lower Left  ( 149.7435795, -27.8207330) (149d44'36.89"E, 27d49'14.64"S)
Upper Right ( 150.9544187, -26.4428071) (150d57'15.91"E, 26d26'34.11"S)
Lower Right ( 150.9544187, -27.8207330) (150d57'15.91"E, 27d49'14.64"S)
Center      ( 150.3489991, -27.1317700) (150d20'56.40"E, 27d 7'54.37"S)
```

SNAP GT:
```
Size is 13480, 15341
Corner Coordinates:
Upper Left  ( 149.7435399, -26.4426747) (149d44'36.74"E, 26d26'33.63"S)
Lower Left  ( 149.7435399, -27.8207802) (149d44'36.74"E, 27d49'14.81"S)
Upper Right ( 150.9544689, -26.4426747) (150d57'16.09"E, 26d26'33.63"S)
Lower Right ( 150.9544689, -27.8207802) (150d57'16.09"E, 27d49'14.81"S)
Center      ( 150.3490044, -27.1317275) (150d20'56.42"E, 27d 7'54.22"S)
```

The current ALUs output GT matches the SNAP one above byte-by-byte - at least for the Surat scene.
The command used to produce the result:
```
./alus-cal -i S1A_IW_SLC__1SSH_20230722T083317_20230722T083345_049533_05F4C7_7C1C.SAFE/manifest.safe -o processed/S1A_IW_SLC__1SSH_20230722T083317_20230722T083345_049533_05F4C7_7C1C_split_tnr_Cal_deb_TC_alus.tif --sw IW1 -p HH --bi1 4 --bi2 10 -t sigma --dem Copernicus_DSM_COG_10_S28_00_E149_00_DEM.tif --dem Copernicus_DSM_COG_10_S28_00_E150_00_DEM.tif --dem Copernicus_DSM_COG_10_S27_00_E149_00_DEM.tif --dem Copernicus_DSM_COG_10_S27_00_E150_00_DEM.tif --pixel-dim-m 10
```

See the PR https://github.com/kptr-juku/ALUs/pull/12/changes

# 23.08.2026

* HH polarization support to calibration.
* optional orbit correction for alus-cal and configurable terrain-correction pixel dimensions for calibration/coherence
* Fixed subswath validation and expanded coherence timeline support to Sentinel-1C/1D
* Added relative-orbit and orbit direction filtering for coherence timelines
* Estonia S1A/C/D timeline E2E parity test for alus-coh and alus-coht

Investigated ETAD support heavily. Followed tutorial at https://drive.google.com/file/d/1RYGGYMI-KvxDd_u40dITl-yp8sWQNjw9/view
Cannot produce interferograms with SNAP 14 because the processing simply halts at 20%. Hence the geolocation correction was investigated only (from which the pixel dimension args were derived for ALUs)

SNAP has noticeable variation of the backscatter values when ETAD is applied - seems like burst based

<img width="1200" height="675" alt="etad-surat-values" src="https://github.com/user-attachments/assets/fd296865-6858-42c4-9748-6d3bbd500c68" />

The geolocation analyze below where the fetched corner reflectors are not exactly in sync with the base satellite map and are shown for guiding purposes

<div align="center"> <img width="683" height="805" alt="image" src="https://github.com/user-attachments/assets/2404e07a-5766-4704-8855-b58d244f4c84" /> </div>

SNAP result without ETAD

<div align="center"> <img width="683" height="805" alt="image" src="https://github.com/user-attachments/assets/8f459e95-e4a7-4933-9a77-86680dc8aba8" /> </div>

SNAP result with ETAD (Shifts to east correctly)

<div align="center"> <img width="683" height="805" alt="image" src="https://github.com/user-attachments/assets/b1114ef0-1c05-40d7-86b5-d6fb80c58dea" /> </div>

ALUs result (no ETAD)

<div align="center"> <img width="683" height="805" alt="image" src="https://github.com/user-attachments/assets/316c28b7-2f0f-4518-a166-10884611bfaf" /> </div>

ALUs has noticeable shift to north

<div align="center"> <img width="840" height="498" alt="alus-surat-shift" src="https://github.com/user-attachments/assets/6844f10e-f79d-46a3-84dd-e0670b1049bd" /> </div>

A little more than one azimuth cell

<div align="center"> <img width="1000" height="610" alt="image" src="https://github.com/user-attachments/assets/f59e82d5-a041-4281-ae1c-afefce1b21ad" /> </div>

It could be related to this https://forum.step.esa.int/t/geolocation-inaccuracy/37504 since ALUs was based on SNAP 9ish back in the day and the SNAP 14 results have improved. This was one of the (loose) targets with the syncs developed, but seems like this should have another focused round of review/development.

In general implementing ETAD is a pretty hefty task. There should be some tools and example datasets created first - for comparison (e.g. coherence should have higher values after ETAD)

Revised to-do list:
* Burst based product support
* https://github.com/cgi-estonia-space/ALUs/issues/38
* Test what happens when specifying burst indices that do not align (and perhaps what happens when not specifying
secondary ones)
* Refactor DEPENDENCIES.md file to refer to ALUs-platform
* Document expectations of the contract amount and how it was accelerated with LLM analysis of the microwave
toolbox and ALUs repos
* Another round of sync research, because currently main branch was fetched, but there is v14 branches for snap-engine and microwave-toolbox that have some changes regarding ETAD and NISAR support for example.

# 09.08.2026

The snap-engine/ceres-core/core/dir.cc Exists() indeed detected productInfo.json int the /eodata mount at CREODIAS incorrectly - https://github.com/kptr-juku/ALUs/pull/9

The AOI WKTs got normalized (i.e. correct()-ed) since there were errors and missed subswaths for ascending nodes - https://github.com/kptr-juku/ALUs/pull/10

# 07.08.2026

Published version 1.7

Next actions:
1) Check the snap-engine/ceres-core/core/dir.cc Exists() - because no productInfo.json was found on CDSE datasets

# 02.08.2026

Microwave toolbox syncs were merged with development. Separate workflow for release package creation. Version 1.7 to be published.
productInfo.json handling done.

# 24.07.2026

Preliminary and basic sync with microwave toolbox done. Should merge to development now and continue with ETAD and burst based products.
Next time test this issue https://github.com/cgi-estonia-space/ALUs/issues/38

# 20.07.2026

1) Run the GRD dataset that was fetched from CDSE - S1A_IW_GRDH_1SDV_20230702T034804_20230702T034833_049239_05EBBE_15A6 - mentioned here https://github.com/cgi-estonia-space/ALUs/issues/39#issuecomment-1676803431
2) Review the unit test changes and the failed tests
3) Review the LUT/noise value parsing updates/sync with the microwave-toolbox
4) If all above correct, then pursue the SNAP vs. ALUs interpretation of the computation values difference

**UPDATE** Done on 24.07.2026 https://github.com/kptr-juku/ALUs/commit/81d5fb6e8cf49ddc278c29ec1111eaff518dd1df

# 12.07.2026

Some sync with the microwave-toolbox has been implemented and the processed results remained identical. This means the updates are mostly datamodel/snap-engine level for generating compatibility ground for future upgrades - RFI, ETAD, etc. See docs/microwave-toolbox-sync-tree.md docs/s1tbx-microwave-toolbox-upgrade-abstract.md for more.

Next time implement E2E for the following datasets:
* S1C_IW_SLC__1SDV_20260628T155528_20260628T155555_008308_0106FE_42F0.SAFE.zip
* S1D_IW_SLC__1SDV_20260622T155540_20260622T155607_003351_005E29_9073.SAFE.zip
* S1A_IW_SLC__1SDV_20260627T155620_20260627T155647_065157_0836A8_D8AA.SAFE.zip

All covering Estonia, relative orbit 160 and combine all active satellites.

Tested one of the ASF burst products:
```
./alus-cal -i ~/JRC/ds-garden/S1-SLC/bursts/S1A_IW_SLC__1SSV_20260627T155623_20260627T155623_065157_0836A8_6BA6.SAFE -o ~/JRC/ds-garden/processed -t sigma --dem /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N58_00_E027_00_DEM.tif --dem /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N58_00_E026_00_DEM.tif --dem /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N57_00_E027_00_DEM.tif --dem /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N57_00_E026_00_DEM.tif --polarisation VV
[2026-07-12 18:37:22.142879] [0x00007294357e9000] [info]    Processing parameters:
Input product - /home/foo/JRC/ds-garden/S1-SLC/bursts/S1A_IW_SLC__1SSV_20260627T155623_20260627T155623_065157_0836A8_6BA6.SAFE
Subswath -
Polarisation - VV
Calibration type - sigma
First burst index - 0
Last burst index - 0
AOI -
Write intermediate files - NO
convert to dB - NO

[2026-07-12 18:37:22.144156] [0x00007294357e9000] [debug]   Start reading the product from input 'N5boost10filesystem4pathE' using the 'N4alus5s1tbx22Sentinel1ProductReaderE' reader class. The subset is '0'.
[2026-07-12 18:37:22.147908] [0x00007294357e9000] [warning] Sentinel-1 TOPSAR prefix geocoding skipped because first or last subswath band was not found; this is not tested for ALUs, please ensure the processed data products' correctness
[2026-07-12 18:37:22.148083] [0x00007294357e9000] [debug]   Finish reading the product from input 'N5boost10filesystem4pathE' using the 'N4alus5s1tbx22Sentinel1ProductReaderE' reader class. The time elapsed is 3 milliseconds.
[2026-07-12 18:37:22.151116] [0x00007294357e9000] [trace]   AbstractProductReader.close(): N4alus5s1tbx22Sentinel1ProductReaderE
[2026-07-12 18:37:22.659690] [0x00007294357e9000] [error]   Caught an exception
TOPSAR-SPLIT exception - 'No subswath named 'IW1' found' at :-1
[2026-07-12 18:37:22.659706] [0x00007294357e9000] [error]   Exiting.
```

It is connected to the latest changes where guards were added to missing metadata. Warning is seen in the log. Main reason currently seems to be that a split operation is run automatically. Next time try to further sync and follow the microwave-toolbox logic for such products. Might be that no special updates are needed, just the current routine automatically runs this step while this is not needed.


# 03.07.2026

Processing an example of S1D scene worked for coherence out of the box:
```
./alus-coh -r ~/JRC/ds-garden/S1-SLC/S1D_IW_SLC__1SDV_20260614T152007_20260614T152033_003234_005A51_C931.SAFE -s ~/JRC/ds-garden/S1-SLC/S1D_IW_SLC__1SDV_20260626T152007_20260626T152034_003409_00600E_0BC5.SAFE -o ~/JRC/ds-garden/processed --orbit_ref ~/JRC/ds-garden/AUX/RESORB/S1D_OPER_AUX_RESORB_OPOD_20260614T185311_V20260614T150655_20260614T182425.EOF --orbit_sec ~/JRC/ds-garden/AUX/RESORB/S1D_OPER_AUX_RESORB_OPOD_20260626T185819_V20260626T150656_20260626T182426.EOF -p VV --dem "/home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N48_00_E035_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N48_00_E037_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N48_00_E039_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N49_00_E036_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N49_00_E038_00_DEM.tif /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N48_00_E036_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N48_00_E038_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N49_00_E035_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N49_00_E037_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N49_00_E039_00_DEM.tif /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N50_00_E037_00_DEM.tif  /home/foo/JRC/ds-garden/AUX/COPDEM/Copernicus_DSM_COG_10_N50_00_E038_00_DEM.tif"
```

Continuing with s1tbx/microwave-toolbox sync, first engine, readers and datamodel based updates:

Consolidated Finding
Highest-confidence IW-relevant updates:
1. Lowercase image-band metadata map keys
- Upstream commit: 12db283e1
- ALUs: sentinel1/s1tbx-io/sentinel1/sentinel1_level1_directory.cc
- Problem: ALUs inserts keys without lowercasing, but later lookups lowercase image names.
- Likely first fix. Very small and low risk.
2. Harden SAFE manifest parsing
- Upstream commits: d8cd6bb39, 73e10e98b
- ALUs areas: manifest lookup and orbit metadata extraction in sentinel1_level1_directory.cc
- Needed behavior: support both metadataWrap/xmlData and direct xmlData; tolerate nullable orbit metadata.
- Keep this as local parser guards, not a datamodel rewrite.
3. Add annotation/dimension robustness
- Upstream commit: a8dd51abe
- ALUs areas: DetermineProductDimensions, tie-point grid creation
- Needed behavior: annotation-only dimension fallback and invalid/1-pixel tie-point grid guards.
4. Fix IW tie-point/geocoding robustness
- Upstream commits: d8353246c, f08897475
- Items:
- Anti-meridian longitude handling before tie-point interpolation.
- Stable band geocoding map keying by prefix/name instead of Band pointer identity.
- Also inspect ReaderUtils::CreateFineTiePointGrid; one agent flagged that ALUs passes the output vector by value, which can produce zero-filled fine grids.
5. Improve LUT parsing tolerance
- ALUs areas: thermal_noise_utils.cc, sentinel1_utils.cc
- Needed behavior: support both noiseLut and noiseRangeLut, plus tab/general whitespace delimiters.
- IW-relevant but lower priority than SAFE open/geocoding correctness.
6. Optional folder listing is conditional
- Upstream commit: a3ad964c1
- Avoid globally suppressing listing errors.
- If needed, add explicit optional-listing behavior for optional metadata folders only.
7. UTC MJD rounding is narrow/optional
- Upstream commit: ddf5a79cfc
- Could be a focused utility fix with a regression test.
- Do not use it as an excuse to rework the date/time/datamodel layer.

# 28.06.2026

The ["too many resource requested issues"](https://github.com/kptr-juku/ALUs/issues/3) has been studied.

Next, create the updated 12.9 CUDA SDK container then run E2E to compare the results. 

After that s1tbx updates.

# 19.06.2026

Setting up some of the E2E tests for the quality control. The Copernicus DEM files can be downloaded for Maharashtra tests:
```
aws s3 cp --no-sign-request s3://copernicus-dem-30m/Copernicus_DSM_COG_10_N16_00_E073_00_DEM/Copernicus_DSM_COG_10_N16_00_E073_00_DEM.tif .
aws s3 cp --no-sign-request s3://copernicus-dem-30m/Copernicus_DSM_COG_10_N17_00_E073_00_DEM/Copernicus_DSM_COG_10_N17_00_E073_00_DEM.tif .
```

```
NIGHTLY_GOLDEN_DIR=/data/alus-golden/ubuntu20-build/ ./run_virumaa_calibration_chain_test.sh /data/S1-SLC/ /data/AUX/SRTM3/ /data/processed/
NIGHTLY_GOLDEN_DIR=/data/alus-golden/ubuntu20-build/ ./run_maharashtra_coherence_test.sh /data/S1-SLC/ /data/AUX/COPDEM/ /data/AUX/S1ORB/ /data/processed/
```

Next tasks:
* Currently maharashtra coherence and virumaa calibration are being run locally, see what is the fastest way to make E2E run for all the prescribed tests locally
* https://github.com/cgi-estonia-space/ALUs/issues/43#issuecomment-2970441327

With the Boost version 1.83 fixes think about dropping boost dependency wherever possible:
* filesystem lib should be available on newer C++ compilers, back in the day <filesystem> was still not mature

Created a Ubuntu 24 noble setup and docker files to ALUs-platform. Fixed the [compilation issues](https://github.com/kptr-juku/ALUs/issues/2) for newer Boost 1.83 and GCC 13.
Ran the same E2E tests with success.

# 14.06.2026

Burst based products via endpoint not in Copernicus Browser
https://documentation.dataspace.copernicus.eu/APIs/Sentinel-1%20SLC%20Burst.html

Managed to build and run calibration in the alus-devel docker image on driver version 580.

```
cmake -S . -B build-alus-devel -DCMAKE_BUILD_TYPE=Release -DCMAKE_CUDA_ARCHITECTURES="86-real;86-virtual
./alus-cal -i /data/S1-SLC/S1A_IW_SLC__1SDV_20260610T154755_20260610T154823_064909_082DF6_6B46.SAFE -o /data/processed/ -p VV -t sigma --dem /data/AUX/SRTM3/srtm_43_01.tif --dem /data/AUX/SRTM3/srtm_42_01.tif
```

Calibration took around 20 seconds 
Coherence around 3 minutes - because there was some huge delay before or during the starting of the coherence operator.
The times can be long because of the PTX translation by the driver.

Further tests:
* Debug the issue https://github.com/cgi-estonia-space/ALUs/issues/43#issuecomment-2970441327
* Try to run with alus-runtime by fetching the prebuilt binaries from the releases

# 05.06.2026
Kickoff meeting see notes at meeting-notes-CT-EX2026D1431914-101-06-05-2026.pdf

There is thrust used for coherence calculation. Newer SDKs embed thrust functionality into "CUDA C++ Core Libraries (CCCL)" which means that there must be changes.

Proovi burst only S1 tootega ara parsida.
