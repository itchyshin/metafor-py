#!/bin/bash
cd "$1"; L=$2; mkdir -p $L
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
PY="/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python"
(cd docs-port && PYTHONPATH=../src "$PY" fresh_records.py --write) > $L/fr.log 2>&1; echo "fresh_records $?" > $L/exit.txt
PYTHONPATH=src "$PY" docs-port/gen.py > $L/gen.log 2>&1; echo "gen $?" >> $L/exit.txt
(cd docs-port && PYTHONPATH=../src "$PY" -m sphinx -b html -E -a -W --keep-going source _build/html) > $L/sphinx.log 2>&1; echo "sphinx $?" >> $L/exit.txt
PYTHONPATH=src "$PY" docs-port/check.py > $L/check.log 2>&1; echo "check $?" >> $L/exit.txt
echo done >> $L/exit.txt
