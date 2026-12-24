#!/bin/bash
# run.sh key [key ...] : Python side of each lane copy on the export of 4465222c. Stored R results, specs, tolerances, comparers unchanged. One job, one thread.
B=/Users/z3437171/local-scratch/lanes/py-p100-a; L=$B/lanes; H=$B/head
MC=/Users/z3437171/miniconda3/bin/python3
VE="/Users/z3437171/Dropbox/Github Local/metafor-py/.venv/bin/python"
unset METAFOR_MV_RLINALG
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 JULIA_NUM_THREADS=1 MPLBACKEND=Agg LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
export R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4
LOG=$B/logs/RUN-LOG.txt
step(){ local d=$1 py=$2 sc=$3; shift 3; [ -f "$d/$sc" ] || return 0; local t0=$(date +%s)
  (cd "$H" && "$py" -B "$d/$sc" "$@" > "$d/${sc%.py}.log" 2>&1); local e=$?
  echo "  $(basename $d) $sc exit $e ($(( $(date +%s) - t0 )) s)" >> "$LOG"; return 0; }
for k in "$@"; do
  d="$L/$k"; echo "$(date '+%F %T') START $k" >> "$LOG"; export PYTHONPATH=$H/src
  case $k in
    rt)          for s in run_py.py compare.py jitter_check.py make_record.py; do step "$d" "$VE" $s; done;;
    infl)        OUTPY=$d/out-py-influence.json HARNESS_EXACT=vc step "$d" $MC run_influence.py
                 OUTPY=$d/out-py-bias.json HARNESS_EXACT=yearc step "$d" $MC run_bias.py
                 for s in run_print_py.py make_record.py; do step "$d" $MC $s; done;;
    pf)          export PYTHONPATH=$H/src:$H/addons/estmeansd/src; for s in run_py.py compare.py classify.py make_record.py; do step "$d" "$VE" $s; done;;
    rp)          for s in run_py.py compare.py make_record.py; do step "$d" "$VE" $s; done;;
    helpers)     for s in run_a.py run_b_py.py compare_b.py make_record.py; do step "$d" $MC $s; done;;
    plots)       for s in run_plots.py make_record.py; do step "$d" $MC $s; done;;
    oe|ln)       for s in run_py.py compare.py jitter_check.py make_record.py; do step "$d" $MC $s; done;;
    *)           for s in run_py.py compare.py classify.py make_record.py; do step "$d" $MC $s; done;;
  esac
  echo "$(date '+%F %T') END $k" >> "$LOG"
done
echo ALL-DONE >> "$LOG"
