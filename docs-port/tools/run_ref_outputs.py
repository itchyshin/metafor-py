#!/usr/bin/env python3
"""Run every example shown on a reference page, statement by statement, and store what each statement prints.

    python docs-port/gen.py                                   # writes docs-port/_build/ref-example-codes.json (hash -> code)
    python docs-port/tools/run_ref_outputs.py [--jobs N] [--only HASH ...]
    python docs-port/gen.py                                   # the pages now label each printed result with its call

For each code a fresh Python process runs the top-level statements one after the other in one namespace and captures the
standard output of each (one thread, MPLBACKEND=Agg, PYTHONPATH=src, an empty working folder).  The result is
docs-port/outputs/ref/<hash>.json: {"segments": [{"src": statement, "out": text}, ...], "returncode", "seconds", "python"}.
Nothing is typed: gen.py uses a .json only when its pieces put together are exactly the stored outputs/ref/<hash>.txt,
and shows the stored text whole otherwise.  This script never writes a .txt.  It prints a summary and status.tsv lines.
"""
import concurrent.futures
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent
CODES = DOCS / "_build" / "ref-example-codes.json"
OUT = DOCS / "outputs" / "ref"

DRIVER = r'''
import ast, contextlib, io, json, sys
path, dest = sys.argv[1], sys.argv[2]
src = open(path, encoding="utf-8").read()
tree = ast.parse(src)
g = {"__name__": "__main__", "__file__": path}
segs, err = [], None
for node in tree.body:
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(ast.Module([node], []), path, "exec"), g)
    except BaseException as e:      # the statement stopped: keep what was printed, and stop as a plain run would
        err = "%s: %s" % (type(e).__name__, e)
    segs.append({"src": ast.get_source_segment(src, node), "out": buf.getvalue()})
    if err:
        break
json.dump({"segments": segs, "error": err}, open(dest, "w", encoding="utf-8"))
sys.exit(1 if err else 0)
'''


def run_one(item):
    h, code = item
    with tempfile.TemporaryDirectory(prefix="refout-") as td:
        td = Path(td)
        (td / "driver.py").write_text(DRIVER, encoding="utf-8")
        (td / "example.py").write_text(code + "\n", encoding="utf-8")
        cwd = td / "cwd"
        cwd.mkdir()
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
                   MPLBACKEND="Agg", PYTHONPATH=str(DOCS.parent / "src"))
        env.pop("METADAT_CSV_DIR", None)
        t0 = time.time()
        try:
            r = subprocess.run([sys.executable, str(td / "driver.py"), str(td / "example.py"), str(td / "res.json")], cwd=cwd, env=env,
                               capture_output=True, text=True, timeout=1100)
            rc = r.returncode
        except subprocess.TimeoutExpired:
            rc = -99
        secs = round(time.time() - t0, 1)
        res = json.loads((td / "res.json").read_text(encoding="utf-8")) if (td / "res.json").exists() else {"segments": [], "error": "no result"}
    res.update(returncode=rc, seconds=secs, python=sys.version.split()[0])
    joined = "".join(s["out"] for s in res["segments"]).rstrip()
    txt = OUT / f"{h}.txt"
    same = txt.exists() and txt.read_text().rstrip() == joined
    if rc == 0:
        (OUT / f"{h}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return h, rc, secs, ("same" if same else ("no-txt" if not txt.exists() else "differs")), res.get("error")


def main():
    args = sys.argv[1:]
    jobs = 1
    if "--jobs" in args:
        i = args.index("--jobs")
        jobs = int(args[i + 1])
        del args[i:i + 2]
    only = None
    if "--only" in args:
        i = args.index("--only")
        only = set(args[i + 1:])
        del args[i:]
    codes = json.loads(CODES.read_text(encoding="utf-8"))
    items = [(h, c) for h, c in sorted(codes.items()) if only is None or h in only]
    tally = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        for h, rc, secs, state, err in ex.map(run_one, items):
            key = state if rc == 0 else "stopped"
            tally[key] = tally.get(key, 0) + 1
            print(f"{h}\t{rc}\t{secs}\t{state}\t{err or ''}", flush=True)
    print(f"{len(items)} example codes; " + ", ".join(f"{k}: {v}" for k, v in sorted(tally.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
