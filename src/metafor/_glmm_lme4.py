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
   on the last bit of the function values; this module then always takes 'RX'.

The stopping point of step 2 is typically 1e-4 to 1e-2 standard errors away from the maximum, and the
finite-difference Hessian is taken at that point, so results that depend on the fit (coefficients,
standard errors, test statistics, p-values) differ from those at the exact maximum in the third to
fifth digit.  This module reproduces the three steps so that rma_glmm() returns what R returns.

The function of step 1 is itself not the converged ``nAGQ = 0`` deviance: every evaluation restarts the
inner iteration from one fixed linear predictor and stops at a relative change of 1e-7 (class
``Deviance0``).  Its minimum over theta can lie 1e-5 to 1e-4 away from the minimum of the converged
function, and the fixed effects left by its last evaluation are the start of step 2.

Step 1 is reproduced as a function (``Deviance0``) and minimised to about 1e-8 in theta; R's bobyqa is not
followed iteration by iteration, so the start of step 2 agrees with R to about 1e-7, not to rounding.
Steps 2 and 3 are followed decision by decision.  In most fits the simplex search then takes the same
decisions as in R (same number of evaluations) and the result agrees to 1e-6 or better; where one
comparison in the search falls the other way the end point differs by up to about 1e-3 standard errors.
"""

import numpy as np
from scipy import optimize

from . import _glmm

_DBL_MIN = np.finfo(float).tiny
_SING_TOL = 1e-4          # lme4:::getSingTol()
_BOUNDARY_TOL = 1e-5      # glmerControl(boundary.tol)
_NPARMAX = 20             # glmerControl(check.conv.nparmax)
_NOBSMAX = 10000          # glmerControl(check.conv.nobsmax)


# ----------------------------------------------------------------------------------------------------------------
# lme4's Nelder-Mead simplex search
# ----------------------------------------------------------------------------------------------------------------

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
        self.c = (self.pts.sum(axis=1) - self.pts[:, self.ih]) / self.n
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
    if H is not None and np.any(np.abs(np.diag(H)) * 1e-8 <= 16.0 * np.finfo(float).eps * abs(fval)):
        # A second difference (step 1e-4) that is not larger than the rounding of the deviance itself: the deviance
        # is flat in that coefficient (a cell without events, coefficient running to minus infinity).  In R the
        # sign of such an entry is decided by the last bit of three function values, and with it whether vcov()
        # takes the Hessian or falls back to RX.  Here the decision is fixed: no information, so RX (which is what
        # R 4.6.0 / lme4 2.0-1 on arm64 macOS returns for dat.egger2001, with its "not positive definite" warning).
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
