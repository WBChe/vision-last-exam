#!/usr/bin/env bash
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
export OPENBLAS_NUM_THREADS=1
exec "${VLE_PYTHON:-python3}" -B "$here/predict.py" "${VLE_WORKSPACE_DIR:-/workspace}"
