#!/bin/bash
# Run the twelve scripts one after another (one process at a time) from this folder.
cd "$(dirname "$0")"
WORK=${METAFOR_WORK:-$HOME/metafor-work}   # folder with the sibling checkouts and the R library
PYBIN=${METAFOR_PY:-$HOME/miniconda3/bin/python3}
PYSRC=${METAFOR_PYSRC:-$WORK/metafor-py-m2/src}
export OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
for p in "$@"; do
  Rscript "$p-r.R" 2>&1 | grep -v -i "warning\|unusually\|Maybe SEs"
  PYTHONPATH=$PYSRC $PYBIN -B "$p-py.py" 2>&1 | grep -v -i "warn\|unusually\|Maybe SEs"
  julia --project=$WORK/Metafor.jl-m2 "$p-jl.jl" 2>&1 | grep -v -i "warn\|unusually\|Maybe SEs\|^[│└┌]"
done
