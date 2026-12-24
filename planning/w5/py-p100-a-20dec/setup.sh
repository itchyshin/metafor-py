#!/bin/bash
# new lane copies (APFS clones) of the lane each record was last run from; old outputs moved to prev/; only hard-coded worktree paths repointed at the export
set -e
W5="/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w5"
B=/Users/z3437171/local-scratch/lanes/py-p100-a
L=$B/lanes; H=$B/head
D=docs-wire-py-14dec
for pr in escalc:$D/escalc rt:$D/rt bt:$D/bt infl:$D/infl pl:$D/pl pd:$D/pd pf:$D/pf fits:$D/fits as:$D/as oe:$D/oe \
  helpers:py-helpers-reshape-r14 plots:py-plots-r14 dm:py-deltamethod-r14 rc:py-rcontainers-r4-13dec/py-w2-r-containers ma:py-measure-attr-r14 pb:py-progbar-r14 ln:py-lastnames-r14 rj:py-regrid-joint-r16 \
  pc:py-predict-confint-allclasses-r14 ri:py-resid-influence-allclasses-r14 mh:py-mh-methods-r14 gl:py-glmm-links-r14 us:py-rarray-mv-update-r2-12dec/py-update-simulate-allclasses \
  ps:py-printers-selperm-r14 wp5:py-wp5-r14 aw:py-funnel-profile-r2-12dec/argsweep qr:py-qqnorm-radial-r15 rp:py-profile-family-postfix-13dec/rp; do
  k=${pr%%:*}; s="$W5/${pr#*:}"; d="$L/$k"
  [ -e "$d" ] && continue
  mkdir -p "$d/prev"
  for f in "$s"/*; do
    n=$(basename "$f")
    [ -d "$f" ] && continue
    case $n in out-py*) cp -c "$f" "$d/prev/$n"; continue;; compare-details*|compare-print*|classify-details*|classification*|FAILING-IDS.txt) cp -c "$f" "$d/prev/$n"; continue;; esac
    if [ $(stat -f %z "$f") -gt 104857600 ]; then ln -s "$f" "$d/$n"; else cp -c "$f" "$d/$n"; fi
    case $n in record*.json) cp -c "$f" "$d/prev/$n";; esac
  done
  echo "${pr#*:}" > "$d/SOURCE-LANE.txt"
done
# later harness repairs, as used for the records read now
cp "$W5/py-mvopt-16dec/rt-harness/run_py.dist-fix.py" $L/rt/run_py.py
cp "$W5/py-l1-16dec/lane-wp5/cases_more.py" $L/wp5/cases_more.py
cp "$W5/py-r21-16dec/lanes/infl/run_influence_exactinputs.py" $L/infl/run_influence.py
cp "$W5/py-r21-16dec/lanes/infl/make_record_exactinputs.py" $L/infl/make_record.py
cp "$W5/py-e2-16dec/scripts/aw-spec-with-gosh-cl-row.json" $L/aw/spec.json
cp "$W5/py-e2-16dec/scripts/make_record.pd.e2.py" $L/pd/make_record.py
cp "$W5/py-e2-16dec/scripts/make_record.pl.e2.py" $L/pl/make_record.py
for f in $L/*/*.py; do
  [ -L "$f" ] && continue
  for old in /Users/z3437171/metafor-work/metafor-py-m2 /Users/z3437171/metafor-work/docs-wire-py-14dec/head; do
    if grep -q "$old" "$f"; then sed -i '' "s#$old#$H#g" "$f"; echo "path edit ${f#$L/} ($old)" >> $B/SCRIPT-EDITS.txt; fi
  done
done
grep -l "planning/w4\|/Dropbox/" $L/*/*.py || true
