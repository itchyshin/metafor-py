#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Mirror the Python and Julia worktrees (plus the oracle files the tests read) to Totoro.
#
# Usage:  tools/totoro_sync.sh
#
# Uses ONLY the existing SSH ControlMaster socket (BatchMode, no fresh login, no Duo).
# Layout on Totoro:
#   ~/metafor-mirror/py    <- /Users/z3437171/metafor-work/metafor-py-m2
#   ~/metafor-mirror/jl    <- /Users/z3437171/metafor-work/Metafor.jl-m2
#   ~/metafor-mirror/ext/metafor-py/planning/{p5,w1..w6}  <- Dropbox oracle JSON the tests open
# The tests hard-code Mac paths, so after syncing, those paths are rewritten inside the
# MIRROR copies only (*.py, *.jl), including Claude scratchpad paths under /private/tmp, which
# become ~/metafor-mirror/scratch. Nothing on the Mac is changed.
set -euo pipefail

HOST="snakagaw@totoro.biology.ualberta.ca"
SOCK="$HOME/.ssh/cm-snakagaw@totoro.biology.ualberta.ca:22"
SSH=(ssh -o BatchMode=yes -o ControlPath="$SOCK" -o ControlMaster=no)
PY_SRC="/Users/z3437171/metafor-work/metafor-py-m2"
JL_SRC="/Users/z3437171/metafor-work/Metafor.jl-m2"
EXT_SRC="/Users/z3437171/Dropbox/Github Local/metafor-py/planning"
DEST="metafor-mirror"

if ! "${SSH[@]}" -O check "$HOST" 2>/dev/null; then
  echo "Totoro SSH socket is not live ($SOCK). Open it yourself, then re-run." >&2
  exit 2
fi

RSYNC=(rsync -a --delete -e "ssh -o BatchMode=yes -o ControlPath=$SOCK -o ControlMaster=no"
       --exclude .git --exclude docs-port/_build --exclude .venv --exclude __pycache__
       --exclude .pytest_cache)

"${SSH[@]}" "$HOST" "mkdir -p ~/$DEST/py ~/$DEST/jl ~/$DEST/ext/metafor-py/planning"
"${RSYNC[@]}" "$PY_SRC/" "$HOST:$DEST/py/"
"${RSYNC[@]}" "$JL_SRC/" "$HOST:$DEST/jl/"
for d in p5 w1 w2 w3 w4 w5 w6; do
  [ -d "$EXT_SRC/$d" ] || continue
  "${RSYNC[@]}" --exclude '*.png' --exclude '*.pdf' "$EXT_SRC/$d/" "$HOST:$DEST/ext/metafor-py/planning/$d/"
done

# Rewrite Mac paths in the mirror (longest prefixes first).
"${SSH[@]}" "$HOST" bash -s <<'REMOTE'
set -euo pipefail
M="$HOME/metafor-mirror"
find "$M/py" "$M/jl" -type f \( -name '*.py' -o -name '*.jl' \) \
     -exec grep -lE '/Users/z3437171/|/private/tmp/claude-' {} + 2>/dev/null |
  xargs -r sed -i \
    -e "s#/Users/z3437171/Dropbox/Github Local/metafor-py#$M/ext/metafor-py#g" \
    -e "s#/Users/z3437171/metafor-work/metafor-py-m2#$M/py#g" \
    -e "s#/Users/z3437171/metafor-work/Metafor.jl-m2#$M/jl#g" \
    -e "s#/Users/z3437171/metafor-work#$M#g" \
    -e "s#/private/tmp/claude-[0-9]*/[^\"']*/scratchpad#$M/scratch#g"
mkdir -p "$M/scratch/w3-out"
left=$(grep -rlE '/Users/z3437171/|/private/tmp/claude-' "$M/py" "$M/jl" --include='*.py' --include='*.jl' 2>/dev/null | wc -l || true)
echo "Synced to totoro:~/metafor-mirror ($left .py/.jl files still name /Users/ or /private/tmp)."
REMOTE
