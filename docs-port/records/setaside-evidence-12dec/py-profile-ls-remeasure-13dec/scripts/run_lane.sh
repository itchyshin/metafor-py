#!/bin/bash
export R_LIBS_SITE= R_LIBS=<R library with metafor 5.3-4> OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 JULIA_NUM_THREADS=1
cd "<this folder>/out"
echo "[$(date +%T)] seed0" >> run.log
JREL=0 JSEED=0 Rscript "<this folder>/scripts/rp.R" >> run.log 2>&1
for s in $(seq 1 20); do JREL=1e-12 JSEED=$s Rscript "<this folder>/scripts/rp.R" >> run.log 2>&1; done
echo "[$(date +%T)] done" >> run.log
