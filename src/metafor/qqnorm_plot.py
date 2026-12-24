# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of qqnorm.rma.uni(), qqnorm.rma.mh() and qqnorm.rma.peto() from the R package 'metafor'
# 5.3-4 (qqnorm.rma.*.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer;
# same licence (GPL-2.0-or-later).
"""qqnorm(): normal quantile-quantile plot of the (standardized) residuals.

The pseudo confidence envelope (``envelope=True``, the default for rma.uni) is simulated as in R: ``reps``
vectors of standard normal draws are multiplied by I - H, sorted, and their level/2 and 1 - level/2 quantiles
are smoothed with supsmu().  The draws come from a translation of R's own generator (Mersenne-Twister,
normal deviates by inversion), so ``seed=`` gives the envelope R draws after ``set.seed(seed)``.
"""

import numpy as np
from ._rhelp import quantile7 as _q7

from scipy.stats import norm

from .rma_uni import _level
from .plot_common import (chkclass, cls, finish, hat_matrix_uni, not_na_yivi_of, rstandard_uni,
                        rstudent_uni, scalar, slab_of)
from .r_graphics_funs import supsmu
from .plot_trace import NA, Trace, coladj, ppoints, r_order


def _rstandard_mhpeto(x):
    """R: rstandard.rma.mh() / rstandard.rma.peto() (na.omit)."""
    yi_f = np.asarray(x.yi_f, float)
    resid = yi_f - scalar(x.beta)
    resid = np.where(np.abs(resid) < 100 * np.finfo(float).eps, 0.0, resid)
    seresid = np.sqrt(np.asarray(x.vi_f, float))
    stresid = resid / seresid
    keep = not_na_yivi_of(x)
    return dict(resid=resid[keep], se=seresid[keep], z=stresid[keep], slab=slab_of(x)[keep])


def _rstudent_mhpeto(x):
    """R: rstudent.rma.mh() / rstudent.rma.peto() (leave-one-out refits; na.omit)."""
    from . import uni_methods
    res = uni_methods.rstudent(x)
    return dict(resid=np.asarray(res["resid"], float), se=np.asarray(res["se"], float),
                z=np.asarray(res["z"], float), slab=np.asarray(res["slab"], dtype=object))


def r_rnorm(n):
    """R: rnorm(n) with the default "Inversion" method, from the current state of R's generator
    (two uniforms per deviate: u = floor(2^27 * u1) + u2; qnorm(u / 2^27))."""
    from . import r_rng
    from ._rtet_pnorm import qnorm as _qnorm
    out = np.empty(int(n))
    big = 134217728.0
    for i in range(int(n)):
        u = r_rng.unif_rand()
        u = int(big * u) + r_rng.unif_rand()
        out[i] = _qnorm(u / big)
    return out


def qqnorm(y, type="rstandard", pch=21, col=None, bg=None, grid=False, envelope=None, level=None,
           bonferroni=False, reps=1000, smooth=True, bass=0, label=False, offset=0.3, pos=13, lty=None,
           seed=None, draw=True, ax=None, _trace=None, **ddd):
    """R: qqnorm() for rma.uni / rma.ls / rma.mh / rma.peto objects.

    ``type`` is "rstandard" or "rstudent" (for rma.mh / rma.peto objects the studentized residuals come from
    the leave-one-out refits of rstudent()).  ``seed`` fixes the draws of the envelope (R: the ``seed``
    argument passed through ``...``; the same seed gives R's envelope).  Without ``seed`` the draws continue
    the current stream of the generator, as in R.  Returns a PlotData (x, y, trace, fig, ax, usr)."""
    # R: qqnorm.rma.uni() (and rstandard() / rstudent() behind it), qqnorm.rma.mv() and qqnorm.rma.glmm()
    chkclass(y, must="rma", notav=("rma.mv", "rma.glmm", "robust.rma", "rma.gen", "rma.uni.selmodel"), argname="y")
    is_uni = cls(y) in ("RmaUni", "RmaLs", "RmaUniTrimfill")
    if type not in ("rstandard", "rstudent"):
        raise ValueError("'arg' should be one of “rstandard”, “rstudent”")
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
        envelopecol = coladj(-0.15)
        draw_envelope = bool(envelope) if isinstance(envelope, (bool, np.bool_)) else True
        if isinstance(envelope, str):
            envelopecol = envelope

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
        # R: qqnorm.rma.mh() and qqnorm.rma.peto() have no 'lty' argument; one given through '...' reaches
        # abline(a=0, b=1, lty="solid", ...), where R stops with this message
        if lty is not None:
            raise TypeError('formal argument "lty" matched by multiple actual arguments')
        lty = ["solid", "dotted"]

    if is_uni:
        res = rstandard_uni(y) if type == "rstandard" else rstudent_uni(y)
    else:
        res = _rstandard_mhpeto(y) if type == "rstandard" else _rstudent_mhpeto(y)
    not_na = ~np.isnan(res["z"])
    zi = res["z"][not_na]
    slab = res["slab"][not_na]
    ordv = r_order(zi)
    slab = slab[ordv]

    tr = Trace() if _trace is None else _trace
    sav = tr.qqnorm(zi, pch=pch, col=col, bg=bg, bty="l", **ddd)
    env_lb = env_ub = None
    if draw_envelope:
        lvl = _level(y.level if level is None else level)
        kk = int(y.k)
        if seed is not None:
            from . import r_rng
            r_rng.set_seed(seed)
        dat = r_rnorm(kk * int(reps)).reshape((kk, int(reps)), order="F")   # R: matrix(rnorm(k*reps), nrow=k)
        ImH = np.eye(kk) - hat_matrix_uni(y)
        ei = np.sort(ImH @ dat, axis=0)
        p_lo = (lvl / 2) / kk if bonferroni else lvl / 2
        lb = np.array([_q7(r, p_lo) for r in ei])               # R: quantile(type = 7)
        ub = np.array([_q7(r, 1 - p_lo) for r in ei])

        def _qq(v):        # R: qqnorm(v, plot.it = FALSE) (recorded, not drawn)
            tr._add("qqnorm", (v,), {"plot_it": False})
            return dict(x=norm.ppf(ppoints(len(v)))[np.argsort(np.argsort(v, kind="stable"), kind="stable")], y=v)
        env_lb, env_ub = _qq(lb), _qq(ub)
        if smooth:
            env_lb = supsmu(env_lb["x"], env_lb["y"], bass=bass)
            env_ub = supsmu(env_ub["x"], env_ub["y"], bass=bass)
        tr.polygon(np.r_[env_lb["x"], env_ub["x"][::-1]], np.r_[env_lb["y"], env_ub["y"][::-1]], col=envelopecol,
                   border=NA, **ddd)
        tr.lines(env_lb["x"], env_lb["y"], lty=lty[1], **ddd)
        tr.lines(env_ub["x"], env_ub["y"], lty=lty[1], **ddd)
    if grid is True:
        tr.grid(col=gridcol)
        tr.box(bty="l", **ddd)
    tr.abline(a=0, b=1, lty=lty[0], **ddd)
    tr.points(sav["x"], sav["y"], pch=pch, col=col, bg=bg, **ddd)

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
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=pos, offset=offset, **ddd)
                if pos == 13:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=1 if pos_x[i] - pos_y[i] >= 0 else 3, offset=offset, **ddd)
                if pos == 24:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=2 if pos_x[i] - pos_y[i] <= 0 else 4, offset=offset, **ddd)
    elif isinstance(label, str) and is_uni:   # R: label = "out": the points outside the envelope (mh/peto: none)
        if env_lb is None:
            raise ValueError("object 'temp.lb' not found")
        pos_x = sav["x"][ordv]
        pos_y = sav["y"][ordv]
        for i in range(int(y.k)):
            if pos_y[i] < env_lb["y"][i] or pos_y[i] > env_ub["y"][i]:
                if pos <= 4:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=pos, offset=offset, **ddd)
                if pos == 13:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=1 if pos_x[i] - pos_y[i] >= 0 else 3, offset=offset, **ddd)
                if pos == 24:
                    tr.text(pos_x[i], pos_y[i], slab[i], pos=2 if pos_x[i] - pos_y[i] <= 0 else 4, offset=offset, **ddd)
    return finish(tr, ret, draw, ax)
