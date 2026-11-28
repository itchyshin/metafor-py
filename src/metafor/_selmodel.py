# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of selmodel.rma.uni() from the R package 'metafor' 5.3-4 (selmodel.rma.uni.r,
# misc.func.hidden.selmodel.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang
# Viechtbauer.  The BFGS routine is a port of vmmin() from R-core (src/appl/optim.c, GPL-2+).
# Same licence (GPL-2.0-or-later).  See PROVENANCE-S4S7.md.
"""selmodel(): selection models for rma.uni objects (Vevea-Hedges step function, beta, half-normal,
negative-exponential, logistic, power, ... selection functions; truncated normal).

What is reproduced exactly (same formulas, same QUADPACK qagi quadrature settings as R's integrate()):
the selection-model log-likelihood, the parameter mappings (exp / logistic maps with delta.min/delta.max),
the rescaling of moderators, the numDeriv-style Richardson Hessian (r = 6) and the Wald/LRT inference.
Optimisation uses a port of R's optim(method="BFGS") (vmmin with R's finite-difference gradient,
ndeps = 1e-3, reltol = sqrt(eps), maxit = 100), so the iterates -- and R's convergence failure for
type="stepfun" on BCG -- follow R's path up to floating-point differences in the likelihood.

Not ported: type="stepcon" (needs Rsolnp/nloptr), optimizers other than optim/BFGS, ``verbose`` plots,
parallel evaluation, the hesspack alternatives to numDeriv.
"""

import copy
import math
import warnings

import numpy as np
from scipy import integrate, stats

from ._optim import numderiv_hessian
from .rma_uni import NotImplementedInPort, RmaUni, _is_dummy, rma_uni, _cols_dict

_EPS = np.finfo(float).eps
_SQRT2 = math.sqrt(2.0)
_LOG_SQRT2PI = 0.5 * math.log(2 * math.pi)


class RmaUniSelmodel(RmaUni):
    """Class c("rma.uni.selmodel", "rma.uni", "rma")."""

    def __repr__(self):
        return "<RmaUniSelmodel type=%s k=%d beta=%s tau2=%.6g delta=%s ll=%.6f>" % (
            self.type, self.k, np.array2string(np.ravel(self.beta), precision=4), self.tau2,
            np.array2string(np.asarray(self.delta), precision=4), self.ll)


# ---------------------------------------------------------------------------
# R's optim(method = "BFGS"): vmmin() from src/appl/optim.c
# ---------------------------------------------------------------------------

def _num_grad(fn, p, ndeps=1e-3):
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


def optim_bfgs(fn, par, maxit=100, reltol=math.sqrt(_EPS), abstol=-math.inf, ndeps=1e-3):
    """R: optim(par, fn, method="BFGS") with numerical gradient.  Returns dict(par, value, counts, convergence)."""
    stepredn, acctol, reltest = 0.2, 0.0001, 10.0
    b = np.array(par, float)
    n = len(b)
    f = fn(b)
    if not math.isfinite(f):
        raise RuntimeError("initial value in 'vmmin' is not finite")
    Fmin = f
    funcount = gradcount = 1
    g = _num_grad(fn, b, ndeps)
    it = 1
    ilast = gradcount
    B = np.zeros((n, n))
    fail = 0
    t = np.zeros(n)
    count = 0
    # W4: the loops below follow vmmin() in R's src/appl/optim.c operation by operation (B is the lower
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
                s -= B[i, j] * g[j]
            for j in range(i + 1, n):
                s -= B[j, i] * g[j]
            tl[i] = s
            gradproj += s * g[i]
        t = np.array(tl)
        if gradproj < 0.0:
            steplength = 1.0
            accpoint = False
            while True:
                count = 0
                bn = np.empty(n)
                for i in range(n):
                    bn[i] = X[i] + steplength * tl[i]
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
                g = _num_grad(fn, b, ndeps)
                gradcount += 1
                it += 1
                D1 = 0.0
                for i in range(n):
                    tl[i] = steplength * tl[i]
                    c[i] = g[i] - c[i]
                    D1 += tl[i] * c[i]
                if D1 > 0:
                    D2 = 0.0
                    Xv = [0.0] * n
                    for i in range(n):
                        s = 0.0
                        for j in range(i + 1):
                            s += B[i, j] * c[j]
                        for j in range(i + 1, n):
                            s += B[j, i] * c[j]
                        Xv[i] = s
                        D2 += s * c[i]
                    D2 = 1.0 + D2 / D1
                    for i in range(n):
                        for j in range(i + 1):
                            B[i, j] += (D2 * tl[i] * tl[j] - Xv[i] * tl[j] - tl[i] * Xv[j]) / D1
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

def _selmodel_pval(yi, vi, alternative):
    zi = np.asarray(yi, float) / np.sqrt(vi)
    if alternative == "two.sided":
        return 2 * stats.norm.sf(np.abs(zi))
    return stats.norm.cdf(zi) if alternative == "less" else stats.norm.sf(zi)


def _mapfun(x, lb, ub, fun=None):
    if fun is None:
        if lb == 0 and ub == 1:
            return 1.0 / (1.0 + _rexp(-x))
        return lb + (ub - lb) / (1.0 + _rexp(-x))
    # W4: exp() overflows to Inf in R (math.exp raises), then pmin/pmax clamp it
    v = {"exp": _rexp, "I": lambda z: z, "plogis": lambda z: 1.0 / (1.0 + _rexp(-z))}[fun](x)
    return min(max(v, lb), ub)


def _rexp(z):
    try:
        return math.exp(z)
    except OverflowError:
        return math.inf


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
    # W4: labels as in R's .ptable() (as.character() of the bounds, left bound padded to a common width)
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
    e = math.exp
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
    yhat = X @ beta
    rel = ctx["rel_tol"]
    Ai = np.full(k, np.nan)
    for i in np.flatnonzero(subset):
        sdv = math.sqrt(vi[i])
        sd = math.sqrt(vi[i] + tau2)
        yh = yhat[i]
        pr = preci[i]

        def f(y, sdv=sdv, sd=sd, yh=yh, pr=pr):
            z = y / sdv
            if alt == "two.sided":
                p = math.erfc(abs(z) / _SQRT2)
            elif alt == "less":
                p = 0.5 * math.erfc(-z / _SQRT2)
            else:
                p = 0.5 * math.erfc(z / _SQRT2)
            if p < pval_min:
                p = pval_min
            if p > 1 - pval_min:
                p = 1 - pval_min
            u = (y - yh) / sd
            return wi(p, delta, pr, steps) * math.exp(-0.5 * u * u - _LOG_SQRT2PI) / sd

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            q = integrate.quad(f, ctx["lower"], ctx["upper"], epsabs=rel, epsrel=rel, limit=ctx["subdivisions"],
                               full_output=1)
        # W4: R's integrate() stops on any QUADPACK error code (ier > 0); .selmodel.ll.cont turns that into
        # this error (the optimiser then fails, or the Hessian step warns), so do the same
        if len(q) > 3:
            raise RuntimeError("Could not integrate over density in study %d." % (i + 1))
        Ai[i] = q[0]
    sdi = np.sqrt(vi + tau2)
    ll0 = float(np.sum(stats.norm.logpdf(yi[~subset], yhat[~subset], sdi[~subset])))
    s = subset
    wv = np.array([wi(p, delta, pr, steps) for p, pr in zip(pvals[s], preci[s])])
    with np.errstate(divide="ignore", invalid="ignore"):
        ll1 = float(np.sum(np.log(wv) + stats.norm.logpdf(yi[s], yhat[s], sdi[s]) - np.log(Ai[s])))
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
    yhat = X @ beta
    sei = np.sqrt(vi + tau2)
    N = len(steps)
    Ai = np.full(k, np.nan)
    nrm = stats.norm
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
    ll0 = float(np.sum(stats.norm.logpdf(yi[~s], yhat[~s], sei[~s])))
    with np.errstate(divide="ignore", invalid="ignore"):
        ll1 = float(np.sum(np.log(delta[pgrp[s]] / preci[s]) + stats.norm.logpdf(yi[s], yhat[s], sei[s]) - np.log(Ai[s])))
    llval = ll0 + ll1
    if dofit:
        return {"ll": llval, "beta": beta, "tau2": tau2, "delta": delta}
    return -llval


def _ll_trunc(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg, dofit=False):
    beta, tau2, delta = _unpack(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg)
    yi, vi, X, subset, alt = ctx["yi"], ctx["vi"], ctx["X"], ctx["subset"], ctx["alternative"]
    yhat = X @ beta
    sei = np.sqrt(vi + tau2)
    steps = ctx["steps"][0]
    if np.isnan(steps):
        steps = delta[1]
    s = subset
    ll0i = stats.norm.logpdf(yi[~s], yhat[~s], sei[~s])
    if alt == "greater":
        ll1i = np.where(yi[s] > steps, 0.0, np.log(delta[0])) + stats.norm.logpdf(yi[s], yhat[s], sei[s]) \
            - np.log(1 - (1 - delta[0]) * stats.norm.cdf(steps, yhat[s], sei[s]))
    else:
        ll1i = np.where(yi[s] < steps, 0.0, np.log(delta[0])) + stats.norm.logpdf(yi[s], yhat[s], sei[s]) \
            - np.log(1 - (1 - delta[0]) * stats.norm.sf(steps, yhat[s], sei[s]))
    llval = float(np.sum(ll0i) + np.sum(ll1i))
    if dofit:
        return {"ll": llval, "beta": beta, "tau2": tau2, "delta": delta}
    return -llval


def _unpack(par, ctx, delta_transf, tau2_transf, tau2_arg, beta_arg, delta_arg):
    p, deltas = ctx["p"], ctx["deltas"]
    par = np.asarray(par, float)
    beta = np.where(np.isnan(beta_arg), par[:p], beta_arg)
    tau2 = float(par[p])
    if tau2_transf:
        tau2 = math.exp(tau2)
    if not np.isnan(tau2_arg):
        tau2 = float(tau2_arg)
    if tau2 < _EPS * 10:
        tau2 = 0.0
    if tau2 > ctx["tau2_max"]:
        tau2 = ctx["tau2_max"]
    delta = par[p + 1:p + 1 + deltas].copy()
    if ctx["type"] == "stepfun" and ctx["decreasing"]:
        if delta_transf:
            delta = np.exp(delta)
            delta = np.exp(np.cumsum(np.r_[0.0, -delta[1:]]))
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
    elif type_ in ("trunc", "truncest"):
        if type_ == "trunc":
            if len(steps) != 1:
                raise ValueError("Can only specify a single value for the 'steps' argument for this type of selection model.")
            d.update(deltas=1, delta_transf_fun=["exp"], delta_inv_fun=["log"], delta_lb=[0.0], delta_ub=[np.inf],
                     delta_lb_excl=[False], delta_ub_excl=[False], delta_init=[1.0], delta_min=[0.0],
                     delta_max=[100.0], H0_delta=[1.0], delta_LRT=[True], pval_min=0.0, ll="trunc")
        else:
            sdy = float(np.std(yi, ddof=1))
            d.update(deltas=2, delta_transf_fun=["exp", "I"], delta_inv_fun=["log", "I"], delta_lb=[0.0, -np.inf],
                     delta_ub=[np.inf, np.inf], delta_lb_excl=[False, False], delta_ub_excl=[False, False],
                     delta_init=[1.0, float(np.mean(yi))],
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
    # W4: numpy floating-point warnings (log(0), exp overflow inside the optimiser) are not R warnings
    with np.errstate(all="ignore"):
        res = _selmodel_impl(x, type=type, alternative=alternative, prec=prec, subset=subset, delta=delta,
                             steps=steps, decreasing=decreasing, verbose=verbose, digits=digits, control=control, **ddd)
    if isinstance(res, RmaUniSelmodel):      # W4: kept for profile() / confint(), as R keeps them in the object
        res.scaleprec, res.defmap = ddd.get("scaleprec"), ddd.get("defmap")
        res.mapfun, res.mapinvfun = ddd.get("mapfun"), ddd.get("mapinvfun")
    return res


def _selmodel_impl(x, type=None, alternative="greater", prec=None, subset=None, delta=None, steps=None,
                   decreasing=False, verbose=False, digits=None, control=None, **ddd):
    if not isinstance(x, RmaUni) or getattr(x, "model", "") in ("rma.ls",) or x.__class__.__name__ in ("RmaLs",):
        raise TypeError("selmodel() requires an rma.uni object (not rma.ls / rma.gen / robust.rma).")
    if x.yi is None:
        raise ValueError("Information needed to fit the selection model is not available in the model object.")
    alternative = _match_arg(alternative, ["two.sided", "greater", "less"])     # W4: R match.arg (partial)
    if not x.allvipos:
        raise ValueError("Cannot fit selection model when one or more sampling variances are non-positive.")
    if (not x.weighted) or x.weights is not None:
        raise ValueError("Cannot fit selection model for unweighted models or models with custom weights.")
    if type is None:
        raise ValueError("Must choose a specific selection model via the 'type' argument (see 'help(selmodel)' for options).")
    import re
    hit = [t for t in _TYPES if re.search(type, t)]      # W4: R: type.options[grep(type, type.options)[1]]
    if not hit:
        raise ValueError("Unknown 'type' specified (see 'help(selmodel)' for options).")
    type_ = hit[0]
    if type_ == "stepcon":
        raise NotImplementedInPort("selmodel(type='stepcon') needs a constrained optimizer (Rsolnp/nloptr); not ported.")
    if type_ in ("trunc", "truncest") and alternative == "two.sided":
        raise ValueError("Cannot use alternative='two-sided' with this type of selection model.")
    decreasing = bool(decreasing)
    if type_ != "stepfun" and decreasing:
        warnings.warn("Argument 'decreasing' ignored (not applicable to this type of selection model).")
        decreasing = False
    control = dict(control or {})

    meth = x.method
    if meth not in ("FE", "EE", "CE", "ML"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                x = rma_uni(np.asarray(x.yi, float), x.vi, weights=x.weights, mods=_cols_dict(np.asarray(x.X, float)),
                            intercept=False, method="ML", weighted=x.weighted, test=x.test, level=x.level,
                            tau2=(float(np.ravel(x.tau2)[0]) if x.tau2_fix else None), control=x.control, skipr2=True)
        except Exception as exc:
            raise RuntimeError("Could not refit input model using method='ML'.") from exc
        meth = "ML"
    okargs = {"time", "tau2", "beta", "skiphes", "skiphet", "skipintcheck", "scaleprec", "defmap", "mapfun",
              "mapinvfun", "pval", "ptable", "retopt"}
    bad = [a for a in ddd if a not in okargs]
    if bad:      # W4: R .chkdots() wording
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(bad) > 1 else " ", ", ".join("'%s'" % a for a in bad)))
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
        prec = _match_arg(prec, ["sei", "vi", "ninv", "sqrtninv"])     # W4: R match.arg (partial, e.g. "sqrtni")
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
        # W4: R checks the length against k.all, then applies the model's subset / not.na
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

    stepsspec = False
    if steps is None or (np.ndim(steps) == 0 and np.isnan(steps)):
        steps = np.array([np.nan])
    else:
        stepsspec = True
        steps = np.atleast_1d(np.asarray(steps, float))
        if np.any(np.isnan(steps)):
            raise ValueError("No missing values allowed in 'steps' argument.")
        if type_ != "trunc" and np.any((steps < 0) | (steps > 1)):
            raise ValueError("Value(s) specified for 'steps' argument must be between 0 and 1.")
        steps = np.unique(steps)
        if type_ not in ("trunc", "beta"):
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
        subset_v = np.asarray(subset, bool)
        if len(subset_v) != k:
            raise ValueError("Length of 'subset' must equal the number of studies used in the model (k=%d)." % k)
        subset_spec = True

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
    unknown = set(optcontrol) - {"maxit", "reltol", "abstol", "ndeps"}
    if unknown:
        raise NotImplementedInPort("optim control argument(s) not ported: " + ", ".join(sorted(unknown)))
    optkw = dict(maxit=int(optcontrol.get("maxit", 100)), reltol=float(optcontrol.get("reltol", math.sqrt(_EPS))),
                 abstol=float(optcontrol.get("abstol", -math.inf)), ndeps=float(optcontrol.get("ndeps", 1e-3)))
    if con["optimizer"] not in ("optim", "BFGS") or con["optmethod"] != "BFGS":
        raise NotImplementedInPort("Only optim(method='BFGS') is ported as optimizer.")
    if con["hesspack"] != "numDeriv":
        raise NotImplementedInPort("Only hesspack='numDeriv' is ported.")
    hessCtrl = dict(r=6)
    if con["hessianCtrl"]:
        hessCtrl.update(con["hessianCtrl"])
    intCtrl = dict(lower=-np.inf, upper=np.inf, subdivisions=100, rel_tol=_EPS ** 0.25)
    for kname, v in (control.get("intCtrl") or {}).items():
        intCtrl[kname.replace(".", "_")] = v

    int_only, int_incl = bool(x.int_only), bool(x.int_incl)
    Xsave, mX = None, None
    if (not int_only) and int_incl and con["scaleX"]:
        Xsave = X.copy()
        meanX = X[:, 1:].mean(axis=0)
        sdX = X[:, 1:].std(axis=0, ddof=1)
        is_d = np.array([_is_dummy(X[:, j]) for j in range(p)])
        mX = np.zeros((p, p))
        mX[0, 0] = 1.0
        mX[0, 1:] = -np.where(is_d[1:], 0.0, meanX / sdX)
        mX[1:, 1:] = np.diag(np.where(is_d[1:], 1.0, 1.0 / sdX))
        for j in range(p):
            if not is_d[j]:
                X[:, j] = (X[:, j] - X[:, j].mean()) / X[:, j].std(ddof=1)

    if con["beta_init"] is None:
        beta_init = np.ravel(np.asarray(x.beta, float))
    else:
        beta_init = np.atleast_1d(np.asarray(con["beta_init"], float))
        if len(beta_init) != p:      # W4: R wording
            raise ValueError("Length of the 'beta.init' argument (%d) does not match the actual number of "
                             "parameters (%d)." % (len(beta_init), p))
    if mX is not None:
        beta_init = np.linalg.solve(mX, beta_init)
    tau2_max = float(con["tau2_max"])
    if float(np.ravel(x.tau2)[0]) >= tau2_max:
        raise ValueError("Value of 'tau2.max' must be > tau^2 value.")
    if con["tau2_init"] is None:
        tau2_init = math.log(float(np.ravel(x.tau2)[0]) + 1e-3)
    else:      # W4: R's three checks and messages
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
            warnings.warn("Argument 'prec' ignored (not applicable to this type of selection model).")
            preci = np.ones(k)
        else:
            warnings.warn("Adding a precision measure to this selection model is undocumented and experimental.")
    elif precspec and type_ in ("beta", "trunc", "truncest"):
        warnings.warn("Argument 'prec' ignored (not applicable to this type of selection model).")
    if type_ == "truncest":
        if stepsspec:
            warnings.warn("Argument 'steps' ignored (not applicable to this type of selection model).")
        stepsspec = False
        steps = np.array([np.nan])
    delta_lb, delta_ub = np.array(td["delta_lb"], float), np.array(td["delta_ub"], float)
    lb_excl, ub_excl = td["delta_lb_excl"], td["delta_ub_excl"]
    delta_min_check, delta_max_check = True, td.get("delta_max_check", True)

    if type_ == "stepfun" and decreasing and con["htransf"]:
        raise ValueError("Cannot use 'htransf=TRUE' for this type of selection model.")

    def _bounds(v, nm, isna_ok):
        # W4: R's lower-bound loop, then upper-bound loop, with R's wording (> / >=, < / <=)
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
    if ksub < p + nfree:      # W4: R names k_subset when 'subset' was given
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
                warnings.warn("One or more intervals do not contain any observed p-values.")
            if type_ != "stepfun":
                warnings.warn("One of the intervals does not contain any observed p-values.")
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
        opt = optim_bfgs(lambda par: llfun(par, ctx, True, True, tau2_arg, beta_arg, delta_arg), par0, **optkw)
    except Exception as exc:
        raise RuntimeError("Error during the optimization. Use verbose=TRUE and see\n       help(selmodel) for more "
                           "details on the optimization routines.") from exc
    if ddd.get("retopt"):
        return opt
    if opt["convergence"] != 0:
        raise RuntimeError("Optimizer (optim) did not achieve convergence (convergence = %d)." % opt["convergence"])
    par_hat = opt["par"]
    tau2_transf = par_hat[p]
    delta_transf = par_hat[p + 1:p + 1 + deltas]

    fit = llfun(par_hat, ctx, True, True, tau2_arg, beta_arg, delta_arg, dofit=True)
    ll, beta, tau2, delta_hat = fit["ll"], fit["beta"], fit["tau2"], fit["delta"]
    if (delta_min_check and np.any(np.isnan(delta_arg) & (delta_hat <= delta_min + _EPS ** 0.25))) or \
            (delta_max_check and np.any(np.isnan(delta_arg) & (delta_hat >= delta_max - 100 * _EPS ** 0.25))):
        warnings.warn("One or more 'delta' estimates are (almost) equal to their lower or upper bound.\n"
                      "Treat results with caution (or consider adjusting 'delta.min' and/or 'delta.max').")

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
            H = numderiv_hessian(fh, xh, d=hessCtrl.get("d", 0.1), eps=hessCtrl.get("eps", 1e-4),
                                 r=hessCtrl.get("r", 6), v=hessCtrl.get("v", 2))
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
                warnings.warn("Error when trying to invert the Hessian.")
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
            warnings.warn("Error when trying to compute the Hessian.")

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
        ci_lb_tau2 = math.exp(tau2_transf - crit * se_tau2)
        ci_ub_tau2 = math.exp(tau2_transf + crit * se_tau2)
        se_tau2 = se_tau2 * math.exp(tau2_transf)
    else:
        ci_lb_tau2 = tau2 - crit * se_tau2
        ci_ub_tau2 = tau2 + crit * se_tau2
    if not np.isnan(ci_lb_tau2) and ci_lb_tau2 < 0:
        ci_lb_tau2 = 0.0

    # ---- LRT for tau^2 = 0 ----
    LRT_tau2 = LRTp_tau2 = np.nan
    if (not x.tau2_fix) and (not fe) and not ddd.get("skiphet"):
        # W4 (R quirk, reproduced): R has already put back the unscaled X (X <- Xsave) at this point, so the
        # tau^2 = 0 fit uses the original moderators with starting values on the rescaled-X scale.
        ctx0 = dict(ctx, X=np.asarray(X, float))
        try:
            opt0 = optim_bfgs(lambda par: llfun(par, ctx0, True, False, 0.0, beta_arg, delta_arg),
                              np.r_[beta_init, tau2_init, delta_init_t], **optkw)
            if True:      # W4: R does not check opt.res$convergence here (only try-errors)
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
    res.beta = res.b = beta
    res.se, res.zval, res.pval, res.ci_lb, res.ci_ub, res.vb = se, zval, pval_b, ci_lb, ci_ub, vb
    res.betaspec = betaspec
    res.tau2 = res.tau2_f = tau2
    res.se_tau2, res.ci_lb_tau2, res.ci_ub_tau2 = se_tau2, ci_lb_tau2, ci_ub_tau2
    res.dfs = res.ddf = None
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
    res.pgrp, res.ptable = pgrp, ptable
    res.k0, res.k1 = int(np.sum(~subset_v)), int(np.sum(subset_v))
    res.alternative, res.pval_min, res.prec, res.precspec, res.precis = alternative, pval_min, prec, precspec, precis
    res.delta_lb, res.delta_ub, res.delta_min, res.delta_max, res.tau2_max = delta_lb, delta_ub, delta_min, delta_max, tau2_max
    res.control = control
    res.opt = opt
    res.method = x.method
    return res
