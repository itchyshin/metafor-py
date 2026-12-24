#!/bin/bash
# usage: run.sh py|jl <topic> [topic ...]   -- queue example scripts on the shared server and print their logs
L=$1; shift
H=$(cd "$(dirname "$0")" && pwd); PYRD=$(dirname "$H")
JLRD=${METAFOR_JL:-${METAFOR_WORK:-$HOME/metafor-work}/Metafor.jl-m2}/examples/rd
Q=$PYRD/_out/queue/$L
if [ "$L" = py ]; then D=$PYRD; X=py; else D=$JLRD; X=jl; fi
for t in "$@"; do
  id="$t.$$"; rm -f "$Q/$id.done"; echo "$D/$t.$X" > "$Q/$id.tmp"; mv "$Q/$id.tmp" "$Q/$id.req"
  n=0; while [ ! -f "$Q/$id.done" ]; do sleep 0.5; n=$((n+1)); [ $n -gt 2400 ] && { echo "TIMEOUT $t"; break; }; done
  echo "=== $t: $(cat "$Q/$id.done" 2>/dev/null)"; tail -c 4000 "$Q/$id.log" 2>/dev/null; rm -f "$Q/$id.log" "$Q/$id.done"
done
