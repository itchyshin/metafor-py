# SPDX-License-Identifier: GPL-2.0-or-later
"""GENQM estimator and confint(type='genq'), via the AS 204 port of CompQuadForm::farebrother.

No R oracle: CompQuadForm is not installed in the private R 5.3-4 library.  Golden values come
from independent routes instead: exact (non-central) chi-square results, Imhof (1961) numerical
inversion, Monte Carlo, and closed forms that hold when all sampling variances are equal (then
Q / (w (v + tau2)) ~ chi2(k - p), so GENQM = PMM and the 'genq' CI = the Q-profile CI).
Simulated data only.
"""
import warnings

import numpy as np
import pytest
from scipy import integrate, stats

from metafor import confint, rma_uni
from metafor._farebrother import farebrother
from metafor.rma_uni import _GENQ_func


TOL_ROOT = 2 * np.finfo(float).eps ** 0.25   # R uniroot() default tol (eps^0.25 = 1.2e-4), with slack x2


def _imhof(q, lam, delta=None):
    lam = np.asarray(lam, float)
    d = np.zeros_like(lam) if delta is None else np.asarray(delta, float)

    def f(u):
        th = 0.5 * np.sum(np.arctan(lam * u) + d * lam * u / (1 + lam ** 2 * u ** 2)) - 0.5 * q * u
        rho = np.prod((1 + lam ** 2 * u ** 2) ** 0.25) * np.exp(0.5 * np.sum(d * lam ** 2 * u ** 2 / (1 + lam ** 2 * u ** 2)))
        return np.sin(th) / (u * rho)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        val = integrate.quad(f, 0, np.inf, limit=2000, epsabs=1e-13)[0]
    return 0.5 + val / np.pi


# --- farebrother ---------------------------------------------------------------------------

@pytest.mark.parametrize("df", [1, 2, 3, 6, 11])
@pytest.mark.parametrize("q", [0.3, 2.0, 9.0, 40.0])
def test_farebrother_equal_weights_is_scaled_chisq(df, q):
    r = farebrother(q, [1.7] * df)
    assert r["ifault"] == 0
    assert r["Qq"] == pytest.approx(stats.chi2.sf(q / 1.7, df), rel=1e-9, abs=1e-12)
    assert r["dnsty"] == pytest.approx(stats.chi2.pdf(q / 1.7, df) / 1.7, rel=1e-9, abs=1e-12)


def test_farebrother_multiplicity_equals_repeated_lambda():
    a = farebrother(6.0, [2.0, 0.5], h=[3, 2])["Qq"]
    b = farebrother(6.0, [2.0, 2.0, 2.0, 0.5, 0.5])["Qq"]
    assert a == pytest.approx(b, rel=1e-12)


@pytest.mark.parametrize("h,delta", [(1, 0.8), (3, 1.7), (4, 6.0)])
def test_farebrother_noncentral_single_component(h, delta):
    q = 7.0
    r = farebrother(q, [2.0], h=[h], delta=[delta])
    assert r["Qq"] == pytest.approx(stats.ncx2.sf(q / 2, h, delta), rel=1e-9)
    assert r["dnsty"] == pytest.approx(stats.ncx2.pdf(q / 2, h, delta) / 2, rel=1e-8)


@pytest.mark.parametrize("q", [0.5, 3.0, 10.0, 30.0])
def test_farebrother_matches_imhof(q):
    lam = [5.1, 2.3, 0.7, 0.2, 0.05]
    assert farebrother(q, lam)["Qq"] == pytest.approx(_imhof(q, lam), abs=1e-7)


def test_farebrother_matches_monte_carlo():
    rng = np.random.default_rng(20261128)
    lam = np.array([3.0, 1.2, 0.4, 0.1])
    x = (rng.standard_normal((400000, 4)) ** 2) @ lam
    for q in (1.0, 5.0, 12.0):
        p_mc = np.mean(x > q)
        se = np.sqrt(p_mc * (1 - p_mc) / x.size)
        assert abs(farebrother(q, lam)["Qq"] - p_mc) < 5 * se


def test_farebrother_bad_input_codes():
    assert farebrother(-1.0, [1.0])["ifault"] == 2
    assert farebrother(1.0, [1.0, -0.5])["ifault"] == -2
    with pytest.raises(ValueError):
        farebrother(1.0, [1.0, 2.0], h=[1])


# --- simulated data -----------------------------------------------------------------------

def _sim(k=15, tau2=0.08, equal=False, seed=1, mods=False):
    rng = np.random.default_rng(seed)
    vi = np.full(k, 0.05) if equal else rng.uniform(0.01, 0.2, k)
    x = rng.normal(size=k)
    yi = 0.3 + (0.2 * x if mods else 0) + rng.normal(0, np.sqrt(vi + tau2))
    return yi, vi, x


def _fit(yi, vi, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_uni(yi, vi, **kw)


@pytest.mark.parametrize("seed", [3, 4, 7])
def test_genqm_equal_vi_closed_form_and_pmm(seed):
    k, v = 15, 0.05
    yi, vi, _ = _sim(k=k, equal=True, seed=seed, tau2=0.15)
    w = np.full(k, 2.0)
    r = _fit(yi, vi, weights=w, method="GENQM")
    Q = 2.0 * np.sum((yi - yi.mean()) ** 2)
    expected = max(0.0, Q / (2.0 * stats.chi2.ppf(0.5, k - 1)) - v)
    assert expected > 0
    assert r.tau2 == pytest.approx(expected, rel=1e-3)   # uniroot tol = eps^0.25 on tau2
    assert r.tau2 == pytest.approx(_fit(yi, vi, method="PMM").tau2, rel=1e-3)


@pytest.mark.parametrize("seed,mods", [(1, False), (2, True), (5, False)])
def test_genqm_estimate_is_median_unbiased_root(seed, mods):
    yi, vi, x = _sim(seed=seed, mods=mods, tau2=0.1)
    kw = dict(mods=x) if mods else {}
    r = _fit(yi, vi, weights=1 / vi, method="GENQM", **kw)
    assert r.tau2 > 0
    X = np.column_stack([np.ones_like(yi), x]) if mods else np.ones((len(yi), 1))
    A = np.diag(1 / vi)
    P = A - A @ X @ np.linalg.solve(X.T @ A @ X, X.T @ A)
    Q = float(yi @ P @ yi)
    k, p = X.shape
    # P(Q > Qobs | tau2-hat) = 0.5 ; check with Imhof and with Monte Carlo of the quadratic form
    S = np.diag(np.sqrt(vi + r.tau2))
    lam = np.sort(np.linalg.eigvalsh(S @ P @ S))[::-1][:k - p]
    assert _imhof(Q, lam) == pytest.approx(0.5, abs=1e-3)
    rng = np.random.default_rng(seed)
    e = rng.standard_normal((200000, len(yi))) * np.sqrt(vi + r.tau2)
    qs = np.einsum("ij,jk,ik->i", e, P, e)
    assert np.mean(qs > Q) == pytest.approx(0.5, abs=0.006)
    # se.tau2 formula shared with GENQ
    PV = P @ np.diag(vi)
    t2 = r.tau2
    se = np.sqrt(1 / np.trace(P) ** 2 * (2 * np.sum(PV * PV.T) + 4 * t2 * np.sum(PV * P) + 2 * t2 ** 2 * np.sum(P * P)))
    assert r.se_tau2 == pytest.approx(se, rel=1e-10)


def test_genqm_truncates_at_zero_and_fixed_tau2_and_errors():
    rng = np.random.default_rng(11)
    vi = rng.uniform(0.05, 0.1, 10)
    yi = np.full(10, 0.2) + rng.normal(0, 0.01, 10)    # far less spread than vi implies
    assert _fit(yi, vi, weights=1 / vi, method="GENQM").tau2 == 0.0
    assert _fit(yi, vi, weights=1 / vi, method="GENQM", tau2=0.3).tau2 == 0.3
    with pytest.raises(ValueError, match="weights"):
        _fit(yi, vi, method="GENQM")
    yi2, vi2, _ = _sim(seed=9, tau2=0.5)
    with pytest.raises(ValueError, match="tau2.max"):
        _fit(yi2, vi2, weights=1 / vi2, method="GENQM", control={"tau2_max": 1e-6})


@pytest.mark.parametrize("seed", [3, 4])
def test_confint_genq_equal_vi_equals_qp(seed):
    yi, vi, _ = _sim(k=15, equal=True, seed=seed, tau2=0.15)
    r = _fit(yi, vi, weights=np.ones(15), method="GENQ")
    ci = confint(r)
    rq = confint(_fit(yi, vi, method="REML"), type="qp")
    k, v = 15, 0.05
    Q = np.sum((yi - yi.mean()) ** 2)
    lb = Q / stats.chi2.isf(0.025, k - 1) - v
    ub = Q / stats.chi2.ppf(0.025, k - 1) - v
    assert lb > 0
    got = np.asarray(ci["random"])[0]
    tol = TOL_ROOT                                           # uniroot() default tol on the tau2 scale
    assert abs(got[1] - lb) < tol and abs(got[2] - ub) < tol
    qp = np.asarray(rq["random"])[0]
    assert abs(got[1] - qp[1]) < 2 * tol and abs(got[2] - qp[2]) < 2 * tol


@pytest.mark.parametrize("method", ["GENQ", "GENQM"])
def test_confint_genq_bounds_solve_defining_equations(method):
    yi, vi, x = _sim(k=25, seed=6, tau2=0.3, mods=True)
    w = 1 / (vi + 0.05)
    r = _fit(yi, vi, weights=w, method=method, mods=x)
    ci = confint(r)                                      # default type is 'genq' for GENQ/GENQM
    lb, ub = np.asarray(ci["random"])[0][1:3]
    X = np.column_stack([np.ones_like(yi), x])
    A = np.diag(w)
    P = A - A @ X @ np.linalg.solve(X.T @ A @ X, X.T @ A)
    Q = float(yi @ P @ yi)
    k, p = X.shape
    assert 0 < lb < r.tau2 < ub
    # P(Q > Qobs | tau2) crosses 0.025 at lb and 0.975 at ub, to within uniroot()'s tolerance
    g = lambda t: _GENQ_func(t, P, vi, Q, 0, k, p, True)   # noqa: E731
    assert g(lb - TOL_ROOT) < 0.025 < g(lb + TOL_ROOT)
    assert g(ub - TOL_ROOT) < 0.975 < g(ub + TOL_ROOT)
    ci2 = confint(r, type="genq", level=90)
    lb2, ub2 = np.asarray(ci2["random"])[0][1:3]
    assert lb < lb2 < ub2 < ub


def test_confint_genq_needs_genq_fit():
    yi, vi, _ = _sim(seed=2)
    with pytest.raises(ValueError):
        confint(_fit(yi, vi, method="REML"), type="genq")
