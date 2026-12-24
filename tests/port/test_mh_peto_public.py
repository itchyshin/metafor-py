# SPDX-License-Identifier: GPL-2.0-or-later
"""Follow-up: leave1out / cumul / rstudent / rstandard on fits from the PUBLIC rma_mh() / rma_peto().

Real-R oracle (metafor 5.3-4): planning/w4/oracle-w4-mhpeto.json, made by planning/w4/make-w4-mhpeto.R on simulated and
made-up 2x2 tables (inputs stored in the oracle).  Regression for the bug where these functions returned NaN for every row
because the public fit stored only `level` (alpha), so the refit with `level_arg` failed silently.
Default tolerance rtol 1e-10, atol 1e-12.  Writes planning/w4/py-w4-mhpeto.json; compares with jl-w4-mhpeto.json if present.
"""
import json
import os

import numpy as np

import metafor as mf

import oracle_paths as _op  # noqa: E402
BASE = _op.here("oracle_methods", "")
with open(BASE + "oracle-w4-mhpeto.json") as fh:
    _O = json.load(fh)
CASES = _O["cases"]
INP = _O["inputs"]
RTOL, ATOL = 1e-10, 1e-12
_OUT = {}


def _arr(v):
    if v is None:
        return np.array([np.nan])
    return np.array([np.nan if z is None else z for z in (v if isinstance(v, list) else [v])], dtype=float)


def _run(c):
    t = INP[c["tab"]]
    cells = {k: _arr(t[k]) for k in ("ai", "bi", "ci", "di")}
    a = {k: (v[0] if isinstance(v, list) and len(v) == 1 else v) for k, v in (c["args"] or {}).items()}
    if c["ctor"] == "rma.mh":
        fit = mf.rma_mh(**cells, **a)
    else:
        fit = mf.rma_peto(**cells, **a)
    fa = {k: (v[0] if isinstance(v, list) and len(v) == 1 else v) for k, v in (c["fargs"] or {}).items()}
    if fa.get("transf") == "exp":
        fa["transf"] = np.exp
    return getattr(mf, c["fn"])(fit, **fa)


def _check(c):
    o = _run(c)
    R = c["result"]
    got = {}
    bad = []
    for key, rv in R.items():
        if key in ("digits", "transf"):
            continue
        attr = key.replace(".", "_")
        pv = getattr(o, attr)
        if isinstance(rv, str):                                         # auto_unbox: a single string
            rv = [rv]
        if isinstance(rv, list) and rv and isinstance(rv[0], str):      # slab, test, measure: compare as text
            pl = list(pv) if np.ndim(pv) else [pv]
            if [str(z) for z in pl] != [str(z) for z in rv]:
                bad.append("%s %s vs R %s" % (key, pl[:4], rv[:4]))
            continue
        x, y = _arr(list(np.ravel(pv))), _arr(rv)
        got[key] = [None if np.isnan(z) else float(z) for z in x]
        if len(x) != len(y):
            bad.append("%s length %d vs %d" % (key, len(x), len(y)))
            continue
        nn = np.isnan(x) | np.isnan(y)
        if (np.isnan(x) != np.isnan(y)).any():
            bad.append("%s NA pattern" % key)
            continue
        ok = np.abs(x - y)[~nn] <= ATOL + RTOL * np.abs(y[~nn])
        if not ok.all():
            i = int(np.where(~ok)[0][0])
            bad.append("%s[%d] %r vs R %r" % (key, i, x[~nn][i], y[~nn][i]))
    _OUT[c["id"]] = got
    assert not bad, "; ".join(bad)


def _mk(c):
    def f():
        _check(c)
    return f


for _i, _c in enumerate(CASES):
    globals()["test_case_%03d_%s" % (_i, _c["id"].replace("/", "_").replace("-", "_"))] = _mk(_c)


def test_zz_write_and_compare_julia():
    """Write the Python results and compare with the Julia results (R tolerance) when the Julia run has written them."""
    with open(_op.output_path("py-w4-mhpeto.json"), "w") as fh:
        json.dump(_OUT, fh)
    jp = BASE + "jl-w4-mhpeto.json"
    if not os.path.exists(jp):
        return
    with open(jp) as fh:
        J = json.load(fh)
    bad = []
    n = 0
    for cid, pv in _OUT.items():
        jv = J.get(cid)
        if jv is None:
            continue
        for key, x in pv.items():
            y = jv.get(key)
            if y is None:
                continue
            n += 1
            x, y = _arr(x), _arr(y)
            if len(x) != len(y) or (np.isnan(x) != np.isnan(y)).any() or \
                    (np.abs(x - y)[~np.isnan(x)] > ATOL + RTOL * np.abs(y[~np.isnan(x)])).any():
                bad.append(cid + ":" + key)
    print("python vs julia (mhpeto public): %d vectors compared, %d differ" % (n, len(bad)))
    assert not bad, str(bad[:10])
