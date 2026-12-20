#!/bin/bash
# The three harness copies of py-port-ls-19dec, rerun on the export of 4465222c.  Python side and comparer only; stored R results, specs and tolerances unchanged.
B=/Users/z3437171/local-scratch/lanes/py-p100-a
S="/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w5/py-port-ls-19dec/harness-copies"
mkdir -p "$B/hc"
for k in argsweep-club argsweep-vi0 fits-predict-vcov; do
  cp -Rn "$S/$k" "$B/hc/"
  echo "== $k"
  SRC="$B/head" bash "$B/hc/$k/run.sh" py; echo "exit $?"
  tail -8 "$B/hc/$k/compare.log"
done
