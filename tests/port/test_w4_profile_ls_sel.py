# SPDX-License-Identifier: GPL-2.0-or-later
"""W4 group "selmodel" part c: profile.rma.ls (w4_profile_ls) and profile.rma.uni.selmodel (w4_profile_sel)
against real R (metafor 5.3-4).

Oracle: planning/w4/oracle-w4-profile-ls-sel.json, made by planning/w4/make-w4-profile-ls-sel.R.  The port fits
each model itself and profiles it.  Every grid point is a refit by an optimiser (rma.ls: R nlminb/optim vs the
port's; selmodel: both run R's BFGS, but the Hessian-based CIs inherit the numerical-differentiation noise),
so PROF_TOL applies (measured gaps in PROVENANCE-W4-selmodel.md); grids, vc, xlim and errors use rtol 1e-10.
Writes planning/w4/py-w4-profile-ls-sel.json; compares with planning/w4/jl-w4-profile-ls-sel.json when present.
"""
import json
import os
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor.rma_uni import rma_uni
from metafor import w4_selmodel
from metafor.w4_profile import ProfileError
from metafor.w4_profile_ls import profile_rma_ls
from metafor.w4_profile_sel import profile_selmodel

ROOT = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/"
_O = json.load(open(ROOT + "oracle-w4-profile-ls-sel.json"))
JLOUT, PYOUT = ROOT + "jl-w4-profile-ls-sel.json", ROOT + "py-w4-profile-ls-sel.json"
for _c in _O["cases"]:
    for _k in ("error", "result"):
        if _c.get(_k) == {}:
            _c[_k] = None
    if _c.get("warnings") == {}:
        _c["warnings"] = []
CASES = _O["cases"]
RTOL, ATOL = 1e-10, 1e-12
# measured (PROVENANCE-W4-selmodel.md): rma.ls fits differ from R by up to 3.1e-5 (alpha, ML) and the REML
# se.alpha by up to 8.9e-4 (W2's rma.ls port), which moves the automatic grid; selection-model CIs carry the
# Hessian noise (1.0e-4); S_fe's automatic grid uses an ill-conditioned se.delta (1.5e-3).
PROF_TOL = {"ls": (1e-4, 1e-8), "sel": (1e-5, 1e-8)}
CI_TOL = {"ls": (1e-4, 1e-8), "sel": (1e-3, 1e-8)}
CASE_TOL = {"LS_REML/all/steps=4": (1e-2, 1e-8), "LS_REML/alpha=1/steps=5": (1e-2, 1e-8),
            "S_fe/all/steps=3": (1e-2, 1e-8)}
# known mismatches (W2 rma.ls port, not the profile code): se.alpha is NaN when another alpha is fixed, and
# one refit at an extreme alpha (516.7) fails in the port but not in R
KNOWN = {"LS_fix/all/steps=4", "LS_mods/all/steps=4"}
CTL = dict(threshold=1e-12, maxiter=1000)


def _arr(v):
    if v is None or v == {}:
        return np.array([np.nan])
    if not isinstance(v, list):
        v = [v]
    return np.array([np.nan if z is None else (float(z) if isinstance(z, str) else z) for z in v], dtype=float)


DATA = {nm: {k_: _arr(v) for k_, v in d.items()} for nm, d in _O["inputs"].items()}
_FITS = {}


def _fit(mid):
    if mid in _FITS:
        return _FITS[mid]
    s = {k_: (None if v in ({}, []) else v) for k_, v in _O["models"][mid].items()}
    d = DATA[s["data"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if s["kind"] == "ls":
            kw = dict(method=s["method"], control=CTL, scale={c: d[c] for c in s["scale"]})
            if s.get("mods"):
                kw["mods"] = {s["mods"]: d[s["mods"]]}
            if s.get("alpha") is not None:
                kw["alpha"] = _arr(s["alpha"])
            x = rma_uni(d["yi"], d["vi"], **kw)
        else:
            m = rma_uni(d["yi"], d["vi"], method=s["method"], control=CTL)
            a = dict(s["sel"])
            for k_ in ("steps", "beta"):
                if k_ in a:
                    a[k_] = _arr(a[k_])
            x = w4_selmodel.selmodel(m, **a)
    _FITS[mid] = x
    return x


def _kw(case):
    a = dict(case["args"]) if isinstance(case["args"], dict) else {}
    for k_ in ("xlim", "ylim"):
        if k_ in a:
            a[k_] = _arr(a[k_])
    if isinstance(a.get("steps"), list):
        a["steps"] = _arr(a["steps"])
    for k_ in ("alpha", "delta", "tau2"):
        if isinstance(a.get(k_), list):
            a[k_] = _arr(a[k_])
    return a


def _close(fails, cid, nm, got, exp, tol):
    g = np.atleast_1d(np.asarray(got, float)).ravel(order="F")
    e = np.atleast_1d(np.asarray(exp, float)).ravel()
    if g.shape != e.shape:
        fails.append("%s/%s shape %s vs %s" % (cid, nm, g.shape, e.shape))
        return
    if not (np.isnan(g) == np.isnan(e)).all():
        fails.append("%s/%s NA pattern" % (cid, nm))
        return
    ok = ~np.isnan(e)
    if ok.any() and not np.allclose(g[ok], e[ok], rtol=tol[0], atol=tol[1]):
        fails.append("%s/%s rel %.2e" % (cid, nm, np.max(np.abs(g[ok] - e[ok]) / np.maximum(np.abs(e[ok]), 1e-300))))


PY = {}


def _cmp_one(fails, cid, r, E, kind):
    gname = E["gridname"]
    base = cid.split("[")[0]
    tol = CASE_TOL.get(base, PROF_TOL[kind])
    citol = CASE_TOL.get(base, CI_TOL[kind])
    # the automatic grid is vc +- qnorm(0.995) * SE, so it carries the fit's gap (PROF_TOL)
    _close(fails, cid, gname, r[gname], _arr(E["grid"]), tol)
    for nm in ("vc", "maxll"):
        _close(fails, cid, nm, r[nm], _arr(E[nm]), tol)
    for nm in ("ll", "beta", "ci.lb", "ci.ub", "ylim"):
        _close(fails, cid, nm, r[nm], _arr(E[nm]), citol if nm in ("ci.lb", "ci.ub") else tol)
    if r["method"] != E["method"]:
        fails.append("%s/method" % cid)
    return {nm: [None if not np.isfinite(z) else float(z) for z in np.atleast_1d(np.asarray(r[nm], float)).ravel(order="F")]
            for nm in (gname, "ll", "beta", "ci.lb", "ci.ub", "ylim")}


def _param(f):
    return pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])(f) if pytest else f


@_param
def test_profile(case):
    cid = case["id"]
    x = _fit(case["model"])
    kind = _O["models"][case["model"]]["kind"]
    fn = profile_rma_ls if kind == "ls" else profile_selmodel
    try:
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("always")
            r = fn(x, **_kw(case))
        warns = sorted(set(str(w.message) for w in wrec))
    except ProfileError as e:
        PY[cid] = {"error": str(e)}
        assert case["error"] is not None and str(e) == case["error"], "%s: %r vs R %r" % (cid, str(e), case["error"])
        return
    assert case["error"] is None, "%s: R raised %r" % (cid, case["error"])
    E = case["result"]
    fails = []
    if "parts" in E:
        if "parts" not in r or len(r["parts"]) != len(E["parts"]):
            fails.append("%s: comps" % cid)
        else:
            PY[cid] = [_cmp_one(fails, "%s[%d]" % (cid, j), rp, ep, kind) for j, (rp, ep) in enumerate(zip(r["parts"], E["parts"]))]
    else:
        PY[cid] = [_cmp_one(fails, cid, r, E, kind)]
    if warns != sorted(case["warnings"]):
        fails.append("%s: warnings %s vs %s" % (cid, warns, case["warnings"]))
    assert not fails, " || ".join(fails)


def _comp_kw(E, case, j):
    """Arguments that profile the same component as R's part j, on R's own grid (core check)."""
    a = _kw(case)
    gname = E["gridname"]
    if "parts" in case["result"]:
        a.pop("tau2", None)
        a.pop("delta", None)
        a.pop("alpha", None)
        x = _fit(case["model"])
        if gname == "alpha":
            free = [i + 1 for i, f in enumerate(np.asarray(x.alpha_fix, bool)) if not f]
            a["alpha"] = free[j]
        else:
            comps = ([("tau2", 1)] if not (x.method in ("FE", "EE", "CE") or x.tau2_fix) else []) + \
                [("delta", i + 1) for i, f in enumerate(np.asarray(x.delta_fix, bool)) if not f]
            a[comps[j][0]] = comps[j][1]
    a["steps"] = _arr(E["grid"])
    a.pop("xlim", None)
    return a


def test_profile_core_at_r_grid():
    """Each grid point refit at R's own grid values (separates the grid gap from the refit gap)."""
    fails = []
    n = 0
    for c in CASES:
        if c["error"] is not None:
            continue
        kind = _O["models"][c["model"]]["kind"]
        fn = profile_rma_ls if kind == "ls" else profile_selmodel
        parts = c["result"]["parts"] if "parts" in c["result"] else [c["result"]]
        for j, E in enumerate(parts):
            n += 1
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = fn(_fit(c["model"]), **_comp_kw(E, c, j))
            if c["id"] in KNOWN:
                continue
            for nm in ("ll", "beta", "ci.lb", "ci.ub"):
                _close(fails, "%s[%d]" % (c["id"], j), nm, r[nm], _arr(E[nm]),
                       CI_TOL[kind] if nm in ("ci.lb", "ci.ub") else PROF_TOL[kind])
    print("profile core (R's grid): %d profiles, %d problems" % (n, len(fails)))
    assert not fails, " || ".join(fails)


def test_python_vs_julia():
    for c in CASES:
        if c["id"] not in PY:
            try:
                test_profile(c)
            except AssertionError:
                pass
    json.dump(PY, open(PYOUT, "w"))
    if not os.path.exists(JLOUT):
        print("SKIP test_python_vs_julia: %s not found" % JLOUT)
        return
    J = json.load(open(JLOUT))
    bad = []
    for cid, pr in PY.items():
        jr = J.get(cid)
        if jr is None or isinstance(pr, dict) != isinstance(jr, dict):
            bad.append(cid)
            continue
        if isinstance(pr, dict):
            continue
        kind = _O["models"][[c for c in CASES if c["id"] == cid][0]["model"]]["kind"]
        for a, b in zip(pr, jr):
            for nm, v in a.items():
                if nm in b and not np.allclose(_arr(v), _arr(b[nm]), rtol=PROF_TOL[kind][0], atol=PROF_TOL[kind][1], equal_nan=True):
                    bad.append("%s/%s" % (cid, nm))
    print("python vs julia (profile ls/sel): %d cases, %d problems" % (len(PY), len(bad)))
    assert not bad, bad
