# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare metafor.rma_uni and friends against the R-generated oracle (slice S2).

Oracle: planning/p5/oracle-s2.json, made by make-s2.R with real R (metafor 5.3-4) on dat.bcg.
Default tolerance rtol=1e-8, atol=1e-10; every exception is listed in TOL_OVERRIDE below with
the measured gap and is also documented in src/metafor/PROVENANCE.md (section S2).
"""
import json
import warnings

import numpy as np
import pytest

from metafor import (RmaLs, anova, blup, confint, cooks_distance, fitstats, hatvalues, leave1out, predict,
                          ranef, rma, rma_mh, rma_peto, rma_uni, rstandard, rstudent)

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_stage", "oracle-s2.json")
with open(ORACLE) as fh:
    _O = json.load(fh)

RTOL, ATOL = 1e-8, 1e-10

# dat.bcg (metafor): the oracle stores yi/vi, ablat and alloc but not the 2x2 counts needed by
# rma.mh / rma.peto, so the public data set is repeated here (tpos, tneg, cpos, cneg).
BCG = dict(
    ai=[4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27],
    bi=[119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886],
    ci=[11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29],
    di=[128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825])

# Documented exceptions: (case id or "*", quantity) -> (rtol, atol).  Measured gaps in PROVENANCE.md.
# ls-ablat: R's nlminb() stops at a point that is not the exact optimum of a flat likelihood and
# numDeriv's Richardson Hessian (r=8) amplifies 1-ulp libm/BLAS noise; this port uses BFGS+Newton.
TOL_OVERRIDE = {
    ("ls-ablat", "beta"): (3e-8, ATOL),
    ("ls-ablat", "alpha"): (2e-5, 1e-6),
    ("ls-ablat", "se"): (2e-7, ATOL),
    ("ls-ablat", "se.alpha"): (1e-4, ATOL),
    ("ls-ablat", "zval.alpha"): (1e-4, ATOL),
    ("ls-ablat", "pval.alpha"): (1e-4, ATOL),
    ("ls-ablat", "QM"): (2e-7, ATOL),
    ("ls-ablat", "QS"): (3e-4, ATOL),
}

_M = _O["meta"]
YI = np.array(_M["yi"], dtype=float)
VI = np.array(_M["vi"], dtype=float)
DAT = {"ablat": np.array(_M["ablat"], dtype=float), "alloc": list(_M["alloc"])}
CTL = {"threshold": 1e-12, "maxiter": 1000}


def _arr(x):
    if x is None:
        return np.array([np.nan])
    if isinstance(x, list):
        return np.array([np.nan if v is None else v for v in x], dtype=float)
    return np.array([x], dtype=float)


def _tol(case, name):
    return TOL_OVERRIDE.get((case, name), TOL_OVERRIDE.get(("*", name), (RTOL, ATOL)))


def _chk(case, name, got, exp):
    got = np.atleast_1d(np.asarray(got, dtype=float)).ravel(order="F")
    exp = _arr(exp)
    assert got.shape == exp.shape, "%s/%s: shape %s vs %s" % (case, name, got.shape, exp.shape)
    assert (np.isnan(got) == np.isnan(exp)).all(), "%s/%s: NaN pattern differs: %s vs %s" % (case, name, got, exp)
    ok = ~np.isnan(exp)
    rt, at = _tol(case, name)
    np.testing.assert_allclose(got[ok], exp[ok], rtol=rt, atol=at, err_msg="%s/%s" % (case, name))


def _build(cid):
    yi = YI.copy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if cid.startswith("uni-"):
            return rma_uni(yi, VI, method=cid[4:], control=CTL)
        if cid.startswith("test-"):
            return rma_uni(yi, VI, method="REML", test=cid[5:], control=CTL)
        if cid == "mods-ablat":
            return rma_uni(yi, VI, mods="~ ablat", data=DAT, method="REML", control=CTL)
        if cid == "mods-ablat-alloc-knha":
            return rma_uni(yi, VI, mods="~ ablat + alloc", data=DAT, method="REML", test="knha", control=CTL)
        if cid == "mods-ML":
            return rma_uni(yi, VI, mods="~ ablat", data=DAT, method="ML", control=CTL)
        if cid == "missing-yi":
            yi[2] = np.nan
            return rma_uni(yi, VI, method="REML", control=CTL)
        if cid == "missing-mods":
            yi[2] = np.nan
            return rma_uni(yi, VI, mods="~ ablat", data=DAT, method="REML", control=CTL)
        if cid == "FE-mods":
            return rma_uni(yi, VI, mods="~ ablat", data=DAT, method="FE")
        if cid == "weighted-REML":
            return rma_uni(yi, VI, method="REML", weighted=False, control=CTL)
        if cid == "ls-ablat":
            return rma_uni(yi, VI, mods="~ ablat", scale="~ ablat", data=DAT, method="REML", control=CTL)
    raise KeyError(cid)


_CASES = [c for c in _O["cases"]]


@pytest.mark.parametrize("case", _CASES, ids=[c["id"] for c in _CASES])
def test_rma_uni_case(case):
    cid = case["id"]
    f = _build(cid)
    if cid == "ls-ablat":
        assert isinstance(f, RmaLs) and case["class"] == ["rma.ls", "rma.uni", "rma"]
        for nm, got in (("beta", f.beta), ("alpha", f.alpha), ("se", f.se), ("se.alpha", f.se_alpha),
                        ("zval.alpha", f.zval_alpha), ("pval.alpha", f.pval_alpha), ("QE", f.QE),
                        ("QM", f.QM), ("QS", f.QS), ("ll", f.logLik())):
            _chk(cid, nm, got, case[nm])
        return
    assert f.k == case["k"] and f.p == case["p"]
    assert f.test == case["test"] and f.method == case["method"]
    for nm in ("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "tau2", "se.tau2", "QE", "QEp", "I2", "H2", "QM",
               "QMp", "vb"):
        _chk(cid, nm, f[nm], case[nm])
    _chk(cid, "dfs", f.dfs, case["dfs"])
    if case["R2"] == {}:
        assert f.R2 is None
    else:
        _chk(cid, "R2", f.R2, case["R2"])
    for col in ("ML", "REML"):
        got = [f.fit_stats[col][r] for r in ("ll", "dev", "AIC", "BIC", "AICc")]
        _chk(cid, "fit.stats.%s" % col, got, case["fit"][col])
    if case.get("na_removed"):
        assert f.k == 12 and f.k_f == 13 and f.k_all == 13 and not f.not_na[2]


# ---------------------------------------------------------------------------
# extras: predict, confint, anova, fitstats, leave1out, blup, ranef, residuals, influence
# ---------------------------------------------------------------------------

def _fits():
    base = _build("uni-REML")
    mod = _build("mods-ablat")
    return base, mod


def _ex(name):
    return _O["extras"][name]


def _pred_chk(name, p, ex):
    for key, attr in (("pred", "pred"), ("se", "se"), ("ci.lb", "ci_lb"), ("ci.ub", "ci_ub"), ("pi.lb", "pi_lb"),
                      ("pi.ub", "pi_ub")):
        _chk(name, key, getattr(p, attr), ex[key])


def test_predict():
    base, mod = _fits()
    _pred_chk("predict", predict(base, transf=None), _ex("predict"))
    _pred_chk("predict.mod", predict(mod, newmods=[10, 30, 50]), _ex("predict.mod"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        knha = rma_uni(YI, VI, test="knha", control=CTL)
    _pred_chk("predict.knha", predict(knha), _ex("predict.knha"))


def test_confint():
    base, mod = _fits()
    _chk("confint", "random", confint(base).random, _ex("confint"))
    _chk("confint.mod", "random", confint(mod).random, _ex("confint.mod"))


def test_anova_lrt():
    ex = _ex("anova.lrt")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f0 = rma_uni(YI, VI, method="ML", control=CTL)
        f1 = rma_uni(YI, VI, mods="~ ablat", data=DAT, method="ML", control=CTL)
    a = anova(f0, f1)
    for nm, got in (("LRT", a.LRT), ("pval", a.pval), ("QE.f", a.QE_f), ("QE.r", a.QE_r), ("R2", a.R2)):
        _chk("anova.lrt", nm, got, ex[nm])


def test_anova_wald():
    _, mod = _fits()
    a = anova(mod, X=[0, 1])
    ex = _ex("anova.wald")
    _chk("anova.wald", "QM", a.QM, ex["QM"])
    _chk("anova.wald", "QMp", a.QMp, ex["QMp"])


def test_fitstats():
    base, _ = _fits()
    got = fitstats(base)["REML"]
    _chk("fitstats", "REML", got, _ex("fitstats")["REML"])


def test_leave1out():
    base, _ = _fits()
    l1 = leave1out(base)
    ex = _ex("leave1out")
    for nm, attr in (("estimate", "estimate"), ("se", "se"), ("zval", "zval"), ("pval", "pval"), ("ci.lb", "ci_lb"),
                     ("ci.ub", "ci_ub"), ("Q", "Q"), ("Qp", "Qp"), ("tau2", "tau2"), ("I2", "I2"), ("H2", "H2")):
        _chk("leave1out", nm, getattr(l1, attr), ex[nm])


def test_blup_ranef():
    base, _ = _fits()
    _chk("blup", "pred", blup(base).pred, _ex("blup"))
    _chk("ranef", "pred", ranef(base).pred, _ex("ranef"))


def test_residuals_influence():
    base, _ = _fits()
    _chk("rstandard", "z", rstandard(base).z, _ex("rstandard"))
    _chk("rstudent", "z", rstudent(base).z, _ex("rstudent"))
    _chk("hat", "hat", hatvalues(base), _ex("hat"))
    _chk("cooks", "cooks", cooks_distance(base), _ex("cooks"))


# ---------------------------------------------------------------------------
# rma.mh / rma.peto
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("meas", ["OR", "RR", "RD"])
def test_rma_mh(meas):
    ex = _O["rma_mh"][meas]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = rma_mh(measure=meas, **BCG)
    for nm in ("beta", "se", "zval", "pval", "QE", "QEp", "MH", "I2", "tau2"):
        _chk("rma_mh-" + meas, nm, getattr(f, nm), ex[nm])


def test_rma_peto():
    ex = _O["rma_peto"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = rma_peto(**BCG)
    for nm in ("beta", "se", "zval", "pval", "QE", "QEp", "I2"):
        _chk("rma_peto", nm, getattr(f, nm), ex[nm])


# ---------------------------------------------------------------------------
# behaviour that the oracle does not cover but R guarantees
# ---------------------------------------------------------------------------

def test_alias_and_na_warning():
    assert rma is rma_uni
    yi = YI.copy()
    yi[0] = np.nan
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f = rma_uni(yi, VI)
    assert f.k == 12 and any("NAs omitted" in str(x.message) for x in w)


def test_errors():
    with pytest.raises(ValueError):
        rma_uni(YI, VI, method="XX")
    with pytest.raises(ValueError):
        rma_uni(YI, VI[:5])
    with pytest.raises(ValueError):
        rma_uni(YI, VI, test="foo")
