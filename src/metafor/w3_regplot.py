# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of regplot.rma() from the R package 'metafor' 5.3-4 (regplot.rma.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""regplot(): scatter plot of a moderator against the observed outcomes with the model's regression line, CI and PI.

Not ported: passing an object from predict() to ``pred`` (R's ``pred`` can be a list.rma object); only
``pred=True/False`` is supported.  Models of class rma.mv / rma.ls / selmodel are not ported.
"""

import numpy as np

from . import uni_methods
from .w3_common import NotImplementedInPort, apply_transf, cls, finish, ids_of, not_na_of, weights_pct
from .w3_trace import NA, Trace, ax_ticks, coladj, fchar, fmtx, r_order, rng, rseq, setlab


def _psort(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ok = ~(np.isnan(a) | np.isnan(b))
    lo, hi = a.copy(), b.copy()
    lo[ok] = np.minimum(a[ok], b[ok])
    hi[ok] = np.maximum(a[ok], b[ok])
    return lo, hi


def _applyolim(v, olim):
    v = np.array(v, float)
    v[v < olim[0]] = olim[0]
    v[v > olim[1]] = olim[1]
    return v


def _expand(v, n, k):
    """R's .expand1 for the 4-vectors lcol/lty/lwd and length checks."""
    v = list(np.atleast_1d(np.asarray(v, dtype=object)))
    return v * n if len(v) == 1 else v


def _getsub(v, subset):
    if v is None or subset is None:
        return v
    s = np.asarray(subset)
    return v[s]


def _num_str(v):
    return "%.15g" % v


def regplot(x, mod=None, pred=True, ci=True, pi=False, shade=True, xlim=None, ylim=None, predlim=None, olim=None,
            xlab=None, ylab=None, at=None, digits=2, transf=None, atransf=None, targs=None, level=None, pch=None,
            psize=None, plim=(0.5, 3), col=None, bg=None, slab=None, grid=False, refline=None, label=None,
            offset=(1, 1), labsize=1, lcol=None, lwd=None, lty=None, legend=False, xvals=None, grep=False,
            fixed=False, at_lab=None, draw=True, ax=None):
    """R: regplot() / regplot.rma().  Returns a PlotData (slab, ids, xi, yi, pch, psize, col, bg, label, order, pred,
    offset, labsize, trace, fig, ax, usr); ``order`` is 1-based like R's."""
    if cls(x) in ("RmaMh", "RmaPeto"):
        raise ValueError("Class '%s' not available for this method." % cls(x))
    if cls(x) != "RmaUni" or getattr(x, "model", "rma.uni") != "rma.uni":
        raise NotImplementedInPort("regplot() is only ported for rma.uni objects.")
    if x.int_only:
        raise ValueError("Cannot draw plot for intercept-only models.")
    if callable(transf) and callable(atransf):
        raise ValueError("Use either 'transf' or 'atransf' to specify a transformation (not both).")
    if not isinstance(pred, (bool, np.bool_)):
        raise NotImplementedInPort("regplot(pred=<predict() object>) is not ported; use pred=True/False.")
    transf_char, atransf_char = fchar(transf), fchar(atransf)

    pch = 21 if pch is None else pch
    col = "black" if col is None else col
    bg = coladj(-0.35) if bg is None else bg
    if slab is None:
        slab = np.asarray(x.slab)
    else:
        slab = np.asarray(slab)
        if len(slab) != x.k_all:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (len(slab), x.k_all))
        slab = _getsub(slab, x.subset)
    if ylab is None:
        ylab = setlab(x.measure, transf_char, atransf_char, 1, short=False)
    gridcol = coladj(-0.2)
    if isinstance(grid, str):
        gridcol, grid = grid, True
    shadecol = [coladj(-0.15), coladj(-0.05)]
    if isinstance(shade, str) or (isinstance(shade, (list, tuple)) and len(shade) and isinstance(shade[0], str)):
        shade = [shade] * 2 if isinstance(shade, str) else list(shade)
        if len(shade) == 1:
            shade = shade * 2
        shadecol, shade = shade, True
    addpred = bool(pred)
    if refline is None:
        refline = np.nan
    mid = coladj(-0.5)
    if lcol is None:
        lcol = ["black", "black", "black", mid]
    else:
        lcol = _expand(lcol, 4, 4)
        if len(lcol) == 2:
            lcol = [lcol[0], lcol[1], lcol[1], mid]
        if len(lcol) == 3:
            lcol = lcol + [mid]
    if lty is None:
        lty = ["solid", "dashed", "dotted", "solid"]
    else:
        lty = _expand(lty, 4, 4)
        if len(lty) == 2:
            lty = [lty[0], lty[1], lty[1], "solid"]
        if len(lty) == 3:
            lty = lty + ["solid"]
    if lwd is None:
        lwd = [3, 1, 1, 2]
    else:
        lwd = _expand(lwd, 4, 4)
        if len(lwd) == 2:
            lwd = [lwd[0], lwd[1], lwd[1], 2]
        if len(lwd) == 3:
            lwd = lwd + [2]

    from .rma_uni import _level
    level = _level(x.level if level is None else level)
    dig = int(np.atleast_1d(digits)[0])

    # ---- moderator position ------------------------------------------------
    names = list(x.X_names)
    if mod is None:
        if x.p == 2 and x.int_incl:
            mod = 2
        elif x.p == 1:
            mod = 1
        else:
            raise ValueError("Must specify the 'mod' argument for models with multiple predictors.")
    if np.ndim(mod) != 0:
        raise ValueError("Can only specify a single variable via argument 'mod'.")
    if isinstance(mod, str):
        if grep:
            import re
            hits = [i for i, n in enumerate(names) if (mod in n if fixed else re.search(mod, n))]
            if len(hits) != 1:
                raise ValueError("Could not find or uniquely identify the moderator variable specified via the "
                                 "'mod' argument.")
            mod_pos = hits[0]
        else:   # charmatch(): an exact match wins, else a unique partial match
            exact = [i for i, n in enumerate(names) if n == mod]
            part = [i for i, n in enumerate(names) if n.startswith(mod)]
            if len(exact) == 1 or (len(exact) > 1 and False):
                mod_pos = exact[0]
            elif len(exact) == 0 and len(part) == 1:
                mod_pos = part[0]
            else:
                raise ValueError("Could not find or uniquely identify the moderator variable specified via the "
                                 "'mod' argument.")
    else:
        m = int(round(mod))
        if m < 1 or m > x.p:
            raise ValueError("Specified position of 'mod' variable does not exist in the model.")
        mod_pos = m - 1

    yi = np.asarray(x.yi_f, float).ravel()
    vi = np.asarray(x.vi_f, float)
    X = np.asarray(x.X_f, float)
    ids = ids_of(x)

    nn_f = not_na_of(x)
    w = weights_pct(x)
    weights = np.full(int(x.k_f), np.nan)
    weights[nn_f] = w

    k_all = int(x.k_all)

    def expand_chk(v, nm):
        v = _expand(v, k_all, k_all)
        if len(v) != k_all:
            raise ValueError("Length of the '%s' argument (%d) does not correspond to the size of the original "
                             "dataset (%d)." % (nm, len(v), k_all))
        v = np.array(v, dtype=object)
        return _getsub(v, x.subset)

    pch_v = expand_chk(pch, "pch")
    psize_char = False
    if psize is not None:
        if isinstance(psize, str):
            if psize not in ("seinv", "vinv"):
                raise ValueError("'arg' should be one of 'seinv', 'vinv'")
            psize = 1 / np.sqrt(vi) if psize == "seinv" else 1 / vi
            psize_char = True
        else:
            psize = np.array(expand_chk(psize, "psize"), float)
    col_v = expand_chk(col, "col")
    bg_v = expand_chk(bg, "bg")

    if label is not None:
        if isinstance(label, str):
            if label not in ("all", "ciout", "piout"):
                raise ValueError("'arg' should be one of 'all', 'ciout', 'piout'")
            if label == "all":
                label = _getsub(np.ones(k_all, bool), x.subset)
        elif isinstance(label, (bool, np.bool_)) or (np.ndim(label) > 0 and np.asarray(label).dtype == bool):
            lab = np.atleast_1d(np.asarray(label, bool))
            lab = np.repeat(lab, k_all) if len(lab) == 1 else lab
            if len(lab) != k_all:
                raise ValueError("Length of the 'label' argument (%d) does not correspond to the size of the "
                                 "original dataset (%d)." % (len(lab), k_all))
            label = _getsub(lab, x.subset)
        else:
            label = _getsub(np.isin(np.arange(1, k_all + 1), np.round(np.atleast_1d(label))), x.subset)

    has_na = np.isnan(yi) | np.isnan(vi) | np.any(np.isnan(X), axis=1)
    not_na = ~has_na
    if has_na.any():
        yi, vi, X = yi[not_na], vi[not_na], X[not_na]
        slab, ids, weights = slab[not_na], ids[not_na], weights[not_na]
        pch_v, col_v, bg_v = pch_v[not_na], col_v[not_na], bg_v[not_na]
        if psize is not None and not psize_char:
            psize = psize[not_na]
        if label is not None and not isinstance(label, str):
            label = label[not_na]
    k = len(yi)

    xi = X[:, mod_pos]

    # ---- predictions ----------------------------------------------------------
    if xvals is not None:
        xs = np.asarray(xvals, float)
        ln = len(xs)
        predlim = [xs.min(), xs.max()]
    else:
        ln = 1000
        if predlim is None:
            range_xi = xi.max() - xi.min()
            predlim = [xi.min() - 0.04 * range_xi, xi.max() + 0.04 * range_xi]
        elif len(predlim) != 2:
            raise ValueError("Argument 'predlim' must be of length 2.")
        xs = rseq(predlim[0], predlim[1], ln)

    def newmods(rows, vals):
        Xn = np.tile(X.mean(axis=0), (rows, 1))
        Xn[:, mod_pos] = vals
        return Xn[:, 1:] if x.int_incl else Xn

    def has_pi(p):
        return getattr(p, "pi_lb", None) is not None and not np.any(np.isnan(np.asarray(p.pi_lb, float)))

    predres = uni_methods.predict(x, newmods=newmods(ln, xs), level=level)
    pred_v = np.asarray(predres.pred, float)
    ci_lb, ci_ub = np.asarray(predres.ci_lb, float), np.asarray(predres.ci_ub, float)
    if not has_pi(predres):
        pi_lb, pi_ub = ci_lb, ci_ub
        pi = False
    else:
        pi_lb, pi_ub = np.asarray(predres.pi_lb, float), np.asarray(predres.pi_ub, float)

    predres = uni_methods.predict(x, newmods=newmods(k, xi), level=level)
    yi_pred = np.asarray(predres.pred, float)
    yi_ci_lb, yi_ci_ub = np.asarray(predres.ci_lb, float), np.asarray(predres.ci_ub, float)
    if not has_pi(predres):
        yi_pi_lb, yi_pi_ub = yi_ci_lb, yi_ci_ub
        if isinstance(label, str) and label == "piout":
            label = None
    else:
        yi_pi_lb, yi_pi_ub = np.asarray(predres.pi_lb, float), np.asarray(predres.pi_ub, float)

    if callable(transf):
        f = lambda v: apply_transf(transf, v, targs)
        yi, pred_v, ci_lb, ci_ub, pi_lb, pi_ub, yi_pred, yi_ci_lb, yi_ci_ub, yi_pi_lb, yi_pi_ub = (
            f(v) for v in (yi, pred_v, ci_lb, ci_ub, pi_lb, pi_ub, yi_pred, yi_ci_lb, yi_ci_ub, yi_pi_lb, yi_pi_ub))
    ci_lb, ci_ub = _psort(ci_lb, ci_ub)
    pi_lb, pi_ub = _psort(pi_lb, pi_ub)
    yi_ci_lb, yi_ci_ub = _psort(yi_ci_lb, yi_ci_ub)
    yi_pi_lb, yi_pi_ub = _psort(yi_pi_lb, yi_pi_ub)

    if olim is not None:
        if len(olim) != 2:
            raise ValueError("Argument 'olim' must be of length 2.")
        olim = sorted(olim)
        yi, ci_lb, ci_ub, pred_v, pi_lb, pi_ub = (_applyolim(v, olim) for v in (yi, ci_lb, ci_ub, pred_v, pi_lb,
                                                                               pi_ub))

    plim = list(plim)
    if psize is None or psize_char:
        if len(plim) < 2:
            raise ValueError("Argument 'plim' must be of length 2 or 3.")
        wi = psize if psize_char else np.sqrt(weights)
        p0, p1 = plim[0], plim[1]
        n0 = p0 is None or (isinstance(p0, float) and np.isnan(p0))
        n1 = p1 is None or (isinstance(p1, float) and np.isnan(p1))
        psize = None
        if not n0 and not n1:
            rg = np.nanmax(wi) - np.nanmin(wi)
            if rg <= np.finfo(float).eps ** 0.5:
                psize = np.ones(k)
            else:
                psize = (wi - np.nanmin(wi)) / rg
                psize = psize * (p1 - p0) + p0
        if n0 and not n1:
            psize = wi / np.nanmax(wi) * p1
            if len(plim) == 3:
                psize[psize <= plim[2]] = plim[2]
        if not n0 and n1:
            psize = wi / np.nanmin(wi) * p0
            if len(plim) == 3:
                psize[psize >= plim[2]] = plim[2]
        if psize is None or np.all(np.isnan(psize)):
            psize = np.ones(k)

    # ---- plot -----------------------------------------------------------------
    if xlab is None:
        xlab = names[mod_pos]
    if xlab == "":
        xlab = "Moderator"
    if xlim is None:
        xlim = rng(xi)
    elif len(xlim) != 2:
        raise ValueError("Argument 'xlim' must be of length 2.")
    if ylim is None:
        if pi:
            ylim = rng(np.concatenate([yi, pi_lb, pi_ub]))
        elif ci:
            ylim = rng(np.concatenate([yi, ci_lb, ci_ub]))
        else:
            ylim = rng(yi)
    elif len(ylim) != 2:
        raise ValueError("Argument 'ylim' must be of length 2.")
    ylim = [float(ylim[0]), float(ylim[1])]
    if at is not None:
        ylim[0] = min(ylim[0], np.nanmin(at))
        ylim[1] = max(ylim[1], np.nanmax(at))

    tr = Trace()
    tr.plot(np.nan, xlab=xlab, ylab=ylab, xlim=list(xlim), ylim=ylim, yaxt="n")
    usr = tr.usr
    if at is None:
        at = ax_ticks(usr[2], usr[3])
    else:
        at = np.asarray(at, float)
        at = at[at > usr[2]]
        at = at[at < usr[3]]
    if at_lab is None:
        if callable(atransf):
            at_lab = fmtx(apply_transf(atransf, at, targs), dig, drop0ifint=True)
        else:
            at_lab = fmtx(at, dig, drop0ifint=True)
    tr.axis(side=2, at=at, labels=at_lab)

    xx = np.concatenate([xs, xs[::-1]])
    if shade:
        if pi:
            tr.polygon(xx, np.concatenate([pi_lb, pi_ub[::-1]]), border=NA, col=shadecol[1])
        if ci:
            tr.polygon(xx, np.concatenate([ci_lb, ci_ub[::-1]]), border=NA, col=shadecol[0])
    if ci:
        tr.lines(xs, ci_lb, col=lcol[1], lty=lty[1], lwd=lwd[1])
        tr.lines(xs, ci_ub, col=lcol[1], lty=lty[1], lwd=lwd[1])
    if pi:
        tr.lines(xs, pi_lb, col=lcol[2], lty=lty[2], lwd=lwd[2])
        tr.lines(xs, pi_ub, col=lcol[2], lty=lty[2], lwd=lwd[2])
    if grid is True:
        tr.grid(col=gridcol)
    tr.abline(h=np.atleast_1d(np.asarray(refline, float)), col=lcol[3], lty=lty[3], lwd=lwd[3])
    if addpred:
        tr.lines(xs, pred_v, col=lcol[0], lty=lty[0], lwd=lwd[0])
    tr.box()

    order_vec = r_order(psize, decreasing=True)
    tr.points(x=xi[order_vec], y=yi[order_vec], pch=pch_v[order_vec], col=col_v[order_vec], bg=bg_v[order_vec],
              cex=psize[order_vec])

    offset = list(np.atleast_1d(np.asarray(offset, float)))
    if label is not None:
        if isinstance(label, str):
            if label == "ciout":
                label = (yi < yi_ci_lb) | (yi > yi_ci_ub)
            else:
                label = (yi < yi_pi_lb) | (yi > yi_pi_ub)
            label = label & ~((xi < predlim[0]) | (xi > predlim[1]))
        label = np.asarray(label, bool)
        yrange = ylim[1] - ylim[0]
        if len(offset) == 2:
            offset = [offset[0] / 100 * yrange, offset[1] / 100 * yrange, 1.0]
        elif len(offset) == 1:
            offset = [0.0, offset[0] / 100 * yrange, 1.0]
        for i in np.flatnonzero(label):
            if yi[i] > yi_pred[i]:
                tr.text(xi[i], yi[i] + offset[0] + offset[1] * psize[i] ** offset[2], slab[i], cex=labsize)
            else:
                tr.text(xi[i], yi[i] - offset[0] - offset[1] * psize[i] ** offset[2], slab[i], cex=labsize)
    else:
        label = np.zeros(k, bool)

    lopts = dict(x="topright", y=None, inset=0.01, cex=1)
    if isinstance(legend, dict):
        for kk, vv in legend.items():
            hits = [n for n in lopts if n.startswith(kk)]
            if hits:
                lopts[hits[0]] = vv
        legend = True
    elif isinstance(legend, str):
        lopts["x"] = legend
        legend = True
    elif not isinstance(legend, (bool, np.bool_)):
        raise ValueError("Argument 'legend' must either be logical, a string, or a list.")

    if legend:
        lc = lopts["cex"]
        lvl_txt = _num_str(round(100 * (1 - level), dig))
        same = (len(set(pch_v.tolist())) == 1 and len(set(col_v.tolist())) == 1 and len(set(bg_v.tolist())) == 1)

        def build(first):
            pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l, ltxt = [], [], [], [], [], [], []
            if same:
                if first:
                    pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l = [NA], [NA], [NA], ["blank"], [NA], ["transparent"]
                else:
                    pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l = [pch_v[0]], [col_v[0]], [bg_v[0]], ["blank"], [1], \
                                                                ["black"]
                ltxt = ["Studies"]
            if addpred:
                if first:
                    pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l = (pch_l + [NA], col_l + [NA], bg_l + [NA], lty_l + [NA],
                                                                lwd_l + [NA], tcol_l + ["transparent"])
                else:
                    pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l = (pch_l + [NA], col_l + [lcol[0]], bg_l + [NA],
                                                                lty_l + [lty[0]], lwd_l + [lwd[0]], tcol_l + ["black"])
                ltxt = ltxt + ["Regression Line"]
            for flag, idx, txt, sh in ((ci, 1, "% Confidence Interval", 0), (pi, 2, "% Prediction Interval", 1)):
                if flag:
                    if first:
                        pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l = (pch_l + [22], col_l + [lcol[idx]],
                                                                    bg_l + [shadecol[sh]], lty_l + [NA],
                                                                    lwd_l + [1], tcol_l + ["transparent"])
                    else:
                        pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l = (pch_l + [NA], col_l + [lcol[idx]], bg_l + [NA],
                                                                    lty_l + [lty[idx]], lwd_l + [lwd[idx]],
                                                                    tcol_l + ["black"])
                    ltxt = ltxt + [lvl_txt + txt]
            return pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l, ltxt

        for first in (True, False):
            pch_l, col_l, bg_l, lty_l, lwd_l, tcol_l, ltxt = build(first)
            if len(ltxt) >= 1:
                tr.legend(x=lopts["x"], y=lopts["y"], inset=lopts["inset"], bg=coladj(0) if first else NA,
                          pch=pch_l, col=col_l, pt_bg=bg_l, lty=lty_l,
                          lwd=[NA if v is NA else v * lc for v in lwd_l], text_col=tcol_l, pt_cex=1.5 * lc,
                          seg_len=3 * lc, legend=ltxt, box_lty="solid", cex=lc)

    ret = dict(slab=slab, ids=ids, xi=xi, yi=yi, pch=pch_v, psize=psize, col=col_v, bg=bg_v, label=label,
               order=order_vec + 1)
    if len(yi_pred) != 0:
        ret["pred"] = yi_pred
    ret["offset"] = np.array(offset, float)
    ret["labsize"] = labsize
    return finish(tr, ret, draw, ax)
