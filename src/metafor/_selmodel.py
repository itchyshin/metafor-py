# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of selmodel.rma.uni() from the R package 'metafor' 5.3-4 (selmodel.rma.uni.r,
# misc.func.hidden.selmodel.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang
# Viechtbauer.  The BFGS routine is a translation of vmmin() from R-core (src/appl/optim.c, GPL-2+).
# Same licence (GPL-2.0-or-later).  See src/metafor/PROVENANCE-S4S7.md.
"""selmodel(): selection models for rma.uni objects (Vevea-Hedges step function, beta, half-normal,
negative-exponential, logistic, power, ... selection functions; truncated normal).

What is reproduced exactly (same formulas; the integrals use a translation of R's own QUADPACK code, module
_rintegrate.py):
the selection-model log-likelihood (with R's own arithmetic for the step-function and continuous
types: nmath pnorm/qnorm/dnorm, R's exp() (which returns 1 + x for tiny x), the C library's log, sums in a long
double where R's build has one, and fused multiply-adds where R's build fuses them, that is on arm64 macOS only; bit
for bit at the same parameters, checked against R on arm64 macOS and on x86-64 Linux), the parameter mappings (exp / logistic maps with delta.min/delta.max),
the rescaling of moderators, the numDeriv-style Richardson Hessian (r = 6) and the Wald/LRT inference.
Optimisation uses a translation of R's optim(method="BFGS") (vmmin with R's finite-difference gradient,
ndeps = 1e-3, reltol = sqrt(eps), maxit = 100), so the iterates -- and R's convergence failure for
type="stepfun" on BCG -- follow R's path up to floating-point differences in the likelihood.

control optimizer="nlminb" uses the translation of R's nlminb() (PORT library, module _nlminb.py) with R's
control arguments (rel.tol, iter.max, eval.max, x.tol, ...).

control hesspack="pracma" uses the translation of pracma::hessian() (central differences, hessianCtrl h).

type="stepcon" (and control optimizer="solnp" for the other types) uses the translation of Rsolnp::solnp()
(module _solnp.py, GPL-2.0-only).

control optimizer="constrOptim.nl" (alias "alabama") and "auglag" (type="stepcon", as R: with another type the first is
reset to "optim" with a warning, the second stops as R does) use the translation of alabama::constrOptim.nl() and
alabama::auglag() in _alabama.py, with optim's BFGS (given an analytical gradient, numDeriv "simple" differences) as
inner optimiser.  control hesspack="calculus" uses the translation of calculus::hessian() (accuracy 4, default
step sizes) in _numderiv.calculus_hessian.

For type="stepcon", control optimizer="nloptr" uses the translation of NLopt COBYLA in _nlopt_cobyla.py.
Other NLopt selection algorithms, ``verbose`` plots, parallel evaluation, hessianCtrl$stepsize of hesspack="calculus",
and the trace output of alabama (control.outer$trace) are not implemented.
"""

import copy
import math
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from . import _numderiv
from ._fma import rfma as _bf
from ._rintegrate import r_integrate as _r_integrate
from ._rtet_pnorm import pnorm as _r_pnorm, qnorm as _r_qnorm
from .rma_uni import NotImplementedInPort, RmaUni, _is_dummy, rma_uni, _cols_dict


def _r_qnorm_lower(p):
    return _r_qnorm(p, _bf)        # R's qnorm, fused where R's build is

_EPS = np.finfo(float).eps
_SQRT2 = math.sqrt(2.0)
_LOG_SQRT2PI = 0.5 * math.log(2 * math.pi)
_M_LN_SQRT_2PI = 0.918938533204672741780329736406
_M_1_SQRT_2PI = 0.398942280401432677939946059934


# R's arithmetic for the pieces of the continuous selection-model likelihood (PYFIX18).  numDeriv's Richardson
# Hessian amplifies last-bit differences in the log-likelihood (steps down to about 1e-4 * |delta| / 32), so these
# follow R's own formulas: nmath dnorm4 (the log form compiled with fused multiply-add, as R's arm64 build is),
# nmath pnorm (Cody; upper tail = lower tail of -x, as in pnorm_both), and sum() as a plain left-to-right loop
# (R's rsum; long double is double on arm64 macOS).
def _r_dnorm1(x, mu, sigma):
    """R: dnorm(x, mu, sigma) for one finite x and sigma > 0 (nmath/dnorm.c)."""
    z = abs((x - mu) / sigma)
    if math.isinf(z):
        return 0.0
    if z < 5:
        return _M_1_SQRT_2PI * math.exp(-0.5 * z * z) / sigma
    if z > math.sqrt(-2 * math.log(2) * (-1021 + 1 - 53)):
        return 0.0
    x1 = math.ldexp(float(np.round(math.ldexp(z, 16))), -16)
    x2 = z - x1
    return _M_1_SQRT_2PI / sigma * (math.exp(-0.5 * x1 * x1) * math.exp((-0.5 * x2 - x1) * x2))


def _r_dnorm_log(x, mu, sigma):
    """R: dnorm(x, mu, sigma, log=TRUE), elementwise (finite x, sigma > 0)."""
    x, mu, sigma = np.broadcast_arrays(np.asarray(x, float), np.asarray(mu, float), np.asarray(sigma, float))
    out = np.empty(x.shape)
    for i in np.ndindex(x.shape):
        z = abs((float(x[i]) - float(mu[i])) / float(sigma[i]))
        out[i] = -(_bf(0.5 * z, z, _M_LN_SQRT_2PI) + math.log(float(sigma[i])))
    return out


def _r_pval1(z, alternative):
    """R: .selmodel.pval() for one z = yi / sqrt(vi)."""
    if alternative == "two.sided":
        return 2 * _r_pnorm(-abs(z))
    return _r_pnorm(z) if alternative == "less" else _r_pnorm(-z)


def _r_pnorm4(x, mu, sigma, lower=True):
    """R: pnorm(x, mu, sigma, lower.tail) for finite arguments, sigma > 0 (pnorm_both is symmetric in the tail)."""
    z = (x - mu) / sigma
    return _r_pnorm(z) if lower else _r_pnorm(-z)


def _r_qnorm4(p, mu, sigma, lower=True):
    """R: qnorm(p, mu, sigma, lower.tail) for 0 < p < 1 (nmath/qnorm.c, AS 241; mu + sigma * val fused)."""
    if lower:
        return _bf(sigma, _r_qnorm_lower(p), mu)
    p_ = 0.5 - p + 0.5                      # R_DT_qIv(p) for the upper tail
    q = p_ - 0.5
    if abs(q) <= 0.425 or q < 0:
        val = _r_qnorm_lower(p_)            # same q and, for q < 0, the same log(p_)
    else:
        val = -_r_qnorm_lower(p)            # R: lp = log(R_DT_CIv(p)) = log(p); val > 0
    return _bf(sigma, val, mu)


class _RNorm:
    """stats.norm-like interface (isf/ppf/sf/cdf with loc, scale) on R's pnorm/qnorm, for _ll_stepfun."""

    @staticmethod
    def isf(p, loc, scale):
        return _r_qnorm4(p, loc, scale, False) if 0 < p < 1 else float(stats.norm.isf(p, loc, scale))

    @staticmethod
    def ppf(p, loc, scale):
        return _r_qnorm4(p, loc, scale, True) if 0 < p < 1 else float(stats.norm.ppf(p, loc, scale))

    @staticmethod
    def sf(x, loc, scale):
        return _r_pnorm4(x, loc, scale, False) if math.isfinite(x) and scale > 0 else float(stats.norm.sf(x, loc, scale))

    @staticmethod
    def cdf(x, loc, scale):
        return _r_pnorm4(x, loc, scale, True) if math.isfinite(x) and scale > 0 else float(stats.norm.cdf(x, loc, scale))


def _r_matvec(X, b):
    """R: c(X %*% beta): column-by-column accumulation with fused multiply-adds (the reference dgemm order; on
    this Mac R's vecLib gives the same bits for the small model matrices of selmodel)."""
    X = np.asarray(X, float)
    b = np.ravel(np.asarray(b, float))
    out = X[:, 0] * b[0]
    for j in range(1, X.shape[1]):
        out = np.array([_bf(float(xij), float(b[j]), float(o)) for xij, o in zip(X[:, j], out)])
    return out


def _rlog(a):
    """R: log() elementwise through the C library's log() (numpy's own SIMD log differs from glibc's and Apple's in
    the last bit for some arguments)."""
    out = []
    for t in np.ravel(np.asarray(a, float)):
        t = float(t)
        out.append(math.log(t) if t > 0 else (-math.inf if t == 0 else math.nan))
    return np.array(out).reshape(np.shape(a))


def _rsum(v):
    """R: sum() of doubles, accumulated left to right in a C long double (80-bit extended on x86-64, plain double on
    arm64 macOS) and rounded to double at the end."""
    s = np.longdouble(0.0)
    for t in np.ravel(np.asarray(v, float)):
        s += np.longdouble(t)
    return float(s)


# R's mean(), colMeans(), sd() and scale() for the starting values and the rescaling of X (PYFIX r21).  numpy's
# pairwise sums differ from R's in the last bit, and the BFGS path of the optimiser amplifies a last-bit change of a
# starting value into differences of 1e-6 to 1e-2 in the standard errors.

def _r_mean(v):
    """R: mean() of doubles (summary.c): long double sum divided by n, then one correction pass."""
    x = [float(t) for t in np.ravel(np.asarray(v, float))]
    n = len(x)
    s = np.longdouble(0.0)
    for t in x:
        s += np.longdouble(t)
    s /= n
    if math.isfinite(float(s)):
        c = np.longdouble(0.0)
        for t in x:
            c += np.longdouble(t) - s
        s += c / n
    return float(s)


def _r_colmean(v):
    """R: colMeans() of one column (array.c do_colsum): long double sum divided by n, no correction pass."""
    x = np.ravel(np.asarray(v, float))
    s = np.longdouble(0.0)
    for t in x:
        s += np.longdouble(float(t))
    return float(s / len(x))


def _r_sd(v):
    """R: sd() = sqrt(var()) (cov.c, complete observations): the mean as in mean(), then the long double sum of the
    squared deviations (not fused) divided by n - 1."""
    x = [float(t) for t in np.ravel(np.asarray(v, float))]
    n = len(x)
    m = np.longdouble(_r_mean(x))
    s = np.longdouble(0.0)
    for t in x:
        d = np.longdouble(t) - m
        s += d * d
    return math.sqrt(float(s / (n - 1)))


def _r_scale(v):
    """R: c(scale(v)) for one column: centred by colMeans(), then divided by sqrt(sum(v^2) / max(1, n - 1))."""
    x = np.ravel(np.asarray(v, float))
    c = x - _r_colmean(x)
    sc = math.sqrt(_rsum(c * c) / max(1, len(c) - 1))
    return c / sc


class RmaUniSelmodel(RmaUni):
    """Class c("rma.uni.selmodel", "rma.uni", "rma")."""

    def __repr__(self):
        return "<RmaUniSelmodel type=%s k=%d beta=%s tau2=%.6g delta=%s ll=%.6f>" % (
            self.type, self.k, np.array2string(np.ravel(self.beta), precision=4), self.tau2,
            np.array2string(np.asarray(self.delta), precision=4), self.ll)


# ---------------------------------------------------------------------------
# R's optim(method = "BFGS"): vmmin() from src/appl/optim.c
# ---------------------------------------------------------------------------

def _sel_optim_numgrad(fn, p, ndeps=1e-3):
    n = len(p)
    df = np.empty(n)
    x = np.array(p, float)
    for i in range(n):
        x[i] = p[i] + ndeps
        v1 = fn(x)
        x[i] = p[i] - ndeps
        v2 = fn(x)
        df[i] = (v1 - v2) / (2 * ndeps)
        if not math.isfinite(df[i]):
            raise RuntimeError("non-finite finite-difference value [%d]" % (i + 1))
        x[i] = p[i]
    return df


def _sel_optim_bfgs(fn, par, maxit=100, reltol=math.sqrt(_EPS), abstol=-math.inf, ndeps=1e-3, gr=None):
    """R: optim(par, fn, gr, method="BFGS"); numerical gradient unless gr is given.  Returns dict(par, value, counts,
    convergence)."""
    def _grad(p_):
        return _sel_optim_numgrad(fn, p_, ndeps) if gr is None else np.asarray(gr(np.array(p_, float)), float)

    stepredn, acctol, reltest = 0.2, 0.0001, 10.0
    b = np.array(par, float)
    n = len(b)
    f = fn(b)
    if not math.isfinite(f):
        raise RuntimeError("initial value in 'vmmin' is not finite")
    Fmin = f
    funcount = gradcount = 1
    g = _grad(b)
    it = 1
    ilast = gradcount
    B = np.zeros((n, n))
    fail = 0
    t = np.zeros(n)
    count = 0
    # the loops below follow vmmin() in R's src/appl/optim.c operation by operation (B is the lower
    # triangle, sums in R's order), so that the floating-point path is R's.
    while True:
        if ilast == gradcount:
            B = np.zeros((n, n))
            for i in range(n):
                B[i, i] = 1.0
        X = [float(v) for v in b]
        c = [float(v) for v in g]
        gradproj = 0.0
        tl = [0.0] * n
        for i in range(n):
            s = 0.0
            for j in range(i + 1):
                s = _bf(-B[i, j], g[j], s)
            for j in range(i + 1, n):
                s = _bf(-B[j, i], g[j], s)
            tl[i] = s
            gradproj = _bf(s, g[i], gradproj)
        t = np.array(tl)
        if gradproj < 0.0:
            steplength = 1.0
            accpoint = False
            while True:
                count = 0
                bn = np.empty(n)
                for i in range(n):
                    bn[i] = _bf(steplength, tl[i], X[i])    # R's vmmin is compiled with fused multiply-add
                    if reltest + X[i] == reltest + bn[i]:
                        count += 1
                b = bn
                if count < n:
                    f = fn(b)
                    funcount += 1
                    accpoint = math.isfinite(f) and (f <= Fmin + gradproj * steplength * acctol)
                    if not accpoint:
                        steplength *= stepredn
                if count == n or accpoint:
                    break
            enough = (f > abstol) and abs(f - Fmin) > reltol * (abs(Fmin) + reltol)
            if not enough:
                count = n
                Fmin = f
            if count < n:
                Fmin = f
                g = _grad(b)
                gradcount += 1
                it += 1
                D1 = 0.0
                for i in range(n):
                    tl[i] = steplength * tl[i]
                    c[i] = g[i] - c[i]
                    D1 = _bf(tl[i], c[i], D1)
                if D1 > 0:
                    D2 = 0.0
                    Xv = [0.0] * n
                    for i in range(n):
                        s = 0.0
                        for j in range(i + 1):
                            s = _bf(B[i, j], c[j], s)
                        for j in range(i + 1, n):
                            s = _bf(B[j, i], c[j], s)
                        Xv[i] = s
                        D2 = _bf(s, c[i], D2)
                    D2 = 1.0 + D2 / D1
                    for i in range(n):
                        for j in range(i + 1):
                            q = _bf(D2 * tl[i], tl[j], -(Xv[i] * tl[j]))
                            B[i, j] += _bf(-tl[i], Xv[j], q) / D1
                else:
                    ilast = gradcount
            else:
                if ilast < gradcount:
                    count = 0
                    ilast = gradcount
        else:
            count = 0
            if ilast == gradcount:
                count = n
            else:
                ilast = gradcount
        if it >= maxit:
            fail = 1
            break
        if gradcount - ilast > 2 * n:
            ilast = gradcount
        if not (count != n or ilast != gradcount):
            break
    return {"par": b, "value": Fmin, "counts": (funcount, gradcount), "convergence": fail}


# ---------------------------------------------------------------------------
# helpers: p-values, mappings, p-value table
# ---------------------------------------------------------------------------


def _sel_optim_nm(fn, par, maxit=500, reltol=math.sqrt(_EPS), abstol=-math.inf, alpha=1.0, beta=0.5, gamma=2.0):
    """R: optim(par, fn, method="Nelder-Mead").  Same operation order as nmmin() in R's src/appl/optim.c
    (_rtet._nmmin is a copy without the convergence code).  Returns dict(par, value, counts, convergence);
    convergence is R's (1 = maxit reached, 10 = polytope degenerate)."""
    big = 1.0e35
    B = [float(v) for v in par]
    n = len(B)
    f = fn(np.array(B))
    if not math.isfinite(f):
        raise RuntimeError("function cannot be evaluated at initial parameters")
    funcount, fail = 1, 0
    convtol = reltol * (abs(f) + reltol)
    n1, C = n + 1, n + 2
    P = np.zeros((n1, C))
    P[n1 - 1, 0] = f
    P[:n, 0] = B
    L, size = 1, 0.0
    step = max(0.1 * abs(b) for b in B)
    if step == 0.0:
        step = 0.1
    for j in range(2, n1 + 1):
        P[:n, j - 1] = B
        trystep = step
        while P[j - 2, j - 1] == B[j - 2]:
            P[j - 2, j - 1] = B[j - 2] + trystep
            trystep *= 10
        size += trystep
    oldsize = size
    calcvert = True

    def ev(b):
        v = fn(np.array(b))
        return v if math.isfinite(v) else big

    while funcount <= maxit:
        if calcvert:
            for j in range(n1):
                if j + 1 != L:
                    B = [P[i, j] for i in range(n)]
                    P[n1 - 1, j] = ev(B)
                    funcount += 1
            calcvert = False
        VL = P[n1 - 1, L - 1]
        VH, H = VL, L
        for j in range(1, n1 + 1):
            if j != L:
                f = P[n1 - 1, j - 1]
                if f < VL:
                    L, VL = j, f
                if f > VH:
                    H, VH = j, f
        if VH <= VL + convtol or VL <= abstol:
            break
        for i in range(n):
            temp = -P[i, H - 1]
            for j in range(n1):
                temp += P[i, j]
            P[i, C - 1] = temp / n
        B = [(1.0 + alpha) * P[i, C - 1] - alpha * P[i, H - 1] for i in range(n)]
        f = ev(B)
        funcount += 1
        VR = f
        if VR < VL:
            P[n1 - 1, C - 1] = f
            for i in range(n):
                f = gamma * B[i] + (1 - gamma) * P[i, C - 1]
                P[i, C - 1] = B[i]
                B[i] = f
            f = ev(B)
            funcount += 1
            if f < VR:
                P[:n, H - 1] = B
                P[n1 - 1, H - 1] = f
            else:
                P[:n, H - 1] = P[:n, C - 1]
                P[n1 - 1, H - 1] = VR
        else:
            if VR < VH:
                P[:n, H - 1] = B
                P[n1 - 1, H - 1] = VR
            B = [(1 - beta) * P[i, H - 1] + beta * P[i, C - 1] for i in range(n)]
            f = ev(B)
            funcount += 1
            if f < P[n1 - 1, H - 1]:
                P[:n, H - 1] = B
                P[n1 - 1, H - 1] = f
            elif VR >= VH:
                calcvert = True
                size = 0.0
                for j in range(n1):
                    if j + 1 != L:
                        for i in range(n):
                            P[i, j] = beta * (P[i, j] - P[i, L - 1]) + P[i, L - 1]
                            size += abs(P[i, j] - P[i, L - 1])
                if size < oldsize:
                    oldsize = size
                else:
                    fail = 10
                    break
    if funcount > maxit:
        fail = 1
    return dict(par=np.array(P[:n, L - 1]), value=float(P[n1 - 1, L - 1]), counts=(funcount, None), convergence=fail)


def _sel_nlminb(fn, par, control):
    """R: nlminb(start = par, fn, control = optcontrol), as selmodel() calls it (no bounds, no gradient; warnings
    suppressed).  Returns dict(par, value, counts, convergence, message) in the layout of the optim() routines."""
    from ._nlminb import nlminb as _port_nlminb

    ctl = {str(k_).replace("_", "."): v_ for k_, v_ in dict(control or {}).items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = _port_nlminb(np.asarray(par, dtype=float), fn, control=ctl or None)
    return dict(par=res["par"], value=res["objective"], counts=(res["evaluations"]["function"], res["evaluations"]["gradient"]),
                convergence=res["convergence"], message=res["message"], iterations=res["iterations"])


def _sel_solnp(fn, par, control=None, ineqfun=None, ineqLB=None, ineqUB=None, quiet=True):
    """R: Rsolnp::solnp(pars = par, fun = fn, ..., control = optcontrol) as selmodel() calls it (.chkopt adds
    trace = FALSE; warnings suppressed); par / value as .chkconv() copies them (pars, tail(values, 1))."""
    from ._solnp import solnp as _port_solnp

    ctl = dict(control or {})
    ctl.setdefault("trace", False)
    with warnings.catch_warnings():
        if quiet:      # R: suppressWarnings() around the main fit; the tau^2 = 0 refit only has try()
            warnings.simplefilter("ignore")
        res = _port_solnp(np.asarray(par, dtype=float), fn, ineqfun=ineqfun, ineqLB=ineqLB, ineqUB=ineqUB,
                          control=ctl)
    return dict(par=res["pars"], value=float(res["values"][-1]), counts=(res["nfuneval"], None),
                convergence=res["convergence"], outer_iter=res["outer_iter"])


def _sel_optim_dispatch(method, fn, par, **kw):
    """R: optim(par, fn, method = method, control = ...) for the translated methods; method "nlminb" is
    R's nlminb(start = par, fn, control = ...); method "solnp" is Rsolnp::solnp(pars = par, fn, ...)."""
    if method == "solnp":
        return _sel_solnp(fn, par, **kw)
    if method == "nloptr":
        from ._nlopt_cobyla import nloptr_cobyla

        result = nloptr_cobyla(par, fn, kw.get("inequality"), opts=kw["control"])
        status = result["status"]
        return dict(par=result["solution"], value=result["objective"], counts=(result["iterations"], None),
                    convergence=0 if 1 <= status <= 4 else status, status=status)
    if method in ("constrOptim.nl", "auglag"):
        from . import _alabama
        if kw.get("hin") is None:      # R: both functions stop() when called without any constraint
            raise ValueError("This is an unconstrained optimization problem - you should use `optim' \n")
        f_ = _alabama.constroptim_nl if method == "constrOptim.nl" else _alabama.auglag
        return f_(par, fn, kw["hin"], control_outer=kw.get("control_outer"), control_optim=kw.get("control_optim"))
    if method == "nlminb":
        return _sel_nlminb(fn, par, kw.get("control"))
    if method == "Nelder-Mead":
        return _sel_optim_nm(fn, par, **{k: v for k, v in kw.items() if k in ("maxit", "reltol", "abstol", "alpha", "beta", "gamma")})
    return _sel_optim_bfgs(fn, par, **kw)


def _selmodel_pval(yi, vi, alternative):
    zi = np.atleast_1d(np.asarray(yi, float) / np.sqrt(vi))
    return np.array([_r_pval1(float(z), alternative) for z in zi])


def _mapfun(x, lb, ub, fun=None):
    if fun is None:
        if lb == 0 and ub == 1:
            return 1.0 / (1.0 + _cexp(-x))      # R: plogis(x), nmath, libm exp
        return lb + (ub - lb) / (1.0 + _rexp(-x))
    # exp() overflows to Inf in R (math.exp raises), then pmin/pmax clamp it
    v = {"exp": _rexp, "I": lambda z: z, "plogis": lambda z: 1.0 / (1.0 + _cexp(-z))}[fun](x)
    return min(max(v, lb), ub)


_SQRT_EPS = math.sqrt(sys.float_info.epsilon)


def _cexp(z):
    """C-level exp() (libm; used inside nmath routines such as plogis): Inf instead of an OverflowError."""
    try:
        return math.exp(z)
    except OverflowError:
        return math.inf


def _rexp(z):
    """R-level exp(): arithmetic.c's Rexp() returns 1 + x for |x| <= sqrt(DBL_EPSILON), else libm exp()."""
    if abs(z) <= _SQRT_EPS:
        return 1.0 + z
    return _cexp(z)


def _mapinvfun(x, lb, ub, fun=None):
    if fun is None:
        if lb == 0 and ub == 1:
            return math.log(x / (1 - x))
        return math.log((x - lb) / (ub - x))
    return {"log": math.log, "I": lambda z: z, "qlogis": lambda z: math.log(z / (1 - z))}[fun](x)


def _rnum(v):
    """R: as.character() / paste0() of a double (15 significant digits, 'Inf')."""
    v = float(v)
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    if math.isnan(v):
        return "NA"
    return "%.15g" % v


def _match_arg(val, choices):
    """R: match.arg(val, choices) (exact, then unique partial match)."""
    if val in choices:
        return val
    hit = [c for c in choices if isinstance(val, str) and c.startswith(val)]
    if len(hit) == 1 and val != "":
        return hit[0]
    raise ValueError("'arg' should be one of " + ", ".join("“%s”" % c for c in choices))


def _ptable(pvals, steps, subset):
    # labels as in R's .ptable() (as.character() of the bounds, left bound padded to a common width)
    pv = np.where(subset, pvals, np.nan)
    pgrp = np.array([(int(np.argmax(p <= steps)) if (not np.isnan(p) and np.any(p <= steps)) else -1)
                     if not np.isnan(p) else -1 for p in pv])
    left = [_rnum(v) for v in np.r_[0.0, steps[:-1]]]
    wmax = max(len(s) for s in left)
    labels = ["%s < p <= %s" % (l_ + " " * (wmax - len(l_)), _rnum(r_)) for l_, r_ in zip(left, steps)]
    counts = {lab: int(np.sum((pgrp == j) & subset)) for j, lab in enumerate(labels)}
    return pgrp, counts


# ---------------------------------------------------------------------------
# selection functions wi.fun(p, delta, preci, steps) (scalar p; math functions for speed)
# ---------------------------------------------------------------------------

def _wi_factory(type_):
    e = _rexp
    if type_ == "beta":
        def wi(x, d, pr, s):
            c = min(max(s[0], x), s[1])
            return c ** (d[0] - 1) * (1 - c) ** (d[1] - 1)
    elif type_ == "halfnorm":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else e(-d[0] * pr * x ** 2) / e(-d[0] * pr * s[0] ** 2)
    elif type_ == "negexp":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else e(-d[0] * pr * x) / e(-d[0] * pr * s[0])
    elif type_ == "logistic":
        def wi(x, d, pr, s):
            if x <= s[0]:
                return 1.0
            return (2 * e(-d[0] * pr * x) / (1 + e(-d[0] * pr * x))) / (2 * e(-d[0] * pr * s[0]) / (1 + e(-d[0] * pr * s[0])))
    elif type_ == "power":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else (1 - x) ** (pr * d[0]) / (1 - s[0]) ** (pr * d[0])
    elif type_ == "halfnorm1":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else e(-d[0] * pr * ((x - s[0]) / (1 - s[0])) ** 2)
    elif type_ == "negexp1":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else e(-d[0] * pr * ((x - s[0]) / (1 - s[0])))
    elif type_ == "logistic1":
        def wi(x, d, pr, s):
            if x <= s[0]:
                return 1.0
            u = e(-d[0] * pr * ((x - s[0]) / (1 - s[0])))
            return 2 * u / (1 + u)
    elif type_ == "power1":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else (1 - ((x - s[0]) / (1 - s[0]))) ** (pr * d[0])
    elif type_ == "negexppow":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else e(-d[0] * pr * x ** (1 / d[1])) / e(-d[0] * pr * s[0] ** (1 / d[1]))
    elif type_ == "halfnorm2":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else (d[0] + e(-d[1] * pr * x ** 2) / e(-d[1] * pr * s[0] ** 2)) / (1 + d[0])
    elif type_ == "negexp2":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else (d[0] + e(-d[1] * pr * x) / e(-d[1] * pr * s[0])) / (1 + d[0])
    elif type_ == "logistic2":
        def wi(x, d, pr, s):
            if x <= s[0]:
                return 1.0
            a = (2 * e(-d[1] * pr * x) / (1 + e(-d[1] * pr * x))) / (2 * e(-d[1] * pr * s[0]) / (1 + e(-d[1] * pr * s[0])))
            return (d[0] + a) / (1 + d[0])
    elif type_ == "power2":
        def wi(x, d, pr, s):
            return 1.0 if x <= s[0] else (d[0] + (1 - x) ** (pr * d[1]) / (1 - s[0]) ** (pr * d[1])) / (1 + d[0])
    else:
        raise KeyError(type_)
    return wi


def _ll_cont(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg, dofit=False):
    pX, deltas = ctx["p"], ctx["deltas"]
    beta, tau2, delta = _unpack(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg)
    yi, vi, X, preci, subset, pvals = ctx["yi"], ctx["vi"], ctx["X"], ctx["preci"], ctx["subset"], ctx["pvals"]
    steps, alt, pval_min, wi = ctx["steps"], ctx["alternative"], ctx["pval_min"], ctx["wi"]
    k = len(yi)
    yhat = _r_matvec(X, beta)
    rel = ctx["rel_tol"]
    Ai = np.full(k, np.nan)
    for i in np.flatnonzero(subset):
        sdv = math.sqrt(vi[i])
        sd = math.sqrt(vi[i] + tau2)
        yh = yhat[i]
        pr = preci[i]

        def f(y, sdv=sdv, sd=sd, yh=yh, pr=pr):
            p = _r_pval1(y / sdv, alt)
            if p < pval_min:
                p = pval_min
            if p > 1 - pval_min:
                p = 1 - pval_min
            return wi(p, delta, pr, steps) * _r_dnorm1(y, yh, sd)

        # R: try(integrate(...)$value); any error of integrate() (QUADPACK ier > 0, non-finite value) becomes this stop()
        try:
            Ai[i] = _r_integrate(f, ctx["lower"], ctx["upper"], subdivisions=ctx["subdivisions"], rel_tol=rel,
                                 abs_tol=rel)
        except (ValueError, OverflowError, ZeroDivisionError):
            raise RuntimeError("Could not integrate over density in study %d." % (i + 1))
    sdi = np.sqrt(vi + tau2)
    ll0 = _rsum(_r_dnorm_log(yi[~subset], yhat[~subset], sdi[~subset]))
    s = subset
    wv = np.array([wi(p, delta, pr, steps) for p, pr in zip(pvals[s], preci[s])])
    with np.errstate(divide="ignore", invalid="ignore"):
        ll1 = _rsum(_rlog(wv) + _r_dnorm_log(yi[s], yhat[s], sdi[s]) - _rlog(Ai[s]))
    llval = ll0 + ll1
    if dofit:
        return {"ll": llval, "beta": beta, "tau2": tau2, "delta": delta}
    return -llval


def _ll_stepfun(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg, dofit=False):
    deltas = ctx["deltas"]
    beta, tau2, delta = _unpack(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg)
    yi, vi, X, preci, subset = ctx["yi"], ctx["vi"], ctx["X"], ctx["preci"], ctx["subset"]
    steps, alt, pgrp = ctx["steps"], ctx["alternative"], ctx["pgrp"]
    k = len(yi)
    yhat = _r_matvec(X, beta)
    sei = np.sqrt(vi + tau2)
    N = len(steps)
    Ai = np.full(k, np.nan)
    nrm = _RNorm
    for i in np.flatnonzero(subset):
        sv = math.sqrt(vi[i])
        m, sd = yhat[i], sei[i]
        if alt == "greater":
            q = lambda s_: nrm.isf(s_, 0, sv)
            up = lambda s_: nrm.sf(q(s_), m, sd)
            a = up(steps[0])
            for j in range(1, N):
                if j < N - 1:
                    a += delta[j] / preci[i] * (up(steps[j]) - up(steps[j - 1]))
                else:
                    a += delta[j] / preci[i] * nrm.cdf(q(steps[j - 1]), m, sd)
        elif alt == "less":
            q = lambda s_: nrm.ppf(s_, 0, sv)
            lo = lambda s_: nrm.cdf(q(s_), m, sd)
            a = lo(steps[0])
            for j in range(1, N):
                if j < N - 1:
                    a += delta[j] / preci[i] * (lo(steps[j]) - lo(steps[j - 1]))
                else:
                    a += delta[j] / preci[i] * nrm.sf(q(steps[j - 1]), m, sd)
        else:
            qu = lambda s_: nrm.isf(s_ / 2, 0, sv)
            ql = lambda s_: nrm.ppf(s_ / 2, 0, sv)
            a = nrm.sf(qu(steps[0]), m, sd) + nrm.cdf(ql(steps[0]), m, sd)
            for j in range(1, N):
                if j < N - 1:
                    a += delta[j] / preci[i] * ((nrm.sf(qu(steps[j]), m, sd) - nrm.sf(qu(steps[j - 1]), m, sd)) +
                                                (nrm.cdf(ql(steps[j]), m, sd) - nrm.cdf(ql(steps[j - 1]), m, sd)))
                else:
                    a += delta[j] / preci[i] * (nrm.cdf(qu(steps[j - 1]), m, sd) - nrm.cdf(ql(steps[j - 1]), m, sd))
        Ai[i] = a
    s = subset
    ll0 = _rsum(_r_dnorm_log(yi[~s], yhat[~s], sei[~s]))
    with np.errstate(divide="ignore", invalid="ignore"):
        ll1 = _rsum(_rlog(delta[pgrp[s]] / preci[s]) + _r_dnorm_log(yi[s], yhat[s], sei[s]) - _rlog(Ai[s]))
    llval = ll0 + ll1
    if dofit:
        return {"ll": llval, "beta": beta, "tau2": tau2, "delta": delta}
    return -llval


def _ll_trunc(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg, dofit=False):
    beta, tau2, delta = _unpack(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg)
    yi, vi, X, subset, alt = ctx["yi"], ctx["vi"], ctx["X"], ctx["subset"], ctx["alternative"]
    # R's arithmetic, as in _ll_cont and _ll_stepfun (PYFIX r21): X %*% beta, nmath dnorm(log=TRUE) and pnorm, the
    # C library's log, and sum() left to right; scipy's logpdf / cdf and numpy's pairwise sum differ in the last bit
    yhat = _r_matvec(X, beta)
    sei = np.sqrt(vi + tau2)
    steps = ctx["steps"][0]
    if np.isnan(steps):
        steps = delta[1]
    steps = float(steps)
    s = subset
    ll0i = _r_dnorm_log(yi[~s], yhat[~s], sei[~s])
    lower = alt == "greater"     # R: pnorm(steps, yhat, sei, lower.tail = alternative == "greater")
    with np.errstate(divide="ignore", invalid="ignore"):
        keep = (yi[s] > steps) if lower else (yi[s] < steps)
        pn = np.array([_r_pnorm4(steps, float(m), float(sd), lower) for m, sd in zip(yhat[s], sei[s])])
        ll1i = (np.where(keep, 0.0, _rlog(delta[0])) + _r_dnorm_log(yi[s], yhat[s], sei[s])) \
            - _rlog(1 - (1 - delta[0]) * pn)
    llval = _rsum(ll0i) + _rsum(ll1i)
    if dofit:
        return {"ll": llval, "beta": beta, "tau2": tau2, "delta": delta}
    return -llval


def _unpack(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg):
    p, deltas = ctx["p"], ctx["deltas"]
    par = np.asarray(par, float)
    beta = np.where(np.isnan(beta_arg), par[:p], beta_arg)
    tau2 = float(par[p])
    if tau2_transf:
        tau2 = _rexp(tau2)      # R: exp() overflows to Inf (math.exp raises)
    if not np.isnan(tau2_arg):
        tau2 = float(tau2_arg)
    if tau2 < _EPS * 10:
        tau2 = 0.0
    if tau2 > ctx["tau2_max"]:
        tau2 = ctx["tau2_max"]
    delta = par[p + 1:p + 1 + deltas].copy()
    if ctx["type"] == "stepfun" and ctx["decreasing"]:
        if delta_transf:
            delta = np.array([_rexp(float(z)) for z in delta])
            delta = np.array([_rexp(float(z)) for z in np.cumsum(np.r_[0.0, -delta[1:]])])
    elif delta_transf:
        delta = np.array([_mapfun(d, lo, hi, mf) for d, lo, hi, mf in
                          zip(delta, ctx["delta_min"], ctx["delta_max"], ctx["mapfun"])])
    delta = np.where(np.isnan(delta_arg), delta, delta_arg)
    if ctx["type"] == "stepfun" and ctx["decreasing"] and np.any(~np.isnan(delta_arg[1:])):
        delta = np.maximum.accumulate(delta[::-1])[::-1]
    return beta, tau2, delta


# ---------------------------------------------------------------------------
# type definitions (R: the big if-block in selmodel.rma.uni)
# ---------------------------------------------------------------------------

def _typedef(type_, steps, stepsspec, steps_check, precspec, decreasing, yi, alternative):
    d = dict(delta_transf_fun=None, delta_inv_fun=None)
    two = lambda a, b: [a, b]
    if type_ == "beta":
        if stepsspec:
            if len(steps) != 2:
                raise ValueError("The 'steps' argument for this type of selection model should be of length 2.")
        else:
            steps = np.array([0.0, 1.0])
        d.update(deltas=2, delta_transf_fun=["exp", "exp"], delta_inv_fun=["log", "log"], delta_lb=[0, 0],
                 delta_ub=[np.inf, np.inf], delta_lb_excl=[True, True], delta_ub_excl=[False, False],
                 delta_init=[1.0, 1.0], delta_min=[1e-5, 1e-5], delta_max=[100.0, 100.0], H0_delta=[1.0, 1.0],
                 delta_LRT=[True, True], pval_min=1e-5, ll="cont")
    elif type_ in ("halfnorm", "negexp", "logistic", "power", "halfnorm1", "negexp1", "logistic1", "power1"):
        if stepsspec:
            if len(steps) != 2:
                raise ValueError("Can only specify a single value for the 'steps' argument for this type of selection model.")
        else:
            steps = np.array([0.0])
        d.update(deltas=1, delta_transf_fun=["exp"], delta_inv_fun=["log"], delta_lb=[0], delta_ub=[np.inf],
                 delta_lb_excl=[False], delta_ub_excl=[False], delta_init=[1.0], delta_min=[0.0], delta_max=[100.0],
                 H0_delta=[0.0], delta_LRT=[True], pval_min=(1e-5 if type_ == "power" else 0.0), ll="cont")
    elif type_ == "negexppow" or type_ in ("halfnorm2", "negexp2", "logistic2", "power2"):
        if stepsspec:
            if len(steps) != 2:
                raise ValueError("Can only specify a single value for the 'steps' argument for this type of selection model.")
        else:
            steps = np.array([0.0])
        d.update(deltas=2, delta_transf_fun=["exp", "exp"], delta_inv_fun=["log", "log"], delta_lb=[0, 0],
                 delta_ub=[np.inf, np.inf], delta_lb_excl=[False, False], delta_ub_excl=[False, False],
                 delta_init=([1.0, 1.0] if type_ == "negexppow" else [1.0, 0.25]), delta_min=[0.0, 0.0],
                 delta_max=[100.0, 100.0], H0_delta=[0.0, 0.0], delta_LRT=[True, True], pval_min=0.0, ll="cont")
    elif type_ == "stepfun":
        if not stepsspec:
            raise ValueError("Must specify the 'steps' argument for this type of selection model.")
        nd = len(steps)
        if decreasing:
            d.update(deltas=nd, delta_transf_fun=["I"] * nd, delta_inv_fun=["I"] * nd,
                     delta_lb=[0.0] + [-np.inf] * (nd - 1), delta_ub=[1.0] + [np.inf] * (nd - 1),
                     delta_lb_excl=[False] * nd, delta_ub_excl=[False] * nd, delta_init=[1.0] + [-2.0] * (nd - 1),
                     delta_min=[0.0] * nd, delta_max=[1.0] * nd, delta_max_check=False, defmap=True)
        else:
            d.update(deltas=nd, delta_transf_fun=["exp"] * nd, delta_inv_fun=["log"] * nd, delta_lb=[0.0] * nd,
                     delta_ub=[np.inf] * nd, delta_lb_excl=[False] * nd, delta_ub_excl=[False] * nd,
                     delta_init=list(np.linspace(1, 0.8, nd)), delta_min=[0.0] * nd, delta_max=[100.0] * nd)
        d.update(H0_delta=[1.0] * nd, delta_LRT=[True] * nd, pval_min=0.0, ll="stepfun")
    elif type_ == "stepcon":
        if not stepsspec:
            raise ValueError("Must specify the 'steps' argument for this type of selection model.")
        nd = len(steps)
        d.update(deltas=nd, delta_transf_fun=["plogis"] * nd, delta_inv_fun=["qlogis"] * nd, delta_lb=[0.0] * nd,
                 delta_ub=[1.0] * nd, delta_lb_excl=[False] * nd, delta_ub_excl=[False] * nd,
                 delta_init=list(np.linspace(1, 0.5, nd)), delta_min=[0.0] * nd, delta_max=[1.0] * nd,
                 delta_max_check=False, H0_delta=[1.0] * nd, delta_LRT=[True] * nd, pval_min=0.0, ll="stepfun")
    elif type_ in ("trunc", "truncest"):
        if type_ == "trunc":
            if len(steps) != 1:
                raise ValueError("Can only specify a single value for the 'steps' argument for this type of selection model.")
            d.update(deltas=1, delta_transf_fun=["exp"], delta_inv_fun=["log"], delta_lb=[0.0], delta_ub=[np.inf],
                     delta_lb_excl=[False], delta_ub_excl=[False], delta_init=[1.0], delta_min=[0.0],
                     delta_max=[100.0], H0_delta=[1.0], delta_LRT=[True], pval_min=0.0, ll="trunc")
        else:
            sdy = _r_sd(yi)        # R: sd(yi)
            d.update(deltas=2, delta_transf_fun=["exp", "I"], delta_inv_fun=["log", "I"], delta_lb=[0.0, -np.inf],
                     delta_ub=[np.inf, np.inf], delta_lb_excl=[False, False], delta_ub_excl=[False, False],
                     delta_init=[1.0, _r_mean(yi)],    # R: c(1, mean(yi))
                     delta_min=[0.0, (np.min(yi) - sdy) if alternative == "greater" else np.min(yi)],
                     delta_max=[100.0, np.max(yi) if alternative == "greater" else np.max(yi) + sdy],
                     H0_delta=[1.0, 0.0], delta_LRT=[True, False], pval_min=0.0, ll="trunc")
    else:
        raise ValueError("Unknown 'type' specified.")
    return d, steps


_TYPES = ["beta", "halfnorm", "negexp", "logistic", "power", "negexppow", "halfnorm1", "negexp1", "logistic1",
          "power1", "halfnorm2", "negexp2", "logistic2", "power2", "stepfun", "stepcon", "trunc", "truncest"]


def selmodel(x, type=None, alternative="greater", prec=None, subset=None, delta=None, steps=None,
             decreasing=False, verbose=False, digits=None, control=None, **ddd):
    """R: selmodel() / selmodel.rma.uni().  ``type`` is matched as R does (grep against the type names)."""
    # numpy floating-point warnings (log(0), exp overflow inside the optimiser) are not R warnings
    with np.errstate(all="ignore"):
        res = _selmodel_impl(x, type=type, alternative=alternative, prec=prec, subset=subset, delta=delta,
                             steps=steps, decreasing=decreasing, verbose=verbose, digits=digits, control=control, **ddd)
    if isinstance(res, RmaUniSelmodel):      # kept for profile() / confint(), as R keeps them in the object
        res.scaleprec, res.defmap = ddd.get("scaleprec"), ddd.get("defmap")
        res.mapfun, res.mapinvfun = ddd.get("mapfun"), ddd.get("mapinvfun")
    return res


def _selmodel_impl(x, type=None, alternative="greater", prec=None, subset=None, delta=None, steps=None,
                   decreasing=False, verbose=False, digits=None, control=None, **ddd):
    if not isinstance(x, RmaUni):    # R: UseMethod() finds no selmodel method for the class
        from .uni_methods import _no_method
        _no_method("selmodel", x)
    if getattr(x, "model", "") in ("rma.ls",) or x.__class__.__name__ in ("RmaLs", "RobustRmaUni"):
        from .uni_methods import _not_avail
        _not_avail(x)   # R: .chkclass(class(x), must = "rma.uni", notav = c("rma.ls", "rma.gen", "robust.rma"))
    if x.yi is None:
        raise ValueError("Information needed to fit the selection model is not available in the model object.")
    alternative = _match_arg(alternative, ["two.sided", "greater", "less"])     # R match.arg (partial)
    if not x.allvipos:
        raise ValueError("Cannot fit selection model when one or more sampling variances are non-positive.")
    if (not x.weighted) or x.weights is not None:
        raise ValueError("Cannot fit selection model for unweighted models or models with custom weights.")
    if type is None:
        raise ValueError("Must choose a specific selection model via the 'type' argument (see 'help(selmodel)' for options).")
    import re
    hit = [t for t in _TYPES if re.search(type, t)]      # R: type.options[grep(type, type.options)[1]]
    if not hit:
        raise ValueError("Unknown 'type' specified (see 'help(selmodel)' for options).")
    type_ = hit[0]
    if type_ in ("trunc", "truncest") and alternative == "two.sided":
        raise ValueError("Cannot use alternative='two-sided' with this type of selection model.")
    decreasing = bool(decreasing)
    if type_ != "stepfun" and decreasing:
        warnings.warn("Argument 'decreasing' ignored (not applicable to this type of selection model).", MetaforWarning)
        decreasing = False
    control = dict(control or {})

    meth = x.method
    if meth not in ("FE", "EE", "CE", "ML"):
        # R refits with yi=x$yi, which carries the 'slab' attribute, so the refit keeps the study labels, unless studies
        # were dropped for missing values (yi[not.na] has no attributes): then the labels are 1, 2, ..., k.  The
        # refit also keeps slab.null of the input model here; R sets it to FALSE even when the input model had no
        # labels (POSSIBLE-R-ISSUES.md, PYD-1), which changes forest() labels from "Study 1" to "1".
        slab0 = getattr(x, "slab", None)
        slab_null0 = bool(getattr(x, "slab_null", False))
        if slab0 is not None:
            slab0 = np.asarray(slab0)
            nn0 = getattr(x, "not_na", None)
            if nn0 is not None and not np.all(nn0):
                slab0 = None
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                # R: mods=x$X keeps the column names of the model matrix as coefficient names, and yi=x$yi carries
                # attr(yi, "ni"), so the sample sizes stay available (prec="ninv" / "sqrtninv")
                Xm = np.asarray(x.X, float)
                xn = list(getattr(x, "X_names", None) or [])
                mods = (dict(zip(xn, Xm.T)) if len(xn) == Xm.shape[1] and len(set(xn)) == len(xn)
                        else _cols_dict(Xm))
                # attr(x$yi, "measure") is carried over the same way: the refit keeps measure = "RR" (not "GEN")
                x = rma_uni(np.asarray(x.yi, float), x.vi, weights=x.weights, mods=mods, measure=x.measure,
                            intercept=False, method="ML", weighted=x.weighted, test=x.test, level=x.level,
                            tau2=(float(np.ravel(x.tau2)[0]) if x.tau2_fix else None), control=x.control, skipr2=True,
                            ni=x.ni)
        except Exception as exc:
            raise RuntimeError("Could not refit input model using method='ML'.") from exc
        if slab0 is not None and len(slab0) == len(np.ravel(x.yi)):
            x.slab, x.slab_null = slab0, slab_null0
        meth = "ML"
    okargs = {"time", "tau2", "beta", "skiphes", "skiphet", "skipintcheck", "scaleprec", "defmap", "mapfun",
              "mapinvfun", "pval", "ptable", "retopt"}
    bad = [a for a in ddd if a not in okargs]
    if bad:      # R .chkdots() wording
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(bad) > 1 else " ", ", ".join("'%s'" % a for a in bad)), MetaforWarning)
    x = copy.copy(x)

    fe = meth in ("FE", "EE", "CE")
    if ddd.get("tau2") is None:
        if fe:
            tau2_arg = 0.0
        else:
            tau2_arg = float(np.ravel(x.tau2)[0]) if x.tau2_fix else np.nan
    else:
        tau2_arg = float(ddd["tau2"])
        if not np.isnan(tau2_arg):
            x.tau2_fix = True
    p, k = x.p, x.k
    if ddd.get("beta") is None:
        beta_arg = np.full(p, np.nan)
        betaspec = False
    else:
        beta_arg = np.asarray(ddd["beta"], float)
        betaspec = True
    yi = np.ravel(np.asarray(x.yi, float))
    vi = np.asarray(x.vi, float)
    X = np.asarray(x.X, float).copy()

    precspec = prec is not None
    if precspec:
        prec = _match_arg(prec, ["sei", "vi", "ninv", "sqrtninv"])     # R match.arg (partial, e.g. "sqrtni")
        if prec in ("ninv", "sqrtninv") and (x.ni is None or np.any(np.isnan(np.asarray(x.ni, float)))):
            raise ValueError("No sample size information stored in model object (or sample size information stored "
                             "in model object contains NAs).")
        preci = {"sei": lambda: np.sqrt(vi), "vi": lambda: vi, "ninv": lambda: 1 / np.asarray(x.ni, float),
                 "sqrtninv": lambda: 1 / np.sqrt(np.asarray(x.ni, float))}[prec]()
        if ddd.get("scaleprec") is None or ddd.get("scaleprec"):
            preci = preci / preci.max()
    else:
        preci = np.ones(k)
    precis = dict(min=float(preci.min()), max=float(preci.max()), mean=float(preci.mean()), median=float(np.median(preci)))

    if ddd.get("pval") is None:
        pvals = _selmodel_pval(yi, vi, alternative)
    else:
        # R checks the length against k.all, then applies the model's subset / not.na
        pvals = np.atleast_1d(np.asarray(ddd["pval"], float))
        k_all = int(getattr(x, "k_all", k) or k)
        if len(pvals) != k_all:
            raise ValueError("Length of the 'pval' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (len(pvals), k_all))
        if getattr(x, "subset", None) is not None:
            pvals = pvals[np.asarray(x.subset)]
        if getattr(x, "not_na", None) is not None:
            pvals = pvals[np.asarray(x.not_na, bool)]
        if np.any(np.isnan(pvals)):
            raise ValueError("No missing values in 'pval' argument allowed.")
        if np.any(pvals <= 0) or np.any(pvals > 1):
            raise ValueError("One or more 'pval' values are <= 0 or > 1.")

    if steps is None or (np.ndim(steps) == 0 and np.isnan(steps)):
        steps = np.array([np.nan])
    else:
        steps = np.atleast_1d(np.asarray(steps, float))
    # R treats a single NA or NaN cutoff as unspecified.
    stepsspec = not (steps.size == 1 and np.isnan(steps.item()))
    if stepsspec:
        if np.any(np.isnan(steps)):
            raise ValueError("No missing values allowed in 'steps' argument.")
        if type_ != "trunc" and np.any((steps < 0) | (steps > 1)):
            raise ValueError("Value(s) specified for 'steps' argument must be between 0 and 1.")
        steps = np.unique(steps)
        if type_ not in ("trunc", "beta"):
            if steps.size == 0:
                # R 5.3-4 stops here with "missing value where TRUE/FALSE needed" (if (steps[1] == 0) on an empty vector)
                raise ValueError("The 'steps' argument has length 0; it must hold at least one value.")
            if steps[0] == 0:
                raise ValueError("Lowest 'steps' value must be > 0.")
            if steps[-1] != 1:
                steps = np.r_[steps, 1.0]
    if type_ == "trunc" and not stepsspec:
        stepsspec = True
        steps = np.array([0.0])

    if subset is None:
        subset_v = np.ones(k, bool)
        subset_spec = False
    else:
        # R: .getx() (a variable of the model's data), .chksubset(subset, k.all), the model's subset, then not.na.
        # A non-ML input was refitted above without data, so there k.all = k and a variable name is not found
        # (R behaves the same; POSSIBLE-R-ISSUES.md R-5).
        from ._rhelp import chksubset as _chksubset
        sv = subset
        if isinstance(sv, str):
            data = getattr(x, "data", None)
            try:
                sv = np.asarray(data[sv]) if data is not None else None
            except (KeyError, TypeError, IndexError):
                sv = None
            if sv is None:
                raise ValueError("Cannot find the object/variable ('%s') specified for the 'subset' argument." % subset)
        k_all = int(getattr(x, "k_all", k) or k)
        subset_v = _chksubset(sv, k_all, argname="subset")
        if getattr(x, "subset", None) is not None:
            subset_v = subset_v[np.asarray(x.subset)]
        if getattr(x, "not_na", None) is not None:
            subset_v = subset_v[np.asarray(x.not_na, bool)]
        subset_spec = True

    from ._rhelp import check_flag, IF_FLAG, IF_OR_K
    check_flag(verbose, *IF_FLAG, **IF_OR_K)                # R: if (verbose) con$verbose <- verbose
    con = dict(verbose=False, delta_init=None, beta_init=None, tau2_init=None, delta_min=None, delta_max=None,
               tau2_max=np.inf, tau2tol=min(float(np.min(vi / 10)), 1e-4), deltatol=1e-4, pval_min=None,
               optimizer="optim", optmethod="BFGS", hes_beta_fix=False, hes_tau2_fix=False, hes_delta_fix=False,
               htransf=False, hessianCtrl=None, hesspack="numDeriv", scaleX=not betaspec)
    optcontrol = {}
    for kname, v in control.items():
        kk = kname.replace(".", "_")
        m = [c for c in con if c.startswith(kk)]
        if len(m) == 1:
            con[m[0]] = v
        elif kname != "intCtrl":
            optcontrol[kname] = v          # R: control arguments that are not selmodel's own go to optim()
    # R: optimizer = "Nelder-Mead" or "BFGS" is shorthand for optimizer = "optim" with that method
    if con["optimizer"] in ("Nelder-Mead", "BFGS"):
        con["optmethod"], con["optimizer"] = con["optimizer"], "optim"
    if con["optimizer"] == "alabama":
        con["optimizer"] = "constrOptim.nl"
    # R: type="stepcon" needs a constrained optimizer; solnp is the default
    if type_ == "stepcon":
        if con["optimizer"] == "optim" and con["optmethod"] == "BFGS":
            con["optimizer"] = "solnp"
        elif con["optimizer"] not in ("solnp", "nloptr", "constrOptim.nl", "auglag"):
            con["optimizer"] = "solnp"
            warnings.warn("Can only use optimizers 'solnp', 'nloptr', 'constrOptim.nl', or 'auglag' when "
                          "type='stepcon' (resetting to 'solnp').", MetaforWarning)
    if type_ != "stepcon" and con["optimizer"] == "constrOptim.nl":
        con["optimizer"] = "optim"
        warnings.warn("Cannot use 'constrOptim.nl' optimizer to fit this model (resetting to 'optim').", MetaforWarning)
    if con["optimizer"] == "nloptr":
        if type_ != "stepcon" or optcontrol.get("algorithm", "NLOPT_LN_COBYLA") != "NLOPT_LN_COBYLA":
            raise NotImplementedInPort("selmodel(optimizer='nloptr') supports NLOPT_LN_COBYLA for type='stepcon'.")
        optcontrol.setdefault("ftol_rel", 1e-8)
        optname, optkw = "nloptr", dict(control=optcontrol)
    elif con["optimizer"] in ("constrOptim.nl", "auglag"):
        # R: alabama::constrOptim.nl / auglag(par=..., fn=..., [hin=...,] control.optim=optcontrol,
        # control.outer=list(trace=FALSE)); a 'control.outer' given in the control list replaces the latter
        # (names as in alabama, e.g. control=list(optimizer="auglag", control.outer=list(method="BFGS", itmax=100)))
        co = dict(optcontrol.pop("control.outer", None) or {})
        if "control.outer" in control or "control_outer" in control:
            co.setdefault("trace", True)
        else:
            co = {"trace": False}
        optname, optkw = con["optimizer"], dict(control_optim=dict(optcontrol), control_outer=co)
    elif con["optimizer"] == "solnp":
        # R: Rsolnp::solnp(pars=..., fun, [ineqfun, ineqLB, ineqUB,] control=optcontrol) with trace=FALSE
        optname, optkw = "solnp", dict(control=dict(optcontrol))
    elif con["optimizer"] == "nlminb":
        # R: nlminb(start=c(beta.init, tau2.init, delta.init), .selmodel.ll.*, control=optcontrol)
        optname, optkw = "nlminb", dict(control=optcontrol)
    else:
        # optim() settings that change the result and are not translated; every other name is ignored, as optim()
        # does ('trace', 'REPORT', names it does not know)
        unknown = set(optcontrol) & {"fnscale", "parscale", "type", "lmm", "factr", "pgtol", "temp", "tmax"}
        if unknown:
            raise NotImplementedInPort("optim control argument(s) not implemented: " + ", ".join(sorted(unknown)))
        optkw = dict(maxit=int(optcontrol.get("maxit", 500 if con["optmethod"] == "Nelder-Mead" else 100)), reltol=float(optcontrol.get("reltol", math.sqrt(_EPS))),
                     abstol=float(optcontrol.get("abstol", -math.inf)), ndeps=float(optcontrol.get("ndeps", 1e-3)))
        if con["optmethod"] == "Nelder-Mead":
            optkw.update({k_: float(optcontrol[k_]) for k_ in ("alpha", "beta", "gamma") if k_ in optcontrol})
        if con["optimizer"] != "optim" or con["optmethod"] not in ("BFGS", "Nelder-Mead"):
            raise NotImplementedInPort("Only optim(method='BFGS' or 'Nelder-Mead') and nlminb are available as optimizer.")
        optname = con["optmethod"]
    if type_ == "stepcon" and precspec:      # R: [b]
        warnings.warn("Argument 'prec' ignored (not applicable to this type of selection model).", MetaforWarning)
        preci = np.ones(k)
    if not ddd.get("skiphes"):
        con["hesspack"] = _numderiv.match_hesspack(con["hesspack"], allow_calculus=True)
    hessCtrl = dict(con["hessianCtrl"]) if con["hessianCtrl"] else {}   # R: r = 6 for numDeriv unless given
    intCtrl = dict(lower=-np.inf, upper=np.inf, subdivisions=100, rel_tol=_EPS ** 0.25)
    for kname, v in (control.get("intCtrl") or {}).items():
        intCtrl[kname.replace(".", "_")] = v

    int_only, int_incl = bool(x.int_only), bool(x.int_incl)
    Xsave, mX = None, None
    if (not int_only) and int_incl and con["scaleX"]:
        Xsave = X.copy()
        meanX = np.array([_r_colmean(X[:, j]) for j in range(1, p)])     # R: colMeans(X[, 2:p, drop=FALSE])
        sdX = np.array([_r_sd(X[:, j]) for j in range(1, p)])            # R: apply(X[, 2:p, drop=FALSE], 2, sd)
        is_d = np.array([_is_dummy(X[:, j]) for j in range(p)])
        mX = np.zeros((p, p))
        mX[0, 0] = 1.0
        mX[0, 1:] = -np.where(is_d[1:], 0.0, meanX / sdX)
        mX[1:, 1:] = np.diag(np.where(is_d[1:], 1.0, 1.0 / sdX))
        for j in range(p):
            if not is_d[j]:
                X[:, j] = _r_scale(X[:, j])      # R: apply(X[, !is.d, drop=FALSE], 2, scale)

    if con["beta_init"] is None:
        beta_init = np.ravel(np.asarray(x.beta, float))
    else:
        beta_init = np.atleast_1d(np.asarray(con["beta_init"], float))
        if len(beta_init) != p:      # R wording
            raise ValueError("Length of the 'beta.init' argument (%d) does not match the actual number of "
                             "parameters (%d)." % (len(beta_init), p))
    if mX is not None:
        beta_init = np.linalg.solve(mX, beta_init)
    tau2_max = float(con["tau2_max"])
    if float(np.ravel(x.tau2)[0]) >= tau2_max:
        raise ValueError("Value of 'tau2.max' must be > tau^2 value.")
    if con["tau2_init"] is None:
        tau2_init = math.log(float(np.ravel(x.tau2)[0]) + 1e-3)
    else:      # R's three checks and messages
        t2i = np.atleast_1d(np.asarray(con["tau2_init"], float))
        if len(t2i) != 1:
            raise ValueError("Argument 'tau2.init' should specify a single value.")
        if t2i[0] <= 0:
            raise ValueError("Value of 'tau2.init' must be > 0.")
        if t2i[0] >= tau2_max:
            raise ValueError("Value of 'tau2.init' must be < 'tau2.max'.")
        tau2_init = math.log(float(t2i[0]))

    td, steps = _typedef(type_, steps, stepsspec, True, precspec, decreasing, yi, alternative)
    deltas = td["deltas"]
    if type_ == "stepfun" and precspec:
        if decreasing:
            warnings.warn("Argument 'prec' ignored (not applicable to this type of selection model).", MetaforWarning)
            preci = np.ones(k)
        else:
            warnings.warn("Adding a precision measure to this selection model is undocumented and experimental.", MetaforWarning)
    elif precspec and type_ in ("beta", "trunc", "truncest"):
        warnings.warn("Argument 'prec' ignored (not applicable to this type of selection model).", MetaforWarning)
    if type_ == "truncest":
        if stepsspec:
            warnings.warn("Argument 'steps' ignored (not applicable to this type of selection model).", MetaforWarning)
        stepsspec = False
        steps = np.array([np.nan])
    delta_lb, delta_ub = np.array(td["delta_lb"], float), np.array(td["delta_ub"], float)
    lb_excl, ub_excl = td["delta_lb_excl"], td["delta_ub_excl"]
    delta_min_check, delta_max_check = True, td.get("delta_max_check", True)

    if type_ == "stepfun" and decreasing and con["htransf"]:
        raise ValueError("Cannot use 'htransf=TRUE' for this type of selection model.")

    def _bounds(v, nm, isna_ok):
        # R's lower-bound loop, then upper-bound loop, with R's wording (> / >=, < / <=)
        for j in range(deltas):
            if isna_ok and np.isnan(v[j]):
                continue
            if lb_excl[j] and v[j] <= delta_lb[j]:
                raise ValueError("Value of '%s[%d]' must be > %s for this type of selection model." % (nm, j + 1, _rnum(delta_lb[j])))
            if (not lb_excl[j]) and v[j] < delta_lb[j]:
                raise ValueError("Value of '%s[%d]' must be >= %s for this type of selection model." % (nm, j + 1, _rnum(delta_lb[j])))
        for j in range(deltas):
            if isna_ok and np.isnan(v[j]):
                continue
            if ub_excl[j] and v[j] >= delta_ub[j]:
                raise ValueError("Value of '%s[%d]' must be < %s for this type of selection model." % (nm, j + 1, _rnum(delta_ub[j])))
            if (not ub_excl[j]) and v[j] > delta_ub[j]:
                raise ValueError("Value of '%s[%d]' must be <= %s for this type of selection model." % (nm, j + 1, _rnum(delta_ub[j])))

    def _vec(v, nm):
        v = np.atleast_1d(np.asarray(v, float))
        if len(v) == 1:
            v = np.repeat(v, deltas)
        if len(v) != deltas:
            raise ValueError("Argument '%s' should be of length %d for this type of selection model." % (nm, deltas))
        return v

    if delta is None:
        delta_arg = np.full(deltas, np.nan)
    else:
        delta_arg = _vec(delta, "delta")
        _bounds(delta_arg, "delta", True)
    if type_ == "stepfun":
        if decreasing:
            delta_arg[0] = 1.0
        elif np.isnan(delta_arg[0]):
            delta_arg[0] = 1.0
    if type_ == "stepcon":
        delta_arg[0] = 1.0
    delta_min = _vec(td["delta_min"] if con["delta_min"] is None else con["delta_min"], "delta.min")
    if np.any(np.isnan(delta_min)):
        raise ValueError("No missing values allowed in 'delta.min'.")
    _bounds(delta_min, "delta.min", False)
    delta_min = np.where(~np.isnan(delta_arg) & (delta_min > delta_arg), delta_arg - _EPS ** 0.2, delta_min)
    delta_max = _vec(td["delta_max"] if con["delta_max"] is None else con["delta_max"], "delta.max")
    if np.any(np.isnan(delta_max)):
        raise ValueError("No missing values allowed in 'delta.max'.")
    _bounds(delta_max, "delta.max", False)
    if np.any(delta_max < delta_min):
        raise ValueError("Value(s) of 'delta.max' must be >= value(s) of 'delta.min'.")
    delta_max = np.where(~np.isnan(delta_arg) & (delta_max < delta_arg), delta_arg + _EPS ** 0.2, delta_max)
    delta_init = _vec(td["delta_init"] if con["delta_init"] is None else con["delta_init"], "delta.init")
    if np.any(np.isnan(delta_init)):
        raise ValueError("No missing values allowed in 'delta.init'.")
    _bounds(delta_init, "delta.init", False)

    mapfun = [None] * deltas
    mapinvfun = [None] * deltas
    if ddd.get("defmap") or td.get("defmap") or np.any(np.isinf(delta_max)):
        mapfun, mapinvfun = list(td["delta_transf_fun"]), list(td["delta_inv_fun"])
    if type_ == "truncest":
        mapfun[1], mapinvfun[1] = "I", "I"
    delta_init_t = np.array([_mapinvfun(v, lo, hi, mf) for v, lo, hi, mf in zip(delta_init, delta_min, delta_max, mapinvfun)])
    delta_init_t = np.where(np.isnan(delta_arg), delta_init_t, delta_arg)
    pval_min = td["pval_min"] if con["pval_min"] is None else con["pval_min"]

    nfree = (0 if (fe or x.tau2_fix) else 1) + int(np.sum(np.isnan(delta_arg)))
    ksub = int(subset_v.sum())
    if ksub < p + nfree:      # R names k_subset when 'subset' was given
        raise ValueError("Number of studies (%s=%d) is too small to fit the selection model."
                         % ("k_subset" if subset_spec else "k", ksub))

    pvals = np.where(pvals < pval_min, pval_min, pvals)
    pvals = np.where(pvals > 1 - pval_min, 1 - pval_min, pvals)

    pgrp, ptable = None, None
    if type_ != "trunc" and stepsspec:
        pgrp, ptable = _ptable(pvals, steps, subset_v)
        if ddd.get("ptable"):
            return ptable
        if any(v == 0 for v in ptable.values()) and not ddd.get("skipintcheck"):
            if type_ == "stepfun" and np.any(np.isnan(delta_arg[1:])):
                warnings.warn("One or more intervals do not contain any observed p-values.", MetaforWarning)
            if type_ != "stepfun":
                warnings.warn("One of the intervals does not contain any observed p-values.", MetaforWarning)
    elif type_ == "stepfun":
        pgrp = None

    ctx = dict(yi=yi, vi=vi, X=X, preci=preci, subset=subset_v, p=p, pvals=pvals, deltas=deltas, mapfun=mapfun,
               delta_min=delta_min, delta_max=delta_max, decreasing=decreasing, tau2_max=tau2_max, steps=steps,
               pgrp=pgrp, alternative=alternative, pval_min=pval_min, type=type_,
               wi=(_wi_factory(type_) if td["ll"] == "cont" else None),
               lower=intCtrl["lower"], upper=intCtrl["upper"], subdivisions=intCtrl["subdivisions"],
               rel_tol=intCtrl["rel_tol"])
    llfun = {"cont": _ll_cont, "stepfun": _ll_stepfun, "trunc": _ll_trunc}[td["ll"]]
    nan_beta = np.full(p, np.nan)

    if verbose or con["verbose"]:
        print("fitting selection model (type=%s) ..." % type_)

    par0 = np.r_[beta_init, tau2_init, delta_init_t]
    try:
        if type_ == "stepcon" and optname in ("solnp", "nloptr", "constrOptim.nl", "auglag"):
            # R: ineqfun=.rma.selmodel.ineqfun.pos, ineqLB=rep(0,deltas-1), ineqUB=rep(1,deltas-1) (solnp);
            # hin=.rma.selmodel.ineqfun.pos (constrOptim.nl, auglag)
            def _ineq(par):
                dd = np.array([_mapfun(v, lo, hi, mf) for v, lo, hi, mf in
                               zip(np.asarray(par, float)[p + 1:p + 1 + deltas], delta_min, delta_max, mapfun)])
                dd = np.where(np.isnan(delta_arg), dd, delta_arg)
                return -np.diff(dd)
            if optname == "solnp":
                optkw_c = dict(optkw, ineqfun=_ineq, ineqLB=np.zeros(deltas - 1), ineqUB=np.ones(deltas - 1))
            elif optname == "nloptr":
                optkw_c = dict(optkw, inequality=lambda par: -_ineq(par))
            else:
                optkw_c = dict(optkw, hin=_ineq)
        else:
            optkw_c = optkw
        opt = _sel_optim_dispatch(optname, lambda par: llfun(par, ctx, True, True, tau2_arg, beta_arg, delta_arg), par0, **optkw_c)
    except Exception as exc:
        raise RuntimeError("Error during the optimization. Use verbose=TRUE and see\n       help(selmodel) for more "
                           "details on the optimization routines.") from exc
    if ddd.get("retopt"):
        return opt
    if opt["convergence"] != 0:
        if optname == "nloptr":
            raise RuntimeError("Optimizer (nloptr::nloptr) did not achieve convergence (status = %d)." % opt["status"])
        raise RuntimeError("Optimizer (%s) did not achieve convergence (convergence = %d)." % (
            {"solnp": "Rsolnp::solnp", "constrOptim.nl": "alabama::constrOptim.nl", "auglag": "alabama::auglag"}.get(
                con["optimizer"], con["optimizer"]), opt["convergence"]))
    par_hat = opt["par"]
    tau2_transf = par_hat[p]
    delta_transf = par_hat[p + 1:p + 1 + deltas]

    fit = llfun(par_hat, ctx, True, True, tau2_arg, beta_arg, delta_arg, dofit=True)
    ll, beta, tau2, delta_hat = fit["ll"], fit["beta"], fit["tau2"], fit["delta"]
    if (delta_min_check and np.any(np.isnan(delta_arg) & (delta_hat <= delta_min + _EPS ** 0.25))) or \
            (delta_max_check and np.any(np.isnan(delta_arg) & (delta_hat >= delta_max - 100 * _EPS ** 0.25))):
        warnings.warn("One or more 'delta' estimates are (almost) equal to their lower or upper bound.\n"
                      "Treat results with caution (or consider adjusting 'delta.min' and/or 'delta.max').", MetaforWarning)

    # ---- Hessian ----
    H = np.nan
    vb = np.full((p, p), np.nan)
    se_tau2 = np.nan
    vd = np.full((deltas, deltas), np.nan)
    beta_hes = beta.copy() if con["hes_beta_fix"] else beta_arg
    tau2_hes = tau2 if (con["hes_tau2_fix"] or tau2 < con["tau2tol"]) else tau2_arg
    if con["hes_delta_fix"]:
        delta_hes = delta_hat.copy()
    elif type_ == "stepfun":
        delta_hes = np.where(delta_hat < con["deltatol"], delta_hat, delta_arg)
    else:
        delta_hes = delta_arg
    hest = np.r_[np.isnan(beta_hes), np.isnan(tau2_hes), np.isnan(delta_hes)]
    if hest.any() and not ddd.get("skiphes"):
        if con["htransf"]:
            fh = lambda z: llfun(z, ctx, True, True, tau2_hes, beta_hes, delta_hes)
            xh = par_hat
        else:
            fh = lambda z: llfun(z, ctx, False, False, tau2_hes, beta_hes, delta_hes)
            xh = np.r_[beta, tau2, delta_hat]
        try:
            # R: numDeriv::hessian(<likelihood>, x=..., method.args=con$hessianCtrl, ...), r = 6 by default
            H = _numderiv.hessian_by_pack(fh, xh, con["hesspack"], hessCtrl, r=6, allow_calculus=True)
            Hh = H[np.ix_(hest, hest)]
            iH = None
            try:
                L = np.linalg.cholesky(Hh)
                Li = np.linalg.inv(L)
                iH = Li.T @ Li
                if not np.all(np.isfinite(iH)):
                    iH = None
            except np.linalg.LinAlgError:
                iH = None
            if iH is None:
                warnings.warn("Error when trying to invert the Hessian.", MetaforWarning)
            else:
                full = np.zeros((len(hest), len(hest)))
                full[np.ix_(hest, hest)] = iH
                nb = np.isnan(beta_hes)
                if nb.any():
                    vb[np.ix_(nb, nb)] = full[:p, :p][np.ix_(nb, nb)]
                if np.isnan(tau2_hes):
                    se_tau2 = math.sqrt(full[p, p])
                nd_ = np.isnan(delta_hes)
                if nd_.any():
                    vd[np.ix_(nd_, nd_)] = full[p + 1:, p + 1:][np.ix_(nd_, nd_)]
        except Exception:
            warnings.warn("Error when trying to compute the Hessian.", MetaforWarning)

    # ---- Wald-type tests ----
    if mX is not None:
        beta = mX @ beta
        vb = mX @ vb @ mX.T
        X = Xsave
    btt = [b - 1 for b in x.btt]
    try:
        Vb = vb[np.ix_(btt, btt)]
        L = np.linalg.cholesky(Vb)
        Li = np.linalg.inv(L)
        QM = float(beta[btt] @ (Li.T @ Li) @ beta[btt])
    except Exception:
        QM = np.nan
    QMp = float(stats.chi2.sf(QM, df=x.m)) if not np.isnan(QM) else np.nan
    se = np.sqrt(np.diag(vb))
    zval = beta / se
    pval_b = 2 * stats.norm.sf(np.abs(zval))
    crit = stats.norm.isf(x.level / 2)
    ci_lb, ci_ub = beta - crit * se, beta + crit * se
    se_delta = np.sqrt(np.diag(vd))
    if con["htransf"]:
        zval_delta = np.full(deltas, np.nan)
        pval_delta = np.full(deltas, np.nan)
        ci_lb_delta = np.array([_mapfun(v, lo, hi, mf) for v, lo, hi, mf in
                                zip(delta_transf - crit * se_delta, delta_min, delta_max, mapfun)])
        ci_ub_delta = np.array([_mapfun(v, lo, hi, mf) for v, lo, hi, mf in
                                zip(delta_transf + crit * se_delta, delta_min, delta_max, mapfun)])
        vd = np.full((deltas, deltas), np.nan)
        se_delta = np.full(deltas, np.nan)
    else:
        zval_delta = (delta_hat - np.array(td["H0_delta"])) / se_delta
        pval_delta = 2 * stats.norm.sf(np.abs(zval_delta))
        ci_lb_delta = delta_hat - crit * se_delta
        ci_ub_delta = delta_hat + crit * se_delta
    ci_lb_delta = np.where(ci_lb_delta < delta_lb, delta_lb, ci_lb_delta)
    ci_ub_delta = np.where(ci_ub_delta > delta_ub, delta_ub, ci_ub_delta)
    ci_lb_delta = np.where(ci_lb_delta < delta_min, delta_min, ci_lb_delta)
    ci_ub_delta = np.where(ci_ub_delta > delta_max, delta_max, ci_ub_delta)
    if con["htransf"]:
        ci_lb_tau2 = _rexp(tau2_transf - crit * se_tau2)
        ci_ub_tau2 = _rexp(tau2_transf + crit * se_tau2)
        se_tau2 = se_tau2 * _rexp(tau2_transf)
    else:
        ci_lb_tau2 = tau2 - crit * se_tau2
        ci_ub_tau2 = tau2 + crit * se_tau2
    if not np.isnan(ci_lb_tau2) and ci_lb_tau2 < 0:
        ci_lb_tau2 = 0.0

    # ---- LRT for tau^2 = 0 ----
    LRT_tau2 = LRTp_tau2 = np.nan
    if (not x.tau2_fix) and (not fe) and not ddd.get("skiphet"):
        # (R quirk, reproduced): R has already put back the unscaled X (X <- Xsave) at this point, so the
        # tau^2 = 0 fit uses the original moderators with starting values on the rescaled-X scale.
        ctx0 = dict(ctx, X=np.asarray(X, float))
        try:
            opt0 = _sel_optim_dispatch(optname, lambda par: llfun(par, ctx0, True, False, 0.0, beta_arg, delta_arg),
                              np.r_[beta_init, tau2_init, delta_init_t],
                              **(dict(optkw, quiet=False) if optname == "solnp" else optkw))
            if True:      # R does not check opt.res$convergence here (only try-errors)
                fit0 = llfun(opt0["par"], ctx0, True, False, 0.0, beta_arg, delta_arg, dofit=True)
                LRT_tau2 = max(0.0, -2 * (fit0["ll"] - ll))
                LRTp_tau2 = float(stats.chi2.sf(LRT_tau2, df=1))
        except Exception:
            pass

    # ---- LRT for the selection model parameter(s) ----
    ll0 = float(x.fit_stats["ML"]["ll"])
    LRT = max(0.0, -2 * (ll0 - ll))
    LRTdf = int(np.sum(np.isnan(delta_arg) & np.array(td["delta_LRT"])))
    LRTp = float(stats.chi2.sf(LRT, df=LRTdf)) if LRTdf > 0 else np.nan

    parms = p + (0 if (fe or x.tau2_fix) else 1) + int(np.sum(np.isnan(delta_arg)))
    llML = ll
    fit_stats = {"ML": {"ll": llML, "dev": -2 * llML, "AIC": -2 * llML + 2 * parms,
                        "BIC": -2 * llML + parms * math.log(k),
                        "AICc": -2 * llML + 2 * parms * max(k, parms + 2) / (max(k, parms + 2) - parms - 1)},
                 "REML": {r: np.nan for r in ("ll", "dev", "AIC", "BIC", "AICc")}}
    try:
        from .rma_uni import FitStats
        fs = FitStats()
        fs.update(fit_stats)
        fit_stats = fs
    except Exception:
        pass

    res = RmaUniSelmodel()
    res.__dict__.update(x.__dict__)
    # R: res$call is the selmodel call and res$time its own time, not those of the fit in 'x'.  The public
    # metafor.selmodel() records both; a direct call of this function has neither.
    res.__dict__.pop("_rcall", None)
    res.__dict__.pop("_refit_call", None)
    res.__dict__.pop("time", None)
    res.beta = res.b = beta
    res.se, res.zval, res.pval, res.ci_lb, res.ci_ub, res.vb = se, zval, pval_b, ci_lb, ci_ub, vb
    res.betaspec = betaspec
    res.tau2 = res.tau2_f = tau2
    res.se_tau2, res.ci_lb_tau2, res.ci_ub_tau2 = se_tau2, ci_lb_tau2, ci_ub_tau2
    res.dfs = res.ddf = np.nan     # R: NA
    res.test = "z"
    res.s2w = 1
    res.QE = res.QEp = res.I2 = res.H2 = res.vt = np.nan
    res.R2 = None
    res.QM, res.QMp = QM, QMp
    res.delta, res.vd, res.se_delta, res.zval_delta, res.pval_delta = delta_hat, vd, se_delta, zval_delta, pval_delta
    res.ci_lb_delta, res.ci_ub_delta, res.deltas = ci_lb_delta, ci_ub_delta, deltas
    res.delta_fix = ~np.isnan(delta_arg)
    res.hessian, res.hest = H, hest
    res.ll, res.ll0, res.LRT, res.LRTdf, res.LRTp = ll, ll0, LRT, LRTdf, LRTp
    res.LRT_tau2, res.LRTp_tau2 = LRT_tau2, LRTp_tau2
    res.M = np.diag(vi + tau2)
    res.model = "rma.uni.selmodel"
    res.parms, res.fit_stats, res.pvals = parms, fit_stats, pvals
    res.digits = digits
    res.type, res.steps, res.decreasing, res.stepsspec = type_, steps, decreasing, stepsspec
    res.pgrp = pgrp
    res.ptable = ptable if ptable is not None else np.nan   # R: NA when the type has no steps
    res.k0, res.k1 = int(np.sum(~subset_v)), int(np.sum(subset_v))
    res.alternative, res.pval_min, res.prec, res.precspec, res.precis = alternative, pval_min, prec, precspec, precis
    res.delta_lb, res.delta_ub, res.delta_min, res.delta_max, res.tau2_max = delta_lb, delta_ub, delta_min, delta_max, tau2_max
    res.control = control
    res.opt = opt
    res.method = x.method
    return res
