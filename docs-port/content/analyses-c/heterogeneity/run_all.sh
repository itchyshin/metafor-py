#!/bin/bash
# Regenerates everything for this page, one process at a time. Run from this folder: bash run_all.sh
cd "$(dirname "$0")"
WORK=${METAFOR_WORK:-$HOME/metafor-work}   # folder with the sibling checkouts and the R library
PYBIN=${METAFOR_PY:-$HOME/miniconda3/bin/python3}
PYSRC=${METAFOR_PYSRC:-$WORK/metafor-py-m2/src}
export OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1
export PATH=$HOME/.juliaup/bin:$PATH
PY=$PYBIN
SRC=$PYSRC
JL=$WORK/Metafor.jl-m2
Rscript heterogeneity.R 2>&1 | grep -v -i "warning\|loading\|^$\|introduction\|metafor"
PYTHONPATH=$SRC $PY -B heterogeneity.py
julia --project=$JL heterogeneity.jl
$PY -B compare.py | tail -1
$PY -B check_display.py $SRC $JL $WORK/Rlib-5.3-4
$PY -B build_pages.py
