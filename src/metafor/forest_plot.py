# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of forest.rma() and forest.cumul.rma() from the R package 'metafor' 5.3-4 (forest.rma.r,
# forest.cumul.rma.r; pinned commit 0031b3e) that records every graphics primitive in R's order
# (see plot_trace).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Traced forest plots (needed by addpoly(), plot.rma.*, forest.cumul.rma())."""

import math
import warnings
from ._print import r_formals as _r_formals, warn_graphics_args as _warn_graphics_args
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from ._forest import (_applyolim, _expand, _fname, _psort, draw_pred_distribution, parse_predtail, preddist_cdf_bounds,
                      process_fonts, process_preddist, strheight_em)
from .rma_uni import _level
from ._rhelp import yi_attributes
from . import uni_methods
from .plot_common import (lty_ok, lty_pad, DEFAULT_DIGITS, digits_as_r, finish, ids_of, item as _item, na_action_in_force, place_k_f,
                          predict_any, weights_any)
from .plot_trace import NA, Trace, coladj, fmtx, ppoints, rng, rseq, setlab  # noqa: F401
from .plot_trace import r_pretty_ge  # noqa: F401
from ._plot_utils import r_pretty
from .r_graphics_funs import color_ramp, rgb_255

# R's .metafor environment: forest() stores what addpoly() reads back
_METAFOR = {}

_MLAB = {"FE": "Fixed-Effect Model", "EE": "Equal-Effects Model", "CE": "Common-Effect Model"}
POLYLEN = 10000
_TABFIG = {1: ["\u2009[", ",\u2009", "]", "\u2212", "\u2002"], 2: ["\u2009[", ",\u2009", "]", "\u2013", "\u2002"],
           3: ["\u2009[", ",\u2009", "]", "\u2212", "\u2007"]}


def getfromenv(name, default=None):
    return _METAFOR.get("forest", {}).get(name, default)


def _store(sav, tr, res, draw, ax):
    """Keep what R keeps for the open forest plot: the settings addpoly() reads (R's .metafor$forest) and, as the
    "current device", the trace and the drawn figure that a later addpoly() call adds to."""
    _METAFOR["forest"] = sav
    tr.dots = None
    out = finish(tr, res, draw, ax)
    _METAFOR["current"] = out
    return out


def current_plot():
    """The result of the last forest plot (trace, fig, ax), or None."""
    return _METAFOR.get("current")


def apply_f(f, v, targs=None):
    """R: sapply(v, f[, targs]); NA stays NA through f."""
    out = []
    for t in np.atleast_1d(np.asarray(v, float)):
        if np.isnan(t):
            out.append(np.nan)
        else:
            out.append(float(f(float(t))) if targs is None else float(f(float(t), targs)))
    return np.array(out, float)


def _reflines(tr, refline, y0, y1):
    """R: if (is.numeric(refline)) lsegments(refline, ...): one dotted line for each value; NA draws none."""
    if refline is None or isinstance(refline, str):
        return
    if np.ndim(refline) == 0:
        if not (isinstance(refline, float) and np.isnan(refline)):
            tr.segments(refline, y0, refline, y1, lty="dotted")
        return
    v = np.asarray(refline)
    if v.dtype.kind == "O":                     # None among numbers is R's NA
        v = np.array([np.nan if e is None else e for e in v.ravel()])
    if v.dtype.kind in "iuf" and v.size:
        tr.segments(v.ravel(), y0, v.ravel(), y1, lty="dotted")


def pct_label(level_alpha, digits):
    """R: round(100*(1-level), digits) pasted."""
    v = float(np.round(100 * (1 - level_alpha), int(digits)))
    return "%g" % v


def expand1(v, n):
    """R: .expand1(x, n): a single value is recycled to n."""
    if np.ndim(v) == 0 or isinstance(v, str):
        return [v] * n
    v = list(v)
    return v * n if len(v) == 1 else v


def _paste_str(v):
    """R: paste() of one element: a whole-number double prints without '.0' (1 not 1.0), 15 significant digits."""
    if isinstance(v, (float, np.floating)) and np.isfinite(v):
        return "%.15g" % v
    return str(v)


def strheight_cex_adj(k, height, par_cex=1.0, mfrow=(1, 1), mar=(5.1, 1.1, 3.1, 1.1), em=0.718):
    """R: cex.adj <- ifelse(k * lheight > height * 0.8, height/(1.25 * k * lheight), 1) with lheight =
    strheight("O") in user units on the 7 x 7 inch pdf device; ``em`` is the height of the string in em for the
    font in use (0.718 for the default family, see _forest.strheight_em)."""
    fig_h = 7.0 / mfrow[0]
    line_in = 0.2 * par_cex
    plot_h_in = fig_h - (mar[0] + mar[2]) * line_in
    lheight = (em * 12 * par_cex / 72) / plot_h_in * height
    return height / (1.25 * k * lheight) if k * lheight > height * 0.8 else 1.0


def diamond(lb, b, ub, row, polheight, alim, polylen=POLYLEN):
    """The summary polygon of forest()/addpoly(): points outside the open interval alim are dropped."""
    xs = np.r_[rseq(lb, b, polylen), rseq(b, ub, polylen), rseq(ub, b, polylen), rseq(b, lb, polylen)]
    poladds = np.arange(polylen) * (polheight / (polylen - 1))
    ys = np.r_[row + poladds, row + polheight - poladds, row - poladds, row - polheight + poladds]
    sel = (xs > alim[0]) & (xs < alim[1])
    return xs[sel], ys[sel]


def arrow_poly(side, alim, arrowwidth, y, arrowheight):
    if side == "l":
        a0, a1 = alim[0], alim[0] + arrowwidth
    else:
        a0, a1 = alim[1], alim[1] - arrowwidth
    return [a0, a1, a1, a0], [y, y + arrowheight, y - arrowheight, y]


def _nz(a):
    a = np.atleast_1d(a)
    return None if len(a) == 0 else a


def rpad(col, w):
    """R: formatC(<character vector>, width = w) pads every string to max(w, longest string of the vector)."""
    w = max(int(w), max((len(t) for t in col), default=0))
    return [t.rjust(w) for t in col]


def _isna(c):
    return c is NA or c is None or (isinstance(c, float) and np.isnan(c))


@_r_formals("x annotate addfit addpred predstyle preddist showweights header xlim alim olim ylim predlim at steps level refline digits width xlab slab mlab ilab ilab_lab ilab_xpos ilab_pos order transf atransf targs rows efac pch psize plim colout colci col border shade colshade lty fonts cex cex_lab cex_axis")
def forest_rma(x, annotate=True, addfit=True, addpred=False, predstyle=None, showweights=False, header=True,
               xlim=None, alim=None, olim=None, ylim=None, at=None, steps=5, level=None, refline=0, digits=DEFAULT_DIGITS,
               width=None, xlab=None, slab=None, mlab=None, ilab=None, ilab_lab=None, ilab_xpos=None,
               ilab_pos=None, order=None, transf=None, atransf=None, targs=None, rows=None, efac=1, pch=15,
               psize=None, plim=(0.5, 1.5), colout=None, colci=None, col=None, border=None, shade=None,
               colshade=None, lty=None, fonts=None, cex=None, cex_lab=None, cex_axis=None, par_cex=1.0,
               mfrow=(1, 1), preddist=None, predlim=None, trace=None, draw=True, ax=None, **ddd):
    """R: forest.rma().  Records the primitives in ``trace`` (a new Trace unless given), stores the settings
    that addpoly() reads (R's ``.metafor$forest``) and returns the R return value plus ``trace``.

    Classes: rma.uni, rma.uni.selmodel, rma.mh, rma.peto, rma.mv, rma.glmm (R refuses rma.ls).

    ``predstyle`` 'shade' and 'dist' draw the predictive distribution of a model without moderators, with ``transf``
    one of exp, transf_ztor, tanh, transf_ilogit, plogis, transf_iarcsin, transf_iprobit, pnorm, transf_iahw or
    transf_iabt.  ``predlim`` (length 2, on the plotted scale) sets the range of the distribution, ``predtail``
    (for 'dist', e.g. '<0' or '>log(1.5)') the cutoff whose tails get ``col[2]``/``col[3]``, and ``preddist`` a
    user-supplied predictive distribution: a numeric vector of draws, an ``(x, y)`` pair, or a dict with ``x``,
    ``y`` and optionally ``level``, ``pi_lb`` and ``pi_ub`` (see _forest.process_preddist).

    ``fonts`` sets the font family of the study labels, the annotations and the ``ilab`` columns (one, two or
    three families, e.g. ``"mono"`` or ``["sans", "mono"]``); a dict ``{family: face}`` also sets the face (1 plain,
    2 bold, 3 italic, 4 bold italic), as R's named vector does (see _forest.process_fonts).  The family of the
    study labels also enters the automatic ``cex`` of plots with many rows, as in R."""
    cname = x.__class__.__name__
    if cname == "RmaLs" or getattr(x, "model", "") == "rma.ls":
        raise ValueError("Method not available for objects of class \"rma.ls\".")
    na_act = na_action_in_force()
    if getattr(x, "yi_f", None) is None or getattr(x, "vi_f", None) is None or getattr(x, "X_f", None) is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    is_mv, is_glmm = cname == "RmaMv", cname == "RmaGlmm"
    is_sel = cname == "RmaUniSelmodel"
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    transf_char, atransf_char = _fname(transf), _fname(atransf)
    # R: if (is.logical(addpred) && isFALSE(addpred) && !missing(predstyle)) addpred <- TRUE
    if isinstance(addpred, (bool, np.bool_)) and not addpred and predstyle is not None:
        addpred = True
    if predstyle is None:
        predstyle = "line"
    if predstyle not in ("line", "line2", "polygon", "diamond", "bar", "shade", "dist"):
        raise ValueError("'arg' should be one of “line”, “line2”, “polygon”, “diamond”, “bar”, “shade”, “dist”")
    ddd = dict(ddd)
    envelope_ignored = ddd.pop("envelope", None)  # noqa: F841  (plot.rma.uni passes it through the dots)
    textpos_arg = ddd.pop("textpos", None)
    predtail_arg = ddd.pop("predtail", None)
    top = ddd.pop("top", 3)
    rowadj = ddd.pop("rowadj", None)
    decreasing = ddd.pop("decreasing", False)
    at_lab_arg = ddd.pop("at_lab", None)
    annosym = ddd.pop("annosym", None)
    xlabadj = ddd.pop("xlabadj", None)
    xlabfont = ddd.pop("xlabfont", 1)
    predtype = ddd.pop("predtype", ddd.pop("pi_type", "default"))
    if "clim" in ddd:
        olim = ddd.pop("clim")
    tabfig = ddd.pop("tabfig", None)
    ddd.pop("addcred", None)
    if ddd:
        _warn_graphics_args(ddd)
    if rowadj is None:
        rowadj = [0.0, 0.0, 0.0]
    else:
        rowadj = list(np.r_[rowadj])
        if len(rowadj) == 1:
            rowadj = [rowadj[0], rowadj[0], 0.0]
        if len(rowadj) == 2:
            rowadj = rowadj + [0.0]
    if annosym is None:
        annosym = [" [", ", ", "]", "-", " "]
    else:
        annosym = list(annosym)
        if len(annosym) == 3:
            annosym += ["-", " "]
        if len(annosym) == 4:
            annosym += [" "]
        if len(annosym) != 5:
            raise ValueError("Argument 'annosym' must be a vector of length 3 (or 4 or 5).")
    if tabfig in (1, 2, 3):       # R: tabular-figure symbols (thin space, minus sign / en dash, en / figure space)
        annosym = list(_TABFIG[tabfig])
    if xlabadj is None:
        xlabadj = [np.nan, np.nan]
    else:
        xlabadj = list(np.r_[xlabadj])
        if len(xlabadj) == 1:
            xlabadj = [xlabadj[0], 1 - xlabadj[0]]

    lvl = _level(x.level if level is None else level)
    predlevel = lvl     # R: needed when 'preddist' carries its own level
    pdo = None
    tr = Trace() if trace is None else trace      # R: density(preddist) is a traced call made before plot()
    if preddist is not None:
        pdo = process_preddist(preddist, predlevel, trace=tr)
        predlevel = pdo["level"]
    digits = digits_as_r(digits)
    if np.ndim(digits) == 0:
        digits = [digits, digits, digits]
    digits = list(digits)
    if len(digits) == 2:
        digits = digits + [digits[0]]

    int_only = bool(x.int_only)
    meth = x.method
    if col is None:
        pass
    black = "black"
    if int_only:
        col2 = coladj(-0.6) if predstyle == "dist" else black
        col3 = coladj(-0.05) if predstyle == "shade" else coladj(-0.2)
        if col is None:
            col = [black, col2, col3, NA]
        else:
            col = list(np.r_[col]) if not isinstance(col, str) else [col]
            if len(col) == 1:
                col = [col[0], col2, col3, NA]
            if len(col) == 2:
                col = col + [col3, NA]
            if len(col) == 3:
                col = col + [NA]
        if border is None:
            border = [black, black]
        else:
            border = [border] if isinstance(border, str) else list(border)
            if len(border) == 1:
                border = [border[0], black]
    else:
        if col is None:
            col = coladj(-0.2)
        if border is None:
            border = coladj(-0.3)
        if predstyle in ("line2", "polygon", "diamond", "bar", "shade", "dist"):
            warnings.warn("Argument 'predstyle' not relevant for meta-regression models.", MetaforWarning, stacklevel=3)
    if colout is None:
        colout = black
    if colci is None:
        colci = colout
    if colshade is None:
        colshade = coladj(-0.1)
    if lty is None:
        lty = ["solid", "dotted", "solid"]
    else:
        lty = lty_pad(lty, ["dotted", "solid"])

    efac = expand1(efac, 4)
    efac = list(efac)
    if len(efac) == 2:
        efac = [efac[0], efac[0], efac[1], efac[1]]
    if len(efac) == 3:
        efac = efac + [efac[2]]
    efac = [np.nan if e == 0 else float(e) for e in efac]

    measure = x.measure
    estlab = setlab(measure, transf_char, atransf_char, 3, short=True)
    header_right = estlab + annosym[0] + pct_label(lvl, digits[0]) + "% CI" + annosym[2]
    if isinstance(header, (bool, np.bool_)):
        if header:
            header_left = "Study"
        else:
            header_left = header_right = None
    else:
        if not (isinstance(header, str) or (isinstance(header, (list, tuple, np.ndarray))
                                            and all(isinstance(h, str) for h in header))):
            raise ValueError("Argument 'header' must either be a logical or character vector.")
        header = [header] if isinstance(header, str) else list(header)
        header_left = header[0]
        if len(header) > 1:
            header_right = header[1]
    if not annotate:
        header_right = None

    if olim is not None:
        if np.size(olim) != 2:
            raise ValueError("Argument 'olim' must be of length 2.")
        olim = sorted(olim)
    weighttype = "diagonal"
    if isinstance(showweights, str):
        cand = [w for w in ("diagonal", "rowsum") if showweights and w.startswith(showweights)]
        if len(cand) != 1:
            raise ValueError("'arg' should be one of “diagonal”, “rowsum”")
        weighttype = cand[0]
        if weighttype == "rowsum" and not is_mv:
            weighttype = "diagonal"
        if weighttype == "rowsum" and not x.int_only:
            raise ValueError("Row-sum weights are only meaningful for intercept-only models.")
        showweights = True
    if not isinstance(showweights, (bool, np.bool_)):
        raise ValueError("Argument 'showweights' must be a logical.")
    if is_glmm and showweights:
        raise ValueError("Option 'showweights=TRUE' not possible for 'rma.glmm' objects.")
    if is_sel and showweights:
        raise ValueError("Option 'showweights=TRUE' not possible for 'rma.uni.selmodel' objects.")

    # ---- data ----
    yi = np.asarray(x.yi_f, float).copy()
    vi = np.asarray(x.vi_f, float).copy()
    X = np.asarray(x.X_f, float).copy()
    k = len(yi)
    k_all = int(x.k_all)
    sub = getattr(x, "subset", None)

    def _subs(v):
        if sub is None:
            return v
        s = np.asarray(sub)
        return [a for a, m in zip(v, s) if m] if s.dtype == bool else [v[i] for i in s]

    slab_null = False
    if slab is None:
        if x.slab_null:
            slab_ = ["Study %s" % i for i in ids_of(x)]
            slab_null = True
        else:
            slab_ = list(x.slab)
    else:
        if np.ndim(slab) == 0 and (isinstance(slab, float) and np.isnan(slab)):
            slab_ = [""] * k_all
            slab_null = True
        else:
            slab_ = list(slab)
            if len(slab_) != k_all:
                raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the "
                                 "original dataset (%d)." % (len(slab_), k_all))
        slab_ = _subs(slab_)
    slab_ = np.array(slab_, dtype=object)

    def _sub(v, name):
        return np.array(_subs(_expand(v, k_all, name)), dtype=object)

    ilab_m = None
    if ilab is not None:
        ilab_m = np.asarray(ilab, dtype=object)
        if ilab_m.ndim == 1:
            ilab_m = ilab_m[:, None]
        if ilab_m.shape[0] != k_all:
            raise ValueError("Length of the 'ilab' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (ilab_m.shape[0], k_all))
        if sub is not None:
            ilab_m = ilab_m[np.asarray(sub)]
    pch_ = _sub(pch, "pch")
    psize_ = None if psize is None else np.array(_sub(psize, "psize"), float)
    colout_ = _sub(colout, "colout")
    colci_ = _sub(colci, "colci")
    shade_type = "none"
    if isinstance(shade, str):
        shade_type = "character"
        if shade not in ("zebra", "zebra1", "zebra2", "all"):
            raise ValueError("Unknown option specified for the 'shade' argument.")
    elif shade is True:
        shade, shade_type = "zebra", "character"
    elif shade is not None and np.ndim(shade) > 0:
        shade = np.asarray(shade)
        shade_type = "logical" if shade.dtype == bool else "numeric"
        if shade_type == "logical":
            shade = np.array(_subs(list(shade)), bool)

    # fitted values (na.pass: length k.f)
    not_na0 = np.asarray(x.not_na, bool)
    if int_only:
        pred = X @ np.asarray(x.beta, float).ravel()
        pred_ci_lb = np.full(k, np.nan)
        pred_ci_ub = np.full(k, np.nan)
    else:
        pr = predict_any(x, lvl, predtype, na_action="na.pass")     # R: options(na.action="na.pass") around predict()
        pred = place_k_f(pr["pred"], not_na0)
        if addpred is True and any(_item(pr, k) is None for k in ("pi_lb", "pi_ub")):
            # R: predict() has no pi.lb/pi.ub for a FE/EE/CE model with moderators, so pred.ci.lb is NULL and
            # the first seq(from = <NULL>, ...) that needs it stops
            raise ValueError("'from' must be of length 1")
        lb, ub = (pr["pi_lb"], pr["pi_ub"]) if addpred is True else (pr["ci_lb"], pr["ci_ub"])
        pred_ci_lb = place_k_f(lb, not_na0)
        pred_ci_ub = place_k_f(ub, not_na0)
    try:
        weights = place_k_f(weights_any(x, weighttype, na_action="na.pass"), not_na0)
    except Exception:
        weights = np.ones(k)

    # ---- ordering ----
    if order is not None:
        if isinstance(order, str):
            if order not in ("rev", "est", "obs", "yi", "fit", "prec", "vi", "resid", "rstandard", "abs.resid",
                             "abs.rstandard"):
                raise ValueError("'arg' should be one of “rev”, “est”, “obs”, “yi”, “fit”, “prec”, “vi”, “resid”, "
                                 "“rstandard”, “abs.resid”, “abs.rstandard”")
            if order == "rev":
                sv = np.arange(k - 1, -1, -1)
            elif order in ("est", "obs", "yi"):
                sv = np.argsort(yi, kind="stable")
            elif order == "fit":
                sv = np.argsort(pred, kind="stable")
            elif order in ("prec", "vi"):
                sv = np.lexsort((yi, vi))
            elif order == "resid":
                sv = np.lexsort((yi, yi - pred))
            elif order == "abs.resid":
                sv = np.lexsort((yi, np.abs(yi - pred)))
            else:
                z = place_k_f(uni_methods.rstandard(x, na_action="na.pass")["z"], not_na0)
                sv = np.lexsort((yi, np.abs(z) if order == "abs.rstandard" else z))
        else:
            keys = np.array(_sub(order, "order"), float)
            sv = np.argsort(-keys if decreasing else keys, kind="stable")
        yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights = (a[sv] for a in
                                                                  (yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub,
                                                                   weights))
        if ilab_m is not None:
            ilab_m = ilab_m[sv]
        pch_, colout_, colci_ = pch_[sv], colout_[sv], colci_[sv]
        if psize_ is not None:
            psize_ = psize_[sv]
        if shade_type == "logical":
            shade = shade[sv]

    # ---- rows ----
    if rows is None:
        rows_ = np.arange(k, 0, -1).astype(float)
    elif np.ndim(rows) == 0:
        rows_ = np.arange(rows, rows - k, -1).astype(float)
    else:
        rows_ = np.asarray(rows, float)
    if len(rows_) != k:
        raise ValueError("Length of the 'rows' argument (%d) does not correspond to the number of outcomes (%d)."
                         % (len(rows_), k))
    rev = slice(None, None, -1)
    yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights, pch_, colout_, colci_, rows_ = (
        a[rev] for a in (yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights, pch_, colout_, colci_, rows_))
    if ilab_m is not None:
        ilab_m = ilab_m[rev]
    if psize_ is not None:
        psize_ = psize_[rev]
    if shade_type == "logical":
        shade = shade[rev]

    # ---- NAs (R: removed only under na.action = "na.omit"; "na.exclude" and "na.pass" keep the empty row) ----
    na = np.isnan(yi) | np.isnan(vi) | np.any(np.isnan(X), axis=1)
    if na.any() and na_act == "na.fail":
        raise ValueError("Missing values in results.")
    if na.any() and na_act == "na.omit":
        keep = ~na
        rows_new = rows_.copy()
        for r in rows_[na]:
            rows_new[rows_ >= r] -= 1
        rows_ = rows_new[keep]
        yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights, pch_, colout_, colci_ = (
            a[keep] for a in (yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights, pch_, colout_, colci_))
        if ilab_m is not None:
            ilab_m = ilab_m[keep]
        if psize_ is not None:
            psize_ = psize_[keep]
        if shade_type == "logical":
            shade = shade[keep]
    k = len(yi)

    crit = float(stats.norm.isf(lvl / 2))
    ci_lb = yi - crit * np.sqrt(vi)
    ci_ub = yi + crit * np.sqrt(vi)
    if callable(transf):
        yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub = (apply_f(transf, a, targs) for a in
                                                         (yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub))
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    pred_ci_lb, pred_ci_ub = _psort(pred_ci_lb, pred_ci_ub)
    if olim is not None:
        yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub = (_applyolim(a, olim) for a in
                                                         (yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub))

    if psize_ is None:
        plim = list(plim)
        if len(plim) < 2:
            raise ValueError("Argument 'plim' must be of length 2 or 3.")
        wi = np.sqrt(weights)
        psize_ = None
        if not np.isnan(plim[0]) and not np.isnan(plim[1]):
            rg = np.nanmax(wi) - np.nanmin(wi)
            if rg <= np.finfo(float).eps ** 0.5:
                psize_ = np.ones(k)
            else:
                psize_ = (wi - np.nanmin(wi)) / rg * (plim[1] - plim[0]) + plim[0]
        if np.isnan(plim[0]) and not np.isnan(plim[1]):
            psize_ = wi / np.nanmax(wi) * plim[1]
            if len(plim) == 3:
                psize_[psize_ <= plim[2]] = plim[2]
        if not np.isnan(plim[0]) and np.isnan(plim[1]):
            psize_ = wi / np.nanmin(wi) * plim[0]
            if len(plim) == 3:
                psize_[psize_ >= plim[2]] = plim[2]
        if psize_ is None or np.all(np.isnan(psize_)):
            psize_ = np.ones(k)

    # ---- axis limits ----
    if at is not None:
        at = np.asarray(at, float)
        if np.any(np.isnan(at)):
            raise ValueError("Argument 'at' cannot contain NAs.")
        if np.any(np.isinf(at)):
            raise ValueError("Argument 'at' cannot contain +-Inf values.")
    lo_all, hi_all = float(np.nanmin(ci_lb)), float(np.nanmax(ci_ub))
    alim_spec = True
    if alim is None:
        if at is None:
            pr_ = r_pretty(lo_all, hi_all, n=steps - 1)
            alim = [float(pr_.min()), float(pr_.max())]
            alim_spec = False
        else:
            alim = [float(at.min()), float(at.max())]
    else:
        if np.size(alim) != 2:
            raise ValueError("Argument 'alim' must be of length 2.")
        alim = [float(a) for a in alim]
    alim = sorted(alim)
    if np.any(np.isnan(alim)):
        raise ValueError("Argument 'alim' cannot contain NAs.")
    if at is None:
        at = rseq(alim[0], alim[1], steps) if alim_spec else r_pretty(lo_all, hi_all, n=steps - 1)
    else:
        at = at.copy()
        at[at < alim[0]] = alim[0]
        at[at > alim[1]] = alim[1]
        _, first = np.unique(at, return_index=True)
        at = at[np.sort(first)]
    if at_lab_arg is None:
        av = apply_f(atransf, at, targs) if callable(atransf) else at
        at_lab = fmtx(av, digits[1], drop0ifint=True)
    else:
        at_lab = np.asarray(at_lab_arg, dtype=object)

    ncol_ilab = 0 if ilab_m is None else ilab_m.shape[1]
    area_slab = 25.0 if slab_null else 40.0
    area_anno = (30.0 if showweights else 25.0) if annotate else 10.0
    iadd = 5.0
    area_slab += iadd * ncol_ilab
    area_forest = 100 + iadd * ncol_ilab - area_slab - area_anno
    denom = 100 + iadd * ncol_ilab
    area_slab, area_anno, area_forest = area_slab / denom, area_anno / denom, area_forest / denom
    mult_l, mult_r = area_slab / area_forest, area_anno / area_forest

    if xlim is None:
        f1 = alim[0] if lo_all < alim[0] else lo_all
        f2 = alim[1] if hi_all > alim[1] else hi_all
        rg = f2 - f1
        xlim = [f1 - rg * mult_l, f2 + rg * mult_r]
        xlim = [float(np.round(v, int(digits[1]))) for v in xlim]
    elif np.size(xlim) != 2:
        raise ValueError("Argument 'xlim' must be of length 2.")
    xlim = sorted(float(v) for v in xlim)
    textpos = list(xlim) if textpos_arg is None else list(np.atleast_1d(textpos_arg))
    if np.size(textpos) != 2:
        raise ValueError("Argument 'textpos' must be of length 2.")
    if np.isnan(textpos[0]):
        textpos[0] = xlim[0]
    if np.isnan(textpos[1]):
        textpos[1] = xlim[1]

    rmax = float(np.nanmax(rows_)) if len(rows_) else 0.0
    if ylim is None:
        if int_only and addfit:
            ylim = [-2.0 - (0 if predstyle == "line" else 1), rmax + top]
        else:
            ylim = [0.0, rmax + top]
    elif np.ndim(ylim) == 0 or len(ylim) == 1:
        ylim = [float(np.ravel(ylim)[0]), rmax + top]
    else:
        ylim = sorted(float(v) for v in ylim)
    ylim = [float(v) for v in ylim]

    # ---- the drawing (recorded) ----
    tr.dots = dict(ddd)
    fnt = process_fonts(fonts, 3, tr.family)     # R: par(family=names(fonts)[1], font=fonts[1])
    tr.set_font(*fnt[0])
    tr.plot(np.nan, np.nan, xlim=xlim, ylim=ylim, xlab="", ylab="", yaxt="n", xaxt="n", xaxs="i", yaxs="i",
            bty="n")

    if shade_type == "character":
        tmp = {"zebra": [True, False], "zebra1": [True, False], "zebra2": [False, True], "all": [True]}[shade]
        shade = np.array([tmp[i % len(tmp)] for i in range(k)])
        shade_type = "logical"
    if shade_type == "logical":
        for i in range(k):
            if shade[i]:
                tr.rect(xlim[0], rows_[i] - 0.5, xlim[1], rows_[i] + 0.5, border=colshade, col=colshade)
    elif shade_type == "numeric":
        for r in shade:
            tr.rect(xlim[0], r - 0.5, xlim[1], r + 0.5, border=colshade, col=colshade)

    tr.abline(h=ylim[1] - (top - 1), lty=lty_ok(lty[2]))
    usr = tr.usr
    _reflines(tr, refline, usr[2], ylim[1] - (top - 1))

    height = usr[3] - usr[2]
    cex_adj = strheight_cex_adj(k, height, par_cex, mfrow, em=strheight_em(*fnt[0]))
    if cex is None:
        cex = par_cex * cex_adj
    else:
        if cex_lab is None:
            cex_lab = par_cex * cex
        if cex_axis is None:
            cex_axis = cex
    if cex_lab is None:
        cex_lab = par_cex * cex_adj
    if cex_axis is None:
        cex_axis = par_cex * cex_adj

    polheight = (height / 100) * cex * efac[2]
    if addfit and not int_only:
        for i in range(k):
            if np.isnan(pred[i]):
                continue
            xs, ys = diamond(pred_ci_lb[i], pred[i], pred_ci_ub[i], rows_[i], polheight, alim)
            tr.polygon(x=xs, y=ys, col=col, border=border)

    ciendheight = height / 150 * cex * efac[0]
    arrowwidth = 1.4 / 100 * cex * (xlim[1] - xlim[0])
    arrowheight = height / 150 * cex * efac[1]
    barheight = min(0.25, height / 150 * cex * efac[3])
    pipolheight = (height / 100) * cex * efac[3]

    beta = beta_ci_lb = beta_ci_ub = beta_pi_lb = beta_pi_ub = np.nan
    mlab_ = None
    if addfit and int_only:
        if is_mv and getattr(x, "withG", False) and int(getattr(x, "tau2s", 1)) > 1:
            if isinstance(addpred, (bool, np.bool_)):
                if addpred:
                    raise ValueError("Must specify the level of the inner factor(s) via the 'addpred' argument.")
                pr = predict_any(x, lvl, predtype, tau2_levels=1, gamma2_levels=1)
            else:
                ap = list(np.atleast_1d(addpred))
                if len(ap) == 1:
                    ap = [ap[0], ap[0]]
                pr = predict_any(x, lvl, predtype, tau2_levels=ap[0], gamma2_levels=ap[1])
                addpred = True
        else:
            pr = predict_any(x, lvl, predtype)

        def g(n):
            try:
                v = pr[n]
            except (KeyError, AttributeError):
                v = None
            if v is not None and np.size(v) == 0:   # R: the empty prediction stops seq(beta.ci.lb, beta, ...)
                raise ValueError("'from' must be of length 1")
            return np.nan if v is None else float(np.ravel(v)[0])
        beta, beta_ci_lb, beta_ci_ub = g("pred"), g("ci_lb"), g("ci_ub")
        beta_pi_lb, beta_pi_ub = g("pi_lb"), g("pi_ub")
        if pdo is not None:
            if pdo["pi_lb"] is None or pdo["pi_ub"] is None:
                beta_pi_lb, beta_pi_ub = preddist_cdf_bounds(pdo, predlevel)
            else:
                beta_pi_lb, beta_pi_ub = pdo["pi_lb"], pdo["pi_ub"]
        predres = dict(pred=beta, pi_se=g("pi_se"), pi_dist=(pr["pi_dist"] if "pi_dist" in pr else "norm"),
                       pi_ddf=g("pi_ddf") if "pi_ddf" in pr else np.inf)
        if callable(transf):
            beta, beta_ci_lb, beta_ci_ub, beta_pi_lb, beta_pi_ub = (float(apply_f(transf, v, targs)[0]) for v in
                                                                    (beta, beta_ci_lb, beta_ci_ub, beta_pi_lb,
                                                                     beta_pi_ub))
        beta_ci_lb, beta_ci_ub = (float(v[0]) for v in _psort([beta_ci_lb], [beta_ci_ub]))
        beta_pi_lb, beta_pi_ub = (float(v[0]) for v in _psort([beta_pi_lb], [beta_pi_ub]))
        if olim is not None:
            beta, beta_ci_lb, beta_ci_ub, beta_pi_lb, beta_pi_ub = (float(_applyolim(v, olim)) for v in
                                                                   (beta, beta_ci_lb, beta_ci_ub, beta_pi_lb,
                                                                    beta_pi_ub))
        if meth not in ("FE", "EE", "CE") and addpred:
            if predstyle in ("line", "line2"):
                tr.segments(max(beta_pi_lb, alim[0]), -1, min(beta_pi_ub, alim[1]), -1, lty=lty_ok(lty[1]), col=col[1])
                if beta_pi_lb >= alim[0]:
                    tr.segments(beta_pi_lb, -1 - ciendheight, beta_pi_lb, -1 + ciendheight, col=col[1])
                else:
                    px, py = arrow_poly("l", alim, arrowwidth, -1, arrowheight)
                    tr.polygon(x=px, y=py, col=col[1], border=col[1])
                if beta_pi_ub <= alim[1]:
                    tr.segments(beta_pi_ub, -1 - ciendheight, beta_pi_ub, -1 + ciendheight, col=col[1])
                else:
                    px, py = arrow_poly("r", alim, arrowwidth, -1, arrowheight)
                    tr.polygon(x=px, y=py, col=col[1], border=col[1])
            if predstyle in ("polygon", "diamond"):
                xs, ys = diamond(beta_pi_lb, beta, beta_pi_ub, -2, pipolheight, alim)
                tr.polygon(x=xs, y=ys, col=col[1], border=border[1])
            if predstyle == "bar":
                if beta_pi_lb >= alim[0]:
                    tr.rect(beta_pi_lb, -2 - barheight, beta, -2 + barheight, col=col[1], border=border[1])
                else:
                    tr.rect(alim[0] + arrowwidth, -2 - barheight, beta, -2 + barheight, col=col[1],
                            border=border[1])
                    px, py = arrow_poly("l", alim, arrowwidth, -2, barheight)
                    tr.polygon(x=px, y=py, col=col[1], border=col[1])
                if beta_pi_ub <= alim[1]:
                    tr.rect(beta_pi_ub, -2 - barheight, beta, -2 + barheight, col=col[1], border=border[1])
                else:
                    tr.rect(alim[1] - arrowwidth, -2 - barheight, beta, -2 + barheight, col=col[1],
                            border=border[1])
                    px, py = arrow_poly("r", alim, arrowwidth, -2, barheight)
                    tr.polygon(x=px, y=py, col=col[1], border=col[1])
            if predstyle in ("shade", "dist"):
                tail0, lower_tail = parse_predtail(predtail_arg, predres["pred"]) if predstyle == "dist" \
                    else (np.nan, False)
                draw_pred_distribution(tr, predstyle, -2, -2.5, predres["pred"], predres["pi_se"],
                                       predres["pi_dist"], predres["pi_ddf"], pdo, predlim, tail0, lower_tail,
                                       predlevel, transf, alim, olim, col, border, barheight, efac[3],
                                       beta_pi_lb, beta_pi_ub)
        xs, ys = diamond(beta_ci_lb, beta, beta_ci_ub, -1, polheight, alim)
        tr.polygon(x=xs, y=ys, col=col[0], border=border[0])
        if mlab is None:
            mlab_ = [_MLAB.get(meth, "Random-Effects Model")]
        else:
            mlab_ = [mlab] if isinstance(mlab, str) else list(mlab)
        if len(mlab_) == 1 and predstyle in ("line2", "polygon", "diamond", "bar", "shade"):
            mlab_.append("Prediction Interval" + annosym[0] + pct_label(predlevel, digits[0]) + "% PI" + annosym[2])
        if len(mlab_) == 1 and predstyle == "dist":
            mlab_.append("Predictive Distribution" + annosym[0] + pct_label(predlevel, digits[0]) + "% PI" + annosym[2])
        tr.text(textpos[0], -1 + rowadj[0], mlab_[0], pos=4, cex=cex)
        if predstyle in ("line2", "polygon", "diamond", "bar", "shade", "dist"):
            tr.text(textpos[0], -2 + rowadj[0], mlab_[1], pos=4, cex=cex)

    # x-axis and label
    tr.axis(side=1, at=at, labels=at_lab, cex_axis=cex_axis)
    if xlab is None:
        xlab = setlab(measure, transf_char, atransf_char, 1)
    xl = [xlab] if isinstance(xlab, str) else list(xlab)
    if len(xl) not in (1, 2, 3):
        raise ValueError("Argument 'xlab' argument must be of length 1, 2, or 3.")
    amin, amax = float(np.min(at)), float(np.max(at))
    xmid = amin + (amax - amin) / 2
    xlabfont = [xlabfont] if np.ndim(xlabfont) == 0 else list(xlabfont)
    if len(xl) == 1:
        tr.mtext(xl[0], side=1, at=xmid, line=2.5, cex=cex_lab, font=xlabfont[0])
    if len(xl) == 2:
        tr.mtext(xl[0], side=1, at=amin, line=2.5, cex=cex_lab, adj=xlabadj[0], font=xlabfont[0])
        tr.mtext(xl[1], side=1, at=amax, line=2.5, cex=cex_lab, adj=xlabadj[1], font=xlabfont[0])
    if len(xl) == 3:
        tr.mtext(xl[0], side=1, at=amin, line=2.5, cex=cex_lab, adj=xlabadj[0], font=xlabfont[0])
        tr.mtext(xl[1], side=1, at=xmid, line=2.5, cex=cex_lab,
                 font=xlabfont[1] if len(xlabfont) > 1 else np.nan)     # R: xlabfont[2] is NA (font of par())
        tr.mtext(xl[2], side=1, at=amax, line=2.5, cex=cex_lab, adj=xlabadj[1], font=xlabfont[0])

    # CI ends
    for i in range(k):
        if np.isnan(yi[i]) or np.isnan(vi[i]) or colci_[i] is None:
            continue
        c = colci_[i]
        if ci_lb[i] >= alim[1]:
            px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
            continue
        if ci_ub[i] <= alim[0]:
            px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
            continue
        tr.segments(max(ci_lb[i], alim[0]), rows_[i], min(ci_ub[i], alim[1]), rows_[i], lty=lty_ok(lty[0]), col=c)
        if ci_lb[i] >= alim[0]:
            tr.segments(ci_lb[i], rows_[i] - ciendheight, ci_lb[i], rows_[i] + ciendheight, col=c)
        else:
            px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
        if ci_ub[i] <= alim[1]:
            tr.segments(ci_ub[i], rows_[i] - ciendheight, ci_ub[i], rows_[i] + ciendheight, col=c)
        else:
            px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)

    tr.text(textpos[0], rows_ + rowadj[0], slab_, pos=4, cex=cex)

    if ilab_m is not None:
        if ilab_xpos is None:
            dist = float(np.nanmin(ci_lb)) - xlim[0]
            fr = {1: [0.75], 2: [0.65, 0.85], 3: [0.60, 0.75, 0.90]}.get(ncol_ilab)
            ilab_xpos = list(xlim[0] + dist * np.array(fr)) if fr else \
                list(rseq(xlim[0] + dist * 0.5, xlim[0] + dist * 0.9, ncol_ilab))
        ilab_xpos = list(np.r_[ilab_xpos])
        if len(ilab_xpos) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.xpos' argument "
                             "(%d)." % (ncol_ilab, len(ilab_xpos)))
        if ilab_pos is not None and np.ndim(ilab_pos) == 0:
            ilab_pos = [ilab_pos] * ncol_ilab
        if ilab_lab is not None and np.ndim(ilab_lab) == 0:      # one label given as a plain string
            ilab_lab = [ilab_lab]
        if ilab_lab is not None and len(ilab_lab) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.lab' argument "
                             "(%d)." % (ncol_ilab, len(ilab_lab)))
        tr.set_font(*fnt[2])
        for l in range(ncol_ilab):
            kw = dict(pos=None if ilab_pos is None else ilab_pos[l])
            tr.text(ilab_xpos[l], rows_ + rowadj[2], ilab_m[:, l], cex=cex, **kw)
            if ilab_lab is not None:
                tr.text(ilab_xpos[l], ylim[1] - (top - 1) + 1 + rowadj[2], ilab_lab[l], font=2, cex=cex, **kw)
        tr.set_font(*fnt[0])

    # annotations
    if annotate:
        f = (lambda v: apply_f(atransf, v, targs)) if callable(atransf) else (lambda v: np.asarray(v, float))
        two_rows = predstyle in ("line2", "polygon", "diamond", "bar", "shade", "dist")
        if addfit and int_only:
            est = np.r_[yi, beta]
            lo_ = np.r_[ci_lb, beta_ci_lb]
            hi_ = np.r_[ci_ub, beta_ci_ub]
            if two_rows:
                est, lo_, hi_ = np.r_[yi, beta, np.nan], np.r_[ci_lb, beta_ci_lb, beta_pi_lb], \
                    np.r_[ci_ub, beta_ci_ub, beta_pi_ub]
        else:
            est, lo_, hi_ = yi, ci_lb, ci_ub
        est, lo_, hi_ = f(est), f(lo_), f(hi_)
        if callable(atransf):
            lo_, hi_ = _psort(lo_, hi_)
        cols = [est, lo_, hi_]
        if showweights:
            wv = np.asarray(weights, float)
            if addfit and int_only:
                wv = np.r_[wv, 100.0] if not two_rows else np.r_[wv, 100.0, np.nan]
            cols = [wv] + cols
        dg = ([digits[2]] if showweights else []) + [digits[0]] * 3
        txt = [list(fmtx(c, d)) for c, d in zip(cols, dg)]
        if showweights and addfit and int_only:
            txt[0][len(txt[0]) - (2 if two_rows else 1)] = "100"
        if width is None:
            wd = [max(len(s) for s in c) for c in txt]
        else:
            wd = list(np.r_[width]) if np.ndim(width) else [width] * len(txt)
            if len(wd) != len(txt):
                raise ValueError("Length of the 'width' argument (%d) does not match the number of annotation "
                                 "columns (%d)." % (len(wd), len(txt)))
        txt = [rpad(c, w) for c, w in zip(txt, wd)]
        if showweights:
            wd = wd[1:]
        nrow = len(txt[0])
        lines = []
        for r in range(nrow):
            if showweights:
                lines.append(txt[0][r] + "%" + annosym[0][:1] * 3 + txt[1][r] + annosym[0] + txt[2][r] + annosym[1]
                             + txt[3][r] + annosym[2])
            else:
                lines.append(txt[0][r] + annosym[0] + txt[1][r] + annosym[1] + txt[2][r] + annosym[2])
        if two_rows:
            isna = ["NA" in s for s in lines[:-1]]
            lines = ["" if m else s for s, m in zip(lines[:-1], isna)] + [lines[-1].replace("NA", "").replace("%", "")]
        else:
            lines = ["" if "NA" in s else s for s in lines]
        lines = [s.replace("-", annosym[3]).replace(" ", annosym[4]) for s in lines]
        if addfit and int_only:
            ys_ = np.r_[rows_, -1, -2] if two_rows else np.r_[rows_, -1]
        else:
            ys_ = rows_
        tr.set_font(*fnt[1])
        tr.text(textpos[1], ys_ + rowadj[1], labels=np.array(lines, dtype=object), pos=2, cex=cex)
        tr.set_font(*fnt[0])
    else:
        wd = None
    width_out = wd if annotate else None

    for i in range(k):
        if np.isnan(yi[i]):
            continue
        if alim[0] <= yi[i] <= alim[1]:
            tr.points(x=yi[i], y=rows_[i], pch=pch_[i], col=colout_[i], cex=cex * psize_[i])

    if int_only and addfit:
        tr.abline(h=0, lty=lty_ok(lty[2]))
    tr.text(textpos[0], ylim[1] - (top - 1) + 1 + rowadj[0], header_left, pos=4, font=2, cex=cex)
    tr.text(textpos[1], ylim[1] - (top - 1) + 1 + rowadj[1], header_right, pos=2, font=2, cex=cex)

    res = {"xlim": list(tr.usr[:2]), "alim": list(alim), "at": np.asarray(at, float), "ylim": list(ylim),
           "rows": rows_.copy(), "cex": cex, "cex.lab": cex_lab, "cex.axis": cex_axis,
           "ilab.xpos": None if ilab_m is None else list(ilab_xpos),
           "ilab.pos": None if ilab_m is None or ilab_pos is None else list(ilab_pos),
           "textpos": list(textpos), "areas": [area_slab, area_forest, area_anno]}
    sav = dict(res)
    sav.update(level=lvl, annotate=annotate, digits=digits[0], width=width_out, transf=transf, atransf=atransf,
               targs=targs, alim=list(alim), olim=olim, efac=efac, rowadj=rowadj, fonts=fnt[:2], annosym=annosym)
    return _store(sav, tr, res, draw, ax)


def _getsub(v, subset):
    return None if v is None else v[subset]


@_r_formals("x vi sei ci_lb ci_ub annotate showweights header xlim alim olim ylim at steps level refline digits width xlab slab ilab ilab_lab ilab_xpos ilab_pos order subset transf atransf targs rows efac pch psize plim col colci shade colshade lty fonts cex cex_lab cex_axis")
def forest_default(x, vi=None, sei=None, ci_lb=None, ci_ub=None, annotate=True, showweights=False, header=True,
                   xlim=None, alim=None, olim=None, ylim=None, at=None, steps=5, level=95, refline=0, digits=DEFAULT_DIGITS,
                   width=None, xlab=None, slab=None, ilab=None, ilab_lab=None, ilab_xpos=None, ilab_pos=None,
                   order=None, subset=None, transf=None, atransf=None, targs=None, rows=None, efac=1, pch=15,
                   psize=None, plim=(0.5, 1.5), col=None, colci=None, shade=None, colshade=None, lty=None,
                   fonts=None, cex=None, cex_lab=None, cex_axis=None, measure=None, par_cex=1.0, mfrow=(1, 1),
                   trace=None, draw=True, ax=None, **ddd):
    """R: forest.default().  ``x`` is the vector of effects (R's yi); ``measure`` stands for R's
    attr(yi, "measure") (set by escalc()), ``subset`` is a logical vector (or 1-based indices).  Records the
    primitives in ``trace`` and returns the R return value plus ``trace``.  ``order=`` given as a vector is
    always treated as sort keys (R also accepts the permutation ``order(...)`` by inspecting the call text)."""
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    na_act = na_action_in_force()
    transf_char, atransf_char = _fname(transf), _fname(atransf)
    ddd = dict(ddd)
    textpos_arg = ddd.pop("textpos", None)
    top = ddd.pop("top", 3)
    rowadj = ddd.pop("rowadj", None)
    decreasing = ddd.pop("decreasing", False)
    at_lab_arg = ddd.pop("at_lab", None)
    annosym = ddd.pop("annosym", None)
    xlabadj = ddd.pop("xlabadj", None)
    xlabfont = ddd.pop("xlabfont", 1)
    if "clim" in ddd:
        olim = ddd.pop("clim")
    tabfig = ddd.pop("tabfig", None)
    # R: forest.default() does not have these arguments (they belong to forest.rma()); it warns and goes on
    for _a in ("mlab", "addfit", "addpred", "predstyle", "predlim", "colout", "border"):
        if ddd.pop(_a, None) is not None:
            warnings.warn("The forest.default() function does not have %s '%s' argument." %
                          ("an" if _a[0] in "aeiou" else "a", _a), MetaforWarning, stacklevel=2)
    if ddd:
        _warn_graphics_args(ddd)
    yi_at = yi_attributes(x)        # R: attr(yi, "slab"), attr(yi, "measure")
    yi = np.asarray(x, float).copy()
    measure = yi_at.get("measure") if measure is None else measure
    if slab is None and len(yi_at.get("slab", ())) == len(yi):
        slab = yi_at["slab"]
    lvl = _level(level)
    digits = digits_as_r(digits)
    if np.ndim(digits) == 0:
        digits = [digits, digits, digits]
    digits = list(digits)
    if len(digits) == 2:
        digits = digits + [digits[0]]
    if lty is None:
        lty = ["solid", "solid"]
    else:
        lty = lty_pad(lty, ["solid"])
    efac = list(expand1(efac, 4))
    if len(efac) == 2:
        efac = [efac[0], efac[1], 1, 1]
    if len(efac) == 3:
        efac = [efac[0], efac[1], efac[2], efac[2]]
    efac = [np.nan if e == 0 else float(e) for e in efac]
    if annosym is None:
        annosym = [" [", ", ", "]", "-", " "]
    else:
        annosym = list(annosym)
        if len(annosym) == 3:
            annosym += ["-", " "]
        if len(annosym) == 4:
            annosym += [" "]
        if len(annosym) != 5:
            raise ValueError("Argument 'annosym' must be a vector of length 3 (or 4 or 5).")
    if tabfig in (1, 2, 3):       # R: tabular-figure symbols (thin space, minus sign / en dash, en / figure space)
        annosym = list(_TABFIG[tabfig])
    if colshade is None:
        colshade = coladj(-0.1)
    meas = "GEN" if measure is None else measure
    estlab = setlab(meas, transf_char, atransf_char, 3, short=True)
    header_right = estlab + annosym[0] + pct_label(lvl, digits[0]) + "% CI" + annosym[2]
    if isinstance(header, (bool, np.bool_)):
        if header:
            header_left = "Study"
        else:
            header_left = header_right = None
    else:
        header = [header] if isinstance(header, str) else list(header)
        header_left = header[0]
        if len(header) > 1:
            header_right = header[1]
    if not annotate:
        header_right = None
    if olim is not None:
        if len(olim) != 2:
            raise ValueError("Argument 'olim' must be of length 2.")
        if np.any(np.isnan(np.asarray(olim, float))):
            raise ValueError("Argument 'olim' cannot contain NAs.")
        olim = sorted(olim)
    if rowadj is None:
        rowadj = [0.0, 0.0, 0.0]
    else:
        rowadj = list(np.r_[rowadj])
        if len(rowadj) == 1:
            rowadj = [rowadj[0], rowadj[0], 0.0]
        if len(rowadj) == 2:
            rowadj = rowadj + [0.0]
    if xlabadj is None:
        xlabadj = [np.nan, np.nan]
    else:
        xlabadj = list(np.r_[xlabadj])
        if len(xlabadj) == 1:
            xlabadj = [xlabadj[0], 1 - xlabadj[0]]
    crit = float(stats.norm.isf(lvl / 2))
    if ci_lb is not None and ci_ub is not None:
        ci_lb, ci_ub = np.asarray(ci_lb, float).copy(), np.asarray(ci_ub, float).copy()
        if len(ci_lb) != len(ci_ub):
            raise ValueError("Length of 'ci.lb' and 'ci.ub' are not the same.")
        if vi is None and sei is None:
            vi = ((ci_ub - ci_lb) / (2 * crit)) ** 2
        elif vi is None:
            vi = np.asarray(sei, float) ** 2
        vi = np.asarray(vi, float).copy()
        if len(ci_lb) != len(vi):
            raise ValueError("Length of 'vi' (or 'sei') does not match the length of ('ci.lb','ci.ub').")
    else:
        if vi is None:
            if sei is None:
                raise ValueError("Must specify either 'vi', 'sei', or ('ci.lb','ci.ub').")
            vi = np.asarray(sei, float) ** 2
        vi = np.asarray(vi, float).copy()
        if len(yi) != len(vi):
            raise ValueError("Length of 'vi' (or 'sei') does not match the length of 'yi'.")
        for a in (yi, vi):
            a[np.isnan(a)] = np.nan      # R's NA (from conv_delta() or conv_wald()) as an ordinary NaN: no numpy warning
        ci_lb = yi - crit * np.sqrt(vi)
        ci_ub = yi + crit * np.sqrt(vi)
    k = len(yi)
    if len(vi) != k:
        raise ValueError("Length of 'yi' does not match the length of 'vi', 'sei', or the ('ci.lb','ci.ub').")
    slab_null = False
    if slab is None:
        slab_ = np.array(["Study %d" % i for i in range(1, k + 1)], dtype=object)
        slab_null = True
    else:
        if np.ndim(slab) == 0 and isinstance(slab, float) and np.isnan(slab):
            slab_ = np.array([""] * k, dtype=object)
            slab_null = True
        else:
            slab_ = np.array(list(slab), dtype=object)
    if len(slab_) != k:
        raise ValueError("Length of the 'slab' argument (%d) does not correspond to the number of outcomes (%d)."
                         % (len(slab_), k))
    ilab_m = None
    if ilab is not None:
        ilab_m = np.asarray(ilab, dtype=object)
        if ilab_m.ndim == 1:
            ilab_m = ilab_m[:, None]
        if ilab_m.shape[0] != k:
            raise ValueError("Length of the 'ilab' argument (%d) does not correspond to the number of outcomes (%d)."
                             % (ilab_m.shape[0], k))

    def _vec(v, name, default=None):
        if v is None:
            return None if default is None else np.array([default] * k, dtype=object)
        v = list(expand1(v, k))
        if len(v) != k:
            raise ValueError("Length of the '%s' argument (%d) does not correspond to the number of outcomes (%d)."
                             % (name, len(v), k))
        return np.array(v, dtype=object)

    pch_ = _vec(pch, "pch")
    psize_ = None if psize is None else np.array(_vec(psize, "psize"), float)
    col_ = _vec(col, "col", "black")
    colci_ = _vec(colci if colci is not None else col, "colci", "black")
    shade_type = "none"
    if isinstance(shade, str):
        shade_type = "character"
        shade = shade
        if shade not in ("zebra", "zebra1", "zebra2", "all"):
            raise ValueError("Unknown option specified for the 'shade' argument.")
    elif shade is True:
        shade, shade_type = "zebra", "character"
    elif shade is not None and np.ndim(shade) > 0:
        shade = np.asarray(shade)
        shade_type = "logical" if shade.dtype == bool else "numeric"
    if subset is not None:
        subset = np.asarray(subset)
        if subset.dtype != bool:
            m = np.zeros(k, bool)
            m[subset.astype(int) - 1] = True
            subset = m
    if order is not None:
        if isinstance(order, str):
            if order not in ("rev", "est", "obs", "yi", "prec", "vi"):
                raise ValueError("'arg' should be one of “rev”, “est”, “obs”, “yi”, “prec”, “vi”")
            if order == "rev":
                sv = np.arange(k - 1, -1, -1)
            elif order in ("est", "obs", "yi"):
                sv = np.argsort(yi, kind="stable")
            else:
                sv = np.lexsort((yi, vi))
        else:
            if len(order) != k:
                raise ValueError("Length of the 'order' argument (%d) does not correspond to the number of "
                                 "outcomes (%d)." % (len(order), k))
            keys = np.asarray(order, float)
            sv = np.argsort(-keys if decreasing else keys, kind="stable")
        yi, vi, ci_lb, ci_ub, slab_, pch_, col_, colci_ = (a[sv] for a in (yi, vi, ci_lb, ci_ub, slab_, pch_, col_,
                                                                          colci_))
        if ilab_m is not None:
            ilab_m = ilab_m[sv]
        if psize_ is not None:
            psize_ = psize_[sv]
        if subset is not None:
            subset = subset[sv]
        if shade_type == "logical":
            shade = shade[sv]
    if subset is not None:
        yi, vi, ci_lb, ci_ub, slab_, pch_, col_, colci_ = (a[subset] for a in (yi, vi, ci_lb, ci_ub, slab_, pch_,
                                                                              col_, colci_))
        if ilab_m is not None:
            ilab_m = ilab_m[subset]
        if psize_ is not None:
            psize_ = psize_[subset]
        if shade_type == "logical":
            shade = shade[subset]
    k = len(yi)
    if rows is None:
        rows_ = np.arange(k, 0, -1).astype(float)
    elif np.ndim(rows) == 0:
        rows_ = np.arange(rows, rows - k, -1).astype(float)
    else:
        rows_ = np.asarray(rows, float)
    if len(rows_) != k:
        raise ValueError("Length of the 'rows' argument (%d) does not correspond to the number of outcomes (%d)%s."
                         % (len(rows_), k, "" if subset is None else " after subsetting"))
    rev = slice(None, None, -1)
    yi, vi, ci_lb, ci_ub, slab_, pch_, col_, colci_, rows_ = (a[rev] for a in (yi, vi, ci_lb, ci_ub, slab_, pch_, col_,
                                                                             colci_, rows_))
    if ilab_m is not None:
        ilab_m = ilab_m[rev]
    if psize_ is not None:
        psize_ = psize_[rev]
    if shade_type == "logical":
        shade = shade[rev]
    na = np.isnan(yi) | np.isnan(vi)
    if na.any() and na_act == "na.fail":
        raise ValueError("Missing values in results.")
    if na.any() and na_act == "na.omit":
        keep = ~na
        rows_new = rows_.copy()
        for r in rows_[na]:
            rows_new[rows_ >= r] -= 1
        rows_ = rows_new[keep]
        yi, vi, ci_lb, ci_ub, slab_, pch_, col_, colci_ = (a[keep] for a in (yi, vi, ci_lb, ci_ub, slab_, pch_,
                                                                            col_, colci_))
        if ilab_m is not None:
            ilab_m = ilab_m[keep]
        if psize_ is not None:
            psize_ = psize_[keep]
        if shade_type == "logical":
            shade = shade[keep]
    k = len(yi)
    if callable(transf):
        yi, ci_lb, ci_ub = (apply_f(transf, a, targs) for a in (yi, ci_lb, ci_ub))
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    if olim is not None:
        yi, ci_lb, ci_ub = (_applyolim(a, olim) for a in (yi, ci_lb, ci_ub))
    weights = None
    if showweights:
        weights = 1 / vi
        weights = 100 * weights / np.nansum(weights)
    if psize_ is None:
        if np.any(vi[~np.isnan(vi)] <= 0):
            psize_ = np.ones(k)
        else:
            plim = list(plim)
            if len(plim) < 2:
                raise ValueError("Argument 'plim' must be of length 2 or 3.")
            wi = 1 / np.sqrt(vi)
            psize_ = None
            if not np.isnan(plim[0]) and not np.isnan(plim[1]):
                rg = np.nanmax(wi) - np.nanmin(wi)
                if rg <= np.finfo(float).eps ** 0.5:
                    psize_ = np.ones(k)
                else:
                    psize_ = (wi - np.nanmin(wi)) / rg * (plim[1] - plim[0]) + plim[0]
            if np.isnan(plim[0]) and not np.isnan(plim[1]):
                psize_ = wi / np.nanmax(wi) * plim[1]
                if len(plim) == 3:
                    psize_[psize_ <= plim[2]] = plim[2]
            if not np.isnan(plim[0]) and np.isnan(plim[1]):
                psize_ = wi / np.nanmin(wi) * plim[0]
                if len(plim) == 3:
                    psize_[psize_ >= plim[2]] = plim[2]
            if psize_ is None or np.all(np.isnan(psize_)):
                psize_ = np.ones(k)
    if at is not None:
        at = np.asarray(at, float)
        if np.any(np.isnan(at)):
            raise ValueError("Argument 'at' cannot contain NAs.")
        if np.any(np.isinf(at)):
            raise ValueError("Argument 'at' cannot contain +-Inf values.")
    lo_all, hi_all = float(np.nanmin(ci_lb)), float(np.nanmax(ci_ub))
    alim_spec = True
    if alim is None:
        if at is None:
            pr_ = r_pretty(lo_all, hi_all, n=steps - 1)
            alim = [float(pr_.min()), float(pr_.max())]
            alim_spec = False
        else:
            alim = [float(at.min()), float(at.max())]
    else:
        alim = [float(a) for a in alim]
    alim = sorted(alim)[:2]
    if np.any(np.isnan(alim)):
        raise ValueError("Argument 'alim' cannot contain NAs.")
    if at is None:
        at = rseq(alim[0], alim[1], steps) if alim_spec else r_pretty(lo_all, hi_all, n=steps - 1)
    else:
        at = at.copy()
        at[at < alim[0]] = alim[0]
        at[at > alim[1]] = alim[1]
        _, first = np.unique(at, return_index=True)
        at = at[np.sort(first)]
    if at_lab_arg is None:
        av = apply_f(atransf, at, targs) if callable(atransf) else at
        at_lab = fmtx(av, digits[1], drop0ifint=True)
    else:
        at_lab = np.asarray(at_lab_arg, dtype=object)
    ncol_ilab = 0 if ilab_m is None else ilab_m.shape[1]
    area_slab = 25.0 if slab_null else 40.0
    area_anno = (30.0 if showweights else 25.0) if annotate else 10.0
    iadd = 5.0
    area_slab += iadd * ncol_ilab
    area_forest = 100 + iadd * ncol_ilab - area_slab - area_anno
    denom = 100 + iadd * ncol_ilab
    area_slab, area_anno, area_forest = area_slab / denom, area_anno / denom, area_forest / denom
    mult_l, mult_r = area_slab / area_forest, area_anno / area_forest
    if xlim is None:
        f1 = alim[0] if lo_all < alim[0] else lo_all
        f2 = alim[1] if hi_all > alim[1] else hi_all
        rg = f2 - f1
        xlim = [f1 - rg * mult_l, f2 + rg * mult_r]
        xlim = [float(np.round(v, int(digits[1]))) for v in xlim]
    elif len(xlim) != 2:
        raise ValueError("Argument 'xlim' must be of length 2.")
    xlim = sorted(float(v) for v in xlim)
    textpos = list(xlim) if textpos_arg is None else list(textpos_arg)
    if len(textpos) != 2:
        raise ValueError("Argument 'textpos' must be of length 2.")
    if np.isnan(textpos[0]):
        textpos[0] = xlim[0]
    if np.isnan(textpos[1]):
        textpos[1] = xlim[1]
    rmax = float(np.nanmax(rows_)) if len(rows_) else 0.0
    if ylim is None:
        ylim = [0.0, rmax + top]
    elif np.ndim(ylim) == 0 or len(ylim) == 1:
        ylim = [float(np.ravel(ylim)[0]), rmax + top]
    else:
        ylim = sorted(float(v) for v in ylim)
    ylim = [float(v) for v in ylim]

    tr = Trace() if trace is None else trace
    tr.dots = dict(ddd)
    fnt = process_fonts(fonts, 3, tr.family)     # R: par(family=names(fonts)[1], font=fonts[1])
    tr.set_font(*fnt[0])
    tr.plot(np.nan, np.nan, xlim=xlim, ylim=ylim, xlab="", ylab="", yaxt="n", xaxt="n", xaxs="i", yaxs="i",
            bty="n")
    if shade_type == "character":
        tmp = {"zebra": [True, False], "zebra1": [True, False], "zebra2": [False, True], "all": [True]}[shade]
        shade = np.array([tmp[i % len(tmp)] for i in range(k)])
        shade_type = "logical"
    if shade_type == "logical":
        for i in range(k):
            if shade[i]:
                tr.rect(xlim[0], rows_[i] - 0.5, xlim[1], rows_[i] + 0.5, border=colshade, col=colshade)
    elif shade_type == "numeric":
        for r in shade:
            tr.rect(xlim[0], r - 0.5, xlim[1], r + 0.5, border=colshade, col=colshade)
    tr.abline(h=ylim[1] - (top - 1), lty=lty_ok(lty[1]))
    usr = tr.usr
    _reflines(tr, refline, usr[2], ylim[1] - (top - 1))
    height = usr[3] - usr[2]
    cex_adj = strheight_cex_adj(k, height, par_cex, mfrow, em=strheight_em(*fnt[0]))
    if cex is None:
        cex = par_cex * cex_adj
    else:
        if cex_lab is None:
            cex_lab = par_cex * cex
        if cex_axis is None:
            cex_axis = cex
    if cex_lab is None:
        cex_lab = par_cex * cex_adj
    if cex_axis is None:
        cex_axis = par_cex * cex_adj
    tr.axis(side=1, at=at, labels=at_lab, cex_axis=cex_axis)
    if xlab is None:
        xlab = setlab(meas, transf_char, atransf_char, 1)
    xl = [xlab] if isinstance(xlab, str) else list(xlab)
    if len(xl) not in (1, 2, 3):
        raise ValueError("Argument 'xlab' argument must be of length 1, 2, or 3.")
    amin, amax = float(np.min(at)), float(np.max(at))
    xmid = amin + (amax - amin) / 2
    xlabfont = [xlabfont] if np.ndim(xlabfont) == 0 else list(xlabfont)
    if len(xl) == 1:
        tr.mtext(xl[0], side=1, at=xmid, line=2.5, cex=cex_lab, font=xlabfont[0])
    if len(xl) == 2:
        tr.mtext(xl[0], side=1, at=amin, line=2.5, cex=cex_lab, adj=xlabadj[0], font=xlabfont[0])
        tr.mtext(xl[1], side=1, at=amax, line=2.5, cex=cex_lab, adj=xlabadj[1], font=xlabfont[0])
    if len(xl) == 3:
        tr.mtext(xl[0], side=1, at=amin, line=2.5, cex=cex_lab, adj=xlabadj[0], font=xlabfont[0])
        tr.mtext(xl[1], side=1, at=xmid, line=2.5, cex=cex_lab,
                 font=xlabfont[1] if len(xlabfont) > 1 else np.nan)     # R: xlabfont[2] is NA (font of par())
        tr.mtext(xl[2], side=1, at=amax, line=2.5, cex=cex_lab, adj=xlabadj[1], font=xlabfont[0])
    ciendheight = height / 150 * cex * efac[0]
    arrowwidth = 1.4 / 100 * cex * (xlim[1] - xlim[0])
    arrowheight = height / 150 * cex * efac[1]
    for i in range(k):
        if np.isnan(yi[i]) or np.isnan(ci_lb[i]) or np.isnan(ci_ub[i]) or _isna(colci_[i]):
            continue
        c = colci_[i]
        if ci_lb[i] >= alim[1]:
            px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
            continue
        if ci_ub[i] <= alim[0]:
            px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
            continue
        tr.segments(max(ci_lb[i], alim[0]), rows_[i], min(ci_ub[i], alim[1]), rows_[i], lty=lty_ok(lty[0]), col=c)
        if ci_lb[i] >= alim[0]:
            tr.segments(ci_lb[i], rows_[i] - ciendheight, ci_lb[i], rows_[i] + ciendheight, col=c)
        else:
            px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
        if ci_ub[i] <= alim[1]:
            tr.segments(ci_ub[i], rows_[i] - ciendheight, ci_ub[i], rows_[i] + ciendheight, col=c)
        else:
            px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
    tr.text(textpos[0], rows_ + rowadj[0], slab_, pos=4, cex=cex, col=col_)
    if ilab_m is not None:
        if ilab_xpos is None:
            dist = float(np.nanmin(ci_lb)) - xlim[0]
            fr = {1: [0.75], 2: [0.65, 0.85], 3: [0.60, 0.75, 0.90]}.get(ncol_ilab)
            ilab_xpos = list(xlim[0] + dist * np.array(fr)) if fr else \
                list(rseq(xlim[0] + dist * 0.5, xlim[0] + dist * 0.9, ncol_ilab))
        ilab_xpos = list(np.r_[ilab_xpos])
        if len(ilab_xpos) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.xpos' argument "
                             "(%d)." % (ncol_ilab, len(ilab_xpos)))
        if ilab_pos is not None and np.ndim(ilab_pos) == 0:
            ilab_pos = [ilab_pos] * ncol_ilab
        if ilab_lab is not None and np.ndim(ilab_lab) == 0:      # one label given as a plain string
            ilab_lab = [ilab_lab]
        if ilab_lab is not None and len(ilab_lab) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.lab' argument "
                             "(%d)." % (ncol_ilab, len(ilab_lab)))
        tr.set_font(*fnt[2])
        for l in range(ncol_ilab):
            kw = dict(pos=None if ilab_pos is None else ilab_pos[l])
            tr.text(ilab_xpos[l], rows_ + rowadj[2], ilab_m[:, l], cex=cex, **kw)
            if ilab_lab is not None:
                tr.text(ilab_xpos[l], ylim[1] - (top - 1) + 1 + rowadj[2], ilab_lab[l], font=2, cex=cex, **kw)
        tr.set_font(*fnt[0])
    wd = None
    if annotate:
        f = (lambda v: apply_f(atransf, v, targs)) if callable(atransf) else (lambda v: np.asarray(v, float))
        est, lo_, hi_ = f(yi), f(ci_lb), f(ci_ub)
        if callable(atransf):
            lo_, hi_ = _psort(lo_, hi_)
        cols = [est, lo_, hi_]
        if showweights:
            cols = [weights] + cols
        dg = ([digits[2]] if showweights else []) + [digits[0]] * 3
        txt = [list(fmtx(c, d)) for c, d in zip(cols, dg)]
        if width is None:
            wd = [max(len(s) for s in c) for c in txt]
        else:
            wd = list(np.r_[width]) if np.ndim(width) else [width] * len(txt)
            if len(wd) != len(txt):
                raise ValueError("Length of the 'width' argument (%d) does not match the number of annotation "
                                 "columns (%d)." % (len(wd), len(txt)))
        txt = [rpad(c, w) for c, w in zip(txt, wd)]
        lines = []
        for r in range(len(txt[0])):
            if showweights:
                lines.append(txt[0][r] + "%" + annosym[0][:1] * 3 + txt[1][r] + annosym[0] + txt[2][r] + annosym[1]
                             + txt[3][r] + annosym[2])
            else:
                lines.append(txt[0][r] + annosym[0] + txt[1][r] + annosym[1] + txt[2][r] + annosym[2])
        lines = ["" if "NA" in s else s for s in lines]
        lines = [s.replace("-", annosym[3]).replace(" ", annosym[4]) for s in lines]
        tr.set_font(*fnt[1])
        tr.text(textpos[1], rows_ + rowadj[1], labels=np.array(lines, dtype=object), pos=2, cex=cex, col=col_)
        tr.set_font(*fnt[0])
        if showweights:
            wd = wd[1:]
    for i in range(k):
        if np.isnan(yi[i]):
            continue
        if alim[0] <= yi[i] <= alim[1]:
            tr.points(x=yi[i], y=rows_[i], pch=pch_[i], col=col_[i], cex=cex * psize_[i])
    tr.text(textpos[0], ylim[1] - (top - 1) + 1 + rowadj[0], header_left, pos=4, font=2, cex=cex)
    tr.text(textpos[1], ylim[1] - (top - 1) + 1 + rowadj[1], header_right, pos=2, font=2, cex=cex)
    res = {"xlim": list(tr.usr[:2]), "alim": list(alim), "at": np.asarray(at, float), "ylim": list(ylim),
           "rows": rows_.copy(), "cex": cex, "cex.lab": cex_lab, "cex.axis": cex_axis,
           "ilab.xpos": None if ilab_m is None else list(ilab_xpos),
           "ilab.pos": None if ilab_m is None or ilab_pos is None else list(ilab_pos),
           "textpos": list(textpos)}
    sav = dict(res)
    sav.update(level=lvl, annotate=annotate, digits=digits[0], width=wd if annotate else None, transf=transf,
               atransf=atransf, targs=targs, alim=list(alim), olim=olim, efac=efac, rowadj=rowadj, fonts=fnt[:2],
               annosym=annosym)
    return _store(sav, tr, res, draw, ax)


@_r_formals("x annotate header xlim alim olim ylim at steps refline digits width xlab ilab ilab_lab ilab_xpos ilab_pos transf atransf targs rows efac pch psize col colci shade colshade lty fonts cex cex_lab cex_axis")
def forest_cumul(x, annotate=True, header=True, xlim=None, alim=None, olim=None, ylim=None, at=None, steps=5,
                 refline=0, digits=DEFAULT_DIGITS, width=None, xlab=None, ilab=None, ilab_lab=None, ilab_xpos=None,
                 ilab_pos=None, transf=None, atransf=None, targs=None, rows=None, efac=1, pch=15, psize=1,
                 col=None, colci=None, shade=None, colshade=None, lty=None, fonts=None, cex=None, cex_lab=None,
                 cex_axis=None, par_cex=1.0, mfrow=(1, 1), trace=None, draw=True, ax=None, **ddd):
    """R: forest.cumul.rma() for a cumul object (cumul_plot.cumul())."""
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    na_act = na_action_in_force()
    transf_char, atransf_char = _fname(transf), _fname(atransf)
    ddd = dict(ddd)
    ddd.pop("envelope", None)
    textpos_arg = ddd.pop("textpos", None)
    top = ddd.pop("top", 3)
    rowadj = ddd.pop("rowadj", None)
    annosym = ddd.pop("annosym", None)
    xlabadj = ddd.pop("xlabadj", None)
    xlabfont = ddd.pop("xlabfont", 1)
    at_lab_arg = ddd.pop("at_lab", None)
    if "clim" in ddd:
        olim = ddd.pop("clim")
    tabfig = ddd.pop("tabfig", None)
    if ddd:
        _warn_graphics_args(ddd)
    se = np.asarray(x["se"], float)
    if x["transf"]:
        se = np.zeros(len(x["estimate"]))
    yi = np.asarray(x["estimate"], float)
    black = "black"
    if col is None:
        col = black
    if colci is None:
        colci = col
    if colshade is None:
        colshade = coladj(-0.1)
    level = _level(x["level"])
    digits = digits_as_r(digits)
    if np.ndim(digits) == 0:
        digits = [digits, digits]
    digits = list(digits)
    if lty is None:
        lty = ["solid", "solid"]
    else:
        lty = lty_pad(lty, ["solid"])
    efac = list(expand1(efac, 4))
    if len(efac) == 2:
        efac = efac + [1, 1]
    if len(efac) == 3:
        efac = efac + [efac[2]]
    efac = [np.nan if e == 0 else float(e) for e in efac]
    if rowadj is None:
        rowadj = [0.0, 0.0, 0.0]
    else:
        rowadj = list(np.r_[rowadj])
        if len(rowadj) == 1:
            rowadj = [rowadj[0], rowadj[0], 0.0]
        if len(rowadj) == 2:
            rowadj = rowadj + [0.0]
    if annosym is None:
        annosym = [" [", ", ", "]", "-", " "]
    else:
        annosym = list(annosym)
        if len(annosym) == 3:
            annosym += ["-", " "]
        if len(annosym) == 4:
            annosym += [" "]
        if len(annosym) != 5:
            raise ValueError("Argument 'annosym' must be a vector of length 3 (or 4 or 5).")
    if tabfig in (1, 2, 3):       # R: tabular-figure symbols (thin space, minus sign / en dash, en / figure space)
        annosym = list(_TABFIG[tabfig])
    if xlabadj is None:
        xlabadj = [np.nan, np.nan]
    measure = _item(x, "measure")
    estlab = setlab(measure, transf_char, atransf_char, 3, short=True)
    header_right = estlab + annosym[0] + pct_label(level, digits[0]) + "% CI" + annosym[2]
    if isinstance(header, (bool, np.bool_)):
        if header:
            header_left = "Study"
        else:
            header_left = header_right = None
    else:
        header = [header] if isinstance(header, str) else list(header)
        header_left = header[0]
        if len(header) > 1:
            header_right = header[1]
    if not annotate:
        header_right = None
    if olim is not None:
        olim = sorted(olim)

    vi = se ** 2
    ci_lb = np.asarray(x["ci_lb"], float)
    ci_ub = np.asarray(x["ci_ub"], float)
    k = len(yi)
    if x["slab_null"]:
        slab = ["+ Study %s" % i for i in x["ids"]]
        slab[0] = "Study %s" % x["ids"][0]
        slab_null = True
    else:
        slab = ["+ %s" % _paste_str(s) for s in x["slab"]]
        slab[0] = "%s" % _paste_str(x["slab"][0])
        slab_null = False
    slab = np.array(slab, dtype=object)

    ilab_m = None
    if ilab is not None:
        ilab_m = np.asarray(ilab, dtype=object)
        if ilab_m.ndim == 1:
            ilab_m = ilab_m[:, None]
        if ilab_m.shape[0] != k:
            raise ValueError("Length of the 'ilab' argument (%d) does not correspond to the number of outcomes "
                             "(%d)." % (ilab_m.shape[0], k))
    pch_ = np.array(expand1(pch, k), dtype=object)
    psize_ = np.array(expand1(psize, k), float)
    col_ = np.array(expand1(col, k), dtype=object)
    colci_ = np.array(expand1(colci, k), dtype=object)
    shade_type = "none"
    if isinstance(shade, str):
        shade_type = "character"
        if shade not in ("zebra", "zebra1", "zebra2", "all"):
            raise ValueError("Unknown option specified for the 'shade' argument.")
    elif shade is True:
        shade, shade_type = "zebra", "character"
    elif shade is not None and np.ndim(shade) > 0:
        shade = np.asarray(shade)
        shade_type = "logical" if shade.dtype == bool else "numeric"

    if rows is None:
        rows_ = np.arange(k, 0, -1).astype(float)
    elif np.ndim(rows) == 0:
        rows_ = np.arange(rows, rows - k, -1).astype(float)
    else:
        rows_ = np.asarray(rows, float)
    if len(rows_) != k:
        raise ValueError("Length of the 'rows' argument (%d) does not correspond to the number of outcomes (%d)."
                         % (len(rows_), k))
    rev = slice(None, None, -1)
    yi, vi, ci_lb, ci_ub, slab, pch_, psize_, col_, colci_, rows_ = (
        a[rev] for a in (yi, vi, ci_lb, ci_ub, slab, pch_, psize_, col_, colci_, rows_))
    if ilab_m is not None:
        ilab_m = ilab_m[rev]
    if shade_type == "logical":
        shade = shade[rev]
    na = np.isnan(yi) | np.isnan(vi)
    if na.any() and na_act == "na.fail":
        raise ValueError("Missing values in results.")
    if na.any() and na_act == "na.omit":
        keep = ~na
        rows_new = rows_.copy()
        for r in rows_[na]:
            rows_new[rows_ >= r] -= 1
        rows_ = rows_new[keep]
        yi, vi, ci_lb, ci_ub, slab, pch_, psize_, col_, colci_ = (a[keep] for a in (yi, vi, ci_lb, ci_ub, slab,
                                                                                      pch_, psize_, col_, colci_))
        if ilab_m is not None:
            ilab_m = ilab_m[keep]
        if shade_type == "logical":
            shade = shade[keep]
    k = len(yi)
    if callable(transf):
        yi, ci_lb, ci_ub = (apply_f(transf, a, targs) for a in (yi, ci_lb, ci_ub))
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    if olim is not None:
        yi, ci_lb, ci_ub = (_applyolim(a, olim) for a in (yi, ci_lb, ci_ub))

    if at is not None:
        at = np.asarray(at, float)
        if np.any(np.isnan(at)):
            raise ValueError("Argument 'at' cannot contain NAs.")
        if np.any(np.isinf(at)):
            raise ValueError("Argument 'at' cannot contain +-Inf values.")
    lo_all, hi_all = float(np.nanmin(ci_lb)), float(np.nanmax(ci_ub))
    alim_spec = True
    if alim is None:
        if at is None:
            pr_ = r_pretty(lo_all, hi_all, n=steps - 1)
            alim = [float(pr_.min()), float(pr_.max())]
            alim_spec = False
        else:
            alim = [float(at.min()), float(at.max())]
    alim = sorted(float(a) for a in alim)[:2]
    if at is None:
        at = rseq(alim[0], alim[1], steps) if alim_spec else r_pretty(lo_all, hi_all, n=steps - 1)
    else:
        at = at.copy()
        at[at < alim[0]] = alim[0]
        at[at > alim[1]] = alim[1]
        _, first = np.unique(at, return_index=True)
        at = at[np.sort(first)]
    if at_lab_arg is None:
        av = apply_f(atransf, at, targs) if callable(atransf) else at
        at_lab = fmtx(av, digits[1], drop0ifint=True)
    else:
        at_lab = np.asarray(at_lab_arg, dtype=object)

    ncol_ilab = 0 if ilab_m is None else ilab_m.shape[1]
    area_slab = 25.0 if slab_null else 40.0
    area_anno = 25.0 if annotate else 10.0
    iadd = 5.0
    area_slab += iadd * ncol_ilab
    area_forest = 100 + iadd * ncol_ilab - area_slab - area_anno
    denom = 100 + iadd * ncol_ilab
    area_slab, area_anno, area_forest = area_slab / denom, area_anno / denom, area_forest / denom
    mult_l, mult_r = area_slab / area_forest, area_anno / area_forest
    if xlim is None:
        f1 = alim[0] if lo_all < alim[0] else lo_all
        f2 = alim[1] if hi_all > alim[1] else hi_all
        rg = f2 - f1
        xlim = [f1 - rg * mult_l, f2 + rg * mult_r]
        xlim = [float(np.round(v, int(digits[1]))) for v in xlim]
    elif len(xlim) != 2:
        raise ValueError("Argument 'xlim' must be of length 2.")
    xlim = sorted(float(v) for v in xlim)
    textpos = list(xlim) if textpos_arg is None else list(textpos_arg)
    if len(textpos) != 2:
        raise ValueError("Argument 'textpos' must be of length 2.")
    if np.isnan(textpos[0]):
        textpos[0] = xlim[0]
    if np.isnan(textpos[1]):
        textpos[1] = xlim[1]
    rmax = float(np.nanmax(rows_))
    if ylim is None:
        ylim = [0.0, rmax + top]
    elif np.ndim(ylim) == 0 or len(ylim) == 1:
        ylim = [float(np.ravel(ylim)[0]), rmax + top]
    else:
        ylim = sorted(float(v) for v in ylim)

    tr = Trace() if trace is None else trace
    tr.dots = dict(ddd)
    fnt = process_fonts(fonts, 3, tr.family)     # R: par(family=names(fonts)[1], font=fonts[1])
    tr.set_font(*fnt[0])
    tr.plot(np.nan, np.nan, xlim=xlim, ylim=ylim, xlab="", ylab="", yaxt="n", xaxt="n", xaxs="i", yaxs="i",
            bty="n")
    if shade_type == "character":
        tmp = {"zebra": [True, False], "zebra1": [True, False], "zebra2": [False, True], "all": [True]}[shade]
        shade = np.array([tmp[i % len(tmp)] for i in range(k)])
        shade_type = "logical"
    if shade_type == "logical":
        for i in range(k):
            if shade[i]:
                tr.rect(xlim[0], rows_[i] - 0.5, xlim[1], rows_[i] + 0.5, border=colshade, col=colshade)
    elif shade_type == "numeric":
        for r in shade:
            tr.rect(xlim[0], r - 0.5, xlim[1], r + 0.5, border=colshade, col=colshade)
    tr.abline(h=ylim[1] - (top - 1), lty=lty_ok(lty[1]))
    usr = tr.usr
    _reflines(tr, refline, usr[2], ylim[1] - (top - 1))
    height = usr[3] - usr[2]
    cex_adj = strheight_cex_adj(k, height, par_cex, mfrow, em=strheight_em(*fnt[0]))
    if cex is None:
        cex = par_cex * cex_adj
    else:
        if cex_lab is None:
            cex_lab = par_cex * cex
        if cex_axis is None:
            cex_axis = cex
    if cex_lab is None:
        cex_lab = par_cex * cex_adj
    if cex_axis is None:
        cex_axis = par_cex * cex_adj

    tr.axis(side=1, at=at, labels=at_lab, cex_axis=cex_axis)
    if xlab is None:
        xlab = setlab(measure, transf_char, atransf_char, 2)
    xl = [xlab] if isinstance(xlab, str) else list(xlab)
    if len(xl) not in (1, 2, 3):
        raise ValueError("Argument 'xlab' argument must be of length 1, 2, or 3.")
    amin, amax = float(np.min(at)), float(np.max(at))
    xmid = amin + (amax - amin) / 2
    xlabfont = [xlabfont] if np.ndim(xlabfont) == 0 else list(xlabfont)
    if len(xl) == 1:
        tr.mtext(xl[0], side=1, at=xmid, line=2.5, cex=cex_lab, font=xlabfont[0])
    if len(xl) == 2:
        tr.mtext(xl[0], side=1, at=amin, line=2.5, cex=cex_lab, adj=xlabadj[0], font=xlabfont[0])
        tr.mtext(xl[1], side=1, at=amax, line=2.5, cex=cex_lab, adj=xlabadj[1], font=xlabfont[0])
    if len(xl) == 3:
        tr.mtext(xl[0], side=1, at=amin, line=2.5, cex=cex_lab, adj=xlabadj[0], font=xlabfont[0])
        tr.mtext(xl[1], side=1, at=xmid, line=2.5, cex=cex_lab,
                 font=xlabfont[1] if len(xlabfont) > 1 else np.nan)     # R: xlabfont[2] is NA (font of par())
        tr.mtext(xl[2], side=1, at=amax, line=2.5, cex=cex_lab, adj=xlabadj[1], font=xlabfont[0])

    ciendheight = height / 150 * cex * efac[0]
    arrowwidth = 1.4 / 100 * cex * (xlim[1] - xlim[0])
    arrowheight = height / 150 * cex * efac[1]
    for i in range(k):
        if np.isnan(yi[i]) or np.isnan(vi[i]) or colci_[i] is None:
            continue
        c = colci_[i]
        if ci_lb[i] >= alim[1]:
            px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
            continue
        if ci_ub[i] <= alim[0]:
            px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
            continue
        tr.segments(max(ci_lb[i], alim[0]), rows_[i], min(ci_ub[i], alim[1]), rows_[i], lty=lty_ok(lty[0]), col=c)
        if ci_lb[i] >= alim[0]:
            tr.segments(ci_lb[i], rows_[i] - ciendheight, ci_lb[i], rows_[i] + ciendheight, col=c)
        else:
            px, py = arrow_poly("l", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)
        if ci_ub[i] <= alim[1]:
            tr.segments(ci_ub[i], rows_[i] - ciendheight, ci_ub[i], rows_[i] + ciendheight, col=c)
        else:
            px, py = arrow_poly("r", alim, arrowwidth, rows_[i], arrowheight)
            tr.polygon(x=px, y=py, col=c, border=c)

    tr.text(textpos[0], rows_ + rowadj[0], slab, pos=4, cex=cex, col=col_)

    if ilab_m is not None:
        if ilab_xpos is None:
            dist = float(np.nanmin(ci_lb)) - xlim[0]
            fr = {1: [0.75], 2: [0.65, 0.85], 3: [0.60, 0.75, 0.90]}.get(ncol_ilab)
            ilab_xpos = list(xlim[0] + dist * np.array(fr)) if fr else \
                list(rseq(xlim[0] + dist * 0.5, xlim[0] + dist * 0.9, ncol_ilab))
        ilab_xpos = list(np.r_[ilab_xpos])
        if len(ilab_xpos) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.xpos' argument "
                             "(%d)." % (ncol_ilab, len(ilab_xpos)))
        if ilab_pos is not None and np.ndim(ilab_pos) == 0:
            ilab_pos = [ilab_pos] * ncol_ilab
        if ilab_lab is not None and np.ndim(ilab_lab) == 0:      # one label given as a plain string
            ilab_lab = [ilab_lab]
        if ilab_lab is not None and len(ilab_lab) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.lab' argument "
                             "(%d)." % (ncol_ilab, len(ilab_lab)))
        tr.set_font(*fnt[2])
        for l in range(ncol_ilab):
            kw = dict(pos=None if ilab_pos is None else ilab_pos[l])
            tr.text(ilab_xpos[l], rows_ + rowadj[2], ilab_m[:, l], cex=cex, **kw)
            if ilab_lab is not None:
                tr.text(ilab_xpos[l], ylim[1] - (top - 1) + 1 + rowadj[2], ilab_lab[l], font=2, cex=cex, **kw)
        tr.set_font(*fnt[0])

    if annotate:
        if callable(atransf):
            cols = [apply_f(atransf, v, targs) for v in (yi, ci_lb, ci_ub)]
            cols[1], cols[2] = _psort(cols[1], cols[2])
        else:
            cols = [yi, ci_lb, ci_ub]
        txt = [list(fmtx(c, digits[0])) for c in cols]
        if width is None:
            wd = [max(len(s) for s in c) for c in txt]
        else:
            wd = list(np.r_[width]) if np.ndim(width) else [width] * 3
            if len(wd) != 3:
                raise ValueError("Length of the 'width' argument (%d) does not the match number of annotation "
                                 "columns (3)." % len(wd))
        txt = [rpad(c, w) for c, w in zip(txt, wd)]
        lines = [txt[0][r] + annosym[0] + txt[1][r] + annosym[1] + txt[2][r] + annosym[2] for r in range(len(txt[0]))]
        lines = ["" if "NA" in s else s for s in lines]
        lines = [s.replace("-", annosym[3]).replace(" ", annosym[4]) for s in lines]
        tr.set_font(*fnt[1])
        tr.text(textpos[1], rows_ + rowadj[1], labels=np.array(lines, dtype=object), pos=2, cex=cex, col=col_)
        tr.set_font(*fnt[0])
        width_out = wd
    else:
        width_out = None

    for i in range(k):
        if np.isnan(yi[i]):
            continue
        if alim[0] <= yi[i] <= alim[1]:
            tr.points(x=yi[i], y=rows_[i], pch=pch_[i], cex=cex * psize_[i], col=col_[i])

    tr.text(textpos[0], ylim[1] - (top - 1) + 1 + rowadj[0], header_left, pos=4, font=2, cex=cex)
    tr.text(textpos[1], ylim[1] - (top - 1) + 1 + rowadj[1], header_right, pos=2, font=2, cex=cex)

    res = {"xlim": list(tr.usr[:2]), "alim": list(alim), "at": np.asarray(at, float), "ylim": list(ylim),
           "rows": rows_.copy(), "cex": cex, "cex.lab": cex_lab, "cex.axis": cex_axis,
           "ilab.xpos": None if ilab_m is None else list(ilab_xpos),
           "ilab.pos": None if ilab_m is None or ilab_pos is None else list(ilab_pos),
           "textpos": list(textpos)}
    sav = dict(res)
    sav.update(level=level, annotate=annotate, digits=digits[0], width=width_out, transf=transf, atransf=atransf,
               targs=targs, alim=list(alim), olim=olim, efac=efac, rowadj=rowadj, fonts=fnt[:2], annosym=annosym)
    return _store(sav, tr, res, draw, ax)
