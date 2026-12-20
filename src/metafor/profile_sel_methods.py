# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of profile.rma.uni.selmodel from the R package 'metafor' 5.3-4 (profile.rma.uni.selmodel.r and
# .profile.rma.uni.selmodel in misc.func.hidden.profile.r; pinned commit 0031b3e). Original R code Copyright
# (C) Wolfgang Viechtbauer; GPL-2.0-or-later.
"""profile() for selection models: profile log-likelihood over tau2 or one delta.

Every grid point refits the selection model with that component fixed, starting (as in R) from the fitted
selection model itself (R calls selmodel() on the rma.uni.selmodel object, so beta.init / tau2.init are the
selection-model estimates).  Result: dict keyed by R's names (tau2 or delta, ll, beta, ci.lb, ci.ub, comps,
ylim, method, vc, maxll, exp); with neither tau2 nor delta given, all components ({"comps", "parts"}).
"""

import warnings
from ._warn import MetaforWarning

import numpy as np

from ._selmodel import RmaUniSelmodel, selmodel
from .profile_likelihood import ProfileError, _QNORM_995, _collect, _seq_len_out, _steps, _ylim, _chk_parallel, with_plot

_FE = ("FE", "EE", "CE")


def _one(val, x, comp, pos):
    """metafor:::.profile.rma.uni.selmodel(val, obj, comp, delta.pos, profile=TRUE)."""
    fe = x.method in _FE
    tau2_arg = float(x.tau2) if (fe or x.tau2_fix) else np.nan
    delta_arg = np.where(np.asarray(x.delta_fix, bool), np.asarray(x.delta, float), np.nan)
    if comp == "tau2":
        tau2_arg = val
    else:
        delta_arg[pos] = val
    kw = dict(alternative=x.alternative, prec=x.prec, scaleprec=getattr(x, "scaleprec", None), tau2=tau2_arg,
              delta=delta_arg, steps=(x.steps if x.stepsspec else None), decreasing=x.decreasing, control=x.control,
              skiphes=False, skiphet=True)
    for nm in ("defmap", "mapfun", "mapinvfun"):
        if getattr(x, nm, None) is not None:
            kw[nm] = getattr(x, nm)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = selmodel(x, x.type, **kw)
        return {"ll": float(r.ll), "beta": np.ravel(r.beta), "ci.lb": np.ravel(r.ci_lb), "ci.ub": np.ravel(r.ci_ub)}
    except Exception:
        p = len(np.ravel(x.beta))
        return {"ll": np.nan, "beta": np.full(p, np.nan), "ci.lb": np.full(p, np.nan), "ci.ub": np.full(p, np.nan)}


@with_plot
def profile_selmodel(fitted, tau2=None, delta=None, xlim=None, ylim=None, steps=20, lltol=1e-03, progbar=True,
                     parallel="no", ncpus=1, cl=None, plot=False, exp=False, **ddd):
    """R: profile.rma.uni.selmodel()."""
    x = fitted
    if not isinstance(x, RmaUniSelmodel):
        raise TypeError("profile_selmodel() requires an rma.uni.selmodel object.")
    if x.betaspec:
        raise ProfileError("Cannot profile when one or more beta values were fixed.")
    if x.decreasing or x.type == "stepcon":
        raise ProfileError("Method not currently implemented for this type of model.")
    st, stepseq = _steps(steps)
    _chk_parallel(parallel, ncpus, cl)
    if stepseq and xlim is None:
        xlim = [st.min(), st.max()]
    fe = x.method in _FE
    dfix = np.asarray(x.delta_fix, bool)
    if tau2 is None and delta is None:
        comps = (0 if (fe or x.tau2_fix) else 1) + int(np.sum(~dfix))
        if comps == 0:
            raise ProfileError("No components in the model for which a profile likelihood can be constructed.")
        parts = []
        if not (fe or x.tau2_fix):
            parts.append(profile_selmodel(x, tau2=1, xlim=xlim, ylim=ylim, steps=steps, lltol=lltol, exp=exp))
        for pos in range(x.deltas):
            if not dfix[pos]:
                parts.append(profile_selmodel(x, delta=pos + 1, xlim=xlim, ylim=ylim, steps=steps, lltol=lltol, exp=exp))
        if comps == 1:
            return parts[0]
        return {"comps": comps, "parts": parts}
    if delta is not None and not isinstance(delta, bool):
        delta = np.unique(np.round(np.atleast_1d(np.asarray(delta, float))))
    if tau2 is not None and not isinstance(tau2, bool):
        tau2 = np.unique(np.round(np.atleast_1d(np.asarray(tau2, float))))
    if tau2 is not None and delta is not None:
        raise ProfileError("Must specify only one of the 'tau2' or 'delta' arguments.")
    if tau2 is not None and (fe or x.tau2_fix):
        raise ProfileError("Model does not contain an (estimated) 'tau2' component.")
    if delta is not None and dfix.all():
        raise ProfileError("Model does not contain any estimated 'delta' components.")
    if tau2 is not None and not isinstance(tau2, bool) and len(tau2) > 1:
        raise ProfileError("Can only specify one 'tau2' component.")
    if delta is not None and not isinstance(delta, bool) and len(delta) > 1:
        raise ProfileError("Can only specify one 'delta' component.")
    if tau2 is True:
        tau2 = np.array([1.0])
    if isinstance(delta, bool):
        raise ProfileError("Must specify a number for the 'delta' component.")
    if tau2 is not None and (tau2[0] > 1 or tau2[0] <= 0):
        raise ProfileError("No such 'tau2' component in the model.")
    if delta is not None and (delta[0] > x.deltas or delta[0] <= 0):
        raise ProfileError("No such 'delta' component in the model.")
    if delta is not None and dfix[int(delta[0]) - 1]:
        raise ProfileError("Specified 'delta' component was fixed.")
    z = _QNORM_995                          # R: qnorm(0.995), bit for bit
    if tau2 is not None:
        comp, pos, vc = "tau2", None, float(x.tau2)
    else:
        comp, pos = "delta", int(delta[0]) - 1
        vc = float(np.asarray(x.delta)[pos])
    if xlim is None:
        if comp == "tau2":
            se = float(x.se_tau2)
            if np.isnan(se):
                lb, ub = max(0.0, vc / 4), min(max(0.1, vc * 4), x.tau2_max)
            else:
                lb, ub = max(0.0, vc - z * se), min(max(0.1, vc + z * se), x.tau2_max)
        else:
            se = float(np.asarray(x.se_delta)[pos])
            dmin, dmax = float(x.delta_min[pos]), float(x.delta_max[pos])
            if np.isnan(se):
                lb, ub = max(0.0, vc / 4, dmin), min(max(0.1, vc * 4), dmax)
            else:
                lb, ub = max(0.0, vc - z * se, dmin), min(max(0.1, vc + z * se), dmax)
        if np.isnan(lb) or np.isnan(ub):
            raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
        xl = np.array([lb, ub])
    else:
        xl = np.atleast_1d(np.asarray(xlim, float))
        if len(xl) != 2:
            raise ProfileError("Argument 'xlim' should be a vector of length 2.")
        xl = np.sort(xl)
        if comp == "tau2" and xl[0] < 0:
            raise ProfileError("Lower bound for profiling must be >= 0.")
        if comp == "delta":
            from ._selmodel import _rnum
            if xl[0] < x.delta_min[pos]:
                raise ProfileError("Lower bound for profiling must be >= %s." % _rnum(x.delta_min[pos]))
            if xl[1] > x.delta_max[pos]:
                raise ProfileError("Upper bound for profiling must be <= %s." % _rnum(x.delta_max[pos]))
    vcs = st if stepseq else _seq_len_out(xl[0], xl[1], st[0])
    if len(vcs) <= 1:
        raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
    res = [_one(v, x, comp, pos) for v in vcs]
    lls, beta, cil, ciu = _collect(res, len(np.ravel(x.beta)))
    maxll = float(x.ll)
    warns = []
    if np.any(lls[~np.isnan(lls)] >= maxll + lltol):
        warns.append("At least one profiled log-likelihood value is larger than the log-likelihood of the fitted model.")
    if np.all(np.isnan(lls)):
        warns.append("All model fits failed. Cannot draw profile likelihood plot.")
    for w in warns:
        warnings.warn(w, MetaforWarning)
    if exp:
        lls, maxll = np.exp(lls), np.exp(maxll)
    yl = _ylim(lls, maxll, xl, vc, ylim, exp)
    # R: the axis label and title the plot uses (expressions, kept as R deparses them)
    if comp == "tau2":
        xlab, title = 'expression(paste(tau^2, " Value"))', 'expression(paste("Profile Plot for ", tau^2))'
    elif int(x.deltas) == 1:
        xlab, title = 'expression(paste(delta, " Value"))', 'expression(paste("Profile Plot for ", delta))'
    else:
        xlab, title = 'delta[%d] ~ "Value"' % (pos + 1), '"Profile Plot for" ~ delta[%d]' % (pos + 1)
    return {comp: vcs, "ll": lls, "beta": beta, "ci.lb": cil, "ci.ub": ciu, "comps": 1, "ylim": yl,
            "method": x.method, "vc": vc, "maxll": maxll, "xlab": xlab, "title": title, "exp": exp, "warnings": warns}
