#!/usr/bin/env bash
set -euo pipefail
# Set these to the local build, dependency environment, and workspace.
ROOT=${ISCE3_ROOT:-/opt/isce3}
ENV=${ISCE3_ENV:-/opt/micromamba/envs/isce3}
RUN=${GCOV_RUN:-/work/nisar-20260912-gcov-reproduction}
export PATH="$ENV/bin:$PATH"
export PYTHONPATH="$ROOT/install-mamba/packages${PYTHONPATH:+:$PYTHONPATH}"
export LD_LIBRARY_PATH="$ROOT/install-mamba/lib:$ENV/lib:/usr/local/cuda-12/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PROJ_DATA="$ENV/share/proj" PROJ_LIB="$ENV/share/proj"
export GDAL_DATA="$ENV/share/gdal" GDAL_DRIVER_PATH="$ENV/lib/gdalplugins"
export GDAL_MEM_ENABLE_OPEN=YES OMP_NUM_THREADS=8 OPENBLAS_NUM_THREADS=1 PYTHONUNBUFFERED=1
export GDAL_CACHEMAX=256
cd "$RUN"
mkdir -p output scratch logs validation quicklooks
"$ENV/bin/python" - "$ROOT" <<'PY'
import sys
from pathlib import Path
from argparse import Namespace
import isce3, nisar
from nisar.workflows import gcov
from nisar.workflows.gcov_runconfig import GCOVRunConfig
for module in [isce3, nisar, gcov]:
    print(module.__file__)
    assert Path(module.__file__).is_relative_to(Path(sys.argv[1])/'install-mamba/packages')
cfg=GCOVRunConfig(Namespace(run_config_path='local-gcov.yaml',log_file=False,restart=True)).cfg
assert cfg['processing']['input_subset']['list_of_frequencies']=={'A':['HH']}
PY
"$ENV/bin/python" sample_disk.py &
SAMPLER=$!
trap 'kill "$SAMPLER" 2>/dev/null || true; wait "$SAMPLER" || true' EXIT
/usr/bin/time -v -o "$RUN/workflow-resources.txt" \
    "$ENV/bin/python" "$ROOT/install-mamba/packages/nisar/workflows/gcov.py" \
    "$RUN/local-gcov.yaml" --restart 2>&1 | tee "$RUN/console.log"
