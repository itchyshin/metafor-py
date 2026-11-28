# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of funnel.rma() from the R package 'metafor' 5.3-4 (funnel.rma.r, funnel.r;
# pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  Same
# licence (GPL-2.0-or-later).  See PROVENANCE-S4S7.md for what is copied versus adapted.
"""funnel(): funnel plot (matplotlib) that also returns the plotted data like R does.

The numeric return value (``x``, ``y``, ``slab`` [, ``fill``]) is the parity target; the
figure itself is a faithful re-drawing with matplotlib, not a pixel copy of R's base graphics.
Not ported: trim-and-fill objects (``fill``), rma.mv/rma.ls input, ``legend`` (accepted, ignored).
"""

import numpy as np
from scipy import stats

from ._plot_utils import PlotData, coladj_light, fmtx, r_pretty, setlab
from .rma_uni import NotImplementedInPort, _level
from . import uni_methods

_YAXES = ("sei", "vi", "seinv", "vinv", "ni", "ninv", "sqrtni", "sqrtninv", "lni", "wi")
_YLAB = {"sei": "Standard Error", "vi": "Variance", "seinv": "Inverse Standard Error",
         "vinv": "Inverse Variance", "ni": "Sample Size", "ninv": "Inverse Sample Size",
         "sqrtni": "Square Root Sample Size", "sqrtninv": "Inverse Square Root Sample Size",
         "lni": "Log Sample Size", "wi": "Weight (in %)"}


def _fname(f):
    return "FALSE" if not callable(f) else getattr(f, "__name__", "fun")


def funnel(x, yaxis="sei", xlim=None, ylim=None, xlab=None, ylab=None, slab=None, steps=5, at=None,
           atransf=None, targs=None, digits=None, level=None, addtau2=False, type="rstandard",
           back=None, shade=None, hlines=None, refline=None, lty=(3, 3), pch=19, col="black", bg=None,
           label=False, offset=0.4, legend=False, ax=None, draw=True, **ddd):
    """R: funnel() / funnel.rma().  Returns a PlotData (dict) with x, y, slab; ``.fig``/``.ax`` hold the figure.

    ``refline=None`` means "use the default" (the pooled estimate, or 0 for models with moderators);
    pass ``refline=float('nan')`` for R's ``refline=NULL`` (label reference = mean of yi).
    ``draw=False`` skips matplotlib and only computes the returned data.
    """
    if yaxis not in _YAXES:
        raise ValueError("'arg' should be one of " + ", ".join(repr(a) for a in _YAXES))
    if type not in ("rstandard", "rstudent"):
        raise ValueError("'arg' should be one of 'rstandard', 'rstudent'")
    if getattr(x, "yi", None) is None or getattr(x, "vi", None) is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    if hasattr(x, "Z") and getattr(x, "model", "") == "rma.ls":
        raise NotImplementedInPort("funnel() for rma.ls objects is not ported.")
    if x.__class__.__name__ == "RmaMv" and not x.int_only:
        raise NotImplementedInPort("funnel() for rma.mv models with moderators is not ported.")
    lvl_in = x.level if level is None else level
    if yaxis in ("ni", "ninv", "sqrtni", "sqrtninv", "lni") and getattr(x, "ni", None) is None:
        raise ValueError("No sample size information stored in model object.")
    if digits is None:
        digits = (2, 0) if yaxis == "ni" else ((2, 2) if yaxis == "wi" else (2, 3))
    elif np.ndim(digits) == 0:
        digits = (int(digits), int(digits))
    lty = (lty, lty) if np.ndim(lty) == 0 else tuple(lty)

    refline2 = ddd.pop("refline2", None)
    level2 = ddd.pop("level2", None)
    lty2 = ddd.pop("lty2", 3)
    ci_res = ddd.pop("ci_res", 1000)
    if ddd:
        raise TypeError("Unknown argument(s): " + ", ".join(ddd))

    slab_all = list(x.slab) if slab is None else list(slab)
    if slab is not None and len(slab_all) != x.k_all:
        raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the original "
                         "dataset (%d)." % (len(slab_all), x.k_all))
    int_only = bool(x.int_only)
    if int_only:
        if refline is None:
            refline = float(np.ravel(x.beta)[0])
        if addtau2 and x.__class__.__name__ == "RmaMv":
            addtau2 = False
        yi = np.asarray(x.yi, float)
        vi = np.asarray(x.vi, float)
        ni = None if getattr(x, "ni", None) is None else np.asarray(x.ni, float)
        sei = np.sqrt(vi)
        not_na = getattr(x, "not_na_yivi", None)
        not_na = np.asarray(x.not_na if not_na is None else not_na, bool)
        if slab is not None and x.subset is not None:
            slab_all = [s for s, m in zip(slab_all, np.asarray(x.subset)) if m] if np.asarray(x.subset).dtype == bool \
                else [slab_all[i] for i in np.asarray(x.subset)]
        slab_v = [s for s, kp in zip(slab_all, not_na) if kp] if len(slab_all) == len(not_na) else list(slab_all)
        if xlab is None:
            xlab = setlab(x.measure, "FALSE", _fname(atransf), 1)
    else:
        if refline is None:
            refline = 0.0
        addtau2 = False
        res = uni_methods.rstandard(x) if type == "rstandard" else uni_methods.rstudent(x)
        resid = np.asarray(res["resid"], float)
        keep = ~np.isnan(resid)
        yi = resid[keep]
        sei = np.asarray(res["se"], float)[keep]
        ni = None if getattr(x, "ni_f", None) is None else np.asarray(x.ni_f, float)[keep]
        vi = sei ** 2
        slab_v = [s for s, kp in zip(slab_all, keep) if kp] if len(slab_all) == len(keep) else list(slab_all)
        if xlab is None:
            xlab = "Residual Value"
    if getattr(x, "model", "") == "rma.ls":
        addtau2 = False
    tau2 = float(np.ravel(x.tau2)[0]) if addtau2 else 0.0

    if yaxis == "wi":
        weights = uni_methods.weights(x)
    if ylab is None:
        ylab = _YLAB[yaxis]

    # ---- y-axis limits ----
    with np.errstate(divide="ignore"):
        if ylim is None:
            if yaxis == "sei":
                ylim = [sei.max(), 0.0]
            elif yaxis == "vi":
                ylim = [vi.max(), 0.0]
            elif yaxis == "seinv":
                ylim = [(1 / sei).min(), (1 / sei).max()]
            elif yaxis == "vinv":
                ylim = [(1 / vi).min(), (1 / vi).max()]
            elif yaxis == "ni":
                ylim = [np.nanmin(ni), np.nanmax(ni)]
            elif yaxis == "ninv":
                ylim = [np.nanmax(1 / ni), np.nanmin(1 / ni)]
            elif yaxis == "sqrtni":
                ylim = [np.nanmin(np.sqrt(ni)), np.nanmax(np.sqrt(ni))]
            elif yaxis == "sqrtninv":
                ylim = [np.nanmax(1 / np.sqrt(ni)), np.nanmin(1 / np.sqrt(ni))]
            elif yaxis == "lni":
                ylim = [np.nanmin(np.log(ni)), np.nanmax(np.log(ni))]
            else:
                ylim = [weights.min(), weights.max()]
            if np.any(np.isinf(ylim)):
                raise ValueError("Setting 'ylim' automatically not possible (must set y-axis limits manually).")
        else:
            ylim = [float(v) for v in ylim]
            if yaxis in ("sei", "vi", "ninv", "sqrtninv"):
                ylim = [max(ylim), min(ylim)]
            else:
                ylim = [min(ylim), max(ylim)]
            if yaxis in ("sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv", "lni", "wi") and (ylim[0] < 0 or ylim[1] < 0):
                raise ValueError("Both y-axis limits must be >= 0.")
            if yaxis in ("seinv", "vinv") and (ylim[0] <= 0 or ylim[1] <= 0):
                raise ValueError("Both y-axis limits must be > 0.")

    # ---- x-axis limits ----
    lvl_vec = _level(lvl_in) if np.ndim(lvl_in) == 0 else np.array([_level(v) for v in lvl_in])
    lvl_vec = np.atleast_1d(np.asarray(lvl_vec, float))
    level_min = lvl_vec.min()
    lvals = len(lvl_vec)
    level2_ = _level(x.level if level2 is None else level2)
    if yaxis in ("sei", "vi", "seinv", "vinv"):
        crit = stats.norm.isf(level_min / 2)
        v_bot = {"sei": ylim[0] ** 2, "vi": ylim[0], "seinv": 1 / ylim[0] ** 2, "vinv": 1 / ylim[0]}[yaxis]
        x_lb_bot = refline - crit * np.sqrt(v_bot + tau2)
        x_ub_bot = refline + crit * np.sqrt(v_bot + tau2)
        if xlim is None:
            xlim = [min(x_lb_bot, yi.min()), max(x_ub_bot, yi.max())]
            rx = xlim[1] - xlim[0]
            xlim = [xlim[0] - rx * 0.10, xlim[1] + rx * 0.10]
        else:
            xlim = sorted(xlim)
    else:
        if xlim is None:
            xlim = [yi.min(), yi.max()]
            rx = xlim[1] - xlim[0]
            xlim = [xlim[0] - rx * 0.10, xlim[1] + rx * 0.10]
        else:
            xlim = sorted(xlim)
    if at is not None:
        at = np.asarray(at, float)
        xlim = [min(xlim[0], at.min()), max(xlim[1], at.max())]

    # ---- returned data ----
    xaxis_vals = yi
    with np.errstate(divide="ignore", invalid="ignore"):
        yaxis_vals = {"sei": lambda: sei, "vi": lambda: vi, "seinv": lambda: 1 / sei, "vinv": lambda: 1 / vi,
                      "ni": lambda: ni, "ninv": lambda: 1 / ni, "sqrtni": lambda: np.sqrt(ni),
                      "sqrtninv": lambda: 1 / np.sqrt(ni), "lni": lambda: np.log(ni),
                      "wi": lambda: weights}[yaxis]()
    out = PlotData(x=np.asarray(xaxis_vals, float), y=np.asarray(yaxis_vals, float), slab=list(slab_v))
    out["xlim"] = list(xlim)
    out["ylim"] = list(ylim)
    out["refline"] = float(refline)
    if not draw:
        return out

    import matplotlib.pyplot as plt
    if ax is None:
        fig, ax = plt.subplots(figsize=(7, 7))
    else:
        fig = ax.figure
    back = coladj_light(-0.2) if back is None else back
    hl = coladj_light(0.0) if hlines is None else hlines
    colref = coladj_light(-0.6)
    colci = coladj_light(-0.6)
    colbox = coladj_light(-0.6)
    bg = coladj_light(-0.1) if bg is None else bg
    shades = shade
    if shades is None:
        shades = [coladj_light(0.0)]
    if lvals > 1 and len(shades) == 1:
        s0 = np.array(_hex(shades[0]), float)
        s1 = np.array(_hex(coladj_light(-0.5)), float)
        shades = ["#%02X%02X%02X" % tuple(int(round(v)) for v in (s0 + (s1 - s0) * t))
                  for t in np.linspace(0, 1, lvals)]
        shades = [shades[0]] + shades[1:][::-1]
    shades = list(shades)

    def _yext(lim):          # R draws with yaxs="r": 4 percent extension at both ends
        r = lim[1] - lim[0]
        return lim[0] - 0.04 * r, lim[1] + 0.04 * r

    # R's xaxs="r" also extends xlim by 4 percent
    xr = xlim[1] - xlim[0]
    ax.set_xlim(xlim[0] - 0.04 * xr, xlim[1] + 0.04 * xr)
    ax.set_ylim(*_yext(ylim))
    ax.set_facecolor(back)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(colbox)
    ax.set_xlabel(xlab)
    ax.set_ylabel(ylab)
    ysteps = np.linspace(ylim[0], ylim[1], steps)
    ax.set_yticks(ysteps)
    ax.set_yticklabels(fmtx(ysteps, digits[1], drop0ifint=True))
    for yv in ysteps:
        ax.axhline(yv, color=hl, lw=0.8, zorder=1)

    if yaxis in ("sei", "vi", "seinv", "vinv"):
        yl = list(ylim)
        if yaxis in ("sei", "vi"):
            r = yl[0] - yl[1]
            yl[0] = yl[0] + r * 0.10
            yl[1] = max(0.0, yl[1] - r * 0.10)
        else:
            r = yl[1] - yl[0]
            yl[1] = yl[1] + r * 0.10
        yv = np.linspace(yl[0], yl[1], ci_res)
        vv = {"sei": lambda: yv ** 2, "vi": lambda: yv, "seinv": lambda: 1 / yv ** 2, "vinv": lambda: 1 / yv}[yaxis]()
        for m in range(lvals - 1, -1, -1):
            c = stats.norm.isf(lvl_vec[m] / 2)
            left = refline - c * np.sqrt(vv + tau2)
            right = refline + c * np.sqrt(vv + tau2)
            ax.fill(np.r_[left, right[::-1]], np.r_[yv, yv[::-1]], facecolor=shades[m], edgecolor="none", zorder=2)
            for side in (left, right):
                ax.plot(side, yv, ls=_ls(lty[0]), color=colci, lw=1, zorder=3)
        if refline2 is not None:
            c = stats.norm.isf(level2_ / 2)
            for sgn in (-1, 1):
                ax.plot(refline2 + sgn * c * np.sqrt(vv + tau2), yv, ls=_ls(lty2), color=colci, lw=1, zorder=3)
        ax.plot([refline, refline], [yl[0], yl[1]], ls=_ls(lty[1]), color=colref, lw=1, zorder=3)
        if refline2 is not None:
            ax.plot([refline2, refline2], [yl[0], yl[1]], ls=_ls(lty2), color=colref, lw=1, zorder=3)
    else:
        ax.axvline(refline, ls=_ls(lty[1]), color=colref, lw=1, zorder=3)
        if refline2 is not None:
            ax.axvline(refline2, ls=_ls(lty2), color=colref, lw=1, zorder=3)

    ax.scatter(out["x"], out["y"], s=22, marker="o", facecolors=bg, edgecolors=col, linewidths=0.9, zorder=4)

    if at is None:
        ax.xaxis.set_major_locator(plt.MaxNLocator("auto"))
    else:
        lo, hi = ax.get_xlim()
        at_ = at[(at > lo) & (at < hi)]
        ax.set_xticks(at_)
    ticks = ax.get_xticks()
    if callable(atransf):
        vals = [atransf(t) if targs is None else atransf(t, targs) for t in ticks]
    else:
        vals = ticks
    ax.set_xticks(ticks)
    ax.set_xticklabels(fmtx(vals, digits[0], drop0ifint=True))

    if label is not False and label is not None:
        refl = refline
        if refl is None or (isinstance(refl, float) and np.isnan(refl)):
            refl = float(np.nanmean(yi))
        k = len(yi)
        if label is True or (isinstance(label, str) and label == "all"):
            idx = list(range(k))
        elif isinstance(label, str) and label == "out":
            if yaxis not in ("sei", "vi", "seinv", "vinv"):
                idx = list(range(k))
            else:
                idx = list(np.where(np.abs(yi - refl) / np.sqrt(vi + tau2) >= stats.norm.isf(level_min / 2))[0])
        elif isinstance(label, (int, np.integer)) and not isinstance(label, bool):
            n = int(min(max(label, 0), k))
            idx = list(np.argsort(-np.abs(yi - refl), kind="stable")[:n])
        else:
            idx = []
        for i in idx:
            right = yi[i] - refl >= 0
            ax.annotate(str(slab_v[i]), (out["x"][i], out["y"][i]),
                        xytext=(6 if right else -6, 0), textcoords="offset points",
                        ha="left" if right else "right", va="center", fontsize=8, zorder=5)
    out["fig"] = fig
    out["ax"] = ax
    return out


def _hex(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def _ls(v):
    # R lty codes: 1 solid, 2 dashed, 3 dotted
    return {1: "-", 2: "--", 3: ":", "solid": "-", "dashed": "--", "dotted": ":"}.get(v, ":")
