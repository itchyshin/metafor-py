# SPDX-License-Identifier: GPL-2.0-or-later
#
# Shared plumbing of the plot translations (metafor 5.3-4, pinned commit 0031b3e).  Original R code
# Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Accessors that tolerate the different fitted-object classes, and the common return wrapper."""

import numpy as np

from ._plot_utils import PlotData
from .rma_uni import NotImplementedInPort  # noqa: F401  (re-exported for the w3_* modules)
from .plot_trace import Trace


def cls(x):
    return x.__class__.__name__


class RInt(int):
    """An integer that stands for an R *integer* (``2L``), as opposed to a plain Python ``int``, which stands for what
    an R user types as ``2`` (a double).  R's plot functions drop trailing zeros of the axis labels
    (``fmtx(..., drop0ifint=TRUE)``) only when ``digits`` is an integer vector, so the default ``digits=2L`` gives
    "-3" while a user's ``digits=2`` (a double) gives "-3.00"."""


DEFAULT_DIGITS = RInt(2)


def digits_as_r(digits):
    """R's type rule for a user-supplied ``digits``: a plain Python ``int`` is an R double (trailing zeros of the axis
    labels are kept); an ``RInt`` or a numpy integer (``np.int32(1)``, R's ``1L``) stays an integer (zeros dropped)."""
    def one(d):
        return float(d) if (type(d) is int) else d
    if isinstance(digits, (list, tuple)):
        return type(digits)(one(d) for d in digits)
    if isinstance(digits, np.ndarray):
        return digits
    return one(digits)


_LTY_NAMES = ("blank", "solid", "dashed", "dotted", "dotdash", "longdash", "twodash")


def lty_pad(lty, defaults):
    """R: ``if (length(lty) == 1L) lty <- c(lty, <strings>)`` (and the same for length 2).  ``defaults`` are the strings
    that complete ``lty`` to its full length.  A numeric ``lty`` that gets completed with strings becomes a character
    vector (``c(2, "solid")`` is ``c("2", "solid")``), and R refuses "2" as a line type; one that is already long
    enough stays numeric."""
    v = [lty] if isinstance(lty, str) or np.ndim(lty) == 0 else list(lty)
    n = len(defaults) + 1
    if len(v) >= n:
        return v
    v = v + list(defaults[len(v) - 1:])
    out = []
    for e in v:
        if isinstance(e, str) or e is None:
            out.append(e)
        else:
            f = float(e)
            out.append("%d" % f if f == int(f) else "%.15g" % f)
    return out


def lty_ok(v):
    """R's check of a character line type when a graphics call draws with it: a name, or a string of 2, 4, 6 or 8
    hexadecimal digits (no zeros).  Numbers pass."""
    if not isinstance(v, str) or v in _LTY_NAMES:
        return v
    if len(v) == 0 or len(v) > 8 or len(v) % 2:
        raise ValueError("invalid line type: must be length 2, 4, 6 or 8")
    for ch in v:
        if ch.lower() not in "0123456789abcdef":
            raise ValueError("invalid hex digit in 'color' or 'lty'")
        if ch == "0":
            raise ValueError("invalid line type: zeroes are not allowed")
    return v


def r_condition(v):
    """R's ``if (v)``: TRUE/FALSE, a number (nonzero is TRUE), or one of the strings "TRUE", "true", "T", "True",
    "FALSE", "false", "F", "False"; anything else stops with R's message."""
    if isinstance(v, (list, tuple, np.ndarray)):
        a = np.ravel(v)
        if len(a) == 0:
            raise ValueError("argument is of length zero")
        if len(a) > 1:
            raise ValueError("the condition has length > 1")
        v = a[0]
    if v is None:
        raise ValueError("argument is of length zero")
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, float, np.integer, np.floating)):
        if v != v:
            raise ValueError("argument is not interpretable as logical")
        return bool(v)
    if isinstance(v, str):
        if v in ("TRUE", "true", "T", "True"):
            return True
        if v in ("FALSE", "false", "F", "False"):
            return False
    raise ValueError("argument is not interpretable as logical")


def na_action_in_force():
    """R: ``na.act <- getOption("na.action")`` at the top of a plot function, with R's check."""
    from .rma_util import get_na_action
    v = get_na_action()
    if v not in ("na.omit", "na.exclude", "na.fail", "na.pass"):
        raise ValueError("Unknown 'na.action' specified under options().")
    return v


_RCLASS = {"RmaUni": ["rma.uni", "rma"], "RmaLs": ["rma.ls", "rma.uni", "rma"], "RmaMh": ["rma.mh", "rma"],
           "RmaPeto": ["rma.peto", "rma"], "RmaMv": ["rma.mv", "rma"], "RmaGlmm": ["rma.glmm", "rma"],
           "RmaUniSelmodel": ["rma.uni.selmodel", "rma.uni", "rma"],
           "RmaUniTrimfill": ["rma.uni.trimfill", "rma.uni", "rma"],
           "RobustRmaUni": ["robust.rma", "rma.uni", "rma"], "RobustRmaMv": ["robust.rma", "rma.mv", "rma"]}


def rclass(x):
    """R's class(x) for a fitted model object (an empty list for anything else)."""
    out = list(_RCLASS.get(cls(x), []))
    if "rma.uni" in out and "rma.ls" not in out and getattr(x, "model", "rma.uni") == "rma.ls":
        out.insert(out.index("rma.uni"), "rma.ls")      # a location-scale fit stored under another class
    return out


def chkclass(x, must="rma", notav=(), argname="x"):
    """R: .chkclass(class(x), must=, notav=), with R's two error messages."""
    cl = rclass(x)
    if must not in cl:
        raise ValueError("Argument '%s' must be an object of class \"%s\"." % (argname, must))
    if any(c in cl for c in notav):
        raise ValueError("Method not available for objects of class \"%s\"." % cl[0])


def is_mh(x):
    return cls(x) == "RmaMh"


def is_peto(x):
    return cls(x) == "RmaPeto"


def is_uni(x):
    return cls(x) == "RmaUni"


def ids_of(x):
    """R: x$ids (1-based study numbers, as every fitter stores them)."""
    ids = getattr(x, "ids", None)
    if ids is None:
        return np.arange(1, int(x.k_f) + 1)
    return np.asarray(ids)


def slab_of(x):
    """x$slab; rma_mh()/rma_peto() of this version do not store 'slab' (their ``slab=`` argument is ignored), so the
    study ids are used unless the caller attaches ``x.slab``."""
    slab = getattr(x, "slab", None)
    return ids_of(x) if slab is None else np.asarray(slab)


def not_na_of(x):
    na = getattr(x, "not_na", None)
    return np.ones(int(x.k_f), bool) if na is None else np.asarray(na, bool)


def not_na_yivi_of(x):
    na = getattr(x, "not_na_yivi", None)
    return not_na_of(x) if na is None else np.asarray(na, bool)


def scalar(v):
    return float(np.ravel(np.asarray(v, float))[0])


def tau2_f_of(x):
    t = getattr(x, "tau2_f", None)
    if t is None:
        t = getattr(x, "tau2", 0.0)
    return np.asarray(t, float)


def apply_transf(f, v, targs=None):
    """R: sapply(v, transf[, targs])."""
    v = np.atleast_1d(np.asarray(v, float))
    if targs is None:
        return np.array([float(f(float(a))) for a in v])
    return np.array([float(f(float(a), targs)) for a in v])


def item(obj, name, default=None):
    """obj[name] for the dict-like result objects (PlotData, ListRma); ``default`` if absent."""
    try:
        return obj[name]
    except (KeyError, AttributeError):
        return default


def place_k_f(vals, mask):
    """Put ``vals`` on the k.f studies of the data: unchanged when it already has k.f elements (na.exclude/na.pass), else
    spread over the studies the fit used (``mask``, x$not.na), NaN elsewhere."""
    vals = np.asarray(vals, float)
    mask = np.asarray(mask, bool)
    if len(vals) == len(mask):
        return vals
    out = np.full(len(mask), np.nan)
    out[mask] = vals
    return out


def predict_any(x, level, predtype="default", tau2_levels=None, gamma2_levels=None, newmods=None, na_action=None):
    """R: predict(x, [newmods=,] level=, predtype=[, tau2.levels=, gamma2.levels=]) for the classes the plot
    functions accept (rma.uni, rma.uni.selmodel, rma.ls, rma.mh, rma.peto, rma.mv, rma.glmm)."""
    c = cls(x)
    kw = {} if newmods is None else {"newmods": newmods}
    if na_action is not None and c != "RmaMv":      # predict.rma.mv takes no na_action here (it warns about it)
        kw["na_action"] = na_action
    if predtype != "default":
        kw["predtype"] = predtype
    if c == "RmaMv":
        from .rma_mv import predict_rma_mv
        return predict_rma_mv(x, level=level, tau2_levels=tau2_levels, gamma2_levels=gamma2_levels, **kw)
    if c == "RmaGlmm":
        from . import glmm_methods
        return glmm_methods.predict(x, level=level, **kw)
    from . import uni_methods
    return uni_methods.predict(x, level=level, **kw)


def weights_any(x, type="diagonal", na_action="na.omit"):
    """R: weights(x, type=) as forest.rma() calls it.  rma.mv has 'diagonal' and 'rowsum'; R's weights() for
    rma.glmm stops, which forest.rma() catches (it then uses rep(1, k)), so this raises for rma.glmm too."""
    c = cls(x)
    if c == "RmaMv":
        from .tr_other_rma_mv_extractor_diagnostic_methods import weights_mv
        return np.asarray(list(weights_mv(x, type=type, na_action=na_action).values()), float)
    if c == "RmaGlmm":
        raise ValueError("Method not available for objects of class \"rma.glmm\".")
    from . import uni_methods
    return np.asarray(uni_methods.weights(x, na_action=na_action), float)


def finish(trace, ret, draw=True, ax=None):
    """Wrap R's return value in a PlotData that also carries ``trace`` (and ``fig``/``ax`` when drawn)."""
    out = PlotData(ret)
    out["trace"] = trace
    out["usr"] = None if trace.usr is None else list(trace.usr)
    out["fig"] = None
    out["ax"] = None
    if draw:
        from .plot_render import render
        fig, ax_ = render(trace, ax=ax)
        out["fig"], out["ax"] = fig, ax_
    return out


# ---------------------------------------------------------------------------
# private copies of the few rma.uni methods the plots need (the modules that own uni_methods / influence_diagnostics are
# editing them; R: weights.rma.uni, rstandard.rma.uni (marginal), rstudent.rma.uni via influence())
# ---------------------------------------------------------------------------

def weights_pct(x):
    """R: weights(x) for an rma.uni fit (type 'diagonal', na.omit): weights in percent."""
    k = int(x.k)
    if x.weighted:
        wv = 1 / (np.asarray(x.vi, float) + np.asarray(x.tau2, float)) if getattr(x, "weights", None) is None \
            else np.asarray(x.weights, float)
    else:
        wv = np.full(k, 1 / k)
    return wv / wv.sum() * 100


def hat_matrix_uni(x):
    """R: hatvalues(x, type="matrix") for an rma.uni / rma.ls fit (na.omit)."""
    X = np.asarray(x.X, float)
    if x.weighted:
        w = 1 / (np.asarray(x.vi, float) + np.asarray(x.tau2, float)) if getattr(x, "weights", None) is None \
            else np.asarray(x.weights, float)
        W = np.diag(np.broadcast_to(w, (int(x.k),)))
        return X @ np.linalg.inv(X.T @ W @ X) @ X.T @ W
    return X @ np.linalg.inv(X.T @ X) @ X.T


def rstandard_uni(x):
    """R: rstandard.rma.uni(x) (marginal residuals, na.omit): dict with resid, se, z, slab."""
    k = int(x.k)
    if k == 1:
        # a one-study fit has se = 2e-17, z = 0 in R (its solve() leaves a rounding residue in the hat matrix), not 0/0;
        # the exported rstandard() reproduces that
        from .uni_methods import rstandard
        r = rstandard(x)
        return dict(resid=np.asarray(r["resid"], float), se=np.asarray(r["se"], float),
                    z=np.asarray(r["z"], float), slab=np.asarray(r["slab"]))
    X = np.asarray(x.X, float)
    H = hat_matrix_uni(x)
    ImH = np.eye(k) - H
    ei = np.asarray(x.yi, float) - X @ np.asarray(x.beta, float).reshape(-1)
    ei = np.where(np.abs(ei) < 100 * np.finfo(float).eps, 0.0, ei)
    ve = ImH @ np.asarray(x.M, float) @ ImH.T
    sei = np.sqrt(np.diag(ve))
    return dict(resid=ei, se=sei, z=ei / sei, slab=np.asarray(x.slab)[np.asarray(x.not_na, bool)])


def rstudent_uni(x):
    """R: rstudent.rma.uni(x): looked up in the module that owns it (uni_methods or influence_diagnostics)."""
    from . import uni_methods
    f = getattr(uni_methods, "rstudent", None)
    if f is None:
        try:
            from . import influence_diagnostics
            f = getattr(influence_diagnostics, "rstudent", None)
        except ImportError:
            f = None
    if f is None:
        raise NotImplementedInPort("qqnorm(type='rstudent') needs rstudent(), which is currently not available "
                                   "in uni_methods / influence_diagnostics.")
    r = f(x)
    return dict(resid=np.asarray(r["resid"], float), se=np.asarray(r["se"], float), z=np.asarray(r["z"], float),
                slab=np.asarray(r["slab"]))
