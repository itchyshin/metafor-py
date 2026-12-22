# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of labbe.rma() from the R package 'metafor' 5.3-4 (labbe.rma.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""labbe(): L'Abbe plot.

The fitted object must carry ``outdat_f`` (R: ``x$outdat.f``, a dict with the arm-level counts ai, bi, ci, di or
x1i, x2i, t1i, t2i of the original dataset), as stored by rma(), rma_mh() and rma_glmm() when they are given
the counts.  ``ci=`` and ``pi=`` use predict() of the fitted object, as in R, for every class R accepts.
"""

import numpy as np

from .escalc import escalc
from .plot_common import apply_transf, chkclass, item, cls, finish, ids_of, na_action_in_force, scalar, slab_of
from .plot_trace import NA, Trace, coladj, fchar, r_order, rseq, setlab

_MEASURES = ("RR", "OR", "RD", "AS", "IRR", "IRD", "IRSD")
_ARM = {"RR": "PLN", "OR": "PLO", "RD": "PR", "AS": "PAS", "IRR": "IRLN", "IRD": "IR", "IRSD": "IRS"}


def _expand1(v, k):
    v = list(np.atleast_1d(np.asarray(v, dtype=object)))
    return v * k if len(v) == 1 else v


def _rnum_str(v):
    """as.character() of a number in paste0()."""
    return "%.15g" % v


def labbe(x, xlim=None, ylim=None, lim=None, xlab=None, ylab=None, flip=False, ci=False, pi=False, grid=False,
          legend=False, add=None, to=None, transf=None, targs=None, pch=21, psize=None, plim=(0.5, 3.5), col=None,
          bg=None, lty=None, llim=None, addyi=True, addvi=True, draw=True, ax=None, **ddd):
    """R: labbe() / labbe.rma().  Returns a PlotData (x, y, cex, pch, col, bg, ids, slab, trace, fig, ax, usr).
    Further graphical arguments (e.g. ``main``, ``las``) are passed on to plot(), polygon(), box(), segments(),
    lines() and points(), as R does with ``...``."""
    chkclass(x, must="rma", notav=("rma.mv", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    na_action_in_force()
    if not bool(x.int_only):
        raise ValueError("L'Abbe plots can only be drawn for models without moderators.")
    if x.measure not in _MEASURES:
        raise ValueError("Argument 'measure' must have been set to one of the following: "
                         "'RR','OR','RD','AS','IRR','IRD','IRSD'.")
    outdat = getattr(x, "outdat_f", None)
    if outdat is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")

    add = x.add if add is None else add
    to = x.to if to is None else to
    if np.ndim(add) != 0 and len(add) == 2:
        add = add[0]
    if not isinstance(to, str) and len(to) == 2:
        to = to[0]
    if not (isinstance(to, str) and to in ("all", "only0", "if0all", "none")):
        raise ValueError("Unknown 'to' argument specified.")

    transf_char = fchar(transf)
    if lty is None:
        lty = ["solid", "dashed"]   # 1 = diagonal line, 2 = estimated effect line
    elif np.ndim(lty) == 0:
        lty = [lty, lty]
    else:
        lty = list(lty)

    cicol = coladj(-0.15)
    picol = coladj(-0.05)
    if isinstance(ci, str):
        cicol, ci = ci, True
    if isinstance(pi, str):
        picol, pi = pi, True
    gridcol = coladj(-0.2)
    if isinstance(grid, str):
        gridcol, grid = grid, True

    k_all = int(x.k_all)
    subset = getattr(x, "subset", None)

    def getsub(v):
        if subset is None:
            return v
        return [v[i] for i in np.flatnonzero(np.asarray(subset))] if np.asarray(subset).dtype == bool \
            else [v[i] for i in np.asarray(subset)]

    pch_v = _expand1(pch, k_all)
    if len(pch_v) != k_all:
        raise ValueError("Length of the 'pch' argument (%d) does not correspond to the size of the original "
                         "dataset (%d)." % (len(pch_v), k_all))
    pch_v = getsub(pch_v)
    if psize is not None:
        psize = np.array(_expand1(psize, k_all), float)
        if len(psize) != k_all:
            raise ValueError("Length of the 'psize' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (len(psize), k_all))
        psize = np.array(getsub(list(psize)), float)
    col_v = _expand1("black" if col is None else col, k_all)
    if len(col_v) != k_all:
        raise ValueError("Length of the 'col' argument (%d) does not correspond to the size of the original "
                         "dataset (%d)." % (len(col_v), k_all))
    col_v = getsub(col_v)
    bg_v = _expand1(coladj(-0.35) if bg is None else bg, k_all)
    if len(bg_v) != k_all:
        raise ValueError("Length of the 'bg' argument (%d) does not correspond to the size of the original "
                         "dataset (%d)." % (len(bg_v), k_all))
    bg_v = getsub(bg_v)

    def f(name):
        v = outdat.get(name)
        return None if v is None or np.ndim(v) == 0 else np.array(v, float)

    dat_ai, dat_bi, dat_ci, dat_di = f("ai"), f("bi"), f("ci"), f("di")
    dat_x1i, dat_x2i, dat_y1i, dat_y2i = f("x1i"), f("x2i"), f("t1i"), f("t2i")
    yi_is_na = np.isnan(np.asarray(x.yi_f, float))
    for v in (dat_ai, dat_bi, dat_ci, dat_di, dat_x1i, dat_x2i, dat_y1i, dat_y2i):
        if v is not None:
            v[yi_is_na] = np.nan

    measure = _ARM[x.measure]
    common = dict(measure=measure, add=add, to=to, addyi=addyi, addvi=addvi, cutoff=np.nan)
    if x.measure in ("RR", "OR", "RD", "AS"):
        if flip:
            args_x = dict(xi=dat_ai, mi=dat_bi, **common)
            args_y = dict(xi=dat_ci, mi=dat_di, **common)
        else:
            args_x = dict(xi=dat_ci, mi=dat_di, **common)
            args_y = dict(xi=dat_ai, mi=dat_bi, **common)
    else:
        if flip:
            args_x = dict(xi=dat_x1i, ti=dat_y1i, **common)
            args_y = dict(xi=dat_x2i, ti=dat_y2i, **common)
        else:
            args_x = dict(xi=dat_x2i, ti=dat_y2i, **common)
            args_y = dict(xi=dat_x1i, ti=dat_y1i, **common)
    mx, my = args_x.pop("measure"), args_y.pop("measure")
    # R: a fit from yi and vi (or a trimfill object) holds NA for the arm-level data, which ends in this message
    if any(v is None or np.all(np.isnan(v)) for a in (args_x, args_y) for v in (a["xi"], a.get("mi", a.get("ti")))):
        raise ValueError("No information in object to compute the arm-level outcomes.")
    dat_x = escalc(mx, **args_x)
    dat_y = escalc(my, **args_y)
    xyi, xvi = np.array(dat_x.yi, float), np.array(dat_x.vi, float)
    yyi, yvi = np.array(dat_y.yi, float), np.array(dat_y.vi, float)

    has_na = np.isnan(xyi) | np.isnan(xvi) | np.isnan(yyi) | np.isnan(yvi)
    not_na = ~has_na
    if has_na.any():
        xyi, xvi, yyi, yvi = xyi[not_na], xvi[not_na], yyi[not_na], yvi[not_na]
        pch_v = [v for v, kp in zip(pch_v, not_na) if kp]
        col_v = [v for v, kp in zip(col_v, not_na) if kp]
        bg_v = [v for v, kp in zip(bg_v, not_na) if kp]
        # R: `if (is.null(psize)) psize <- psize[not.na]` (a no-op); a user-supplied psize stays unsubset
    if len(xyi) == 0 or len(yyi) == 0:
        raise ValueError("No information in object to compute the arm-level outcomes.")

    vi = xvi + yvi
    k = len(vi)
    plim = list(plim)
    if psize is None:
        if len(plim) < 2:
            raise ValueError("Argument 'plim' must be of length 2 or 3.")
        wi = np.sqrt(1 / vi)
        psize = None
        p0 = plim[0]
        p1 = plim[1]
        isna0 = p0 is None or (isinstance(p0, float) and np.isnan(p0))
        isna1 = p1 is None or (isinstance(p1, float) and np.isnan(p1))
        if not isna0 and not isna1:
            rng = np.nanmax(wi) - np.nanmin(wi)
            if rng <= np.finfo(float).eps ** 0.5:
                psize = np.ones(k)
            else:
                psize = (wi - np.nanmin(wi)) / rng
                psize = psize * (p1 - p0) + p0
        if isna0 and not isna1:
            psize = wi / np.nanmax(wi) * p1
            if len(plim) == 3:
                psize[psize <= plim[2]] = plim[2]
        if not isna0 and isna1:
            psize = wi / np.nanmin(wi) * p0
            if len(plim) == 3:
                psize[psize >= plim[2]] = plim[2]
        if psize is None or np.all(np.isnan(psize)):
            psize = np.ones(k)

    min_yi = min(xyi.min(), yyi.min())
    max_yi = max(xyi.max(), yyi.max())
    rng_yi = max_yi - min_yi
    ln = 10000
    intrcpt = scalar(x.beta)
    if llim is None:
        m = x.measure

        def ifpos(yes, no):   # R: ifelse(intrcpt > 0, yes, no), which is NA for a missing intercept
            return np.nan if np.isnan(intrcpt) else (yes if intrcpt > 0 else no)
        if m == "RD":
            x_vals = rseq(ifpos(0, -intrcpt), ifpos(1 - intrcpt, 1), ln)
        elif m == "RR":
            x_vals = rseq(min_yi - rng_yi, ifpos(-intrcpt, 0), ln)
        elif m == "OR":
            x_vals = rseq(min_yi - rng_yi, max_yi + rng_yi, ln)
        elif m == "AS":
            x_vals = rseq(ifpos(0, -intrcpt), ifpos(np.arcsin(np.sqrt(1.0)) - intrcpt, np.arcsin(np.sqrt(1.0))), ln)
        elif m == "IRR":
            x_vals = rseq(min_yi - rng_yi, ifpos(-intrcpt, 0), ln)
        else:  # IRD, IRSD
            x_vals = rseq(ifpos(0, -intrcpt), ifpos(1 - intrcpt, 1), ln)
    else:
        if len(llim) != 2:
            raise ValueError("Argument 'llim' must be of length 2.")
        x_vals = rseq(llim[0], llim[1], ln)

    y_vals = intrcpt + 1 * x_vals

    ci_lb = ci_ub = pi_lb = pi_ub = None
    if ci or pi:
        from .plot_common import predict_any
        predres = predict_any(x, None)      # R: predict(x) (rma.uni, rma.mh, rma.glmm)
        ci_lb = scalar(predres.ci_lb) + 1 * x_vals
        ci_ub = scalar(predres.ci_ub) + 1 * x_vals
        # predict() of an rma.mh fit has no prediction interval (R: predres$pi.lb is NULL)
        if item(predres, "pi_lb") is not None or item(predres, "pi.lb") is not None:
            pi_lb = scalar(item(predres, "pi_lb", item(predres, "pi.lb"))) + 1 * x_vals
            pi_ub = scalar(item(predres, "pi_ub", item(predres, "pi.ub"))) + 1 * x_vals

    if callable(transf):
        xyi = apply_transf(transf, xyi, targs)
        yyi = apply_transf(transf, yyi, targs)
        x_vals = apply_transf(transf, x_vals, targs)
        y_vals = apply_transf(transf, y_vals, targs)
        if ci_lb is not None:
            ci_lb, ci_ub = (apply_transf(transf, v, targs) for v in (ci_lb, ci_ub))
        if pi_lb is not None:
            pi_lb, pi_ub = (apply_transf(transf, v, targs) for v in (pi_lb, pi_ub))

    min_yi = min(xyi.min(), yyi.min())
    max_yi = max(xyi.max(), yyi.max())
    if lim is None:
        if xlim is None:
            xlim = [min_yi, max_yi]
        if ylim is None:
            ylim = [min_yi, max_yi]
    else:
        xlim = lim
        ylim = lim

    order_vec = r_order(psize, decreasing=True)
    xo, yo = xyi[order_vec], yyi[order_vec]
    pch_o = [pch_v[i] for i in order_vec]
    col_o = [col_v[i] for i in order_vec]
    bg_o = [bg_v[i] for i in order_vec]
    psize_o = psize[order_vec]

    if xlab is None:
        xlab = setlab(measure, transf_char, "FALSE", 1) + " (Group 1)"
    if ylab is None:
        ylab = setlab(measure, transf_char, "FALSE", 1) + " (Group 2)"

    tr = Trace()
    tr.plot(np.nan, np.nan, xlim=list(xlim), ylim=list(ylim), xlab=xlab, ylab=ylab, **ddd)
    if pi:
        if pi_lb is None:
            # R: polygon(c(x.vals, rev(x.vals)), c(NULL, NULL)) stops in xy.coords()
            raise ValueError("'x' and 'y' lengths differ")
        tr.polygon(np.concatenate([x_vals, x_vals[::-1]]), np.concatenate([pi_lb, pi_ub[::-1]]), col=picol,
                   border=NA, **ddd)
    if ci:
        tr.polygon(np.concatenate([x_vals, x_vals[::-1]]), np.concatenate([ci_lb, ci_ub[::-1]]), col=cicol,
                   border=NA, **ddd)
    if grid is True:
        tr.grid(col=gridcol)
        tr.box(**ddd)
    tr.segments(x_vals.min(), x_vals.min(), x_vals.max(), x_vals.max(), lty=lty[0], **ddd)
    tr.lines(x_vals, y_vals, lty=lty[1], **ddd)
    tr.points(x=xo, y=yo, cex=psize_o, pch=np.array(pch_o), col=np.array(col_o, dtype=object),
              bg=np.array(bg_o, dtype=object), **ddd)

    lopts = dict(x="bottomright" if intrcpt > 0 else "topleft", y=None, inset=0.01, cex=1, pt_cex=2.5)
    if isinstance(legend, dict):
        pm = {"x": "x", "y": "y", "inset": "inset", "cex": "cex", "pt.cex": "pt_cex", "pt_cex": "pt_cex"}
        for kk, vv in legend.items():
            hits = [v for kn, v in pm.items() if kn.startswith(kk)]
            if hits:
                lopts[hits[0]] = vv
        if legend.get("cex") is not None and legend.get("pt.cex", legend.get("pt_cex")) is None:
            lopts["pt_cex"] = lopts["pt_cex"] * lopts["cex"]
        legend = True
    elif isinstance(legend, str):
        lopts["x"] = legend
        legend = True
    elif not isinstance(legend, (bool, np.bool_)):
        raise ValueError("Argument 'legend' must either be logical, a string, or a list.")

    if legend:
        lvl = round(100 * (1 - x.level), 4)
        ltxt = ["Reference Line of No Effect", "Line for the Estimated Effect",
                _rnum_str(lvl) + "% Confidence Interval", _rnum_str(lvl) + "% Prediction Interval"]
        lpch = [NA, NA, 22, 22]
        llty = [lty[0], lty[1], "blank", "blank"]
        lpt_bg = [NA, NA, cicol, picol]
        # R: sel <- c(lty != "blank" & lty != 0, ci, pi), which is right for the two line types the plot uses.  With
        # a longer 'lty' R's selection has more than four elements, so it shifts (the third line type decides
        # whether the confidence interval entry is shown) and adds entries that print as "NA"; that is a fault in
        # R and is not copied: only the two line types that are drawn are looked at
        sel = [lt != "blank" and lt != 0 for lt in lty[:2]] + [bool(ci), bool(pi)]
        if any(sel):
            tr.legend(x=lopts["x"], y=lopts["y"], inset=lopts["inset"], bg=coladj(0),
                      pch=[v for v, s in zip(lpch, sel) if s], pt_cex=lopts["pt_cex"], pt_lwd=0,
                      pt_bg=[v for v, s in zip(lpt_bg, sel) if s], lty=[v for v, s in zip(llty, sel) if s],
                      legend=[v for v, s in zip(ltxt, sel) if s], cex=lopts["cex"])

    ret = dict(x=xyi, y=yyi, cex=psize, pch=np.array(pch_v), col=np.array(col_v, dtype=object),
               bg=np.array(bg_v, dtype=object), ids=ids_of(x)[not_na], slab=slab_of(x)[not_na])
    return finish(tr, ret, draw, ax)
