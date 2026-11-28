# SPDX-License-Identifier: GPL-2.0-or-later
"""Compare metafor.rma_glmm against the R-generated oracle (slice S6: rma.glmm, the feasibility slice).

Oracle: planning/p5/oracle-s6.json, made by make-s6.R with real R (metafor 5.3-4, lme4 2.0.1) on
dat.bcg counts.  R fits these models with lme4::glmer() (adaptive Gauss-Hermite quadrature, nAGQ = 7 for
UM.FS; Laplace for UM.RS) and glm(); this port implements the likelihoods itself (numpy/scipy only).

Layers
  1. Plain-GLM model (UM.FS, method FE): everything to <= 1e-5 (R's glm() stops at deviance tolerance 1e-8).
  2. Likelihood at lme4's own parameters.  The constants LME4_* below were extracted from a *diagnostic* run of
     R (same R / metafor / lme4 versions as the oracle) that returned the glmer objects (retfit = TRUE); they are
     NOT in oracle-s6.json.  Evaluating this port's likelihood there separates likelihood correctness from
     optimiser differences: conditional deviance, ll and se agree to <= 1e-5 even for the AGQ model.
  3. Full fits.  glmer's optimiser (bobyqa, ftol 1e-8) stops short of the exact maximum (its own log likelihood
     is 2e-7 below this port's for UM.FS); this port converges to the exact optimum.  Gaps per quantity are
     measured and every exception to the default rtol 1e-4 is listed in TOL_OVERRIDE.
  4. The part of R that is *not* reproducible: for UM.RS (Laplace) lme4's reported covariance matrix is the
     inverse of a finite-difference Hessian of the deviance that is itself only accurate to ~1% (the PIRLS
     tolerance); the port returns the exact inverse observed information.  See PROVENANCE-S6.md.
CM.EL cases hold R's error ("install BiasedUrn"), which this R lacked; the port implements CM.EL (w6_glmm_cm.py)
and is checked against an independent scipy likelihood instead.
"""
import json
import warnings

import numpy as np

try:
    import pytest
except ImportError:  # pragma: no cover
    pytest = None

from metafor import _glmm
from metafor import rma_glmm

ORACLE = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/p5/oracle-s6.json"
with open(ORACLE) as fh:
    _O = json.load(fh)
CASES = {c["id"]: c for c in _O["cases"]}
META = _O["meta"]
KW = dict(measure="OR", ai=META["ai"], bi=META["bi"], ci=META["ci"], di=META["di"])

RTOL, ATOL = 1e-4, 1e-8

# lme4 parameters from the diagnostic R run (see module docstring)
LME4_FS_FIXEF = [-0.745023325525543, -2.54445221292733, -2.61209144516307, -3.19160112295813, -4.27346638969103,
                 -4.55871373727619, -1.17121321757191, -4.58342155493441, -4.79320988780697, -4.95362784778834,
                 -3.5005829494446, -5.06038208891122, -6.06078033463928, -6.06942174558753]  # X.fit, study1..13
LME4_FS_THETA = 0.543049364156188
LME4_FS_DEVIANCE = 3.59336913887166          # deviance(res.ML): the *conditional* deviance
LME4_RS_FIXEF = [-0.761584035470135, -4.11282500829122]  # X.fit, const
LME4_RS_THETA = [1.36441137801941, 0.565539994836696]    # sd of (1 | study), of (0 + group | study)
LME4_RS_LOGLIK = -126.296288348061
# UM.RS with method = "FE" (nAGQ = 7, never forced to 1): diagnostic R run, not in the oracle
RS_FE_R = dict(beta=-0.477458789428038, se=0.0412280010793683, sigma2=1.98991607474897, ll=-127.184280569042,
               QE_Wld=160.62183648268, QE_LRT=174.133347921991)

# Documented exceptions to the default (rtol 1e-4): (case, quantity) -> (rtol, atol).  Measured gaps in comments.
TOL_OVERRIDE = {
    # UM.FS-FE: R's glm() stops at relative deviance change 1e-8
    ("UM.FS-FE", "se"): (1e-5, ATOL),            # measured 1.3e-6
    ("UM.FS-FE", "pval"): (1e-3, 0),             # measured 1.8e-4 (|z| = 11.6, p = 5e-31: amplified)
    ("UM.FS-FE", "QMp"): (1e-3, 0),              # measured 1.8e-4
    # UM.FS-ML: bobyqa stops short of the maximum (beta 2.7e-5, tau2 5.7e-5)
    ("UM.FS-ML", "pval"): (1e-3, 0),             # measured 2.4e-4
    ("UM.FS-ML", "QMp"): (1e-3, 0),              # measured 2.4e-4
    ("UM.FS-ML", "dev"): (3e-4, ATOL),           # measured 1.3e-4 (dev = 3.59, a small difference of large numbers)
    ("UM.FS-ML-mods", "pval"): (1e-3, 0),        # measured 5.7e-5
    ("UM.FS-ML-mods", "QMp"): (1e-3, 0),         # measured 5.7e-5
    # UM.RS-ML: lme4's vcov = inverse of a noisy FD Hessian (module docstring, layer 4)
    ("UM.RS-ML", "se"): (1e-2, ATOL),            # measured 3.7e-3
    ("UM.RS-ML", "zval"): (1e-2, ATOL),          # measured 3.6e-3
    ("UM.RS-ML", "ci.lb"): (5e-3, ATOL),         # measured 1.3e-3
    ("UM.RS-ML", "ci.ub"): (5e-3, ATOL),         # measured 3.1e-3
    ("UM.RS-ML", "pval"): (1.5e-1, 0),           # measured 7.0e-2
    ("UM.RS-ML", "QMp"): (1.5e-1, 0),            # measured 7.0e-2
    ("UM.RS-ML", "QM"): (1.5e-2, ATOL),          # measured 7.3e-3
    ("UM.RS-ML", "vb"): (1.5e-2, ATOL),          # measured 7.5e-3
    ("UM.RS-ML", "QE.Wld"): (7e-3, ATOL),        # measured 3.6e-3 (Wald test uses the saturated glmer's noisy vcov)
    ("UM.RS-ML", "QEp.Wld"): (5e-1, 0),          # measured 3.1e-1 (p = 3e-28)
    ("UM.RS-ML", "QEp.LRT"): (1e-5, 0),          # measured 1.7e-6
}


def _fit(cid):
    mod, meth = cid.split("-")[:2]
    extra = dict(mods=dict(ablat=META["ablat"])) if cid.endswith("mods") else {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_glmm(model=mod, method=meth, **KW, **extra)


_FITS = {}


def fit(cid):
    if cid not in _FITS:
        _FITS[cid] = _fit(cid)
    return _FITS[cid]


def _close(cid, q, got, want):
    rtol, atol = TOL_OVERRIDE.get((cid, q), (RTOL, ATOL))
    got = np.atleast_1d(np.array(got, dtype=float)).ravel()
    want = np.atleast_1d(np.array(want, dtype=float)).ravel()
    assert got.shape == want.shape, (cid, q, got.shape, want.shape)
    ok = np.abs(got - want) <= atol + rtol * np.abs(want)
    assert ok.all(), "%s %s: got %r want %r (rtol %g)" % (cid, q, got, want, rtol)


QUANT = ["beta", "se", "zval", "pval", "ci.lb", "ci.ub", "tau2", "sigma2", "I2", "H2", "QE.Wld", "QEp.Wld",
         "QE.LRT", "QEp.LRT", "QM", "QMp", "vb"]
FITCASES = ["UM.FS-FE", "UM.FS-ML", "UM.FS-ML-mods", "UM.RS-ML"]


def _check_case(cid):
    r, o = fit(cid), CASES[cid]
    assert r.k == o["k"] and r.p == o["p"] and r.model == o["model"] and r.method == o["method"]
    for q in QUANT:
        want = o.get(q)
        if want is None:
            continue
        _close(cid, q, getattr(r, q.replace(".", "_")), want)
    for row, want in zip(["ll", "dev", "AIC", "BIC", "AICc"], o["fit"]["ML"]):
        _close(cid, row, r.fit_stats["ML"][row], want)


def test_um_fs_fe():
    _check_case("UM.FS-FE")


def test_um_fs_ml():
    _check_case("UM.FS-ML")


def test_um_fs_ml_mods():
    _check_case("UM.FS-ML-mods")


def test_um_rs_ml():
    _check_case("UM.RS-ML")


def _data():
    a, b, c, d = (np.array(META[v], float) for v in ("ai", "bi", "ci", "di"))
    return _glmm.Clusters(np.column_stack([a, c]), np.column_stack([a + b, c + d])), 13


def test_likelihood_at_lme4_parameters_um_fs():
    """Conditional deviance, ll, se of the AGQ model evaluated at lme4's own (beta, alpha_i, theta)."""
    cl, k = _data()
    f = np.array(LME4_FS_FIXEF)
    beta, alpha, th = f[0], f[1:], LME4_FS_THETA
    ZL = np.array([[0.5], [-0.5]]) * th
    eta0 = np.column_stack([beta + alpha, alpha])
    u = _glmm.conditional_modes(cl, eta0, ZL)
    eta = eta0 + u @ ZL.T
    dev = _glmm._deviance(cl.x.ravel(), cl.n.ravel(), eta.ravel())
    assert abs(dev - LME4_FS_DEVIANCE) < 1e-8
    # R's ll = ll.QE - dev/2 (oracle value), with ll.QE from the saturated glm
    o = CASES["UM.FS-ML"]
    ll_qe = fit("UM.FS-FE").ll_QE
    assert abs((ll_qe - dev / 2) - o["ll"]) < 1e-8
    # exact marginal likelihood (AGQ, 7 nodes) there is within 1e-6 below this port's maximum
    llm = _glmm.cluster_loglik(cl, eta0, ZL, 7).sum()
    assert fit("UM.FS-ML").ll_marginal >= llm - 1e-9
    assert fit("UM.FS-ML").ll_marginal - llm < 1e-6
    # lme4 vcov() = inverse observed information (finite-difference Hessian); reproduces oracle se
    base_fn = lambda par: np.column_stack([np.full(k, par[0]), np.zeros(k)])
    zl_fn = lambda par: np.array([[0.5], [-0.5]]) * par[1]
    V = _glmm.observed_vcov(cl, base_fn, zl_fn, [beta, th], alpha, [1, 1], 7)
    assert abs(np.sqrt(V[0, 0]) - o["se"]) <= 2e-5 * o["se"]


def test_likelihood_at_lme4_parameters_um_rs():
    cl, k = _data()
    Zm = np.array([[1, 0.5], [1, -0.5]])
    ZL = Zm * np.array(LME4_RS_THETA)[None, :]
    eta0 = np.tile([LME4_RS_FIXEF[0] + LME4_RS_FIXEF[1], LME4_RS_FIXEF[1]], (k, 1))
    ll = _glmm.cluster_loglik(cl, eta0, ZL, 1).sum()
    # lme4's PIRLS is converged only to ~1e-5 in the deviance
    assert abs(ll - LME4_RS_LOGLIK) < 2e-5
    assert abs(ll - CASES["UM.RS-ML"]["ll"]) < 2e-5
    assert fit("UM.RS-ML").fit_stats["ML"]["ll"] >= ll - 1e-9


def test_um_rs_fe_nagq7_lme4_loglik_quirk():
    """method="FE" of UM.RS keeps nAGQ = 7; lme4's logLik() then omits the saturated-cell term (not in oracle)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = rma_glmm(model="UM.RS", method="FE", **KW)
    assert abs(r.beta[0] - RS_FE_R["beta"]) < 1e-5 * abs(RS_FE_R["beta"])
    assert abs(r.se[0] - RS_FE_R["se"]) < 1e-4 * RS_FE_R["se"]
    assert abs(r.sigma2 - RS_FE_R["sigma2"]) < 1e-4 * RS_FE_R["sigma2"]
    assert abs(r.fit_stats["ML"]["ll"] - RS_FE_R["ll"]) < 1e-6
    assert abs(r.QE_LRT - RS_FE_R["QE_LRT"]) < 1e-5
    assert abs(r.QE_Wld - RS_FE_R["QE_Wld"]) < 1e-3 * RS_FE_R["QE_Wld"]


def test_boundary_tau2_zero_equals_fe_likelihood():
    r = fit("UM.FS-ML-mods")
    assert r.tau2 == 0.0
    assert abs(r.fit_stats["ML"]["ll"] - CASES["UM.FS-ML-mods"]["ll"]) < 1e-8


def test_cm_el_implemented_matches_independent_likelihood():
    """CM.EL (FE) is now ported: its estimate equals the maximiser of the conditional exact (non-central
    hypergeometric) likelihood computed independently with scipy, on small made-up 2x2 tables."""
    from scipy import optimize, stats

    ai, bi, ci, di = [5, 8, 3, 12, 6], [45, 52, 37, 88, 64], [9, 14, 6, 20, 11], [41, 46, 34, 80, 59]
    r = rma_glmm(measure="OR", ai=ai, bi=bi, ci=ci, di=di, model="CM.EL", method="FE")
    a = np.array(ai)
    n1 = a + np.array(bi)
    n2 = np.array(ci) + np.array(di)
    m1 = a + np.array(ci)

    def nll(b):
        return -sum(stats.nchypergeom_fisher.logpmf(a[i], n1[i] + n2[i], n1[i], m1[i], np.exp(b[0]))
                    for i in range(len(a)))

    opt = optimize.minimize(nll, [0.0], method="BFGS", options=dict(gtol=1e-10))
    assert abs(float(np.ravel(r.beta)[0]) - opt.x[0]) < 1e-6
    assert float(np.ravel(r.se)[0]) > 0


def test_glm_helpers():
    """IRLS reproduces the saturated log likelihood and aliasing drops the later columns."""
    cl, k = _data()
    X = np.column_stack([np.ones(2 * k), np.tile([1.0, 0.0], k), np.tile([1.0, 0.0], k) * 2.0])
    assert _glmm.alias_columns(X).tolist() == [False, False, True]
    res = _glmm.glm_binomial(np.kron(np.eye(2 * k), np.ones((1, 1))), cl.x.ravel(), cl.n.ravel())
    assert abs(res["ll"] - _glmm.cell_saturated_ll(cl)) < 1e-6
