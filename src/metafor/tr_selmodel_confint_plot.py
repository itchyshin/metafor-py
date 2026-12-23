# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of confint.rma.uni.selmodel() and plot.rma.uni.selmodel() from the R package 'metafor' 5.3-4
# (confint.rma.uni.selmodel.r, plot.rma.uni.selmodel.r, and .profile.rma.uni.selmodel(confint=TRUE) of
# misc.func.hidden.profile.r).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence
# (GPL-2.0-or-later).
"""confint() and plot() for selection models (rma.uni.selmodel objects from :func:`selmodel`).

``confint_selmodel``: profile-likelihood CIs for tau^2 and each estimated delta (R's uniroot search between the
estimate and the search-interval ends, each evaluation refitting the selection model with that component
fixed), plus Wald-type CIs for the fixed effects (``fixed=True``).

``plot_selmodel``: the estimated selection function over a grid of p-values, optionally with Wald-type or
bootstrap CIs.  Returns a PlotData with R's data frame columns ``xs``, ``ys``, ``ys.lb``, ``ys.ub`` plus the
recorded graphics trace.  Bootstrap CIs draw from a translation of R's generator (``seed`` is R's
``set.seed(seed)``), so the same seed gives R's draws and R's interval.
"""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from ._rhelp import quantile7 as _q7
from scipy import stats

from ._optim import uniroot
from ._selmodel import RmaUniSelmodel, selmodel, _r_qnorm4
from .plot_common import finish
from .plot_trace import Trace, coladj, rseq
from .bias_tests import uniroot_ext

__all__ = ["confint_selmodel", "plot_selmodel"]

_FE = ("FE", "EE", "CE")
_EPS = np.finfo(float).eps


class SelmodelCIError(ValueError):
    """R stop() inside confint.rma.uni.selmodel / plot.rma.uni.selmodel."""


def _cmpnum(v):
    """float(v); a non-numeric string compares greater than any count in R, so it becomes +Inf (-> 'No such component')."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("inf")


def _level_ci(level, stopon100=False):
    """metafor:::.level(level, stopon100=)."""
    if np.ndim(level) != 0:
        raise SelmodelCIError("Argument 'level' must specify a single value.")
    if level > 100 or level < 0:
        raise SelmodelCIError("Argument 'level' must be between 0 and 100.")
    if stopon100 and level == 100:
        raise SelmodelCIError("Argument 'level' cannot be equal to 100.")
    if level == 0:
        return 1.0
    if level >= 1:
        return (100 - level) / 100
    if level > 0.5:
        return 1 - level
    return float(level)


def _profile_ci(val, x, comp, pos, objective):
    """metafor:::.profile.rma.uni.selmodel(val, obj=x, comp, delta.pos, confint=TRUE, objective).

    Refits the selection model with tau2 (comp="tau2") or delta[pos] (0-based) fixed at ``val`` and returns
    -2 * (logLik(refit) - logLik(x)) - objective.  A failed refit raises (R: stop())."""
    fe = x.method in _FE
    tau2_arg = float(x.tau2) if (fe or x.tau2_fix) else np.nan
    delta_arg = np.where(np.asarray(x.delta_fix, bool), np.asarray(x.delta, float), np.nan)
    if comp == "tau2":
        tau2_arg = val
    else:
        delta_arg[pos] = val
    kw = dict(alternative=x.alternative, prec=x.prec, scaleprec=getattr(x, "scaleprec", None), tau2=tau2_arg,
              delta=delta_arg, steps=(x.steps if x.stepsspec else None), decreasing=x.decreasing, verbose=False,
              control=x.control, skiphes=True, skiphet=True)
    for nm in ("defmap", "mapfun", "mapinvfun"):
        if getattr(x, nm, None) is not None:
            kw[nm] = getattr(x, nm)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = selmodel(x, x.type, **kw)
    return float(-2 * (float(r.ll) - float(x.ll)) - objective)


def confint_selmodel(x, parm=None, level=None, fixed=False, tau2=None, delta=None, digits=None, transf=None,
                     targs=None, verbose=False, control=None, **ddd):
    """R: confint.rma.uni.selmodel().  ``ddd`` takes R's undocumented ``xlim`` and ``extint``.

    Returns a ListRma of type "confint.rma" (``random`` / ``fixed`` matrices with ``*_rows``/``*_cols``,
    ``lb_sign``/``ub_sign``), or of type "list.confint.rma" (``parts``) when several components are profiled."""
    from .uni_methods import ListRma, _apply_tf, _digits_of, _psort
    from . import transf as _tf
    if not isinstance(x, RmaUniSelmodel):
        raise TypeError("Argument 'object' must be an object of class \"rma.uni.selmodel\".")
    if parm is not None:
        warnings.warn("Argument 'parm' (currently) ignored.", MetaforWarning)
    if x.betaspec:
        raise SelmodelCIError("Cannot obtain confidence intervals when one or more beta values were fixed.")
    if x.decreasing or x.type == "stepcon":
        raise SelmodelCIError("Method not currently implemented for this type of model.")
    level_in = x.level if level is None else level
    digits_v = _digits_of(x, digits)
    if transf is None:
        transf = False
    int_funs = [getattr(_tf, "transf_%s_%s" % (a, b), None)
                for b in ("int", "mode") for a in ("exp", "ilogit", "iprobit", "ztor", "iarcsin", "iahw", "iabt",
                                                    "dtocles")]
    if targs is None and callable(transf) and any(transf is f for f in int_funs if f is not None):
        targs = {"tau2": x.tau2}
    control = dict(control or {})
    unknown = set(ddd) - {"time", "xlim", "extint", "code1", "code2"}
    for nm in sorted(unknown):
        warnings.warn("Extra argument ('%s') disregarded." % nm, MetaforWarning)
    extint = bool(ddd.get("extint", False))
    level = _level_ci(level_in, stopon100=extint)
    if ddd.get("xlim") is not None:
        xl = np.atleast_1d(ddd["xlim"])
        if len(xl) != 2:
            raise SelmodelCIError("Argument 'xlim' should be a vector of length 2.")
        control["vc.min"], control["vc.max"] = float(xl[0]), float(xl[1])
    random = tau2 is not None or delta is not None
    fe = x.method in _FE
    dfix = np.asarray(x.delta_fix, bool)

    from ._rhelp import check_flag, IF_FLAG, NOT_FLAG, IF_K, NOT_NA
    check_flag(fixed, *NOT_FLAG, **NOT_NA)                 # R: !fixed && !random
    if not fixed and not random:
        comps = (0 if (fe or x.tau2_fix) else 1) + int(np.sum(~dfix))
        if comps == 0:
            raise SelmodelCIError("No components for which a CI can be obtained.")
        check_flag(verbose, *IF_FLAG, **IF_K)             # R: if (verbose) of the first component
        sub = {k: v for k, v in ddd.items() if k != "time"}
        parts = []
        if not (fe or x.tau2_fix):
            parts.append(confint_selmodel(x, level=level_in, tau2=1, digits=digits, transf=transf, targs=targs,
                                          verbose=verbose, control=control, parm=parm, **sub))
        for pos in range(x.deltas):
            if not dfix[pos]:
                parts.append(confint_selmodel(x, level=level_in, delta=pos + 1, digits=digits, transf=transf,
                                              targs=targs, verbose=verbose, control=control, parm=parm, **sub))
        if len(parts) == 1:
            return parts[0]
        out = ListRma(parts=parts, digits=digits_v, type="list.confint.rma")
        for i, r in enumerate(parts):
            setattr(out, str(i + 1), r)
        return out

    res_random = random_rows = None
    ci_null, lb_sign, ub_sign = False, "", ""
    if random:
        if tau2 is not None and delta is not None:
            raise SelmodelCIError("Must specify only one of the 'tau2' or 'delta' arguments.")
        if tau2 is not None and (fe or x.tau2_fix):
            raise SelmodelCIError("Model does not contain an (estimated) 'tau2' component.")
        if delta is not None and dfix.all():
            raise SelmodelCIError("Model does not contain any estimated 'delta' components.")
        if tau2 is not None and np.size(tau2) > 1:
            raise SelmodelCIError("Can only specify one 'tau2' component.")
        if delta is not None and np.size(delta) > 1:
            raise SelmodelCIError("Can only specify one 'delta' component.")
        if tau2 is not None and isinstance(tau2, (bool, np.bool_)) and tau2:
            tau2 = 1
        if delta is not None and isinstance(delta, (bool, np.bool_)):
            raise SelmodelCIError("Must specify a number for the 'delta' component.")
        if tau2 is not None and (_cmpnum(tau2) > 1 or _cmpnum(tau2) <= 0):
            raise SelmodelCIError("No such 'tau2' component in the model.")
        if delta is not None and (_cmpnum(delta) > x.deltas or _cmpnum(delta) <= 0):
            raise SelmodelCIError("No such 'delta' component in the model.")
        if tau2 is not None and x.tau2_fix:
            raise SelmodelCIError("Specified 'tau2' component was fixed.")
        if delta is not None and dfix[int(delta) - 1]:
            raise SelmodelCIError("Specified 'delta' component was fixed.")
        pos = None
        if tau2 is not None:
            vc, comp = float(x.tau2), "tau2"
        else:
            pos = int(delta) - 1
            vc, comp = float(np.asarray(x.delta, float)[pos]), "delta"
        con = {"tol": _EPS ** 0.25, "maxiter": 1000, "verbose": False, "eptries": 10}
        if comp == "tau2":
            con["vc.min"] = 0.0
            con["vc.max"] = min(max(10.0 if vc <= _EPS ** 0.5 else max(10.0, vc * 100), con["vc.min"]),
                                float(x.tau2_max))
        else:
            con["vc.min"] = max(0.0, float(x.delta_min[pos]))
            con["vc.max"] = min(max(10.0 if vc <= _EPS ** 0.5 else max(10.0, vc * 10), con["vc.min"]),
                                float(x.delta_max[pos]))
        names = list(con)
        for k_, v_ in control.items():     # R: pmatch(names(control), names(con))
            hit = [n for n in names if n == k_] or [n for n in names if n.startswith(k_)]
            if len(hit) == 1:
                con[hit[0]] = v_
        check_flag(verbose, *IF_FLAG, **IF_K)             # R: if (verbose) con$verbose <- verbose
        if verbose:
            con["verbose"] = verbose
        vc_lb = vc_ub = np.nan
        lb_conv = ub_conv = False
        if con["vc.min"] > vc:
            raise SelmodelCIError("Lower bound of interval to be searched must be <= estimated value of component.")
        if con["vc.max"] < vc:
            raise SelmodelCIError("Upper bound of interval to be searched must be >= estimated value of component.")
        objective = float(stats.chi2.ppf(1 - level, df=1))

        def f(v):
            return _profile_ci(v, x, comp, pos, objective)

        def root(lo, hi, ext):
            if extint:
                return uniroot_ext(f, lo, hi, extend_int=ext, tol=con["tol"], maxiter=con["maxiter"])
            return uniroot(f, interval=(lo, hi), tol=con["tol"], maxiter=con["maxiter"], check_conv=True)["root"]

        epdiff = abs(con["vc.min"] - vc) / con["eptries"]
        for _ in range(int(con["eptries"])):
            try:
                r = f(con["vc.min"])
            except Exception:  # noqa: BLE001  (R: try-error)
                r = np.nan
            if not np.isnan(r):
                if not extint and r < 0:
                    vc_lb, lb_conv = con["vc.min"], True
                    if con["vc.min"] > 0:
                        lb_sign = "<"
                else:
                    try:
                        vc_lb, lb_conv = root(con["vc.min"], vc, "downX"), True
                    except Exception:  # noqa: BLE001
                        pass
                break
            con["vc.min"] += epdiff
        epdiff = abs(con["vc.max"] - vc) / con["eptries"]
        for _ in range(int(con["eptries"])):
            try:
                r = f(con["vc.max"])
            except Exception:  # noqa: BLE001
                r = np.nan
            if not np.isnan(r):
                if not extint and r < 0:
                    vc_ub, ub_conv, ub_sign = con["vc.max"], True, ">"
                else:
                    try:
                        vc_ub, ub_conv = root(vc, con["vc.max"], "upX"), True
                    except Exception:  # noqa: BLE001
                        pass
                break
            con["vc.max"] -= epdiff
        if not lb_conv:
            warnings.warn("Cannot obtain lower bound of profile likelihood CI due to convergence problems.", MetaforWarning)
        if not ub_conv:
            warnings.warn("Cannot obtain upper bound of profile likelihood CI due to convergence problems.", MetaforWarning)
        vcs = np.array([vc, vc_lb, vc_ub], float)
        if comp == "tau2":
            with np.errstate(invalid="ignore"):
                vcsqrt = np.sqrt(np.where(vcs >= 0, vcs, np.nan))
            res_random = np.vstack([vcs, vcsqrt])
            random_rows = ["tau^2", "tau"]
        else:
            res_random = vcs[None, :]
            random_rows = ["delta" if x.deltas == 1 else "delta.%d" % (pos + 1)]

    res = {}
    if fixed:
        if x.test in ("knha", "adhoc", "t"):
            crit = _qt_exact(level / 2, x.ddf, lower_tail=False)
        else:
            crit = _r_qnorm4(level / 2, 0.0, 1.0, lower=False)   # R: qnorm(level/2, lower.tail=FALSE), bit for bit
        beta = np.asarray(x.beta, float).ravel()
        se = np.asarray(x.se, float).ravel()
        ci_lb, ci_ub = beta - crit * se, beta + crit * se
        if callable(transf):
            beta, ci_lb, ci_ub = _apply_tf(transf, targs, [beta, ci_lb, ci_ub])
        ci_lb, ci_ub = _psort(ci_lb, ci_ub)
        res["fixed"] = np.column_stack([beta, ci_lb, ci_ub])
        res["fixed_rows"] = list(x.X_names)
        res["fixed_cols"] = ["estimate", "ci.lb", "ci.ub"]
    if random:
        res["random"] = res_random
        res["random_rows"] = random_rows
        res["random_cols"] = ["estimate", "ci.lb", "ci.ub"]
    res["digits"] = digits_v
    if random:
        res["ci_null"], res["lb_sign"], res["ub_sign"] = ci_null, lb_sign, ub_sign
    return ListRma(**res, type="confint.rma")


# ---------------------------------------------------------------------------
# plot.rma.uni.selmodel
# ---------------------------------------------------------------------------

def _wi(type_, ps, delta, preci, steps):
    """The selection function x$wi.fun of selmodel.rma.uni (vectorised over the p-values ``ps``)."""
    x = np.asarray(ps, float)
    d = np.atleast_1d(np.asarray(delta, float))
    s = np.atleast_1d(np.asarray(steps, float))
    e = np.exp
    with np.errstate(all="ignore"):
        if type_ == "beta":
            c = np.minimum(np.maximum(s[0], x), s[1])
            return c ** (d[0] - 1) * (1 - c) ** (d[1] - 1)
        if type_ in ("stepfun", "stepcon"):
            idx = np.searchsorted(s, x, side="left")      # R: which(p <= steps)[1]
            out = np.full(len(x), np.nan)
            ok = idx < len(s)
            out[ok] = d[idx[ok]]
            return out / preci
        lo = x <= s[0]
        if type_ == "halfnorm":
            v = e(-d[0] * preci * x ** 2) / e(-d[0] * preci * s[0] ** 2)
        elif type_ == "negexp":
            v = e(-d[0] * preci * x) / e(-d[0] * preci * s[0])
        elif type_ == "logistic":
            v = (2 * e(-d[0] * preci * x) / (1 + e(-d[0] * preci * x))) / \
                (2 * e(-d[0] * preci * s[0]) / (1 + e(-d[0] * preci * s[0])))
        elif type_ == "power":
            v = (1 - x) ** (preci * d[0]) / (1 - s[0]) ** (preci * d[0])
        elif type_ == "halfnorm1":
            v = e(-d[0] * preci * ((x - s[0]) / (1 - s[0])) ** 2)
        elif type_ == "negexp1":
            v = e(-d[0] * preci * ((x - s[0]) / (1 - s[0])))
        elif type_ == "logistic1":
            u = e(-d[0] * preci * ((x - s[0]) / (1 - s[0])))
            v = 2 * u / (1 + u)
        elif type_ == "power1":
            v = (1 - ((x - s[0]) / (1 - s[0]))) ** (preci * d[0])
        elif type_ == "negexppow":
            v = e(-d[0] * preci * x ** (1 / d[1])) / e(-d[0] * preci * s[0] ** (1 / d[1]))
        elif type_ == "halfnorm2":
            v = (d[0] + e(-d[1] * preci * x ** 2) / e(-d[1] * preci * s[0] ** 2)) / (1 + d[0])
        elif type_ == "negexp2":
            v = (d[0] + e(-d[1] * preci * x) / e(-d[1] * preci * s[0])) / (1 + d[0])
        elif type_ == "logistic2":
            v = (d[0] + (2 * e(-d[1] * preci * x) / (1 + e(-d[1] * preci * x)))
                 / (2 * e(-d[1] * preci * s[0]) / (1 + e(-d[1] * preci * s[0])))) / (1 + d[0])
        elif type_ == "power2":
            v = (d[0] + (1 - x) ** (preci * d[1]) / (1 - s[0]) ** (preci * d[1])) / (1 + d[0])
        else:
            raise SelmodelCIError("Cannot draw the selection function for this type of selection model.")
        return np.where(lo, 1.0, v)


def _mvrnorm(reps, mu, sigma):
    """metafor:::.mvrnorm(n, mu, Sigma) with R's own normal draws (rnorm(p * n), filled by row as in R)."""
    from .qqnorm_plot import r_rnorm
    p = sigma.shape[0]
    ev, evec = np.linalg.eigh(sigma)
    ev, evec = ev[::-1], evec[:, ::-1]                         # R's eigen(): decreasing order
    z = r_rnorm(p * reps).reshape(reps, p)
    return z @ (evec @ (evec.T * np.sqrt(np.maximum(ev, 0))[:, None])).T + np.asarray(mu, float)


def _boot_ci(x, dsim, ps, prec):
    """The bootstrap CI of plot.rma.uni.selmodel given the (already bounded) draws ``dsim`` (reps x deltas)."""
    probs = [x.level / 2, 1 - x.level / 2]
    ys_ci = np.empty((len(ps), 2))
    for i, p in enumerate(ps):
        ysim = np.array([_wi(x.type, [p], d, prec, x.steps)[0] for d in dsim])
        if np.any(np.isnan(ysim)):
            raise ValueError("missing values and NaN's not allowed if 'na.rm' is FALSE")
        ys_ci[i] = _q7(ysim, probs)                   # R quantile(type = 7)
    return ys_ci[:, 0], ys_ci[:, 1]


def _approx_constant(x, y, n):
    """R: approx(x, y, n = n, method = "constant", f = 1) (x sorted and unique; NA pairs dropped)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = ~(np.isnan(x) | np.isnan(y))
    x, y = x[ok], y[ok]
    if len(x) == 0:
        raise ValueError("need at least two non-NA values to interpolate")
    xout = rseq(x[0], x[-1], n)
    i = np.clip(np.searchsorted(x, xout, side="right") - 1, 0, len(x) - 1)
    j = np.minimum(i + 1, len(x) - 1)
    yout = np.where(xout == x[i], y[i], y[j])                 # f = 1: right-continuous step (y[j])
    return xout, yout


def plot_selmodel(x, xlim=None, ylim=None, n=1000, prec="max", scale=False, ci=False, reps=1000, shade=True,
                  rug=True, add=False, lty=("solid", "dotted"), lwd=(2, 1), draw=True, ax=None, seed=None,
                  _dsim=None, **kw):
    """R: plot.rma.uni.selmodel().  Returns a PlotData with ``xs``, ``ys``, ``ys.lb``, ``ys.ub``, the trace.

    ``seed`` is R's ``set.seed(seed)`` for the bootstrap CI (``ci=True`` or ``ci="boot"``): the draws come from a
    translation of R's generator, so the same seed gives R's interval; without ``seed`` the current stream of
    the generator continues, as in R.  ``_dsim`` (testing) supplies the bootstrap draws directly.  Extra keyword
    arguments are passed to the plotting primitives as in R."""
    if not isinstance(x, RmaUniSelmodel):
        raise TypeError("Argument 'x' must be an object of class \"rma.uni.selmodel\".")
    if x.type in ("trunc", "truncest"):
        raise SelmodelCIError("Cannot draw the selection function for this type of selection model.")
    if isinstance(shade, (bool, np.bool_)):
        shadecol = coladj(-0.1)
    if isinstance(shade, str):
        shadecol, shade = shade, True
    if isinstance(ci, (bool, np.bool_)):
        citype = "boot"
    if isinstance(ci, str):
        citype, ci = ci.lower(), True
    if citype not in ("boot", "wald"):
        raise SelmodelCIError("Unknown confidence interval type specified.")
    if xlim is None:
        xlim = [x.pval_min, 1 - x.pval_min]
    xlim = np.atleast_1d(np.asarray(xlim, float))
    if len(xlim) != 2:
        raise SelmodelCIError("Argument 'xlim' should be a vector of length 2.")
    xlim = np.sort(xlim)
    if xlim[0] < 0 or xlim[1] > 1:
        raise SelmodelCIError("Values for 'xlim' should be between 0 and 1.")
    if np.ndim(prec) != 0:
        raise SelmodelCIError("Argument 'prec' should be of length 1.")
    if isinstance(prec, str):
        if prec not in ("min", "max", "mean", "median"):
            raise SelmodelCIError("Unknown options specified for the 'prec' argument.")
        prec = float(x.precis[prec])
    elif not x.precspec:
        prec = 1.0
    delta = np.asarray(x.delta, float)
    steps = np.atleast_1d(np.asarray(x.steps, float))
    ps = rseq(xlim[0], xlim[1], n)
    if x.type in ("stepfun", "stepcon"):
        ps = np.unique(np.r_[ps, steps])
        ps = ps[ps >= xlim[0]]
        ps = ps[ps <= xlim[1]]
        plot_type = "S"
    else:
        plot_type = "l"
    ys = _wi(x.type, ps, delta, prec, steps)
    vd = np.asarray(x.vd, float)
    if ci and citype == "boot" and np.all(np.isnan(vd)):
        ci = False
    if ci and citype == "wald" and np.all(np.isnan(x.ci_lb_delta)) and np.all(np.isnan(x.ci_ub_delta)):
        ci = False
    dfix = np.asarray(x.delta_fix, bool)
    if ci and citype == "wald" and x.type not in ("stepfun", "stepcon") and np.sum(~dfix) >= 2:
        raise SelmodelCIError("Cannot compute Wald-type confidence intervals for this selection model.")
    if ci:
        if citype == "boot":
            if _dsim is None:
                if seed is not None:
                    from . import r_rng
                    r_rng.set_seed(seed)
                vd = vd.copy()
                na = np.isnan(np.diag(vd))
                vd[na, :] = 0
                vd[:, na] = 0
                dsim = _mvrnorm(int(reps), delta, vd)
                for j in range(dsim.shape[1]):
                    dsim[:, j] = np.where(dsim[:, j] < x.delta_min[j], x.delta_min[j], dsim[:, j])
                    dsim[:, j] = np.where(dsim[:, j] > x.delta_max[j], x.delta_max[j], dsim[:, j])
            else:
                dsim = np.asarray(_dsim, float)
            ys_lb, ys_ub = _boot_ci(x, dsim, ps, prec)
        else:
            lbd = np.array(x.ci_lb_delta, float)
            ubd = np.array(x.ci_ub_delta, float)
            if x.type in ("stepfun", "stepcon"):
                lbd[dfix] = delta[dfix]
                ubd[dfix] = delta[dfix]
            ys_lb = _wi(x.type, ps, lbd, prec, steps)
            ys_ub = _wi(x.type, ps, ubd, prec, steps)
    else:
        ys_lb = np.full(len(ps), np.nan)
        ys_ub = np.full(len(ps), np.nan)
    ys = np.asarray(ys, float).copy()
    if scale:
        ys[np.isinf(ys)] = np.nan
        rng_ys = np.nanmax(ys) - np.nanmin(ys)
        min_ys = np.nanmin(ys)
        if rng_ys > _EPS ** 0.5:
            ys = (ys - min_ys) / rng_ys
            ys_lb = (ys_lb - min_ys) / rng_ys
            ys_ub = (ys_ub - min_ys) / rng_ys
    with np.errstate(invalid="ignore"):
        ys[ys < 0] = 0
        ys_lb = np.where(ys_lb < 0, 0.0, ys_lb)
        ys_ub = np.where(ys_ub < 0, 0.0, ys_ub)
    if ylim is None:
        if x.type in ("halfnorm", "negexp", "logistic", "power", "negexppow", "halfnorm2", "negexp2", "logistic2",
                      "power2"):
            ylim = [0.0, 1.0]
        elif ci:
            fy = ys[np.isfinite(ys)]
            ylim = [float(np.min(np.r_[ys_lb[np.isfinite(ys_lb)], fy])),
                    float(np.max(np.r_[ys_ub[np.isfinite(ys_ub)], fy]))]
        else:
            fy = ys[np.isfinite(ys)]
            ylim = [float(np.min(fy)), float(np.max(fy))]
    else:
        ylim = np.atleast_1d(np.asarray(ylim, float))
        if len(ylim) != 2:
            raise SelmodelCIError("Argument 'ylim' should be a vector of length 2.")
        ylim = [float(v) for v in np.sort(ylim)]
    lty, lwd = list(lty), list(lwd)
    tr = Trace()
    if not add:
        tr.plot(ps, ys, ylim=ylim, type="n", lwd=lwd, xlab="p-value", ylab="Relative Likelihood of Selection", **kw)
    if ci:
        if shade:
            pl, yl = _approx_constant(ps, ys_lb, 10000)
            pu, yu = _approx_constant(ps, ys_ub, 10000)
            tr.polygon(np.r_[pl, pu[::-1]], np.r_[yl, yu[::-1]], col=shadecol, border=np.nan)
        tr.lines(ps, ys_lb, type=plot_type, lty=lty[1], lwd=lwd[1], **kw)
        tr.lines(ps, ys_ub, type=plot_type, lty=lty[1], lwd=lwd[1], **kw)
    if rug and not add:
        tr.rug(np.asarray(x.pvals, float), quiet=True)
    tr.lines(ps, ys, type=plot_type, lty=lty[0], lwd=lwd[0], **kw)
    return finish(tr, {"xs": ps, "ys": ys, "ys.lb": ys_lb, "ys.ub": ys_ub}, draw, ax)
