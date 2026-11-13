#!/usr/bin/env bash
set -euo pipefail

ROOT=/home/foo/JRC/isce3
ENV=/home/foo/micromamba/envs/isce3
RUN=/home/foo/JRC/ds-garden/processed/nisar-20260912-20260924-gpu-wrapped-coherence

export PATH="$ENV/bin:$PATH"
export PYTHONPATH="$ROOT/install-mamba/packages${PYTHONPATH:+:$PYTHONPATH}"
export LD_LIBRARY_PATH="$ROOT/install-mamba/lib:$ENV/lib:/usr/local/cuda-12/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export PROJ_DATA="$ENV/share/proj"
export PROJ_LIB="$PROJ_DATA"
export GDAL_DATA="$ENV/share/gdal"
export GDAL_DRIVER_PATH="$ENV/lib/gdalplugins"
export GDAL_MEM_ENABLE_OPEN=YES
export OMP_NUM_THREADS=8
export OPENBLAS_NUM_THREADS=1
export PYTHONUNBUFFERED=1

cd "$RUN"
nvidia-smi dmon -s pucvmet -d 5 -o DT > "$RUN/gpu-dmon.log" 2>&1 &
MONITOR_PID=$!
cleanup_monitor() {
    kill "$MONITOR_PID" 2>/dev/null || true
    wait "$MONITOR_PID" 2>/dev/null || true
}
trap cleanup_monitor EXIT

/usr/bin/time -v -o "$RUN/workflow-resources.txt" \
    "$ENV/bin/python" "$RUN/run_gpu_coherence.py" "$RUN/gpu-coherence.yaml" \
    2>&1 | tee "$RUN/console.log"
