# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of cumul.rma.uni(), cumul.rma.mh(), cumul.rma.peto() and plot.cumul.rma() from the R package
# 'metafor' 5.3-4 (cumul.rma.*.r, plot.cumul.rma.r; pinned commit 0031b3e).  The cumulative analysis is a private
# implementation for the plot translations (this version's own rma_uni / rma_mh / rma_peto refit every prefix of the
# ordered studies); plot.cumul() records every graphics primitive in R's order (plot_trace).  Original R code
# Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Cumulative meta-analysis (cumul) and its plot."""

import warnings

import numpy as np

from ._warn import MetaforWarning
from .addpoly_plot import _R_GRAPHICAL_PARS
from ._forest import _fname, _psort
from .rma_mh_peto import rma_mh, rma_peto
from .rma_uni import rma_uni
from .plot_common import (NotImplementedInPort, cls, digits_as_r, finish, item as _item,
                          na_action_in_force, scalar)
from .forest_plot import apply_f
from .r_graphics_funs import color_ramp_palette
from .plot_trace import NA, Trace, _norm_key, ax_ticks, coladj, fmtx, r_order, rseq, setlab

_N_DIGITS = 9    # R: .get.digits() returns nine named digit settings (est, se, test, pval, ci, var, sevar, fit, het)


class Cumul(dict):
    """R's 'cumul.rma' list.  Keys carry R's names ('ci.lb', 'slab.null'); ``c["ci_lb"]`` also works."""

    def __missing__(self, key):
        alt = key.replace("_", ".")
        if alt != key and alt in self:
            return self[alt]
        raise KeyError(key)

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(name) from None


def _get(obj, name, default=None):
    v = getattr(obj, name, default)
    return default if v is None else v


def cumul(x, order=None, digits=None, transf=None, targs=None, collapse=False, decreasing=False, progbar=False):
    """R: cumul() for rma.uni (intercept-only), rma.mh and rma.peto objects.  ``progbar`` is accepted as in R; no
    progress bar is drawn and the result does not depend on it.

    ``order`` is the vector R's ``order=`` argument receives (a variable of length k.all; the studies are sorted by
    its values).  rma.mh / rma.peto fits need ``x.outdat_f`` (the arm-level counts of the k.f studies), which the
    translation's rma_mh()/rma_peto() do not store: attach it before calling (see PROVENANCE-plots-radial-labbe.md)."""
    c = cls(x)
    na_act = na_action_in_force()
    if na_act == "na.fail" and not np.all(np.asarray(x.not_na, bool)):
        raise ValueError("Missing values in data.")
    kind = {"RmaUni": "uni", "RmaMh": "mh", "RmaPeto": "peto"}.get(c)
    if kind is None:
        raise NotImplementedInPort("cumul() is implemented for rma.uni, rma.mh and rma.peto objects.")
    if kind == "uni" and getattr(x, "model", "rma.uni") != "rma.uni":
        raise NotImplementedInPort("cumul() is implemented for rma.uni, rma.mh and rma.peto objects.")
    if kind == "uni" and not x.int_only:
        raise ValueError("Method only applicable to models without moderators.")
    xdig = getattr(x, "digits", None)
    if isinstance(xdig, dict):     # the fit stores the resolved, named digits (R: .set.digits())
        xdig = list(xdig.values())
    digits_v = np.full(_N_DIGITS, 4) if digits is None and xdig is None else \
        (np.full(_N_DIGITS, digits) if digits is not None and np.ndim(digits) == 0 else
         np.asarray(digits if digits is not None else xdig))
    k_all = int(x.k_all)
    sub = getattr(x, "subset", None)
    if order is None:
        orvar = np.arange(1, k_all + 1).astype(float)
        collapse = False
    else:
        orvar = np.asarray(order)
        if len(orvar) != k_all:
            raise ValueError("Length of the 'order' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (len(orvar), k_all))
    if sub is not None:
        s = np.asarray(sub)
        orvar = orvar[s]
    ordr = r_order(np.asarray(orvar, float), decreasing=decreasing)
    ordr = ordr[~np.isnan(np.asarray(orvar, float)[ordr])]
    yi = np.asarray(x.yi_f, float)[ordr]
    vi = np.asarray(x.vi_f, float)[ordr]
    not_na = np.asarray(x.not_na, bool)[ordr]
    slab = np.asarray(x.slab if getattr(x, "slab", None) is not None else x.ids)[ordr]
    ids = np.asarray(x.ids)[ordr]
    orvar = np.asarray(orvar)[ordr]
    weights = None
    if kind == "uni" and getattr(x, "weights_f", None) is not None:
        weights = np.asarray(x.weights_f, float)[ordr]
    if kind != "uni":
        od = x.outdat_f
        cnt = {k_: np.asarray(od[k_], float)[ordr] for k_ in ("ai", "bi", "ci", "di") if k_ in od}
        if not cnt:
            raise NotImplementedInPort("cumul() for rma.mh / rma.peto needs x.outdat_f with ai, bi, ci, di.")
    uorvar = pd_unique(orvar) if collapse else orvar
    k_o = len(uorvar)
    names = ["k", "beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp", "tau2", "I2", "H2"]
    out_v = {n: np.full(k_o, np.nan) for n in names}
    show = np.ones(k_o, bool)
    for i in range(k_o):
        if collapse:
            if not np.any(not_na[orvar == uorvar[i]]):
                if na_act == "na.omit":
                    show[i] = False
                continue
            incl = np.isin(orvar, uorvar[:i + 1])
        else:
            if not not_na[i]:
                if na_act == "na.omit":
                    show[i] = False
                continue
            incl = np.zeros(len(orvar), bool)
            incl[:i + 1] = True
        try:
            if kind == "uni":
                tau2_fix = bool(getattr(x, "tau2_fix", False))
                res = rma_uni(yi, vi, weights=weights, intercept=True, method=x.method, weighted=x.weighted,
                              test=x.test, level=x.level, tau2=scalar(x.tau2) if tau2_fix else None,
                              control=x.control, subset=incl)
            elif kind == "mh":
                res = rma_mh(ai=cnt["ai"], bi=cnt["bi"], ci=cnt["ci"], di=cnt["di"], measure=x.measure,
                             add=x.add, to=x.to, drop00=x.drop00, correct=x.correct, level=x.level, subset=incl)
            else:
                res = rma_peto(ai=cnt["ai"], bi=cnt["bi"], ci=cnt["ci"], di=cnt["di"], add=x.add, to=x.to,
                               drop00=x.drop00, level=x.level, subset=incl)
        except Exception:          # R: a failed fit is NA (and shown)
            continue
        out_v["k"][i] = res.k
        out_v["beta"][i] = scalar(res.beta)
        out_v["se"][i] = scalar(res.se)
        out_v["zval"][i] = scalar(res.zval)
        out_v["pval"][i] = scalar(res.pval)
        out_v["ci_lb"][i] = scalar(res.ci_lb)
        out_v["ci_ub"][i] = scalar(res.ci_ub)
        out_v["QE"][i] = scalar(res.QE)
        out_v["QEp"][i] = scalar(res.QEp)
        if kind == "uni":
            out_v["tau2"][i] = scalar(res.tau2)
        out_v["I2"][i] = scalar(res.I2)
        out_v["H2"][i] = scalar(res.H2)
    if transf is True and kind != "uni" and x.measure in ("OR", "RR", "IRR"):
        transf = np.exp
    transf_flag = False
    if callable(transf):
        out_v["beta"] = apply_f(transf, out_v["beta"], targs)
        out_v["se"] = np.full(k_o, np.nan)
        out_v["ci_lb"] = apply_f(transf, out_v["ci_lb"], targs)
        out_v["ci_ub"] = apply_f(transf, out_v["ci_ub"], targs)
        transf_flag = True
    out_v["ci_lb"], out_v["ci_ub"] = _psort(out_v["ci_lb"], out_v["ci_ub"])
    s = show
    out = Cumul()
    out["k"] = out_v["k"][s].astype(int)
    out["estimate"] = out_v["beta"][s]
    out["se"] = out_v["se"][s]
    out["tval" if _get(x, "test", "z") in ("knha", "adhoc", "t") else "zval"] = out_v["zval"][s]
    out["pval"] = out_v["pval"][s]
    out["ci.lb"] = out_v["ci_lb"][s]
    out["ci.ub"] = out_v["ci_ub"][s]
    out["Q"] = out_v["QE"][s]
    out["Qp"] = out_v["QEp"][s]
    if kind == "uni" and x.method not in ("FE", "EE", "CE"):
        out["tau2"] = out_v["tau2"][s]
    out["I2"] = out_v["I2"][s]
    out["H2"] = out_v["H2"][s]
    if collapse:
        out["slab"] = uorvar[s]
        out["slab.null"] = False
    else:
        out["slab"] = slab[s]
        out["ids"] = ids[s]
        out["slab.null"] = bool(getattr(x, "slab_null", False))
    out["order"] = uorvar[s]
    out["digits"] = digits_v
    out["transf"] = transf_flag
    out["level"] = x.level
    out["test"] = _get(x, "test", "z")
    if not transf_flag:
        out["measure"] = x.measure
    return out


def pd_unique(a):
    seen, out = set(), []
    for v in a:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return np.array(out)


def _approx2(a, b, n=50):
    """R: approx(c(a, b), n=n)$y (x = 1:2, xout = seq(1, 2, length.out=n), linear)."""
    v = rseq(1.0, 2.0, n)
    out = a + (b - a) * ((v - 1.0) / (2.0 - 1.0))
    out[-1] = b
    out[0] = a
    return out


def plot_cumul(x, yaxis=None, xlim=None, ylim=None, xlab=None, ylab=None, at=None, transf=None, atransf=None,
               targs=None, digits=None, cols=None, grid=True, pch=19, cex=1, lwd=2, draw=True, ax=None, **ddd):
    """R: plot.cumul.rma().  Returns the data frame R returns (estim, yval, col) plus ``trace``.  Further graphics
    arguments are passed on to plot(), axis(), segments(), points() and box(), as through R's ``...``."""
    if cols is None and "col" in ddd:      # R: 'col' is a partial match of 'cols'
        cols = ddd.pop("col")
        cols = [cols] if isinstance(cols, str) else cols
    if cols is None:
        cols = [coladj(-0.2), coladj(-0.8)]
    na_act = na_action_in_force()
    has_tau2 = "tau2" in x
    if yaxis is None:
        yaxis = "tau2" if has_tau2 else "I2"
    else:
        if yaxis not in ("tau2", "tau", "I2", "H2"):
            raise ValueError("'arg' should be one of “tau2”, “tau”, “I2”, “H2”")
        if not has_tau2:
            raise ValueError("Cannot use yaxis=\"%s\" for equal/fixed-effects models." % yaxis)
    transf_char, atransf_char = _fname(transf), _fname(atransf)
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    if xlab is None:
        xlab = setlab(_item(x, "measure"), transf_char, atransf_char, 2)
    if ylab is None:
        ylab = {"tau2": "expression(paste(\"Amount of Heterogeneity \", (tau^2)))",
                "tau": "expression(paste(\"Amount of Heterogeneity \", (tau)))",
                "I2": "expression(paste(\"Percentage of Variability due to Heterogeneity \", (I^2)))",
                "H2": "expression(paste(\"Ratio of Total Variability to Sampling Variability \", (H^2)))"}[yaxis]
    if digits is None:
        digits = (2, 3) if yaxis in ("tau2", "tau") else (2, 1)
    else:
        digits = digits_as_r(digits)
        if np.ndim(digits) == 0:
            digits = (digits, digits)
    addgrid = ddd.pop("addgrid", None)
    if addgrid is not None:
        grid = addgrid
    at_lab_arg = ddd.pop("at_lab", None)
    gp = {_norm_key(nm): v for nm, v in ddd.items()}
    if "side" in gp:                       # R: axis(side=1, ..., ...) gets 'side' twice
        raise TypeError('formal argument "side" matched by multiple actual arguments')
    for nm in gp:
        if nm not in _R_GRAPHICAL_PARS:
            warnings.warn('"%s" is not a graphical parameter' % nm, MetaforWarning, stacklevel=2)
    gridcol = coladj(-0.2)
    if isinstance(grid, str):
        gridcol, grid = grid, True
    estim = np.asarray(x["estimate"], float)
    yval = {"tau2": lambda: x["tau2"], "tau": lambda: np.sqrt(x["tau2"]), "I2": lambda: x["I2"],
            "H2": lambda: x["H2"]}[yaxis]()
    yval = np.asarray(yval, float)
    if na_act == "na.fail" and (np.isnan(estim).any() or np.isnan(yval).any()):
        raise ValueError("Missing values in results.")
    if na_act == "na.omit":
        ok = ~(np.isnan(estim) | np.isnan(yval))
        estim, yval = estim[ok], yval[ok]
    k = len(estim)
    if callable(transf):
        estim = apply_f(transf, estim, targs)
    xlim = [np.nanmin(estim), np.nanmax(estim)] if xlim is None else sorted(float(v) for v in xlim)
    ylim = [np.nanmin(yval), np.nanmax(yval)] if ylim is None else sorted(float(v) for v in ylim)
    if at is not None:
        at = np.asarray(at, float)
        xlim = [min(xlim[0], np.nanmin(at)), max(xlim[1], np.nanmax(at))]
    tr = Trace()
    tr.plot(np.nan, np.nan, **{**gp, "xlim": list(xlim), "ylim": list(ylim), "xlab": xlab, "ylab": ylab,
                               "xaxt": "n", "yaxt": "n"})
    usr = tr.usr
    if at is None:
        at = ax_ticks(usr[0], usr[1])
    else:
        at = at[(at > usr[0]) & (at < usr[1])]
    if at_lab_arg is None:
        av = apply_f(atransf, at, targs) if callable(atransf) else at
        at_lab = fmtx(av, digits[0], drop0ifint=True)
    else:
        at_lab = at_lab_arg
    tr.axis(**{**gp, "side": 1, "at": at, "labels": at_lab})
    aty = ax_ticks(usr[2], usr[3])
    tr.axis(**{**gp, "side": 2, "at": aty, "labels": fmtx(aty, digits[1], drop0ifint=True)})
    if grid is True:
        tr.abline(v=at, lty="dotted", col=gridcol)
        tr.abline(h=aty, lty="dotted", col=gridcol)
    cols_points = color_ramp_palette(cols, k)
    for i in range(k - 1):
        if np.isnan(estim[i]) or np.isnan(estim[i + 1]) or np.isnan(yval[i]) or np.isnan(yval[i + 1]):
            continue
        estims = _approx2(estim[i], estim[i + 1])
        yvals = _approx2(yval[i], yval[i + 1])
        cols_lines = color_ramp_palette([cols_points[i], cols_points[i + 1]], 50)
        tr.segments(estims[:-1], yvals[:-1], estims[1:], yvals[1:],
                    **{**gp, "col": np.array(cols_lines, dtype=object), "lwd": lwd})
    tr.points(**{**gp, "x": estim, "y": yval, "pch": pch, "col": np.array(cols_points, dtype=object), "cex": cex})
    tr.box(**gp)
    ret = dict(estim=estim, yval=yval, col=np.array(cols_points, dtype=object))
    return finish(tr, ret, draw, ax)
