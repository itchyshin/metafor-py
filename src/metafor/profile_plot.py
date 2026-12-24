# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of plot.profile.rma() from the R package 'metafor' 5.3-4 (plot.profile.rma.r; pinned commit
# 0031b3e) that records every graphics primitive in R's order (plot_trace).  Original R code Copyright (C) Wolfgang
# Viechtbauer; same licence (GPL-2.0-or-later).
"""plot() for a profile.rma object (profiles of one or of several components)."""

import numpy as np
from scipy import stats

from .rma_uni import _level
from .plot_common import finish
from .plot_trace import Trace


def _g(x, name, default=None):
    try:
        v = x[name]
    except (KeyError, TypeError):
        v = None
    return default if v is None else v


def _n2mfrow(n):
    """R: grDevices::n2mfrow(n) (rows, columns of a panel grid for n plots)."""
    n = int(n)
    if n <= 3:
        return (n, 1)
    if n <= 6:
        return ((n + 1) // 2, 2)
    if n <= 12:
        return ((n + 2) // 3, 3)
    nr = int(np.ceil(np.sqrt(n)))
    return (nr, int(np.ceil(n / nr)))


def _components(x):
    """The single-component profiles of a profile object with comps > 1 (R: x[[1]], ..., x[[comps]])."""
    parts = _g(x, "parts")
    if parts is None:
        vals = list(x.values()) if hasattr(x, "values") else list(x)
        parts = [v for v in vals if hasattr(v, "keys") and "vc" in v]
    return list(parts)


def _expand1(v, k, name):
    """R: .expand1(): a single value is repeated k times."""
    if isinstance(v, str) or np.ndim(v) == 0:
        return [v] * k
    v = list(v)
    return v * k if len(v) == 1 else v


def _plot_one(tr, x, xlim, ylim, pch, xlab, ylab, main, refline, cline, auto_lim=False, ddd=None):
    """R: the comps == 1 branch of plot.profile.rma(), recorded on the trace ``tr``.  ``auto_lim``: limits that
    are None stay unset (R: xlim=NULL / ylim=NULL, the range of the plotted values)."""
    vals = list(x.values()) if hasattr(x, "values") else list(x)
    xv = np.asarray(vals[0], float)
    yv = np.asarray(vals[1], float)
    vc, maxll = float(x["vc"]), float(x["maxll"])
    # R: xlim <- x$xlim; ylim <- x$ylim.  The profile of an rma.mv component stores no xlim (NULL in R: the
    # range of the plotted values)
    if xlim is None and not auto_lim and _g(x, "xlim") is not None:
        xlim = list(np.asarray(x["xlim"], float))
    if ylim is None and not auto_lim and _g(x, "ylim") is not None:
        ylim = list(np.asarray(x["ylim"], float))
    is_exp = _g(x, "exp") is True
    if xlab is None:
        xlab = _g(x, "xlab", "expression(paste(tau, \" Value\"))" if _g(x, "sqrt") is True
                  else "expression(paste(tau^2, \" Value\"))")
    if ylab is None:
        pre = "Restricted " if x["method"] == "REML" else ""
        ylab = pre + ("Likelihood" if is_exp else "Log-Likelihood")
    if main is None:
        main = _g(x, "title", "expression(paste(\"Profile Plot for \", tau))" if _g(x, "sqrt") is True
                  else "expression(paste(\"Profile Plot for \", tau^2))")
    if xv.min() <= vc and xv.max() >= vc:
        pos = int(np.argmax(xv >= vc))
        xv = np.r_[xv[:pos], vc, xv[pos:]]
        yv = np.r_[yv[:pos], maxll, yv[pos:]]
    ddd = ddd or {}
    # a 'bty' in '...' comes after R's own bty="l" in the call and is the one the device uses
    tr.plot(xv, yv, type="n", xlab=xlab, ylab=ylab, main=main, **{"bty": "l", **ddd},
            xlim=None if xlim is None else list(xlim), ylim=None if ylim is None else list(ylim))
    if refline:
        tr.abline(v=vc, lty="dotted")
        tr.abline(h=maxll, lty="dotted")
    if cline is True:
        cline = 0.05
    if cline is not False and cline is not None and np.ndim(cline) == 0:
        cl = _level(cline)
        if is_exp:
            hval = float(np.exp(np.log(maxll) - stats.chi2.ppf(1 - cl, df=1) / 2))
        else:
            hval = maxll - float(stats.chi2.ppf(1 - cl, df=1)) / 2
        tr.abline(h=hval, lty="dotted")
    tr.points(xv, yv, type="o", pch=pch, **{k: v for k, v in ddd.items() if k != "log"})


def draw_profile(x, draw=True, ax=None, pch=19, xlab=None, ylab=None, main=None, refline=True, cline=False, **ddd):
    """R: the drawing that ``profile(..., plot=TRUE)`` makes (profile.rma.uni / .mv / .ls / .uni.selmodel).

    One component: ``plot(sav, ...)``, as :func:`plot_profile`.  Several components: R calls the profile method once
    per component with ``plot=TRUE`` (after ``par(mfrow=n2mfrow(comps))``), so each panel is drawn from that
    component's own object: a REML fit reads "Restricted Log-Likelihood", and ``refline`` and every other argument in
    ``...`` reach each panel.  (``plot_profile`` on the whole object follows R's ``plot(profile(x))`` instead.)
    The limits are those stored in each component (R does not pass the profile's ``xlim`` / ``ylim`` to ``plot``).
    """
    comps = int(_g(x, "comps", 1))
    if comps == 1:
        return plot_profile(x, pch=pch, xlab=xlab, ylab=ylab, main=main, refline=refline, cline=cline, draw=draw,
                            ax=ax, **ddd)
    parts = _components(x)
    if len(parts) != comps:
        raise ValueError("The profile object does not hold %d components." % comps)
    ddd = {k: v for k, v in ddd.items() if k not in ("time", "LB", "startmethod", "sub1", "sqrt", "exp", "pred",
                                                    "blup", "code1", "code2", "code3", "code4")}
    if "type" in ddd:
        raise TypeError('formal argument "type" matched by multiple actual arguments')
    tr = Trace()
    tr.groups = [(0, _n2mfrow(comps))]
    for part in parts:
        # R: metafor::profile.<class>(..., <component> = pos, plot = TRUE) -> plot(sav, ...) on the component
        _plot_one(tr, part, None, None, pch, xlab, ylab, main, refline, cline, ddd=ddd)
    return finish(tr, {}, draw, ax)


def plot_profile(x, xlim=None, ylim=None, pch=19, xlab=None, ylab=None, main=None, refline=True, cline=False,
                 draw=True, ax=None, **ddd):
    """R: plot.profile.rma(): plot of a profile likelihood (one panel per profiled component).

    Parameters
    ----------
    x : dict
        A profile object as returned by ``profile()``.  For one component its first two elements are the grid of
        parameter values and the profile (restricted) log-likelihood, plus ``comps``, ``xlim``, ``ylim``, ``vc``,
        ``maxll``, ``method``, ``exp``, ``xlab`` and ``title``.  For several components (``comps`` > 1) it holds one
        such profile per component (under ``parts``, or as its own elements, as in R).
    xlim, ylim : pair of float, optional
        Axis limits (default: those stored in the profile; a component that stores none, as the x-axis limits
        of the components of an rma.mv profile, gets the range of its plotted values, as in R).
    pch : plotting symbol (default 19).
    xlab, ylab, main : str, optional
        Axis labels and title.  With several components a single value is used for every panel and a list gives
        one value per panel.
    refline : bool
        Whether to add dotted lines at the parameter estimate and at its log-likelihood.  As in R, this argument
        is not passed on to the panels of a profile with several components (the lines are always drawn there).
    cline : bool or float
        Whether to add a horizontal line at the cutoff of the likelihood ratio confidence interval (True: the 95%
        interval; a number: that confidence level).

    Returns
    -------
    PlotData
        With ``trace`` (the graphics primitives in R's order; for several components ``trace.groups`` holds the
        panel grid, R's ``par(mfrow=n2mfrow(comps))``), and ``fig`` / ``ax`` when ``draw=True``.

    Notes
    -----
    As in R, the y-axis label of a profile with several components is "Log-Likelihood" (or "Likelihood") for
    REML fits as well: R builds the label from the ``method`` element of the outer object, which only the
    single-component profiles carry.
    """
    comps = int(_g(x, "comps", 1))
    ddd = {k: v for k, v in ddd.items() if k not in ("time", "LB", "startmethod", "sub1", "sqrt", "exp", "pred",
                                                    "blup", "code1", "code2", "code3", "code4")}
    # what is left goes to plot() and points(), as R's '...' does (e.g. las, cex, col)
    if "type" in ddd:      # R sets it itself in plot(x, y, type="n", ...) and points(x, y, type="o", ...)
        raise TypeError('formal argument "type" matched by multiple actual arguments')
    tr = Trace()
    if comps == 1:
        _plot_one(tr, x, xlim, ylim, pch, xlab, ylab, main, refline, cline, ddd=ddd)
        return finish(tr, {}, draw, ax)
    parts = _components(x)
    if len(parts) != comps:
        raise ValueError("The profile object does not hold %d components." % comps)
    tr.groups = [(0, _n2mfrow(comps))]
    # R: ylab comes from x$exp and x$method of the outer object (absent there, so no "Restricted " prefix)
    outer_method = _g(x, "method")
    outer_exp = _g(x, "exp") is True
    if ylab is None:
        ylabs = [("Restricted " if outer_method == "REML" else "") + ("Likelihood" if outer_exp else "Log-Likelihood")
                 ] * comps
    else:
        ylabs = _expand1(ylab, comps, "ylab")
    xlabs = None if xlab is None else _expand1(xlab, comps, "xlab")
    mains = None if main is None else _expand1(main, comps, "main")
    for j, part in enumerate(parts):
        # R: lplot(x[[j]], xlim=, ylim=, pch=, xlab=, ylab=, main=, cline=, ...) (refline keeps its default)
        # the components of an rma.mv profile carry ylim but no xlim (R then passes xlim=NULL: the range of
        # the plotted values)
        xl = xlim if xlim is not None else _g(part, "xlim")
        yl = ylim if ylim is not None else _g(part, "ylim")
        _plot_one(tr, part, xl, yl, pch, None if xlabs is None else xlabs[j], ylabs[j],
                  None if mains is None else mains[j], True, cline, auto_lim=True, ddd=ddd)
    return finish(tr, {}, draw, ax)
