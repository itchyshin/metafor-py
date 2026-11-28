# SPDX-License-Identifier: GPL-2.0-or-later
"""W4 group "selmodel" part b: permutest.rma.uni and permutest.rma.ls against real R (metafor 5.3-4).

Oracle: planning/w4/oracle-w4-permutest.json, made by planning/w4/make-w4-permutest.R: exact tests, every
control option, btt, permci, R errors and warnings, the random version with a fixed seed (the port uses a
port of R's own generator, w4_rrng), and raw R RNG streams.  Default tolerance rtol 1e-10 / atol 1e-12;
rma.ls refits (R: nlminb / optim; port: own optimiser) use LS_TOL for the per-permutation statistics only
(measured gaps in PROVENANCE-W4-selmodel.md); p-values are compared exactly at the default tolerance.
Writes planning/w4/py-w4-permutest.json; compares with planning/w4/jl-w4-permutest.json when present.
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
from metafor._permutest import permutest
from metafor.w4_permutest_ls import permutest_ls
from metafor import w4_rrng

ROOT = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w4/"
_O = json.load(open(ROOT + "oracle-w4-permutest.json"))
JLOUT, PYOUT = ROOT + "jl-w4-permutest.json", ROOT + "py-w4-permutest.json"
for _c in _O["cases"]:
    for _k in ("error", "result"):
        if _c.get(_k) == {}:
            _c[_k] = None
    if isinstance(_c.get("result"), dict):
        _c["result"] = {k_: (None if v == {} else v) for k_, v in _c["result"].items()}
    if _c.get("warnings") == {}:
        _c["warnings"] = []
CASES = _O["cases"]
RTOL, ATOL = 1e-10, 1e-12
# measured gaps (PROVENANCE-W4-selmodel.md): rma.uni refits 5.5e-10 (REML iterations); rma.ls model fit 4.8e-7
# and per-permutation refits up to 1.2e-3 (W2's rma.ls optimiser vs R's).  p-values: default tolerance.
UNI_TOL = (1e-9, 1e-12)
LS_FIT_TOL = (1e-5, 1e-8)
LS_TOL = (1e-2, 1e-8)
RNG_TOL = (1e-14, 0.0)      # the oracle JSON stores doubles with 15 significant digits
CTL = dict(threshold=1e-12, maxiter=1000)


def _num(z):
    return np.nan if z is None else (float(z) if isinstance(z, str) else z)


def _arr(v):
    if v is None or v == {}:
        return np.array([np.nan])
    if not isinstance(v, list):
        v = [v]
    return np.array([_num(z) for z in v], dtype=float)


D = {k_: _arr(v) for k_, v in _O["inputs"]["bcg"].items()}
_FITS = {}


def _fit(mid):
    if mid in _FITS:
        return _FITS[mid]
    s = {k_: (None if v in ({}, []) else v) for k_, v in _O["models"][mid].items()}
    rows = np.asarray(_arr(s["rows"]), int) - 1
    kw = dict(method=s["method"], control=CTL, test=s["test"], level=s["level"])
    if s.get("mods"):
        mods = s["mods"] if isinstance(s["mods"], list) else [s["mods"]]
        kw["mods"] = {m: D[m][rows] for m in mods}
    if s.get("scale"):
        sc = s["scale"] if isinstance(s["scale"], list) else [s["scale"]]
        kw["scale"] = {"intrcpt": np.ones(len(rows))} if sc == ["1"] else {c: D[c][rows] for c in sc}
    if s.get("tau2") is not None:
        kw["tau2"] = s["tau2"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x = rma_uni(D["yi"][rows], D["vi"][rows], **kw)
    _FITS[mid] = x
    return x


def test_rrng_streams():
    R = _O["rng"]
    w4_rrng.set_seed(123)
    np.testing.assert_allclose(w4_rrng.runif(10), _arr(R["runif_123"]), rtol=RNG_TOL[0])
    w4_rrng.set_seed(1)
    np.testing.assert_array_equal(w4_rrng.sample_replace([-1.0, 1.0], 40), _arr(R["sample_pm_1"]))
    w4_rrng.set_seed(1)
    np.testing.assert_array_equal(w4_rrng.sample_perm(13) + 1, _arr(R["perm13_1"]))
    w4_rrng.set_seed(-7)
    np.testing.assert_allclose(w4_rrng.runif(5), _arr(R["runif_m7"]), rtol=RNG_TOL[0])
    w4_rrng.set_seed(2147483647)
    np.testing.assert_allclose(w4_rrng.runif(3), _arr(R["runif_max"]), rtol=RNG_TOL[0])
    w4_rrng.set_seed(42)
    a = w4_rrng.runif(1)
    b = w4_rrng.sample_perm(10) + 1
    np.testing.assert_allclose(np.r_[a, b], _arr(R["mixed_42"]), rtol=RNG_TOL[0])
    w4_rrng.set_seed(5)
    assert w4_rrng.seed_draw() == R["seed_draw_5"]


def _kw(case):
    a = dict(case["args"]) if isinstance(case["args"], dict) else {}
    kw = {}
    for k_, v in a.items():
        if k_ == "btt" or k_ == "att":
            v = [int(z) for z in np.atleast_1d(_arr(v))]
        elif k_ == "permci" and not isinstance(v, bool):
            v = [int(z) for z in np.atleast_1d(_arr(v))]
        kw[k_.replace("skip.", "skip_") if k_.startswith("skip.") else k_] = v
    return kw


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
        d = np.max(np.abs(g[ok] - e[ok]) / np.maximum(np.abs(e[ok]), 1e-300))
        fails.append("%s/%s rel %.2e" % (cid, nm, d))


PY = {}
UNI_Q = ["pval", "QMp", "QM", "zval", "beta", "ci.lb", "ci.ub", "exact.iter"]
PERM_Q = ["QM.perm", "zval.perm", "beta.perm"]
LS_Q = ["pval.alpha", "QSp", "QS", "Z.exact.iter"]
LSPERM_Q = ["QS.perm", "zval.alpha.perm", "alpha.perm"]


def _tolq(ls, nm, wald=()):
    # p-values of a part that was not permuted (skip.beta / skip.alpha / intercept-only scale) are the model's
    # Wald-type p-values, so they carry the rma.ls fit gap
    if nm in wald:
        return LS_FIT_TOL
    if nm in ("pval", "QMp", "pval.alpha", "QSp", "exact.iter", "Z.exact.iter"):
        return (RTOL, ATOL)
    if ls:
        return LS_TOL if nm in PERM_Q + LSPERM_Q else LS_FIT_TOL
    return UNI_TOL


def _get(r, nm):
    v = r[nm]
    return np.nan if v is None else v


def _param(f):
    return pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])(f) if pytest else f


@_param
def test_permutest(case):
    cid = case["id"]
    x = _fit(case["model"])
    kw = _kw(case)
    ls = getattr(x, "model", "") == "rma.ls"
    fn = permutest_ls if ls else permutest
    try:
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("always")
            r = fn(x, **kw)
        warns = sorted(set(str(w.message) for w in wrec))
    except Exception as e:
        PY[cid] = {"error": str(e)}
        assert case["error"] is not None, "%s: port raised %r, R did not" % (cid, str(e))
        assert str(e) == case["error"], "%s: %r vs R %r" % (cid, str(e), case["error"])
        return
    assert case["error"] is None, "%s: R raised %r" % (cid, case["error"])
    E = case["result"]
    fails = []
    if "raw" in E:
        _close(fails, cid, "exact.iter", r, _arr(E["raw"]), (RTOL, ATOL))
        PY[cid] = {"raw": [float(v) for v in np.atleast_1d(np.asarray(r, float))]}
        assert not fails, fails
        return
    rec = {}
    for nm in UNI_Q + PERM_Q + (LS_Q + LSPERM_Q if ls else []):
        if E.get(nm) is None:
            continue
        wald = (("pval", "QMp") if r["skip_beta"] else ()) + (("pval.alpha",) if r["skip_alpha"] else ()) if ls else ()
        tol = _tolq(ls, nm, wald)
        g = np.asarray(_get(r, nm), float)
        rec[nm] = [None if not np.isfinite(z) else float(z) for z in np.atleast_1d(g).ravel(order="F")]
        _close(fails, cid, nm, g, _arr(E[nm]), tol)
    for nm in ("alternative", "p2defn", "stat", "permci"):
        if E.get(nm) is not None and r[nm] != E[nm]:
            fails.append("%s/%s %r vs %r" % (cid, nm, r[nm], E[nm]))
    if warns != sorted(case["warnings"]):
        fails.append("%s: warnings %s vs R %s" % (cid, warns, case["warnings"]))
    PY[cid] = rec
    assert not fails, " || ".join(fails)


def test_python_vs_julia():
    for c in CASES:
        if c["id"] not in PY:
            try:
                test_permutest(c)
            except AssertionError:
                pass
    with open(PYOUT, "w") as fh:
        json.dump(PY, fh)
    if not os.path.exists(JLOUT):
        print("SKIP test_python_vs_julia: %s not found" % JLOUT)
        return
    J = json.load(open(JLOUT))
    bad = []
    for cid, pr in PY.items():
        jr = J.get(cid)
        if jr is None:
            bad.append(cid + " missing")
            continue
        if ("error" in pr) != ("error" in jr):
            bad.append(cid + " error mismatch")
            continue
        for nm, v in pr.items():
            if nm == "error" or nm not in jr:
                continue
            ls = bool(_O["models"][[c for c in CASES if c["id"] == cid][0]["model"]].get("scale"))
            tol = _tolq(ls, nm)
            a, b = _arr(v), _arr(jr[nm])
            if a.shape != b.shape or not np.allclose(a, b, rtol=tol[0], atol=tol[1], equal_nan=True):
                bad.append("%s/%s" % (cid, nm))
    print("python vs julia (permutest): %d cases, %d problems" % (len(PY), len(bad)))
    assert not bad, bad[:30]
