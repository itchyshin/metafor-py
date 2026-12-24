# SPDX-License-Identifier: GPL-2.0-or-later
#
# Likelihood engine for slice S6 (rma_glmm), replacing the R calls glm() and lme4::glmer() used by
# rma.glmm() in metafor 5.3-4 (pinned commit 0031b3e).  See src/metafor/PROVENANCE-S6.md.
"""Binomial-logit GLM (IRLS) and clustered binomial-logit mixed models in plain numpy/scipy.

Every study i is a cluster of two binomial cells j = 0 (group 1), 1 (group 2).  Conditional on the
random effects u_i ~ N(0, I_d) (scaled as in lme4: b_i = L u_i, Sigma = L L'),

    x_ij ~ Binomial(n_ij, expit(eta0_ij + (Z L u_i)_j)),

and the cluster likelihood is integrated by adaptive Gauss-Hermite quadrature (d = 1, nAGQ > 1) or by
the Laplace approximation (nAGQ = 1, any d), exactly the two integrators glmer() offers.  The log
likelihood returned includes the binomial coefficient, i.e. it is on the scale of logLik(glm()).

Extension: a cluster may hold any number of cells (one cell per cluster gives the "one random effect per
observation" models of CM.AL, CM.EL (IRR), PLO and IRLN), the family is binomial(logit) or poisson(log), and
every cell may carry an offset (``Clusters(..., off=)``; the offset is added to ``eta0`` inside the engine).
"""

import math
import os
import platform
import sys
import warnings
from ._warn import MetaforWarning
from . import _fma as _fmamod

import numpy as np
from numpy.polynomial.hermite_e import hermegauss
from scipy import optimize
from scipy.special import expit, gammaln, logsumexp

LOG2PI = np.log(2 * np.pi)


# ---------------------------------------------------------------------------
# plain binomial GLM (logit link) by IRLS, as glm(cbind(x, n - x) ~ 0 + X, family = binomial)
# ---------------------------------------------------------------------------

def alias_columns(X, tol=1e-7):
    """Boolean mask of columns that are (numerically) linear combinations of earlier columns.

    Emulates the pivoting of LINPACK dqrdc2 as used by lm.fit()/glm.fit(): later columns are
    declared aliased (coefficient NA).  Modified Gram-Schmidt, relative tolerance as in glm.fit()."""
    X = np.asarray(X, float)
    q = X.shape[1]
    Q = []
    aliased = np.zeros(q, bool)
    for j in range(q):
        v = X[:, j].copy()
        n0 = np.linalg.norm(v)
        for b in Q:
            v = v - b * (b @ v)
        for b in Q:  # re-orthogonalise for stability
            v = v - b * (b @ v)
        nv = np.linalg.norm(v)
        if n0 == 0 or nv < tol * n0:
            aliased[j] = True
        else:
            Q.append(v / nv)
    return aliased


def binom_loglik(x, n, eta):
    """Sum of binomial log-pmf with logit link (includes the binomial coefficient)."""
    return float(np.sum(gammaln(n + 1) - gammaln(x + 1) - gammaln(n - x + 1) + x * eta - n * np.logaddexp(0, eta)))


def pois_loglik(x, eta):
    """Sum of Poisson log-pmf with log link (eta includes any offset)."""
    return float(np.sum(x * eta - np.exp(eta) - gammaln(x + 1)))


def glm_fit(X, x, n=None, fam="binomial", off=None, maxit=25, epsilon=1e-8):
    """IRLS of R's glm.fit() for the logit-binomial (n given) or log-Poisson GLM with an optional offset.

    Replicates glm.fit(): mustart, the convergence rule |dev - devold| / (|dev| + 0.1) < epsilon (control
    epsilon = 1e-8, maxit = 25), and the covariance matrix from the working weights of the last iteration (those at
    the mean before the last update), so that the result agrees with R's glm() to rounding, also when R stops
    before the exact maximum.  Aliased columns are dropped as R does (NaN coefficient).

    Returns dict(coef (NaN when aliased), vcov (full q x q, NaN rows/cols for aliased), ll, dev, kept, eta, conv)."""
    X = np.asarray(X, float)
    x = np.asarray(x, float)
    off = np.zeros(len(x)) if off is None else np.asarray(off, float)
    q = X.shape[1]
    if fam == "binomial":
        n = np.asarray(n, float)
        al = alias_columns(X[n > 0])   # zero-weight rows (n = 0) carry no information: R's QR ignores them
    else:
        al = alias_columns(X)
    kept = np.where(~al)[0]
    Xk = X[:, kept]
    if fam == "binomial" and not np.any(n > 0):
        raise GlmError("no observations informative at iteration 1")      # glm.fit(): every weight is zero
    if fam == "binomial":
        mu = (x + 0.5) / (n + 1.0)  # glm's binomial mustart
        eta = np.log(mu / (1 - mu))
    else:
        mu = x + 0.1                # glm's poisson mustart
        eta = np.log(mu)
    # R's binomial()$linkinv and $mu.eta (C code, family.c) do not follow the logit beyond |eta| = 30: the mean is
    # held at eps / (1 + eps) or 1 / (1 + eps) and mu.eta at eps (eps = .Machine$double.eps).  A cell without events
    # sends its coefficient towards infinity by one unit per iteration, so this is where glm.fit() stops for such a
    # cell, with the weights that enter its covariance matrix.  ee is the linear predictor that gives R's mean.
    leps = math.log(np.finfo(float).eps)
    eps_ = np.finfo(float).eps

    def r_eta(e):
        return np.where(e < -30.0, leps, np.where(e > 30.0, -leps, e)) if fam == "binomial" else e

    devold = _deviance(x, n, r_eta(eta), fam)
    beta = np.zeros(len(kept))
    w = None
    conv = False
    for it in range(maxit):
        if fam == "binomial":
            mu = expit(r_eta(eta))
            w = n * mu * (1 - mu)
            z = (eta - off) + np.where(w > 0, (x - n * mu) / np.where(w > 0, w, 1.0), 0.0)
            cl = (np.abs(eta) > 30.0) & (n > 0)
            if np.any(cl):                           # w = n mu.eta^2 / V(mu), z = eta + (y - mu) / mu.eta
                w = np.where(cl, n * eps_ ** 2 / (mu * (1 - mu)), w)
                z = np.where(cl, (eta - off) + (x / np.where(n > 0, n, 1.0) - mu) / eps_, z)
        else:
            mu = np.exp(eta)
            w = mu
            z = (eta - off) + (x - mu) / mu
        A = Xk.T @ (w[:, None] * Xk)
        beta = np.linalg.solve(A, Xk.T @ (w * z))
        eta = Xk @ beta + off
        dev = _deviance(x, n, r_eta(eta), fam)
        conv = abs(dev - devold) / (abs(dev) + 0.1) < epsilon
        if conv:
            break
        devold = dev
    if not conv:
        warnings.warn("glm.fit: algorithm did not converge", MetaforWarning, stacklevel=2)
    e10 = 10 * np.finfo(float).eps                     # glm.fit(): eps <- 10 * .Machine$double.eps, at the final mean
    if fam == "binomial":
        mu = expit(r_eta(eta))
        if np.any(mu > 1 - e10) or np.any(mu < e10):
            warnings.warn("glm.fit: fitted probabilities numerically 0 or 1 occurred", MetaforWarning, stacklevel=2)
    elif np.any(np.exp(eta) < e10):
        warnings.warn("glm.fit: fitted rates numerically 0 occurred", MetaforWarning, stacklevel=2)
    if fam == "binomial":
        ll = binom_loglik(x, n, r_eta(eta))
    else:
        ll = pois_loglik(x, eta)
    # summary.glm(): chol2inv() of the QR factor of the weighted design of the last iteration (the working weights
    # at the mean before the last update).  That matrix is symmetric to the bit; a general inverse of X'WX is not,
    # and with rare events its two triangles differ enough to change a Cholesky factor taken from one of them.
    try:
        if np.count_nonzero(w > 0) < len(kept):
            raise GlmError("fewer rows with a positive weight than coefficients")
        Vk = _gl_chol2inv_qr(Xk, w)
    except GlmError:
        Vk = np.linalg.inv(Xk.T @ (w[:, None] * Xk))
        Vk = (Vk + Vk.T) / 2
    coef = np.full(q, np.nan)
    coef[kept] = beta
    V = np.full((q, q), np.nan)
    V[np.ix_(kept, kept)] = Vk
    return dict(coef=coef, vcov=V, ll=ll, dev=_deviance(x, n, r_eta(eta), fam), kept=kept, eta=eta, conv=conv)


def glm_binomial(X, x, n, maxit=25, tol=1e-8):
    """Binomial-logit GLM without offset (pilot S6 interface)."""
    return glm_fit(X, x, n, "binomial", None, maxit, tol)


def cell_saturated_ll(cl):
    """Log likelihood of the saturated cell model (mu_ij = x_ij), including the constant of the family."""
    from scipy.special import xlogy
    x, n = cl.x, cl.n
    if cl.fam == "poisson":
        return float(np.sum(xlogy(x, x) - x - gammaln(x + 1)))
    pos = n > 0                      # a cell without observations (n = 0) has probability one: no contribution
    nn = np.where(pos, n, 1.0)
    return float(np.sum(cl.choose + xlogy(x, np.where(pos, x / nn, 1.0)) + xlogy(n - x, np.where(pos, (n - x) / nn, 1.0))))


def _deviance(x, n, eta, fam="binomial"):
    if fam == "poisson":
        mu = np.exp(eta)
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(x > 0, x * np.log(x / mu), 0.0) - (x - mu)
        return float(2 * np.sum(t))
    mu = expit(eta)
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = np.where(x > 0, x * np.log(x / (n * mu)), 0.0)
        t2 = np.where(n - x > 0, (n - x) * np.log((n - x) / (n * (1 - mu))), 0.0)
    return float(2 * np.sum(t1 + t2))


# ---------------------------------------------------------------------------
# clustered mixed model
# ---------------------------------------------------------------------------

class Clusters:
    """Data of k clusters of m cells each: counts x (k x m), sizes n (k x m; binomial only), optional offset
    (k x m, added to eta0 by every engine function) and family ("binomial" logit or "poisson" log)."""

    def __init__(self, x, n=None, off=None, fam="binomial"):
        self.fam = fam
        self.x = np.asarray(x, float)
        self.n = np.zeros_like(self.x) if n is None else np.asarray(n, float)
        self.off = np.zeros_like(self.x) if off is None else np.asarray(off, float)
        self.k = self.x.shape[0]
        if fam == "poisson":
            self.choose = -gammaln(self.x + 1)
        else:
            self.choose = gammaln(self.n + 1) - gammaln(self.x + 1) - gammaln(self.n - self.x + 1)
        self.choose_sum = self.choose.sum(axis=1)


def _cell_ll(cl, eta):
    """sum over cells of the kernel x*eta - cumulant(eta); eta has shape (k, m) or (k, nodes, m)."""
    if cl.fam == "poisson":
        return (cl.x * eta - np.exp(eta)).sum(axis=-1) if eta.ndim == 2 else \
            (cl.x[:, None, :] * eta - np.exp(eta)).sum(axis=-1)
    if eta.ndim == 2:
        return (cl.x * eta - cl.n * np.logaddexp(0, eta)).sum(axis=-1)
    return (cl.x[:, None, :] * eta - cl.n[:, None, :] * np.logaddexp(0, eta)).sum(axis=-1)


def _resid_w(cl, eta):
    """(x - mean, weight) of the cells at linear predictor eta (k x m)."""
    if cl.fam == "poisson":
        mu = np.exp(eta)
        return cl.x - mu, mu
    p = expit(eta)
    return cl.x - cl.n * p, cl.n * p * (1 - p)


def conditional_modes(cl, eta0, ZL, maxit=200, tol=1e-13):
    """Posterior mode u* (k x d) of each cluster's random effects (PIRLS, Newton with backtracking)."""
    k, d = cl.k, ZL.shape[1]
    eta0 = eta0 + cl.off
    u = np.zeros((k, d))

    def g(uu):
        return _cell_ll(cl, eta0 + uu @ ZL.T) - 0.5 * (uu ** 2).sum(axis=1)

    cur = g(u)
    for _ in range(maxit):
        eta = eta0 + u @ ZL.T
        r, w = _resid_w(cl, eta)
        grad = r @ ZL - u
        H = np.einsum("kj,ja,jb->kab", w, ZL, ZL) + np.eye(d)
        step = np.linalg.solve(H, grad[..., None])[..., 0]
        t = np.ones(k)
        for _ in range(40):
            new = g(u + t[:, None] * step)
            bad = new < cur - 1e-12 * (1 + np.abs(cur))
            if not bad.any():
                break
            t = np.where(bad, t / 2, t)
        u = u + t[:, None] * step
        cur = g(u)
        if np.max(np.abs(t[:, None] * step)) < tol:
            break
    return u


def cluster_loglik(cl, eta0, ZL, nagq=1, return_modes=False):
    """Per-cluster log marginal likelihood (vector of length k).

    nagq == 1 or d > 1: Laplace; d == 1 and nagq > 1: adaptive Gauss-Hermite with nagq nodes."""
    k, d = cl.k, ZL.shape[1]
    u = conditional_modes(cl, eta0, ZL)
    eta0 = eta0 + cl.off
    eta = eta0 + u @ ZL.T
    r, w = _resid_w(cl, eta)
    H = np.einsum("kj,ja,jb->kab", w, ZL, ZL) + np.eye(d)
    logdetH = np.linalg.slogdet(H)[1]
    if nagq == 1 or d > 1:
        ll = cl.choose_sum + _cell_ll(cl, eta) - 0.5 * (u ** 2).sum(axis=1) - 0.5 * logdetH
    else:
        z, wt = hermegauss(int(nagq))
        h = H[:, 0, 0]
        un = u[:, 0:1] + z[None, :] / np.sqrt(h)[:, None]                 # k x m
        etan = eta0[:, None, :] + un[..., None] * ZL[:, 0][None, None, :]  # k x m x cells
        l = _cell_ll(cl, etan)
        hh = l - 0.5 * un ** 2 - 0.5 * LOG2PI
        ll = cl.choose_sum + logsumexp(hh + 0.5 * z[None, :] ** 2 + np.log(wt)[None, :], axis=1) - 0.5 * logdetH
    if return_modes:
        return ll, u, w
    return ll


def profile_nuisance(cl, eta_base, s, ZL, nagq, nu0=None, h=1e-4, maxit=60, tol=1e-12):
    """Maximise each cluster's marginal likelihood over a per-cluster shift nu_i (eta0 = base + nu_i*s).

    Newton with numerical derivatives (central differences), vectorised over clusters."""
    k = cl.k
    s = np.asarray(s, float)[None, :]
    if nu0 is None:
        nu0 = np.zeros(k)
    nu = nu0.copy()

    def f(v):
        return cluster_loglik(cl, eta_base + v[:, None] * s, ZL, nagq)

    f0 = f(nu)
    for _ in range(maxit):
        fp, fm = f(nu + h), f(nu - h)
        g = (fp - fm) / (2 * h)
        H = (fp - 2 * f0 + fm) / h ** 2
        step = np.where(H < -1e-10, -g / np.where(H < -1e-10, H, -1.0), np.sign(g) * np.minimum(1.0, np.abs(g)))
        step = np.clip(step, -2, 2)
        t = np.ones(k)
        for _ in range(30):
            new = f(nu + t * step)
            bad = new < f0 - 1e-13 * (1 + np.abs(f0))
            if not bad.any():
                break
            t = np.where(bad, t / 2, t)
        nu = nu + t * step
        f0 = f(nu)
        if np.max(np.abs(t * step)) < tol:
            break
    return nu, f0


def fixed_vcov(cl, Xfull, eta0, ZL):
    """lme4-style covariance matrix of the fixed effects at given (eta0, theta):

        V^{-1} = X'WX - sum_i  B_i C_i^{-1} B_i',  B_i = X_i'W_i Z_i L,  C_i = I + L'Z_i'W_iZ_i L,

    with W the IRLS weights at the conditional modes (Schur complement of the penalised Hessian)."""
    k, d = cl.k, ZL.shape[1]
    u = conditional_modes(cl, eta0, ZL)
    _, w = _resid_w(cl, eta0 + cl.off + u @ ZL.T)
    q = Xfull.shape[1]
    Xr = Xfull.reshape(k, -1, q)
    A = np.einsum("kj,kja,kjb->ab", w, Xr, Xr)
    B = np.einsum("kj,kja,jb->kab", w, Xr, ZL)             # k x q x d
    C = np.einsum("kj,ja,jb->kab", w, ZL, ZL) + np.eye(d)
    Ci = np.linalg.inv(C)
    Vinv = A - np.einsum("kad,kde,kbe->ab", B, Ci, B)
    return np.linalg.inv(Vinv)


def maximise(negll_and_grad, x0, lower, upper):
    """Bounded quasi-Newton maximisation helper (L-BFGS-B, tight tolerances)."""
    bounds = list(zip(lower, upper))
    res = optimize.minimize(negll_and_grad, x0, jac=True, method="L-BFGS-B", bounds=bounds,
                            options=dict(maxiter=500, maxfun=5000, ftol=1e-15, gtol=1e-9, maxcor=20))
    return res


def numgrad(fun, par, lower, upper, eps=1e-5):
    """Central difference gradient of fun at par (one-sided at a bound)."""
    g = np.zeros(len(par))
    for i in range(len(par)):
        lo = par.copy()
        hi = par.copy()
        hi[i] += eps
        lo[i] -= eps
        if lower[i] is not None and lo[i] < lower[i]:
            lo[i] = par[i]
            g[i] = (fun(hi) - fun(lo)) / eps
        else:
            g[i] = (fun(hi) - fun(lo)) / (2 * eps)
    return g


def observed_vcov(cl, base_fn, zl_fn, par, nu, s, nagq, h=1e-3, flat=None):
    """Inverse of the observed information (Hessian of -log marginal likelihood) over (par, nu).

    par: global parameters (fixed effects, then variance parameters); nu: per-cluster nuisance shifts
    (eta0 = base_fn(par) + nu_i * s) or None.  Finite differences with step h (as lme4's deriv12).
    Returns the full (G + k) x (G + k) covariance matrix (G = len(par)); lme4's vcov() of a glmer fit
    with nAGQ >= 1 is the fixed-effects block of this matrix.

    flat: boolean mask of clusters whose shift has no finite maximum (the likelihood of such a cluster tends to a
    constant, so the shift carries no information).  Their rows and columns are left out of the Hessian, whose
    entries there are rounding noise, and come back as NaN."""
    par = np.asarray(par, float)
    G = len(par)
    k = cl.k
    sv = None if s is None else np.asarray(s, float)[None, :]

    def f(pp, nn):
        base = base_fn(pp)
        if nn is not None:
            base = base + nn[:, None] * sv
        return cluster_loglik(cl, base, zl_fn(pp), nagq)

    zero = np.zeros(k)
    nu_ = None if nu is None else np.asarray(nu, float)
    H = np.zeros((G + (k if nu is not None else 0),) * 2)
    f0 = f(par, nu_)
    e = np.eye(G) * h
    fp = [f(par + e[a], nu_).sum() for a in range(G)]
    fm = [f(par - e[a], nu_).sum() for a in range(G)]
    for a in range(G):
        H[a, a] = -(fp[a] - 2 * f0.sum() + fm[a]) / h ** 2
        for b in range(a + 1, G):
            v = (f(par + e[a] + e[b], nu_).sum() - f(par + e[a] - e[b], nu_).sum()
                 - f(par - e[a] + e[b], nu_).sum() + f(par - e[a] - e[b], nu_).sum()) / (4 * h ** 2)
            H[a, b] = H[b, a] = -v
    if nu is not None:
        fnp, fnm = f(par, nu_ + h), f(par, nu_ - h)
        H[G + np.arange(k), G + np.arange(k)] = -(fnp - 2 * f0 + fnm) / h ** 2
        for a in range(G):
            v = (f(par + e[a], nu_ + h) - f(par + e[a], nu_ - h) - f(par - e[a], nu_ + h) + f(par - e[a], nu_ - h)) / (4 * h ** 2)
            H[a, G + np.arange(k)] = H[G + np.arange(k), a] = -v
        if flat is not None and np.any(flat):
            keep = np.concatenate([np.arange(G), G + np.where(~np.asarray(flat, bool))[0]])
            V = np.full(H.shape, np.nan)
            V[np.ix_(keep, keep)] = np.linalg.inv(H[np.ix_(keep, keep)])
            return V
    return np.linalg.inv(H)


# ---------------------------------------------------------------------------
# binomial GLM with a log or identity link (measures RR, PLN and RD, PR of rma_glmm): R's glm.fit()
# ---------------------------------------------------------------------------
# Translated from the Julia port (src/port/glmm_engine.jl: _gl_family, _ref_dnrm2, _ref_ddot, _gl_dqrls, _ref_dgemv,
# _gl_glm), which follows R's glm.fit(), LINPACK dqrdc2 / dqrsl and the reference BLAS of R 4.6.0.

class GlmError(ArithmeticError):
    """An error of R's glm.fit() (no valid starting values, step size cannot be corrected, ...)."""


_EPS = np.finfo(float).eps
_GL_THRESH = 30.0
# The least-squares step of glm.fit() for the identity and log links (R's Cdqrls = LINPACK dqrdc2 / dqrsl) through the BLAS call order of R itself
# (_rlinalg, scipy's BLAS: Apple's vecLib on the oracle machine): ON by default on macOS arm64 only, the platform whose arithmetic it reproduces; OFF
# elsewhere (_gl_dqrls: the arithmetic of R's reference BLAS).  METAFOR_GLM_VECLIB=0 opts out, =1 opts in.  The sign of a last-bit residue decides
# whether R's saturated identity-link fit of the PR_li_EE case survives its first step (see tests/port/test_l8_glm_identity_veclib_17dec.py).
_VECLIB_GLM = {"1": True, "0": False}.get(os.environ.get("METAFOR_GLM_VECLIB", "").strip(),
                                          sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64"))
_GL_INVEPS = 1.0 / _EPS


def _gl_family(link):
    """linkfun, linkinv, mu.eta of binomial(link) as R's make.link() / C code computes them (arrays)."""
    if link == "logit":
        def linkfun(mu):
            return np.log(mu / (1 - mu))

        def linkinv(eta):
            with np.errstate(over="ignore"):
                t = np.where(eta < -_GL_THRESH, _EPS, np.where(eta > _GL_THRESH, _GL_INVEPS, np.exp(eta)))
            return t / (1 + t)

        def mueta(eta):
            with np.errstate(over="ignore"):
                o = 1 + np.exp(eta)
                return np.where((eta > _GL_THRESH) | (eta < -_GL_THRESH), _EPS, np.exp(eta) / (o * o))
    elif link == "log":
        def linkfun(mu):
            return np.log(mu)

        def linkinv(eta):
            with np.errstate(over="ignore"):
                return np.maximum(np.exp(eta), _EPS)
        mueta = linkinv
    elif link == "identity":
        def linkfun(mu):
            return np.asarray(mu, float).copy()

        def linkinv(eta):
            return np.asarray(eta, float).copy()

        def mueta(eta):
            return np.ones(len(eta))
    else:
        raise ValueError("unknown link '%s'" % link)
    return linkfun, linkinv, mueta


def _gl_validmu(mu):
    return bool(np.all(np.isfinite(mu) & (mu > 0) & (mu < 1)))


def _gl_devres_sum(y, mu, wt):
    """Sum of R's binomial_dev_resids (NaN for a mean outside [0, 1]), accumulated in the order of the cells."""
    def ylogy(a, b):
        with np.errstate(all="ignore"):
            r = a / b
            return np.where(a != 0, np.where(r < 0, np.nan, a * np.log(r)), 0.0)
    d = 2 * wt * (ylogy(y, mu) + ylogy(1 - y, 1 - mu))
    s = 0.0
    for v in d.tolist():
        s += v
    return s


def _ref_dnrm2(x):
    """dnrm2 of the reference BLAS (LAPACK 3.10 dnrm2.f90, Blue's scaling), products accumulated with fma."""
    fma = _fmamod.fma            # math.fma on Python >= 3.13, the exact fallback before
    tsml, tbig, ssml, sbig = 2.0 ** -511, 2.0 ** 486, 2.0 ** 537, 2.0 ** -538
    notbig = True
    asml = amed = abig = 0.0
    for v in x:
        ax = abs(v)
        if ax > tbig:
            abig = fma(ax * sbig, ax * sbig, abig)
            notbig = False
        elif ax < tsml:
            if notbig:
                asml = fma(ax * ssml, ax * ssml, asml)
        else:
            amed = fma(ax, ax, amed)
    if abig > 0:
        if amed > 0 or amed != amed:
            abig = fma(amed * sbig, sbig, abig)
        return (1 / sbig) * math.sqrt(abig)
    if asml > 0:
        if amed > 0 or amed != amed:
            amed = math.sqrt(amed)
            asml = math.sqrt(asml) / ssml
            ymin, ymax = (amed, asml) if asml > amed else (asml, amed)
            return math.sqrt(ymax ** 2 * (1 + (ymin / ymax) ** 2))
        return (1 / ssml) * math.sqrt(asml)
    return math.sqrt(amed)


def _gl_dqrls(A, yv, tol=1e-11):
    """R's Cdqrls(x, y, tol): coefficients (0 for the columns dqrdc2 pivots out) and the rank.  LINPACK dqrdc2
    (Householder QR with R's limited column pivoting) and dqrsl with the arithmetic of R's reference BLAS."""
    fma = _fmamod.fma            # math.fma on Python >= 3.13, the exact fallback before
    A = np.asarray(A, float)
    n, p = A.shape
    cols = [A[:, j].tolist() for j in range(p)]            # column-major, as LINPACK
    qraux = [_ref_dnrm2(c) for c in cols]
    work1 = list(qraux)
    work2 = [1.0 if v == 0 else v for v in qraux]
    jpvt = list(range(p))
    k = p + 1                                               # 1-based count, as in dqrdc2
    for l in range(min(n, p)):
        while not (l + 1 >= k or qraux[l] >= work2[l] * tol):
            for seq in (cols, jpvt, qraux, work1, work2):   # move column l to the end
                seq.append(seq.pop(l))
            k -= 1
        if l == n - 1:
            break
        cl_ = cols[l]
        nrmxl = _ref_dnrm2(cl_[l:])
        if nrmxl == 0:
            continue
        if cl_[l] != 0:
            nrmxl = math.copysign(nrmxl, cl_[l])
        sc = 1.0 / nrmxl
        for i in range(l, n):
            cl_[i] *= sc
        cl_[l] = 1.0 + cl_[l]
        for j in range(l + 1, p):
            cj = cols[j]
            s = 0.0
            for i in range(l, n):
                s = fma(cl_[i], cj[i], s)
            t = -s / cl_[l]
            for i in range(l, n):
                cj[i] = fma(t, cl_[i], cj[i])
            if qraux[j] != 0:
                tt = max(1.0 - (abs(cj[l]) / qraux[j]) ** 2, 0.0)
                if abs(tt) < 1e-6:
                    qraux[j] = _ref_dnrm2(cj[l + 1:])
                    work1[j] = qraux[j]
                else:
                    qraux[j] *= math.sqrt(tt)
        qraux[l] = cl_[l]
        cl_[l] = -nrmxl
    k = min(k - 1, n)
    qty = np.asarray(yv, float).tolist()
    for j in range(min(k, n - 1)):
        if qraux[j] == 0:
            continue
        cj = cols[j]
        temp = cj[j]
        cj[j] = qraux[j]
        s = 0.0
        for i in range(j, n):
            s = fma(cj[i], qty[i], s)
        t = -s / cj[j]
        for i in range(j, n):
            qty[i] = fma(t, cj[i], qty[i])
        cj[j] = temp
    b = qty[:k]
    for j in range(k - 1, -1, -1):
        b[j] /= cols[j][j]
        t = -b[j]
        for i in range(j):
            b[i] = fma(t, cols[j][i], b[i])
    coef = np.zeros(p)
    for a in range(k):
        coef[jpvt[a]] = b[a]
    return coef, k


def _gl_dqrls_veclib(A, yv, tol=1e-11):
    """_gl_dqrls with R's BLAS call order through scipy's BLAS (_rlinalg.dqrdc2 / dqrcf): same coefficients and rank, same pivoting."""
    from . import _rlinalg as _rl
    A = np.asfortranarray(np.array(A, float))
    y = np.asfortranarray(np.array(yv, float).reshape(-1, 1))
    qraux, jpvt, k = _rl.dqrdc2(A, tol)
    b = _rl.dqrcf(A, qraux, k, y)
    coef = np.zeros(A.shape[1])
    for a in range(k):
        coef[jpvt[a]] = b[a, 0]
    return coef, k


def _gl_chol2inv_qr(Xk, wlast):
    """R's unscaled covariance of a glm: chol2inv() of the R factor of dqrdc2 on the weighted design of the last IRLS step (LAPACK dpotri)."""
    from scipy.linalg import lapack
    from . import _rlinalg as _rl
    good = wlast > 0
    A = np.asfortranarray(Xk[good] * np.sqrt(wlast[good])[:, None])
    q = A.shape[1]
    qraux, jpvt, rank = _rl.dqrdc2(A, 1e-11)
    if rank < q or jpvt != list(range(q)):
        raise GlmError("the last weighted design is rank deficient")
    Rm = np.triu(A[:q, :q])
    inv, info = lapack.dpotri(Rm, lower=0)
    if info != 0:
        raise GlmError("chol2inv: the leading minor of order %d is not positive definite" % info)
    V = np.triu(inv)
    return V + np.triu(V, 1).T


def _ref_dgemv(X, b):
    """x %*% b with the reference dgemv (column by column, fused multiply-add)."""
    fma = _fmamod.fma            # math.fma on Python >= 3.13, the exact fallback before
    n, p = X.shape
    y = [0.0] * n
    for j in range(p):
        t = float(b[j])
        col = X[:, j].tolist()
        for i in range(n):
            y[i] = fma(t, col[i], y[i])
    return np.array(y)


def glm_fit_link(X, x, n, link, off=None, maxit=25, epsilon=1e-8):
    """R's glm(cbind(x, n - x) ~ 0 + X, family = binomial(link)) for link "logit", "log" or "identity", reproduced
    iteration by iteration (glm.fit: mustart, IRLS, stopping rule, step halving when the deviance is not finite or
    a fitted mean leaves (0, 1), link clamping).  Aliased columns are dropped and reported as NaN.

    Returns dict(coef, vcov, ll, dev, kept, conv, mu, eta, warnings); ``warnings`` holds the messages glm.fit() would
    give.  The errors of glm.fit() are raised as GlmError."""
    X = np.asarray(X, float)
    x = np.asarray(x, float)
    wts = np.asarray(n, float)
    N, q = X.shape
    off = np.zeros(N) if off is None else np.asarray(off, float)
    linkfun, linkinv, mueta = _gl_family(link)
    gwarn = []
    y = np.where(wts > 0, x / np.where(wts > 0, wts, 1.0), 0.0)
    mustart = (wts * y + 0.5) / (wts + 1)
    pos = wts > 0
    al = alias_columns(X if pos.all() else X[pos])     # R: the QR uses only the rows with positive weight
    kept = np.where(~al)[0]
    Xk = X[:, kept]
    eta = linkfun(mustart)
    mu = linkinv(eta)
    if not _gl_validmu(mu):
        raise GlmError("cannot find valid starting values: please specify some")
    rls = link in ("identity", "log")

    def lin(start):
        return (_ref_dgemv(Xk, start) if rls else Xk @ start) + off

    boundary = False
    devold = _gl_devres_sum(y, mu, wts)
    start = np.zeros(len(kept))
    coefold = None
    wlast = np.zeros(N)
    conv = False
    for _ in range(maxit):
        me = mueta(eta)
        varmu = mu * (1 - mu)
        if np.any(np.isnan(varmu[pos])):
            raise GlmError("NAs in V(mu)")
        if np.any(varmu[pos] == 0):
            raise GlmError("0s in V(mu)")
        good = pos & (me != 0)
        z = (eta - off)[good] + (y - mu)[good] / me[good]
        w = np.sqrt(wts[good] * me[good] ** 2 / varmu[good])
        if rls:
            start = (_gl_dqrls_veclib if _VECLIB_GLM else _gl_dqrls)(Xk[good] * w[:, None], z * w, tol=min(1e-7, epsilon / 1000))[0]
        else:
            start = np.linalg.lstsq(Xk[good] * w[:, None], z * w, rcond=None)[0]
        wlast = np.zeros(N)
        wlast[good] = w ** 2
        eta = lin(start)
        mu = linkinv(eta)
        dev = _gl_devres_sum(y, mu, wts)
        boundary = False
        if not np.isfinite(dev):
            if coefold is None:
                raise GlmError("no valid set of coefficients has been found: please supply starting values")
            gwarn.append("step size truncated due to divergence")
            boundary = True
            ii = 1
            while not np.isfinite(dev):
                if ii > maxit:
                    raise GlmError("inner loop 1; cannot correct step size")
                ii += 1
                start = (start + coefold) / 2
                eta = lin(start)
                mu = linkinv(eta)
                dev = _gl_devres_sum(y, mu, wts)
        if not _gl_validmu(mu):
            if coefold is None:
                raise GlmError("no valid set of coefficients has been found: please supply starting values")
            gwarn.append("step size truncated: out of bounds")
            boundary = True
            ii = 1
            while not _gl_validmu(mu):
                if ii > maxit:
                    raise GlmError("inner loop 2; cannot correct step size")
                ii += 1
                start = (start + coefold) / 2
                eta = lin(start)
                mu = linkinv(eta)
                dev = _gl_devres_sum(y, mu, wts)
        if abs(dev - devold) / (abs(dev) + 0.1) < epsilon:
            conv = True
            devold = dev
            break
        devold = dev
        coefold = start.copy()
    dev = devold
    if not conv:
        gwarn.append("glm.fit: algorithm did not converge")
    if boundary:
        gwarn.append("glm.fit: algorithm stopped at boundary value")
    e10 = 10 * _EPS
    if np.any((mu > 1 - e10) | (mu < e10)):
        gwarn.append("glm.fit: fitted probabilities numerically 0 or 1 occurred")
    if rls and _VECLIB_GLM:
        Vk = _gl_chol2inv_qr(Xk, wlast)      # summary.glm: chol2inv(Qr$qr[p1, p1]) of the last IRLS step, in R's BLAS order
    else:
        A = Xk.T @ (wlast[:, None] * Xk)
        try:
            Vk = np.linalg.inv(A)
        except np.linalg.LinAlgError as err:
            raise GlmError(str(err))
    coef = np.full(q, np.nan)
    coef[kept] = start
    V = np.full((q, q), np.nan)
    V[np.ix_(kept, kept)] = Vk
    ll = 0.0
    with np.errstate(all="ignore"):
        terms = (gammaln(wts + 1) - gammaln(x + 1) - gammaln(wts - x + 1)) + x * np.log(mu) + (wts - x) * np.log1p(-mu)
    for i in range(N):
        if wts[i] > 0:
            ll += float(terms[i])
    return dict(coef=coef, vcov=V, ll=ll, dev=dev, kept=kept, conv=conv, mu=mu, eta=eta, warnings=gwarn)
