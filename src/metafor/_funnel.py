# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of funnel() from the R package 'metafor' 5.3-4 (funnel.r, funnel.rma.r, funnel.default.r;
# pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  Same
# licence (GPL-2.0-or-later).  See src/metafor/PROVENANCE-S4S7.md for what is copied versus adapted.
"""funnel(): the R generic.  It sends ``x`` to the method R would pick:

* a fitted model (rma.uni, a trimfill() result, rma.uni.selmodel, rma.mh, rma.peto, rma.mv, rma.glmm, rma.ls):
  funnel.rma()
* numbers (``funnel(yi, vi)``, ``funnel(yi, sei=)``): funnel.default()

Every method records R's graphics calls in order (see plot_trace), draws them with matplotlib and
returns R's invisible data frame (x, y, slab [, fill]) plus ``trace``.  ``refline=float('nan')``
stands for R's ``refline=NULL``.
"""


def funnel(x, *args, **kw):
    """R: funnel().  Dispatches on ``x`` like R (funnel.rma, funnel.default); see the module docstring.
    ``draw=False`` only records the plot."""
    from . import funnel_plot
    if hasattr(x, "yi_f") or (hasattr(x, "beta") and hasattr(x, "method")):
        return funnel_plot.funnel_rma(x, *args, **kw)
    if hasattr(x, "beta") or hasattr(x, "int_only"):
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    if (hasattr(x, "keys") or isinstance(x, str)) and not args and all(kw.get(a) is None for a in ("vi", "sei")):
        # R: funnel(dat) with an escalc() data frame goes to funnel.default(), which needs the variances
        raise ValueError("Must specify the 'vi' or 'sei' argument.")
    return funnel_plot.funnel_default(x, *args, **kw)
