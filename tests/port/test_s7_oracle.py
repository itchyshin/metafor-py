# SPDX-License-Identifier: GPL-2.0-or-later
"""S7: permutest() and selmodel() against the R oracle (BCG, metafor 5.3-4).

permutest: exact enumeration reproduces R (rtol 1e-8); the random-draw version cannot reproduce R's
set.seed() streams, so it is tested for convergence to the exact p-value within Monte Carlo error.
selmodel: the log-likelihood is tested AT R's parameter values (tolerance 1e-8); fitted estimates are
compared at rtol 1e-5.  The port runs a port of R's optim(BFGS), so in practice agreement is far tighter
(see the measured gaps in src/metafor/PROVENANCE-S4S7.md) but the asserted tolerance is the one stated in the task.
"""
import json
import math
import warnings

import numpy as np

from metafor import _mv_optim, rma
from metafor._permutest import permutest
from metafor._selmodel import selmodel

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_stage", "oracle-s4s7.json")
with open(ORACLE) as fh:
    _O = json.load(fh)

_CTL = dict(threshold=1e-12, maxiter=1000)
YI, VI, AB = np.array(_O["yi"]), np.array(_O["vi"]), np.array(_O["ablat"], float)


def _close(a, b, rtol, atol=0.0, what=""):
    a = np.ravel(np.asarray(a, float))
    b = np.ravel(np.asarray(b, float))
    assert a.shape == b.shape, "%s: shape %s vs %s" % (what, a.shape, b.shape)
    bad = np.abs(a - b) > atol + rtol * np.abs(b)
    assert not np.any(bad), "%s: got %s expected %s (max rel diff %.3g)" % (
        what, a, b, np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


def _fit(k=8, mods=False, method="REML"):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma(YI[:k], VI[:k], mods=(AB[:k] if mods else None), method=method, control=_CTL)


# ---------------------------------------------------------------- permutest

def test_permutest_exact_intercept_only():
    o = _O["permutest"]["intercept"]
    r = _fit(8)
    assert r.k == o["k"]
    pt = permutest(r, exact=True)
    assert pt.exact_iter == 2 ** 8 and pt.exact
    _close(pt.pval, o["pval"], 1e-8, 1e-12, "pval")
    _close(pt.QMp, o["QMp"], 1e-8, 1e-12, "QMp")
    _close(pt.zval, o["zval"], 1e-8, 1e-12, "zval")
    _close(pt.ci_lb, o["ci.lb"], 1e-8, 1e-12, "ci.lb")
    _close(pt.ci_ub, o["ci.ub"], 1e-8, 1e-12, "ci.ub")
    assert pt.zval_perm.shape == (256, 1) and not np.any(np.isnan(pt.zval_perm))


def test_permutest_exact_meta_regression():
    o = _O["permutest"]["mods"]
    r = _fit(8, mods=True)
    assert permutest(r, exact="i") == 10080          # 8!/(2! 2!): two pairs of tied ablat values
    pt = permutest(r, exact=True)
    assert pt.exact_iter == 10080
    _close(pt.pval, o["pval"], 1e-8, 1e-12, "pval")
    _close(pt.QMp, o["QMp"], 1e-8, 1e-12, "QMp")
    _close(pt.zval, o["zval"], 1e-8, 1e-12, "zval")
    _close(pt.ci_lb, o["ci.lb"], 1e-8, 1e-12, "ci.lb")
    _close(pt.ci_ub, o["ci.ub"], 1e-8, 1e-12, "ci.ub")


def test_permutest_btt_and_alternatives():
    o = _O["permutest"]["mods"]
    r = _fit(8, mods=True)
    pt = permutest(r, exact=True, btt=2)
    _close(pt.QMp, o["QMp"], 1e-8, 1e-12, "QMp btt=2")
    # one-sided p-values from the exact distribution: P(z <= z0) + P(z >= z0) >= 1 (ties counted twice)
    lo = permutest(r, exact=True, control=dict(alternative="less"))
    hi = permutest(r, exact=True, control=dict(alternative="greater"))
    assert np.all(lo.pval + hi.pval >= 1 - 1e-12) and np.all(lo.pval <= 1) and np.all(hi.pval <= 1)
    two = permutest(r, exact=True, control=dict(p2defn="px2"))
    assert np.all(two.pval <= 1) and two.pval[1] > 0


def _mc_tol(p, n):
    return 4 * math.sqrt(max(p * (1 - p), 1e-4) / n) + 2.0 / n


def test_permutest_random_converges_to_exact_intercept_only():
    # k=10 -> 1024 sign patterns; iter=500 < 1024 so the random-draw version runs
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = rma(0.35 * YI[:10], VI[:10], method="REML", control=_CTL)
    exact = permutest(r, exact=True)
    assert exact.exact_iter == 1024
    ps = []
    for seed in (1, 2, 3):
        pr = permutest(r, iter=500, rng=seed)
        assert not pr.exact and pr.QM_perm.shape == (500,)
        assert abs(pr.zval_perm[0, 0] - r.zval) < 1e-12, "first draw is the observed data"
        assert abs(pr.pval - exact.pval) < _mc_tol(exact.pval, 500), (pr.pval, exact.pval)
        ps.append(pr.pval)
    assert abs(np.mean(ps) - exact.pval) < _mc_tol(exact.pval, 1500)
    # same seed -> same result (documented RNG: numpy Generator seeded with ``rng``)
    assert permutest(r, iter=500, rng=1).pval == ps[0]
    g = np.random.default_rng(1)
    assert permutest(r, iter=500, rng=g).pval == ps[0]


def test_permutest_random_converges_to_exact_meta_regression():
    o = _O["permutest"]["mods"]
    r = _fit(8, mods=True)
    pr = permutest(r, iter=2500, rng=11)
    assert not pr.exact
    for j in range(2):
        assert abs(pr.pval[j] - o["pval"][j]) < _mc_tol(o["pval"][j], 2500), (pr.pval, o["pval"])
    assert abs(pr.QMp - o["QMp"]) < _mc_tol(o["QMp"], 2500)


def test_permutest_permci_brackets_estimate():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = rma(0.5 * YI[:6], VI[:6], method="REML", control=_CTL)
    pt = permutest(r, exact=True, permci=True)
    b = float(np.ravel(r.beta)[0])
    assert pt.permci is True
    assert pt.ci_lb[0] < b < pt.ci_ub[0]
    # the permutation CI is exact-discrete, hence differs from the model-based Wald interval
    assert pt.ci_lb[0] != r.ci_lb[0]


# ---------------------------------------------------------------- selmodel

_TYPES = ["beta", "halfnorm", "negexp", "logistic", "power"]
_ML = None


def _ml():
    global _ML
    if _ML is None:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _ML = rma(YI, VI, method="ML", control=_CTL)
    return _ML


def _fit_sel(ty, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return selmodel(_ml(), ty, **kw)


def test_selmodel_loglik_at_r_parameters():
    for ty in _TYPES:
        o = _O["selmodel"][ty]
        r = _fit_sel(ty, beta=[o["beta"]], tau2=o["tau2"], delta=o["delta"], skiphes=True, skiphet=True)
        _close(r.ll, o["ll"], 1e-8, 1e-8, "ll at R pars, " + ty)


def test_selmodel_fits_match_oracle():
    """Fitted selection models against R, rtol 1e-5.

    Oracle: oracle_stage/oracle-s4s7.json, except under R-order arithmetic (the default on arm64 macOS), where the data
    and the expected values come from oracle_uni/oracle-e1-selmodel-live.json (generator:
    tests/port/oracle_e1/make_selmodel_live.R; its meta block records R 4.6.0, metafor 5.3.4, aarch64-apple-darwin23;
    no separate session file is stored).  That file pairs R's results with the full-precision yi and vi they were
    computed from, and the base fit is made from those.
    Why the original still fails there (measured 21 Dec 2026 with R-order on and the original oracle forced): the first
    failure is logistic se.delta, 6.13309645 against 6.13315806 (relative 1e-5, at the tolerance).  The commit that added
    the paired file (7092c6c7) gives as cause that the older oracles hold 15-digit data or values from another BLAS;
    that was not re-derived here."""
    fit = _ml()
    expected = _O["selmodel"]
    if _mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG:
        with open(_op.here("oracle_uni", "oracle-e1-selmodel-live.json")) as fh:
            matched = json.load(fh)
        cases = {case["type"]: case for case in matched["cases"] if case["data"] == "bcg"}
        inputs = cases["beta"]
        assert matched["meta"]["control"] == _CTL
        assert cases.keys() == set(_TYPES)
        assert all(case["alt"] == "greater" and case["data_yi"] == inputs["data_yi"]
                   and case["data_vi"] == inputs["data_vi"] for case in cases.values())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = rma(inputs["data_yi"], inputs["data_vi"], method="ML", control=_CTL)
        expected = {kind: case["result"] for kind, case in cases.items()}
    for ty in _TYPES:
        o = expected[ty]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = selmodel(fit, ty)
        assert r.type == ty and r.deltas == len(np.atleast_1d(o["delta"]))
        _close(r.beta, o["beta"], 1e-5, 1e-8, ty + " beta")
        _close(r.se, o["se"], 1e-5, 1e-8, ty + " se")
        _close(r.tau2, o["tau2"], 1e-5, 1e-8, ty + " tau2")
        _close(r.delta, o["delta"], 1e-5, 1e-8, ty + " delta")
        _close(r.se_delta, o["se.delta"], 1e-5, 1e-8, ty + " se.delta")
        _close(r.ll, o["ll"], 1e-5, 1e-8, ty + " ll")
        _close(r.LRT, o["LRT"], 1e-5, 1e-8, ty + " LRT")
        _close(r.LRTp, o["LRTp"], 1e-5, 1e-8, ty + " LRTp")
        assert math.isfinite(r.LRT_tau2) or ty in ("negexp", "logistic")  # tau^2 LRT is extra (not in the oracle)


def test_selmodel_stepfun_reproduces_r_failure_mode():
    # R: Optimizer (optim) did not achieve convergence (convergence = 1)  (the (0, 0.025] bin has no p-values,
    # so delta_2 is not identified and BFGS hits maxit=100).  The port runs R's own BFGS, so it fails the same way.
    err = _O["selmodel"]["stepfun"]["error"]
    raised = None
    try:
        _fit_sel("stepfun", steps=[0.025, 0.5, 1])
    except RuntimeError as e:
        raised = str(e)
    assert raised == err, (raised, err)


def test_selmodel_weights_one_recovers_ml_loglik():
    # an independent check of the likelihood: with all selection weights equal to 1, the selection-model
    # likelihood is the ordinary ML likelihood (the normalising integrals are then exactly 1)
    ml = _ml()
    ll_ml = ml.fit_stats["ML"]["ll"]
    for ty, kw in (("halfnorm", dict(delta=0)), ("negexp", dict(delta=0)), ("logistic", dict(delta=0)),
                   ("beta", dict(delta=[1, 1])), ("stepfun", dict(steps=[0.025, 0.5, 1], delta=[1, 1, 1]))):
        r = _fit_sel(ty, beta=ml.beta, tau2=ml.tau2, skiphes=True, skiphet=True, **kw)
        _close(r.ll, ll_ml, 0, 1e-8, "ll(weights=1) " + ty)


def test_selmodel_stepfun_with_larger_maxit_is_a_proper_optimum():
    # control entries that selmodel does not know go to optim(), as in R
    r = _fit_sel("stepfun", steps=[0.025, 0.5, 1], control=dict(maxit=2000))
    # ptable labels follow R's .ptable(): the left bound is padded to a common width, so normalise the spaces
    pt = {" ".join(k.split()): v for k, v in r.ptable.items()}
    assert r.delta[0] == 1.0 and pt["0 < p <= 0.025"] == 0 and sum(r.ptable.values()) == 13
    assert r.ll >= _O["selmodel"]["halfnorm"]["ll"] and r.LRT >= 0 and 0 <= r.LRTp <= 1
    assert r.opt["convergence"] == 0


def test_selmodel_moderators_rescaling_and_optimum():
    from scipy import optimize
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mm = rma(YI, VI, mods=AB, method="ML", control=_CTL)
        r = selmodel(mm, "halfnorm")
    assert r.beta.shape == (2,) and r.QM > 0 and 0 <= r.QMp <= 1
    # independent optimisation (Nelder-Mead on the log-likelihood evaluated through the same function)
    def negll(th):
        t2 = math.exp(th[2])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            q = selmodel(mm, "halfnorm", beta=[th[0], th[1]], tau2=t2, delta=math.exp(th[3]), skiphes=True, skiphet=True)
        return -q.ll
    th0 = [r.beta[0], r.beta[1], math.log(r.tau2), math.log(r.delta[0])]
    nm = optimize.minimize(negll, th0, method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-10, maxfev=300))
    assert -nm.fun <= r.ll + 1e-6, "Nelder-Mead found a clearly better optimum: %.10f vs %.10f" % (-nm.fun, r.ll)
    assert abs(r.ll - (-nm.fun)) < 1e-5


def test_selmodel_other_types_run_and_fixed_arguments():
    for ty in ("negexppow", "halfnorm1", "negexp2", "trunc"):
        r = _fit_sel(ty, control=dict(maxit=2000))
        assert r.type == ty and math.isfinite(r.ll) and r.LRT >= 0
    r = _fit_sel("halfnorm", alternative="two.sided")
    assert r.alternative == "two.sided" and math.isfinite(r.ll)
    # PYFIX17: type="stepcon" is fitted with the translation of Rsolnp::solnp (checked against R in
    # test_pyfix17_stepcon.py); here only that it runs and keeps delta non-increasing
    r = _fit_sel("stepcon", steps=[0.5, 1])
    assert r.type == "stepcon" and math.isfinite(r.ll) and r.delta[0] == 1 and r.delta[1] <= 1
