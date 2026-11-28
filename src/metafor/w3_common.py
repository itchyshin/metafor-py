# SPDX-License-Identifier: GPL-2.0-or-later
#
# Shared plumbing of the W3 plot ports (metafor 5.3-4, pinned commit 0031b3e).  Original R code
# Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Accessors that tolerate the different fitted-object classes, and the common return wrapper."""

import numpy as np

from ._plot_utils import PlotData
from .rma_uni import NotImplementedInPort  # noqa: F401  (re-exported for the w3_* modules)
from .w3_trace import Trace


def cls(x):
    return x.__class__.__name__


def is_mh(x):
    return cls(x) == "RmaMh"


def is_peto(x):
    return cls(x) == "RmaPeto"


def is_uni(x):
    return cls(x) == "RmaUni"


def ids_of(x):
    ids = getattr(x, "ids", None)
    return np.arange(1, int(x.k_f) + 1) if ids is None else np.asarray(ids)


def slab_of(x):
    """x$slab; rma_mh()/rma_peto() of the port do not store 'slab' (their ``slab=`` argument is ignored), so the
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


def finish(trace, ret, draw=True, ax=None):
    """Wrap R's return value in a PlotData that also carries ``trace`` (and ``fig``/``ax`` when drawn)."""
    out = PlotData(ret)
    out["trace"] = trace
    out["usr"] = None if trace.usr is None else list(trace.usr)
    out["fig"] = None
    out["ax"] = None
    if draw:
        from .w3_render import render
        fig, ax_ = render(trace, ax=ax)
        out["fig"], out["ax"] = fig, ax_
    return out


# ---------------------------------------------------------------------------
# private copies of the few rma.uni methods the W3 plots need (the lanes that own uni_methods / w4_influence are
# editing them; R: weights.rma.uni, rstandard.rma.uni (marginal), rstudent.rma.uni via influence())
# ---------------------------------------------------------------------------

def weights_pct(x):
    """R: weights(x) for an rma.uni fit (type 'diagonal', na.omit): weights in percent."""
    k = int(x.k)
    if x.weighted:
        wv = 1 / (np.asarray(x.vi, float) + float(np.ravel(x.tau2)[0])) if getattr(x, "weights", None) is None \
            else np.asarray(x.weights, float)
    else:
        wv = np.full(k, 1 / k)
    return wv / wv.sum() * 100


def rstandard_uni(x):
    """R: rstandard.rma.uni(x) (marginal residuals, na.omit): dict with resid, se, z, slab."""
    X = np.asarray(x.X, float)
    k = int(x.k)
    if x.weighted:
        w = 1 / (np.asarray(x.vi, float) + float(np.ravel(x.tau2)[0])) if getattr(x, "weights", None) is None \
            else np.asarray(x.weights, float)
        W = np.diag(w)
        H = X @ np.linalg.inv(X.T @ W @ X) @ X.T @ W
    else:
        H = X @ np.linalg.inv(X.T @ X) @ X.T
    ImH = np.eye(k) - H
    ei = np.asarray(x.yi, float) - X @ np.asarray(x.beta, float).reshape(-1)
    ei = np.where(np.abs(ei) < 100 * np.finfo(float).eps, 0.0, ei)
    ve = ImH @ np.asarray(x.M, float) @ ImH.T
    sei = np.sqrt(np.diag(ve))
    return dict(resid=ei, se=sei, z=ei / sei, slab=np.asarray(x.slab)[np.asarray(x.not_na, bool)])


def rstudent_uni(x):
    """R: rstudent.rma.uni(x): looked up in the lane that owns it (uni_methods or w4_influence)."""
    from . import uni_methods
    f = getattr(uni_methods, "rstudent", None)
    if f is None:
        try:
            from . import w4_influence
            f = getattr(w4_influence, "rstudent", None)
        except ImportError:
            f = None
    if f is None:
        raise NotImplementedInPort("qqnorm(type='rstudent') needs rstudent(), which is currently not available "
                                   "in uni_methods / w4_influence.")
    r = f(x)
    return dict(resid=np.asarray(r["resid"], float), se=np.asarray(r["se"], float), z=np.asarray(r["z"], float),
                slab=np.asarray(r["slab"]))
