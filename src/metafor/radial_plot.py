# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of radial.rma() from the R package 'metafor' 5.3-4 (radial.rma.r; pinned commit
# 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""radial(): radial (Galbraith) plot; the primitives are recorded in ``result.trace`` and drawn on matplotlib."""

import numpy as np
from scipy import stats

from .rma_uni import _level
from .plot_common import (NotImplementedInPort, chkclass, cls, finish, ids_of, not_na_of, not_na_yivi_of, scalar, slab_of,
                        apply_transf)
from .plot_trace import NA, Trace, coladj, fmtx, rseq
from ._print import r_formals, warn_graphics_args

_PAR_MAR = np.array([5.1, 4.1, 4.1, 2.1])   # par("mar") of the default device


@r_formals("x center xlim zlim xlab zlab atz aty steps level digits transf targs pch col bg back arc_res cex cex_lab cex_axis")
def radial(x, center=False, xlim=None, zlim=None, xlab=None, zlab=None, atz=None, aty=None, steps=7, level=None,
           digits=2, transf=None, targs=None, pch=21, col=None, bg=None, back=None, arc_res=100, cex=None,
           cex_lab=None, cex_axis=None, draw=True, ax=None, _trace=None, par_cex=1.0, **ddd):
    """R: radial() / radial.rma().  Returns a PlotData (x, y, ids, slab, trace, fig, ax, usr)."""
    warn_graphics_args(ddd)
    chkclass(x, must="rma", notav=("robust.rma", "rma.mv", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    if getattr(x, "yi", None) is None or getattr(x, "vi", None) is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    if getattr(x, "model", "rma.uni") not in ("rma.uni",) and cls(x) == "RmaUni":
        raise NotImplementedInPort("radial() is only implemented for rma.uni / rma.mh / rma.peto objects.")
    if back is None:
        back = coladj(-0.1)
    if col is None:
        col = "black"
    if bg is None:
        bg = coladj(-0.35)

    tr = Trace() if _trace is None else _trace
    tr.dots, tr.dots_skip = dict(ddd), ("polygon",)      # R: '...' reaches every drawing call but the polygon
    if bool(x.int_only):
        yi = np.asarray(x.yi, float)
        yi_c = yi
        vi = np.asarray(x.vi, float)
        beta = scalar(x.beta)
        ci_lb = scalar(x.ci_lb)
        ci_ub = scalar(x.ci_ub)
        t2 = np.atleast_1d(np.asarray(x.tau2, float))
        with np.errstate(divide="ignore"):
            tau2 = float(1 / np.mean(1 / t2))   # 1/mean(1/0) = 0
        if aty is None:
            atyis = np.array([yi.min(), yi.max()])
            aty_c = None
        else:
            atyis = np.array([np.min(aty), np.max(aty)], float)
            aty_c = np.asarray(aty, float)
    else:
        raise ValueError("Radial plots only available for models without moderators.")

    if center:
        yi = yi - beta
        b0 = beta
        beta = 0.0
        ci_lb = ci_lb - b0
        ci_ub = ci_ub - b0
        atyis = atyis - b0
        if aty is not None:
            aty = np.asarray(aty, float) - b0

    level = _level(x.level if level is None else level)
    zcrit = float(stats.norm.isf(level / 2))

    zi = yi / np.sqrt(vi + tau2)
    xi = 1 / np.sqrt(vi + tau2)
    if np.any(np.isinf(np.concatenate([xi, zi]))):
        raise ValueError("Setting 'xlim' and 'zlim' automatically not possible (must set axis limits manually).")

    xlims = [0.0, 1.30 * xi.max()] if xlim is None else sorted(float(v) for v in np.ravel(xlim))
    if len(xlims) != 2:
        raise ValueError("invalid 'xlim' value")
    ci_xpos = xlims[1] + 0.12 * (xlims[1] - xlims[0])
    ya_xpos = xlims[1] + 0.14 * (xlims[1] - xlims[0])
    xaxismax = xlims[1]

    if zlim is None:
        # numpy's min/max keep a missing value, as R's min() and max() do (the built-ins would drop it)
        zlims = [float(np.min([-5, 1.10 * zi.min(), 1.10 * ci_lb * ci_xpos, 1.10 * atyis.min() * ya_xpos,
                               1.10 * yi.min() * ya_xpos, -1.10 * zcrit + xaxismax * beta])),
                 float(np.max([5, 1.10 * zi.max(), 1.10 * ci_ub * ci_xpos, 1.10 * atyis.max() * ya_xpos,
                               1.10 * yi.max() * ya_xpos, 1.10 * zcrit + xaxismax * beta]))]
    else:
        zlims = sorted(float(v) for v in np.ravel(zlim))
        if len(zlims) != 2:
            raise ValueError("invalid 'ylim' value")        # R: plot() -> plot.window()

    par_mar_adj = _PAR_MAR + np.array([0, 4, 0, 6])
    par_mar_adj[par_mar_adj < 1] = 1

    meth_fe = x.method in ("FE", "EE", "CE")
    if xlab is None:
        xlab = "expression(x[i] == 1/sqrt(v[i]), ...)" if meth_fe else "expression(x[i] == 1/sqrt(v[i] + tau^2), ...)"

    # R: cex <- par("cex") * cex (only when given; 1 otherwise); the z-axis label is drawn with par("cex") * cex.lab
    cex = 1.0 if cex is None else par_cex * float(cex)
    cex_lab = 1.0 if cex_lab is None else par_cex * float(cex_lab)
    cex_axis = 1.0 if cex_axis is None else par_cex * float(cex_axis)

    tr.plot(np.nan, np.nan, ylim=zlims, xlim=xlims, bty="n", xaxt="n", yaxt="n", xlab=xlab, ylab="",
            xaxs="i", yaxs="i", cex_lab=cex_lab)

    tr.polygon([0, xaxismax, xaxismax, 0], [zcrit, zcrit + xaxismax * beta, -zcrit + xaxismax * beta, -zcrit],
               border=NA, col=back)
    tr.segments(0.0, 0.0, xaxismax, xaxismax * beta, lty="solid")
    tr.segments(0.0, -zcrit, xaxismax, -zcrit + xaxismax * beta, lty="dotted")
    tr.segments(0.0, zcrit, xaxismax, zcrit + xaxismax * beta, lty="dotted")

    tr.axis(side=1, cex_axis=cex_axis)

    if atz is None:
        tr.axis(side=2, at=rseq(-4, 4, 9), labels=NA, las=1, tcl=-0.25, cex_axis=cex_axis)
        tr.axis(side=2, at=rseq(-2, 2, 3), las=1, cex_axis=cex_axis)
    else:
        tr.axis(side=2, at=np.asarray(atz, float), labels=np.asarray(atz, float), las=1, cex_axis=cex_axis)

    if zlab is None:
        if center:
            if meth_fe:
                tr.mtext("expression(z[i] == frac(y[i] - hat(theta), sqrt(v[i])))", side=2,
                         line=par_mar_adj[1] - 1, at=0, adj=0, las=1, cex=par_cex * cex_lab)
            else:
                tr.mtext("expression(z[i] == frac(y[i] - hat(mu), sqrt(v[i] + tau^2)))", side=2,
                         line=par_mar_adj[1] - 1, adj=0, at=0, las=1, cex=par_cex * cex_lab)
        else:
            if meth_fe:
                tr.mtext("expression(z[i] == frac(y[i], sqrt(v[i])))", side=2, line=par_mar_adj[1] - 2, at=0,
                         adj=0, las=1, cex=par_cex * cex_lab)
            else:
                tr.mtext("expression(z[i] == frac(y[i], sqrt(v[i] + tau^2)))", side=2, line=par_mar_adj[1] - 1,
                         at=0, adj=0, las=1, cex=par_cex * cex_lab)
    else:
        tr.mtext(zlab, side=2, line=par_mar_adj[1] - 4, at=0, cex=par_cex * cex_lab)

    # y-axis arc and CI arc on the right (par(xpd=TRUE) in R)
    tr.xpd = True
    usr = tr.usr
    asp_rat = (usr[3] - usr[2]) / (usr[1] - usr[0])
    arc = [arc_res, arc_res / 4] if np.ndim(arc_res) == 0 else list(arc_res)
    n_arc0, n_arc1 = int(np.ceil(arc[0])), int(np.ceil(arc[1]))   # R: seq(length.out=) rounds a fraction up

    def arc_xz(at, length):
        xs = np.sqrt(length ** 2 / (1 + (at / asp_rat) ** 2))
        return xs, xs * at

    if aty is None:
        atyis_ = rseq(yi.min(), yi.max(), n_arc0)
    else:
        atyis_ = rseq(np.min(aty), np.max(aty), n_arc0)
    xis, zis = arc_xz(atyis_, ya_xpos)
    valid = (zis > zlims[0]) & (zis < zlims[1])
    tr.lines(xis[valid], zis[valid])

    atyis_ = rseq(yi.min(), yi.max(), steps) if aty is None else np.asarray(aty, float)
    len_l = ya_xpos
    len_u = ya_xpos + 0.015 * (xlims[1] - xlims[0])
    xis_l, zis_l = arc_xz(atyis_, len_l)
    xis_u, zis_u = arc_xz(atyis_, len_u)
    valid = (zis_l > zlims[0]) & (zis_u > zlims[0]) & (zis_l < zlims[1]) & (zis_u < zlims[1])
    if valid.any():
        tr.segments(xis_l[valid], zis_l[valid], xis_u[valid], (xis_u * atyis_)[valid])

    if aty is None:
        atyis_ = rseq(yi.min(), yi.max(), steps)
        atyis_lab = rseq(yi_c.min(), yi_c.max(), steps)
    else:
        atyis_ = np.asarray(aty, float)
        atyis_lab = aty_c
    xis, zis = arc_xz(atyis_, ya_xpos + 0.02 * (xlims[1] - xlims[0]))
    if callable(transf):
        atyis_lab = apply_transf(transf, atyis_lab, targs)
    valid = (zis > zlims[0]) & (zis < zlims[1])
    if valid.any():
        tr.text(xis[valid], zis[valid], fmtx(atyis_lab[valid], digits), pos=4, cex=cex_axis * 0.85, offset=0.25)

    atyis_ = rseq(ci_lb, ci_ub, n_arc1)
    xis, zis = arc_xz(atyis_, ci_xpos)
    valid = (zis > zlims[0]) & (zis < zlims[1])
    if valid.any():
        tr.lines(xis[valid], zis[valid])

    atyis_ = np.array([ci_lb, beta, ci_ub])
    len_l = ci_xpos - 0.007 * (xlims[1] - xlims[0])
    len_u = ci_xpos + 0.007 * (xlims[1] - xlims[0])
    xis_l, zis_l = arc_xz(atyis_, len_l)
    xis_u, zis_u = arc_xz(atyis_, len_u)
    valid = (zis_l > zlims[0]) & (zis_u > zlims[0]) & (zis_l < zlims[1]) & (zis_u < zlims[1])
    if valid.any():
        tr.segments(xis_l[valid], zis_l[valid], xis_u[valid], (xis_u * atyis_)[valid])

    tr.xpd = False
    tr.points(x=xi, y=zi, pch=pch, cex=cex, col=col, bg=bg)

    sel = not_na_yivi_of(x) if getattr(x, "not_na_yivi", None) is not None else not_na_of(x)
    ret = dict(x=xi, y=zi, ids=ids_of(x)[sel], slab=slab_of(x)[sel])
    tr.dots, tr.dots_skip = None, ()
    return finish(tr, ret, draw, ax)
