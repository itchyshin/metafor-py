#!/bin/bash
# Run the three scripts one after another (one process at a time) from this folder.
cd "$(dirname "$0")"
WORK=${METAFOR_WORK:-$HOME/metafor-work}   # folder with the sibling checkouts and the R library
PYBIN=${METAFOR_PY:-$HOME/miniconda3/bin/python3}
PYSRC=${METAFOR_PYSRC:-$WORK/metafor-py-m2/src}
export OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
p=influence
R_LIBS=$WORK/Rlib-5.3-4 Rscript "$p-r.R" 2>&1 | grep -v -i "warning\|unusually\|Maybe SEs"
PYTHONPATH=$PYSRC $PYBIN -B "$p-py.py" 2>&1 | grep -v -i "warn\|unusually\|Maybe SEs"
JULIA_LOAD_PATH="@:@stdlib:${FIGENV:?set FIGENV to an environment holding CairoMakie}" ~/.juliaup/bin/julia --project=$WORK/Metafor.jl-m2 "$p-jl.jl" 2>&1 | grep -v -i "warn\|unusually\|Maybe SEs\|^[│└┌]"
