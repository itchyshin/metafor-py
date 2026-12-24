# SPDX-License-Identifier: GPL-2.0-or-later
#
# Group "influence": leave-one-out, cumulative, residual and influence diagnostics, translated from
# metafor 5.3-4 (pinned commit 0031b3e): leave1out.rma.uni.r, leave1out.rma.mh.r, leave1out.rma.peto.r,
# cumul.rma.uni.r, cumul.rma.mh.r, cumul.rma.peto.r, hatvalues.rma.uni.r, hatvalues.rma.mv.r,
# weights.rma.uni.r, rstandard.rma.uni.r, rstandard.rma.mh.r, rstandard.rma.peto.r, rstandard.rma.mv.r,
# rstudent.rma.uni.r, rstudent.rma.mh.r, rstudent.rma.peto.r, rstudent.rma.mv.r, influence.rma.uni.r,
# cooks.distance.rma.uni.r, cooks.distance.rma.mv.r, dfbetas.rma.uni.r, dfbetas.rma.mv.r and the
# hidden helpers .rstudent.rma.mv, .cooks.distance.rma.mv, .dfbetas.rma.mv (misc.func.hidden.rma.mv.r).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""Leave-one-out, cumulative, residual and influence diagnostics for fitted meta-analysis models.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.

The ``na_action`` keyword takes the values "na.omit", "na.exclude", "na.pass" and "na.fail"
(R: ``options(na.action=...)``). When it is not given, the value set with
set_na_action() at the time of the call is used ("na.omit" unless changed), as R reads the option then. ``transf`` is a Python callable such as ``np.exp``.
"""

import copy
import functools
import math
import sys
import time as _time
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from .rma_uni import RmaLs, RmaUni, _invcalc, _r_linalg_scope, _set_btt, rma_uni
from .rma_mh_peto import RmaMh, RmaPeto, rma_mh, rma_peto
from ._print import _DIGIT_NAMES, get_digits as _get_digits
from ._rhelp import r_logical_index, r_round as _r_round
from .rma_mv import RmaMv, rma_mv
from ._mv_optim import _SP as _SPATIAL
from .uni_methods import ListRma, NamedVec, _CumulList, _named, _with_dimnames

_EPS = np.finfo(float).eps


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def _r_linalg(fn):
    """Run ``fn`` with R's LINPACK .invcalc and BLAS call order (rma_uni._r_linalg_scope) when the first argument is a plain
    rma_uni fit.  Location-scale, rma_mh, rma_peto and rma_mv fits, and every other function, keep the default arithmetic."""
    @functools.wraps(fn)
    def wrapped(x, *args, **kwargs):
        if type(x) is RmaUni:
            with _r_linalg_scope():
                return fn(_refit_r_order(x), *args, **kwargs)
        return fn(x, *args, **kwargs)
    return wrapped


_REFIT_KEEP = ("yi", "vi", "X", "ni", "weights", "slab", "wi", "yi_f", "vi_f", "X_f", "ni_f", "not_na")


def _refit_r_order(x):
    """Copy of the fit ``x`` whose numeric results are recomputed in R's arithmetic (call inside _r_linalg_scope).
    The leave-one-out refits of the diagnostics always use the scope; the stored full fit was made with the default
    arithmetic, whose last bits differ from R's and are amplified when X'WX is ill conditioned (uncentred moderators)."""
    try:
        res = _quiet(rma_uni, x.yi, x.vi, weights=x.weights, mods=x.X, intercept=False, method=x.method,
                     weighted=x.weighted, test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None,
                     control=x.control, skipr2=True)
    except Exception:
        return x
    x2 = copy.copy(x)
    for key, new in vars(res).items():
        old = vars(x).get(key)
        if key in _REFIT_KEEP or old is None:
            continue
        if isinstance(new, np.ndarray) and isinstance(old, np.ndarray) and new.shape == old.shape and new.dtype.kind == "f":
            setattr(x2, key, new)
        elif isinstance(new, float) and isinstance(old, float):
            setattr(x2, key, new)
    return x2


def _na(na_action, x=None):
    """The na.action in force: the value given in the call, else R's ``getOption("na.action")`` at the time of the call
    (set_na_action()); R reads the option in the diagnostic function, not when the model is fitted."""
    if na_action is None:
        from .rma_util import get_na_action
        na_action = get_na_action()
    a = "na.omit" if na_action is None else str(na_action)
    if not a.startswith("na."):
        a = "na." + a
    if a not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    return a


def _digits(x, digits):
    """R: .get.digits() without the .digits / mfopt overrides."""
    if digits is None:
        d = getattr(x, "digits", None)
        if d is None:
            return [4] * 9
        if isinstance(d, dict):      # rma_mv stores R's full named vector (est, se, test, pval, ci, var, sevar, fit, het)
            return list(_get_digits(d).values())
        return list(np.broadcast_to(np.asarray(d), (9,))) if np.ndim(d) == 0 else list(d)
    if isinstance(digits, dict):     # a named (partial) vector, as R accepts: the other fields keep the model's digits
        return list(_get_digits(dict(zip(_DIGIT_NAMES, _digits(x, None))), digits).values())
    return [digits if np.ndim(digits) == 0 else digits[0]] * 9     # R: an unnamed vector means its first element


def _psort(lb, ub):
    lb, ub = np.array(lb, dtype=float), np.array(ub, dtype=float)
    sw = lb > ub
    lb[sw], ub[sw] = ub[sw], lb[sw].copy()
    return lb, ub


def _chol2inv(A):
    try:
        L = np.linalg.cholesky(A)
    except np.linalg.LinAlgError:    # R: chol2inv(chol(A)); the text of R's stop, with the same error class as before
        A = np.asarray(A)
        order = A.shape[0]
        for j in range(1, A.shape[0] + 1):
            try:
                np.linalg.cholesky(A[:j, :j])
            except np.linalg.LinAlgError:
                order = j
                break
        raise np.linalg.LinAlgError("error in evaluating the argument 'x' in selecting a method for function 'chol2inv': "
                                    "the leading minor of order %d is not positive" % order) from None
    Li = np.linalg.inv(L)
    return Li.T @ Li


def _chkpd(A, tol=None):
    ev = np.linalg.eigvalsh((A + A.T) / 2)
    return bool(np.all(ev >= (_EPS if tol is None else tol)))


def _r_order(v, decreasing=False):
    """R: base::order(v, decreasing=, na.last=NA) (stable; NAs removed)."""
    v = list(v)
    def isna(z):
        return z is None or (isinstance(z, float) and math.isnan(z))
    idx = [i for i in range(len(v)) if not isna(v[i])]
    return np.array(sorted(idx, key=lambda i: v[i], reverse=decreasing), dtype=int)


def _unique(v):
    seen, out = set(), []
    for z in v:
        if z not in seen:
            seen.add(z)
            out.append(z)
    return out


def _apply_transf(transf, targs, *vals):
    out = []
    for v in vals:
        if targs is None:
            out.append(np.array([transf(z) for z in v], dtype=float))
        else:
            out.append(np.array([transf(z, targs) for z in v], dtype=float))
    return out


def _subset_vec(v, subset):
    """R: .getsubset() for a variable of length k.all."""
    if subset is None:
        return np.asarray(v)
    return np.asarray(v)[np.asarray(subset)]


def _expandna(out, not_na, keys):
    for kk in keys:
        full = np.full(len(not_na), np.nan)
        n = int(np.sum(not_na))
        if len(out[kk]) and n % len(out[kk]):      # a trimfill() result of a fit with 'subset': R's x[i] <- value
            warnings.warn("number of items to replace is not a multiple of replacement length", MetaforWarning, stacklevel=4)
        full[not_na] = np.resize(out[kk], n)
        out[kk] = full
    return out


def _quiet(fun, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fun(*a, **kw)


def _is_uni(x):
    return isinstance(x, RmaUni) and not isinstance(x, (RmaMh, RmaMv))


# ---------------------------------------------------------------------------
# rma.mh / rma.peto: attach the table data R keeps in the object (outdat.f)
# ---------------------------------------------------------------------------

def _attach_outdat(fit, ai, bi, ci, di, n1i, n2i, data, subset, drop00, measure):
    def g(v):
        if isinstance(v, str):
            v = data[v]
        return None if v is None else np.asarray(v, dtype=float)
    ai, bi, ci, di, n1i, n2i = (g(v) for v in (ai, bi, ci, di, n1i, n2i))
    if bi is None and n1i is not None:
        bi = n1i - ai
    if di is None and n2i is not None:
        di = n2i - ci
    if subset is not None:
        ai, bi, ci, di = (v[np.asarray(subset)] for v in (ai, bi, ci, di))
    d2 = list(drop00) if isinstance(drop00, (list, tuple)) else [drop00, False]
    ai, bi, ci, di = ai.copy(), bi.copy(), ci.copy(), di.copy()
    if d2[1]:
        id00 = ((ai == 0) & (ci == 0)) | ((bi == 0) & (di == 0))
        for v in (ai, bi, ci, di):
            v[id00] = np.nan
    fit.outdat_f = dict(ai=ai, bi=bi, ci=ci, di=di)
    nn = fit.not_na
    out = {kk: vv[nn].copy() for kk, vv in fit.outdat_f.items()}
    # R: x$outdat holds the cells after the to[2]/add[2] adjustment
    add2, to2 = fit.add[1], fit.to[1]
    a, b, c, d = out["ai"], out["bi"], out["ci"], out["di"]
    if to2 == "all":
        a, b, c, d = a + add2, b + add2, c + add2, d + add2
    elif to2 == "only0":
        id0 = (a == 0) | (b == 0) | (c == 0) | (d == 0)
        a, b, c, d = a + add2 * id0, b + add2 * id0, c + add2 * id0, d + add2 * id0
    elif to2 == "if0all":
        if np.any((a == 0) | (b == 0) | (c == 0) | (d == 0)):
            a, b, c, d = a + add2, b + add2, c + add2, d + add2
    fit.outdat = dict(ai=a, bi=b, ci=c, di=d)
    fit.int_only = True
    if not hasattr(fit, "slab"):
        fit.slab = np.array([str(i) for i in fit.ids])
    fit.k_all = len(np.asarray(fit.not_na)) if subset is None else fit.k_all
    fit.subset_stored = subset
    fit.measure_stored = measure
    return fit


def rma_mh_stored(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, measure="OR", data=None, subset=None,
              add=0.5, to="only0", drop00=True, correct=True, level=95, **kw):
    """Pilot rma_mh() plus R's outdat.f / outdat (needed by leave1out / cumul / rstudent)."""
    fit = rma_mh(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, measure=measure, data=data, subset=subset, add=add,
                 to=to, drop00=drop00, correct=correct, level=level, **kw)
    fit.level_arg = level
    return _attach_outdat(fit, ai, bi, ci, di, n1i, n2i, data, subset, fit.drop00, measure)


def rma_peto_stored(ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, data=None, subset=None, add=0.5,
                to="only0", drop00=True, level=95, **kw):
    """Pilot rma_peto() plus R's outdat.f / outdat."""
    fit = rma_peto(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, data=data, subset=subset, add=add, to=to,
                   drop00=drop00, level=level, **kw)
    fit.level_arg = level
    return _attach_outdat(fit, ai, bi, ci, di, n1i, n2i, data, subset, fit.drop00, "PETO")


def _mh_refit(x, cells, keep, na="na.omit"):
    """Refit an rma.mh / rma.peto model on cells[keep] (R: subset=keep; subsetting comes first in R).
    Under na.fail R's refit stops on NA tables or NA yi/vi, so the refit counts as failed."""
    a = {kk: np.asarray(v)[keep] for kk, v in cells.items() if np.ndim(v)}     # scalar NA: a cell type not used
    r = _mh_refit0(x, a)
    if na == "na.fail" and (r.k != r.k_f or r.k_yi != r.k_f):
        raise ValueError("Missing values in tables or yi/vi.")
    return r


def _refit_level(x):
    """The confidence level to refit with: the user's `level` when rma_mh_stored() stored it, else the fit's own
    `level` (the public rma_mh() / rma_peto() store only alpha, e.g. 0.05, which rma_mh() takes as well)."""
    lv = getattr(x, "level_arg", None)
    return x.level if lv is None else lv


def _mh_refit0(x, a):
    if isinstance(x, RmaPeto):
        return _quiet(rma_peto, ai=a["ai"], bi=a["bi"], ci=a["ci"], di=a["di"], add=x.add, to=x.to, drop00=x.drop00,
                      level=_refit_level(x))
    if "x1i" in a:   # IRR / IRD: the fit holds event counts and person-times
        return _quiet(rma_mh, x1i=a["x1i"], x2i=a["x2i"], t1i=a["t1i"], t2i=a["t2i"], measure=x.measure, add=x.add,
                      to=x.to, drop00=x.drop00, correct=x.correct, level=_refit_level(x))
    return _quiet(rma_mh, ai=a["ai"], bi=a["bi"], ci=a["ci"], di=a["di"], measure=x.measure, add=x.add, to=x.to,
                  drop00=x.drop00, correct=x.correct, level=_refit_level(x))


def _need_outdat(x):
    if not hasattr(x, "outdat_f"):
        raise ValueError("Information needed to carry out a leave-one-out analysis is not available in the model "
                         "object (fit with rma_mh_stored() / rma_peto_stored()).")


# ---------------------------------------------------------------------------
# leave1out
# ---------------------------------------------------------------------------

def _is_missing(z):
    """R: is.na() for one element of a cluster variable (None, NaN, NaT, pandas NA)."""
    if z is None or type(z).__name__ in ("NAType", "NaTType"):
        return True
    if isinstance(z, (float, np.floating)):
        return math.isnan(z)
    return isinstance(z, (np.datetime64, np.timedelta64)) and bool(np.isnat(z))


def _cluster_arg(x, cluster):
    misscluster = cluster is None
    if misscluster:
        cl = np.arange(1, x.k_all + 1)
    else:
        if isinstance(cluster, str):     # R: 'cluster' is looked up in the data of the model
            d = getattr(x, "data", None)
            try:
                cluster = d[cluster]
            except (KeyError, IndexError, TypeError):
                raise ValueError("Cannot find the variable '%s' specified via 'cluster' in the data." % cluster) from None
        raw = np.asarray(cluster, dtype=object)     # None / NaN survive here (np.asarray() turns ['a', nan] into strings)
        cl = np.asarray(cluster)
        if cl.dtype.kind == "f" and cl.size and np.all(np.isfinite(cl)) and np.all(cl == np.round(cl)) and np.all(np.abs(cl) < 1e15):
            cl = cl.astype(np.int64)     # R labels a whole number 1, 2, 3 (as.character), not 1.0, 2.0, 3.0
    if len(cl) != x.k_all:
        raise ValueError("Length of the variable specified via 'cluster' (%d) does not match the length of the data (%d)."
                         % (len(cl), x.k_all))
    sub = getattr(x, "subset_stored", getattr(x, "subset", None))   # rma_mh() / rma_peto() keep the mask in 'subset'
    # R: if (anyNA(cluster.f)) stop(...), after the subset and before the rows with missing values are dropped
    if not misscluster and any(_is_missing(z) for z in _subset_vec(raw, sub)):
        raise ValueError("No missing values allowed in 'cluster' variable.")
    cl_f = _subset_vec(cl, sub)
    cl_nn = r_logical_index(cl_f, x.not_na)     # another length: a trimfill() result of a fit with 'subset' (see there)
    return misscluster, cl_f, cl_nn


def leave1out(x, cluster=None, digits=None, transf=None, targs=None, na_action=None, time=False, code1=None,
              code2=None, **ddd):
    """Leave-one-out analysis for a model without moderators.

    The model is refitted repeatedly, leaving out one study (or one cluster level) at a time, so that one can
    judge how strongly the pooled estimate and the heterogeneity statistics depend on each study.
    R: ``leave1out()``.

    Parameters
    ----------
    x : RmaUni, RmaMh or RmaPeto
        A fitted model from :func:`rma_uni` (equal- or random-effects, no moderators), :func:`rma_mh` or
        :func:`rma_peto`. For the last two, each refit uses the 2x2 tables stored in the fitted object.
    cluster : array_like, optional
        Clustering variable, with the same length as the data originally passed to the fitting function. If given,
        each level of the variable is left out in turn instead of each study. Subsetting and removal of missing
        values done in the original fit is applied to it automatically.
    digits : int, optional
        Number of decimal places for printing. If None, the value stored in ``x`` is used.
    transf : callable, optional
        Function applied to the estimates and the confidence interval bounds (e.g. ``np.exp``). The standard errors
        are then set to NaN. If None, no transformation is used.
    targs : optional
        Extra arguments for ``transf``.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).
    time : bool, default False
        Whether the elapsed time is printed when the function finishes, in R's format.
    code1, code2 : str, optional
        Python code (as a string) run once before the refitting loop (``code1``) and at the start of every pass of
        the loop (``code2``), for debugging and tracing, as in R. Both run in one shared namespace that holds
        ``x``, ``i`` (number of the current pass, counted from 1 as in R; 0 in ``code1``) and ``np``.

    Returns
    -------
    ListRma
        Fields ``estimate``, ``se``, ``zval``, ``pval``, ``ci_lb``, ``ci_ub``, ``Q``, ``Qp``, ``tau2`` (random-effects
        models only), ``I2``, ``H2`` and ``slab`` (labels of the left-out studies, prefixed with "-"). When the model
        used ``test`` "t", "knha" or "adhoc", ``zval`` is called ``tval``.

    Raises
    ------
    ValueError
        If ``x`` has moderators, has only one study, or is of an unsupported type.

    Notes
    -----
    A fit that is impossible after a deletion gives NaN for that row.

    References
    ----------
    Viechtbauer, W., & Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. *Research
    Synthesis Methods*, 1(2), 112-125.

    See Also
    --------
    cumul, influence, rstudent

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> loo = mf.leave1out(res)
    >>> np.round(loo.estimate, 3)
    array([0.197, 0.139, 0.229, 0.158, 0.132, 0.219, 0.166])
    >>> list(loo.slab[:3])
    [np.str_('-1'), np.str_('-2'), np.str_('-3')]
    >>> np.round(mf.leave1out(res, transf=np.exp).estimate, 3)
    array([1.218, 1.149, 1.257, 1.171, 1.141, 1.244, 1.181])
    >>> mf.leave1out(res, cluster=["a", "a", "b", "b", "c", "c", "c"]).slab.tolist()
    ['-a', '-b', '-c']

    A Mantel-Haenszel fit from 2x2 tables (log odds ratios):

    >>> mh = mf.rma_mh(ai=[4, 6, 3, 8, 5], bi=[16, 14, 17, 12, 15],
    ...                ci=[2, 5, 1, 6, 2], di=[18, 15, 19, 14, 18])
    >>> np.round(mf.leave1out(mh).estimate, 4)
    array([0.6133, 0.7848, 0.579 , 0.7294, 0.5498])
    """
    from ._print import warn_extra_args
    warn_extra_args(ddd)
    na = _na(na_action, x)
    mhp = isinstance(x, (RmaMh, RmaPeto))
    if not mhp and not _is_uni(x):
        raise ValueError("Method not available for objects of this class.")
    if not mhp and isinstance(x, RmaLs):
        raise ValueError("Method not available for objects of class \"rma.ls\".")
    if not x.int_only:
        raise ValueError("Method only applicable to models without moderators.")
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    if mhp:
        _need_outdat(x)
    dig = _digits(x, digits)
    misscluster, cl_f, cl = _cluster_arg(x, cluster)
    ids = _unique(list(cl))
    n = len(ids)
    if not misscluster:
        ids = sorted(ids)
    keys = ["beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "tau2", "I2", "H2"]
    cols = {c: np.full(n, np.nan) for c in keys}
    t_start = _time.perf_counter()
    ns = {"x": x, "i": 0, "np": np}
    _run_code(code1, ns)
    for i in range(n):
        ns["i"] = i + 1
        _run_code(code2, ns)
        keep = np.array([z != ids[i] for z in cl])
        try:
            if mhp:
                r = _mh_refit(x, x.outdat, keep, na)
            else:
                r = _quiet(rma_uni, x.yi, x.vi, weights=x.weights, intercept=True, method=x.method,
                           weighted=x.weighted, test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None,
                           control=x.control, subset=keep, skipr2=True)
        except Exception:
            continue
        cols["beta"][i], cols["se"][i] = float(np.ravel(r.beta)[0]), float(np.ravel(r.se)[0])
        cols["zval"][i], cols["pval"][i] = float(np.ravel(r.zval)[0]), float(np.ravel(r.pval)[0])
        cols["ci_lb"][i], cols["ci_ub"][i] = (float(np.ravel(r.ci_lb)[0]), float(np.ravel(r.ci_ub)[0])) if mhp else _exact_ci(r)
        cols["QE"][i], cols["QEp"][i] = r.QE, r.QEp
        if not mhp:
            cols["tau2"][i] = float(np.ravel(r.tau2)[0])
        cols["I2"][i], cols["H2"][i] = r.I2, r.H2
    beta, se, lb, ub = cols["beta"], cols["se"], cols["ci_lb"], cols["ci_ub"]
    tflag = False
    if mhp and transf is True and x.measure in ("OR", "RR", "IRR", "PETO"):
        transf = np.exp
    if callable(transf):
        beta, lb, ub = _apply_transf(transf, targs, beta, lb, ub)
        se = np.full(n, np.nan)
        tflag = True
    elif transf is True:
        tflag = True
    lb, ub = _psort(lb, ub)
    out = dict(estimate=beta, se=se, zval=cols["zval"], pval=cols["pval"], ci_lb=lb, ci_ub=ub, Q=cols["QE"],
               Qp=cols["QEp"])
    if not mhp:
        out["tau2"] = cols["tau2"]
    out["I2"], out["H2"] = cols["I2"], cols["H2"]
    slab = np.asarray(x.slab).astype(str)
    if na == "na.omit":
        out["slab"] = np.array(["-" + s for s in slab[np.asarray(x.not_na)]]) if misscluster else \
            np.array(["-%s" % s for s in ids])
    elif na in ("na.exclude", "na.pass"):
        if misscluster:
            out = _expandna(out, np.asarray(x.not_na), [kk for kk in out])
            out["slab"] = np.array(["-" + s for s in slab])
        else:
            out["slab"] = np.array(["-%s" % s for s in ids])
    # na.fail: R sets no slab and does not expand (quirk reproduced)
    if not mhp and x.test in ("knha", "adhoc", "t"):
        out = {("tval" if kk == "zval" else kk): v for kk, v in out.items()}
    if not mhp and x.method in ("FE", "EE", "CE"):
        out.pop("tau2")
    out["digits"] = dig
    out["transf"] = tflag
    if time:
        _print_time(_time.perf_counter() - t_start)
    return ListRma(**out)


# ---------------------------------------------------------------------------
# cumul
# ---------------------------------------------------------------------------

def _cumul_data(x, sub, o, show):
    """R: the rows of the data frame given to the fit, subsetted, put in the order of the cumulative analysis and
    reduced to the rows shown; None when the fit was made without a data frame."""
    d = getattr(x, "data", None)
    if d is None:
        return None
    try:
        import pandas as pd
        if not isinstance(d, pd.DataFrame):
            d = pd.DataFrame(d)
    except Exception:
        # without pandas: a dict of columns stays a dict of columns, with the same rows picked; an escalc object or
        # another data frame of this package (to_dict()) is read as its columns, and a single value is repeated for
        # every row (as pandas does with a dict)
        try:
            if not isinstance(d, dict):
                d = d.to_dict()
            cols = {kk: np.asarray(v.as_list() if hasattr(v, "as_list") else v) for kk, v in d.items()}
            n = max([len(v) for v in cols.values() if v.ndim == 1], default=1)
            cols = {kk: (np.repeat(v, n) if v.ndim == 0 else v) for kk, v in cols.items()}
            if sub is not None:
                cols = {kk: v[np.asarray(sub)] for kk, v in cols.items()}
            return {kk: v[np.asarray(o)][np.flatnonzero(show)] for kk, v in cols.items()}
        except Exception:
            return None
    if sub is not None:
        sub = np.asarray(sub)
        d = d.iloc[np.flatnonzero(sub)] if sub.dtype == bool else d.iloc[sub]
    return d.iloc[np.asarray(o)].iloc[np.flatnonzero(show)]


def cumul(x, order=None, digits=None, transf=None, targs=None, collapse=False, decreasing=False, na_action=None,
          time=False, code1=None, code2=None, **ddd):
    """Cumulative meta-analysis for a model without moderators.

    Given k estimates, k meta-analyses are run: first with only the first estimate, then with the first two, and
    so on until all are included. Usually the estimates are ordered chronologically, to show how the evidence
    accumulates. R: ``cumul()``.

    Parameters
    ----------
    x : RmaUni, RmaMh or RmaPeto
        A fitted model from :func:`rma_uni` (no moderators), :func:`rma_mh` or :func:`rma_peto`. For the last two,
        each refit uses the 2x2 tables stored in the fitted object.
    order : array_like, optional
        Variable that defines the order in which estimates are added, with the same length as the data originally
        passed to the fitting function. Subsetting and removal of missing values done in the original fit is applied
        to it automatically. If None, the original order of the data is used.
    digits : int, optional
        Number of decimal places for printing. If None, the value stored in ``x`` is used.
    transf : callable, optional
        Function applied to the estimates and interval bounds (e.g. ``np.exp``). The standard errors are then set to
        NaN. If None, no transformation is used.
    targs : optional
        Extra arguments for ``transf``.
    collapse : bool, default False
        If True and ``order`` is given, estimates with the same value of ``order`` are added at the same time.
    decreasing : bool, default False
        If True, sort ``order`` in decreasing instead of increasing order.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).
    time : bool, default False
        Whether the elapsed time is printed when the function finishes, in R's format.
    code1, code2 : str, optional
        Python code (as a string) run once before the refitting loop (``code1``) and at the start of every pass of
        the loop (``code2``), for debugging and tracing, as in R. Both run in one shared namespace that holds
        ``x``, ``i`` (number of the current pass, counted from 1 as in R; 0 in ``code1``) and ``np``.

    Returns
    -------
    ListRma
        Fields ``k`` (number of estimates included), ``estimate``, ``se``, ``zval``, ``pval``, ``ci_lb``, ``ci_ub``,
        ``Q``, ``Qp``, ``tau2`` (random-effects models only), ``I2``, ``H2``, ``slab``, ``order`` and others. When the
        model used ``test`` "t", "knha" or "adhoc", ``zval`` is called ``tval``.

    Raises
    ------
    ValueError
        If ``x`` has moderators or ``order`` has the wrong length.

    References
    ----------
    Chalmers, T. C., & Lau, J. (1993). Meta-analytic stimulus for changes in clinical trials. *Statistical Methods in
    Medical Research*, 2(2), 161-172.

    Lau, J., Schmid, C. H., & Chalmers, T. C. (1995). Cumulative meta-analysis of clinical trials builds evidence for
    exemplary medical care. *Journal of Clinical Epidemiology*, 48(1), 45-57.

    See Also
    --------
    leave1out, forest

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> np.round(mf.cumul(res).estimate, 3)
    array([0.12 , 0.255, 0.093, 0.144, 0.215, 0.166, 0.176])
    >>> year = [2001, 1999, 2000, 2003, 2002, 2005, 2004]
    >>> cm = mf.cumul(res, order=year)
    >>> cm.slab.tolist()
    [2, 3, 1, 5, 4, 7, 6]
    >>> np.round(cm.estimate, 3)
    array([0.45 , 0.102, 0.093, 0.196, 0.215, 0.219, 0.176])
    """
    from ._print import warn_extra_args
    warn_extra_args(ddd)
    na = _na(na_action, x)
    mhp = isinstance(x, (RmaMh, RmaPeto))
    if type(x).__name__ == "RmaGlmm":   # R has no cumul() method for rma.glmm
        raise TypeError("no applicable method for 'cumul' applied to an object of class \"c('rma.glmm', 'rma')\"")
    if not mhp and not _is_uni(x):
        raise ValueError("Method not available for objects of this class.")
    if not mhp:   # R: .chkclass(class(x), must="rma.uni", notav=...)
        from .plot_common import chkclass
        chkclass(x, must="rma.uni", notav=("robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    not_na_f = np.asarray(x.not_na)
    if na == "na.fail" and not not_na_f.all():
        raise ValueError("Missing values in data.")
    if not mhp and not x.int_only:
        raise ValueError("Method only applicable to models without moderators.")
    if mhp:
        _need_outdat(x)
    dig = _digits(x, digits)
    if order is None:
        orvar = np.arange(1, x.k_all + 1)
        collapse = False
    else:
        if isinstance(order, str) and getattr(x, "data", None) is not None and order in x.data:
            order = x.data[order]          # R: 'order' is evaluated within the 'data' the model was fit with
        orvar = np.atleast_1d(np.asarray(order))
        if len(orvar) != x.k_all:
            raise ValueError("Length of the 'order' argument (%d) does not correspond to the size of the original dataset (%d)."
                             % (len(orvar), x.k_all))
    sub = getattr(x, "subset_stored", getattr(x, "subset", None))   # rma_mh() / rma_peto() keep the mask in 'subset'
    orvar = _subset_vec(orvar, sub)
    o = _r_order(orvar, decreasing)
    if len(orvar) > len(not_na_f):     # R: a trimfill() result of a fit with 'subset'; if (!not.na[i]) with NA
        raise ValueError("missing value where TRUE/FALSE needed")
    not_na = not_na_f[o]
    slab = np.asarray(x.slab)[o]   # R: the study labels as stored (integers 1..k when no slab was given)
    ids = np.asarray(x.ids)[o]
    orvar = orvar[o]
    if mhp:
        cells = {kk: np.asarray(v)[o] for kk, v in x.outdat_f.items()}
    else:
        yi, vi = np.asarray(x.yi_f)[o], np.asarray(x.vi_f)[o]
        wts = None if x.weights_f is None else np.asarray(x.weights_f)[o]
    uorvar = _unique(list(orvar)) if collapse else list(orvar)
    ko = len(uorvar)
    keys = ["k", "beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "tau2", "I2", "H2"]
    cols = {c: np.full(ko, np.nan) for c in keys}
    show = np.ones(ko, dtype=bool)
    orl = list(orvar)
    t_start = _time.perf_counter()
    ns = {"x": x, "i": 0, "np": np}
    _run_code(code1, ns)
    for i in range(ko):
        ns["i"] = i + 1
        _run_code(code2, ns)
        if collapse:
            here = np.array([z == uorvar[i] for z in orl])
            if not not_na[here].any():
                if na == "na.omit":
                    show[i] = False
                continue
            incl = np.array([z in uorvar[:i + 1] for z in orl])
        else:
            if not not_na[i]:
                if na == "na.omit":
                    show[i] = False
                continue
            incl = np.arange(len(orl)) <= i
        try:
            if mhp:
                r = _mh_refit(x, cells, incl, na)
            else:
                r = _quiet(rma_uni, yi, vi, weights=wts, intercept=True, method=x.method, weighted=x.weighted,
                           test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None, control=x.control,
                           subset=incl)
        except Exception:
            continue
        cols["k"][i] = r.k
        cols["beta"][i], cols["se"][i] = float(np.ravel(r.beta)[0]), float(np.ravel(r.se)[0])
        cols["zval"][i], cols["pval"][i] = float(np.ravel(r.zval)[0]), float(np.ravel(r.pval)[0])
        cols["ci_lb"][i], cols["ci_ub"][i] = (float(np.ravel(r.ci_lb)[0]), float(np.ravel(r.ci_ub)[0])) if mhp else _exact_ci(r)
        cols["QE"][i], cols["QEp"][i] = r.QE, r.QEp
        if not mhp:
            cols["tau2"][i] = float(np.ravel(r.tau2)[0])
        cols["I2"][i], cols["H2"][i] = r.I2, r.H2
    beta, se, lb, ub = cols["beta"], cols["se"], cols["ci_lb"], cols["ci_ub"]
    tflag = False
    if mhp and transf is True and x.measure in ("OR", "RR", "IRR", "PETO"):
        transf = np.exp
    if callable(transf):
        beta, lb, ub = _apply_transf(transf, targs, beta, lb, ub)
        se = np.full(ko, np.nan)
        tflag = True
    elif transf is True:
        tflag = True
    lb, ub = _psort(lb, ub)
    s = show
    out = dict(k=cols["k"][s], estimate=beta[s], se=se[s], zval=cols["zval"][s], pval=cols["pval"][s], ci_lb=lb[s],
               ci_ub=ub[s], Q=cols["QE"][s], Qp=cols["QEp"][s])
    if not mhp:
        out["tau2"] = cols["tau2"][s]
    out["I2"], out["H2"] = cols["I2"][s], cols["H2"][s]
    if collapse:
        out["slab"] = np.array(uorvar, dtype=object)[s]
        out["slab_null"] = False
    else:
        out["slab"] = slab[s]
        out["ids"] = ids[s]
        _d = _cumul_data(x, sub, o, s)   # R: out$data <- data[show, , drop = FALSE]
        if _d is not None:
            out["data"] = _d
        out["slab_null"] = getattr(x, "slab_null", True)
    out["order"] = np.array(uorvar, dtype=object)[s]
    if not mhp and x.test in ("knha", "adhoc", "t"):
        out = {("tval" if kk == "zval" else kk): v for kk, v in out.items()}
    if not mhp and x.method in ("FE", "EE", "CE"):
        out.pop("tau2")
    out["digits"] = dig
    out["transf"] = tflag
    out["level"] = x.level
    out["test"] = x.test
    if not tflag:
        out["measure"] = x.measure
    if time:
        _print_time(_time.perf_counter() - t_start)
    return _CumulList(**out)


# ---------------------------------------------------------------------------
# rma.uni: hatvalues, weights, rstandard, influence (+ rstudent / cooks.distance / dfbetas)
# ---------------------------------------------------------------------------

def _hat_uni(x):
    if x.weighted:
        if x.weights is None:
            W = np.diag(1 / (x.vi + x.tau2))
            H = x.X @ _invcalc(x.X, W, x.k) @ x.X.T @ W
        else:
            A = np.diag(x.weights)
            H = x.X @ _invcalc(x.X, A, x.k) @ x.X.T @ A
    else:
        H = x.X @ (_invcalc(x.X, np.eye(x.k), x.k) @ x.X.T)
    return H


def _hat_mv(x):
    if x.W is None:
        W = _chol2inv(x.M)
        st = _chol2inv(x.X.T @ W @ x.X)
        return x.X @ st @ x.X.T @ W
    A = x.W
    st = _chol2inv(x.X.T @ A @ x.X)
    return x.X @ st @ x.X.T @ A


def _pad_vec(v, not_na, na, msg="Missing values in results."):
    full = np.full(len(not_na), np.nan)
    full[not_na] = v
    if na == "na.fail" and not not_na.all():
        raise ValueError(msg)
    return full[not_na] if na == "na.omit" else full


def _pad_mat(M, not_na, na):
    n = len(not_na)
    full = np.full((n, n), np.nan)
    full[np.ix_(not_na, not_na)] = M
    if na == "na.fail" and not not_na.all():
        raise ValueError("Missing values in results.")
    return full[np.ix_(not_na, not_na)] if na == "na.omit" else full


def _named_mat(x, M, not_na, na):
    """R gives a per-study matrix the study labels as row and column names (kept in the ``names`` attribute)."""
    slab = np.asarray(x.slab)
    return _with_dimnames(M, slab[not_na] if na == "na.omit" else slab)


def hatvalues(x, type="diagonal", na_action=None):
    """Diagonal or full hat matrix of a fitted model.

    The hat values show how much each estimate pulls the fitted values towards itself. R: ``hatvalues()``.

    Parameters
    ----------
    x : RmaUni or RmaMv
        A fitted model from :func:`rma_uni` or :func:`rma_mv`.
    type : {"diagonal", "matrix"}, default "diagonal"
        Return only the diagonal of the hat matrix or the whole matrix.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).

    Returns
    -------
    NamedVec or numpy.ndarray
        The diagonal hat values (a vector named by the study labels, as in R) or the hat matrix (its ``names``
        attribute holds the study labels).

    Notes
    -----
    Without moderators, hat values and the weights from :func:`weights` agree up to scaling; with moderators
    they differ.

    See Also
    --------
    weights, influence

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> np.round(mf.hatvalues(res), 4)
    array([0.1464, 0.1114, 0.1738, 0.1265, 0.0819, 0.2137, 0.1464])
    >>> mf.hatvalues(res, type="matrix").shape
    (7, 7)
    """
    na = _na(na_action, x)
    if type not in ("diagonal", "matrix"):
        raise ValueError("'arg' should be one of “diagonal”, “matrix”")
    H = _hat_mv(x) if isinstance(x, RmaMv) else _hat_uni(x)
    nn = np.asarray(x.not_na)
    if type == "diagonal":
        hii = np.full(len(nn), np.nan)
        hii[nn] = np.diag(H)
        hii[hii > 1 - 10 * _EPS] = 1.0
        if na == "na.fail" and not nn.all():
            raise ValueError("Missing values in results.")
        return _named(x, hii[nn] if na == "na.omit" else hii)
    return _named_mat(x, _pad_mat(H, nn, na), nn, na)


def weights(x, type="diagonal", na_action=None):
    """Weights given to the estimates when fitting a model.

    Covers :func:`rma_uni` fits and, through the same ``metafor.weights`` entry point, :func:`rma_mh` and
    :func:`rma_peto` fits. R: ``weights()``.

    Parameters
    ----------
    x : RmaUni, RmaMh or RmaPeto
        A fitted model.
    type : {"diagonal", "matrix"}, default "diagonal"
        Return only the diagonal of the weight matrix or the whole matrix.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).

    Returns
    -------
    NamedVec or numpy.ndarray
        With ``type="diagonal"``, the weights in percent (they add up to 100), named by the study labels as in R.
        With ``type="matrix"``, the weight matrix, which is always diagonal for these model types (its ``names``
        attribute holds the study labels).

    Notes
    -----
    For a random-effects fit the weights are proportional to ``1 / (vi + tau2)``; for an equal-effects fit to
    ``1 / vi``. Unweighted fits give every study the weight 1/k.

    See Also
    --------
    hatvalues, influence

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> w = mf.weights(res)
    >>> np.round(w, 2)
    array([14.64, 11.14, 17.38, 12.65,  8.19, 21.37, 14.64])
    >>> round(float(w.sum()), 6)
    100.0
    >>> mf.weights(res, type="matrix").shape
    (7, 7)
    """
    na = _na(na_action, x)
    if type not in ("diagonal", "matrix"):
        raise ValueError("'arg' should be one of “diagonal”, “matrix”")
    if x.weighted:
        W = np.diag(1 / (x.vi + x.tau2)) if x.weights is None else np.diag(x.weights)
    else:
        W = np.diag(np.full(x.k, 1 / x.k))
    nn = np.asarray(x.not_na)
    if type == "diagonal":
        wi = np.diag(W)
        return _named(x, _pad_vec(wi / wi.sum() * 100, nn, na, "Missing values in weights."))
    return _named_mat(x, _pad_mat(W, nn, na), nn, na)


def _out3(resid, se, z, x, na, mask_name="not_na"):
    nn = np.asarray(getattr(x, mask_name))
    slab = np.asarray(x.slab)    # R keeps the type of x$slab (integers when no labels were given)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    if na == "na.omit":
        return dict(resid=resid[nn], se=se[nn], z=z[nn], slab=slab[nn])
    return dict(resid=resid, se=se, z=z, slab=slab)


@_r_linalg
def rstandard(x, type="marginal", cluster=None, digits=None, na_action=None):
    """Internally standardized residuals.

    The observed residuals divided by their standard errors. Large absolute values suggest a study that does not
    fit the model (a possible outlier). For :func:`rma_mh` and :func:`rma_peto` fits these are Pearson
    (semi-standardized) residuals. R: ``rstandard()``.

    Parameters
    ----------
    x : RmaUni, RmaMh, RmaPeto or RmaMv
        A fitted model.
    type : {"marginal", "conditional"}, default "marginal"
        Only for :func:`rma_uni` fits. "marginal" gives the observed minus fitted values; "conditional" gives the
        deviations from the best linear unbiased predictions (BLUPs) of the study-specific true effects. The
        conditional type is not available for models with custom weights or unweighted fits.
    cluster : array_like, optional
        Only for :func:`rma_mv` fits. Clustering variable used to also compute cluster-level multivariate
        standardized residuals. Subsetting and removal of missing values done in the original fit is applied to it.
    digits : int, optional
        Number of decimal places for printing. If None, the value stored in ``x`` is used.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).

    Returns
    -------
    ListRma
        Fields ``resid`` (observed residuals), ``se``, ``z`` (standardized residuals) and ``slab``. For
        :func:`rma_mv` with ``cluster``, the cluster-level results (``X2`` and ``k``) are returned as well.

    Raises
    ------
    ValueError
        If ``type`` is not one of the allowed values, or conditional residuals are requested for a model with
        non-standard weights.

    Notes
    -----
    If a study fits the model, its standardized residual follows (asymptotically) a standard normal distribution.
    See :func:`rstudent` for the externally standardized version.

    For an equal- or random-effects model fitted with the usual inverse-variance weights, the conditional
    residual equals the marginal residual times ``vi / (vi + tau2)``, and its standard error shrinks by the same
    factor. The conditional and marginal ``z`` values are therefore identical (as in R); only ``resid`` and
    ``se`` differ.

    See Also
    --------
    rstudent, influence

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> r = mf.rstandard(res)
    >>> np.round(r.z, 3)
    array([-0.242,  1.004, -1.789,  0.606,  1.343, -0.683,  0.445])
    >>> r.slab.tolist()
    [1, 2, 3, 4, 5, 6, 7]
    """
    na = _na(na_action, x)
    dig = _digits(x, digits)
    if isinstance(x, RmaMv):
        return _rstandard_mv(x, cluster, na, dig)
    if isinstance(x, (RmaMh, RmaPeto)):
        resid = np.asarray(x.yi_f) - float(np.ravel(x.beta)[0])
        resid = np.where(np.abs(resid) < 100 * _EPS, 0.0, resid)
        seresid = np.sqrt(np.asarray(x.vi_f))
        out = _out3(resid, seresid, resid / seresid, x, na, "not_na_yivi")
        out["digits"] = dig
        return ListRma(**out)
    if type not in ("marginal", "conditional"):
        raise ValueError("'arg' should be one of “marginal”, “conditional”")
    if type == "conditional" and (x.weights is not None or not x.weighted):
        raise ValueError("Extraction of conditional residuals not available for models with non-standard weights.")
    H = _hat_uni(x)
    ImH = np.eye(x.k) - H
    if type == "marginal":
        ei = x.yi - x.X @ x.beta
        ei = np.where(np.abs(ei) < 100 * _EPS, 0.0, ei)
        sei = np.sqrt(np.diag(ImH @ x.M @ ImH.T))
    else:
        li = x.tau2 / (x.tau2 + x.vi)
        pred = np.array([li[i] * x.yi[i] + (1 - li[i]) * float(x.X[i] @ x.beta) for i in range(x.k)])
        ei = x.yi - pred
        sei = np.sqrt(x.vi ** 2 * 1 / (x.vi + x.tau2) * (1 - np.diag(H)))
    nn = np.asarray(x.not_na)
    full = [np.full(x.k_f, np.nan) for _ in range(3)]
    with np.errstate(divide="ignore", invalid="ignore"):      # k = 1: 0/0 is NaN without a warning in R
        full[0][nn], full[1][nn], full[2][nn] = ei, sei, ei / sei
    out = _out3(full[0], full[1], full[2], x, na)
    out["digits"] = dig
    return ListRma(**out)


def _progbar_step(i, n, width=50):
    """Text progress bar on standard output (R: pbapply::setpb with the default text bar)."""
    done = int(round(width * i / n))
    sys.stdout.write("\r  |%s%s| %3d%%" % ("=" * done, " " * (width - done), int(round(100 * i / n))))
    sys.stdout.flush()


def _qt_upper_exact(p, df):
    """Upper-tail t quantile, equal to R's qt(p, df, lower.tail=FALSE) (scipy's quantile is inexact, see qt_exact)."""
    from ._rhelp import qt_exact
    return qt_exact(p, df, lower_tail=False)


def _exact_ci(r):
    """Confidence limits of a refitted intercept-only rma_uni object with R's t quantile (see _qt_upper_exact)."""
    lb, ub = float(np.ravel(r.ci_lb)[0]), float(np.ravel(r.ci_ub)[0])
    if getattr(r, "test", None) in ("knha", "adhoc", "t") and getattr(r, "ddf", np.nan) > 0:
        beta, se = float(np.ravel(r.beta)[0]), float(np.ravel(r.se)[0])
        crit = _qt_upper_exact(r.level / 2, r.ddf)
        if math.isfinite(crit):
            lb, ub = beta - crit * se, beta + crit * se
    return lb, ub


def _print_time(x):
    """R's .print.time(): a blank line, then 'Processing time: H hours, M minutes, S seconds' (x in seconds)."""
    def num(v):
        return ("%.15g" % v)
    hours = math.floor(x / 60 / 60)
    minutes = math.floor(x / 60) - hours * 60
    # R's round(): a value halfway between two candidates in double arithmetic goes to the even one (0.165 gives
    # 0.16), which a correctly rounded decimal conversion (Python's round(), 0.17) does not reproduce
    seconds = _r_round(x - minutes * 60 - hours * 60 * 60, 0 if x > 60 else 2)
    if seconds == int(seconds):
        seconds = int(seconds)
    msg = "Processing time: %s %s %s %s %s %s" % (
        num(hours), "hours," if (hours == 0 or hours > 1) else "hour,",
        num(minutes), "minutes," if (minutes == 0 or minutes > 1) else "minute,",
        num(seconds), "seconds" if (x < 60 or seconds == 0 or seconds > 1) else "second")
    sys.stdout.write("\n" + msg + "\n")
    sys.stdout.flush()


def _run_code(code, ns):
    """R: eval(expr = parse(text = code)).  The code runs in the namespace ``ns`` (a dict shared by code1 and
    code2, so that names set in code1 are visible in code2)."""
    if code is not None:
        if not isinstance(code, str):
            raise ValueError("Arguments 'code1' and 'code2' must be strings of Python code.")
        exec(compile(code, "<code>", "exec"), ns)


@_r_linalg
def influence(x, btt=None, digits=None, measure="all", na_action=None, progbar=False, time=False, code1=None,
              code2=None, **ddd):
    """Leave-one-out influence diagnostics for a model fitted with ``rma_uni``.

    For each study, the model is refitted without that study and several diagnostics are computed: the externally
    standardized residual, DFFITS, Cook's distance, the covariance ratio, the leave-one-out amount of residual
    heterogeneity (tau^2) and heterogeneity test statistic (QE), DFBETAS, the hat value and the weight (in percent).
    R: ``influence()``.

    Parameters
    ----------
    x : RmaUni
        A fitted model from :func:`rma_uni`.
    btt : int, array_like or str, optional
        Which model coefficients are used when computing Cook's distance and the covariance ratio. If None, all
        coefficients are used.
    digits : int, optional
        Number of decimal places for printing. If None, the value stored in ``x`` is used.
    measure : str, default "all"
        "all" returns the full result. "rstudent", "cooks.distance" or "dfbetas" return only that diagnostic
        (this is how :func:`rstudent`, :func:`cooks_distance` and :func:`dfbetas` call it).
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).
    progbar : bool, default False
        Whether a text progress bar is shown on standard output while the k leave-one-out models are fitted.
    time : bool, default False
        Whether the elapsed time is printed when the function finishes, in R's format (a blank line, then
        ``Processing time: 0 hours, 0 minutes, 0.1 seconds``).
    code1, code2 : str, optional
        Python code (as a string) run once before the leave-one-out loop (``code1``) and at the start of every
        pass of the loop (``code2``), for debugging and tracing, as in R's ``influence()``. Both run in one
        shared namespace that holds ``x``, ``k`` (number of studies), ``i`` (number of the study being deleted,
        counted from 1 as in R; in ``code1`` it is 0) and ``np``.
    **ddd
        Any other argument is disregarded with a warning, as R does with unknown arguments in ``...``.

    Returns
    -------
    ListRma
        Fields ``inf`` (a ListRma with ``rstudent``, ``dffits``, ``cook_d``, ``cov_r``, ``tau2_del``, ``QE_del``,
        ``hat``, ``weight``, ``inf`` (an asterisk for influential cases) and ``slab``), ``dfbs`` (a ListRma with the
        DFBETAS values, one column per coefficient), ``is_infl`` (1 for influential cases, 0 otherwise, NaN if
        undetermined), ``ids``, ``not_na``, ``tau2``, ``QE``, ``k``, ``p``, ``m`` and ``digits``.

    Raises
    ------
    ValueError
        If ``x`` is not an :func:`rma_uni` fit (or is a location-scale model), or has only one study.

    Notes
    -----
    A case counts as influential if at least one of these holds: the absolute DFFITS value exceeds
    ``3 * sqrt(p / (k - p))``; the lower tail area of a chi-square distribution with p degrees of freedom cut off
    by Cook's distance exceeds 50%; the hat value exceeds ``3 * p / k``; or any DFBETAS value exceeds 1. These
    cut-offs are somewhat arbitrary, so use substantive judgment.

    The model is refitted k times, which can take a moment for large k. If the model cannot be fitted after a
    deletion, that case gets NaN.

    References
    ----------
    Viechtbauer, W., & Cheung, M. W.-L. (2010). Outlier and influence diagnostics for meta-analysis. *Research
    Synthesis Methods*, 1(2), 112-125.

    See Also
    --------
    rstudent, cooks_distance, dfbetas, hatvalues, leave1out

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> infl = mf.influence(res)
    >>> np.round(infl.inf.cook_d, 3)
    array([0.047, 0.152, 0.294, 0.036, 0.211, 0.193, 0.011])
    >>> np.round(infl.inf.hat, 4)
    array([0.1464, 0.1114, 0.1738, 0.1265, 0.0819, 0.2137, 0.1464])
    >>> infl.is_infl.tolist()
    [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    """
    na = _na(na_action, x)
    t_start = _time.perf_counter()
    if not _is_uni(x) or isinstance(x, RmaLs):
        raise ValueError("Method not available for objects of this class.")
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    if ddd:      # R: .chkdots(): other arguments are disregarded with a warning
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(ddd) > 1 else " ",
                                                             ", ".join("'%s'" % a for a in ddd)), MetaforWarning)
    k, p = x.k, x.p
    bt = [b - 1 for b in _set_btt(btt, p, False, x.X_names)]
    m = len(bt)
    dig = _digits(x, digits)
    nan = lambda: np.full(k, np.nan)  # noqa: E731
    tau2_del, delpred, vdelpred, s2w_del, QE_del, dffits, cook_d, cov_r = (nan() for _ in range(8))
    dfbs = np.full((k, p), np.nan)
    beta = np.ravel(x.beta)
    pred_full = x.X @ beta
    svb = _chol2inv(x.vb[np.ix_(bt, bt)])
    H = A = stXAX = stXX = None
    if x.weighted:
        if x.weights is not None:
            A = np.diag(x.weights)
            stXAX = _invcalc(x.X, A, k)
            H = x.X @ stXAX @ x.X.T @ A
    else:
        stXX = _invcalc(x.X, np.eye(k), k)
        H = x.X @ stXX @ x.X.T
    hat = np.diag(_hat_uni(x)).copy()
    hat[hat > 1 - 10 * _EPS] = 1.0
    ns = {"x": x, "k": k, "i": 0, "np": np}
    _run_code(code1, ns)
    for i in range(k):
        if progbar:
            _progbar_step(i + 1, k)
        ns["i"] = i + 1
        _run_code(code2, ns)
        keep = np.arange(k) != i
        try:
            res = _quiet(rma_uni, x.yi, x.vi, weights=x.weights, mods=x.X, intercept=False, method=x.method,
                         weighted=x.weighted, test=x.test, level=x.level, tau2=x.tau2 if x.tau2_fix else None,
                         control=x.control, subset=keep, skipr2=True)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        rb = np.ravel(res.beta)
        tau2_del[i] = float(np.ravel(res.tau2)[0])
        QE_del[i] = res.QE
        Xi = x.X[i]
        delpred[i] = Xi @ rb
        vdelpred[i] = Xi @ res.vb @ Xi
        s2w_del[i] = res.s2w
        if x.weighted and x.weights is None:
            dffits[i] = (pred_full[i] - delpred[i]) / math.sqrt(res.s2w * hat[i] * (tau2_del[i] + x.vi[i]))
        else:
            d = np.diag(H @ np.diag(tau2_del[i] + x.vi) @ H.T)
            dffits[i] = (pred_full[i] - delpred[i]) / np.sqrt(res.s2w * d)[i]
        if x.weighted:
            if x.weights is None:
                vb_del = _invcalc(x.X, np.diag(1 / (x.vi + tau2_del[i])), k)
            else:
                vb_del = (stXAX @ x.X.T) @ A @ np.diag(x.vi + tau2_del[i]) @ A @ x.X @ stXAX
        else:
            vb_del = (stXX @ x.X.T) @ np.diag(x.vi + tau2_del[i]) @ x.X @ stXX
        dfbs[i] = (beta - rb) / np.sqrt(res.s2w * np.diag(vb_del))
        dfb = (beta - rb)[bt]
        cook_d[i] = float(dfb @ svb @ dfb)
        cov_r[i] = np.linalg.det(res.vb[np.ix_(bt, bt)]) / np.linalg.det(x.vb[np.ix_(bt, bt)])
    if progbar:
        sys.stdout.write("\n")
        sys.stdout.flush()
    resid = x.yi - delpred
    resid = np.where(np.abs(resid) < 100 * _EPS, 0.0, resid)
    seresid = np.sqrt(x.vi * s2w_del + vdelpred + tau2_del * s2w_del)
    stresid = resid / seresid
    wi = np.diag(np.diag(1 / (x.vi + x.tau2)) if (x.weighted and x.weights is None) else
                 (np.diag(x.weights) if x.weighted else np.diag(np.full(k, 1 / k))))
    weight = wi / wi.sum() * 100
    nn = np.asarray(x.not_na)
    kf = x.k_f
    names = ["rstudent", "dffits", "cook_d", "cov_r", "tau2_del", "QE_del", "hat", "weight"]
    vals = [stresid, dffits, cook_d, cov_r, tau2_del, QE_del, hat, weight]
    inf = {}
    for nm, v in zip(names, vals):
        f = np.full(kf, np.nan)
        f[nn] = v
        inf[nm] = f
    dfbs_f = np.full((kf, p), np.nan)
    dfbs_f[nn] = dfbs
    dffits_cut = 3 * math.sqrt(p / (k - p)) if k > p else np.inf    # R: sqrt(p/0) is Inf when k equals p
    with np.errstate(invalid="ignore"):
        is_infl = ((np.abs(inf["dffits"]) > dffits_cut) | (stats.chi2.cdf(inf["cook_d"], m) > 0.50)
                   | (inf["hat"] > 3 * p / k) | np.any(np.abs(dfbs_f) > 1, axis=1))
    # R: NA | TRUE is TRUE, NA | FALSE is NA; here NaN comparisons are False, so rebuild R's NA pattern
    anyna = np.isnan(np.column_stack([inf["dffits"], inf["cook_d"], inf["hat"], dfbs_f])).any(axis=1)
    is_infl_r = np.where(is_infl, 1.0, np.where(anyna, np.nan, 0.0))
    star = np.where(is_infl_r == 1.0, "*", "")
    slab = np.asarray(x.slab)    # R keeps the type of x$slab (integers when no labels were given)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    sel = nn if na == "na.omit" else np.ones(kf, dtype=bool)
    infd = {nm: inf[nm][sel] for nm in names}
    infd.update(inf=star[sel], slab=slab[sel], digits=dig)
    dfbsd = {n: dfbs_f[sel, j] for j, n in enumerate(x.X_names)}
    dfbsd.update(slab=slab[sel], digits=dig)
    out = ListRma(inf=ListRma(**infd), dfbs=ListRma(**dfbsd), ids=np.asarray(x.ids)[sel], not_na=nn[sel],
                  is_infl=is_infl_r[sel], tau2=x.tau2, QE=x.QE, k=k, p=p, m=m, digits=dig)
    if time:
        _print_time(_time.perf_counter() - t_start)
    if measure == "cooks.distance":
        return _named(x, out.inf.cook_d)    # R: a vector named by the study labels
    if measure == "dfbetas":
        return out.dfbs
    if measure == "rstudent":
        if na == "na.omit":
            rf, sf, zf = resid, seresid, stresid
        else:
            rf, sf, zf = (np.full(kf, np.nan) for _ in range(3))
            rf[nn], sf[nn], zf[nn] = resid, seresid, stresid
        return ListRma(resid=rf, se=sf, z=zf, slab=out.inf.slab, digits=dig)
    return out


def _rstudent_mh(x, na, dig):
    _need_outdat(x)
    kf = x.k_f
    delpred, vdelpred = np.full(kf, np.nan), np.full(kf, np.nan)
    nn = np.asarray(x.not_na)
    for i in range(kf):
        if not nn[i]:
            continue
        try:
            r = _mh_refit(x, x.outdat_f, np.arange(kf) != i, na)
        except Exception:
            continue
        delpred[i] = float(np.ravel(r.beta)[0])
        vdelpred[i] = float(np.ravel(r.vb)[0])
    resid = np.asarray(x.yi_f) - delpred
    resid = np.where(np.abs(resid) < 100 * _EPS, 0.0, resid)
    seresid = np.sqrt(np.asarray(x.vi_f) + vdelpred)
    out = _out3(resid, seresid, resid / seresid, x, na, "not_na_yivi")
    out["digits"] = dig
    return ListRma(**out)


@_r_linalg
def rstudent(x, cluster=None, reestimate=True, digits=None, na_action=None):
    """Externally standardized residuals (standardized deleted residuals).

    For each study, the model is refitted without it, the study's value is predicted from the refitted model, and
    the difference (the deleted residual) is divided by its standard error. Large absolute values suggest a
    possible outlier. R: ``rstudent()``.

    Parameters
    ----------
    x : RmaUni, RmaMh, RmaPeto or RmaMv
        A fitted model. For :func:`rma_mh` and :func:`rma_peto` each refit uses the 2x2 tables stored in the fit.
    cluster : array_like, optional
        Only for :func:`rma_mv` fits. Clustering variable used to also compute cluster-level multivariate
        externally standardized residuals.
    reestimate : bool, default True
        Only for :func:`rma_mv` fits. Whether variance and correlation components are re-estimated after each
        deletion. False is much faster but only approximate.
    digits : int, optional
        Number of decimal places for printing. If None, the value stored in ``x`` is used.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).

    Returns
    -------
    ListRma
        Fields ``resid`` (deleted residuals), ``se``, ``z`` (externally standardized residuals) and ``slab``. For
        :func:`rma_mv` with ``cluster``, the cluster-level results are returned as well.

    Notes
    -----
    The model is refitted k times. A case that cannot be refitted gets NaN.

    See Also
    --------
    rstandard, influence

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> rs = mf.rstudent(res)
    >>> np.round(rs.z, 3)
    array([-0.255,  1.044, -2.188,  0.572,  1.421, -0.634,  0.389])
    """
    na = _na(na_action, x)
    dig = _digits(x, digits)
    if isinstance(x, RmaMv):
        return _rstudent_mv(x, cluster, reestimate, na, dig)
    if isinstance(x, (RmaMh, RmaPeto)):
        return _rstudent_mh(x, na, dig)
    return influence(x, digits=digits, measure="rstudent", na_action=na)


@_r_linalg
def cooks_distance(x, cluster=None, reestimate=True, btt=None, na_action=None, progbar=False):
    """Cook's distances from leave-one-out refits.

    Cook's distance for case i is the Mahalanobis distance between the model coefficients (or predicted values)
    fitted with and without case i. R: ``cooks.distance()``.

    Parameters
    ----------
    x : RmaUni or RmaMv
        A fitted model.
    cluster : array_like, optional
        Only for :func:`rma_mv` fits. Clustering variable; each cluster level is then deleted in turn instead of
        each row.
    reestimate : bool, default True
        Only for :func:`rma_mv` fits. Whether variance and correlation components are re-estimated after each
        deletion. False is faster but only approximate.
    btt : int, array_like or str, optional
        Which model coefficients are used in the distance. If None, all coefficients are used.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).
    progbar : bool, default False
        Whether a text progress bar is shown while the leave-one-out models are fitted.

    Returns
    -------
    NamedVec
        One Cook's distance per study (or per cluster level), named by the study labels (or cluster levels) as
        in R. With duplicated labels the plain array is returned.

    See Also
    --------
    influence, dfbetas

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> np.round(mf.cooks_distance(res), 3)
    array([0.047, 0.152, 0.294, 0.036, 0.211, 0.193, 0.011])
    """
    if isinstance(x, RmaMv):
        return _cooks_mv(x, cluster, reestimate, btt, _na(na_action, x))
    return influence(x, btt=btt, measure="cooks.distance", na_action=na_action, progbar=progbar)


def dfbetas(x, cluster=None, reestimate=True, na_action=None):
    """DFBETAS values from leave-one-out refits.

    A DFBETAS value shows by how many standard deviations a model coefficient changes when one case is left out
    of the fit. R: ``dfbetas()``.

    Parameters
    ----------
    x : RmaUni or RmaMv
        A fitted model.
    cluster : array_like, optional
        Only for :func:`rma_mv` fits. Clustering variable; each cluster level is then deleted in turn instead of
        each row.
    reestimate : bool, default True
        Only for :func:`rma_mv` fits. Whether variance and correlation components are re-estimated after each
        deletion. False is faster but only approximate.
    na_action : str, optional
        How to handle studies with missing values: "na.omit", "na.exclude", "na.pass" or "na.fail". By default
        the value set with set_na_action() at the time of the call ("na.omit" unless changed).

    Returns
    -------
    ListRma
        One field per model coefficient (named as the coefficients, e.g. ``intrcpt``), plus ``slab``.

    See Also
    --------
    influence, cooks_distance

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> yi = [0.12, 0.45, -0.20, 0.33, 0.61, 0.05, 0.28]
    >>> vi = [0.04, 0.06, 0.03, 0.05, 0.09, 0.02, 0.04]
    >>> res = mf.rma(yi, vi)
    >>> d = mf.dfbetas(res)
    >>> np.round(d.intrcpt, 3)
    array([-0.194,  0.404, -0.69 ,  0.182,  0.498, -0.398,  0.098])
    """
    if isinstance(x, RmaMv):
        return _dfbetas_mv(x, cluster, reestimate, _na(na_action, x))
    return influence(x, measure="dfbetas", na_action=na_action)


# ---------------------------------------------------------------------------
# rma.mv
# ---------------------------------------------------------------------------

def _mv_data(x):
    """Columns of the fitted data aligned with x.yi (R: obj$mf.r after subsetting and NA removal)."""
    d = x.data
    if d is None:
        return None
    sel = np.asarray(x.ids) - 1   # x.ids are R's 1-based study numbers
    nn = np.asarray(x.not_na)
    out = {}
    for kk in d.keys():
        v = np.asarray(d[kk])
        if v.ndim == 1 and len(v) >= len(sel) and len(v) == x.k_all:
            out[kk] = v[sel][nn]
    return out


def _vc_or_nan(fix, val):
    if fix is None:
        return None
    val = np.atleast_1d(np.asarray(val, dtype=float))
    fix = np.atleast_1d(np.asarray(fix, dtype=bool))
    if val.size == 0:   # R: ifelse(vc.fix, numeric(0), NA) is NA (rho or phi of a 1 x 1 GEN matrix)
        return np.full(fix.shape, np.nan)
    return np.where(fix, np.broadcast_to(val, fix.shape), np.nan)


def _mv_fit(x, keep, vc, control):
    """One rma.mv refit on the rows ``keep`` with the arguments R passes: the fixed/given variance components ``vc``
    and the fit's own R/Rscale, dist, sparse, vccon and optbeta."""
    data = _mv_data(x)
    kk = np.asarray(keep)
    dsub = None if data is None else {c: v[kk] for c, v in data.items()}
    W = None if x.W is None else x.W[np.ix_(kk, kk)]
    extra = {}
    if x.withR:
        extra["R"] = {x.s_names[j]: (np.asarray(R, dtype=float), list(x.R_names[j]))
                      for j, R in enumerate(x.R) if R is not None}
        extra["Rscale"] = x.Rscale
    if x.struct is not None and any(st in _SPATIAL for st in x.struct):
        extra["dist"] = x.dist
    if x.vccon is not None:
        extra["vccon"] = x.vccon
    if x.optbeta:
        extra["optbeta"] = True
    have = dict(sigma2=x.withS, tau2=x.withG, rho=x.withG, gamma2=x.withH, phi=x.withH)
    extra.update({n: vc[n] if have[n] else None for n in have})
    return _quiet(rma_mv, x.yi[kk], x.V[np.ix_(kk, kk)], W=W, mods=x.X[kk], intercept=False, random=x.random,
                  struct=x.struct, data=dsub, method=x.method, test=x.test, dfs=x.dfs, level=x.level,
                  sparse=x.sparse, control=control, **extra)


_VC = ("sigma2", "tau2", "rho", "gamma2", "phi")


def _mv_vc(x, empty_na=False):
    """The variance components of ``x`` as arguments of a refit.  ``empty_na``: an empty rho or phi (1 x 1 GEN matrix)
    is passed as NA, as R does for the estimates of a refit (``res$rho``); the stored value of the fit itself is passed
    as it is, where R's refit stops."""
    out = {n: getattr(x, n) for n in _VC}
    if empty_na:
        out = {n: (np.array([np.nan]) if np.size(v) == 0 else v) for n, v in out.items()}
    return out


def _mv_delfit(x, incl, reestimate):
    """The first refit of .rstudent/.cooks.distance/.dfbetas.rma.mv (cluster removed)."""
    keep = ~incl
    if reestimate:
        con = dict(x.control or {})
        for n, has in zip(_VC, (x.withS, x.withG, x.withG, x.withH, x.withH)):
            if has and np.size(getattr(x, n)):
                con[n + ".init"] = np.atleast_1d(getattr(x, n))
        return _mv_fit(x, keep, {n: _vc_or_nan(x.vc_fix[n], getattr(x, n)) for n in _VC}, con)
    return _mv_fit(x, keep, _mv_vc(x), x.control)


def _mv_cluster(x, cluster):
    misscluster, cl_f, cl = _cluster_arg(x, cluster)
    ids = _unique(list(cl))
    return misscluster, cl_f, cl, ids


def _cluster_is_double(x, cluster):
    """Whether 'cluster' holds floats (R: a double vector, which print.list.rma() formats like the other numbers;
    an integer or character variable is printed as it is)."""
    if isinstance(cluster, str):
        cluster = x.data[cluster]
    return cluster is not None and np.asarray(cluster).dtype.kind == "f"


def _rstandard_mv(x, cluster, na, dig):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    H = _hat_mv(x)
    ImH = np.eye(x.k) - H
    ei = x.yi - x.X @ np.ravel(x.beta)
    ei = np.where(np.abs(ei) < 100 * _EPS, 0.0, ei)
    ve = ImH @ x.M @ ImH.T
    sei = np.sqrt(np.diag(ve))
    if not misscluster:
        n = len(ids)
        X2, kid = np.full(n, np.nan), np.zeros(n, dtype=int)
        for i in range(n):
            incl = np.array([z == ids[i] for z in cl])
            kid[i] = incl.sum()
            vei = ve[np.ix_(incl, incl)]
            if not _chkpd(vei.T @ vei):
                continue
            try:
                sve = _chol2inv(vei)
            except np.linalg.LinAlgError:
                continue
            X2[i] = float(ei[incl] @ sve @ ei[incl])
    return _mv_finish(x, ei, sei, misscluster, cl_f, cl, ids, X2 if not misscluster else None,
                      kid if not misscluster else None, na, dig, _cluster_is_double(x, cluster))


def _mv_finish(x, ei, sei, misscluster, cl_f, cl, ids, X2, kid, na, dig, cl_double=False):
    nn = np.asarray(x.not_na)
    full = [np.full(x.k_f, np.nan) for _ in range(3)]
    full[0][nn], full[1][nn] = ei, sei
    full[2] = full[0] / full[1]
    slab = np.asarray(x.slab)    # R keeps the type of x$slab (integers when no labels were given)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    sel = nn if na == "na.omit" else np.ones(x.k_f, dtype=bool)
    out = dict(resid=full[0][sel], se=full[1][sel], z=full[2][sel])
    if not misscluster:
        out["cluster"] = cl_f[sel].astype(float) if cl_double else cl_f[sel]
    out["slab"] = slab[sel]
    out["digits"] = dig
    if misscluster:
        return ListRma(**out)
    if na == "na.omit":
        o = _r_order(ids)
        cl2 = dict(X2=X2[o], k=kid[o], slab=np.asarray(ids)[o], digits=dig)    # R: the levels keep their type
    else:
        ids_f = _unique(list(cl_f))
        X2f = np.full(len(ids_f), np.nan)
        for j, idv in enumerate(ids):
            X2f[ids_f.index(idv)] = X2[j]
        kf = np.array([int(np.sum((cl_f == idv) & nn)) for idv in ids_f])
        o = _r_order(ids_f)
        cl2 = dict(X2=X2f[o], k=kf[o], slab=np.asarray(ids_f)[o], digits=dig)
    return ListRma(obs=ListRma(**out), cluster=ListRma(**cl2))


def _rstudent_mv(x, cluster, reestimate, na, dig):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    n = len(ids)
    delresid, sedelresid = np.full(x.k, np.nan), np.full(x.k, np.nan)
    X2, kid = np.full(n, np.nan), np.full(n, np.nan)
    for i in range(n):
        incl = np.array([z == ids[i] for z in cl])
        try:
            res = _mv_delfit(x, incl, reestimate)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        kid[i] = incl.sum()
        tmp = _mv_fit(x, np.ones(x.k, dtype=bool), _mv_vc(res, True), x.control)
        Xi = x.X[incl]
        rb = np.ravel(res.beta)
        dr = x.yi[incl] - Xi @ rb
        Mi = tmp.M[np.ix_(incl, incl)] + Xi @ res.vb @ Xi.T
        delresid[incl] = dr
        sedelresid[incl] = np.sqrt(np.diag(Mi))
        try:
            sve = _chol2inv(Mi)
        except np.linalg.LinAlgError:
            continue
        X2[i] = float(dr @ sve @ dr)
    delresid = np.where(np.abs(delresid) < 100 * _EPS, 0.0, delresid)
    return _mv_finish(x, delresid, sedelresid, misscluster, cl_f, cl, ids, X2, kid, na, dig,
                      _cluster_is_double(x, cluster))


def _mv_named_out(x, vals, misscluster, cl_f, ids, na):
    """Shared na.action handling of cooks.distance.rma.mv / dfbetas.rma.mv (vals: n x q)."""
    nn = np.asarray(x.not_na)
    slab = np.asarray(x.slab).astype(str)
    if na == "na.fail" and not nn.all():
        raise ValueError("Missing values in results.")
    if na == "na.omit":
        if misscluster:
            return vals, slab[nn]
        o = _r_order(ids)
        return vals[o], np.array(ids, dtype=object)[o]
    ids_f = _unique(list(cl_f))
    full = np.full((len(ids_f), vals.shape[1]), np.nan)
    for j, idv in enumerate(ids):
        full[ids_f.index(idv)] = vals[j]
    if misscluster:
        return full, slab
    o = _r_order(ids_f)
    return full[o], np.array(ids_f, dtype=object)[o]


def _cooks_mv(x, cluster, reestimate, btt, na):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    bt = [b - 1 for b in _set_btt(btt, x.p, False, x.xnames)]
    svb = _chol2inv(x.vb[np.ix_(bt, bt)])
    beta = np.ravel(x.beta)
    vals = np.full((len(ids), 1), np.nan)
    for i in range(len(ids)):
        incl = np.array([z == ids[i] for z in cl])
        try:
            res = _mv_delfit(x, incl, reestimate)
        except Exception:
            continue
        if np.any(res.coef_na):
            continue
        dfb = beta[bt] - np.ravel(res.beta)[bt]
        vals[i, 0] = float(dfb @ svb @ dfb)
    v, names = _mv_named_out(x, vals, misscluster, cl_f, ids, na)
    names = [str(n) for n in names]
    if len(set(names)) != len(names):    # duplicated labels cannot be keys: the plain values
        return v[:, 0]
    return NamedVec(zip(names, v[:, 0]))    # R: a vector named by the study labels or cluster levels


def _dfbetas_mv(x, cluster, reestimate, na):
    misscluster, cl_f, cl, ids = _mv_cluster(x, cluster)
    beta = np.ravel(x.beta)
    vals = np.full((len(ids), x.p), np.nan)
    nfail = 0
    for i in range(len(ids)):
        incl = np.array([z == ids[i] for z in cl])
        try:
            res = _mv_delfit(x, incl, reestimate)
        except Exception:
            nfail += 1
            continue
        if np.any(res.coef_na):
            nfail += 1
            continue
        tmp = _mv_fit(x, np.ones(x.k, dtype=bool), _mv_vc(res, True), x.control)
        vals[i] = (beta - np.ravel(res.beta)) / np.sqrt(np.diag(tmp.vb))
    if nfail == len(ids) and x.p > 1 and na == "na.omit":
        # R: every refit gives NA_real_ (length 1), rbind() makes an n x 1 matrix and colnames<- stops
        raise ValueError("length of 'dimnames' [2] not equal to array extent")
    v, names = _mv_named_out(x, vals, misscluster, cl_f, ids, na)
    out = {n: v[:, j] for j, n in enumerate(x.xnames)}
    out["rownames"] = names
    return ListRma(**out)
