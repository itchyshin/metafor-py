# SPDX-License-Identifier: GPL-2.0-or-later
"""confint.rma.mv (metafor 5.3-4, R/confint.rma.mv.r and .profile.rma.mv in R/misc.func.hidden.profile.r).

Faithful translation of Wolfgang Viechtbauer's metafor code (GPL-2.0-or-later): profile-likelihood confidence
intervals for the variance/correlation components (sigma2, tau2, rho, gamma2, phi) of an rma.mv model, found by
uniroot() on -2 * (ll(component fixed at val) - ll(model)) - qchisq(1 - level, 1), plus Wald CIs for the fixed
effects.  Exported name (to be added by the integrator): ``confint_rma_mv``.
"""
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._nmath_gamma import qgamma
from ._rhelp import qt_exact as _qt_exact
from scipy import stats

from ._optim import uniroot

_COMPS = ("sigma2", "tau2", "rho", "gamma2", "phi")
_SPAT = ("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH")
_SPAT_PHY = _SPAT + ("PHYPL", "PHYPD")
_EPS = np.finfo(float).eps


class ConfintMvError(ValueError):
    pass


def _fix(x, nm):
    v = (getattr(x, "vc_fix", None) or {}).get(nm)
    return None if v is None else np.atleast_1d(np.asarray(v, dtype=bool))


def _vals(x, nm):
    return np.atleast_1d(np.asarray(getattr(x, nm), dtype=float))


def _refit(x, args):
    """R: rma.mv(yi, V, W, mods=X, random, struct, intercept=FALSE, data=mf.r, method, test, dfs, level, R, Rscale,
    sigma2/tau2/rho/gamma2/phi = args, sparse, dist, control, outlist="minimal") inside .profile.rma.mv."""
    from .rma_mv import rma_mv
    from .influence_diagnostics import _mv_data   # R: data=mf.r (the model frames after subsetting and NA removal)
    kw = dict(yi=x.yi, V=x.V, W=getattr(x, "W", None), mods=x.X, random=x.random, struct=x.struct, intercept=False,
              data=_mv_data(x), method=x.method, test=x.test, dfs=x.dfs, level=x.level, R=getattr(x, "R", None),
              Rscale=getattr(x, "Rscale", "cor"), sparse=getattr(x, "sparse", False), dist=getattr(x, "dist", None))
    ctl = getattr(x, "control", None)
    if ctl:
        kw["control"] = ctl
    if getattr(x, "withR", False):
        # R: R=obj$R, Rscale=obj$Rscale (the known correlation matrices by name, rows in the order of the levels)
        from .bias_tests import _mv_refit_kwargs
        rk = _mv_refit_kwargs(x)
        kw.update(R=rk["R"], Rscale=rk["Rscale"])
    kw.update(args)
    from ._mv_optim import strict_refit   # R: a refit that nlminb does not bring to convergence is an error
    return strict_refit(x, lambda: rma_mv(**kw))


def _profile_mv(val, x, comp, pos, objective, verbose=False):
    """R: .profile.rma.mv(val, obj, comp, ..., confint=TRUE, objective): LRT - objective; errors propagate."""
    args = {}
    for nm in _COMPS:
        fx = _fix(x, nm)
        if fx is None:  # R: ifelse(NA, ., NA) -> NA, i.e. the argument is not used
            continue
        v_ = _vals(x, nm)
        # R: ifelse(vc.fix, value, NA); an empty stored vector (rho or phi of a 1 x 1 GEN matrix) gives NA
        a = np.where(fx, v_, np.nan) if v_.size else np.full(fx.shape, np.nan)
        if nm == comp:
            a[pos - 1] = val
        args[nm] = a
    try:
        res = _refit(x, args)
    except Exception:
        if verbose:
            print("val = %s  LRT - objective = NA" % val)
        raise
    sav = float(-2 * (res.logLik() - x.logLik()) - objective)
    if verbose:
        print("val = %s  LRT - objective = %s" % (val, sav))
    return sav


def _uniroot_r(f, lower, upper, tol, maxiter, extint):
    if extint is None:
        return uniroot(f, interval=(lower, upper), tol=tol, maxiter=maxiter, check_conv=True)["root"]
    from .bias_tests import uniroot_ext
    return uniroot_ext(f, lower, upper, extend_int=extint, tol=tol, maxiter=maxiter)


def _level_mv(level, stopon100):
    from .rma_uni import _level
    if stopon100 and np.ndim(level) == 0 and level == 100:
        raise ConfintMvError("Cannot set 'level' to 100.")  # R: .level(level, stopon100=TRUE)
    try:
        return _level(level)
    except ValueError as e:
        if isinstance(e, ConfintMvError):
            raise
        raise ConfintMvError(str(e)) from None


def _psort(a, b):
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    nan = np.isnan(a) | np.isnan(b)
    return np.where(nan, a, lo), np.where(nan, b, hi)


def confint_rma_mv(object, parm=None, level=None, fixed=False, sigma2=None, tau2=None, rho=None, gamma2=None,
                   phi=None, digits=None, transf=None, targs=None, verbose=False, control=None, **ddd):
    """R: confint(object, parm, level, fixed=FALSE, sigma2, tau2, rho, gamma2, phi, digits, transf, targs,
    verbose=FALSE, control, ...) for rma.mv objects.  Extra ``...`` arguments: time, xlim, extint.

    With no component named (and fixed=False) the CIs for all estimated components are returned, in R's order
    (sigma2, tau2, rho, gamma2, phi), as a 'list.confint.rma' (``parts``) or as the single result if there is one.
    """
    from .rma_mv import RmaMv
    from .uni_methods import ListRma, _digits_of
    if not isinstance(object, RmaMv):
        raise TypeError("Argument 'object' must be an object of class \"rma.mv\".")
    if parm is not None:
        warnings.warn("Argument 'parm' (currently) ignored.", MetaforWarning)
    x = object
    if level is None:
        level = x.level
    digits_arg = digits
    digits = _digits_of(x, digits)
    if not callable(transf):
        transf = None
    control = dict(control or {})
    bad = [k for k in ddd if k not in ("time", "xlim", "extint", "code1", "code2")]
    if bad:
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(bad) > 1 else " ", ", ".join("'%s'" % b for b in bad)), MetaforWarning)
    extint = bool(ddd.get("extint", False))
    level_arg = level   # R evaluates the call again for each component, with the level as given
    level = _level_mv(level, stopon100=extint)
    if ddd.get("xlim") is not None:
        xlim = np.atleast_1d(ddd["xlim"])
        if len(xlim) != 2:
            raise ConfintMvError("Argument 'xlim' should be a vector of length 2.")
        control["vc.min"], control["vc.max"] = float(xlim[0]), float(xlim[1])
    given = {nm: v for nm, v in zip(_COMPS, (sigma2, tau2, rho, gamma2, phi)) if v is not None}
    random = len(given) > 0
    fix = {nm: _fix(x, nm) for nm in _COMPS}

    def nfree(nm):
        return 0 if fix[nm] is None else int(np.sum(~fix[nm]))

    from ._rhelp import check_flag, IF_FLAG, NOT_FLAG, IF_K, NOT_NA
    check_flag(fixed, *NOT_FLAG, **NOT_NA)                 # R: !fixed && !random
    if not fixed and not random:
        comps = (nfree("sigma2") if x.withS else 0) + (nfree("tau2") + nfree("rho") if x.withG else 0) + \
                (nfree("gamma2") + nfree("phi") if x.withH else 0)
        if comps == 0:
            raise ConfintMvError("No components for which a CI can be obtained.")
        res_all = []
        order = (("sigma2", x.withS), ("tau2", x.withG), ("rho", x.withG), ("gamma2", x.withH), ("phi", x.withH))
        for nm, on in order:
            if not on or fix[nm] is None:
                continue
            for pos in np.nonzero(~fix[nm])[0] + 1:
                check_flag(verbose, *IF_FLAG, **IF_K)     # R: if (verbose)
                if verbose:
                    print("\nObtaining CI for %s = %d " % (nm, pos))
                kw = {k: v for k, v in ddd.items() if k != "time"}
                res_all.append(confint_rma_mv(x, level=level_arg, fixed=False, digits=digits_arg, transf=transf,
                                              targs=targs, verbose=verbose, control=control, parm=parm, **{nm: int(pos)}, **kw))
        if len(res_all) == 1:
            return res_all[0]
        out = ListRma(parts=res_all, digits=digits, type="list.confint.rma")
        return out

    res_random = random_rows = None
    ci_null, lb_sign, ub_sign = False, "", ""
    if random:
        if len(given) > 1:
            raise ConfintMvError("Must specify only one of the arguments 'sigma2', 'tau2', 'rho', 'gamma2', or 'phi'.")
        comp, val = next(iter(given.items()))
        f_ = fix[comp]
        if f_ is None or np.all(f_):
            raise ConfintMvError("Model does not contain any (estimated) '%s' components." % comp)
        if np.ndim(val) > 0 and len(np.atleast_1d(val)) > 1:
            raise ConfintMvError("Can only specify one '%s' component." % comp)
        if isinstance(val, (bool, np.bool_)) or (np.ndim(val) > 0 and np.asarray(val).dtype == bool):
            raise ConfintMvError("Must specify a number for the '%s' component." % comp)
        try:
            pos = float(np.atleast_1d(val)[0])
        except (TypeError, ValueError):   # R: a character index compares greater than the number of components
            raise ConfintMvError("No such '%s' component in the model." % comp) from None
        if pos > len(f_) or pos <= 0:
            raise ConfintMvError("No such '%s' component in the model." % comp)
        pos = int(pos)  # R indexes with as.integer truncation
        if f_[pos - 1]:
            raise ConfintMvError("Specified '%s' component was fixed." % comp)
        v_ = _vals(x, comp)
        vc = float(v_[pos - 1]) if pos <= v_.size else np.nan   # R: x$rho[1] of an empty vector is NA
        struct = list(x.struct) if isinstance(x.struct, (list, tuple)) else [x.struct, x.struct]

        con = {"tol": _EPS ** 0.25, "maxiter": 1000, "verbose": False, "eptries": 10}
        if comp in ("sigma2", "tau2", "gamma2"):
            con["vc.min"] = 0.0
            con["vc.max"] = max(10.0 if vc <= _EPS ** 0.5 else max(10.0, vc * 100), con["vc.min"])
        if comp in ("rho", "phi"):
            s_ = struct[0] if comp == "rho" else struct[1]
            if s_ in ("CS", "HCS"):
                con["vc.min"] = -1.0
            if s_ in ("AR", "HAR", "CAR"):
                con["vc.min"] = min(0.0, vc)
            if s_ in ("UN", "UNR", "GEN"):
                con["vc.min"] = -1.0
            con["vc.max"] = 1.0
            if s_ in _SPAT:
                con["vc.min"] = 0.0
                con["vc.max"] = max(10.0, vc * 10)
            if s_ in ("PHYPL", "PHYPD"):
                con["vc.min"] = 0.0
                con["vc.max"] = max(2.0, vc * 2)
        # R: con.pos <- pmatch(names(control), names(con))  (partial matching of control names)
        names = list(con)
        for k_, v_ in control.items():
            exact = [n for n in names if n == k_]
            hit = exact or [n for n in names if n.startswith(k_)]
            if len(hit) == 1:
                con[hit[0]] = v_
        check_flag(verbose, *IF_FLAG, **IF_K)             # R: if (verbose) con$verbose <- verbose
        if verbose:
            con["verbose"] = verbose
        verbose = con["verbose"]
        if "vc.min" not in con:  # R would fail on a missing con$vc.min (e.g. rho for an unsupported struct)
            raise ConfintMvError("argument is of length zero")
        vc_lb = vc_ub = np.nan
        lb_conv = ub_conv = False
        if np.isnan(vc):   # R: if (con$vc.min > vc) with vc NA
            raise ConfintMvError("missing value where TRUE/FALSE needed")
        if con["vc.min"] > vc:
            raise ConfintMvError("Lower bound of interval to be searched must be <= estimated value of component.")
        if con["vc.max"] < vc:
            raise ConfintMvError("Upper bound of interval to be searched must be >= estimated value of component.")
        spat_comp = (comp == "rho" and struct[0] in _SPAT_PHY) or (comp == "phi" and struct[1] in _SPAT_PHY)

        # A bound that is not found is searched again with R's own qchisq() (a gamma quantile): scipy's differs in the 15th
        # digit, which moves the points uniroot() visits and, where the likelihood is flat, decides whether nlminb() converges
        vc_lim = con["vc.min"], con["vc.max"]
        for objective in (stats.chi2.ppf(1 - level, df=1), qgamma(1 - level, 0.5, 2.0)):
            con["vc.min"], con["vc.max"] = vc_lim
            vc_lb = vc_ub = np.nan
            lb_conv = ub_conv = False
            lb_sign = ub_sign = ""

            def f(v):
                return _profile_mv(v, x, comp, pos, objective, verbose)

            epdiff = abs(con["vc.min"] - vc) / con["eptries"]
            for _ in range(int(con["eptries"])):
                try:
                    r = f(con["vc.min"])
                except Exception:  # noqa: BLE001  (R: try(..., silent=TRUE))
                    r = np.nan
                if not np.isnan(r):
                    if not extint and r < 0:
                        vc_lb, lb_conv = con["vc.min"], True
                        if comp in ("sigma2", "tau2", "gamma2") and con["vc.min"] > 0:
                            lb_sign = "<"
                        if comp in ("rho", "phi") and con["vc.min"] > -1:
                            lb_sign = "<"
                        if spat_comp and con["vc.min"] > 0:
                            lb_sign = "<"
                    else:
                        try:
                            vc_lb = _uniroot_r(f, con["vc.min"], vc, con["tol"], con["maxiter"],
                                               "downX" if extint else None)
                            lb_conv = True
                        except Exception:  # noqa: BLE001
                            pass
                    break
                con["vc.min"] = con["vc.min"] + epdiff
            if verbose:
                print()
            epdiff = abs(con["vc.max"] - vc) / con["eptries"]
            for _ in range(int(con["eptries"])):
                try:
                    r = f(con["vc.max"])
                except Exception:  # noqa: BLE001
                    r = np.nan
                if not np.isnan(r):
                    if not extint and r < 0:
                        vc_ub, ub_conv = con["vc.max"], True
                        if comp in ("sigma2", "tau2", "gamma2"):
                            ub_sign = ">"
                        if comp in ("rho", "phi") and con["vc.max"] < 1:
                            ub_sign = ">"
                        if spat_comp:
                            ub_sign = ">"
                    else:
                        try:
                            vc_ub = _uniroot_r(f, vc, con["vc.max"], con["tol"], con["maxiter"],
                                               "upX" if extint else None)
                            ub_conv = True
                        except Exception:  # noqa: BLE001
                            pass
                    break
                con["vc.max"] = con["vc.max"] - epdiff
            if lb_conv and ub_conv:
                break
        if not lb_conv:
            warnings.warn("Cannot obtain lower bound of profile likelihood CI due to convergence problems.", MetaforWarning)
        if not ub_conv:
            warnings.warn("Cannot obtain upper bound of profile likelihood CI due to convergence problems.", MetaforWarning)
        v3 = np.array([vc, vc_lb, vc_ub], dtype=float)
        n_comp = len(_vals(x, comp))
        if comp in ("sigma2", "tau2", "gamma2"):
            with np.errstate(invalid="ignore"):
                vcsqrt = np.sqrt(np.where(v3 >= 0, v3, np.nan))
            res_random = np.vstack([v3, vcsqrt])
            base = {"sigma2": ("sigma^2", "sigma"), "tau2": ("tau^2", "tau"), "gamma2": ("gamma^2", "gamma")}[comp]
            random_rows = list(base) if n_comp == 1 else ["%s.%d" % (b, pos) for b in base]
        else:
            res_random = v3.reshape(1, 3)
            if n_comp == 1:
                random_rows = [comp]
            elif comp == "rho":
                random_rows = ["rho.%d" % pos]
            else:  # R 5.3-4 labels phi rows with rho.pos (NA when a phi component is profiled): kept as in R
                random_rows = ["phi.NA"]

    res = {}
    if fixed:
        if x.test in ("knha", "adhoc", "t"):
            ddf = np.atleast_1d(np.asarray(x.ddf, dtype=float))
            crit = np.array([_qt_exact(level / 2, d, lower_tail=False) if d > 0 else np.nan for d in ddf])
        else:
            crit = stats.norm.isf(level / 2)
        beta = np.asarray(x.beta, dtype=float).ravel()
        se = np.asarray(x.se, dtype=float).ravel()
        ci_lb, ci_ub = beta - crit * se, beta + crit * se
        if transf is not None:
            if targs is None:
                tf = lambda v: np.array([transf(z) for z in v], dtype=float)  # noqa: E731
            else:
                tf = lambda v: np.array([transf(z, targs) for z in v], dtype=float)  # noqa: E731
            beta, ci_lb, ci_ub = tf(beta), tf(ci_lb), tf(ci_ub)
        ci_lb, ci_ub = _psort(ci_lb, ci_ub)
        res["fixed"] = np.column_stack([beta, ci_lb, ci_ub])
        res["fixed_rows"] = list(getattr(x, "xnames", None) or [])
        res["fixed_cols"] = ["estimate", "ci.lb", "ci.ub"]
    if random:
        res["random"] = res_random
        res["random_rows"] = random_rows
        res["random_cols"] = ["estimate", "ci.lb", "ci.ub"]
    res["digits"] = digits
    if random:
        res["ci_null"], res["lb_sign"], res["ub_sign"] = ci_null, lb_sign, ub_sign
    return ListRma(**res, type="confint.rma")
