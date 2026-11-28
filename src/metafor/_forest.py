# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of forest.rma() from the R package 'metafor' 5.3-4 (forest.rma.r, forest.r;
# pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  Same
# licence (GPL-2.0-or-later).  See PROVENANCE-S4S7.md for what is copied versus adapted.
"""forest(): forest plot (matplotlib) that also returns the plot-layout list R returns.

The numeric return value (xlim, alim, at, ylim, rows, cex, textpos, areas, ...) is the parity
target.  The drawing re-implements the same layout in matplotlib with R's 7 x 7 inch device and
R's margins, but it is not a pixel copy.

Not ported: predstyle "shade"/"dist", rma.mv-specific branches, trim-and-fill, ``fonts``,
``tabfig``, ``rowadj``/``xlabadj`` fine-tuning beyond what is listed in the signature.
"""

import numpy as np
from scipy import stats

from ._plot_utils import PlotData, coladj_light, fmtx, r_pretty, setlab
from .rma_uni import NotImplementedInPort, _level
from . import uni_methods

_MLAB = {"FE": "Fixed-Effect Model", "EE": "Equal-Effects Model", "CE": "Common-Effect Model"}


def _fname(f):
    return "FALSE" if not callable(f) else getattr(f, "__name__", "fun")


def _psort(lo, hi):
    lo = np.asarray(lo, float)
    hi = np.asarray(hi, float)
    flip = lo > hi
    flip &= ~np.isnan(flip.astype(float))
    return np.where(flip, hi, lo), np.where(flip, lo, hi)


def _applyolim(v, olim):
    v = np.array(v, float)
    v[v < olim[0]] = olim[0]
    v[v > olim[1]] = olim[1]
    return v


def _expand(v, n, name):
    if np.ndim(v) == 0 or (isinstance(v, str)):
        return [v] * n
    v = list(v)
    if len(v) != n:
        raise ValueError("Length of the '%s' argument (%d) does not correspond to the size of the original "
                         "dataset (%d)." % (name, len(v), n))
    return v


def _apply(f, v, targs):
    return np.array([np.nan if (t is None or (isinstance(t, float) and np.isnan(t))) else
                     (f(t) if targs is None else f(t, targs)) for t in np.atleast_1d(v)], float)


def forest(x, annotate=True, addfit=True, addpred=False, predstyle="line", showweights=False, header=True,
           xlim=None, alim=None, olim=None, ylim=None, at=None, steps=5, level=None, refline=0, digits=2,
           width=None, xlab=None, slab=None, mlab=None, ilab=None, ilab_lab=None, ilab_xpos=None, ilab_pos=None,
           order=None, transf=None, atransf=None, targs=None, rows=None, efac=1, pch=15, psize=None,
           plim=(0.5, 1.5), colout="black", colci=None, col=None, border=None, shade=None, colshade=None,
           lty=None, cex=None, cex_lab=None, cex_axis=None, ax=None, draw=True, **ddd):
    """R: forest() / forest.rma().  Returns a PlotData (dict) like R's invisible list; ``.fig``/``.ax`` added.

    ``order`` may be one of R's keywords or a vector of sort keys (length k_all).  ``draw=False`` only
    computes the layout.  ``textpos``, ``top``, ``rowadj``, ``decreasing``, ``at_lab``, ``predtype`` and
    ``pi_type`` are accepted through ``**ddd`` as in R's dots.
    """
    if getattr(x, "yi_f", None) is None or getattr(x, "vi_f", None) is None or getattr(x, "X_f", None) is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    if getattr(x, "model", "") in ("rma.ls", "rma.gen") or x.__class__.__name__ in ("RmaLs", "RmaMv"):
        raise NotImplementedInPort("forest() is only ported for rma.uni (and rma.uni.selmodel) objects.")
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    transf_char, atransf_char = _fname(transf), _fname(atransf)
    if predstyle not in ("line", "line2", "polygon", "diamond", "bar", "shade", "dist"):
        raise ValueError("'arg' should be one of 'line', 'line2', 'polygon', 'diamond', 'bar', 'shade', 'dist'")
    if predstyle in ("shade", "dist"):
        raise NotImplementedInPort("predstyle='%s' is not ported." % predstyle)
    if predstyle != "line" and addpred is False:
        addpred = True            # R: specifying predstyle sets addpred=TRUE automatically
    ddd = dict(ddd)
    textpos_arg = ddd.pop("textpos", None)
    top = ddd.pop("top", 3)
    rowadj = ddd.pop("rowadj", 0)
    decreasing = ddd.pop("decreasing", False)
    at_lab = ddd.pop("at_lab", None)
    predtype = ddd.pop("predtype", ddd.pop("pi_type", "default"))
    if "clim" in ddd:
        olim = ddd.pop("clim")
    if ddd:
        raise TypeError("Unknown argument(s): " + ", ".join(ddd))
    rowadj = np.r_[rowadj, rowadj, 0.0][:3] if np.ndim(rowadj) == 0 else np.r_[list(rowadj), [0.0] * 3][:3]

    lvl = _level(x.level if level is None else level)
    if np.ndim(digits) == 0:
        digits = [int(digits)] * 3
    digits = list(digits)
    if len(digits) == 2:
        digits = digits + [digits[0]]

    efac = list(np.r_[efac] if np.ndim(efac) else [efac])
    if len(efac) == 1:
        efac = efac * 4
    if len(efac) == 2:
        efac = [efac[0], efac[0], efac[1], efac[1]]
    if len(efac) == 3:
        efac = efac + [efac[2]]
    efac = [np.nan if e == 0 else e for e in efac]

    if lty is None:
        lty = ["-", ":", "-"]
    else:
        lty = [lty] if np.ndim(lty) == 0 else list(lty)
        lty = (lty + [":", "-"])[:3] if len(lty) == 1 else (lty + ["-"])[:3]

    measure = x.measure
    estlab = setlab(measure, transf_char, atransf_char, 3, short=True)
    pct = lambda: ("%g" % round(100 * (1 - lvl), digits[0]))
    annosym = [" [", ", ", "]"]
    header_right = estlab + annosym[0] + pct() + "% CI" + annosym[2]
    if isinstance(header, bool):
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

    int_only = bool(x.int_only)
    meth = x.method
    colout_default = colout
    if int_only:
        col_ = ["black", "black", coladj_light(-0.2), None]
        if col is not None:
            col = [col] if np.ndim(col) == 0 else list(col)
            col_ = col + col_[len(col):]
        col = col_
        border = ["black", "black"] if border is None else ([border, "black"] if np.ndim(border) == 0 else list(border))
    else:
        col = coladj_light(-0.2) if col is None else col
        border = coladj_light(-0.3) if border is None else border
    colshade = coladj_light(-0.1) if colshade is None else colshade

    # ---- data ----
    yi = np.asarray(x.yi_f, float).copy()
    vi = np.asarray(x.vi_f, float).copy()
    X = np.asarray(x.X_f, float).copy()
    k = len(yi)
    not_na0 = np.asarray(x.not_na, bool)

    slab_null = False
    if slab is None:
        if x.slab_null:
            slab_ = ["Study %s" % i for i in x.ids]
            slab_null = True
        else:
            slab_ = list(x.slab)
    else:
        if np.ndim(slab) == 0 and (slab is None or (isinstance(slab, float) and np.isnan(slab))):
            slab_ = [""] * x.k_all
            slab_null = True
        else:
            slab_ = list(slab)
            if len(slab_) != x.k_all:
                raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the "
                                 "original dataset (%d)." % (len(slab_), x.k_all))
        if x.subset is not None:
            sub = np.asarray(x.subset)
            slab_ = [s for s, m in zip(slab_, sub) if m] if sub.dtype == bool else [slab_[i] for i in sub]
    slab_ = np.array(slab_, dtype=object)
    if len(slab_) != k:
        slab_ = slab_[:k]

    def _sub(v, name):
        v = _expand(v, x.k_all, name)
        if x.subset is not None:
            sub = np.asarray(x.subset)
            v = [s for s, m in zip(v, sub) if m] if sub.dtype == bool else [v[i] for i in sub]
        return np.array(v, dtype=object)

    ilab_m = None
    if ilab is not None:
        ilab_m = np.asarray(ilab, dtype=object)
        if ilab_m.ndim == 1:
            ilab_m = ilab_m[:, None]
        if ilab_m.shape[0] != x.k_all:
            raise ValueError("Length of the 'ilab' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (ilab_m.shape[0], x.k_all))
        if x.subset is not None:
            ilab_m = ilab_m[np.asarray(x.subset)]
    pch_ = _sub(pch, "pch")
    psize_ = None if psize is None else np.array(_sub(psize, "psize"), float)
    colout_ = _sub(colout, "colout")
    colci_ = _sub(colout_default if colci is None else colci, "colci")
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
            shade = np.array(_sub(shade, "shade"), bool)

    # fitted values (na.pass: full length k)
    pred_full = X @ np.asarray(x.beta, float).ravel()
    pred = pred_full.copy()
    if int_only:
        pred_ci_lb = np.full(k, np.nan)
        pred_ci_ub = np.full(k, np.nan)
    else:
        pr = uni_methods.predict(x, level=lvl, predtype=predtype) if predtype != "default" else \
            uni_methods.predict(x, level=lvl)
        pred = np.full(k, np.nan)
        pred_ci_lb = np.full(k, np.nan)
        pred_ci_ub = np.full(k, np.nan)
        pred[not_na0] = np.asarray(pr["pred"], float)
        lb, ub = (pr["pi_lb"], pr["pi_ub"]) if addpred is True else (pr["ci_lb"], pr["ci_ub"])
        pred_ci_lb[not_na0] = np.asarray(lb, float)
        pred_ci_ub[not_na0] = np.asarray(ub, float)
    weights = np.full(k, np.nan)
    weights[not_na0] = uni_methods.weights(x)
    if x.__class__.__name__ == "RmaUni" and getattr(x, "model", "") == "rma.uni.selmodel":
        weights = np.ones(k)

    # ---- ordering ----
    if order is not None:
        if isinstance(order, str):
            if order not in ("rev", "est", "obs", "yi", "fit", "prec", "vi", "resid", "rstandard", "abs.resid",
                             "abs.rstandard"):
                raise ValueError("'arg' should be one of 'rev', 'est', 'obs', 'yi', 'fit', 'prec', 'vi', 'resid', "
                                 "'rstandard', 'abs.resid', 'abs.rstandard'")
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
                z = np.full(k, np.nan)
                z[not_na0] = uni_methods.rstandard(x)["z"]
                sv = np.lexsort((yi, np.abs(z) if order == "abs.rstandard" else z))
        else:
            keys = np.array(_sub(order, "order"), float)
            sv = np.argsort(-keys if decreasing else keys, kind="stable")
        yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights = (a[sv] for a in
                                                                  (yi, vi, X, slab_, pred, pred_ci_lb, pred_ci_ub, weights))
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

    # ---- NAs (na.action = "na.omit") ----
    na = np.isnan(yi) | np.isnan(vi) | np.any(np.isnan(X), axis=1)
    if na.any():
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

    crit = stats.norm.isf(lvl / 2)
    ci_lb = yi - crit * np.sqrt(vi)
    ci_ub = yi + crit * np.sqrt(vi)
    if callable(transf):
        yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub = (_apply(transf, a, targs) for a in
                                                         (yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub))
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    pred_ci_lb, pred_ci_ub = _psort(pred_ci_lb, pred_ci_ub)
    if olim is not None:
        yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub = (_applyolim(a, olim) for a in
                                                         (yi, ci_lb, ci_ub, pred, pred_ci_lb, pred_ci_ub))

    if psize_ is None:
        plim = list(plim)
        wi = np.sqrt(weights)
        psize_ = None
        if not np.isnan(plim[0]) and not np.isnan(plim[1]):
            rng = np.nanmax(wi) - np.nanmin(wi)
            if rng <= np.finfo(float).eps ** 0.5:
                psize_ = np.ones(k)
            else:
                psize_ = (wi - np.nanmin(wi)) / rng * (plim[1] - plim[0]) + plim[0]
        if np.isnan(plim[0]) and not np.isnan(plim[1]):
            psize_ = wi / np.nanmax(wi) * plim[1]
            if len(plim) == 3:
                psize_[psize_ <= plim[2]] = plim[2]
        if not np.isnan(plim[0]) and np.isnan(plim[1]) and psize_ is None:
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
    lo_all, hi_all = np.nanmin(ci_lb), np.nanmax(ci_ub)
    alim_spec = True
    if alim is None:
        if at is None:
            pr_ = r_pretty(lo_all, hi_all, n=steps - 1)
            alim = [pr_.min(), pr_.max()]
            alim_spec = False
        else:
            alim = [at.min(), at.max()]
    else:
        if len(alim) != 2:
            raise ValueError("Argument 'alim' must be of length 2.")
        alim = list(alim)
    alim = sorted(alim)
    if np.any(np.isnan(alim)):
        raise ValueError("Argument 'alim' cannot contain NAs.")
    if at is None:
        at = np.linspace(alim[0], alim[1], steps) if alim_spec else r_pretty(lo_all, hi_all, n=steps - 1)
    else:
        at = np.clip(at, alim[0], alim[1])
        _, first = np.unique(at, return_index=True)
        at = at[np.sort(first)]
    if at_lab is None:
        av = _apply(atransf, at, targs) if callable(atransf) else at
        at_lab = fmtx(av, digits[1], drop0ifint=True)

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
        rng = f2 - f1
        xlim = [f1 - rng * mult_l, f2 + rng * mult_r]
        xlim = [float(np.round(v, digits[1])) for v in xlim]
    elif len(xlim) != 2:
        raise ValueError("Argument 'xlim' must be of length 2.")
    xlim = sorted(xlim)
    textpos = list(xlim) if textpos_arg is None else list(textpos_arg)
    if len(textpos) != 2:
        raise ValueError("Argument 'textpos' must be of length 2.")
    if np.isnan(textpos[0]):
        textpos[0] = xlim[0]
    if np.isnan(textpos[1]):
        textpos[1] = xlim[1]

    rmax = np.nanmax(rows_) if len(rows_) else 0.0
    if ylim is None:
        if int_only and addfit:
            ylim = [-2.0 - (0 if predstyle == "line" else 1), rmax + top]
        else:
            ylim = [0.0, rmax + top]
    elif np.ndim(ylim) == 0 or len(ylim) == 1:
        ylim = [float(np.ravel(ylim)[0]), rmax + top]
    else:
        ylim = sorted(ylim)
    ylim = [float(v) for v in ylim]

    # ---- cex (R: depends on the height of the figure and strheight("O") on a 7 x 7 inch device) ----
    height = ylim[1] - ylim[0]
    fig_w, fig_h = 7.0, 7.0
    m_l, m_b, m_r, m_t = 1.1 * 0.2, 5.1 * 0.2, 1.1 * 0.2, 3.1 * 0.2        # inches, R mar c(5.1,1.1,3.1,1.1)
    plot_h_in = fig_h - m_b - m_t
    lheight = (0.72 * 12 / 72) / plot_h_in * height                           # strheight("O"), 12 pt
    cex_adj = height / (1.25 * k * lheight) if k * lheight > height * 0.8 else 1.0
    if cex is None:
        cex = 1.0 * cex_adj
    else:
        if cex_lab is None:
            cex_lab = 1.0 * cex
        if cex_axis is None:
            cex_axis = cex
    if cex_lab is None:
        cex_lab = 1.0 * cex_adj
    if cex_axis is None:
        cex_axis = 1.0 * cex_adj

    if ilab_m is not None and ilab_xpos is None:
        dist = np.nanmin(ci_lb) - xlim[0]
        fr = {1: [0.75], 2: [0.65, 0.85], 3: [0.60, 0.75, 0.90]}.get(ncol_ilab)
        ilab_xpos = list(xlim[0] + dist * np.array(fr)) if fr else \
            list(np.linspace(xlim[0] + dist * 0.5, xlim[0] + dist * 0.9, ncol_ilab))
    if ilab_m is not None:
        if len(ilab_xpos) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.xpos' argument "
                             "(%d)." % (ncol_ilab, len(ilab_xpos)))
        if ilab_pos is not None and np.ndim(ilab_pos) == 0:
            ilab_pos = [ilab_pos] * ncol_ilab
        if ilab_lab is not None and len(ilab_lab) != ncol_ilab:
            raise ValueError("Number of 'ilab' columns (%d) does not match the length of the 'ilab.lab' argument "
                             "(%d)." % (ncol_ilab, len(ilab_lab)))

    res = PlotData(xlim=list(xlim), alim=list(alim), at=np.asarray(at, float), ylim=list(ylim), rows=rows_.copy(),
                   cex=cex, **{"cex.lab": cex_lab, "cex.axis": cex_axis,
                               "ilab.xpos": None if ilab_m is None else list(ilab_xpos),
                               "ilab.pos": None if ilab_m is None else ilab_pos,
                               "textpos": list(textpos), "areas": [area_slab, area_forest, area_anno]})
    # summary-estimate quantities (needed for annotation and the drawing)
    beta = beta_ci_lb = beta_ci_ub = beta_pi_lb = beta_pi_ub = np.nan
    if addfit and int_only:
        pr = uni_methods.predict(x, level=lvl) if predtype == "default" else uni_methods.predict(x, level=lvl, predtype=predtype)
        vals = [float(np.ravel(pr[n])[0]) for n in ("pred", "ci_lb", "ci_ub", "pi_lb", "pi_ub")]
        if callable(transf):
            vals = [float(_apply(transf, v, targs)[0]) for v in vals]
        beta, beta_ci_lb, beta_ci_ub, beta_pi_lb, beta_pi_ub = vals
        beta_ci_lb, beta_ci_ub = (float(v[0]) for v in _psort([beta_ci_lb], [beta_ci_ub]))
        beta_pi_lb, beta_pi_ub = (float(v[0]) for v in _psort([beta_pi_lb], [beta_pi_ub]))
        if olim is not None:
            beta, beta_ci_lb, beta_ci_ub, beta_pi_lb, beta_pi_ub = (float(_applyolim(v, olim)) for v in
                                                                   (beta, beta_ci_lb, beta_ci_ub, beta_pi_lb, beta_pi_ub))
    if not draw:
        return res

    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle
    if ax is None:
        fig = plt.figure(figsize=(fig_w, fig_h))
        ax = fig.add_axes([m_l / fig_w, m_b / fig_h, 1 - (m_l + m_r) / fig_w, plot_h_in / fig_h])
    else:
        fig = ax.figure
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_yticks([])
    ax.set_xticks([])
    pt = 12.0                                  # R's default pointsize
    colshade_ = colshade

    if shade_type == "character":
        tmp = {"zebra": [True, False], "zebra1": [True, False], "zebra2": [False, True], "all": [True]}[shade]
        shade = np.array([tmp[i % len(tmp)] for i in range(k)])
        shade_type = "logical"
    if shade_type == "logical":
        for i in range(k):
            if shade[i]:
                ax.add_patch(Rectangle((xlim[0], rows_[i] - 0.5), xlim[1] - xlim[0], 1, fc=colshade_, ec=colshade_, lw=0.5, zorder=0))
    elif shade_type == "numeric":
        for r in shade:
            ax.add_patch(Rectangle((xlim[0], r - 0.5), xlim[1] - xlim[0], 1, fc=colshade_, ec=colshade_, lw=0.5, zorder=0))

    ax.axhline(ylim[1] - (top - 1), ls=lty[2], color="black", lw=0.8)
    if np.ndim(refline) == 0 and refline is not None and not (isinstance(refline, float) and np.isnan(refline)):
        ax.plot([refline, refline], [ylim[0], ylim[1] - (top - 1)], ls=":", color="black", lw=0.8)

    polylen = 10000
    polheight = (height / 100) * cex * efac[2]

    def diamond(lo, mid, hi, y, ph, fc, ec):
        xs = np.r_[np.linspace(lo, mid, polylen), np.linspace(mid, hi, polylen),
                   np.linspace(hi, mid, polylen), np.linspace(mid, lo, polylen)]
        ad = np.arange(polylen) * (ph / (polylen - 1))
        ys = np.r_[y + ad, y + ph - ad, y - ad, y - ph + ad]
        sel = (xs > alim[0]) & (xs < alim[1])
        ax.add_patch(Polygon(np.c_[xs[sel], ys[sel]], closed=True, fc=fc, ec=ec, lw=0.8, zorder=3))

    if addfit and not int_only:
        for i in range(k):
            if np.isnan(pred[i]):
                continue
            diamond(pred_ci_lb[i], pred[i], pred_ci_ub[i], rows_[i], polheight, col, border)

    ciendheight = height / 150 * cex * efac[0]
    arrowwidth = 1.4 / 100 * cex * (xlim[1] - xlim[0])
    arrowheight = height / 150 * cex * efac[1]
    barheight = min(0.25, height / 150 * cex * efac[3])
    pipolheight = (height / 100) * cex * efac[3]

    def seg(x0, y0, x1, y1, **kw):
        ax.plot([x0, x1], [y0, y1], solid_capstyle="butt", zorder=4, **kw)

    def arrow(side, y, ah, color):
        a0 = alim[0] if side == "l" else alim[1]
        sg = 1 if side == "l" else -1
        ax.add_patch(Polygon([[a0, y], [a0 + sg * arrowwidth, y + ah], [a0 + sg * arrowwidth, y - ah]], closed=True,
                             fc=color, ec=color, lw=0.8, zorder=4))

    mlab_ = None
    if addfit and int_only:
        if mlab is None:
            mlab_ = [_MLAB.get(meth, "Random-Effects Model")]
        else:
            mlab_ = [mlab] if isinstance(mlab, str) else list(mlab)
        if len(mlab_) == 1 and predstyle in ("line2", "polygon", "diamond", "bar"):
            mlab_.append("Prediction Interval" + annosym[0] + pct() + "% PI" + annosym[2])
        if meth not in ("FE", "EE", "CE") and addpred:
            if predstyle in ("line", "line2"):
                seg(max(beta_pi_lb, alim[0]), -1, min(beta_pi_ub, alim[1]), -1, ls=lty[1], color=col[1], lw=0.8)
                if beta_pi_lb >= alim[0]:
                    seg(beta_pi_lb, -1 - ciendheight, beta_pi_lb, -1 + ciendheight, color=col[1], lw=0.8)
                else:
                    arrow("l", -1, arrowheight, col[1])
                if beta_pi_ub <= alim[1]:
                    seg(beta_pi_ub, -1 - ciendheight, beta_pi_ub, -1 + ciendheight, color=col[1], lw=0.8)
                else:
                    arrow("r", -1, arrowheight, col[1])
            if predstyle in ("polygon", "diamond"):
                diamond(beta_pi_lb, beta, beta_pi_ub, -2, pipolheight, col[1], border[1])
            if predstyle == "bar":
                for lim, sd, side in ((beta_pi_lb, -1, "l"), (beta_pi_ub, 1, "r")):
                    inside = lim >= alim[0] if side == "l" else lim <= alim[1]
                    e = lim if inside else (alim[0] + arrowwidth if side == "l" else alim[1] - arrowwidth)
                    ax.add_patch(Rectangle((min(e, beta), -2 - barheight), abs(beta - e), 2 * barheight,
                                           fc=col[1], ec=border[1], lw=0.8, zorder=3))
                    if not inside:
                        arrow(side, -2, barheight, col[1])
        diamond(beta_ci_lb, beta, beta_ci_ub, -1, polheight, col[0], border[0])
        ax.text(textpos[0], -1 + rowadj[0], mlab_[0], ha="left", va="center", fontsize=pt * cex, zorder=5)
        if predstyle in ("line2", "polygon", "diamond", "bar"):
            ax.text(textpos[0], -2 + rowadj[0], mlab_[1], ha="left", va="center", fontsize=pt * cex, zorder=5)

    # x-axis
    ax.spines["bottom"].set_visible(True)
    ax.spines["bottom"].set_bounds(float(np.min(at)), float(np.max(at)))
    ax.spines["bottom"].set_position(("data", ylim[0]))
    ax.set_xticks(at)
    ax.set_xticklabels(at_lab, fontsize=pt * cex_axis)
    ax.tick_params(axis="x", length=5, width=0.8)
    if xlab is None:
        xlab = setlab(measure, transf_char, atransf_char, 1)
    xl = [xlab] if isinstance(xlab, str) else list(xlab)
    xc = float(np.min(at)) + (float(np.max(at)) - float(np.min(at))) / 2
    for txt, xpos, ha in (([(xl[0], xc, "center")] if len(xl) == 1 else
                           [(xl[0], float(np.min(at)), "left"), (xl[-1], float(np.max(at)), "right")] +
                           ([(xl[1], xc, "center")] if len(xl) == 3 else []))):
        ax.annotate(txt, xy=(xpos, 0), xycoords=("data", "axes fraction"), xytext=(0, -32), textcoords="offset points",
                    ha=ha, va="center", fontsize=pt * cex_lab, annotation_clip=False)

    # CIs
    for i in range(k):
        if np.isnan(yi[i]) or np.isnan(vi[i]):
            continue
        c = colci_[i]
        if ci_lb[i] >= alim[1]:
            arrow("r", rows_[i], arrowheight, c)
            continue
        if ci_ub[i] <= alim[0]:
            arrow("l", rows_[i], arrowheight, c)
            continue
        seg(max(ci_lb[i], alim[0]), rows_[i], min(ci_ub[i], alim[1]), rows_[i], ls=lty[0], color=c, lw=0.8)
        if ci_lb[i] >= alim[0]:
            seg(ci_lb[i], rows_[i] - ciendheight, ci_lb[i], rows_[i] + ciendheight, color=c, lw=0.8)
        else:
            arrow("l", rows_[i], arrowheight, c)
        if ci_ub[i] <= alim[1]:
            seg(ci_ub[i], rows_[i] - ciendheight, ci_ub[i], rows_[i] + ciendheight, color=c, lw=0.8)
        else:
            arrow("r", rows_[i], arrowheight, c)

    for i in range(k):
        ax.text(textpos[0], rows_[i] + rowadj[0], str(slab_[i]), ha="left", va="center", fontsize=pt * cex, zorder=5)

    if ilab_m is not None:
        for l in range(ncol_ilab):
            ha = {None: "center", 1: "center", 2: "right", 3: "left", 4: "left"}  # R pos codes (approx.)
            hh = "center" if ilab_pos is None or ilab_pos[l] is None else {2: "right", 4: "left"}.get(ilab_pos[l], "center")
            for i in range(k):
                ax.text(ilab_xpos[l], rows_[i] + rowadj[2], str(ilab_m[i, l]), ha=hh, va="center", fontsize=pt * cex, zorder=5)
            if ilab_lab is not None:
                ax.text(ilab_xpos[l], ylim[1] - (top - 1) + 1 + rowadj[2], ilab_lab[l], ha=hh, va="center",
                        fontsize=pt * cex, fontweight="bold", zorder=5)

    # annotations
    if annotate:
        f = (lambda v: _apply(atransf, v, targs)) if callable(atransf) else (lambda v: np.asarray(v, float))
        if addfit and int_only:
            est = np.r_[yi, beta]
            lo_ = np.r_[ci_lb, beta_ci_lb]
            hi_ = np.r_[ci_ub, beta_ci_ub]
            if predstyle in ("line2", "polygon", "diamond", "bar"):
                est, lo_, hi_ = np.r_[est, np.nan], np.r_[lo_, beta_pi_lb], np.r_[hi_, beta_pi_ub]
        else:
            est, lo_, hi_ = yi, ci_lb, ci_ub
        est, lo_, hi_ = f(est), f(lo_), f(hi_)
        if callable(atransf):
            lo_, hi_ = _psort(lo_, hi_)
        cols = [est, lo_, hi_]
        wcol = None
        if showweights:
            wv = np.asarray(weights, float)
            if addfit and int_only:
                wv = np.r_[wv, 100.0]
                if predstyle in ("line2", "polygon", "diamond", "bar"):
                    wv = np.r_[wv, np.nan]
            wcol = wv
            cols = [wv] + cols
        dg = ([digits[2]] if showweights else []) + [digits[0]] * 3
        txt = [fmtx(c, d) for c, d in zip(cols, dg)]
        if showweights and addfit and int_only:
            txt[0][len(yi)] = "100"
        if width is None:
            wd = [max(len(s) for s in c) for c in txt]
        else:
            wd = list(np.r_[width] if np.ndim(width) else [width] * len(txt))
        txt = [[s.rjust(w) for s in c] for c, w in zip(txt, wd)]
        nrow = len(txt[0])
        lines = []
        for r in range(nrow):
            if showweights:
                lines.append(txt[0][r] + "%   " + txt[1][r] + annosym[0] + txt[2][r] + annosym[1] + txt[3][r] + annosym[2])
            else:
                lines.append(txt[0][r] + annosym[0] + txt[1][r] + annosym[1] + txt[2][r] + annosym[2])
        lines = ["" if "NA" in s else s for s in lines]
        if predstyle in ("line2", "polygon", "diamond", "bar") and addfit and int_only:
            lines[-1] = (txt[0][-1] + annosym[0] + txt[1][-1] + annosym[1] + txt[2][-1] + annosym[2]).replace("NA", "")
        if addfit and int_only:
            ys_ = list(rows_) + [-1] + ([-2] if predstyle in ("line2", "polygon", "diamond", "bar") else [])
        else:
            ys_ = list(rows_)
        for yv, s in zip(ys_, lines):
            ax.text(textpos[1], yv + rowadj[1], s, ha="right", va="center", fontsize=pt * cex * 0.78,
                    family="monospace", zorder=5)

    for i in range(k):
        if np.isnan(yi[i]):
            continue
        if alim[0] <= yi[i] <= alim[1]:
            ax.scatter([yi[i]], [rows_[i]], s=(pt * cex * psize_[i] * 0.55) ** 2, marker={15: "s", 19: "o", 16: "o", 17: "^", 18: "D"}.get(pch_[i], "s"),
                       color=colout_[i], zorder=5, linewidths=0)

    if int_only and addfit:
        ax.axhline(0, ls=lty[2], color="black", lw=0.8)
    if header_left is not None:
        ax.text(textpos[0], ylim[1] - (top - 1) + 1 + rowadj[0], header_left, ha="left", va="center",
                fontsize=pt * cex, fontweight="bold", zorder=5)
    if header_right is not None:
        ax.text(textpos[1], ylim[1] - (top - 1) + 1 + rowadj[1], header_right, ha="right", va="center",
                fontsize=pt * cex, fontweight="bold", zorder=5)
    res["fig"] = fig
    res["ax"] = ax
    return res
