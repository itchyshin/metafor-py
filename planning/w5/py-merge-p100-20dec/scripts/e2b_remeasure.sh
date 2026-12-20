#!/bin/bash
# py-merge-p100-20dec: the package side of the E2b evidence (negexp_package.py, negexp_scale_package.py, profile_package.py of records/setaside-evidence-19dec/), run again at the merge head on copies of the
# two evidence folders (the folders on file are not touched).  Output: <out>/{negexp-package.tsv, negexp-scale-package.tsv, profile-package.tsv}.  Usage: e2b_remeasure.sh <repo root> <work dir> <out dir>
set -e
R=$1; WK=$2; OUT=$3; mkdir -p "$WK" "$OUT"
PY=/Users/z3437171/miniconda3/bin/python3      # the stack of the E2b evidence (Python 3.13.2, NumPy 2.3.3, SciPy 1.16.2)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLBACKEND=Agg PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$R/src"
unset METAFOR_MV_RLINALG METAFOR_GLM_VECLIB METAFOR_GLMM_EXACT
cp -R "$R/docs-port/records/setaside-evidence-19dec/negexp" "$WK/negexp"; cp -R "$R/docs-port/records/setaside-evidence-19dec/profile-r1" "$WK/profile-r1"
(cd "$WK/negexp" && "$PY" -B negexp_package.py && "$PY" -B negexp_scale_package.py)
(cd "$WK/profile-r1" && "$PY" -B profile_package.py "$WK/profile-r1/profile-package.tsv")
cp "$WK/negexp/negexp-package.tsv" "$WK/negexp/negexp-scale-package.tsv" "$WK/profile-r1/profile-package.tsv" "$OUT/"
