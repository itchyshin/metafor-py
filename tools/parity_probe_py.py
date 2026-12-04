#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Probe the live Python port for the parity manifest (Rose guards 1 and 2).

Writes
  parity/probe_py_names.tsv  name, exists, args, varkw   for every name in parity/port_names.txt
  parity/probe_py_smoke.tsv  one generic-by-class call per row of parity/r_smoke.tsv (tests/parity/smoke_lib.py)

Run from the repo root with the package on the path:
  OPENBLAS_NUM_THREADS=1 PYTHONPATH=src <venv python> tools/parity_probe_py.py
"""
import inspect
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests", "parity"))
PARITY = os.path.join(ROOT, "parity")

import metafor as mf  # noqa: E402
import smoke_lib  # noqa: E402

SMOKE_COLS = ["generic", "class", "outcome", "error_type", "error", "print_ok", "print_note", "decision",
              "other_names", "seconds"]


def field(s):
    return str(s).replace("\t", " ").replace("\n", " ").replace("\r", " ")


def _sig_args(obj):
    args, varkw = [], False
    try:
        for p in inspect.signature(obj).parameters.values():
            if p.kind in (p.VAR_KEYWORD, p.VAR_POSITIONAL):
                varkw = True
            else:
                args.append(p.name)
    except (TypeError, ValueError):
        varkw = True
    return args, varkw


def _internal_index():
    """Functions defined in metafor submodules, by name (the implementations public dispatchers call)."""
    idx = {}
    for mname, mod in list(sys.modules.items()):
        if not (mname == "metafor" or mname.startswith("metafor.")) or mod is None:
            continue
        for n, obj in vars(mod).items():
            if inspect.isfunction(obj) and getattr(obj, "__module__", "") == mname:
                idx.setdefault(n, []).append(obj)
    return idx


def probe_names():
    names = [n.strip() for n in open(os.path.join(PARITY, "port_names.txt")) if n.strip()]
    idx = _internal_index()
    rows = []
    for n in names:
        obj = getattr(mf, n, None) if not n.startswith("_") else None
        exists = obj is not None and callable(obj)
        args, varkw = [], False
        if exists:
            try:
                sig = inspect.signature(obj)
                for p in sig.parameters.values():
                    if p.kind in (p.VAR_KEYWORD, p.VAR_POSITIONAL):
                        varkw = True
                    else:
                        args.append(p.name)
            except (TypeError, ValueError):
                varkw = True
        internal = set()
        for f in idx.get(n, []) + idx.get("_" + n, []):
            internal.update(_sig_args(f)[0])
        rows.append([n, "yes" if exists else "no", ",".join(args), "yes" if varkw else "no",
                     ",".join(sorted(internal))])
    with open(os.path.join(PARITY, "probe_py_names.tsv"), "w") as fh:
        fh.write("name\texists\targs\tvarkw\tinternal_args\n")
        for r in rows:
            fh.write("\t".join(field(x) for x in r) + "\n")
    return len(rows), sum(r[1] == "yes" for r in rows)


def probe_smoke():
    with open(os.path.join(PARITY, "r_smoke.tsv")) as fh:
        lines = fh.read().splitlines()
    hdr = lines[0].split("\t")
    out = []
    for ln in lines[1:]:
        r = dict(zip(hdr, ln.split("\t")))
        t0 = time.time()
        res = smoke_lib.run_row(r["generic"], r["class"])
        res["seconds"] = "%.2f" % (time.time() - t0)
        out.append(res)
    with open(os.path.join(PARITY, "probe_py_smoke.tsv"), "w") as fh:
        fh.write("\t".join(SMOKE_COLS) + "\n")
        for res in out:
            fh.write("\t".join(field(res.get(c, "")) for c in SMOKE_COLS) + "\n")
    return len(out), sum(r["outcome"] == "ok" for r in out)


if __name__ == "__main__":
    t0 = time.time()
    print("names: %d probed, %d exist" % probe_names())
    if "--names-only" not in sys.argv:
        print("smoke: %d rows, %d ok" % probe_smoke())
    print("%.1f s" % (time.time() - t0))
