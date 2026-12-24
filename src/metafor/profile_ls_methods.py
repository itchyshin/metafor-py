# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of profile.rma.ls from the R package 'metafor' 5.3-4 (profile.rma.ls.r and .profile.rma.ls in
# misc.func.hidden.profile.r; pinned commit 0031b3e). Original R code Copyright (C) Wolfgang Viechtbauer;
# GPL-2.0-or-later.
"""profile() for location-scale models: profile log-likelihood over one alpha (scale) coefficient.

Result: dict keyed by R's names (alpha, ll, beta, ci.lb, ci.ub, comps, ylim, method, vc, maxll, exp); with no
``alpha`` given, every free alpha is profiled and a dict {"comps": n, "parts": [...]} is returned (R: a list
of class profile.rma).  parallel / ncpus are checked as in R (computed serially);
progbar / cl are accepted and ignored; plot=True draws as R does (profile_likelihood.with_plot).
"""

import warnings
from ._warn import MetaforWarning

import numpy as np

from .rma_uni import RmaLs, _cols_dict, rma_uni
from .profile_likelihood import ProfileError, _QNORM_995, _collect, _seq_len_out, _steps, _ylim, _chk_parallel, with_plot


def _one(val, x, pos):
    """metafor:::.profile.rma.ls(val, obj, comp="alpha", alpha.pos, profile=TRUE)."""
    afix = np.asarray(x.alpha_fix, bool)
    alpha_arg = np.where(afix, np.ravel(x.alpha), np.nan)
    alpha_arg[pos] = val
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = rma_uni(x.yi, x.vi, weights=x.weights, mods=_cols_dict(np.asarray(x.X, float)), intercept=False,
                        scale=_cols_dict(np.asarray(x.Z, float)), link=x.link, method=x.method, weighted=x.weighted,
                        test=x.test, level=x.level, control=x.control, skiphes=True, alpha=alpha_arg)
        return {"ll": float(r.logLik()), "beta": np.ravel(r.beta), "ci.lb": np.ravel(r.ci_lb), "ci.ub": np.ravel(r.ci_ub)}
    except Exception:
        p = len(np.ravel(x.beta))
        return {"ll": np.nan, "beta": np.full(p, np.nan), "ci.lb": np.full(p, np.nan), "ci.ub": np.full(p, np.nan)}


@with_plot
def profile_rma_ls(fitted, alpha=None, xlim=None, ylim=None, steps=20, lltol=1e-03, progbar=True, parallel="no",
                   ncpus=1, cl=None, plot=False, exp=False, **ddd):
    """R: profile.rma.ls()."""
    x = fitted
    if not isinstance(x, RmaLs):
        raise TypeError("profile_rma_ls() requires an rma.ls object.")
    if getattr(x, "yi", None) is None or getattr(x, "vi", None) is None:
        raise ProfileError("Information needed for profiling is not available in the model object.")
    if getattr(x, "optbeta", False):
        raise ProfileError("Profiling not yet implemented for models fitted with 'optbeta=TRUE'.")
    st, stepseq = _steps(steps)
    _chk_parallel(parallel, ncpus, cl)
    if stepseq and xlim is None:
        xlim = [st.min(), st.max()]
    afix = np.asarray(x.alpha_fix, bool)
    q = int(x.q)
    if alpha is None:
        comps = int(np.sum(~afix))
        if comps == 0:
            raise ProfileError("No components in the model for which a profile likelihood can be constructed.")
        parts = [profile_rma_ls(x, alpha=pos + 1, xlim=xlim, ylim=ylim, steps=steps, lltol=lltol, exp=exp, **ddd)
                 for pos in range(q) if not afix[pos]]
        if comps == 1:
            return parts[0]
        return {"comps": comps, "parts": parts}
    if isinstance(alpha, bool):
        if afix.all():
            raise ProfileError("Model does not contain any estimated 'alpha' components.")
        raise ProfileError("Must specify a number for the 'alpha' component.")
    a = np.unique(np.round(np.atleast_1d(np.asarray(alpha, float))))
    if afix.all():
        raise ProfileError("Model does not contain any estimated 'alpha' components.")
    if len(a) > 1:
        raise ProfileError("Can only specify one 'alpha' component.")
    a = int(a[0])
    if a > q or a <= 0:
        raise ProfileError("No such 'alpha' component in the model.")
    if afix[a - 1]:
        raise ProfileError("Specified 'alpha' component was fixed.")
    pos = a - 1
    vc = float(np.ravel(x.alpha)[pos])
    if xlim is None:
        se = float(np.ravel(x.se_alpha)[pos])
        if np.isnan(se):
            lb, ub = vc - 4 * abs(vc), vc + 4 * abs(vc)
        else:
            z = _QNORM_995                  # R: qnorm(0.995), bit for bit
            lb, ub = vc - z * se, vc + z * se
        if np.isnan(lb) or np.isnan(ub):
            raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
        ctl = x.control if isinstance(x.control, dict) else {}
        amin, amax = ctl.get("alpha.min", ctl.get("alpha_min")), ctl.get("alpha.max", ctl.get("alpha_max"))
        if amin is not None:
            lb = max(lb, float(np.resize(np.atleast_1d(amin), q)[pos]))
        if amax is not None:
            ub = min(ub, float(np.resize(np.atleast_1d(amax), q)[pos]))
        xl = np.sort([lb, ub])
    else:
        xl = np.atleast_1d(np.asarray(xlim, float))
        if len(xl) != 2:
            raise ProfileError("Argument 'xlim' should be a vector of length 2.")
        xl = np.sort(xl)
    vcs = st if stepseq else _seq_len_out(xl[0], xl[1], st[0])
    if len(vcs) <= 1:
        raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
    res = [_one(v, x, pos) for v in vcs]
    lls, beta, cil, ciu = _collect(res, len(np.ravel(x.beta)))
    maxll = float(x.logLik())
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
    if q == 1:
        xlab, title = 'expression(paste(alpha, " Value"))', 'expression(paste("Profile Plot for ", alpha))'
    else:
        ap = a - 1 if ddd.get("sub1") else a
        xlab, title = 'alpha[%d] ~ "Value"' % ap, '"Profile Plot for" ~ alpha[%d]' % ap
    return {"alpha": vcs, "ll": lls, "beta": beta, "ci.lb": cil, "ci.ub": ciu, "comps": 1, "ylim": yl,
            "method": x.method, "vc": vc, "maxll": maxll, "xlab": xlab, "title": title, "exp": exp, "warnings": warns}
