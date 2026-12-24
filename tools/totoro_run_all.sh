#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Sync both worktrees to Totoro, run every Python and Julia test suite there, and bring one
# results table back to planning/overnight/TOTORO-TESTS-<time>.md.
#
# Usage:  tools/totoro_run_all.sh            # Python + Julia
#         tools/totoro_run_all.sh --py-only  # Python only
#
# Core budget (Totoro is shared; hard cap 150): suites run 8 at a time with xargs -P 8.
#   Python phase: 8 pytest processes x 1 thread  = 8 cores
#   Julia phase : 8 julia processes  x 4 threads = 32 cores   (phases run one after another)
# OPENBLAS_NUM_THREADS=1 everywhere, all under nice 10. Each suite gets 3600 s (coreutils timeout).
# Cleanup: every remote process carries METAFOR_TOTORO_RUN=<stamp> in its environment. If this
# script is interrupted, or the SSH session drops (a remote watchdog checks every 10 s), all and
# only processes carrying that stamp are killed. Other jobs on the same account are never touched.
# One-time setup it expects (done 2026-11-28): juliaup with Julia 1.13.3, and ~/metafor-mirror/venv
# with the Mac's versions: numpy 2.3.3, scipy 1.16.2, pandas 2.3.3, patsy 1.0.3, pytest.
# Totoro has Python 3.12 only; src/metafor/_rtet.py needs math.fma (3.13+), so an exact
# math.fma shim is put into that venv (and only there) when Python lacks it. The table says so.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
HOST="snakagaw@totoro.biology.ualberta.ca"
SOCK="$HOME/.ssh/cm-snakagaw@totoro.biology.ualberta.ca:22"
SSH=(ssh -o BatchMode=yes -o ControlPath="$SOCK" -o ControlMaster=no)
JULIA_VERSION="1.13.3"
RUN_JL=1; [ "${1:-}" = "--py-only" ] && RUN_JL=0
STAMP="$(date +%Y%m%d-%H%M)"
OUT="$ROOT/planning/overnight/TOTORO-TESTS-$STAMP.md"

t0=$(date +%s)
# One run at a time: a second run's sync would rewrite files under the first run's tests.
busy=$("${SSH[@]}" "$HOST" 'for f in ~/metafor-mirror/runs/*/RUNNING; do [ -f "$f" ] && kill -0 "$(cat "$f")" 2>/dev/null && basename "$(dirname "$f")"; done; true')
if [ -n "$busy" ]; then echo "Another Totoro run is in progress ($busy); not starting." >&2; exit 3; fi
"$HERE/totoro_sync.sh"
remote_stop() {  # interrupted locally: kill this run's processes on Totoro
  "${SSH[@]}" "$HOST" "for p in \$(pgrep -u \$USER); do tr '\\0' '\\n' </proc/\$p/environ 2>/dev/null | grep -qx METAFOR_TOTORO_RUN=$STAMP && kill \$p; done" || true
  exit 130
}
trap remote_stop INT TERM HUP

"${SSH[@]}" "$HOST" "STAMP=$STAMP RUN_JL=$RUN_JL JV=$JULIA_VERSION bash -s" <<'REMOTE'
set -uo pipefail
export METAFOR_TOTORO_RUN="$STAMP"
cleanup() {  # kill every process of this run (matched by the env stamp), except this shell
  for p in $(pgrep -u "$USER"); do
    [ "$p" = "$$" ] || [ "$p" = "$BASHPID" ] && continue
    tr '\0' '\n' <"/proc/$p/environ" 2>/dev/null | grep -qx "METAFOR_TOTORO_RUN=$STAMP" && kill "$p" 2>/dev/null
  done
}
trap 'cleanup; exit 130' HUP INT TERM
sshd=$$; while sshd=$(ps -o ppid= -p "$sshd" | tr -d ' '); [ -n "$sshd" ] && [ "$sshd" != 1 ]; do
  case "$(ps -o comm= -p "$sshd")" in sshd*) break;; esac; done
( while kill -0 "$sshd" 2>/dev/null; do sleep 10; done; kill -TERM $$ ) &
WD=$!
M="$HOME/metafor-mirror"; R="$M/runs/$STAMP"; mkdir -p "$R/logs"
echo $$ >"$R/RUNNING"
SHIM=""
if ! "$M/venv/bin/python" -c "import math; math.fma" 2>/dev/null; then
  SP=$("$M/venv/bin/python" -c "import sysconfig; print(sysconfig.get_paths()['purelib'])")
  cat >"$SP/metafor_fma_shim.py" <<'SHIMPY'
# Test-mirror only: exact math.fma for Python < 3.13 (correctly rounded via Fraction).
import math
if not hasattr(math, "fma"):
    from fractions import Fraction
    def fma(x, y, z):
        x, y, z = float(x), float(y), float(z)
        if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(z)):  # CPython 3.13 rules
            if x != x or y != y or z != z:
                return math.nan
            p = z if math.isfinite(x) and math.isfinite(y) else x * y + z
            if p != p:
                raise ValueError("invalid operation in fma")
            return p
        r = Fraction(x) * Fraction(y) + Fraction(z)
        if r == 0:  # IEEE: -0 only when x*y and z are both negative zero
            neg = (math.copysign(1, x) * math.copysign(1, y) < 0) and z == 0 and math.copysign(1, z) < 0
            return -0.0 if neg and (x == 0 or y == 0) else 0.0
        return float(r)
    math.fma = fma
SHIMPY
  echo "import metafor_fma_shim" >"$SP/metafor_fma_shim.pth"
  SHIM="yes"
fi
export SHIM
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export JULIA_NUM_THREADS=4 JULIA_PKG_OFFLINE=true MPLBACKEND=Agg
export PATH="$HOME/.juliaup/bin:$PATH" R JV M

py_one() {  # $1 = test file relative to py/
  local tag; tag="py_$(echo "${1#tests/}" | tr / _ | sed 's/\.py$//')"
  local s; s=$(date +%s.%N)
  ( cd "$M/py" && PYTHONPATH="$M/py/src" timeout 3600 nice -n 10 "$M/venv/bin/python" -m pytest "$1" \
      -q -p no:cacheprovider --junitxml="$R/logs/$tag.xml" -o junit_family=xunit2 ) \
      >"$R/logs/$tag.log" 2>&1
  echo "rc=$? secs=$(echo "$(date +%s.%N) - $s" | bc)" >"$R/logs/$tag.meta"
}
jl_one() {  # $1 = test file relative to jl/
  local tag; tag="jl_$(basename "$1" .jl | sed 's/^runtests_//')"
  [ "$1" = test/runtests.jl ] && tag=jl_test_runtests
  [ "$1" = test/dependent.jl ] && tag=jl_test_dependent
  local s; s=$(date +%s.%N)
  ( cd "$M/jl" && timeout 3600 nice -n 10 julia +"$JV" --project=. --startup-file=no -e '
using Test
const _SUITE = ARGS[1]; empty!(ARGS)
counts = try
    ts = @testset "suite" begin
        Base.include(Main, _SUITE)
    end
    c = Test.get_test_counts(ts)
    (c.passes + c.cumulative_passes, c.fails + c.cumulative_fails,
     c.errors + c.cumulative_errors, c.broken + c.cumulative_broken)
catch e
    e isa Test.TestSetException ? (e.pass, e.fail, e.error, e.broken) : rethrow()
end
println("\nRUN_ALL_RESULT ", join(counts, " "))' "$M/jl/$1" ) >"$R/logs/$tag.log" 2>&1
  echo "rc=$? secs=$(echo "$(date +%s.%N) - $s" | bc)" >"$R/logs/$tag.meta"
}
export -f py_one jl_one

p0=$(date +%s)
( cd "$M/py" && ls tests/test_*.py tests/port/test_*.py ) | xargs -P 8 -I{} bash -c 'py_one "$@"' _ {}
echo "py_wall=$(( $(date +%s) - p0 ))" >"$R/wall"
if [ "$RUN_JL" = 1 ] && command -v julia >/dev/null; then
  j0=$(date +%s)
  ( cd "$M/jl" && ls test/runtests.jl test/port/runtests_*.jl ) |  # same list as test/port/run_all.jl
    xargs -P 8 -I{} bash -c 'jl_one "$@"' _ {}
  echo "jl_wall=$(( $(date +%s) - j0 ))" >>"$R/wall"
fi

"$M/venv/bin/python" - "$R" <<'PY'
import os, sys, re, xml.etree.ElementTree as ET
from pathlib import Path
R = Path(sys.argv[1]); rows = {"py": [], "jl": []}
for meta in sorted((R / "logs").glob("*.meta")):
    tag = meta.stem; lang = tag[:2]
    m = dict(kv.split("=") for kv in meta.read_text().split())
    rc, secs = int(m["rc"]), float(m["secs"]); note = ""
    p = f = s = 0
    if lang == "py":
        try:
            root = ET.parse(meta.with_suffix(".xml")).getroot()
            ts = root if root.tag == "testsuite" else root.find("testsuite")
            t, fl, er, s = (int(ts.get(k, 0)) for k in ("tests", "failures", "errors", "skipped"))
            p, f = t - fl - er - s, fl + er
            if er: note = f"{er} error(s)"
        except Exception:
            f, note = 1, "no result, see log"
    else:
        hit = re.findall(r"RUN_ALL_RESULT (\d+) (\d+) (\d+) (\d+)", meta.with_suffix(".log").read_text(errors="replace"))
        if hit:
            p, fl, er, s = map(int, hit[-1]); f = fl + er
            if er: note = f"{er} error(s)"
        else:
            f, note = 1, "no result, see log"
    if rc == 124: note = (note + "; " if note else "") + "timed out (3600 s)"
    rows[lang].append((tag[3:], p, f, s, secs, note))
wall = dict(l.split("=") for l in (R / "wall").read_text().split())
out = [f"# Totoro test run {R.name}", "",
       "Run by `tools/totoro_run_all.sh` on totoro (8 suites at a time; Python 1 thread, Julia 4 threads).",
       f"Mirror: `~/metafor-mirror`, logs: `{R}/logs`.",
       "Python " + sys.version.split()[0] + "; numpy/scipy/pandas = Mac versions (2.3.3/1.16.2/2.3.3).",
       *(["**math.fma shim active** (Totoro Python < 3.13; src/metafor/_rtet.py needs 3.13)."] if os.environ.get("SHIM") else []),
       ""]
for lang, title in (("py", "Python"), ("jl", "Julia")):
    if not rows[lang]: continue
    out += [f"## {title} (wall {wall.get(lang + '_wall', '?')} s)", "",
            "| suite | passed | failed | skipped | seconds | note |", "|---|---:|---:|---:|---:|---|"]
    for r in rows[lang]:
        out.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]:.1f} | {r[5]} |")
    tot = [sum(r[i] for r in rows[lang]) for i in (1, 2, 3)]
    bad = sum(1 for r in rows[lang] if r[2])
    out += [f"| **total ({len(rows[lang])} suites, {bad} with failures)** | {tot[0]} | {tot[1]} | {tot[2]} | | |", ""]
out.append('"failed" counts failed tests plus errors; Julia "skipped" counts broken/skipped tests.')
(R / "TABLE.md").write_text("\n".join(out) + "\n")
PY
kill $WD 2>/dev/null
rm -f "$R/RUNNING"
REMOTE

trap - INT TERM HUP
mkdir -p "$(dirname "$OUT")"
rsync -a -e "ssh -o BatchMode=yes -o ControlPath=$SOCK -o ControlMaster=no" \
  "$HOST:metafor-mirror/runs/$STAMP/TABLE.md" "$OUT"
echo "Total wall time incl. sync: $(( $(date +%s) - t0 )) s" >>"$OUT"
cat "$OUT"
echo "Saved: $OUT"
