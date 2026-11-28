# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of the model="CM.EL" + measure="OR" branch of rma.glmm() (metafor 5.3-4, pinned commit 0031b3e;
# rma.glmm.r lines 1618-2262 and misc.func.hidden.rma.glmm.r: .dnoncenhypergeom, .dnchgi, .dnchg).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.  See PROVENANCE-W6-python.md.
"""Conditional model with exact likelihood (non-central hypergeometric) for odds ratios.

R maximises sum_i log P(a_i | n1i, n2i, m1i, OR_i = exp(x_i' beta + u_i)) with a general-purpose optimizer
(nlminb by default), integrating u_i ~ N(0, tau^2) with integrate() for the random-effects model, and takes the
Hessian from numDeriv.  Here the same likelihood is evaluated exactly:

* the probability mass function is computed in log space over its whole support (BiasedUrn's dFNCHypergeo
  truncates the tails at relative precision 1e-10, so the two agree to about that precision);
* FE / saturated models: Newton iterations with the exact gradient X'(a - E) and the exact Hessian X'diag(Var)X
  (exponential-family structure), instead of R's optimizer and numerical Hessian;
* ML: the integral over u_i is evaluated once-per-fit on a fixed fine composite Gauss-Legendre grid of
  log-odds-ratio values (the log-pmf on the grid does not depend on the parameters), and the Hessian of the
  (beta, log tau^2) objective is taken with a port of numDeriv::hessian (Richardson, ``r`` from hessianCtrl).

Optimizer-dependent quantities (beta, tau^2, log-likelihoods): the 13 optimizers of R agree with each other only
to about 1e-5 in the oracle; this port returns the exact maximum, whatever 'optimizer' is requested.
"""

import math
import warnings

import numpy as np
from scipy import optimize, stats
from scipy.special import gammaln, logsumexp

from .rma_uni import NotImplementedInPort

_POW = 12
_LO, _HI = math.log(10.0 ** -_POW), math.log(10.0 ** _POW)


def _lchoose(n, k):
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)


class _Tables:
    """Per-study support and log-weights of the non-central hypergeometric distribution."""

    def __init__(self, a, b, c, d):
        a, b, c, d = (np.asarray(v, float) for v in (a, b, c, d))
        n1, n2, m1 = a + b, c + d, a + c
        self.k = len(a)
        self.a = a
        lo = np.maximum(0, m1 - n2)
        hi = np.minimum(n1, m1)
        self.lo, self.hi = lo, hi
        S = int((hi - lo).max()) + 1
        xs = lo[:, None] + np.arange(S)[None, :]
        valid = xs <= hi[:, None]
        xs = np.where(valid, xs, 0.0)
        lw = _lchoose(n1[:, None], xs) + _lchoose(n2[:, None], m1[:, None] - xs)
        self.lw = np.where(valid, lw, -np.inf)
        self.xs = xs
        self.valid = valid
        self.lwa = _lchoose(n1, a) + _lchoose(n2, m1 - a)  # log weight at the observed a_i

    def lpmf(self, mu):
        """log P(a_i | OR_i = exp(mu_i)); mu clamped as in .dnchgi.  mu: (k,) or (k, G)."""
        mu = np.clip(mu, _LO, _HI)
        if mu.ndim == 1:
            L = self.lw + self.xs * mu[:, None]
            return self.lwa + self.a * mu - logsumexp(L, axis=1)
        out = np.empty_like(mu)
        for i in range(self.k):
            L = self.lw[i][None, :] + self.xs[i][None, :] * mu[i][:, None]
            out[i] = self.lwa[i] + self.a[i] * mu[i] - logsumexp(L, axis=1)
        return out

    def mean_var(self, mu):
        mu = np.clip(mu, _LO, _HI)
        L = self.lw + self.xs * mu[:, None]
        lz = logsumexp(L, axis=1)
        pr = np.exp(L - lz[:, None])
        e = (pr * self.xs).sum(axis=1)
        v = (pr * self.xs ** 2).sum(axis=1) - e ** 2
        clamped = (mu <= _LO + 1e-9) | (mu >= _HI - 1e-9)
        return e, np.where(clamped, 0.0, np.maximum(v, 0.0))


# ----------------------------------------------------------------------------------------------------------------
# numDeriv::hessian (Richardson), port of genD.default
# ----------------------------------------------------------------------------------------------------------------

def numderiv_hessian(func, x, d=1e-4, eps=1e-4, r=4, v=2, zero_tol=None):
    """numDeriv::hessian(func, x, method.args=list(d=d, eps=eps, r=r)) (hessian() calls genD with d = 0.1)."""
    if zero_tol is None:
        zero_tol = math.sqrt(np.finfo(float).eps / 7e-07)
    x = np.asarray(x, float)
    n = len(x)
    f0 = func(x)
    h0 = np.abs(d * x) + eps * (np.abs(x) < zero_tol)
    Hdiag = np.zeros(n)
    Dm = np.zeros((n, n))
    for i in range(n):
        h = h0.copy()
        Haprox = np.zeros(r)
        for k in range(r):
            e = np.zeros(n)
            e[i] = h[i]
            f1, f2 = func(x + e), func(x - e)
            Haprox[k] = (f1 - 2 * f0 + f2) / h[i] ** 2
            h = h / v
        for m in range(1, r):
            for k in range(r - m):
                Haprox[k] = (Haprox[k + 1] * 4 ** m - Haprox[k]) / (4 ** m - 1)
        Hdiag[i] = Haprox[0]
    H = np.zeros((n, n))
    for i in range(n):
        H[i, i] = Hdiag[i]
        for j in range(i):
            h = h0.copy()
            Da = np.zeros(r)
            for k in range(r):
                ei = np.zeros(n)
                ei[i] = h[i]
                ej = np.zeros(n)
                ej[j] = h[j]
                f1, f2 = func(x + ei + ej), func(x - ei - ej)
                Da[k] = (f1 - 2 * f0 + f2 - Hdiag[i] * h[i] ** 2 - Hdiag[j] * h[j] ** 2) / (2 * h[i] * h[j])
                h = h / v
            for m in range(1, r):
                for k in range(r - m):
                    Da[k] = (Da[k + 1] * 4 ** m - Da[k]) / (4 ** m - 1)
            H[i, j] = H[j, i] = Da[0]
    return H


# ----------------------------------------------------------------------------------------------------------------
# fixed-effects (FE) type fits: Newton on the exact log-likelihood
# ----------------------------------------------------------------------------------------------------------------

def _fe_newton(T, X, b0, maxit=200, tol=1e-12):
    b = np.asarray(b0, float).copy()
    ll = T.lpmf(X @ b).sum()
    for _ in range(maxit):
        mu = X @ b
        e, v = T.mean_var(mu)
        g = X.T @ (T.a - e)
        H = X.T @ (v[:, None] * X)
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            step = np.linalg.lstsq(H, g, rcond=None)[0]
        t = 1.0
        for _ in range(60):
            new = T.lpmf(X @ (b + t * step)).sum()
            if np.isfinite(new) and new >= ll - 1e-14:
                break
            t /= 2
        b = b + t * step
        done = abs(new - ll) < tol * (1 + abs(ll)) and np.max(np.abs(t * step)) < 1e-9
        ll = new
        if done:
            break
    mu = X @ b
    e, v = T.mean_var(mu)
    return b, float(T.lpmf(mu).sum()), X.T @ (v[:, None] * X)


# ----------------------------------------------------------------------------------------------------------------
# random-effects integral on a fixed grid of log odds ratios
# ----------------------------------------------------------------------------------------------------------------

class _Grid:
    def __init__(self, T, intCtrl):
        lo_b, hi_b = intCtrl.get("lower", -math.inf), intCtrl.get("upper", math.inf)
        self.lo = max(lo_b, _LO)
        self.hi = min(hi_b, _HI)
        self.finite_lo, self.finite_hi = (lo_b > -math.inf), (hi_b < math.inf)
        gl_x, gl_w = np.polynomial.legendre.leggauss(8)
        edges = [self.lo]
        # fine panels in [-12, 12], coarse elsewhere
        a, b = max(self.lo, -12.0), min(self.hi, 12.0)
        if self.lo < a:
            edges += list(np.arange(self.lo, a, 0.5)[1:]) + [a]
        edges += list(np.arange(a, b, 0.02)[1:]) + [b]
        if b < self.hi:
            edges += list(np.arange(b, self.hi, 0.5)[1:]) + [self.hi]
        edges = np.unique(np.array(edges))
        lo_e, hi_e = edges[:-1], edges[1:]
        mid, half = (lo_e + hi_e) / 2, (hi_e - lo_e) / 2
        self.x = (mid[:, None] + half[:, None] * gl_x[None, :]).ravel()
        self.w = (half[:, None] * gl_w[None, :]).ravel()
        self.lpm = T.lpmf(np.tile(self.x, (T.k, 1)))              # k x J, independent of the parameters
        self.lp_lo = T.lpmf(np.full(T.k, self.lo))
        self.lp_hi = T.lpmf(np.full(T.k, self.hi))
        self.lw = np.log(self.w)

    def lli(self, mu, tau2):
        """log of the integral of pmf_i(x) N(x; mu_i, tau2) over (lower, upper); mu: (k,)."""
        if tau2 < 1e-6:
            return self.lpm_at(mu)
        sd = math.sqrt(tau2)
        z = (self.x[None, :] - mu[:, None]) / sd
        lg = -0.5 * z ** 2 - 0.5 * math.log(2 * math.pi) - math.log(sd)
        main = logsumexp(self.lpm + lg + self.lw[None, :], axis=1)
        out = main
        if not self.finite_lo:
            out = np.logaddexp(out, self.lp_lo + stats.norm.logcdf((self.lo - mu) / sd))
        if not self.finite_hi:
            out = np.logaddexp(out, self.lp_hi + stats.norm.logsf((self.hi - mu) / sd))
        return out

    def lpm_at(self, mu):
        raise NotImplementedError


def _ml_objective(grid, T, X, p):
    def f(par):
        mu = X @ par[:p]
        tau2 = math.exp(par[p])
        if tau2 < 1e-6:
            return -float(T.lpmf(mu).sum())
        return -float(grid.lli(mu, tau2).sum())
    return f


# ----------------------------------------------------------------------------------------------------------------
# main entry
# ----------------------------------------------------------------------------------------------------------------

def _warn(msg):
    warnings.warn(msg, UserWarning, stacklevel=3)


def fit_cm_el(c, base):
    """c: context of rma_glmm(); base: result of the CM.AL fits (glm FE / saturated / glmer ML, used for starts)."""
    k, p, X, method, tab = c["k"], c["p"], c["X"], c["method"], c["tab"]
    con, intCtrl, hessianCtrl, hesspack = c["con"], c["intCtrl"], c["hessianCtrl"], c["hesspack"]
    optimizer, optmethod = c["optimizer"], c["optmethod"]
    if optimizer == "optim" and optmethod == "Brent":
        raise ValueError("Cannot fit FE model (set 'verbose=TRUE' to obtain further details).")
    a, b, cc, d = tab.T
    T = _Tables(a, b, cc, d)
    fe0 = np.nan_to_num(base["fe"]["coef"][:p])
    b_FE, ll_FE, H_FE = _fe_newton(T, X, fe0)
    out = dict(ll_FE=ll_FE, QEconv=base["QEconv"], ll_QE=base["ll_QE"])

    # ---- saturated model --------------------------------------------------------------------------------------
    QE_Wld = np.nan
    if base["QEconv"] and k > 1:
        XQE = base["XQE"][:, ~np.isnan(base["qe"]["coef"])]
        bq0 = np.nan_to_num(base["qe"]["coef"][~np.isnan(base["qe"]["coef"])])
        try:
            b_QE, ll_QE, H_QE = _fe_newton(T, XQE, bq0)
            out["ll_QE"] = ll_QE
            is0 = (H_QE == 0).sum(axis=0) == H_QE.shape[0]
            b2 = b_QE[~is0]
            Hh = H_QE[np.ix_(~is0, ~is0)]
            b2 = b2[p:]
            hA, hB = Hh[:p, :p], Hh[:p, p:]
            hC, hD = Hh[p:, :p], Hh[p:, p:]
            try:
                L = np.linalg.cholesky(hA)
                Ivb2 = hD - hC @ np.linalg.solve(hA, hB)
                QE_Wld = float(b2 @ Ivb2 @ b2)
            except np.linalg.LinAlgError:
                _warn("Cannot invert the Hessian for the saturated model.")
        except Exception:
            _warn("Cannot fit saturated model (set 'verbose=TRUE' to obtain further details).")
            out["QEconv"], out["ll_QE"] = False, np.nan
    if out["QEconv"] and k > 1:
        out["QE_Wld"] = QE_Wld
    elif out["QEconv"]:
        out["b2"], out["vb2"] = np.zeros(0), np.zeros((0, 0))

    def _chol_inv(H, what):
        try:
            np.linalg.cholesky(H)
            return np.linalg.inv(H)
        except np.linalg.LinAlgError:
            _warn("Choleski factorization of Hessian failed. Trying inversion via QR decomposition.")
            try:
                return np.linalg.inv(H)
            except np.linalg.LinAlgError:
                raise ValueError("Cannot invert the Hessian for the %s model." % what)

    method_eff = method
    if method == "ML":
        from .rma_glmm import _warn as _w  # noqa: F401
        grid = _Grid(T, intCtrl)
        grid.lpm_at = lambda mu: T.lpmf(mu)
        f = _ml_objective(grid, T, X, p)
        par0 = np.concatenate([np.nan_to_num(base["beta"]), [math.log(base["tau2"] + 0.01)]])
        r = optimize.minimize(f, par0, method="BFGS", options=dict(gtol=1e-9, maxiter=2000))
        par = r.x
        for _ in range(3):
            r2 = optimize.minimize(f, par, method="BFGS", options=dict(gtol=1e-10, maxiter=2000))
            if r2.fun < r.fun - 1e-14:
                r, par = r2, r2.x
            else:
                break
        ll_ML = -float(r.fun)
        tau2 = math.exp(par[p])
        tau2eff0 = tau2 < con["tau2tol"]
        if tau2eff0:
            method_eff = "T0"
        if tau2eff0:
            h_ML = None
        else:
            r_ = hessianCtrl.get("r", 16)
            d_ = hessianCtrl.get("d", 0.1)
            e_ = hessianCtrl.get("eps", 1e-4)
            h_ML = numderiv_hessian(f, par, d=d_, eps=e_, r=r_)
        out["ll_ML"] = ll_ML
        out["optim"] = dict(par=par, nit=r.nit, success=r.success, message=str(r.message))

    if method_eff in ("FE", "EE", "CE", "T0"):
        hh = H_FE
        vb = _chol_inv(hh, "ML" if method_eff == "T0" else method_eff)
        out.update(beta=b_FE.copy(), vb=vb, tau2=0.0, sigma2=np.nan, rho=np.nan, parms=p, p_eff=p, k_eff=k)
    if method_eff == "ML":
        vbf = _chol_inv(h_ML, "ML")
        vb = vbf[:p, :p]
        if np.any(np.diag(vb) <= 0):
            raise ValueError("Cannot compute var-cov matrix of the fixed effects.")
        out.update(beta=par[:p].copy(), vb=vb, tau2=tau2, sigma2=np.nan, rho=np.nan, parms=p + 1, p_eff=p, k_eff=k)
        if vbf[p, p] >= 0:
            crit = stats.norm.isf(c["level"] / 2)
            out["se_tau2"] = math.sqrt(vbf[p, p]) * tau2
            out["ci_lb_tau2"] = math.exp(par[p] - crit * math.sqrt(vbf[p, p]))
            out["ci_ub_tau2"] = math.exp(par[p] + crit * math.sqrt(vbf[p, p]))
    if method_eff in ("ML", "T0"):
        out["se_warn"] = _se_check(a, b, cc, d, X, out["vb"], p)
    if method_eff == "T0":
        out.update(tau2=tau2, parms=p + 1, se_tau2=0.0, method="ML")
    out["method"] = "ML" if method_eff in ("ML", "T0") else method
    return out


def _se_check(a, b, cc, d, X, vb, p):
    """R: compare det(vcov) of a Peto-type rma.uni meta-regression with det(vb) (warnings only)."""
    try:
        from .escalc import escalc
        from .rma_uni import rma_uni
        dat = escalc("PETO", ai=a, bi=b, ci=cc, di=d, add=0)
        tmp = rma_uni(np.array(dat["yi"]), np.array(dat["vi"]), mods=X, intercept=False)
        gvar1 = np.linalg.det(np.asarray(tmp.vb))
        gvar2 = np.linalg.det(vb)
        ratio = (gvar1 / gvar2) ** (1 / (2 * p))
        if not np.isnan(ratio) and ratio >= 100:
            _warn("Standard errors of fixed effects appear to be unusually small. Treat results with caution.")
            return True
        if not np.isnan(ratio) and ratio <= 1 / 100:
            _warn("Standard errors of fixed effects appear to be unusually large. Treat results with caution.")
            return True
    except Exception:
        pass
    return False
