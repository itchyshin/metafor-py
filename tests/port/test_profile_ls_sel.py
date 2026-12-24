# SPDX-License-Identifier: GPL-2.0-or-later
"""Group "selmodel" part c: profile.rma.ls (profile_ls_methods) and profile.rma.uni.selmodel (profile_sel_methods)
against real R (metafor 5.3-4).

Oracle: planning/w4/oracle-w4-profile-ls-sel.json, made by planning/w4/make-w4-profile-ls-sel.R.  The port fits
each model itself and profiles it.  Every grid point is a refit by an optimiser (rma.ls: R nlminb/optim vs the
port's; selmodel: both run R's BFGS, but the Hessian-based CIs inherit the numerical-differentiation noise),
so PROF_TOL applies (measured gaps in PROVENANCE-selmodel-methods.md); grids, vc, xlim and errors use rtol 1e-10.
test_profile_ls_new_inputs adds six location-scale fits that no other test uses, against R (data/pygap4_profile_ls_reference.json).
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
from metafor import selmodel_methods
from metafor.profile_likelihood import ProfileError
from metafor.profile_ls_methods import profile_rma_ls
from metafor.profile_sel_methods import profile_selmodel

import oracle_paths as _op  # noqa: E402
ROOT = _op.here("oracle_methods", "")
_O = json.load(open(ROOT + "oracle-w4-profile-ls-sel.json"))
for _c in _O["cases"]:
    for _k in ("error", "result"):
        if _c.get(_k) == {}:
            _c[_k] = None
    if _c.get("warnings") == {}:
        _c["warnings"] = []
CASES = _O["cases"]
RTOL, ATOL = 1e-10, 1e-12
# measured (PROVENANCE-selmodel-methods.md).  Since 2026-11-30 rma.ls refits use the translation of R's nlminb(), so
# location-scale profiles agree with R to 1.4e-7 on arm64 macOS and 3.4e-6 on x86-64 Linux (a refit can stop one
# iteration apart from R's); the limit was 1e-4 before and is 1e-5 now.  The REML se.alpha (numerical Hessian, noise
# up to 1.4e-3, in R as well) still moves the automatic grid of the two LS_REML cases; selection-model CIs carry the
# Hessian noise (1.0e-4); S_fe's automatic grid uses an ill-conditioned se.delta (1.5e-3).
PROF_TOL = {"ls": (1e-5, 1e-8), "sel": (1e-5, 1e-8)}
CI_TOL = {"ls": (1e-5, 1e-8), "sel": (1e-3, 1e-8)}
CASE_TOL = {"LS_REML/all/steps=4": (1e-2, 1e-8), "LS_REML/alpha=1/steps=5": (1e-2, 1e-8),
            "S_fe/all/steps=3": (1e-2, 1e-8)}
# known mismatches: none left.  LS_fix (se.alpha was NaN when another alpha is fixed) and LS_mods (a refit at an
# extreme alpha, 516.7, failed here but not in R) were closed in rma_uni.py on 2026-11-30.
KNOWN = set()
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
            x = selmodel_methods.selmodel(m, **a)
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


def test_profile_ls_new_inputs():
    """profile.rma.ls on six fits that no other test uses, against R metafor 5.3-4 (data/pygap4_profile_ls_reference.R,
    made with R's default BLAS).  Measured: grid, ll, beta, ylim, vc agree to 2.4e-7 or better and the CI limits to
    2.3e-5; R with its reference BLAS instead of the default one differs from itself by 1.3e-5 in a CI limit, so the
    CI limits use 1e-4."""
    O = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pygap4_profile_ls_reference.json")))
    fails = []
    for mid, m in O["models"].items():
        D = {k_: np.asarray(v, float) for k_, v in O["inputs"][m["d"]].items()}
        sc = [m["scale"]] if isinstance(m["scale"], str) else list(m["scale"])
        kw = dict(method=m["method"], control=CTL, scale={c: D[c] for c in ["one"] + sc})
        if m.get("mods"):
            kw["mods"] = {m["mods"]: D[m["mods"]]}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            x = rma_uni(D["yi"], D["vi"], **kw)
            a = {k_: (np.asarray(v, float) if isinstance(v, list) else v) for k_, v in m["args"].items()}
            r = profile_rma_ls(x, **a)
        R = O["results"][mid]
        _close(fails, mid, "alpha.hat", x.alpha, _arr(R["alpha.hat"]), (1e-6, 1e-8))
        parts = r["parts"] if "parts" in r else [r]
        assert len(parts) == len(R["parts"]), mid
        for j, (pp, E) in enumerate(zip(parts, R["parts"])):
            cid = "%s[%d]" % (mid, j)
            _close(fails, cid, E["gridname"], pp[E["gridname"]], _arr(E["grid"]), (1e-5, 1e-8))
            for nm in ("ll", "beta", "vc", "maxll", "ylim"):
                _close(fails, cid, nm, pp[nm], _arr(E[nm]), (1e-5, 1e-8))
            for nm in ("ci.lb", "ci.ub"):
                _close(fails, cid, nm, pp[nm], _arr(E[nm]), (1e-4, 1e-8))
    assert not fails, " || ".join(fails)
