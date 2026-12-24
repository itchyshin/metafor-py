# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of plot.rma.uni(), plot.rma.mh() and plot.rma.peto() from the R package 'metafor' 5.3-4
# (plot.rma.uni.r, plot.rma.mh.r, plot.rma.peto.r; pinned commit 0031b3e) that records every graphics primitive
# in R's order (plot_trace).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""plot() for rma.uni / rma.mh / rma.peto objects: the four-panel diagnostic display."""

import numpy as np
from scipy import stats

from .plot_common import (NotImplementedInPort, chkclass, cls, finish, ids_of, na_action_in_force, not_na_yivi_of,
                          r_condition, rstandard_uni)
from .forest_plot import forest_rma
from .funnel_plot import funnel_rma
from .qqnorm_plot import _rstandard_mhpeto, qqnorm
from .radial_plot import radial
from .plot_trace import Trace, coladj

PAR_CEX_2X2 = 0.83    # par("cex") after par(mfrow=n2mfrow(4)) = c(2,2)


def _z_pass(x):
    """R: rstandard(x)$z with na.action = "na.pass" (length k.f, NA where no residual could be computed)."""
    if cls(x) == "RmaUni":
        z = np.asarray(rstandard_uni(x)["z"], float)
        keep = np.asarray(x.not_na, bool)
    else:
        z = np.asarray(_rstandard_mhpeto(x)["z"], float)
        keep = not_na_yivi_of(x)
    out = np.full(len(keep), np.nan)
    out[keep] = z
    return out


def _std_resid_plot(x, tr, z, bg, col_na, na_act):
    """The 'Standardized Residuals' panel.  R drops the studies without a residual only under na.omit; under
    na.exclude / na.pass they keep their position (ids = x$ids, an NA point, and the first, grey line joins the
    non-missing points).  (Under na.fail R stops with "object 'ids' not found", a fault that is not copied: the
    panel is drawn as under na.omit.)"""
    ids = ids_of(x)
    not_na = ~np.isnan(z)
    if na_act in ("na.exclude", "na.pass"):
        zs = z[not_na]
    else:
        z = z[not_na]
        ids = ids[not_na]
        not_na = not_na[not_na]
        zs = z
    k = len(z)
    idx = np.arange(1, k + 1)
    tr.plot(np.nan, np.nan, xlim=[1, k], ylim=[min(-2.0, *zs), max(2.0, *zs)], xaxt="n", xlab="Study",
            ylab="", bty="l")
    tr.lines(idx[not_na], zs, col=col_na)
    tr.lines(idx, z)
    tr.points(x=idx, y=z, pch=21, bg=bg)
    tr.axis(side=1, at=idx, labels=ids)
    tr.abline(h=0, lty="dashed")
    tr.abline(h=[stats.norm.ppf(0.025), stats.norm.ppf(0.975)], lty="dotted")
    tr.title("Standardized Residuals")


def plot_rma(x, qqplot=False, draw=True, ax=None, **kw):
    """R: plot.rma.uni() / plot.rma.mh() / plot.rma.peto().  Extra keyword arguments (R's ``...``) are passed on
    to forest(), funnel() and radial() where those accept them (qqnorm() gets ``envelope`` only).

    Records one trace for the four panels (``trace.groups`` = [(0, (2, 2))] is the mfrow the renderer uses)."""
    # R: plot.rma.uni() / plot.rma.mh() / plot.rma.peto(); plot.rma.mv() and plot.rma.glmm() are not available
    chkclass(x, must="rma", notav=("robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel", "rma.mv", "rma.glmm"))
    c = cls(x)
    na_act = na_action_in_force()
    tr = Trace()
    tr.groups = [(0, (2, 2))]
    bg = coladj(-0.35)
    col_na = coladj(-0.2)
    envelope = kw.pop("envelope", None)   # accepted for R compatibility (only used by qqnorm.rma.uni)
    fkw = {k: v for k, v in kw.items()}
    forest_rma(x, trace=tr, draw=False, par_cex=PAR_CEX_2X2, mfrow=(2, 2), **fkw)
    tr.title("Forest Plot")
    funnel_rma(x, trace=tr, draw=False)
    tr.title("Funnel Plot" if x.int_only else "Residual Funnel Plot")
    z = _z_pass(x)
    if x.int_only:
        radial(x, _trace=tr, draw=False, par_cex=PAR_CEX_2X2)
        tr.title("Radial Plot")
    else:
        if c != "RmaUni":
            raise NotImplementedInPort("plot() with moderators is implemented for rma.uni only.")
        pred = np.asarray(x.X_f, float) @ np.asarray(x.beta, float).reshape(-1)
        zz = z
        if np.any(np.isnan(pred)):
            # R: xlim = range(pred) with fitted() under na.pass: a missing moderator gives NA limits
            raise ValueError("need finite 'xlim' values")
        tr.plot(np.nan, np.nan, xlim=[float(np.nanmin(pred)), float(np.nanmax(pred))],
                ylim=[min(-2.0, *zz[~np.isnan(zz)]), max(2.0, *zz[~np.isnan(zz)])], bty="l", xlab="Fitted Value",
                ylab="Standardized Residual")
        tr.abline(h=0, lty="dashed")
        tr.abline(h=[stats.norm.ppf(0.025), stats.norm.ppf(0.975)], lty="dotted")
        tr.points(pred, zz, pch=21, bg=bg)
        tr.title("Fitted vs. Standardized Residuals")
    if r_condition(qqplot):
        qqnorm(x, _trace=tr, draw=False, **({} if envelope is None else dict(envelope=envelope)))
    else:
        _std_resid_plot(x, tr, z, bg, col_na, na_act)
    return finish(tr, {}, draw, ax)
