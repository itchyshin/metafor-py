# SPDX-License-Identifier: GPL-2.0-or-later
"""confint.rma.ls (R/confint.rma.ls.r and .profile.rma.ls in misc.func.hidden.profile.r): profile-likelihood CIs
for the scale coefficients (alpha) of a location-scale model, plus Wald CIs for the location coefficients."""
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import qt_exact as _qt_exact
from scipy import stats

from ._optim import uniroot


def _profile_ls(val, x, alpha_pos, objective):
    """R: .profile.rma.ls(confint=TRUE): -2 * (logLik(model with alpha[pos] fixed to val) - logLik(x)) - objective."""
    from .rma_uni import rma_uni
    alpha_arg = np.where(x.alpha_fix, x.alpha, np.nan).astype(float)
    alpha_arg[alpha_pos - 1] = val
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_uni(x.yi, x.vi, weights=x.weights, mods=np.asarray(x.X), intercept=False, scale=np.asarray(x.Z),
                      link=x.link, method=x.method, weighted=x.weighted, test=x.test, level=x.level,
                      control=x.control, skiphes=True, alpha=alpha_arg)
    from .uni_methods import logLik
    return float(-2 * (logLik(res) - logLik(x)) - objective)


def confint_ls(x, level=None, fixed=False, alpha=None, transf=None, targs=None, control=None, verbose=False, parm=None,
               **ddd):
    from .uni_methods import ListRma, _level, _apply_tf, _psort, _digits_of
    from ._rhelp import chkdots
    if parm is not None:
        warnings.warn("Argument 'parm' (currently) ignored.", MetaforWarning)
    chkdots(ddd.keys(), ("time", "xlim", "extint", "code1", "code2"))
    if getattr(x, "optbeta", False):
        raise ValueError("CI calculation not yet implemented for models fitted with 'optbeta=TRUE'.")
    level_arg = level   # R evaluates the call again for each component, with the level as given
    level = _level(x.level if level is None else level)
    random = alpha is not None
    digits = _digits_of(x, None)
    control = dict(control or {})
    if ddd.get("xlim") is not None:
        if len(ddd["xlim"]) != 2:
            raise ValueError("Argument 'xlim' should be a vector of length 2.")
        control["vc.min"], control["vc.max"] = ddd["xlim"]
    alpha_fix = np.asarray(x.alpha_fix, dtype=bool)
    from ._rhelp import check_flag, IF_FLAG, NOT_FLAG, IF_K, NOT_NA
    check_flag(fixed, *NOT_FLAG, **NOT_NA)                 # R: !fixed && !random
    if not fixed and not random:
        if (~alpha_fix).sum() == 0:
            raise ValueError("No components for which a CI can be obtained.")
        check_flag(verbose, *IF_FLAG, **IF_K)             # R: if (verbose) of the first component
        allres = [confint_ls(x, level=level_arg, fixed=False, alpha=pos, transf=transf, targs=targs, control=control,
                             verbose=verbose, parm=parm, **ddd)
                  for pos in range(1, x.alphas + 1) if not alpha_fix[pos - 1]]
        if len(allres) == 1:
            return allres[0]
        out = ListRma(parts=allres, digits=digits, type="list.confint.rma")
        for i, r in enumerate(allres):
            setattr(out, str(i + 1), r)
        return out

    res_random = None
    ci_null, lb_sign, ub_sign = False, "", ""
    if random:
        if alpha_fix.all():
            raise ValueError("Model does not contain any estimated 'alpha' components.")
        if np.ndim(alpha) > 0 and len(np.atleast_1d(alpha)) > 1:
            raise ValueError("Can only specify one 'alpha' component.")
        if isinstance(alpha, (bool, np.bool_)):
            raise ValueError("Must specify a number for the 'alpha' component.")
        alpha = int(np.atleast_1d(alpha)[0])
        if alpha > x.alphas or alpha <= 0:
            raise ValueError("No such 'alpha' component in the model.")
        if alpha_fix[alpha - 1]:
            raise ValueError("Specified 'alpha' component was fixed.")
        vc = float(np.atleast_1d(x.alpha)[alpha - 1])
        se = float(np.atleast_1d(x.se_alpha)[alpha - 1])
        crit = stats.norm.isf(level / 2)
        con = dict(tol=np.finfo(float).eps ** 0.25, maxiter=1000, verbose=False, eptries=10)
        if np.isnan(se):
            con["vc.min"], con["vc.max"] = vc - 10 * abs(vc), vc + 10 * abs(vc)
        else:
            con["vc.min"] = max(vc - 10 * abs(vc), vc - 10 * crit * se)
            con["vc.max"] = min(vc + 10 * abs(vc), vc + 10 * crit * se)
        ctl = getattr(x, "control", None) or {}
        amin = ctl.get("alpha_min", ctl.get("alpha.min"))
        amax = ctl.get("alpha_max", ctl.get("alpha.max"))
        if amin is not None and np.any(np.isfinite(amin)):
            con["vc.min"] = max(con["vc.min"], float(np.resize(np.atleast_1d(amin), x.q)[alpha - 1]))
        if amax is not None and np.any(np.isfinite(amax)):
            con["vc.max"] = min(con["vc.max"], float(np.resize(np.atleast_1d(amax), x.q)[alpha - 1]))
        for k_, v_ in control.items():
            hit = [n for n in con if n.startswith(k_)]
            if hit:
                con[hit[0]] = v_
        check_flag(verbose, *IF_FLAG, **IF_K)             # R: if (verbose) con$verbose <- verbose
        if con["vc.min"] > vc:
            raise ValueError("Lower bound of interval to be searched must be <= estimated value of component.")
        if con["vc.max"] < vc:
            raise ValueError("Upper bound of interval to be searched must be >= estimated value of component.")
        objective = stats.chi2.ppf(1 - level, df=1)
        vc_lb = vc_ub = np.nan

        def f(v):
            return _profile_ls(v, x, alpha, objective)

        epdiff = abs(con["vc.min"] - vc) / con["eptries"]
        for _ in range(con["eptries"]):
            try:
                r = f(con["vc.min"])
            except Exception:  # noqa
                r = np.nan
            if not np.isnan(r):
                if r < 0:
                    vc_lb, lb_sign = con["vc.min"], "<"
                else:
                    try:
                        vc_lb = uniroot(f, interval=(con["vc.min"], vc), tol=con["tol"], maxiter=con["maxiter"],
                                        check_conv=True)["root"]
                    except Exception:  # noqa
                        pass
                break
            con["vc.min"] += epdiff
        epdiff = abs(con["vc.max"] - vc) / con["eptries"]
        for _ in range(con["eptries"]):
            try:
                r = f(con["vc.max"])
            except Exception:  # noqa
                r = np.nan
            if not np.isnan(r):
                if r < 0:
                    vc_ub, ub_sign = con["vc.max"], ">"
                else:
                    try:
                        vc_ub = uniroot(f, interval=(vc, con["vc.max"]), tol=con["tol"], maxiter=con["maxiter"],
                                        check_conv=True)["root"]
                    except Exception:  # noqa
                        pass
                break
            con["vc.max"] -= epdiff
        if np.isnan(vc_lb):
            warnings.warn("Cannot obtain lower bound of profile likelihood CI due to convergence problems.", MetaforWarning)
        if np.isnan(vc_ub):
            warnings.warn("Cannot obtain upper bound of profile likelihood CI due to convergence problems.", MetaforWarning)
        res_random = np.array([[vc, vc_lb, vc_ub]])
        random_rows = ["alpha" if x.alphas == 1 else "alpha.%d" % alpha]

    res = {}
    if fixed:
        if x.test in ("knha", "adhoc", "t"):
            crit = _qt_exact(level / 2, x.ddf, lower_tail=False)
        else:
            crit = stats.norm.isf(level / 2)
        beta = np.asarray(x.beta, dtype=float).ravel()
        ci_lb, ci_ub = beta - crit * np.asarray(x.se), beta + crit * np.asarray(x.se)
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
    res["digits"] = digits
    if random:
        res["ci_null"], res["lb_sign"], res["ub_sign"] = ci_null, lb_sign, ub_sign
    return ListRma(**res, type="confint.rma")
