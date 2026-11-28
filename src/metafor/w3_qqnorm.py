# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of qqnorm.rma.uni(), qqnorm.rma.mh() and qqnorm.rma.peto() from the R package 'metafor'
# 5.3-4 (qqnorm.rma.*.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer;
# same licence (GPL-2.0-or-later).
"""qqnorm(): normal quantile-quantile plot of the (standardized) residuals.

Not ported: ``envelope=TRUE`` (R simulates ``reps`` draws with its own RNG and smooths with supsmu();
a different RNG would give a different envelope, so NotImplementedInPort is raised).  rstudent residuals
of rma.mh / rma.peto objects are not ported either.
"""

import numpy as np

from .w3_common import (NotImplementedInPort, cls, finish, not_na_yivi_of, rstandard_uni, rstudent_uni, scalar,
                        slab_of)
from .w3_trace import NA, Trace, coladj, r_order


def _rstandard_mhpeto(x):
    """R: rstandard.rma.mh() / rstandard.rma.peto() (na.omit)."""
    yi_f = np.asarray(x.yi_f, float)
    resid = yi_f - scalar(x.beta)
    resid = np.where(np.abs(resid) < 100 * np.finfo(float).eps, 0.0, resid)
    seresid = np.sqrt(np.asarray(x.vi_f, float))
    stresid = resid / seresid
    keep = not_na_yivi_of(x)
    return dict(resid=resid[keep], se=seresid[keep], z=stresid[keep], slab=slab_of(x)[keep])


def qqnorm(y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None, level=None,
           bonferroni=False, reps=1000, smooth=True, bass=0, label=False, offset=0.3, pos=13, lty=None,
           draw=True, ax=None, _trace=None):
    """R: qqnorm() for rma.uni / rma.mh / rma.peto objects.  Returns a PlotData (x, y, trace, fig, ax, usr)."""
    is_uni = cls(y) == "RmaUni" and getattr(y, "model", "rma.uni") == "rma.uni"
    if not (is_uni or cls(y) in ("RmaMh", "RmaPeto")):
        raise ValueError("Class '%s' not available for this method." % cls(y))
    if type not in ("rstandard", "rstudent"):
        raise ValueError("'arg' should be one of 'rstandard', 'rstudent'")
    if y.k == 1:
        raise ValueError("Stopped because k = 1.")
    if np.ndim(label) != 0 and len(label) != 1:
        raise ValueError("Argument 'label' should be of length 1.")

    draw_envelope = False
    if is_uni:
        if envelope is None:
            envelope = True
        if isinstance(label, str) and label == "out" and isinstance(envelope, (bool, np.bool_)):
            envelope = True
        draw_envelope = bool(envelope) if isinstance(envelope, (bool, np.bool_)) else True
        if draw_envelope:
            raise NotImplementedInPort("qqnorm(envelope=TRUE) draws the pseudo confidence envelope from %d random "
                                       "normal draws (R's RNG) and smooths it with supsmu(); not ported. Use "
                                       "envelope=False." % reps)

    col = "black" if col is None else col
    bg = coladj(-0.35) if bg is None else bg
    gridcol = coladj(-0.2)
    if isinstance(grid, str):
        gridcol, grid = grid, True
    if is_uni:
        if lty is None:
            lty = ["solid", "dotted"]
        elif np.ndim(lty) == 0:
            lty = [lty, lty]
    else:
        lty = ["solid", "dotted"]

    if is_uni:
        res = rstandard_uni(y) if type == "rstandard" else rstudent_uni(y)
    else:
        if type == "rstudent":
            raise NotImplementedInPort("qqnorm(type='rstudent') for rma.mh / rma.peto objects is not ported.")
        res = _rstandard_mhpeto(y)
    not_na = ~np.isnan(res["z"])
    zi = res["z"][not_na]
    slab = res["slab"][not_na]
    ordv = r_order(zi)
    slab = slab[ordv]

    tr = Trace() if _trace is None else _trace
    sav = tr.qqnorm(zi, pch=pch, col=col, bg=bg, bty="l")
    if grid is True:
        tr.grid(col=gridcol)
        tr.box(bty="l")
    tr.abline(a=0, b=1, lty=lty[0])
    tr.points(sav["x"], sav["y"], pch=pch, col=col, bg=bg)

    ret = dict(x=sav["x"], y=sav["y"])
    if (isinstance(label, str) and label == "none") or label is False:
        return finish(tr, ret, draw, ax)
    if (isinstance(label, str) and label == "all") or label is True:
        label = y.k
    if not isinstance(label, str) and label is not None:
        label = int(round(label))
        if label < 1 or label > y.k:
            raise ValueError("Out of range value for 'label' argument.")
        pos_x = sav["x"][ordv]
        pos_y = sav["y"][ordv]
        dev = np.abs(pos_x - pos_y)
        for i in range(int(y.k)):
            if np.sum(dev > dev[i]) < label:
                if pos <= 4:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=pos, offset=offset)
                if pos == 13:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=1 if pos_x[i] - pos_y[i] >= 0 else 3, offset=offset)
                if pos == 24:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=2 if pos_x[i] - pos_y[i] <= 0 else 4, offset=offset)
    return finish(tr, ret, draw, ax)
