# SPDX-License-Identifier: GPL-2.0-or-later
"""W4 group "robust" (part b): compare metafor.w4_profile (profile.rma.uni, profile.rma.mv) with real R.

Oracle: planning/w4/oracle-w4-profile.json, made by planning/w4/make-w4-profile.R (metafor 5.3-4).
The port fits the model itself (rma_uni / rma_mv) and profiles it.  Default tolerance rtol 1e-10, atol 1e-12.
rma.mv: every grid point is a refit in which the other variance components are estimated (R: nlminb; port:
BFGS + Newton), and the base fit's estimates (which set the automatic grid) come from the same optimisers, so
MV_TOL applies to rma.mv cases (measured gaps in PROVENANCE-W4-robust.md).
Writes planning/w4/py-w4-profile.json; compares with planning/w4/jl-w4-profile.json when present.
"""
import json
import os
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor import rma_mv, rma_uni
from metafor import w4_profile as w4

ORACLE = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/oracle-w4-profile.json"
JLOUT = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/jl-w4-profile.json"
PYOUT = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/py-w4-profile.json"
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = _O["cases"]
INP = _O["inputs"]
MODELS = _O["models"]
RTOL, ATOL = 1e-10, 1e-12
MV_TOL = (1e-5, 1e-7)
GAPS = {}


def _num(z):
    return np.nan if z is None else (float(z) if isinstance(z, str) else z)


def _arr(v):
    if v is None:
        return np.array([np.nan])
    if not isinstance(v, list):
        v = [v]
    return np.array([_num(z) for z in v], dtype=float)


K = {k_: _arr(v) for k_, v in INP["kon"].items()}
_FITS = {}


def _fit(mid):
    if mid in _FITS:
        return _FITS[mid]
    s = MODELS[mid]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if s["class"] == "rma.uni":
            kw = dict(method=s["method"])
            if s.get("mods"):
                kw["mods"] = K[s["mods"]]
            if s.get("test"):
                kw["test"] = s["test"]
            x = rma_uni(K["yi"], K["vi"], **kw)
        elif s["data"] == "kon":
            kw = {}
            if s.get("fixed"):
                kw["sigma2"] = _arr(s["fixed"])
            x = rma_mv("yi", "vi", random="~ 1 | district/school", data=dict(K), **kw)
        else:
            b = INP["berkey"]
            D = {"yi": _arr(b["yi"]), "trial": _arr(b["trial"]), "outcome": np.array(b["outcome"], dtype=object)}
            V = _arr(b["V"]["data"]).reshape((10, 10), order="F")
            x = rma_mv("yi", V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=D)
    _FITS[mid] = x
    return x


def _kw(case):
    a = case["args"] if isinstance(case["args"], dict) else {}
    return dict(a)


def _close(cid, nm, got, exp, tol):
    got = np.atleast_1d(np.asarray(got, dtype=float)).ravel()
    exp = np.atleast_1d(np.asarray(exp, dtype=float)).ravel()
    assert got.shape == exp.shape, "%s/%s: shape %s vs %s" % (cid, nm, got.shape, exp.shape)
    assert (np.isnan(got) == np.isnan(exp)).all(), "%s/%s: NA pattern %s vs %s" % (cid, nm, got, exp)
    ok = ~np.isnan(exp)
    if ok.any():
        gap = np.max(np.abs(got[ok] - exp[ok]) / np.maximum(np.abs(exp[ok]), 1e-300))
        GAPS[(cid, nm)] = gap
    np.testing.assert_allclose(got[ok], exp[ok], rtol=tol[0], atol=tol[1], err_msg="%s/%s" % (cid, nm))


def _cmp_one(cid, r, E, tol):
    gname = E["gridname"]
    _close(cid, gname, r[gname], _arr(E["grid"]), tol)
    for nm in ("ll", "vc", "maxll", "ylim"):
        _close(cid, nm, r[nm], _arr(E[nm]), tol)
    if E.get("xlim") is not None:
        _close(cid, "xlim", r["xlim"], _arr(E["xlim"]), tol)
    for part in ("beta", "ci.lb", "ci.ub"):
        cols = list(E[part].values())
        exp = np.column_stack([_arr(c) for c in cols])
        _close(cid, part, r[part], exp, tol)
    if E.get("I2") is not None:
        _close(cid, "I2", r["I2"], _arr(E["I2"]), tol)
        _close(cid, "H2", r["H2"], _arr(E["H2"]), tol)
    assert r["method"] == E["method"], cid
    assert int(r["comps"]) == int(E["comps"]), cid


PY = {}


def _store(cid, r):
    if r is None:
        PY[cid] = None
        return
    parts = r["parts"] if "parts" in r else [r]
    PY[cid] = [{"ll": [float(v) for v in np.asarray(p["ll"], dtype=float)],
                "beta": [float(v) for v in np.asarray(p["beta"], dtype=float).ravel(order="F")]} for p in parts]


def _param(f):
    return pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])(f) if pytest else f


@_param
def test_profile(case):
    cid = case["id"]
    x = _fit(case["model"])
    kw = _kw(case)
    tol = MV_TOL if case["model"].startswith("M_") else (RTOL, ATOL)
    try:
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("always")
            r = w4.profile(x, **kw)
    except w4.ProfileError as e:
        assert case["error"] is not None and str(e) == case["error"], "%s: %r vs R %r" % (cid, str(e), case["error"])
        _store(cid, None)
        return
    assert case["error"] is None, "%s: R raised %r, port did not" % (cid, case["error"])
    E = case["result"]
    if "parts" in E:
        assert int(r["comps"]) == int(E["comps"]) and len(r["parts"]) == len(E["parts"]), cid
        for j, (rp, ep) in enumerate(zip(r["parts"], E["parts"])):
            _cmp_one("%s[%d]" % (cid, j), rp, ep, tol)
    else:
        _cmp_one(cid, r, E, tol)
    wl = r.get("warnings", []) if "parts" not in r else []
    assert list(wl) == list(case["warnings"]), "%s: warnings %s vs %s" % (cid, wl, case["warnings"])
    _store(cid, r)


def test_python_vs_julia():
    for c in CASES:
        if c["id"] not in PY:
            try:
                test_profile(c)
            except AssertionError:
                pass
    with open(PYOUT, "w") as fh:
        json.dump(PY, fh)
    mv_gaps = {k_: v for k_, v in GAPS.items() if k_[0].startswith("M_")}
    if mv_gaps:
        k_max = max(mv_gaps, key=mv_gaps.get)
        print("largest rma.mv relative gap vs R: %s %.2e" % (k_max, mv_gaps[k_max]))
    if not os.path.exists(JLOUT):
        print("SKIP test_python_vs_julia: %s not found" % JLOUT)
        return
    with open(JLOUT) as fh:
        J = json.load(fh)
    bad = []
    for cid, pr in PY.items():
        jr = J.get(cid, "missing")
        if jr == "missing" or (pr is None) != (jr is None):
            bad.append(cid)
            continue
        if pr is None:
            continue
        tol = MV_TOL if cid.startswith("M_") else (RTOL, ATOL)
        for a, b in zip(pr, jr):
            for nm in ("ll", "beta"):
                if not np.allclose(_arr(a[nm]), _arr(b[nm]), rtol=tol[0], atol=tol[1], equal_nan=True):
                    bad.append("%s/%s" % (cid, nm))
    print("python vs julia (profile): %d cases, %d problems" % (len(PY), len(bad)))
    assert not bad, bad
