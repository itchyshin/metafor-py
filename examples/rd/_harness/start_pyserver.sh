#!/bin/bash
# Start the shared Python example server (one process). Needs METADAT_CSV_DIR (folder of metadat CSV exports).
cd "$(dirname "$0")"
WORK=${METAFOR_WORK:-$HOME/metafor-work}   # folder with the sibling checkouts and the R library
PYBIN=${METAFOR_PY:-$HOME/miniconda3/bin/python3}
PYSRC=${METAFOR_PYSRC:-$WORK/metafor-py-m2/src}
export OPENBLAS_NUM_THREADS=1 MPLBACKEND=Agg PYTHONPATH=$PYSRC
exec "$PYBIN" -u pyserver.py > ../_out/pyserver.log 2>&1
