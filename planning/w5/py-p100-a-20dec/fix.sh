#!/bin/bash
# repairs of the rerun: missing side files, the aw spec, the add-on path for escalc (conv_fivenum qe), lane-folder path in the reporter text
B=/Users/z3437171/local-scratch/lanes/py-p100-a; L=$B/lanes; H=$B/head
W5="/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w5"
MC=/Users/z3437171/miniconda3/bin/python3
VE="/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MPLBACKEND=Agg LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
export R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4
step(){ local d=$1 py=$2 sc=$3; (cd "$H" && "$py" -B "$d/$sc" > "$d/${sc%.py}.log" 2>&1); echo "  $(basename $d) $sc exit $?"; }
export PYTHONPATH=$H/src
cp "$W5/docs-wire-py-15dec-c/infl/exact-influence.json" $L/infl/
mkdir -p $L/py-glmm-links $L/rt $L/py-w2-options-emm-reporter
cp -R "$W5/py-glmm-links/first-compare" $L/py-glmm-links/
cp -R "$W5/py-w2-result-types/first-compare" $L/rt/
cp -R "$W5/py-w2-options-emm-reporter/first-compare" $L/py-w2-options-emm-reporter/
step $L/gl $MC make_record.py
step $L/rt "$VE" make_record.py
step $L/oe $MC make_record.py
sed -i '' "s|$L/ln/|$W5/py-lastnames-r2/|g" $L/ln/out-py.json
step $L/ln $MC compare.py; step $L/ln $MC jitter_check.py; step $L/ln $MC make_record.py
cp "$W5/py-funnel-profile-r2-12dec/argsweep/spec.json" $L/aw/spec.json
$MC - "$L/aw/out-py.json" <<'PY'
import json,sys
p=sys.argv[1]; d=json.load(open(p))
k='results' if isinstance(d,dict) and 'results' in d else ('rows' if isinstance(d,dict) and 'rows' in d else None)
r=d[k] if k else d
if isinstance(r,list): r=[x for x in r if x['id']!='gosh.rma/g6/cl']
else: r.pop('gosh.rma/g6/cl')
if k: d[k]=r
else: d=r
json.dump(d,open(p,'w'))
PY
step $L/aw $MC compare.py; step $L/aw $MC classify.py; step $L/aw $MC make_record.py
PYTHONPATH=$H/src:$H/addons/estmeansd/src
for s in run_py.py compare.py make_record.py; do step $L/escalc "$VE" $s; done
export PYTHONPATH=$H/src
step $L/infl $MC run_print_py.py
OUTPY=$L/infl/out-py-influence.json HARNESS_EXACT=vc; export OUTPY HARNESS_EXACT; step $L/infl $MC run_influence.py
OUTPY=$L/infl/out-py-bias.json HARNESS_EXACT=yearc; export OUTPY HARNESS_EXACT; step $L/infl $MC run_bias.py
unset OUTPY HARNESS_EXACT
step $L/infl $MC make_record.py
