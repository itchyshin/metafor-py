# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare metafor.vcalc / rma_mv / robust against the R-generated oracle (slice S3).

Oracle: planning/p5/oracle-s3.json, made by make-s3.R with real R (metafor 5.3-4) on
dat.konstantopoulos2011, dat.berkey1998 and dat.assink2016 (R package metadat 1.6.0 as installed
for the oracle run, GPL >= 2; CSV copies in tests/port/data/).

Three layers of checks:
  1. vcalc matrices: rtol 1e-10.
  2. likelihood at R's parameters: rma_mv() with sigma2/tau2/rho fixed to the values R estimated
     (so nothing is optimised) must reproduce beta, se, QM, p-values and logLik to <= 1e-8.  This
     separates likelihood correctness from optimiser differences.
  3. full fits (estimated parameters): default rtol=1e-6, atol=1e-8.  R's nlminb() stops a little
     short of the exact optimum (rel.tol=1e-10 is a tolerance on the *objective*, not on the
     parameters); this port reaches the exact optimum (gradient ~1e-13).  Every exception to the
     default is listed in TOL_OVERRIDE with the measured gap (also in PROVENANCE.md, section S3).
"""
import csv
import json
import os
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor import rma_mv, robust, vcalc

HERE = os.path.dirname(os.path.abspath(__file__))
import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_stage", "oracle-s3.json")
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = {c["id"]: c for c in _O["cases"]}

RTOL, ATOL = 1e-6, 1e-8


def _load(name):
    with open(os.path.join(HERE, "data", name + ".csv")) as fh:
        rows = list(csv.DictReader(fh))
    out = {}
    for col in rows[0].keys():
        vals = [r[col] for r in rows]
        try:
            out[col] = np.array([float(v) for v in vals])
        except ValueError:
            out[col] = np.array(vals, dtype=object)
    return out


D1 = _load("dat.konstantopoulos2011")
D2 = _load("dat.berkey1998")
D3 = _load("dat.assink2016")

# Documented exceptions to the default tolerance: (case, quantity) -> (rtol, atol), measured gaps.
# All gaps come from R's nlminb() stopping short of the optimum (at R's own parameters the
# likelihood agrees with this port to 1e-15, see test_likelihood_at_R_parameters), amplified in
# Wald p-values (|z| ~ 4-6) and in the poorly identified HCS model.
TOL_OVERRIDE = {
    ("berkey-UN", "pval"): (1e-5, ATOL),       # measured 2.6e-6
    ("berkey-UN-ML", "QMp"): (2e-5, ATOL),      # measured 4.6e-6
    ("berkey-HCS", "se"): (1e-5, ATOL),         # measured 2.0e-6
    ("berkey-HCS", "zval"): (1e-5, ATOL),       # measured 1.9e-6
    ("berkey-HCS", "pval"): (2e-4, ATOL),       # measured 6.9e-5
    ("berkey-HCS", "tau2"): (2e-5, ATOL),       # measured 5.7e-6
    ("berkey-HCS", "QMp"): (1e-4, ATOL),        # measured 2.6e-5
    ("berkey-HCS", "vb"): (1e-5, ATOL),         # measured 4.1e-6
    # ML fit statistics inside a REML fit are evaluated at the REML estimates, where the ML
    # log-likelihood is not stationary: first-order sensitivity to R's parameter noise; the value
    # (0.14) is a small difference of large terms, so the relative gap is larger than the absolute
    ("berkey-UN", "fit.ML.BIC"): (1e-5, ATOL),   # measured abs 3.1e-7, rel 2.2e-6
    ("berkey-HCS", "fit.ML.BIC"): (1e-5, ATOL),  # measured abs 5.6e-7, rel 4.0e-6
}


def _arr(x):
    if x is None:
        return np.array([np.nan])
    if isinstance(x, list):
        return np.array([np.nan if v is None else v for v in x], dtype=float)
    if isinstance(x, dict):
        return np.array([])
    return np.array([x], dtype=float)


def _chk(case, name, got, exp, rtol=None, atol=None):
    got = np.atleast_1d(np.asarray(got, dtype=float)).ravel(order="F")
    exp = _arr(exp)
    assert got.shape == exp.shape, "%s/%s: shape %s vs %s" % (case, name, got.shape, exp.shape)
    assert (np.isnan(got) == np.isnan(exp)).all(), "%s/%s: NaN pattern differs: %s vs %s" % (case, name, got, exp)
    ok = ~np.isnan(exp)
    rt, at = TOL_OVERRIDE.get((case, name), (RTOL, ATOL))
    if rtol is not None:
        rt, at = rtol, atol
    np.testing.assert_allclose(got[ok], exp[ok], rtol=rt, atol=at, err_msg="%s/%s" % (case, name))


V2 = None
V3 = None


def _V2():
    global V2
    if V2 is None:
        V2 = vcalc(1, cluster="author", rvars=["v1i", "v2i"], data=D2)
    return V2


def _V3():
    global V3
    if V3 is None:
        V3 = vcalc("vi", cluster="study", obs="esid", data=D3, rho=0.6)
    return V3


_BERKEY = dict(mods="~ outcome - 1", random="~ outcome | trial", data=D2)
_FIT_CACHE = {}


def _fit(cid, **fixed):
    """Fit one oracle case; ``fixed`` passes fixed variance components (no optimisation)."""
    key = (cid, tuple(sorted((k, tuple(np.atleast_1d(v))) for k, v in fixed.items())))
    if key in _FIT_CACHE:
        return _FIT_CACHE[key]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ctl = dict(control={"rel.tol": 1e-10})  # optimiser control for R's nlminb: accepted, not used
        if cid == "kon-REML":
            f = rma_mv("yi", "vi", random="~ 1 | district/school", data=D1, **ctl, **fixed)
        elif cid == "kon-ML":
            f = rma_mv("yi", "vi", random="~ 1 | district/school", data=D1, method="ML", **ctl, **fixed)
        elif cid == "kon-mods-year":
            f = rma_mv("yi", "vi", mods="~ year", random="~ 1 | district/school", data=D1, **ctl, **fixed)
        elif cid == "kon-t-contain":
            f = rma_mv("yi", "vi", random="~ 1 | district/school", data=D1, test="t", dfs="contain", **ctl, **fixed)
        elif cid == "berkey-UN":
            f = rma_mv("yi", _V2(), struct="UN", **_BERKEY, **ctl, **fixed)
        elif cid == "berkey-UN-ML":
            f = rma_mv("yi", _V2(), struct="UN", method="ML", **_BERKEY, **ctl, **fixed)
        elif cid == "berkey-CS":
            f = rma_mv("yi", _V2(), struct="CS", **_BERKEY, **ctl, **fixed)
        elif cid == "berkey-HCS":
            f = rma_mv("yi", _V2(), struct="HCS", **_BERKEY, **ctl, **fixed)
        elif cid == "assink-REML":
            f = rma_mv("yi", _V3(), random="~ 1 | study/esid", data=D3, **ctl, **fixed)
        elif cid == "assink-mods":
            f = rma_mv("yi", _V3(), mods="~ deltype", random="~ 1 | study/esid", data=D3, **ctl, **fixed)
        elif cid == "assink-t-contain":
            f = rma_mv("yi", _V3(), random="~ 1 | study/esid", data=D3, test="t", dfs="contain", **ctl, **fixed)
        elif cid == "assink-robust-classical":
            f = robust(_fit("assink-REML"), cluster="study", clubSandwich=False)
        elif cid == "assink-robust-noadjust":
            f = robust(_fit("assink-REML"), cluster=D3["study"], adjust=False, clubSandwich=False)
        else:
            raise KeyError(cid)
    _FIT_CACHE[key] = f
    return f


_IDS = [c["id"] for c in _O["cases"]]
_FIXABLE = [i for i in _IDS if not i.endswith("t-contain") and "robust" not in i]


# ---------------------------------------------------------------------------
# 1. vcalc
# ---------------------------------------------------------------------------

def test_vcalc_berkey_rvars():
    V = _V2()
    exp = np.array(CASES["berkey-UN"]["V"], dtype=float)
    assert V.shape == exp.shape == (10, 10)
    np.testing.assert_allclose(V, exp, rtol=1e-10, atol=1e-14)


def test_vcalc_assink_rho06():
    V = _V3()
    c = CASES["assink-REML"]
    assert V.shape == (100, 100)
    np.testing.assert_allclose(np.diag(V), c["V.diag"], rtol=1e-10)
    np.testing.assert_allclose(V.sum(), c["V.sum"], rtol=1e-10)
    assert int(np.count_nonzero(V)) == int(c["V.nonzero"])
    assert np.allclose(V, V.T, rtol=1e-12, atol=0)  # S %*% R %*% S is symmetric up to 1 ulp, as in R


def test_vcalc_variants():
    vc = _O["vcalc"]
    V4 = vcalc("vi", cluster="study", obs="esid", data=D3, rho=0.3)
    np.testing.assert_allclose(np.diag(V4), vc["rho03_diag"], rtol=1e-10)
    np.testing.assert_allclose(V4.sum(), vc["rho03_sum"], rtol=1e-10)
    V5 = vcalc("vi", cluster="study", time1="esid", data=D3, phi=0.9, rho=0.4)
    np.testing.assert_allclose(np.diag(V5), vc["phi_diag"], rtol=1e-10)
    np.testing.assert_allclose(V5.sum(), vc["phi_sum"], rtol=1e-10)


def test_vcalc_subgroup_and_errors():
    # subgroup splits clusters: with rho=0.5 and two subgroups the cross-subgroup entries are 0
    d = dict(vi=np.array([1.0, 2.0, 3.0, 4.0]), cl=np.array([1, 1, 1, 1]), g=np.array([1, 1, 2, 2]), o=np.array([1, 2, 3, 4]))
    V = vcalc("vi", cluster="cl", subgroup="g", obs="o", data=d, rho=0.5)
    assert V[0, 2] == V[0, 3] == V[1, 2] == V[1, 3] == 0.0
    np.testing.assert_allclose(V[0, 1], 0.5 * np.sqrt(1.0 * 2.0), rtol=1e-12)
    np.testing.assert_allclose(V[2, 3], 0.5 * np.sqrt(3.0 * 4.0), rtol=1e-12)
    for bad in (dict(obs="o"),):  # obs without rho
        try:
            vcalc("vi", cluster="cl", data=d, **bad)
        except ValueError as e:
            assert "rho" in str(e)
        else:
            raise AssertionError("expected ValueError")


# ---------------------------------------------------------------------------
# 2. likelihood at R's parameters (no optimisation)
# ---------------------------------------------------------------------------

def _fixed_args(cid):
    c = CASES[cid]
    if cid.startswith("berkey"):
        return dict(tau2=c["tau2"], rho=c["rho"])
    return dict(sigma2=c["sigma2"])


def _at_R_params(cid):
    c = CASES[cid]
    f = _fit(cid, **_fixed_args(cid))
    assert f.opt_res["nfree"] == 0, "variance components should all be fixed (no optimisation)"
    # measured gaps are <= 1e-14 (3e-11 for kon-mods-year: year ~ 2000 makes the intercept ill-conditioned)
    rt, at = (1e-9, 1e-12) if cid != "kon-mods-year" else (1e-8, 1e-8)
    for nm, got in (("beta", f.beta), ("se", f.se), ("zval", f.zval), ("ci.lb", f.ci_lb), ("ci.ub", f.ci_ub),
                    ("QE", f.QE), ("QM", f.QM), ("vb", f.vb)):
        _chk(cid, nm, got, c[nm], rtol=rt, atol=at)
    # the key check: log-likelihood (ML and REML) evaluated AT R's parameters, to 1e-8 absolute
    for col in ("ML", "REML"):
        assert abs(f.fit_stats[col]["ll"] - c["fit"][col][0]) <= 1e-8, (cid, col)
        assert abs(f.fit_stats[col]["dev"] - c["fit"][col][1]) <= 1e-8 + 1e-8 * abs(c["fit"][col][1]), (cid, col)
    assert abs(f.logLik() - c["ll"]) <= 1e-8, cid


def test_likelihood_at_R_parameters_kon():
    for cid in ("kon-REML", "kon-ML", "kon-mods-year"):
        _at_R_params(cid)


def test_likelihood_at_R_parameters_berkey():
    for cid in ("berkey-UN", "berkey-UN-ML", "berkey-CS", "berkey-HCS"):
        _at_R_params(cid)


def test_likelihood_at_R_parameters_assink():
    for cid in ("assink-REML", "assink-mods"):
        _at_R_params(cid)


def test_port_optimum_not_worse_than_R():
    """The fit stops where R's nlminb stops (since 2026-11-30 the optimizer is the translation of R's routine): the
    log-likelihood equals R's to 1e-9 in both directions, and the gradient at the stopping point is small but, as
    in R, not zero (before that date a stand-in ran to the exact optimum and the test asserted a gradient below 1e-8)."""
    for cid in _FIXABLE:
        f, c = _fit(cid), CASES[cid]
        assert abs(f.logLik() - c["ll"]) <= 1e-9, (cid, f.logLik() - c["ll"])
        assert f.opt_res["nfree"] == 0 or (f.opt_res["convergence"] == 0 and f.opt_res["gnorm"] < 1e-3), (cid, f.opt_res)


# ---------------------------------------------------------------------------
# 3. full fits against the oracle
# ---------------------------------------------------------------------------

def _compare_case(cid):
    f, c = _fit(cid), CASES[cid]
    assert f.k == c["k"] and f.p == c["p"], cid
    assert f.test == c["test"], cid
    assert list(f.struct) == list(c["struct"]), cid
    sig = f.sigma2 if f.withS else 0.0
    for nm, got in (("beta", f.beta), ("se", f.se), ("zval", f.zval), ("pval", f.pval), ("ci.lb", f.ci_lb), ("ci.ub", f.ci_ub),
                    ("sigma2", sig), ("tau2", f.tau2), ("rho", f.rho), ("gamma2", f.gamma2), ("phi", f.phi),
                    ("QE", f.QE), ("QEp", f.QEp), ("QM", f.QM), ("QMp", f.QMp), ("ll", f.logLik()), ("vb", f.vb)):
        _chk(cid, nm, got, c[nm])
    for col in ("ML", "REML"):
        for r, ev in zip(("ll", "dev", "AIC", "BIC", "AICc"), c["fit"][col]):
            _chk(cid, "fit.%s.%s" % (col, r), f.fit_stats[col][r], ev)
    if c["s.nlevels"] and not isinstance(c["s.nlevels"], dict):
        np.testing.assert_array_equal(f.s_nlevels, np.array(c["s.nlevels"]))
    else:
        assert f.s_nlevels is None
    if cid.startswith("assink-robust"):
        assert float(f.dfs) == c["dfs"] and f.test == "t"
    if cid.endswith("t-contain"):
        assert f.dfs == "contain" and c["dfs"] is None  # R: as.numeric("contain") -> NA -> null


if pytest is not None:
    @pytest.mark.parametrize("cid", _IDS, ids=_IDS)
    def test_case(cid):
        _compare_case(cid)
else:  # pragma: no cover
    def test_case():
        for cid in _IDS:
            _compare_case(cid)


def test_all_oracle_cases_covered():
    assert len(_IDS) == 13 and set(_IDS) == set(CASES)


def test_t_contain_degrees_of_freedom():
    assert list(_fit("kon-t-contain").ddf) == [10.0]       # 11 districts - p
    assert list(_fit("assink-t-contain").ddf) == [16.0]    # 17 studies - p


def test_robust_dfs_and_adjustment():
    r = _fit("assink-robust-classical")
    assert r.n == 17 and r.ddf == 16.0 and r.vbest == "CR1" and r.robumethod == "default"
    r0 = _fit("assink-robust-noadjust")
    assert r0.vbest == "CR0"
    np.testing.assert_allclose(r.vb / r0.vb, 17.0 / 16.0, rtol=1e-12)  # CR1 = n/(n-p) * CR0


def test_robust_clubsandwich_runs():
    # clubSandwich=True (CR2 + Satterthwaite) is implemented; small made-up data, no oracle rows.
    from metafor import rma
    yi = np.array([.1, .3, .2, .5, .4, .6])
    vi = np.array([.04, .05, .03, .06, .04, .05])
    r = robust(rma(yi, vi), cluster=[1, 1, 2, 2, 3, 3], clubSandwich=True)
    assert r.vbest == "CR2" and r.robumethod == "clubSandwich" and r.n == 3
    assert np.ravel(r.b).shape == (1,) and np.ravel(r.se).shape == (1,)
    assert np.all(np.isfinite(r.se)) and np.all(np.asarray(r.se) > 0)
    assert np.all(np.isfinite(r.ddf))


# ---------------------------------------------------------------------------
# predict
# ---------------------------------------------------------------------------

def test_predict_intercept_model():
    pr = _fit("assink-REML").predict()
    _chk("predict", "pred", pr.pred, _O["predict"]["pred"][:1])
    _chk("predict", "se", pr.se, _O["predict"]["se"][:1])


def test_predict_newmods():
    pm = _fit("assink-mods").predict(newmods=[1, 0, 0])
    o = _O["predict.mod"]
    for nm, got in (("pred", pm.pred), ("se", pm.se), ("ci.lb", pm.ci_lb), ("ci.ub", pm.ci_ub),
                    ("pi.lb", pm.pi_lb), ("pi.ub", pm.pi_ub)):
        _chk("predict.mod", nm, got, o[nm])


# ---------------------------------------------------------------------------
# internal consistency (no oracle): NAs, subset, fixed components, unsupported options
# ---------------------------------------------------------------------------

def test_na_rows_equal_subset():
    yi = D1["yi"].copy()
    yi[3] = np.nan
    d = dict(D1)
    d["yi2"] = yi
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = rma_mv("yi2", "vi", random="~ 1 | district/school", data=d)
        keep = np.ones(len(yi), dtype=bool)
        keep[3] = False
        b = rma_mv("yi", "vi", random="~ 1 | district/school", data=D1, subset=keep)
    np.testing.assert_allclose(a.beta, b.beta, rtol=1e-8)
    np.testing.assert_allclose(a.sigma2, b.sigma2, rtol=1e-6)
    assert a.k == b.k == 55 and a.k_all == 56 and not a.not_na[3]


def test_fixed_sigma2_partial():
    """Fixing one sigma^2 leaves the other estimated; the fixed value is returned unchanged."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = rma_mv("yi", "vi", random="~ 1 | district/school", data=D1, sigma2=[0.05, np.nan])
    assert f.sigma2[0] == 0.05 and f.opt_res["nfree"] == 1 and f.parms == 2


def test_unsupported_options_raise():
    # rma_mv follows R: sparse, cvvc, GEN/GDIAG, SP* structures, and since 2026-11-30 optbeta, beta, vccon, lambda1
    # and lambda2 (tests/port/test_mv_options.py); what is still not available is checked here
    for kw in (dict(control={"optimizer": "BBoptim"}),):  # hjk, nmk, mads are ported (_dfoptim.py)
        try:
            rma_mv("yi", "vi", random="~ 1 | district", data=D1, **kw)
        except NotImplementedError:
            pass
        else:
            raise AssertionError("expected NotImplementedError for %s" % list(kw))
    assert rma_mv("yi", "vi", random="~ 1 | district", data=D1, optbeta=True).optbeta is True
    assert rma_mv("yi", "vi", random="~ 1 | district", data=D1, vccon={"sigma2": [1]}).vccon is not None
