# SPDX-License-Identifier: GPL-2.0-or-later
"""Group "selmodel" part b: permutest.rma.uni and permutest.rma.ls against real R (metafor 5.3-4).

Oracle: planning/w4/oracle-w4-permutest.json, made by planning/w4/make-w4-permutest.R: exact tests, every
control option, btt, permci, R errors and warnings, the random version with a fixed seed (the port uses a
port of R's own generator, r_rng), and raw R RNG streams.  Default tolerance rtol 1e-10 / atol 1e-12;
rma.ls refits (R: nlminb / optim; port: own optimiser) use LS_TOL for the per-permutation statistics only
(measured gaps in PROVENANCE-selmodel-methods.md); p-values are compared exactly at the default tolerance.
test_permutest_ls_new_inputs adds six location-scale fits that no other test uses, against R (data/pygap4_permutest_ls_reference.json).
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
from metafor.permutest_location_scale import permutest_ls
from metafor import _mv_optim, r_rng

import oracle_paths as _op  # noqa: E402
ROOT = _op.here("oracle_methods", "")
_O = json.load(open(ROOT + "oracle-w4-permutest.json"))
for _c in _O["cases"]:
    for _k in ("error", "result"):
        if _c.get(_k) == {}:
            _c[_k] = None
    if isinstance(_c.get("result"), dict):
        _c["result"] = {k_: (None if v == {} else v) for k_, v in _c["result"].items()}
    if _c.get("warnings") == {}:
        _c["warnings"] = []
CASES = _O["cases"]
if _mv_optim._R_LINALG and _mv_optim._DEFAULT_R_LINALG:
    # The archived LSA6 convergence masks differ from pinned R on the stored inputs.
    # Keep its other expectations and use the paired Mac R fields for permutations.
    path = os.path.join(os.path.dirname(__file__), "..", "oracle_permutest_ls_lsa6", "oracle.json")
    with open(path, encoding="utf-8") as handle:
        _paired_lsa6 = json.load(handle)["cases"]
    _paired_fields = ("pval", "QMp", "pval.alpha", "QSp", "QM.perm", "QS.perm", "zval.perm",
                      "beta.perm", "zval.alpha.perm", "alpha.perm")
    for case in CASES:
        if case["id"] in _paired_lsa6:
            paired = _paired_lsa6[case["id"]]
            for key in _paired_fields:
                raw = paired[key.replace(".", "_")]
                values = [raw] if isinstance(raw, str) else raw
                case["result"][key] = [None if value in ("NA", "NaN") else float.fromhex(value)
                                       for value in values]
RTOL, ATOL = 1e-10, 1e-12
# measured gaps (PROVENANCE-selmodel-methods.md): rma.uni refits 5.5e-10 (REML iterations).  rma.ls: since 2026-11-30
# the refits use the translation of R's nlminb(), so the model fit agrees with R to 3.8e-10 (it was 2.2e-6; limit
# 1e-5 before, 1e-8 now); the per-permutation statistics still carry the noise of the numerical Hessian in
# zval.alpha (4.7e-4 measured, 7.8e-4 before; limit 1e-2 before, 5e-3 now).  p-values: default tolerance.
UNI_TOL = (1e-9, 1e-12)
LS_FIT_TOL = (1e-8, 1e-8)
LS_TOL = (5e-3, 1e-8)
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
    r_rng.set_seed(123)
    np.testing.assert_allclose(r_rng.runif(10), _arr(R["runif_123"]), rtol=RNG_TOL[0])
    r_rng.set_seed(1)
    np.testing.assert_array_equal(r_rng.sample_replace([-1.0, 1.0], 40), _arr(R["sample_pm_1"]))
    r_rng.set_seed(1)
    np.testing.assert_array_equal(r_rng.sample_perm(13) + 1, _arr(R["perm13_1"]))
    r_rng.set_seed(-7)
    np.testing.assert_allclose(r_rng.runif(5), _arr(R["runif_m7"]), rtol=RNG_TOL[0])
    r_rng.set_seed(2147483647)
    np.testing.assert_allclose(r_rng.runif(3), _arr(R["runif_max"]), rtol=RNG_TOL[0])
    r_rng.set_seed(42)
    a = r_rng.runif(1)
    b = r_rng.sample_perm(10) + 1
    np.testing.assert_allclose(np.r_[a, b], _arr(R["mixed_42"]), rtol=RNG_TOL[0])
    r_rng.set_seed(5)
    assert r_rng.seed_draw() == R["seed_draw_5"]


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


# Strict xfail off the R-order path (the rule of tests/port/XFAIL-OFF-ARM64-21dec.md) for the four permutation tests of the location-scale
# model LSA6.  Some of the permuted refits fail, and which ones fail is not reproducible in R either: the number of missing permuted
# statistics is 12, 16 and 16 (QM) and 93, 97 and 99 (QS) for R on x86-64 Linux, R on arm64 macOS and the archived reference; twenty R runs
# with the data moved by 1e-12 give 8 to 17 and 82 to 105.  Off the R-order path the port's p-values are 5.8e-3 to 1.5e-2 (QM) and 1.6e-3
# to 9.8e-3 (QS) from the reference (GitHub run 50668623591, Totoro, arm64 macOS with METAFOR_MV_RLINALG=0); on it they pass.
_LSA6_OFF_R_ORDER = {"LSA6/exact", "LSA6/skip.alpha", "LSA6/att=2", "LSA6/btt=2"}


def _param(f):
    if not pytest:
        return f
    mark = pytest.mark.xfail(not (_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG), strict=True, reason=(
        "which permuted refits of this location-scale model fail is not reproducible in R itself (12 to 16 missing statistics between R "
        "on Linux, R on arm64 macOS and the reference), so the permutation p-value has a stable reference only on the R-order path"))
    return pytest.mark.parametrize("case", [pytest.param(c, id=c["id"], marks=[mark] if c["id"] in _LSA6_OFF_R_ORDER else [])
                                            for c in CASES])(f)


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


def test_permutest_ls_new_inputs():
    """Exact permutation tests of six location-scale fits (k = 6) that no other test uses, against R metafor 5.3-4
    (data/pygap4_permutest_ls_reference.R), run with R's default BLAS and with R's reference BLAS.

    On these fits some refits of degenerate permutations fail (nlminb ends on a flat likelihood) and which ones fail
    depends on rounding: R's two BLAS libraries fail on different permutations (up to 66 of 720 differ), so no
    port can match both.  What is compared:
    (1) permutations that R fits identically with both BLAS libraries (relative gap below 1e-6): Python's statistic
        equals R's (rtol 1e-4, measured 1.3e-5), and Python fits at least 99 percent of them;
    (2) the fits without any failed refit (in R's two builds and in Python): p-values equal R's to 1e-10;
    (3) the other fits (a refit failed in R or in Python): the p-values are NOT asserted.  They are a documented
        floor: over 29 further small fits (see PYGAP4-ls.md) R's two BLAS libraries differ in a p-value by up to 0.61
        and Python differs from R's default BLAS by up to 0.59, with no bound that holds for all of them."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pygap4_permutest_ls_reference.json")) as fh:
        O = json.load(fh)

    def nn(v):
        return np.array([np.nan if z is None else z for z in np.atleast_1d(v)], float)

    fails = []
    for cid, c in O["cases"].items():
        s = c["spec"]
        D = {k_: np.asarray(v, float) for k_, v in c["data"].items()}
        kw = dict(method=s["method"], control=dict(threshold=1e-12, maxiter=1000),
                  scale=dict([("one", np.ones(len(D["yi"])))] + [(q, D[q]) for q in s["scale"].replace("~", "").split("+")]))
        if s.get("mods"):
            kw["mods"] = {q: D[q] for q in s["mods"].replace("~", "").split("+")}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = permutest_ls(rma_uni(D["yi"], D["vi"], **kw), exact=True)
        Rd, Rr = c["default"], c["reference"]
        nofail = True
        for nm, got in (("QM.perm", nn(r.QM_perm)), ("QS.perm", nn(r.QS_perm))):
            a, b = nn(Rd[nm]), nn(Rr[nm])
            nofail = nofail and not np.isnan(a).any() and not np.isnan(b).any()
            stable = ~np.isnan(a) & ~np.isnan(b) & (np.abs(a - b) <= 1e-6 * np.maximum(np.abs(a), 1e-300))
            fit_ = stable & ~np.isnan(got)
            if fit_.sum() < 0.99 * stable.sum():
                fails.append("%s/%s: fitted %d of %d stable permutations" % (cid, nm, fit_.sum(), stable.sum()))
            bad = fit_ & (np.abs(got - a) > 1e-7 + 1e-4 * np.abs(a))
            if bad.any():
                fails.append("%s/%s: %d stable permutations differ, worst %.2e" % (cid, nm, bad.sum(), np.max(np.abs(got - a)[bad])))
        for nm, got in (("pval", r.pval), ("QMp", r.QMp), ("pval.alpha", r.pval_alpha), ("QSp", r.QSp)):
            e, g = nn(Rd[nm]), np.atleast_1d(np.asarray(got, float))
            if g.shape != e.shape:
                fails.append("%s/%s shape" % (cid, nm))
                continue
            if nofail and not (np.isnan(r.QM_perm).any() or np.isnan(r.QS_perm).any()):
                if not np.allclose(g, e, rtol=0, atol=1e-10, equal_nan=True):
                    fails.append("%s/%s p-value gap %.2e (limit 1e-10)" % (cid, nm, np.nanmax(np.abs(g - e))))
    assert not fails, " || ".join(fails)


def test_permutest_ls_observed_na():
    """When the observed scale statistic QS is NA (the Hessian cannot be inverted), R's p-values of the scale part and
    QSp are NA, not 0 (mean of comparisons with NA, na.rm=TRUE).  Two small fits from R metafor 5.3-4
    (data/pygap4_permutest_ls_na_reference.json): in Q19 both R BLAS builds give NA and Python's QS is NaN too; in P6
    R's reference BLAS gives NA (its default BLAS inverts the Hessian), and Python's QS is NaN on arm64 macOS (on x86-64 Linux P6's Hessian inverts, as in R's default BLAS, and the case
    is skipped).  Python used to return 0.0 when its own QS was NaN."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pygap4_permutest_ls_na_reference.json")) as fh:
        O = json.load(fh)
    for cid, c in O.items():
        s = c["spec"]
        D = {k_: np.asarray(v, float) for k_, v in c["data"].items()}
        kw = dict(method=s["method"], control=dict(threshold=1e-12, maxiter=1000),
                  scale=dict([("one", np.ones(len(D["yi"])))] + [(q, D[q]) for q in s["scale"].replace("~", "").split("+")]))
        if s.get("mods"):
            kw["mods"] = {q: D[q] for q in s["mods"].replace("~", "").split("+")}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            x = rma_uni(D["yi"], D["vi"], **kw)
            r = permutest_ls(x, exact=True)
        if not np.isnan(x.QS):
            continue   # whether the Hessian inverts at this flat optimum depends on the platform (R's two BLAS differ too)
        assert np.isnan(np.asarray(r.pval_alpha, float)).all() and np.isnan(r.QSp), cid
        assert all(v is None for v in c["reference"]["pval.alpha"]) and c["reference"]["QSp"] is None, cid
