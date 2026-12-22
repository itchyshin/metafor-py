# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of profile.rma.uni and profile.rma.mv from the R package 'metafor' 5.3-4
# (profile.rma.uni.r, profile.rma.mv.r, misc.func.hidden.profile.r; pinned commit 0031b3e).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed under GPL-2.0-or-later.
"""profile(): profile log-likelihood of a variance component over a grid.

Results are dicts keyed by R's names (tau2 / tau / sigma2 / ..., ll, beta, ci.lb, ci.ub, comps, xlim, ylim,
method, vc, maxll, exp, sqrt, I2, H2).  parallel and ncpus are checked as R checks them (an unknown 'parallel',
or ncpus < 1 with "snow" / "multicore", stops); the grid is then computed serially (R's results do not depend on
it); progbar / cl are accepted and ignored.  plot=True draws as R's profile(..., plot=TRUE) does (with_plot; the
drawing itself is in profile_plot); the default is plot=False.
"""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np

from ._mv_optim import refit_guard
from ._fma import rfma as _rfma
from ._rtet_pnorm import qnorm as _r_qnorm_lower

# R's qnorm(0.995), bit for bit (nmath qnorm.c, fused as R's arm64 build).  profile() sets its default grid with it;
# scipy's norm.ppf(0.995) is one unit in the last place larger, which moves the end point of the grid (R's seq() keeps
# it exactly) and so the refit there.
_QNORM_995 = _r_qnorm_lower(0.995, _rfma)


class ProfileError(ValueError):
    """An R stop() raised by profile()."""


def _chk_parallel(parallel, ncpus, cl):
    """R (profile.rma.uni / .mv / .ls / .uni.selmodel, after the checks of 'steps'): match.arg(parallel); "no" with
    ncpus > 1 becomes "snow", "snow" with ncpus < 2 becomes "no"; "snow" or "multicore" with as.integer(ncpus) < 1
    stops.  The profile is computed serially whatever the value (R's results do not depend on it)."""
    from .tr_other_rma_mv_extractor_diagnostic_methods import chk_par_mv
    return chk_par_mv(parallel, ncpus, cl)


def with_plot(fn):
    """R's 'plot' argument of profile(): with plot=True the profile is drawn as R's profile(..., plot=TRUE) draws it
    (``draw_profile``) and the drawing (a PlotData with the recorded trace, and fig / ax when drawn) is returned
    under the key "plot" of the result.  Arguments that are not formal arguments of ``fn`` (R's '...': pch, xlab,
    ylab, main, refline, cline and graphical parameters), and ``draw`` / ``ax``, go to the drawing.  The default stays
    plot=False (R: plot=TRUE): the port does not open a figure unless asked."""
    import functools
    import inspect
    parameters = inspect.signature(fn).parameters
    formals = {name for name, param in parameters.items() if param.kind != param.VAR_KEYWORD}
    positional = [name for name, param in parameters.items()
                  if param.kind in (param.POSITIONAL_ONLY, param.POSITIONAL_OR_KEYWORD)]
    plot_index = positional.index("plot") - 1  # fitted is separate from args
    plot_default = parameters["plot"].default

    @functools.wraps(fn)
    def wrapper(fitted, *args, **kw):
        plot = kw.get("plot", args[plot_index] if plot_index < len(args) else plot_default)
        if not plot:
            return fn(fitted, *args, **kw)
        keep = ("pred", "blup", "code1", "code2", "code3", "code4", "time", "startmethod")   # read by the method
        pk = {k: kw.pop(k) for k in list(kw) if k not in formals and k not in keep}
        for k in ("sqrt", "exp"):     # R: in '...' of profile.rma.uni, so plot(sav, ...) also receives them
            if k in kw:
                pk[k] = kw[k]
        res = fn(fitted, *args, **kw)
        from .profile_plot import draw_profile
        res["plot"] = draw_profile(res, **pk)
        return res
    return wrapper


def _seq_len_out(a, b, n):
    """R's seq(a, b, length.out=n) (seq.default: endpoints exact)."""
    n = int(n)
    if n > 2:
        if a == b:
            return np.full(n, float(a))
        n1 = n - 1
        return np.concatenate([[a], a + np.arange(1, n1) * ((b - a) / n1), [b]]).astype(float)
    return np.array([a, b], dtype=float)[:n]


def _steps(steps):
    st = np.atleast_1d(np.asarray(steps, dtype=float))
    if np.any(np.isnan(st)):
        raise ProfileError("No missing values allowed in 'steps' argument.")
    if len(st) >= 2:
        return st, True
    if st[0] < 2:
        raise ProfileError("Argument 'steps' must be >= 2.")
    return st, False


def _ylim(lls, maxll, xlim, vc, ylim, exp):
    if ylim is None:
        fin = lls[np.isfinite(lls)]
        if fin.size:
            if xlim[0] <= vc and xlim[1] >= vc:
                vals = np.concatenate([[maxll], fin])
            else:
                vals = fin
            vals = vals[~np.isnan(vals)]
            yl = np.array([vals.min(), vals.max()])
        else:
            yl = np.array([maxll, maxll])
        if not exp:
            yl = yl + np.array([-0.1, 0.1])
        return yl
    yl = np.atleast_1d(np.asarray(ylim, dtype=float))
    if len(yl) != 2:
        raise ProfileError("Argument 'ylim' should be a vector of length 2.")
    return np.sort(yl)


def _collect(res, p):
    lls = np.array([r["ll"] for r in res], dtype=float)
    beta = np.array([np.asarray(r["beta"], dtype=float).ravel() for r in res]).reshape(len(res), p)
    cil = np.array([np.asarray(r["ci.lb"], dtype=float).ravel() for r in res]).reshape(len(res), p)
    ciu = np.array([np.asarray(r["ci.ub"], dtype=float).ravel() for r in res]).reshape(len(res), p)
    return lls, beta, cil, ciu


# ---------------------------------------------------------------- rma.uni

def _profile_uni_one(val, x):
    """metafor:::.profile.rma.uni(val, obj, profile=TRUE)."""
    from .rma_uni import rma_uni
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = rma_uni(x.yi, x.vi, weights=getattr(x, "weights", None), mods=x.X, intercept=False, method=x.method,
                        weighted=x.weighted, test=x.test, level=x.level, control=getattr(x, "control", None) or None,
                        tau2=val, skipr2=True)
        return {"ll": float(r.logLik()), "beta": np.asarray(r.beta, dtype=float), "ci.lb": np.asarray(r.ci_lb, dtype=float),
                "ci.ub": np.asarray(r.ci_ub, dtype=float), "I2": float(np.atleast_1d(r.I2)[0]), "H2": float(np.atleast_1d(r.H2)[0])}
    except Exception:  # R: try(..., silent=TRUE)
        p = len(x.beta)
        return {"ll": np.nan, "beta": np.full(p, np.nan), "ci.lb": np.full(p, np.nan), "ci.ub": np.full(p, np.nan),
                "I2": np.nan, "H2": np.nan}


@with_plot
def profile_rma_uni(fitted, xlim=None, ylim=None, steps=20, lltol=1e-03, progbar=True, parallel="no", ncpus=1, cl=None,
                    plot=False, sqrt=False, exp=False, **ddd):
    """R: profile.rma.uni(fitted, xlim, ylim, steps=20, lltol=1e-03, ...).

    Returns a dict with R's names.  Extra R options in ``...`` that are supported: sqrt, exp.  pred / blup / code1 /
    code2 / time are not implemented.  Warnings R would give are issued with warnings.warn and listed in res['warnings'].
    """
    from .rma_uni import RmaUni
    wl = []
    cls = type(fitted).__name__
    if not isinstance(fitted, RmaUni):
        raise ProfileError("Argument 'fitted' must be an object of class \"rma.uni\".")
    if cls in ("RmaLs", "RmaUniSelmodel", "RmaGen"):
        raise ProfileError('Method not available for objects of class "%s".' %
                           {"RmaLs": "rma.ls", "RmaUniSelmodel": "rma.uni.selmodel", "RmaGen": "rma.gen"}[cls])
    if fitted.method in ("FE", "EE", "CE"):
        raise ProfileError("Cannot profile tau^2 parameter for equal/fixed-effects models.")
    for k_ in ("pred", "blup", "code1", "code2"):
        if ddd.get(k_):
            raise NotImplementedError("profile(%s=...) is not implemented." % k_)
    x = fitted
    st, stepseq = _steps(steps)
    _chk_parallel(parallel, ncpus, cl)
    if stepseq and xlim is None:
        xlim = np.array([st.min(), st.max()])
        xlim_given = True
    else:
        xlim_given = xlim is not None
    if not xlim_given:
        vc_lb = vc_ub = np.nan
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                ci = x.confint()
            rnd = np.asarray(ci.random, dtype=float)
            vc_lb = np.nanmin([x.tau2, rnd[0, 1]]) if not np.isnan(rnd[0, 1]) else np.nan
            vc_ub = max(0.1, x.tau2, rnd[0, 2]) if not np.isnan(rnd[0, 2]) else np.nan
        except Exception:
            pass
        tau2 = float(np.atleast_1d(x.tau2)[0])
        if np.isnan(vc_lb) or np.isnan(vc_ub):
            se = getattr(x, "se_tau2", np.nan)
            se = np.nan if se is None else float(se)
            vc_lb = max(0, tau2 - _QNORM_995 * se) if not np.isnan(se) else np.nan     # R: qnorm(0.995)
            vc_ub = max(0.1, tau2 + _QNORM_995 * se) if not np.isnan(se) else np.nan
        if np.isnan(vc_lb) or np.isnan(vc_ub):
            vc_lb, vc_ub = max(0, tau2 / 4), max(0.1, tau2 * 4)
        if np.isnan(vc_lb) or np.isnan(vc_ub):
            raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
        xlim = np.array([vc_lb, vc_ub], dtype=float)
        if sqrt:
            xlim = np.sqrt(xlim)
    else:
        xlim = np.atleast_1d(np.asarray(xlim, dtype=float))
        if len(xlim) != 2:
            raise ProfileError("Argument 'xlim' should be a vector of length 2.")
        xlim = np.sort(xlim)
    vcs = st.copy() if stepseq else _seq_len_out(xlim[0], xlim[1], st[0])
    if len(vcs) <= 1:
        raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
    if sqrt:
        vcs = vcs ** 2
    res = [_profile_uni_one(float(v), x) for v in vcs]
    tau2 = float(np.atleast_1d(x.tau2)[0])
    if sqrt:
        vcs = np.sqrt(vcs)
        vc = math.sqrt(tau2)
    else:
        vc = tau2
    p = len(np.atleast_1d(x.beta))
    lls, beta, cil, ciu = _collect(res, p)
    maxll = float(x.logLik())
    if x.method in ("ML", "REML") and np.any(lls[~np.isnan(lls)] >= maxll + lltol):
        msg = "At least one profiled log-likelihood value is larger than the log-likelihood of the fitted model."
        wl.append(msg)
        warnings.warn(msg, MetaforWarning)
    if np.all(np.isnan(lls)):
        msg = "All model fits failed. Cannot draw profile likelihood plot."
        wl.append(msg)
        warnings.warn(msg, MetaforWarning)
    if exp:
        lls = np.exp(lls)
        maxll = math.exp(maxll)
    yl = _ylim(lls, maxll, xlim, vc, ylim, exp)
    names = list(getattr(x, "xnames", None) or ["X%d" % (j + 1) for j in range(p)])
    out = {("tau" if sqrt else "tau2"): vcs, "ll": lls, "beta": beta, "ci.lb": cil, "ci.ub": ciu, "comps": 1,
           "xlim": xlim, "ylim": yl, "method": x.method, "vc": vc, "maxll": maxll, "exp": exp or None,
           "sqrt": sqrt or None, "names": names,
           "I2": np.array([r["I2"] for r in res]), "H2": np.array([r["H2"] for r in res]), "warnings": wl}
    return out


# ---------------------------------------------------------------- rma.mv

_SP = ("CAR", "SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH", "PHYPL", "PHYPD")
_SP2 = ("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH", "PHYBM", "PHYPL", "PHYPD")


def _vcfix(x, nm):
    v = (getattr(x, "vc_fix", None) or {}).get(nm)
    return None if v is None else np.atleast_1d(np.asarray(v, dtype=bool))


def _default_refit_mv(x):
    """Refit x with given variance components (R: .profile.rma.mv builds an rma.mv call from the object)."""
    from .rma_mv import rma_mv
    from .influence_diagnostics import _mv_data   # R: data=mf.r (the model frames after subsetting and NA removal)

    def refit(**vc):
        kw = dict(yi=x.yi, V=x.V, W=getattr(x, "W", None), mods=x.X, random=x.random, struct=x.struct, intercept=False,
                  data=_mv_data(x), method=x.method, test=x.test, dfs=x.dfs, level=x.level, R=getattr(x, "R", None),
                  Rscale=getattr(x, "Rscale", "cor"), sparse=getattr(x, "sparse", False), dist=getattr(x, "dist", None))
        if getattr(x, "withR", False):   # R: R=obj$R, Rscale=obj$Rscale (named, in the order of the levels)
            from .bias_tests import _mv_refit_kwargs
            rk = _mv_refit_kwargs(x)
            kw.update(R=rk["R"], Rscale=rk["Rscale"])
        kw.update(vc)
        return rma_mv(**kw)
    return refit


@with_plot
def profile_rma_mv(fitted, sigma2=None, tau2=None, rho=None, gamma2=None, phi=None, xlim=None, ylim=None, steps=20,
                   lltol=1e-03, progbar=True, parallel="no", ncpus=1, cl=None, plot=False, exp=False, refit=None, **ddd):
    """R: profile.rma.mv(fitted, sigma2, tau2, rho, gamma2, phi, xlim, ylim, steps=20, lltol=1e-03, ...).

    With no component named, every estimated component is profiled in R's order and the result is
    {'parts': [...], 'comps': n} (or the single part when n == 1).  ``refit(**vc)`` refits the model with the
    given variance-component arguments (default: from the object's stored inputs).
    """
    from .rma_mv import RmaMv
    if not isinstance(fitted, RmaMv):
        raise ProfileError("Argument 'fitted' must be an object of class \"rma.mv\".")
    x = fitted
    refit = refit or _default_refit_mv(x)
    st, stepseq = _steps(steps)
    _chk_parallel(parallel, ncpus, cl)
    given = {k_: v for k_, v in (("sigma2", sigma2), ("tau2", tau2), ("rho", rho), ("gamma2", gamma2), ("phi", phi))
             if v is not None}
    fix = {nm: _vcfix(x, nm) for nm in ("sigma2", "tau2", "rho", "gamma2", "phi")}
    if not given:
        nfree = lambda nm: 0 if fix[nm] is None else int(np.sum(~fix[nm]))  # noqa: E731
        comps = (nfree("sigma2") if x.withS else 0) + (nfree("tau2") + nfree("rho") if x.withG else 0) + \
                (nfree("gamma2") + nfree("phi") if x.withH else 0)
        if comps == 0:
            raise ProfileError("No components in the model for which a profile likelihood can be constructed.")
        parts = []
        order = ([("sigma2", x.withS)] + [("tau2", x.withG), ("rho", x.withG)] + [("gamma2", x.withH), ("phi", x.withH)])
        for nm, on in order:
            if not on or fix[nm] is None:
                continue
            for pos in np.nonzero(~fix[nm])[0] + 1:
                parts.append(profile_rma_mv(x, **{nm: int(pos)}, xlim=xlim, ylim=ylim, steps=steps, lltol=lltol,
                                            exp=exp, refit=refit))
        if comps == 1:
            out = parts[0]
            out["comps"] = comps
            return out
        return {"parts": parts, "comps": comps}
    given = {k_: (np.unique(np.round(np.atleast_1d(v))) if not isinstance(v, bool) else v) for k_, v in given.items()}
    if len(given) > 1:
        raise ProfileError("Must specify only one of the arguments 'sigma2', 'tau2', 'rho', 'gamma2', or 'phi'.")
    comp, pos = next(iter(given.items()))
    f = fix[comp]
    if f is None or np.all(f):
        raise ProfileError("Model does not contain any (estimated) '%s' components." % comp)
    if isinstance(pos, bool):
        raise ProfileError("Must specify a number for the '%s' component." % comp)
    if len(pos) > 1:
        raise ProfileError("Can only specify one '%s' component." % comp)
    pos = int(pos[0])
    if pos > len(f) or pos <= 0:
        raise ProfileError("No such '%s' component in the model." % comp)
    if f[pos - 1]:
        raise ProfileError("Specified '%s' component was fixed." % comp)
    v_ = np.atleast_1d(getattr(x, comp))
    vc = float(v_[pos - 1]) if pos <= v_.size else np.nan   # R: x$rho[1] of an empty vector is NA
    struct = list(x.struct) if isinstance(x.struct, (list, tuple)) else [x.struct, x.struct]
    if stepseq and xlim is None:
        xlim = np.array([st.min(), st.max()])
    if xlim is None:
        if np.isnan(vc):   # R: max()/min() of NA is NA
            raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
        if comp == "sigma2":
            lb, ub = max(0, vc / 4), max(0.1, vc * 4)
        elif comp in ("tau2", "gamma2"):
            s_ = struct[0] if comp == "tau2" else struct[1]
            lb, ub = (max(0, vc / 2), max(0.1, vc * 2)) if s_ in _SP2 else (max(0, vc / 4), max(0.1, vc * 4))
        else:
            s_ = struct[0] if comp == "rho" else struct[1]
            if s_ == "CAR":
                lb, ub = max(0, vc - 0.5), min(0.99999, vc + 0.5)
            elif s_ in _SP:
                lb, ub = vc / 2, vc * 2
            else:
                lb, ub = max(-0.99999, vc - 0.5), min(0.99999, vc + 0.5)
        if np.isnan(lb) or np.isnan(ub):
            raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
        xlim = np.array([lb, ub], dtype=float)
    else:
        xlim = np.atleast_1d(np.asarray(xlim, dtype=float))
        if len(xlim) != 2:
            raise ProfileError("Argument 'xlim' should be a vector of length 2.")
        xlim = np.sort(xlim)
        if comp in ("sigma2", "tau2", "gamma2") and xlim[0] < 0:
            raise ProfileError("Lower bound for profiling must be >= 0.")
        if comp in ("rho", "phi"):
            s_ = struct[0] if comp == "rho" else struct[1]
            if s_ in _SP and xlim[0] < 0:
                raise ProfileError("Lower bound for profiling must be >= 0.")
            if xlim[0] < -1:
                raise ProfileError("Lower bound for profiling must be >= -1.")
            if s_ not in _SP and xlim[1] > 1:
                raise ProfileError("Upper bound for profiling must be <= 1.")
    vcs = st.copy() if stepseq else _seq_len_out(xlim[0], xlim[1], st[0])
    if len(vcs) <= 1:
        raise ProfileError("Cannot set 'xlim' automatically. Please set this argument manually.")
    p = len(np.atleast_1d(x.beta))
    res = []
    for val in vcs:
        args = {}
        for nm in ("sigma2", "tau2", "rho", "gamma2", "phi"):
            fx = fix[nm]
            if fx is None:
                continue
            cur = np.atleast_1d(np.asarray(getattr(x, nm), dtype=float))
            a = np.where(fx, cur, np.nan) if cur.size else np.full(np.shape(fx), np.nan)   # R: ifelse() with numeric(0) is NA
            if nm == comp:
                a[pos - 1] = val
            args[nm] = a
        try:
            # R: a refit that nlminb does not bring to convergence stops, and the grid point is NA
            with warnings.catch_warnings(), refit_guard(x):
                warnings.simplefilter("ignore")
                r = refit(**args)
            res.append({"ll": float(r.logLik()), "beta": r.beta, "ci.lb": r.ci_lb, "ci.ub": r.ci_ub})
        except Exception:
            res.append({"ll": np.nan, "beta": np.full(p, np.nan), "ci.lb": np.full(p, np.nan), "ci.ub": np.full(p, np.nan)})
    lls, beta, cil, ciu = _collect(res, p)
    maxll = float(x.logLik())
    wl = []
    if np.any(lls[~np.isnan(lls)] >= maxll + lltol):
        msg = "At least one profiled log-likelihood value is larger than the log-likelihood of the fitted model."
        wl.append(msg)
        warnings.warn(msg, MetaforWarning)
    if np.all(np.isnan(lls)):
        msg = "All model fits failed. Cannot draw profile likelihood plot."
        wl.append(msg)
        warnings.warn(msg, MetaforWarning)
    if exp:
        lls = np.exp(lls)
        maxll = math.exp(maxll)
    yl = _ylim(lls, maxll, xlim, vc, ylim, exp)
    # R: xlab and title are expressions; they are kept as R deparses them.  One component of its kind:
    # expression(paste(sigma^2, " Value")); several: bquote(sigma[.(sigma2)]^2 ~ "Value")
    sym, sq = comp[:-1] if comp.endswith("2") else comp, "^2" if comp.endswith("2") else ""
    if int(getattr(x, comp + "s", len(f))) == 1:
        xlab = 'expression(paste(%s%s, " Value"))' % (sym, sq)
        title = 'expression(paste("Profile Plot for ", %s%s))' % (sym, sq)
    else:
        xlab = '%s[%d]%s ~ "Value"' % (sym, pos, sq)
        title = '"Profile Plot for" ~ %s[%d]%s' % (sym, pos, sq)
    return {comp: vcs, "ll": lls, "beta": beta, "ci.lb": cil, "ci.ub": ciu, "comps": 1, "ylim": yl,
            "method": x.method, "vc": vc, "maxll": maxll, "xlab": xlab, "title": title, "exp": exp or None,
            "warnings": wl}


def profile(fitted, *args, **kw):
    """R: profile() generic for rma.uni and rma.mv fits (dispatch on the class)."""
    from .rma_mv import RmaMv
    cls = fitted.__class__.__name__
    if cls in ("RmaMh", "RmaPeto"):    # R: no profile() method for these classes
        raise ProfileError("no applicable method for 'profile' applied to an object of class \"c('%s', 'rma')\""
                           % ("rma.mh" if cls == "RmaMh" else "rma.peto"))
    if isinstance(fitted, RmaMv):
        return profile_rma_mv(fitted, *args, **kw)
    return profile_rma_uni(fitted, *args, **kw)
