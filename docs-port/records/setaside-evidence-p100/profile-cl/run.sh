#!/bin/bash
# The four "cl" rows of profile() that the argsweep lane did not run ("needs a cluster object"), each with its (defaults) row.  run_r.R, run_py.py, compare.py, trace-lib.R, data.json, TOLERANCE.md: unchanged copies of
# the argsweep harness.  R side: ./run.sh r      Python side: SRC=<source root> ./run.sh py
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg PYTHONHASHSEED=0 LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8
if [ "$1" = "r" ]; then
  export R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4
  Rscript run_r.R > run_r.log 2>&1 && JITTER=1 Rscript run_r.R > run_r_jitter.log 2>&1
else
  H=${SRC:?source root}; D=$PWD
  (cd "$H" && PYTHONPATH=$H/src /Users/z3437171/miniconda3/bin/python3 -B "$D/run_py.py" > "$D/run_py.log" 2>&1)
  /Users/z3437171/miniconda3/bin/python3 -B compare.py > compare.log 2>&1
fi
