# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of plot.profile.rma() from the R package 'metafor' 5.3-4 (plot.profile.rma.r; pinned commit
# 0031b3e) that records every graphics primitive in R's order (w3_trace).  Original R code Copyright (C) Wolfgang
# Viechtbauer; same licence (GPL-2.0-or-later).
"""plot() for a profile.rma object (only the plot is ported here; the profile likelihood is not computed)."""

import numpy as np
from scipy import stats

from .rma_uni import _level
from .w3_common import NotImplementedInPort, finish
from .w3_trace import Trace


def _g(x, name, default=None):
    try:
        v = x[name]
    except (KeyError, TypeError):
        v = None
    return default if v is None else v


def plot_profile(x, xlim=None, ylim=None, pch=19, xlab=None, ylab=None, main=None, refline=True, cline=False,
                 draw=True, ax=None, **ddd):
    """R: plot.profile.rma() for a profile of one variance component.

    ``x`` is the profile.rma list (dict with R's names): its first two elements are the grid of parameter values
    and the profile log-likelihood, plus comps, xlim, ylim, vc, maxll, method, exp, xlab and title.  Profiles of
    several components (comps > 1) are not ported."""
    comps = int(_g(x, "comps", 1))
    if comps > 1:
        raise NotImplementedInPort("plot.profile() for profiles of several components is not ported.")
    ddd = {k: v for k, v in ddd.items() if k not in ("time", "LB", "startmethod", "sub1", "sqrt", "exp", "pred",
                                                    "blup", "code1", "code2", "code3", "code4")}
    if ddd:
        raise TypeError("Unknown argument(s): " + ", ".join(ddd))
    vals = list(x.values()) if hasattr(x, "values") else list(x)
    xv = np.asarray(vals[0], float)
    yv = np.asarray(vals[1], float)
    vc, maxll = float(x["vc"]), float(x["maxll"])
    if xlim is None:
        xlim = list(np.asarray(x["xlim"], float))
    if ylim is None:
        ylim = list(np.asarray(x["ylim"], float))
    is_exp = _g(x, "exp") is True
    if xlab is None:
        xlab = _g(x, "xlab", "expression(paste(tau^2, \" Value\"))")
    if ylab is None:
        pre = "Restricted " if x["method"] == "REML" else ""
        ylab = pre + ("Likelihood" if is_exp else "Log-Likelihood")
    if main is None:
        main = _g(x, "title", "expression(paste(\"Profile Plot for \", tau^2))")
    if xv.min() <= vc and xv.max() >= vc:
        pos = int(np.argmax(xv >= vc))
        xv = np.r_[xv[:pos], vc, xv[pos:]]
        yv = np.r_[yv[:pos], maxll, yv[pos:]]
    tr = Trace()
    tr.plot(xv, yv, type="n", xlab=xlab, ylab=ylab, main=main, bty="l", xlim=list(xlim), ylim=list(ylim))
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
    tr.points(xv, yv, type="o", pch=pch)
    return finish(tr, {}, draw, ax)
