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

import warnings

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
    if fam == "binomial":
        mu = (x + 0.5) / (n + 1.0)  # glm's binomial mustart
        eta = np.log(mu / (1 - mu))
    else:
        mu = x + 0.1                # glm's poisson mustart
        eta = np.log(mu)
    devold = _deviance(x, n, eta, fam)
    beta = np.zeros(len(kept))
    w = None
    conv = False
    for it in range(maxit):
        if fam == "binomial":
            mu = expit(eta)
            w = n * mu * (1 - mu)
            z = (eta - off) + np.where(w > 0, (x - n * mu) / np.where(w > 0, w, 1.0), 0.0)
        else:
            mu = np.exp(eta)
            w = mu
            z = (eta - off) + (x - mu) / mu
        A = Xk.T @ (w[:, None] * Xk)
        beta = np.linalg.solve(A, Xk.T @ (w * z))
        eta = Xk @ beta + off
        dev = _deviance(x, n, eta, fam)
        conv = abs(dev - devold) / (abs(dev) + 0.1) < epsilon
        if conv:
            break
        devold = dev
    if not conv:
        warnings.warn("glm.fit: algorithm did not converge", UserWarning, stacklevel=2)
    if fam == "binomial":
        ll = binom_loglik(x, n, eta)
    else:
        ll = pois_loglik(x, eta)
    A = Xk.T @ (w[:, None] * Xk)          # working weights of the last iteration, as summary.glm()
    Vk = np.linalg.inv(A)
    coef = np.full(q, np.nan)
    coef[kept] = beta
    V = np.full((q, q), np.nan)
    V[np.ix_(kept, kept)] = Vk
    return dict(coef=coef, vcov=V, ll=ll, dev=_deviance(x, n, eta, fam), kept=kept, eta=eta, conv=conv)


def glm_binomial(X, x, n, maxit=25, tol=1e-8):
    """Binomial-logit GLM without offset (pilot S6 interface)."""
    return glm_fit(X, x, n, "binomial", None, maxit, tol)


def cell_saturated_ll(cl):
    """Log likelihood of the saturated cell model (mu_ij = x_ij), including the constant of the family."""
    from scipy.special import xlogy
    x, n = cl.x, cl.n
    if cl.fam == "poisson":
        return float(np.sum(xlogy(x, x) - x - gammaln(x + 1)))
    return float(np.sum(cl.choose + xlogy(x, x / n) + xlogy(n - x, (n - x) / n)))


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


def observed_vcov(cl, base_fn, zl_fn, par, nu, s, nagq, h=1e-3):
    """Inverse of the observed information (Hessian of -log marginal likelihood) over (par, nu).

    par: global parameters (fixed effects, then variance parameters); nu: per-cluster nuisance shifts
    (eta0 = base_fn(par) + nu_i * s) or None.  Finite differences with step h (as lme4's deriv12).
    Returns the full (G + k) x (G + k) covariance matrix (G = len(par)); lme4's vcov() of a glmer fit
    with nAGQ >= 1 is the fixed-effects block of this matrix."""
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
    return np.linalg.inv(H)
