# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of baujat.rma() from the R package 'metafor' 5.3-4 (baujat.rma.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""baujat(): Baujat plot (leave-one-out refits of rma.uni / rma.mh / rma.peto).

For rma.mh / rma.peto objects the fitted object carries ``outdat_f`` (R: ``x$outdat.f``), the arm-level data of
the original dataset, from which the leave-one-out models are refitted.
"""

import warnings

import numpy as np

from .plot_common import (chkclass, cls, finish, ids_of, na_action_in_force, not_na_of, rclass, scalar, slab_of,
                          tau2_f_of)
from .plot_trace import Trace, coladj, rng


def _refit(x, i):
    """Model refitted without study i (R: the try(rma.uni/rma.mh/rma.peto(..., subset=-i)) calls); None on failure."""
    from .rma_mh_peto import rma_mh, rma_peto
    from .rma_uni import rma_uni
    keep = np.ones(int(x.k_f), bool)
    keep[i] = False
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            if "rma.uni" in rclass(x):      # also trimfill objects (R: inherits(x, "rma.uni"))
                t2 = float(np.ravel(x.tau2)[0]) if np.any(np.asarray(getattr(x, "tau2_fix", False))) else None
                return rma_uni(yi=x.yi_f, vi=x.vi_f, weights=x.weights_f, mods=x.X_f, intercept=False,
                               method=x.method, weighted=x.weighted, test=x.test, level=x.level, tau2=t2,
                               control=x.control, subset=keep, skipr2=True)
            od = getattr(x, "outdat_f", None)
            if od is None:
                raise ValueError("Information needed to refit the model is not available (attach x.outdat_f).")
            if cls(x) == "RmaMh":
                if x.measure not in ("RR", "OR", "RD"):      # IRR, IRD: events and person-time
                    return rma_mh(x1i=od["x1i"], x2i=od["x2i"], t1i=od["t1i"], t2i=od["t2i"], measure=x.measure,
                                  add=x.add, to=x.to, drop00=x.drop00, correct=x.correct, level=x.level,
                                  subset=keep)
                return rma_mh(ai=od["ai"], bi=od["bi"], ci=od["ci"], di=od["di"], measure=x.measure, add=x.add,
                              to=x.to, drop00=x.drop00, correct=x.correct, level=x.level, subset=keep)
            if cls(x) == "RmaPeto":
                return rma_peto(ai=od["ai"], bi=od["bi"], ci=od["ci"], di=od["di"], add=x.add, to=x.to,
                                drop00=x.drop00, level=x.level, subset=keep)
        except Exception:
            return None
    return None


def baujat(x, xlim=None, ylim=None, xlab=None, ylab=None, cex=None, symbol="ids", grid=True, progbar=False,
           draw=True, ax=None, **ddd):
    """R: baujat() / baujat.rma(): Baujat plot of rma.uni, rma.mh and rma.peto fits.

    Each study is plotted at its squared Pearson residual (its contribution to the heterogeneity statistic)
    against its influence on the fitted value (from the model refitted without the study).  rma.mh fits of
    incidence rate ratios / differences are refitted from the events and person-times, the others from the
    2x2 table counts.

    Parameters
    ----------
    x : fitted model (rma.uni, rma.mh or rma.peto).
    xlim, ylim : pair of float, optional
    xlab, ylab : str, optional
    cex : float, optional
        Symbol / text expansion factor (default 0.8).
    symbol : "ids", "slab", or plotting symbol(s)
        What to show at each point: study ids (default), study labels, or symbols (one, or one per study of
        the original dataset).
    grid : bool or color
        Whether to add a grid (a color name also sets its color).
    **ddd
        Further graphical arguments (e.g. ``main``, ``col``, ``las``), passed on to plot(), box(), points() and
        text() as R does with ``...``.
    progbar : bool
        Accepted as in R (default False).  R shows a progress bar only in interactive sessions; none is
        shown here.

    Returns
    -------
    PlotData with x, y, ids, slab (R's invisible data frame), trace, fig, ax, usr.
    """
    chkclass(x, must="rma", notav=("rma.glmm", "rma.mv", "robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    na_action_in_force()
    ddd = {k: v for k, v in ddd.items() if k not in ("code1", "code2")}
    if x.k == 1:
        raise ValueError("Stopped because k = 1.")
    if getattr(x, "X_f", None) is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")

    gridcol = coladj(-0.2)
    if isinstance(grid, str):
        gridcol, grid = grid, True

    k_f = int(x.k_f)
    nn = not_na_of(x)
    delpred = np.full(k_f, np.nan)
    vdelpred = np.full(k_f, np.nan)
    beta = np.asarray(x.beta, float).reshape(-1)
    X_f = np.asarray(x.X_f, float)
    pred_full = X_f @ beta

    for i in range(k_f):
        if not nn[i]:
            continue
        res = _refit(x, i)
        if res is None:
            continue
        if np.any(np.asarray(res.coef_na)):
            continue
        Xi = X_f[i].reshape(1, -1)
        bres = np.asarray(res.beta, float).reshape(-1)
        vb = np.atleast_2d(np.asarray(res.vb, float))
        delpred[i] = float((Xi @ bres)[0])
        vdelpred[i] = float((Xi @ vb @ Xi.T)[0, 0])

    yhati = (delpred - pred_full) ** 2 / vdelpred

    resid = np.asarray(x.yi_f, float) - pred_full
    resid = np.where(np.abs(resid) < 100 * np.finfo(float).eps, 0.0, resid)
    xhati = resid ** 2 / (tau2_f_of(x) + np.asarray(x.vi_f, float))

    cex = 1 * 0.8 if cex is None else float(cex)
    if xlab is None:
        if x.method in ("FE", "EE", "CE"):
            xlab = "Contribution to Overall Heterogeneity" if x.int_only else "Contribution to Residual Heterogeneity"
        else:
            xlab = "Squared Pearson Residual"
    if ylab is None:
        ylab = "Influence on Overall Result" if x.int_only else "Influence on Fitted Value"
    def _range(v):   # R: range(v, na.rm=TRUE), which is c(Inf, -Inf) when no value is left
        return rng(v) if np.any(~np.isnan(np.asarray(v, float))) else (np.inf, -np.inf)
    if xlim is None:
        xlim = _range(xhati)
    if ylim is None:
        ylim = _range(yhati)

    tr = Trace()
    tr.plot(np.nan, xlab=xlab, ylab=ylab, xlim=list(xlim), ylim=list(ylim), **ddd)
    if grid is True:
        tr.grid(col=gridcol)
        tr.box(**ddd)

    if not isinstance(symbol, str):
        k_all = int(x.k_all)
        sym = np.atleast_1d(np.asarray(symbol))
        if len(sym) == 1:
            sym = np.repeat(sym, k_all)
        if len(sym) != k_all:
            raise ValueError("Length of the 'symbol' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (len(sym), k_all))
        subset = getattr(x, "subset", None)
        if subset is not None:
            sym = sym[np.asarray(subset)]
        tr.points(x=xhati, y=yhati, cex=cex, pch=sym, **ddd)
    if isinstance(symbol, str) and symbol == "ids":
        tr.text(xhati, yhati, ids_of(x), cex=cex, **ddd)
    if isinstance(symbol, str) and symbol == "slab":
        tr.text(xhati, yhati, slab_of(x), cex=cex, **ddd)

    ret = dict(x=xhati[nn], y=yhati[nn], ids=ids_of(x)[nn], slab=slab_of(x)[nn])
    return finish(tr, ret, draw, ax)
