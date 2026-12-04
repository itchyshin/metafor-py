#!/bin/bash
# Run every examples/rd script: first all Python scripts in one Python session, then all Julia scripts in one Julia
# session (one process at a time), then compare with R. METADAT_CSV_DIR is needed only for mtcars.csv (matreg pages).
set -u
H=$(cd "$(dirname "$0")" && pwd)
RD=$(dirname "$H"); JL=${METAFOR_JL:-${METAFOR_WORK:-$HOME/metafor-work}/Metafor.jl-m2}
mkdir -p "$RD/_out/queue/py" "$RD/_out/queue/jl"; rm -f "$RD/_out/queue/"*/* "$RD/_out/py/"*.tsv "$JL/examples/rd/_out/jl/"*.tsv
T=$(cd "$RD/_r_outputs/src" && ls *.R | sed 's/\.R$//')
"$H/start_pyserver.sh" & PY=$!
"$H/run.sh" py $T > "$RD/_out/run-py.log" 2>&1
kill $PY 2>/dev/null; pkill -f "[p]yserver[.]py"
(cd "$JL" && OPENBLAS_NUM_THREADS=1 JULIA_NUM_THREADS=2 GKSwstype=nul exec julia --project=. examples/rd/_harness/jlserver.jl > "$RD/_out/jlserver.log" 2>&1) & JLP=$!
"$H/run.sh" jl $T > "$RD/_out/run-jl.log" 2>&1
kill $JLP 2>/dev/null; pkill -f "[j]lserver[.]jl"
python3 "$H/compare.py" > "$RD/_out/compare-summary.txt"
echo "py not OK: $(grep '^===' "$RD/_out/run-py.log" | grep -vc ' OK ')  jl not OK: $(grep '^===' "$RD/_out/run-jl.log" | grep -vc ' OK ')"
