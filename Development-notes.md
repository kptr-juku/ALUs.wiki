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