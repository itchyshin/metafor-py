# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of plot.infl.rma.uni() from the R package 'metafor' 5.3-4 (plot.infl.rma.uni.r; pinned commit
# 0031b3e) that records every graphics primitive in R's order (plot_trace).  Original R code Copyright (C) Wolfgang
# Viechtbauer; same licence (GPL-2.0-or-later).
"""plot() for the influence diagnostics object returned by influence() (uni_methods.influence)."""

import math

import numpy as np
from scipy import stats

from .plot_common import NotImplementedInPort, finish, item, na_action_in_force
from .tr_print_rma_mv import abbreviate    # the copy that agrees with R for names with spaces, digits and capitals
from .plot_trace import Trace, coladj

_PANELS = {1: "rstudent", 2: "dffits", 3: "cook.d", 4: "cov.r", 5: "tau2.del", 6: "QE.del", 7: "hat", 8: "weight"}
_MFROW = {2: (2, 1), 3: (3, 1), 4: (2, 2), 5: (5, 1), 6: (3, 2), 7: (7, 1), 8: (4, 2)}


def n2mfrow(n):
    """R: n2mfrow(n) (grDevices)."""
    if n <= 3:
        return (n, 1)
    if n <= 6:
        return ((n + 1) // 2, 2)
    if n <= 12:
        return ((n + 2) // 3, 3)
    nr = math.ceil(math.sqrt(n))
    return (nr, math.ceil(n / nr))


def _col(obj, name):
    for key in (name, name.replace(".", "_")):
        try:
            return np.asarray(obj[key], float)
        except (KeyError, TypeError):
            pass
    raise KeyError(name)


def _as_list(v):
    return list(np.atleast_1d(v)) if np.ndim(v) else [v]


def plot_infl(x, plotinf=True, plotdfbs=False, dfbsnew=False, logcov=True, slab_style=1, las=0, pch=21, bg=None,
              bg_infl=None, col_na=None, draw=True, ax=None, **ddd):
    """R: plot.infl.rma.uni().  ``x`` is the result of influence() for an rma.uni fit.  Records one trace; the
    mfrow of every group of panels is kept in ``trace.groups`` ([(first record index, (nrow, ncol)), ...]) for the
    renderer."""
    na_action_in_force()
    minlength = ddd.pop("minlength", 4)
    ddd.pop("strict", None)
    if ddd.pop("layout", None) is not None:
        pass   # R: deprecated, only a warning
    if ddd:
        raise TypeError("Unknown argument(s): " + ", ".join(ddd))
    if bg is None:
        bg = coladj(-0.35)
    if bg_infl is None:
        bg_infl = "red"
    if col_na is None:
        col_na = coladj(-0.2)
    xtype = item(x, "type", "infl.rma.uni" if item(x, "inf") is not None and item(x, "dfbs") is not None else None)
    if xtype != "infl.rma.uni":
        raise ValueError("Argument 'x' must be an object of class \"infl.rma.uni\".")
    inf = x["inf"]
    p, k, m = int(x["p"]), int(x["k"]), int(x["m"])
    which_inf = which_dfbs = []
    if isinstance(plotinf, (bool, np.bool_)):
        if plotinf:
            which_inf = list(range(1, 9))
    else:
        which_inf = [int(round(v)) for v in _as_list(plotinf) if 1 <= v <= 8]
        which_inf = list(dict.fromkeys(which_inf))
        if len(which_inf) == 0:
            raise ValueError("Incorrect specification of the 'plotinf' argument.")
        plotinf = True
    if isinstance(plotdfbs, (bool, np.bool_)):
        if plotdfbs:
            which_dfbs = list(range(1, p + 1))
    else:
        which_dfbs = [int(round(v)) for v in _as_list(plotdfbs) if 1 <= v <= p]
        which_dfbs = list(dict.fromkeys(which_dfbs))
        if len(which_dfbs) == 0:
            raise ValueError("Incorrect specification of the 'plotdfbs' argument.")
        plotdfbs = True
    if not plotinf and not plotdfbs:
        raise ValueError("At least one of the arguments 'plotinf' or 'plotdfbs' must be TRUE.")
    if not plotinf and dfbsnew:
        dfbsnew = False
    ids_all = np.asarray(x["ids"])
    # R: ids <- switch(slab.style, "1"=x$ids, "2"=x$inf$slab, "3"=abbreviate(x$inf$slab, ...)): a number is
    # truncated, a string is matched against the names "1", "2", "3", and any other single value gives NULL,
    # which axis(labels=NULL) draws as the tick positions
    if slab_style is None or np.ndim(slab_style) != 0:
        raise ValueError("EXPR must be a length 1 vector")
    if isinstance(slab_style, str):
        style = int(slab_style) if slab_style in ("1", "2", "3") else None
    else:
        is_num = isinstance(slab_style, (int, float, np.number, np.bool_)) and slab_style == slab_style
        style = int(slab_style) if is_num else None
    if style == 1:
        ids = ids_all
    elif style == 2:
        ids = np.asarray(inf["slab"])
    elif style == 3:
        ids = np.asarray(abbreviate(list(inf["slab"]), minlength), dtype=object)
    else:
        ids = None
    is_infl = np.asarray(x["is_infl"], bool)

    tr = Trace()
    tr.groups = []

    def panel(zi, name, ylim_f, hlines, log=False, need_finite=False):
        not_na = ~np.isnan(zi)
        zi = zi[not_na]
        len_ids = len(ids_all) - int(np.sum(~not_na))
        ids_infl = is_infl[not_na]
        lab_ids = None if ids is None else ids[not_na]
        if np.any(~np.isnan(zi)):
            lim = ylim_f(zi)
            kw = dict(xlim=[1, len_ids], ylim=list(lim), xaxt="n", main=name, xlab="", ylab="", las=las)
            if log:
                kw["log"] = "y"
            tr.plot(np.nan, np.nan, **kw)
            idx = np.arange(1, len_ids + 1)
            tr.axis(side=1, at=idx, labels=lab_ids, xlab="", las=las)
            for h, lt in hlines:
                tr.abline(h=h, lty=lt)
            tr.lines(idx, zi)
            tr.points(x=idx, y=zi, bg=bg, pch=pch)
            sel = idx[ids_infl]
            tr.points(x=None if len(sel) == 0 else sel, y=None if len(sel) == 0 else zi[ids_infl], bg=bg_infl,
                      pch=pch)
        elif need_finite:
            # R: the dfbs panels have no all-NA branch (as with k = p), so plot.window() gets c(Inf, -Inf)
            raise ValueError("need finite 'ylim' values")
        else:
            tr.plot(np.nan, np.nan, xlim=[0, 1], ylim=[0, 1], xaxt="n", yaxt="n", main=name, xlab="", ylab="")

    q025, q975 = stats.norm.ppf(0.025), stats.norm.ppf(0.975)
    dthr = 3 * math.sqrt(p / (k - p)) if k > p else math.inf    # R: 3*sqrt(p/0) = Inf
    cfg = {
        1: (lambda z: (min(min(z.min(), -2), q025) * 1.05, max(max(z.max(), 2), q975) * 1.05),
            [(0, "dashed"), ([q025, q975], "dotted")]),
        2: (lambda z: (min(z.min(), -dthr) * 1.05, max(z.max(), dthr) * 1.05),
            [(0, "dashed"), (dthr, "dotted"), (-dthr, "dotted")]),
        3: (lambda z: (0.0, z.max() * 1.05), [(float(stats.chi2.ppf(0.5, df=m)), "dotted")]),
        4: (lambda z: (z.min(), z.max()), [(1, "dashed")]),
        5: (lambda z: (z.min(), z.max()), [(float(np.ravel(x["tau2"])[0]), "dashed")]),
        6: (lambda z: (z.min(), z.max()), [(float(x["QE"]), "dashed"), (k - p, "dotted")]),
        7: (lambda z: (0.0, max(z.max(), 3 * p / k) * 1.05), [(p / k, "dashed"), (3 * p / k, "dotted")]),
        8: (lambda z: (0.0, z.max() * 1.05), [(100 / k, "dashed")]),
    }
    page_slots = 0
    if plotinf:
        np_inf = len(which_inf)
        mf = _MFROW.get(np_inf, (1, 1))
        tr.groups.append((len(tr.records), mf))
        page_slots = mf[0] * mf[1]
        for w in which_inf:
            lim_f, hl = cfg[w]
            panel(_col(inf, _PANELS[w]), _PANELS[w], lim_f, hl, log=(w == 4 and logcov))
    if plotdfbs:
        np_dfbs = len(which_dfbs)
        if plotinf and (len(which_inf) + np_dfbs <= page_slots):
            pass
        else:
            tr.groups.append((len(tr.records), n2mfrow(np_dfbs)))
        names = item(x["dfbs"], "_colnames")
        if names is None:       # influence() result: the dfbs columns are the coefficient names
            names = [n for n in x["dfbs"].keys() if n not in ("slab", "digits")]
        names = list(names)
        for w in which_dfbs:
            zi = np.asarray(x["dfbs"][names[w - 1]], float)
            panel(zi, "dfbs:  " + names[w - 1], lambda z: (z.min() * 1.05, z.max() * 1.05),
                  [(0, "dashed"), (1, "dotted"), (-1, "dotted")], need_finite=True)
    return finish(tr, {}, draw, ax)
