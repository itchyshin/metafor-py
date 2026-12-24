# SPDX-License-Identifier: GPL-2.0-or-later
#
# Fitting sequence of lme4::glmer() (lme4 2.0-1) as rma.glmm() of metafor 5.3-4 uses it.  The simplex
# search follows the Nelder_Mead class of lme4 (src/optimizer.cpp, GPL (>= 2), Copyright (C) the lme4
# authors; itself adapted from NLopt); deriv12() and the glmer() / optwrap() / vcov.merMod() control flow
# follow the R code of lme4 (R/deriv.R, R/modular.R, R/lmer.R, R/vcov.R).  Written for this package in
# numpy; no lme4 code is called.
"""glmer() as rma.glmm() calls it: two optimisation stages, lme4's simplex search and lme4's covariance matrix.

R's glmer() does not stop at the maximum of the likelihood.  With the default control settings it

1. minimises the deviance with ``nAGQ = 0`` (fixed effects and random effects found together by
   penalised iteratively reweighted least squares) over the covariance parameters ``theta`` only (bobyqa);
2. starts lme4's own Nelder-Mead simplex search from that point over ``(theta, beta)`` with step sizes
   ``0.2 * (0.1, min(se(beta), 10))`` and stops when the simplex is smaller than ``5e-4`` times those steps
   in every coordinate.  The best point visited is the estimate;
3. takes the covariance matrix of the fixed effects from a finite-difference Hessian of the deviance
   (``deriv12()``, step ``1e-4``) when the model has fewer than 20 parameters, fewer than 10000 rows and is
   not singular, and otherwise from the weighted least-squares factor ('RX').  When the deviance is flat in a
   coefficient (second difference below the rounding of the deviance), R's choice between the two depends
   on the last bit of the function values; off the exact path (see below) this module then takes 'RX' unless
   a wider step shows that the entry is a real curvature (``_flat_unresolved``).

The stopping point of step 2 is typically 1e-4 to 1e-2 standard errors away from the maximum, and the
finite-difference Hessian is taken at that point, so results that depend on the fit (coefficients,
standard errors, test statistics, p-values) differ from those at the exact maximum in the third to
fifth digit.  This module reproduces the three steps so that rma_glmm() returns what R returns.

The function of step 1 is itself not the converged ``nAGQ = 0`` deviance: every evaluation restarts the
inner iteration from one fixed linear predictor and stops at a relative change of 1e-7 (class
``Deviance0``).  Its minimum over theta can lie 1e-5 to 1e-4 away from the minimum of the converged
function, and the fixed effects left by its last evaluation are the start of step 2.

On macOS arm64 (default since 15 December 2026; ``METAFOR_GLMM_EXACT`` overrides) glmer() and glmer_link() run
on lme4's own arithmetic (metafor._lme4_exact: merPredD and glmResp operation for operation as the CRAN arm64 macOS binary of lme4 2.0-1 computes them) for one scalar
random-effects term and for (group || study), with R's first-stage optimiser (``_stage1_bobyqa``: lme4's optwrap
calling minqa::bobyqa, translated in metafor._bobyqa).  On arm64 macOS the deviance is then lme4's bit for bit at
every point R evaluates, and both stages take R's steps (checked against R's evaluation traces).  Correlated terms
((group | study), cor = TRUE) and ``_EXACT = False`` keep the earlier path: ``Deviance0`` minimised by ``_stage1``
(L-BFGS-B and a Newton polish), whose start of step 2 agrees with R to about 1e-7, not to rounding.
Steps 2 and 3 are followed decision by decision.  In most fits the simplex search then takes the same
decisions as in R (same number of evaluations) and the result agrees to 1e-6 or better; where one
comparison in the search falls the other way the end point differs by up to about 1e-3 standard errors.
"""

import os
import platform
import sys

import numpy as np
from scipy import optimize

from . import _glmm
from ._bobyqa import minqa_bobyqa

_DBL_MIN = np.finfo(float).tiny
_SING_TOL = 1e-4          # lme4:::getSingTol()
_BOUNDARY_TOL = 1e-5      # glmerControl(boundary.tol)
_NPARMAX = 20             # glmerControl(check.conv.nparmax)
_NOBSMAX = 10000          # glmerControl(check.conv.nobsmax)
# glmer() / glmer_link() on lme4's own arithmetic (_lme4_exact) with minqa's bobyqa in the first stage: ON by default on
# macOS arm64 only, the platform whose arithmetic it reproduces (CRAN's lme4 binary, Apple libm, fused multiply-add);
# OFF elsewhere (the earlier path: Deviance0 minimised by _stage1).  METAFOR_GLMM_EXACT=0 opts out, =1 opts in.
_DEFAULT_EXACT = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_EXACT = {"1": True, "0": False}.get(os.environ.get("METAFOR_GLMM_EXACT", "").strip(), _DEFAULT_EXACT)


# ----------------------------------------------------------------------------------------------------------------
# lme4's Nelder-Mead simplex search
# ----------------------------------------------------------------------------------------------------------------

def _rowsum(pts):
    """Sum of the simplex vertices per coordinate: left to right as Eigen's rowwise().sum() on the exact path; numpy's
    sum (the earlier behaviour) otherwise."""
    return np.add.accumulate(pts, axis=1)[:, -1] if _EXACT else pts.sum(axis=1)


def _close(a, b):
    return abs(a - b) <= 1e-13 * (abs(a) + abs(b))


class _NelderMead:
    """Reverse-communication simplex search of lme4 (class Nelder_Mead): ask ``xeval``, tell ``newf(f)``."""

    ALPHA, BETA, GAMM, DELTA = 1.0, 0.5, 2.0, 0.5

    def __init__(self, lb, ub, xstep, x, xt, maxeval=10000, xtol_rel=1e-7):
        n = len(x)
        self.n, self.lb, self.ub, self.xt = n, lb, ub, xt
        self.maxeval, self.xtol_rel = maxeval, xtol_rel
        if np.any(x - lb < 0) or np.any(ub - x < 0):
            raise ValueError("initial x is not feasible")
        self.pts = np.tile(x[:, None], (1, n + 1))
        self.vals = np.full(n + 1, _DBL_MIN)
        for i in range(n):
            j = i + 1
            self.pts[i, j] += xstep[i]
            if self.pts[i, j] > ub[i]:
                self.pts[i, j] = ub[i] if (ub[i] - x[i]) > abs(xstep[i]) * 0.1 else x[i] - abs(xstep[i])
            if self.pts[i, j] < lb[i]:
                if (x[i] - lb[i]) > abs(xstep[i]) * 0.1:
                    self.pts[i, j] = lb[i]
                else:
                    self.pts[i, j] = x[i] + abs(xstep[i])
                    if self.pts[i, j] > ub[i]:
                        self.pts[i, j] = 0.5 * ((ub[i] if (ub[i] - x[i]) > (x[i] - lb[i]) else lb[i]) + x[i])
            if _close(self.pts[i, j], x[i]):
                raise ValueError("cannot generate a feasible simplex")
        self.xeval = x.copy()
        self.xcur = x.copy()
        self.x = x.copy()
        self.minf = np.inf
        self.init_pos = 0
        self.nevals = 0
        self.stage = "restart"
        self.f_old = np.nan
        self.il = self.ih = 0
        self.fl = self.fh = np.nan
        self.c = x.copy()

    def newf(self, f):
        """Returns 'active', 'xcvg' or 'evals'."""
        self.nevals += 1
        if f < self.minf:
            self.minf = f
            self.x = self.xeval.copy()
        if self.maxeval > 0 and self.nevals > self.maxeval:
            return "evals"
        if self.init_pos <= self.n:
            return self._init(f)
        if self.stage == "restart":
            return self._restart()
        if self.stage == "postreflect":
            return self._postreflect(f)
        if self.stage == "postexpand":
            return self._postexpand(f)
        return self._postcontract(f)

    def _init(self, f):
        self.vals[self.init_pos] = f
        self.init_pos += 1
        if self.init_pos > self.n:
            return self._restart()
        self.xeval = self.pts[:, self.init_pos].copy()
        return "active"

    def _reflectpt(self, c, scale, xold):
        xnew = np.minimum(np.maximum(c + scale * (c - xold), self.lb), self.ub)
        tol = 1e-13
        equalc = bool(np.all(np.abs(xnew - c) <= tol * (np.abs(xnew) + np.abs(c))))
        equalold = bool(np.all(np.abs(xnew - xold) <= tol * (np.abs(xnew) + np.abs(xold))))
        return not (equalc or equalold), xnew

    def _restart(self):
        self.il = int(np.argmin(self.vals))
        self.ih = int(np.argmax(self.vals))
        self.fl, self.fh = self.vals[self.il], self.vals[self.ih]
        self.c = (_rowsum(self.pts) - self.pts[:, self.ih]) / self.n
        dev = np.max(np.abs(self.pts - self.c[:, None]), axis=1)
        # nl_stop::x(0, dev): every coordinate passes relstop(0, dev_i, xtol_rel, xtol_abs_i)
        if bool(np.all((dev < self.xt) | (dev < self.xtol_rel * dev * 0.5) | (dev == 0.0))):
            return "xcvg"
        ok, self.xcur = self._reflectpt(self.c, self.ALPHA, self.pts[:, self.ih])
        if not ok:
            return "xcvg"
        self.xeval = self.xcur.copy()
        self.stage = "postreflect"
        return "active"

    def _postreflect(self, f):
        if f < self.fl:
            ok, self.xeval = self._reflectpt(self.c, self.GAMM, self.pts[:, self.ih])
            if not ok:
                return "xcvg"
            self.stage = "postexpand"
            self.f_old = f
            return "active"
        if f < self.fh:
            self.vals[self.ih] = f
            self.pts[:, self.ih] = self.xeval
            return self._restart()
        ok, self.xcur = self._reflectpt(self.c, -self.BETA if self.fh <= f else self.BETA, self.pts[:, self.ih])
        if not ok:
            return "xcvg"
        self.f_old = f
        self.xeval = self.xcur.copy()
        self.stage = "postcontract"
        return "active"

    def _postexpand(self, f):
        if f < self.vals[self.ih]:
            self.pts[:, self.ih] = self.xeval
            self.vals[self.ih] = f
        else:
            self.pts[:, self.ih] = self.xcur
            self.vals[self.ih] = self.f_old
        return self._restart()

    def _postcontract(self, f):
        if f < self.f_old and f < self.fh:
            self.pts[:, self.ih] = self.xeval
            self.vals[self.ih] = f
            return self._restart()
        for i in range(self.n + 1):
            if i != self.il:
                ok, xe = self._reflectpt(self.pts[:, self.il].copy(), -self.DELTA, self.pts[:, i].copy())
                self.xeval = xe
                if not ok:
                    return "xcvg"
                self.pts[:, i] = xe
        self.init_pos = 0
        self.xeval = self.pts[:, 0].copy()
        return "active"


def nelder_mead(fn, par, lower, upper, xst=None, xt=None, maxfun=10000):
    """lme4::Nelder_Mead(fn, par, lower, upper, control = list(xst, xt, maxfun)).

    Returns dict(par, fval, feval, status); status is 'xcvg' (converged) or 'evals' (stopped at maxfun)."""
    par = np.asarray(par, float)
    n = len(par)
    lower = np.broadcast_to(np.asarray(lower, float), (n,)).copy()
    upper = np.broadcast_to(np.asarray(upper, float), (n,)).copy()
    xst = np.full(n, 0.02) if xst is None else np.asarray(xst, float)
    xt = xst * 5e-4 if xt is None else np.asarray(xt, float)
    nm = _NelderMead(lower, upper, xst, par, xt, maxeval=int(maxfun))
    it = 0
    while True:
        it += 1
        res = nm.newf(fn(nm.xeval))
        if res != "active":
            break
    return dict(par=nm.x.copy(), fval=float(nm.minf), feval=it, status=res)


def deriv12(fun, x, delta=1e-4, fx=None):
    """lme4:::deriv12(fun, x, delta, fx) without bounds: central-difference gradient and Hessian."""
    x = np.asarray(x, float)
    nx = len(x)
    if fx is None:
        fx = fun(x)
    H = np.full((nx, nx), np.nan)
    g = np.zeros(nx)
    xadd, xsub = x + delta, x - delta

    def spos(pairs):
        b = x.copy()
        for src, pos in pairs:
            b[pos] = src[pos]
        return b

    for j in range(nx):
        fadd = fun(spos([(xadd, j)]))
        fsub = fun(spos([(xsub, j)]))
        H[j, j] = fadd / delta ** 2 - 2 * fx / (delta * delta) + fsub / delta ** 2
        g[j] = (fadd - fsub) / (delta + delta)
        for i in range(j):
            H[i, j] = H[j, i] = (fun(spos([(xadd, i), (xadd, j)])) / (delta + delta) ** 2
                                 - fun(spos([(xadd, i), (xsub, j)])) / (delta + delta) ** 2
                                 - fun(spos([(xsub, i), (xadd, j)])) / (delta + delta) ** 2
                                 + fun(spos([(xsub, i), (xsub, j)])) / (delta + delta) ** 2)
    return g, H


# ----------------------------------------------------------------------------------------------------------------
# stage 1: nAGQ = 0 (fixed effects and random effects estimated together, theta optimised)
# ----------------------------------------------------------------------------------------------------------------

def _bd0(x, np_):
    """R's bd0(x, np) = x log(x / np) + np - x for arrays (nmath/bd0.c): the series in (x - np) / (x + np) when x
    and np are close, so that the result keeps full precision where the two terms of the definition cancel."""
    x, np_ = np.asarray(x, float), np.asarray(np_, float)
    out = np.empty(x.shape)
    with np.errstate(all="ignore"):
        near = np.abs(x - np_) < 0.1 * (x + np_)
        if near.any():
            xs, ns = x[near], np_[near]
            d = xs - ns
            v = d / (xs + ns)
            sv = (d * 0.5) * v
            ej = xs * v
            v = v * v
            for jj in range(1, 1000):
                ej = ej * v
                s1 = sv + ej / ((jj << 1) + 1)
                if np.array_equal(s1, sv):
                    break
                sv = s1
            out[near] = 2.0 * sv
    if not near.all():
        from .r_sample import _bd0 as bd0_scalar
        for idx in zip(*np.where(~near)):
            try:
                out[idx] = bd0_scalar(float(x[idx]), float(np_[idx]))
            except (ValueError, ZeroDivisionError, OverflowError):
                out[idx] = np.inf
    return out


def _ll_consts(cl):
    """The parts of R's dbinom(x, n, p, log = TRUE) / dpois(x, mu, log = TRUE) that do not depend on the mean:
    Stirling-series error terms and the factor of 2 pi (nmath/dbinom.c, nmath/dpois.c)."""
    v = getattr(cl, "_ll_consts_lme4", None)
    if v is None:
        from .r_sample import _M_LN_2PI, _stirlerr
        x, n = cl.x.reshape(-1), cl.n.reshape(-1)
        c, h = np.zeros(len(x)), np.zeros(len(x))
        for i, (xi, ni) in enumerate(zip(x, n)):
            xi, ni = float(xi), float(ni)
            if cl.fam == "poisson":
                if xi > 0:
                    c[i], h[i] = -_stirlerr(xi), 0.5 * (_M_LN_2PI + np.log(xi))
            elif 0 < xi < ni:
                c[i] = _stirlerr(ni) - _stirlerr(xi) - _stirlerr(ni - xi)
                h[i] = 0.5 * (_M_LN_2PI + np.log(xi) + np.log1p(-xi / ni))
        v = cl._ll_consts_lme4 = (x, n, c, h, (x > 0) & ((x < n) | (cl.fam == "poisson")))
    return v


def _neg2ll(cl, eta):
    """-2 times the conditional log likelihood of the cells at linear predictor eta (k x m), as lme4 computes the
    family's aic(): a sum over the cells of R's dbinom(x, n, mu, log = TRUE), or dpois(x, mu, log = TRUE).

    R's densities work with bd0() and Stirling-series error terms and keep full precision.  The direct form
    (log binomial coefficient + x * eta - n * log(1 + exp(eta))) subtracts numbers of the size of the log binomial
    coefficient (about 8000 for 2216 events in 29011), which leaves an error of about 1e-11 that changes from one
    evaluation to the next; the finite-difference Hessian with step 1e-4 divides such an error by 1e-8."""
    x, n, c, h, mid = _ll_consts(cl)
    e = np.asarray(eta, float).reshape(-1)
    with np.errstate(all="ignore"):
        if cl.fam == "poisson":
            mu = np.exp(e)
            d = -mu                                                  # x = 0
            if mid.any():
                d[mid] = c[mid] - _bd0(x[mid], mu[mid]) - h[mid]
            d = np.where((mu == 0) & (x > 0), -np.inf, d)
            terms = d
        else:
            p = _glmm.expit(e)
            q = 1.0 - p
            d = np.where(p > q, n * np.log(q), n * np.log1p(-p))    # x = 0
            full = (x == n) & (x > 0)
            if full.any():
                d = np.where(full, np.where(p > q, n * np.log1p(-q), n * np.log(p)), d)
            if mid.any():
                d[mid] = c[mid] - _bd0(x[mid], n[mid] * p[mid]) - _bd0(n[mid] - x[mid], n[mid] * q[mid]) - h[mid]
            d = np.where(p == 0, np.where(x == 0, 0.0, -np.inf), d)
            d = np.where(q == 0, np.where(x == n, 0.0, -np.inf), d)
            terms = np.where(n > 0, n * d / np.where(n > 0, n, 1.0), 0.0)   # lme4: wt * dbinom(...) / m
    ans = 0.0
    for t in terms.tolist():                                        # summed in the order of the cells, as in lme4
        ans += t
    return -2.0 * ans


class Deviance0:
    """The function glmer() minimises in its first stage (lme4: mkdevfun() with ``nAGQ = 0``).

    For given theta the fixed effects and the random effects are found together by penalised iteratively
    reweighted least squares.  As in lme4 every evaluation starts from the same linear predictor ``lp0`` (the
    one left by a first run at the starting value of theta, itself started from the family's ``mustart``),
    stops when the penalised deviance changes by less than ``tol`` (relative), and takes the log-determinant
    from the weights of the last iteration.  The value is therefore not the fully converged ``nAGQ = 0``
    deviance, and its minimum over theta is not that of the converged function; R's second stage starts
    from the minimum and the coefficients of this function.

    After a call ``beta``, ``u`` and ``lp`` hold the coefficients, the spherical random effects and the linear
    predictor (without offset) of that evaluation; ``unsc()`` is lme4's ``pp$unsc()`` for it."""

    def __init__(self, cl, Xfull, zl_fn, theta0, tol=1e-7, maxit=100):
        self.cl, self.zl_fn, self.tol, self.maxit = cl, zl_fn, tol, maxit
        self.k, self.m = cl.x.shape
        self.q = Xfull.shape[1]
        self.X = np.asarray(Xfull, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            if cl.fam == "poisson":
                eta = np.log(cl.x + 0.1)                                    # poisson()$initialize
            else:
                mu = (cl.x + 0.5) / (cl.n + 1.0)                            # binomial()$initialize
                eta = np.log(mu / (1.0 - mu))
        self.lp0 = eta - cl.off
        self.beta = np.zeros(self.q)
        self.u = None
        self._A = None
        self(np.asarray(theta0, float))                                     # mkGlmerDevfun(): glmerLaplace at the start
        self.lp0 = self.lp.copy()

    def __call__(self, theta):
        cl, k, m, q = self.cl, self.k, self.m, self.q
        ZL = self.zl_fn(np.asarray(theta, float))
        d = ZL.shape[1]
        D = np.hstack([self.X, np.kron(np.eye(k), ZL)])
        pen = np.diag(np.concatenate([np.zeros(q), np.ones(k * d)]))
        eta = cl.off + self.lp0
        par = np.concatenate([self.beta, np.zeros(k * d) if self.u is None or self.u.size != k * d else self.u.ravel()])
        oldpdev = np.inf
        cvgd = False
        w = None
        for _ in range(self.maxit):
            r, w = _glmm._resid_w(cl, eta)
            A = D.T @ (w.reshape(-1)[:, None] * D) + pen
            old = par
            par = np.linalg.solve(A, D.T @ (w * (eta - cl.off) + r).reshape(-1))
            eta = cl.off + (D @ par).reshape(k, m)
            pdev = float(_dev_cells(cl, eta).sum() + (par[q:] ** 2).sum())
            if abs((oldpdev - pdev) / pdev) < self.tol:
                cvgd = True
                break
            if np.isnan(pdev) or pdev > oldpdev:
                for _h in range(10):
                    if not (np.isnan(pdev) or pdev > oldpdev):
                        break
                    par = (old + par) / 2.0
                    eta = cl.off + (D @ par).reshape(k, m)
                    pdev = float(_dev_cells(cl, eta).sum() + (par[q:] ** 2).sum())
                if np.isnan(pdev) or (pdev - oldpdev > self.tol):
                    raise FloatingPointError("pwrssUpdate did not converge")
            oldpdev = pdev
        if not cvgd:
            raise FloatingPointError("pwrssUpdate did not converge in (maxit) iterations")
        self.beta, self.u = par[:q].copy(), par[q:].reshape(k, d).copy()
        self.lp = eta - cl.off
        self._A = A
        ldL2 = float(np.linalg.slogdet(np.einsum("kj,ja,jb->kab", w, ZL, ZL) + np.eye(d))[1].sum())
        return -2.0 * float(cl.choose_sum.sum() + _glmm._cell_ll(cl, eta).sum()) + ldL2 + float((par[q:] ** 2).sum())

    def unsc(self):
        """Unscaled covariance matrix of the fixed effects from the last weighted least-squares factor."""
        return np.linalg.inv(self._A)[:self.q, :self.q]


def _stage1(f, theta0, lower):
    """Minimum over theta of the first-stage deviance function ``f`` (R: bobyqa)."""
    nth = len(theta0)
    lo = np.array([-np.inf if v is None else v for v in lower], float)

    def grad(th, h=1e-5):
        gr = np.zeros(nth)
        for i in range(nth):
            hi, lw = th.copy(), th.copy()
            hi[i] += h
            lw[i] -= h
            if lw[i] < lo[i]:
                lw[i] = th[i]
                gr[i] = (f(hi) - f(lw)) / h
            else:
                gr[i] = (f(hi) - f(lw)) / (2 * h)
        return gr

    th = np.asarray(theta0, float).copy()
    r = optimize.minimize(lambda t: (f(t), grad(t)), th, jac=True, method="L-BFGS-B",
                          bounds=[(None if not np.isfinite(l) else l, None) for l in lo],
                          options=dict(ftol=1e-15, gtol=1e-10, maxiter=200))
    if nth == 1:
        # bobyqa is a local search that starts with steps of rhobeg = min(0.95, 0.2 |start|).  The function can
        # have a second minimum (at theta = 0) that the search above jumps to with one long step: walk downhill
        # from the start in steps of rhobeg until the function rises, and when the search above ended outside
        # that bracket, minimise inside it instead.
        a = 0.001 if th[0] == 0.0 else th[0]
        step = min(0.95, 0.2 * abs(a))
        f1 = lambda t: f(np.array([t]))
        fa = f1(a)
        up, dn = a + step, max(a - step, lo[0])
        fu, fd = f1(up), (f1(dn) if dn < a else np.inf)
        if fa <= fu and fa <= fd:
            left, right = dn, up
        else:
            sgn = 1.0 if fu < fd else -1.0
            prev, cur, fc = a, (up if sgn > 0 else dn), min(fu, fd)
            nxt = cur
            for _ in range(200):
                nxt = max(cur + sgn * step, lo[0])
                fn_ = f1(nxt) if nxt != cur else np.inf
                if not fn_ < fc:
                    break
                prev, cur, fc = cur, nxt, fn_
            left, right = min(prev, nxt), max(prev, nxt)
        if not left <= r.x[0] <= right:
            rb = optimize.minimize_scalar(f1, bounds=(left, right), method="bounded", options=dict(xatol=1e-9))
            th = np.array([rb.x])
            if np.isfinite(lo[0]) and th[0] - lo[0] < _BOUNDARY_TOL and f1(lo[0]) <= rb.fun:
                th = np.array([lo[0]])
        else:
            th = r.x.copy()
    else:
        th = r.x.copy()
    # Newton polish of the interior components (finite-difference derivatives of the exact objective)
    free = np.array([not (np.isfinite(lo[i]) and th[i] - lo[i] < 1e-3) for i in range(nth)])
    if free.any():
        idx = np.where(free)[0]
        h = 1e-4
        for _ in range(3):
            f0 = f(th)
            g = np.zeros(len(idx))
            Hh = np.zeros((len(idx), len(idx)))
            fp, fm = [], []
            for a, i in enumerate(idx):
                e = np.zeros(nth)
                e[i] = h
                fp.append(f(th + e))
                fm.append(f(th - e))
                g[a] = (fp[a] - fm[a]) / (2 * h)
                Hh[a, a] = (fp[a] - 2 * f0 + fm[a]) / h ** 2
            for a, i in enumerate(idx):
                for b, j in enumerate(idx):
                    if b <= a:
                        continue
                    ei, ej = np.zeros(nth), np.zeros(nth)
                    ei[i], ej[j] = h, h
                    Hh[a, b] = Hh[b, a] = (f(th + ei + ej) - f(th + ei - ej) - f(th - ei + ej) + f(th - ei - ej)) / (4 * h * h)
            try:
                if np.all(np.linalg.eigvalsh(Hh) > 0):
                    step = -np.linalg.solve(Hh, g)
                else:
                    break
            except np.linalg.LinAlgError:
                break
            new = th.copy()
            new[idx] += step
            if np.any(new < lo) or not f(new) <= f0 + 1e-10:
                break
            th = new
            if np.max(np.abs(step)) < 1e-9:
                break
    fval = f(th)          # leaves f.beta / f.u at the stage-1 solution, as optwrap() does
    return th, fval


def _stage1_bobyqa(f, theta0, lower, maxfun=10000):
    """Minimum over theta of the first-stage deviance function ``f``: lme4's optwrap("bobyqa", adj = FALSE).

    optwrap() moves an all-zero start to 0.001 and calls minqa::bobyqa(par, fn, lower, upper = Inf, control =
    list(iprint = 0)) with minqa's defaults npt = max(n + 2, min(n + 2, 2 n)), rhobeg = min(0.95, 0.2 max|par|),
    rhoend = 1e-6 rhobeg and maxfun (10000 unless optCtrl sets it); calc.derivs is FALSE in this stage, and
    optwrap ends with a call of fn at the result (which leaves f.beta / f.u at the stage-1 solution).  The
    calls of ``f`` are those of R in the same order: minqa's check call at the start, the calls of Powell's
    BOBYQA (metafor._bobyqa), minqa's fval call at the result, optwrap's final call.  Used by glmer() and
    glmer_link() on lme4's exact arithmetic; a drop-in replacement for ``_stage1``."""
    nth = len(theta0)
    lo = np.array([-np.inf if v is None else v for v in lower], float)
    par = np.array(theta0, dtype=float).copy()
    if np.all(par == 0):
        par[:] = 0.001
    res = minqa_bobyqa(f, par, lo, np.full(nth, np.inf), maxfun=maxfun)
    th = res["par"]
    fval = f(th)          # optwrap(): fn(opt$par)
    return th, fval


# ----------------------------------------------------------------------------------------------------------------
# stage 2: the deviance function of glmer() for nAGQ >= 1
# ----------------------------------------------------------------------------------------------------------------

def _dev_cells(cl, eta):
    """Deviance residuals (squared) of the cells; eta of shape (k, m) or (k, nodes, m)."""
    x = cl.x if eta.ndim == 2 else cl.x[:, None, :]
    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        if cl.fam == "poisson":
            mu = np.exp(eta)
            return 2 * (np.where(x > 0, x * np.log(x / mu), 0.0) - (x - mu))
        n = cl.n if eta.ndim == 2 else cl.n[:, None, :]
        mu = _glmm.expit(eta)
        t1 = np.where(x > 0, x * np.log(x / (n * mu)), 0.0)
        t2 = np.where(n - x > 0, (n - x) * np.log((n - x) / (n * (1 - mu))), 0.0)
        return 2 * (t1 + t2)


class Deviance:
    """The function glmer() minimises in its second stage (lme4: mkdevfun(), glmerLaplace / glmerAGQ).

    For every parameter vector (theta, beta) the random effects are found by penalised iteratively
    reweighted least squares, always started from the linear predictor ``lp0`` of the first-stage fit, and
    stopped when the penalised deviance changes by less than ``tol`` (relative).  The log-determinant term
    uses the weights of the last iteration (those before the final update of the random effects), as the
    Cholesky factor of lme4 does.  The value therefore differs slightly from the Laplace / Gauss-Hermite
    deviance at the exact conditional modes; R's results are computed from this function, not the exact one.
    For nAGQ > 1 the value is on lme4's scale (deviance residuals instead of the family's log density)."""

    def __init__(self, cl, X3, zl_fn, nth, nagq, lp0, tol=1e-7, maxit=100):
        self.cl, self.X3, self.zl_fn, self.nth, self.nagq = cl, X3, zl_fn, nth, int(nagq)
        self.lp0, self.tol, self.maxit = lp0, tol, maxit
        if self.nagq > 1:
            z, wt = _glmm.hermegauss(self.nagq)
            self.z, self.lw = z, np.log(wt / np.sqrt(2 * np.pi))

    def pirls(self, par):
        cl, nth = self.cl, self.nth
        ZL = self.zl_fn(par[:nth])
        d = ZL.shape[1]
        off = cl.off + self.X3 @ par[nth:]
        eta = cl.off + self.lp0
        u = np.zeros((cl.k, d))
        oldpdev = np.inf
        eye = np.eye(d)
        H = None
        cvgd = False
        for _ in range(self.maxit):
            r, w = _glmm._resid_w(cl, eta)
            H = np.einsum("kj,ja,jb->kab", w, ZL, ZL) + eye
            rhs = (w * (eta - off) + r) @ ZL
            olddelu = u
            u = np.linalg.solve(H, rhs[..., None])[..., 0]
            eta = off + u @ ZL.T
            pdev = float(_dev_cells(cl, eta).sum() + (u ** 2).sum())
            if abs((oldpdev - pdev) / pdev) < self.tol:
                cvgd = True
                break
            if np.isnan(pdev) or pdev > oldpdev:
                for _h in range(10):
                    if not (np.isnan(pdev) or pdev > oldpdev):
                        break
                    u = (olddelu + u) / 2.0
                    eta = off + u @ ZL.T
                    pdev = float(_dev_cells(cl, eta).sum() + (u ** 2).sum())
                if np.isnan(pdev) or (pdev - oldpdev > self.tol):
                    raise FloatingPointError("pwrssUpdate did not converge")
            oldpdev = pdev
        if not cvgd:
            raise FloatingPointError("pwrssUpdate did not converge in (maxit) iterations")
        self._w = w
        return ZL, off, eta, u, H

    def unsc(self, par):
        """lme4's ``pp$unsc()`` after an evaluation at ``par``: unscaled covariance matrix of the fixed effects from
        the weights of the last iteration (a generalised inverse when vanishing weights make it singular)."""
        ZL, _, _, _, H = self.pirls(np.asarray(par, float))
        w, X3 = self._w, self.X3
        A = np.einsum("kj,kja,kjb->ab", w, X3, X3)
        B = np.einsum("kj,kja,jb->kab", w, X3, ZL)
        S = A - np.einsum("kad,kde,kbe->ab", B, np.linalg.inv(H), B)
        try:
            return np.linalg.inv(S)
        except np.linalg.LinAlgError:
            return np.linalg.pinv(S)

    def __call__(self, par):
        cl = self.cl
        par = np.asarray(par, float)
        try:
            ZL, off, eta, u, H = self.pirls(par)
        except FloatingPointError:
            return np.nan
        ldL2 = float(np.linalg.slogdet(H)[1].sum())
        if self.nagq <= 1 or ZL.shape[1] > 1:
            return _neg2ll(cl, eta) + ldL2 + float((u ** 2).sum())
        devc0 = _dev_cells(cl, eta).sum(axis=1) + u[:, 0] ** 2
        LL = np.sqrt(H[:, 0, 0])
        un = u[:, 0:1] + self.z[None, :] / LL[:, None]
        etan = off[:, None, :] + un[..., None] * ZL[:, 0][None, None, :]
        devc = _dev_cells(cl, etan).sum(axis=-1) + un ** 2
        with np.errstate(over="ignore"):
            mult = np.exp(-0.5 * (devc - devc0[:, None]) + 0.5 * self.z[None, :] ** 2 + self.lw[None, :]).sum(axis=1)
        return float(devc0.sum() + ldL2 - 2.0 * np.log(mult).sum())


def _flat_unresolved(H, fun, x, fx, delta=1e-4):
    """True when a diagonal entry of the finite-difference Hessian ``H`` (lme4's deriv12(), step ``delta``) is
    rounding noise, so that vcov() must not be taken from ``H``.  Not in lme4; used off the exact path only (on
    the exact path the Hessian is R's bit for bit and the choice falls where R's falls).  Same rule as the Julia
    port (src/port/glmm_lme4.jl, ``_l4_flat_hess``):

    1. An entry is suspect when its second difference is below 64 ulp of the deviance ``fx``.  The deviance of
       glmer() is not smooth at that scale (PIRLS stops at a relative change of 1e-7), and second differences of
       pure noise of 60 ulp and more were measured (22 December 2026).
    2. A suspect entry is resolved when the same second difference taken with a step 16 times wider, divided by
       256, is at least 4 ulp of the deviance.  A real curvature grows with the square of the step, so this is
       the second difference that lme4's own step would show without the noise; 4 ulp is what an error of one
       ulp in each of the three deviance values (weights 1, 2, 1) can add up to.  In the Julia port every fit
       that this test changed moved closer to R on macOS arm64 and to R on x86-64 Linux (COMPATIBILITY.md).
    3. With a suspect entry that is not resolved the result is True and the caller returns 'RX' (the branch R
       takes when its draw of the noise is negative).  Otherwise lme4's own logic runs on ``H`` as it is.

    ``fun`` is called at ``x`` and at two more points per suspect entry; it must leave the fit as it is.
    Used by glmer().  Until 22 December 2026 glmer() took 'RX' for every entry below 16 ulp and the Hessian
    above.  glmer_link() off the exact path still uses ``_l4_flat_diag`` (COMPATIBILITY.md says why)."""
    eps = np.finfo(float).eps
    noise = 64.0 * eps * abs(fx)
    f0 = None
    for j in range(len(x)):
        if not abs(H[j, j]) * delta ** 2 < noise:
            continue
        if f0 is None:
            f0 = fun(x)
        h = 16.0 * delta
        xa, xs = x.copy(), x.copy()
        xa[j] += h
        xs[j] -= h
        d2 = fun(xa) - 2.0 * f0 + fun(xs)
        if not d2 / 256.0 >= 4.0 * eps * abs(f0):
            return True
    return False


# ----------------------------------------------------------------------------------------------------------------
# glmer()
# ----------------------------------------------------------------------------------------------------------------

def _rx_vcov(cl, Xfull, eta0, ZL):
    """Covariance matrix of the fixed effects from the weighted least-squares factor (lme4: pp$unsc()); a
    generalised inverse when cells with vanishing weight make the factor singular."""
    try:
        return _glmm.fixed_vcov(cl, Xfull, eta0, ZL)
    except np.linalg.LinAlgError:
        k, q = cl.k, Xfull.shape[1]
        u = _glmm.conditional_modes(cl, eta0, ZL)
        _, w = _glmm._resid_w(cl, eta0 + cl.off + u @ ZL.T)
        Xr = Xfull.reshape(k, -1, q)
        A = np.einsum("kj,kja,kjb->ab", w, Xr, Xr)
        B = np.einsum("kj,kja,jb->kab", w, Xr, ZL)
        Ci = np.linalg.inv(np.einsum("kj,ja,jb->kab", w, ZL, ZL) + np.eye(ZL.shape[1]))
        return np.linalg.pinv(A - np.einsum("kad,kde,kbe->ab", B, Ci, B))


def _re_structure(zl_fn, nth, m):
    """lme4's random-effects terms from the per-cluster matrix Z Lambda_theta (linear in theta): ('scalar', Z) for
    one scalar term (theta = sd), ('indep2', Z0, Z1) for (group || study) (two scalar terms with their own theta);
    None for anything else (correlated terms), which then takes the approximate path."""
    try:
        if nth == 1:
            Z = np.asarray(zl_fn(np.ones(1)), float)
            if Z.shape == (m, 1) and np.array_equal(np.asarray(zl_fn(np.full(1, 2.0)), float), 2.0 * Z):
                return ("scalar", Z[:, 0].copy())
        if nth == 2:
            A = np.asarray(zl_fn(np.array([1.0, 0.0])), float)
            B = np.asarray(zl_fn(np.array([0.0, 1.0])), float)
            if A.shape == (m, 2) and np.all(A[:, 1] == 0) and np.all(B[:, 0] == 0) and \
                    np.array_equal(np.asarray(zl_fn(np.array([2.0, 3.0])), float), np.column_stack([2.0 * A[:, 0], 3.0 * B[:, 1]])):
                return ("indep2", A[:, 0].copy(), B[:, 1].copy())
    except Exception:                                                               # noqa: BLE001
        return None
    return None


def _lme4_model(cl, Xfull, re):
    """lme4's merPredD / glmResp of glmer(cbind(x, n - x) ~ 0 + Xfull + (terms | cluster)) (binomial, logit) or
    glmer(x ~ 0 + Xfull + (terms | cluster) + offset(off), family = poisson): rows in cluster-major order."""
    from ._lme4_exact import Lme4Glmm
    k, m = cl.x.shape
    N = k * m
    x = cl.x.reshape(-1)
    if cl.fam == "poisson":
        y, w, n = x.copy(), np.ones(N), np.ones(N)
    else:
        nn = cl.n.reshape(-1)
        with np.errstate(divide="ignore", invalid="ignore"):
            y = np.where(nn == 0, 0.0, x / np.where(nn == 0, 1.0, nn))
        w, n = nn.copy(), nn.copy()
    off = cl.off.reshape(-1).copy()
    zp, zi, zx = [0], [], []
    if re[0] == "scalar":
        Z = re[1]
        q = k
        for r in range(N):
            i, j = divmod(r, m)
            if Z[j] != 0:
                zi.append(i)
                zx.append(float(Z[j]))
            zp.append(len(zi))
        lam = (list(range(q + 1)), list(range(q)))
        lind = [0] * q
        perm = list(range(q))
    else:
        Z0, Z1 = re[1], re[2]
        q = 2 * k
        for r in range(N):
            i, j = divmod(r, m)
            if Z0[j] != 0:
                zi.append(i)
                zx.append(float(Z0[j]))
            if Z1[j] != 0:
                zi.append(k + i)
                zx.append(float(Z1[j]))
            zp.append(len(zi))
        lam = (list(range(q + 1)), list(range(q)))
        lind = [0] * k + [1] * k
        perm = [v for i in range(k) for v in (i, k + i)]            # CHOLMOD's ordering: level-major
    nth = 1 if re[0] == "scalar" else 2
    M = Lme4Glmm("poisson" if cl.fam == "poisson" else "binomial", y, w, n, off, np.asarray(Xfull, float),
                 (zp, zi, zx), lam, lind, np.ones(nth), perm=perm)
    with np.errstate(divide="ignore", invalid="ignore"):
        mustart = (w * y + 0.5) / (w + 1.0) if cl.fam != "poisson" else y + 0.1
    return M, mustart


def _xoff_fn(X):
    """R's pp$X %*% spars (dgemv of the BLAS R was built with, vecLib on the oracle): sum over the columns in order,
    one fused multiply-add per column."""
    from ._fma import fma
    Xl = np.asarray(X, float).tolist()

    def f(s):
        sl = [float(v) for v in s]
        out = []
        for row in Xl:
            t = 0.0
            for a, b in zip(row, sl):
                t = fma(a, b, t)
            out.append(t)
        return np.array(out)
    return f


def _glmer_exact(cl, Xfull, re, theta0, lower, nagq, calc_derivs, optimizer, maxfun, start):
    """glmer() with lme4's own arithmetic (metafor._lme4_exact) and R's optimizer sequence: minqa::bobyqa (or lme4's
    Nelder_Mead) on the nAGQ = 0 deviance, then lme4's Nelder_Mead on the Laplace / adaptive Gauss-Hermite
    deviance, deriv12, check.boundary.  Same return value as glmer()."""
    from ._lme4_ghrule import ghrule
    Xfull = np.asarray(Xfull, float)
    k, m = cl.x.shape
    q = Xfull.shape[1]
    nth = len(theta0)
    lo = np.array([-np.inf if v is None else v for v in lower], float)
    M, mustart = _lme4_model(cl, Xfull, re)
    M.init_from_mustart(mustart)
    start = np.asarray(theta0 if start is None else start, float)
    dev0 = M.dev0
    if optimizer[0] == "Nelder_Mead":
        s1 = nelder_mead(dev0, start, lo, np.full(nth, np.inf), maxfun=maxfun)
        theta1 = s1["par"]
        dev0(theta1)
    else:
        theta1, _ = _stage1_bobyqa(dev0, start, lower, maxfun=maxfun)
    theta1 = np.asarray(theta1, float).copy()
    beta1 = M.delb.copy()
    betaSD = np.sqrt(np.diag(M.unsc()))
    fac = [r // m for r in range(k * m)]
    M.set_stage2(nagq, fac, ghrule(nagq) if nagq >= 1 else None)
    Xoff = _xoff_fn(Xfull)

    def devfun(par):
        try:
            return M.devn(np.asarray(par, float), Xoff)
        except FloatingPointError:
            return np.nan
    start2 = np.concatenate([theta1, beta1])
    xst = 0.2 * np.concatenate([np.full(nth, 0.1), np.minimum(betaSD, 10.0)])
    lower_all = np.concatenate([lo, np.full(q, -np.inf)])
    upper_all = np.full(nth + q, np.inf)
    opt = nelder_mead(devfun, start2, lower_all, upper_all, xst=xst, xt=xst * 5e-4, maxfun=maxfun)
    par, fval = opt["par"], opt["fval"]
    nobs = k * m
    if calc_derivs is None:
        calc_derivs = nobs < _NOBSMAX and (nth + q) < _NPARMAX
    singular = bool(np.min(par - lower_all) < _SING_TOL)
    g = H = None
    if calc_derivs and not singular:
        g, H = deriv12(devfun, par, fx=fval)
    devfun(par)                                       # optwrap(): fn(opt$par), the state of the fitted model
    dl = par[:nth] - lo
    wl = np.where((dl > 0) & (dl < _BOUNDARY_TOL))[0]
    if len(wl):
        par0 = par.copy()
        for i in wl:
            tmp = par.copy()
            tmp[i] = lo[i]
            if devfun(tmp) < fval:
                par0[i] = tmp[i]
        par = par0
        fval = devfun(par)
    theta, beta = par[:nth].copy(), par[nth:].copy()
    # checkConv(): glmer() passes the lower bounds of all parameters (-Inf for the fixed effects), so lme4's separate
    # check of the fixed-effect block never runs; hence nth + q below
    warns = _l4_checkconv(g, H, par, lower_all, nth + q) if H is not None else []
    # deviance(): sum of the squared deviance residuals at the final state (residuals.glmResp, R's sum)
    dres = np.sqrt(np.maximum(M.devResid(), 0.0))
    dev_cond = 0.0
    for v in (dres * dres).tolist():
        dev_cond = dev_cond + v
    try:
        V_rx = M.unsc_full()
        if not np.all(np.isfinite(V_rx)):
            raise FloatingPointError
    except (FloatingPointError, np.linalg.LinAlgError):
        V_rx = _rx_vcov(cl, Xfull, Xfull.reshape(k, m, q) @ beta, zl_from_re(re, theta, m))
    V = V_rx
    used_hess = False
    # No flat-coefficient rule here (removed 21 December 2026): on this path the Hessian is formed in R's order of
    # operations, so the choice between it and RX falls where R's falls (tests/port/test_glmm_umrs_zero_cell_r.py).
    # The rule stays on the other path, in glmer() below.
    vcov_warning = None
    if H is not None:
        try:
            hinv = np.linalg.inv(H)[nth:, nth:]
            Vh = hinv + hinv.T
            if np.all(np.isfinite(Vh)) and np.min(np.linalg.eigvalsh(Vh)) > 0:
                V, used_hess = Vh, True
        except np.linalg.LinAlgError:
            pass
        if not used_hess:                             # vcov.merMod(): the message R gives when vcov() is called
            vcov_warning = ("variance-covariance matrix computed from finite-difference Hessian is\nnot positive "
                            "definite or contains NA values: falling back to var-cov estimated from RX")
    if nagq > 1:
        fval = fval - 2.0 * _glmm.cell_saturated_ll(cl)     # to the scale of the likelihood with its constants
    return dict(theta=theta, beta=beta, vcov=V, fval=float(fval), ll=-0.5 * float(fval), dev_cond=float(dev_cond),
                feval=opt["feval"], status=opt["status"], hessian=used_hess, singular=singular,
                stage1=dict(theta=theta1, beta=beta1, betaSD=betaSD), par=par, warnings=warns,
                vcov_warning=vcov_warning)


def zl_from_re(re, theta, m):
    if re[0] == "scalar":
        return re[1][:, None] * theta[0]
    return np.column_stack([re[1] * theta[0], re[2] * theta[1]])


def glmer(cl, Xfull, zl_fn, theta0, lower, nagq=1, beta0=None, calc_derivs=None, optimizer=("bobyqa", "Nelder_Mead"),
          maxfun=10000, start=None):
    """glmer(y ~ 0 + Xfull + (random terms), nAGQ = nagq) with R's default optimizers and stopping rules.

    cl: _glmm.Clusters (k clusters of m cells); Xfull: (k m) x q fixed-effects design (cluster-major rows);
    zl_fn(theta): m x d matrix Z Lambda_theta of one cluster; theta0 / lower: start and lower bounds of theta
    (None = unbounded); theta0 is the default start of lme4 (1 for standard deviations, 0 for covariances) and
    sets the linear predictor every first-stage evaluation starts from; start: glmer(start = ) for theta, the
    start of the first-stage search (default theta0); beta0: not used (the first stage starts from the
    family's mustart, as in R).

    Returns dict(theta, beta, vcov, fval (deviance at the estimate, -2 log marginal likelihood including the
    constants of the family), ll, dev_cond, feval, status, hessian (bool: covariance from the Hessian),
    singular)."""
    Xfull = np.asarray(Xfull, float)
    k, m = cl.x.shape
    q = Xfull.shape[1]
    nth = len(theta0)
    lo = np.array([-np.inf if v is None else v for v in lower], float)
    X3 = Xfull.reshape(k, m, q)
    re = _re_structure(zl_fn, nth, m) if (_EXACT and nagq >= 1 and q < 32) else None
    if re is not None:
        return _glmer_exact(cl, Xfull, re, theta0, lower, nagq, calc_derivs, optimizer, maxfun, start)

    dev0 = Deviance0(cl, Xfull, zl_fn, theta0)
    start = np.asarray(theta0 if start is None else start, float)
    if optimizer[0] == "Nelder_Mead":
        s1 = nelder_mead(dev0, start, lo, np.full(nth, np.inf), maxfun=maxfun)
        theta1 = s1["par"]
        dev0(theta1)
    else:
        theta1, _ = _stage1(dev0, start, lower)
    beta1 = dev0.beta.copy()
    betaSD = np.sqrt(np.abs(np.diag(dev0.unsc())))
    betaSD = np.where(np.isfinite(betaSD), betaSD, 10.0)
    start = np.concatenate([theta1, beta1])
    devfun = Deviance(cl, X3, zl_fn, nth, nagq, dev0.lp.copy())
    xst = 0.2 * np.concatenate([np.full(nth, 0.1), np.minimum(betaSD, 10.0)])
    lower_all = np.concatenate([lo, np.full(q, -np.inf)])
    upper_all = np.full(nth + q, np.inf)
    opt = nelder_mead(devfun, start, lower_all, upper_all, xst=xst, xt=xst * 5e-4, maxfun=maxfun)
    par, fval = opt["par"], opt["fval"]

    nobs = k * m
    if calc_derivs is None:
        calc_derivs = nobs < _NOBSMAX and (nth + q) < _NPARMAX
    singular = bool(np.min(par - lower_all) < _SING_TOL)
    H = None
    if calc_derivs and not singular:
        _, H = deriv12(devfun, par, fx=fval)
    # check.boundary(): a theta within boundary.tol of its bound is moved onto the bound when that lowers the deviance
    dl = par[:nth] - lo
    wl = np.where((dl > 0) & (dl < _BOUNDARY_TOL))[0]
    if len(wl):
        par0 = par.copy()
        for i in wl:
            tmp = par.copy()
            tmp[i] = lo[i]
            if devfun(tmp) < fval:
                par0[i] = tmp[i]
        par = par0
        fval = devfun(par)
    theta, beta = par[:nth].copy(), par[nth:].copy()
    ZL = zl_fn(theta)
    eta0 = X3 @ beta
    try:
        V_rx = devfun.unsc(par)
    except FloatingPointError:
        V_rx = _rx_vcov(cl, Xfull, eta0, ZL)
    V = V_rx
    used_hess = False
    if H is not None and _flat_unresolved(H, devfun, par, fval):
        # A second difference (step 1e-4) that is not larger than the rounding of the deviance itself: the deviance
        # is flat in that coefficient (a cell without events, coefficient running to minus infinity).  In R the
        # sign of such an entry is decided by the last bit of three function values, and with it whether vcov()
        # takes the Hessian or falls back to RX.  Here the decision is fixed: no information, so RX (which is what
        # R 4.6.0 / lme4 2.0-1 on arm64 macOS returns for dat.egger2001, with its "not positive definite" warning).
        # An entry that a wider step shows to be a real curvature is left to lme4's logic (see _flat_unresolved).
        H = None
    if H is not None:
        try:
            hinv = np.linalg.inv(H)[nth:, nth:]
            Vh = hinv + hinv.T
            if np.all(np.isfinite(Vh)) and np.min(np.linalg.eigvalsh(Vh)) > 0:
                V, used_hess = Vh, True
        except np.linalg.LinAlgError:
            pass
    u = _glmm.conditional_modes(cl, eta0, ZL)
    eta = eta0 + cl.off + u @ ZL.T
    dev_cond = _glmm._deviance(cl.x.reshape(-1), cl.n.reshape(-1), eta.reshape(-1), cl.fam)
    if nagq > 1 and ZL.shape[1] == 1:
        fval = fval - 2.0 * _glmm.cell_saturated_ll(cl)     # to the scale of the likelihood with its constants
    return dict(theta=theta, beta=beta, vcov=V, fval=float(fval), ll=-0.5 * float(fval), dev_cond=dev_cond,
                feval=opt["feval"], status=opt["status"], hessian=used_hess, singular=singular,
                stage1=dict(theta=theta1, beta=beta1, betaSD=betaSD), par=par)


# ----------------------------------------------------------------------------------------------------------------
# glmer() for binomial models with any of the links logit, log, identity (measures RR, RD, PR, PLN of rma_glmm)
# ----------------------------------------------------------------------------------------------------------------
# Translated from the Julia port (src/port/glmm_lme4.jl: _L4Model and the _l4_* functions), which follows lme4's
# src/external.cpp (pwrssUpdate, internal_glmerWrkIter, glmerLaplace, glmerAGQ), src/glmFamily.cpp (link functions
# with their clamping), R/modular.R, R/deriv.R, R/checkConv.R and R/lmer.R.  Dense algebra over all observations
# (the models above have at most a few dozen rows).  Differences from the Julia file: the first stage uses this
# module's _stage1(), the simplex search this module's _NelderMead class, the family's aic() is computed as
# R's dbinom() computes it (bd0 and Stirling-series terms, see _neg2ll) instead of with log-gamma differences,
# and calc.derivs follows glmerControl()'s default rule (fewer than 20 parameters and 10000 rows), as glmer() above.

class L4Error(ArithmeticError):
    """An error lme4 raises inside glmer() (PIRLS failures); rma.glmm() turns it into 'Cannot fit ... model'."""


_L4_EPS = np.finfo(float).eps
_L4_HELP = "\n  See ?lme4::convergence and ?lme4::troubleshooting."


def _l4_linkfun(link, mu):
    with np.errstate(all="ignore"):
        if link == "logit":
            return np.log(mu / (1 - mu))
        if link == "log":
            return np.log(mu)
    return np.asarray(mu, float).copy()


def _l4_linkinv(link, eta):
    with np.errstate(all="ignore"):
        if link == "logit":
            return np.maximum(_L4_EPS, np.minimum(1 - _L4_EPS, _glmm.expit(eta)))
        if link == "log":
            return np.maximum(np.exp(eta), _L4_EPS)
    return np.asarray(eta, float).copy()


def _l4_mueta(link, eta):
    with np.errstate(all="ignore"):
        if link == "logit":
            e = np.exp(-np.abs(eta))
            return np.maximum(e / (1 + e) ** 2, _L4_EPS)
        if link == "log":
            return np.maximum(np.exp(eta), _L4_EPS)
    return np.ones(len(eta))


def _l4_ylogy(y, mu):
    with np.errstate(all="ignore"):
        r = y / mu
        return y * np.where(r == 0, 0.0, np.where(r < 0, np.nan, np.log(r)))


class _L4Model:
    """State of one glmer() fit of a binomial model: data, random-effects template and the PIRLS working quantities
    (lme4: merPredD + glmResp).  x, n: events and trials of the N observations; X: N x p; Z: N x q; lamfn(theta):
    q x q matrix Lambda; grp: level (0-based) of each observation for a scalar random-effects term (nAGQ > 1)."""

    def __init__(self, link, x, n, X, Z, lamfn, theta0, lower, grp, off, tol=1e-7, maxit=100):
        self.link = link
        self.wt = np.asarray(n, float)
        x = np.asarray(x, float)
        self.y = np.where(self.wt == 0, 0.0, x / np.where(self.wt == 0, 1.0, self.wt))
        self.X = np.asarray(X, float)
        self.Z = np.asarray(Z, float)
        self.N, self.p = self.X.shape
        self.q = self.Z.shape[1]
        self.lamfn = lamfn
        self.theta0 = np.asarray(theta0, float)
        self.nth = len(self.theta0)
        self.lower = np.asarray(lower, float)
        self.grp = np.asarray(grp, int)
        self.baseoff = np.zeros(self.N) if off is None else np.asarray(off, float)
        self.tol, self.maxit = tol, maxit
        self.theta = self.theta0.copy()
        self.ZL = self.Z @ lamfn(self.theta0)
        self.offset = self.baseoff.copy()
        self.eta = np.zeros(self.N)
        self.mu = np.zeros(self.N)
        self.u0 = np.zeros(self.q)
        self.delu = np.zeros(self.q)
        self.delb = np.zeros(self.p)
        self.L = None
        self.ldL2 = np.nan
        self.RZX = np.zeros((self.q, self.p))
        self.RX = np.zeros((self.p, self.p))
        self.lp0 = np.zeros(self.N)
        self.nAGQ = 0
        self.gq = None
        self.nfev = 0
        # dbinom(round(n y), round(n), mu, log = TRUE): the parts that do not depend on mu
        from types import SimpleNamespace
        nr = np.round(self.wt)
        self._dens = _ll_consts(SimpleNamespace(x=np.round(self.wt * self.y), n=nr, fam="binomial"))

    # ---- family -------------------------------------------------------------------------------------------------
    def aic(self):
        """-2 * sum of dbinom(x, n, mu, log = TRUE) (lme4: binomialDist::aic); NaN for a mean outside [0, 1]."""
        x, n, c, h, mid = self._dens
        p = self.mu
        if np.any(np.isnan(p)) or np.any((p < 0) | (p > 1)):
            return np.nan
        with np.errstate(all="ignore"):
            q = 1.0 - p
            d = np.where(p > q, n * np.log(q), n * np.log1p(-p))    # x = 0
            full = (x == n) & (x > 0)
            if full.any():
                d = np.where(full, np.where(p > q, n * np.log1p(-q), n * np.log(p)), d)
            if mid.any():
                d[mid] = c[mid] - _bd0(x[mid], n[mid] * p[mid]) - _bd0(n[mid] - x[mid], n[mid] * q[mid]) - h[mid]
            d = np.where(p == 0, np.where(x == 0, 0.0, -np.inf), d)
            d = np.where(q == 0, np.where(x == n, 0.0, -np.inf), d)
            terms = np.where(n > 0, d, 0.0)
        ans = 0.0
        for t in terms.tolist():
            ans += t
        return -2.0 * ans

    def devresid(self):
        return 2 * self.wt * (_l4_ylogy(self.y, self.mu) + _l4_ylogy(1 - self.y, 1 - self.mu))

    def resdev(self):
        s = 0.0
        for v in self.devresid().tolist():
            s += v
        return s

    def update_mu(self, gamma):
        self.eta = self.offset + gamma
        self.mu = _l4_linkinv(self.link, self.eta)

    def linpred(self):
        return self.X @ self.delb + self.ZL @ (self.u0 + self.delu)

    def sqrl(self):
        return float(np.sum((self.u0 + self.delu) ** 2))

    def set_theta(self, theta):
        self.theta = np.asarray(theta, float).copy()
        self.ZL = self.Z @ self.lamfn(self.theta)

    def unsc(self):
        Ri = np.linalg.inv(self.RX)
        return Ri @ Ri.T

    # ---- PIRLS (lme4 src/external.cpp) -----------------------------------------------------------------------------
    def wrkiter(self, uonly):
        """One working iteration; returns the penalised deviance at the updated mean."""
        from scipy.linalg import solve_triangular
        p = self.p
        with np.errstate(all="ignore"):
            me = _l4_mueta(self.link, self.eta)
            var = np.maximum(self.mu * (1 - self.mu), _L4_EPS)
            sw = me * np.sqrt(self.wt / var)
            V = sw[:, None] * self.X
            M = sw[:, None] * self.ZL
            A = M.T @ M
            A[np.diag_indices_from(A)] += 1.0
        if not np.all(np.isfinite(A)):
            raise L4Error("Cholesky factorisation of the random-effects system failed (non-finite weights)")
        try:
            L = np.linalg.cholesky(A)
        except np.linalg.LinAlgError:
            raise L4Error("Cholesky factorisation of the random-effects system failed")
        self.L = L
        self.ldL2 = 2.0 * float(np.sum(np.log(np.diag(L))))
        with np.errstate(all="ignore"):
            if p > 0:
                self.RZX = solve_triangular(L, M.T @ V, lower=True, check_finite=False)
                D = V.T @ V - self.RZX.T @ self.RZX
                if not np.all(np.isfinite(D)):
                    raise L4Error("Downdated VtV is not positive definite")
                try:
                    self.RX = np.linalg.cholesky(D).T
                except np.linalg.LinAlgError:
                    raise L4Error("Downdated VtV is not positive definite")
            wtres = sw * ((self.eta - self.offset) + (self.y - self.mu) / me)
            Utr = M.T @ wtres
            cu = solve_triangular(L, Utr - self.u0, lower=True, check_finite=False)
            if uonly or p == 0:
                self.delb = np.zeros(p)
                self.delu = solve_triangular(L.T, cu, lower=False, check_finite=False)
            else:
                Vtr = V.T @ wtres
                tmp = solve_triangular(self.RX.T, Vtr - self.RZX.T @ cu, lower=True, check_finite=False)
                self.delb = solve_triangular(self.RX, tmp, lower=False, check_finite=False)
                self.delu = solve_triangular(L.T, cu - self.RZX @ self.delb, lower=False, check_finite=False)
        self.update_mu(self.linpred())
        return self.resdev() + self.sqrl()

    def pwrss(self, uonly):
        oldpdev = np.finfo(float).max
        cvgd = False
        maxstephalfit = 20
        for _ in range(self.maxit):
            olddelu, olddelb = self.delu.copy(), self.delb.copy()
            pdev = self.wrkiter(uonly)
            with np.errstate(all="ignore"):
                small = abs((oldpdev - pdev) / pdev) < self.tol
            if small:
                cvgd = True
                break
            if np.isnan(pdev) or pdev > oldpdev:
                kk = 0
                while kk < maxstephalfit and (np.isnan(pdev) or pdev > oldpdev):
                    self.delu = (olddelu + self.delu) / 2
                    if not uonly:
                        self.delb = (olddelb + self.delb) / 2
                    self.update_mu(self.linpred())
                    pdev = self.resdev() + self.sqrl()
                    kk += 1
                if np.isnan(pdev):
                    raise L4Error("PIRLS loop resulted in NaN value")
                if (pdev - oldpdev) > self.tol:
                    raise L4Error("(maxstephalfit) PIRLS step-halvings failed to reduce deviance in pwrssUpdate")
            oldpdev = pdev
        if not cvgd:
            raise L4Error("pwrssUpdate did not converge in (maxit) iterations")

    def laplace(self):
        return self.ldL2 + self.sqrl() + self.aic()

    def devccol(self):
        """Squared conditional modes plus the deviance residuals of each level (scalar random-effects term)."""
        ans = (self.u0 + self.delu) ** 2
        np.add.at(ans, self.grp, self.devresid())
        return ans

    def agq(self):
        """Adaptive Gauss-Hermite deviance (lme4: glmerAGQ); the saturated-model constants are not part of it."""
        self.pwrss(True)
        devc0 = self.devccol()
        q = self.q
        sd = 1.0 / np.diag(self.L)
        mult = np.zeros(q)
        for z, w, ld in self.gq:
            if z == 0:
                mult += w
            else:
                self.u0 = z * sd
                self.update_mu(self.linpred())
                with np.errstate(all="ignore"):
                    mult += np.exp(-0.5 * (self.devccol() - devc0) - ld) * (w / np.sqrt(2 * np.pi))
        self.u0 = np.zeros(q)
        self.update_mu(self.linpred())
        with np.errstate(all="ignore"):
            return float(np.sum(devc0)) + self.ldL2 - 2 * float(np.log(np.prod(mult)))

    # ---- deviance functions (lme4: mkdevfun) --------------------------------------------------------------------
    def init(self):
        """First PIRLS run from the family's starting values (mkGlmerDevfun); sets lp0."""
        mustart = (self.wt * self.y + 0.5) / (self.wt + 1)
        self.offset = self.baseoff.copy()
        self.set_theta(self.theta0)
        self.update_mu(_l4_linkfun(self.link, mustart))
        self.pwrss(False)
        self.lp0 = self.linpred()

    def dev0(self, theta):
        self.nfev += 1
        self.update_mu(self.lp0)
        self.set_theta(theta)
        self.pwrss(False)
        return self.laplace()

    def devn(self, pars):
        pars = np.asarray(pars, float)
        self.nfev += 1
        self.offset = self.baseoff.copy()
        self.update_mu(self.lp0)
        self.set_theta(pars[:self.nth])
        spars = pars[self.nth:]
        self.offset = self.baseoff.copy() if len(spars) == 0 else self.baseoff + self.X @ spars
        if self.nAGQ < 2:
            self.pwrss(True)
            return self.laplace()
        return self.agq()


def _l4_ghrule(ord_):
    """lme4::GHrule(): nodes, weights (summing to 1) and log normal density at the nodes."""
    z, w = _glmm.hermegauss(int(ord_))
    z = np.where(np.abs(z) < 1e-14, 0.0, z)
    return [(float(z[i]), float(w[i] / np.sqrt(2 * np.pi)), float(-0.5 * np.log(2 * np.pi) - 0.5 * z[i] ** 2))
            for i in range(len(z))]


class _NelderMeadL(_NelderMead):
    """_NelderMead with the lowest and highest vertex found by plain comparisons in the order of the vertices, so
    that a NaN function value (mean outside [0, 1] under the identity link) is never selected by a comparison
    with it (as the loop of the Julia translation; numpy's argmin / argmax return the position of a NaN)."""

    def _restart(self):
        il = ih = 0
        fl = fh = self.vals[0]
        for i in range(1, self.n + 1):
            if self.vals[i] < fl:
                fl, il = self.vals[i], i
            if self.vals[i] > fh:
                fh, ih = self.vals[i], i
        self.il, self.ih, self.fl, self.fh = il, ih, fl, fh
        self.c = (_rowsum(self.pts) - self.pts[:, self.ih]) / self.n
        dev = np.max(np.abs(self.pts - self.c[:, None]), axis=1)
        with np.errstate(invalid="ignore"):
            ok_ = ~np.isinf(dev) & ((dev < self.xt) | (dev < self.xtol_rel * dev * 0.5) | (dev == 0.0))
        if bool(np.all(ok_)):
            return "xcvg"
        ok, self.xcur = self._reflectpt(self.c, self.ALPHA, self.pts[:, self.ih])
        if not ok:
            return "xcvg"
        self.xeval = self.xcur.copy()
        self.stage = "postreflect"
        return "active"


def _l4_nelder_mead(fn, par, lower, upper, xst, xt, maxfun=10000):
    par = np.asarray(par, float)
    nm = _NelderMeadL(np.asarray(lower, float), np.asarray(upper, float), np.asarray(xst, float), par,
                      np.asarray(xt, float), maxeval=int(maxfun))
    it = 0
    while True:
        it += 1
        res = nm.newf(fn(nm.xeval.copy()))
        if res != "active":
            break
    return nm.x.copy(), float(nm.minf), it, res


def _l4_flat_diag(H, fun, x, delta=1e-4):
    """A diagonal entry of the finite-difference Hessian whose second difference is below the rounding error of
    the deviance is rounding noise of either sign; when it is negative although a second difference with a step
    wide enough to be resolved is positive, its sign is taken as positive (rule of the Julia port; not in lme4)."""
    fx = fun(x)
    noise = 64 * _L4_EPS * abs(fx)
    for j in range(len(x)):
        if not (H[j, j] < 0 and abs(H[j, j]) * delta ** 2 < noise):
            continue
        h = delta
        while h < 1.0:
            h = min(10 * h, 1.0)
            xa, xs = x.copy(), x.copy()
            xa[j] += h
            xs[j] -= h
            d2 = fun(xa) - 2 * fx + fun(xs)
            if abs(d2) > noise:
                if d2 > 0:
                    H[j, j] = abs(H[j, j])
                break
    return H


def _l4_checkhess(H, tol, hesstype):
    msgs = []
    try:
        evd = np.linalg.eigvalsh(H)
    except (np.linalg.LinAlgError, ValueError):
        return ["Problem with Hessian check (infinite or missing values?)"]
    if np.any(np.isnan(evd)):
        return ["Problem with Hessian check (infinite or missing values?)"]
    negative = int(np.sum(evd < -tol))
    if negative > 0:
        msgs.append("Model failed to converge: degenerate %s Hessian with %d negative eigenvalues%s"
                    % (hesstype, negative, _L4_HELP))
    else:
        zero = int(np.sum(np.abs(evd) < tol))
        posdef = True
        try:
            np.linalg.cholesky(H)
        except np.linalg.LinAlgError:
            posdef = False
        if zero > 0 or not posdef:
            msgs.append("%s Hessian is numerically singular: parameters are not uniquely determined" % hesstype)
        else:
            if np.max(evd) * tol > 1:
                msgs.append("Model is nearly unidentifiable: very large eigenvalue\n - Rescale variables?")
            if np.min(evd) / np.max(evd) < tol:
                msgs.append("Model is nearly unidentifiable: large eigenvalue ratio\n - Rescale variables?")
    return msgs


def _l4_checkconv(g, H, coefs, lower, nth):
    """Warnings of lme4's checkConv() (gradient tolerance 0.002, Hessian tolerance 1e-6)."""
    from scipy.linalg import solve_triangular
    warns = []
    if np.min(coefs - lower) < 1e-4 or np.any(np.isnan(g)):
        return warns
    scgrad = None
    try:
        if np.all(np.isfinite(H)):
            U = np.linalg.cholesky(H).T
            scgrad = solve_triangular(U, g, lower=False, check_finite=False)
    except np.linalg.LinAlgError:
        scgrad = None
    if scgrad is None or np.any(np.isnan(scgrad)):
        warns.append("unable to evaluate scaled gradient")
    else:
        mm = float(np.max(np.minimum(np.abs(scgrad), np.abs(g))))
        if mm > 0.002:
            warns.append("Model failed to converge with max|grad| = %g (tol = 0.002, component 1)%s" % (mm, _L4_HELP))
    if len(coefs) > nth:
        r = _l4_checkhess(H[nth:, nth:], 1e-6, "fixed-effect")
        if r:
            warns.append(";".join(r))
    r = _l4_checkhess(H, 1e-6, "")
    if r:
        warns.append(";".join(r))
    return warns


def _l4_tightmin(fn, x0, lower):
    """Tight minimum of fn from x0 under lower bounds (stands for minqa::bobyqa in the second stage)."""
    lo = [None if not np.isfinite(v) else float(v) for v in lower]

    def fg(xv):
        return fn(xv), _glmm.numgrad(fn, np.asarray(xv, float), lo, None, eps=1e-5)

    opts = dict(maxiter=500, maxfun=5000, ftol=1e-15, gtol=1e-7, maxcor=20)
    r = optimize.minimize(fg, np.asarray(x0, float), jac=True, method="L-BFGS-B", bounds=[(v, None) for v in lo],
                          options=opts)
    xv, f = r.x, r.fun
    for _ in range(3):
        r2 = optimize.minimize(fg, xv, jac=True, method="L-BFGS-B", bounds=[(v, None) for v in lo], options=opts)
        if not r2.fun < f - 1e-12:
            break
        xv, f = r2.x, r2.fun
    return xv, float(f)


class _L4Exact:
    """_L4Model's interface on lme4's own arithmetic (metafor._lme4_exact.Lme4Glmm): one scalar random-effects term,
    or (group || study) as two scalar terms; the second-stage deviance uses lme4's GHrule table and R's X %*% beta."""

    def __init__(self, link, x, n, X, Z, lamfn, theta0, lower, grp, off, re):
        from ._lme4_exact import Lme4Glmm
        self.link = link
        wt = np.asarray(n, float)
        x = np.asarray(x, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            self.y = np.where(wt == 0, 0.0, x / np.where(wt == 0, 1.0, wt))
        self.wt = wt
        self.X = np.asarray(X, float)
        self.N, self.p = self.X.shape
        Z = np.asarray(Z, float)
        self.q = Z.shape[1]
        self.theta0 = np.asarray(theta0, float)
        self.nth = len(self.theta0)
        self.lower = np.asarray(lower, float)
        self.grp = [int(v) for v in np.asarray(grp, int)]
        zp, zi, zx = [0], [], []
        for r in range(self.N):
            for c in range(self.q):
                if Z[r, c] != 0:
                    zi.append(c)
                    zx.append(float(Z[r, c]))
            zp.append(len(zi))
        lind, perm = re
        off = np.zeros(self.N) if off is None else np.asarray(off, float)
        self.M = Lme4Glmm("binomial", self.y, wt, wt, off, self.X, (zp, zi, zx), (list(range(self.q + 1)),
                          list(range(self.q))), lind, np.ones(self.nth), perm=perm, link=link)
        self.Xoff = _xoff_fn(self.X)
        self.nfev = 0
        self.nAGQ = 0
        self.gq = None

    @property
    def theta(self):
        return self.M.theta

    @property
    def delb(self):
        return self.M.delb

    def init(self):
        with np.errstate(divide="ignore", invalid="ignore"):
            mustart = (self.wt * self.y + 0.5) / (self.wt + 1)
        try:
            self.M.init_from_mustart(mustart)
        except FloatingPointError as e:
            raise L4Error(str(e))

    def dev0(self, theta):
        self.nfev += 1
        try:
            return self.M.dev0(np.asarray(theta, float))
        except FloatingPointError as e:
            raise L4Error(str(e))

    def stage2(self, nagq):
        from ._lme4_ghrule import ghrule
        self.nAGQ = int(nagq)
        self.M.set_stage2(int(nagq), self.grp, ghrule(nagq) if nagq >= 1 else None)

    def devn(self, pars):
        self.nfev += 1
        try:
            return self.M.devn(np.asarray(pars, float), self.Xoff)
        except FloatingPointError as e:
            raise L4Error(str(e))

    def unsc(self):
        return self.M.unsc_full()

    def resdev(self):
        """deviance(): R's sum of the squared deviance residuals at the current state."""
        d = np.sqrt(np.maximum(self.M.devResid(), 0.0))
        s = 0.0
        for v in (d * d).tolist():
            s = s + v
        return s


def _l4_re_structure(Z, lamfn, nth, grp):
    """(lind, perm) of lme4's Lambdat / CHOLMOD ordering when lamfn(theta) is diagonal with one theta per column
    block of one scalar term (nth = 1) or of (group || study) (nth = 2, levels in the two halves); else None."""
    try:
        q = np.asarray(Z).shape[1]
        cols = []
        for t in range(nth):
            e = np.zeros(nth)
            e[t] = 1.0
            Lm = np.asarray(lamfn(e), float)
            if Lm.shape != (q, q) or np.any(Lm != np.diag(np.diag(Lm))):
                return None
            cols.append(np.diag(Lm))
        D = np.array(cols)
        if not np.all((D == 0) | (D == 1)) or not np.all(D.sum(axis=0) == 1):
            return None
        lind = [int(np.argmax(D[:, c])) for c in range(q)]
        if nth == 1:
            return lind, list(range(q))
        if nth == 2 and q % 2 == 0 and lind == [0] * (q // 2) + [1] * (q // 2):
            k = q // 2
            return lind, [v for i in range(k) for v in (i, k + i)]
    except Exception:                                                               # noqa: BLE001
        return None
    return None


def glmer_link(link, x, n, X, Z, lamfn, theta0, lower, grp, off=None, nagq=1, start=None, calc_derivs=None,
               optimizer=("bobyqa", "Nelder_Mead"), maxfun=10000, boundary_tol=_BOUNDARY_TOL):
    """lme4::glmer(cbind(x, n - x) ~ 0 + X + (random terms), family = binomial(link), nAGQ = nagq).

    Returns dict(beta, theta, vcov (as vcov.merMod), fval (deviance at the optimum, -2 logLik), ll, dev_cond
    (deviance(): sum of the deviance residuals at the conditional modes), warnings (messages lme4 would give),
    feval, status, hessian).  Errors of lme4 are raised as L4Error."""
    re = _l4_re_structure(Z, lamfn, len(theta0), grp) if (_EXACT and nagq >= 1 and np.asarray(X).shape[1] < 32) else None
    exact = re is not None
    m = _L4Exact(link, x, n, X, Z, lamfn, theta0, lower, grp, off, re) if exact else \
        _L4Model(link, x, n, X, Z, lamfn, theta0, lower, grp, off)
    warns = []
    p = m.p
    if calc_derivs is None:      # glmerControl(calc.derivs = NULL): check.conv.nobsmax, check.conv.nparmax
        calc_derivs = m.N < _NOBSMAX and (m.nth + p) < _NPARMAX
    calc_derivs = bool(calc_derivs)
    opt1, opt2 = optimizer[0], optimizer[-1]
    m.init()
    th0 = m.theta0.copy() if start is None else np.asarray(start, float)
    msg4 = ["failure to converge in %d evaluations" % maxfun,
            "convergence code 4 from Nelder_Mead: failure to converge in %d evaluations" % maxfun]
    if opt1 == "Nelder_Mead":                               # optwrap(adj = FALSE): xst = 0.02, xt = xst * 5e-4
        xs1 = np.full(m.nth, 0.02)
        th1, _, _, c1 = _l4_nelder_mead(m.dev0, th0, m.lower, np.full(m.nth, np.inf), xs1, xs1 * 5e-4, maxfun)
        if c1 == "evals":
            warns.extend(msg4)
    elif exact:
        th1, f1 = _stage1_bobyqa(m.dev0, th0, [None if not np.isfinite(v) else float(v) for v in m.lower],
                                 maxfun=maxfun)                 # minqa::bobyqa, then optwrap's fn(opt$par)
    else:
        th1, _ = _stage1(m.dev0, th0, [None if not np.isfinite(v) else float(v) for v in m.lower])
    th1 = np.asarray(th1, float).copy()
    if not exact or opt1 == "Nelder_Mead":
        f1 = m.dev0(th1)                                    # state at the optimum (optwrap's final call)
    if nagq == 0:
        for i in range(m.nth):                              # check.boundary
            dl = th1[i] - m.lower[i]
            if 0 < dl < boundary_tol:
                par = th1.copy()
                par[i] = m.lower[i]
                if m.dev0(par) < f1:
                    th1[i] = m.lower[i]
        f1 = m.dev0(th1)
        return dict(beta=m.delb.copy(), theta=m.theta.copy(), vcov=m.unsc() if p > 0 else np.zeros((0, 0)), fval=f1,
                    ll=-0.5 * f1, dev_cond=m.resdev(), warnings=warns, feval=m.nfev, status="xcvg", hessian=None)
    # ---- stage 2
    par0 = np.concatenate([th1, m.delb])
    betaSD = np.sqrt(np.diag(m.unsc())) if p > 0 else np.zeros(0)
    if exact:
        m.stage2(nagq)                                      # updateGlmerDevfun(): lp0, baseOffset, GHrule, fac
    else:
        m.nAGQ = int(nagq)
        m.gq = _l4_ghrule(nagq) if nagq > 1 else None
        m.lp0 = m.linpred()
    lower_all = np.concatenate([m.lower, np.full(p, -np.inf)])
    upper_all = np.full(m.nth + p, np.inf)
    xst = 0.2 * np.concatenate([np.full(m.nth, 0.1), np.minimum(betaSD, 10.0)])
    xt = xst * 5e-4
    fn = m.devn
    nev0 = m.nfev
    if opt2 == "Nelder_Mead":
        par, fval, _, code = _l4_nelder_mead(fn, par0, lower_all, upper_all, xst, xt, maxfun)
        if code == "evals":
            warns.extend(msg4)
    else:
        par, fval = _l4_tightmin(fn, par0, lower_all)
        code = "xcvg"
    singular = bool(np.min(par - lower_all) < _SING_TOL)
    g = H = None
    if calc_derivs and not singular:
        g, H = deriv12(fn, par)
        # On the exact path the Hessian is R's bit for bit and lme4's own logic decides (until 22 December 2026 the
        # rule below ran there as well and put the Hessian where R, with the same Hessian, falls back to RX).
        if not exact:
            _l4_flat_diag(H, fn, par)
    fn(par)
    # check.boundary
    par_b = par.copy()
    changed = False
    for i in range(m.nth):
        dl = par[i] - lower_all[i]
        if 0 < dl < boundary_tol:
            changed = True
            pp = par.copy()
            pp[i] = lower_all[i]
            if fn(pp) < fval:
                par_b[i] = lower_all[i]
    if changed:
        par = par_b
        fval = fn(par)
    if calc_derivs and H is not None:
        warns.extend(_l4_checkconv(g, H, par, lower_all, m.nth))
    beta = par[m.nth:].copy()
    theta = m.theta.copy()
    dev_cond = m.resdev()
    V = m.unsc() if p > 0 else np.zeros((0, 0))
    if H is not None and p > 0:
        try:
            Hi = np.linalg.inv(H)[m.nth:, m.nth:]
            S = Hi + Hi.T
            Vh = np.triu(S) + np.triu(S, 1).T
        except np.linalg.LinAlgError:
            Vh = np.full((p, p), np.nan)
        bad = bool(np.any(np.isnan(Vh))) or not np.all(np.isfinite(Vh)) or float(np.min(np.linalg.eigvalsh(Vh))) <= 0
        if bad:
            warns.append("variance-covariance matrix computed from finite-difference Hessian is\nnot positive "
                         "definite or contains NA values: falling back to var-cov estimated from RX")
        else:
            V = Vh
    return dict(beta=beta, theta=theta, vcov=V, fval=float(fval), ll=-0.5 * float(fval), dev_cond=dev_cond,
                warnings=warns, feval=m.nfev - nev0, status=code, hessian=H)
