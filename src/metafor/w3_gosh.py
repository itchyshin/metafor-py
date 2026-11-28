# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of gosh.rma() and plot.gosh.rma() from the R package 'metafor' 5.3-4 (gosh.rma.r,
# plot.gosh.rma.r, misc.func.hidden.profile.r; pinned commit 0031b3e).  gosh() enumerates all subsets exactly and
# refits each one with the port's own rma_uni / rma_mh / rma_peto (using R's closed forms where R does); the plot
# records every graphics primitive in R's order (w3_trace).  Original R code Copyright (C) Wolfgang Viechtbauer;
# same licence (GPL-2.0-or-later).
"""Graphical display of study influence on heterogeneity statistics (GOSH plot)."""

from math import comb

import numpy as np

from .rma_mh_peto import rma_mh, rma_peto
from .rma_uni import rma_uni
from .w3_common import NotImplementedInPort, cls, finish, scalar
from .w3_rfun import rgb_unit
from .w3_trace import Trace, coladj, setlab

_RES_COLS = ("k", "QE", "I2", "H2", "tau2", "tau")


class Gosh(dict):
    """R's 'gosh.rma' list: res (dict of columns k, QE, I2, H2, tau2, tau, estimate), incl (boolean matrix, one
    row per subset), fit, k, int.only, method, measure, digits."""

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            try:
                return self[name.replace("_", ".")]
            except KeyError:
                raise AttributeError(name) from None


def _fit_subset(x, mask, model, kind, fast):
    """One subset: the R list(beta, k, QE, I2, H2, tau2, coef.na) or None for a failed fit."""
    if kind == "uni" and fast and model >= 1:
        yi = np.asarray(x.yi, float)[mask]
        vi = np.asarray(x.vi, float)[mask]
        k = len(yi)
        wi = 1 / vi
        sumwi = wi.sum()
        est = (wi * yi).sum() / sumwi
        Q, I2, H2, tau2 = 0.0, 0.0, 1.0, 0.0
        if k > 1:
            Q = (wi * (yi - est) ** 2).sum()
            I2 = max(0.0, 100 * (Q - (k - 1)) / Q)
            H2 = Q / (k - 1)
            if model == 2:
                tau2 = max(0.0, (Q - (k - 1)) / (sumwi - (wi ** 2).sum() / sumwi))
                wi = 1 / (vi + tau2)
                est = (wi * yi).sum() / wi.sum()
        return dict(beta=np.array([est]), k=k, QE=Q, I2=I2, H2=H2, tau2=tau2)
    try:
        if kind == "uni":
            tau2_fix = bool(getattr(x, "tau2_fix", False))
            res = rma_uni(np.asarray(x.yi, float), np.asarray(x.vi, float), weights=getattr(x, "weights", None),
                          mods=np.asarray(x.X, float), intercept=False, method=x.method, weighted=x.weighted,
                          test=x.test, level=x.level, control=x.control,
                          tau2=scalar(x.tau2) if tau2_fix else None, subset=mask, skipr2=True)
        else:
            od = x.outdat_f
            nn = np.asarray(x.not_na, bool)
            cnt = {k_: np.asarray(od[k_], float)[nn] for k_ in ("ai", "bi", "ci", "di")}
            if kind == "mh":
                res = rma_mh(measure=x.measure, add=x.add, to=x.to, drop00=x.drop00, correct=x.correct,
                             level=x.level, subset=mask, **cnt)
            else:
                res = rma_peto(add=x.add, to=x.to, drop00=x.drop00, level=x.level, subset=mask, **cnt)
    except Exception:
        return None
    coef_na = np.atleast_1d(getattr(res, "coef_na", False))
    if np.any(coef_na):
        return None
    return dict(beta=np.ravel(np.asarray(res.beta, float)), k=int(res.k), QE=scalar(res.QE), I2=scalar(res.I2),
                H2=scalar(res.H2), tau2=scalar(res.tau2))


def gosh(x, subsets=None, fast=True):
    """R: gosh() for rma.uni, rma.mh and rma.peto objects: all 2^k - (subsets smaller than p) fits.

    Only the exact enumeration is ported (R draws random subsets when there are more than 10^6; those depend on
    R's RNG).  ``fast=True`` uses the closed forms R uses for weighted intercept-only FE and DL models;
    ``fast=False`` refits every subset with rma_uni (an independent check of the closed forms).  rma.mh / rma.peto
    fits need ``x.outdat_f`` (see PROVENANCE-W3-A.md)."""
    c = cls(x)
    kind = {"RmaUni": "uni", "RmaMh": "mh", "RmaPeto": "peto"}.get(c)
    if kind is None or getattr(x, "model", "rma.uni") not in ("rma.uni", "rma.mh", "rma.peto"):
        raise ValueError("Class '%s' not available for this method." % c)
    if getattr(x, "yi", None) is None or getattr(x, "vi", None) is None:
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    k, p = int(x.k), int(x.p)
    if k == 1:
        raise ValueError("Stopped because k = 1.")
    n_tot = sum(comb(k, j) for j in range(p, k + 1))
    if subsets is not None:
        subsets = int(round(subsets))
        if subsets <= 1:
            raise ValueError("Argument 'subsets' must be >= 2.")
        exact = n_tot <= subsets
    else:
        exact = n_tot <= 10 ** 6
    if not exact:
        raise NotImplementedInPort("gosh() with random subsets (more than 10^6 subsets, or 'subsets' smaller than "
                                   "the number of possible subsets) depends on R's RNG and is not ported.")
    rr = np.arange(2 ** k)
    incl = ((rr[:, None] >> np.arange(k)[None, :]) & 1).astype(bool)      # expand.grid: 1st column varies fastest
    incl = incl[incl.sum(axis=1) >= p]
    model = 0
    no_w = getattr(x, "weights", None) is None
    if kind == "uni":
        if x.method in ("FE", "EE", "CE") and x.weighted and no_w and x.int_only:
            model = 1
        if x.method == "DL" and x.weighted and no_w and x.int_only:
            model = 2
    fits = [_fit_subset(x, incl[i], model, kind, fast) for i in range(len(incl))]
    if all(f is None for f in fits):
        raise ValueError("All model fits failed.")
    ncoef = len(next(f for f in fits if f is not None)["beta"])
    nrow = len(fits)
    het = np.full((nrow, 5), np.nan)
    beta = np.full((nrow, ncoef), np.nan)
    for i, f in enumerate(fits):
        if f is None:
            continue
        het[i] = [f["k"], f["QE"], f["I2"], f["H2"], f["tau2"]]
        beta[i] = f["beta"]
    het[:, 0] = incl.sum(axis=1)
    tau = np.sqrt(het[:, 4])
    order = np.argsort(het[:, 0], kind="stable")
    cols = {"k": het[:, 0], "QE": het[:, 1], "I2": het[:, 2], "H2": het[:, 3], "tau2": het[:, 4], "tau": tau}
    if x.int_only:
        names = ["estimate"]
    else:
        names = list(getattr(x, "colnames", None) or ["X%d" % (j + 1) for j in range(ncoef)])
    for j, nm in enumerate(names):
        cols[nm] = beta[:, j]
    res = {nm: v[order] for nm, v in cols.items()}
    incl = incl[order]
    fit = np.all(np.column_stack(list(res.values())) == np.column_stack(list(res.values())), axis=1)  # no NA
    out = Gosh()
    out["res"] = res
    out["incl"] = incl
    out["fit"] = fit
    out["k"] = k
    out["int.only"] = bool(x.int_only)
    out["method"] = x.method
    out["measure"] = x.measure
    out["digits"] = getattr(x, "digits", None)
    return out


_HET_LABEL = {"QE": "expression(Q)", "I2": "expression(I^2)", "H2": "expression(H^2)",
              "tau2": "expression(tau^2)", "tau": "expression(tau)"}


def plot_gosh(x, het="I2", pch=16, cex=None, out=None, col=None, alpha=None, border=None, xlim=None, ylim=None,
              xhist=True, yhist=True, hh=0.3, breaks=None, adjust=None, lwd=None, labels=None, draw=True, ax=None,
              **ddd):
    """R: plot.gosh.rma() for intercept-only models (the scatterplot with marginal histograms and densities).
    The pairs() display of models with moderators is not ported.

    Returns the value of R's final layout(matrix(1)) (1) as ``res["value"]``, plus ``trace``."""
    if het not in ("QE", "I2", "I^2", "H2", "H^2", "tau2", "tau^2", "tau"):
        raise ValueError("'arg' should be one of 'QE', 'I2', 'I^2', 'H2', 'H^2', 'tau2', 'tau^2', 'tau'")
    het = het.replace("^", "")
    if het in ("tau2", "tau") and x["method"] in ("FE", "EE", "CE"):
        raise ValueError("Cannot plot 'tau2' for equal/fixed-effects models.")
    if ddd.get("trim") is not None:
        raise NotImplementedInPort("plot.gosh(trim=) is not ported.")
    ddd.pop("trim", None)
    if ddd:
        raise TypeError("Unknown argument(s): " + ", ".join(ddd))
    if not x["int.only"]:
        raise NotImplementedInPort("plot.gosh() for models with moderators (pairs() display) is not ported.")
    res = x["res"]
    incl = np.asarray(x["incl"], bool)
    nres = len(res["k"])
    alpha = nres ** (-0.2) if alpha is None else alpha
    alpha = list(np.atleast_1d(alpha))
    if len(alpha) == 1:
        alpha = [alpha[0], 0.5, 0.9]
    if len(alpha) == 2:
        alpha = [alpha[0], alpha[1], 0.9]
    missout = out is None
    if missout:
        from .w3_rfun import col2rgb
        r, g, b = (v / 255 for v in col2rgb("black" if col is None else col))
        col_pnts = rgb_unit(r, g, b, alpha[0])
        col_hist = rgb_unit(r, g, b, alpha[1])
        col_line = rgb_unit(r, g, b, alpha[2])
    else:
        if np.ndim(out) != 0 and len(out) != 1:
            raise ValueError("Argument 'out' should only specify a single study.")
        out = int(round(float(np.ravel(out)[0])))
        if out > x["k"] or out < 1:
            raise ValueError("Non-existing study chosen as potential outlier.")
        if col is None:
            col = ["red", "blue"]
        if len(col) != 2:
            raise ValueError("Argument 'col' should specify two colors when argument 'out' is used.")
        from .w3_rfun import col2rgb
        co = [v / 255 for v in col2rgb(col[0])]
        ci_ = [v / 255 for v in col2rgb(col[1])]
        col_pnts_o, col_pnts_i = rgb_unit(*co, alpha[0]), rgb_unit(*ci_, alpha[0])
        col_pnts = np.where(incl[:, out - 1], col_pnts_o, col_pnts_i).astype(object)
        col_hist_o, col_hist_i = rgb_unit(*co, alpha[1]), rgb_unit(*ci_, alpha[1])
        col_line_o, col_line_i = rgb_unit(*co, alpha[2]), rgb_unit(*ci_, alpha[2])
    border = coladj(-0.1) if border is None else border
    border = [border, border] if isinstance(border, str) else list(border)
    hh = [hh, hh] if np.ndim(hh) == 0 else list(hh)
    if any(v < 0 for v in hh) or any(v > 1 for v in hh):
        raise ValueError("Invalid value(s) specified for 'hh' argument.")
    breaks = "Sturges" if breaks is None else breaks
    breaks = [breaks, breaks] if (isinstance(breaks, str) or np.ndim(breaks) == 0) else list(breaks)
    adjust = 1 if adjust is None else adjust
    adjust = [adjust, adjust] if np.ndim(adjust) == 0 else list(adjust)
    lwd = 2 if lwd is None else lwd
    lwd = [lwd, lwd] if np.ndim(lwd) == 0 else list(lwd)
    if labels is None:
        labels = [setlab(x["measure"], "FALSE", "FALSE", 2), _HET_LABEL[het]]
    est = np.asarray(res["estimate"], float)
    hv = np.asarray(res[het], float)
    cex_ = 0.5 if cex is None else cex

    tr = Trace()
    if xhist and yhist:
        tr.layout(mat=np.array([[1, 2], [3, 4]]).ravel(order="F"), widths=[1 - hh[1], hh[1]], heights=[hh[0], 1 - hh[0]])
    if xhist and not yhist:
        tr.layout(mat=np.array([1, 2]), heights=[hh[0], 1 - hh[0]])
    if not xhist and yhist:
        tr.layout(mat=np.array([1, 2]), widths=[1 - hh[1], hh[1]])
    hx = tr.hist(est, breaks=breaks[0], plot=False)
    hy = tr.hist(hv, breaks=breaks[1], plot=False)
    if missout:
        if xlim is None:
            xlim = [float(hx["breaks"].min()), float(hx["breaks"].max())]
        if ylim is None:
            ylim = [float(hy["breaks"].min()), float(hy["breaks"].max())]
        if xhist:
            d = tr.density(est, adjust=adjust[0], na_rm=True)
            brks = hx["breaks"]
            tr.plot(x=None, xlim=list(xlim), ylim=[0, max(hx["density"].max(), d["y"].max())], xlab="", ylab="",
                    xaxt="n", yaxt="n", bty="n")
            tr.rect(brks[:-1], 0, brks[1:], hx["density"], col=col_hist, border=border[0])
            if lwd[0] > 0:
                tr.lines(d["x"], d["y"], lwd=lwd[0], col=col_line)
    else:
        isout = incl[:, out - 1]
        hx_o = tr.hist(est[isout], breaks=hx["breaks"], plot=False)
        hx_i = tr.hist(est[~isout], breaks=hx["breaks"], plot=False)
        hy_o = tr.hist(hv[isout], breaks=hy["breaks"], plot=False)
        hy_i = tr.hist(hv[~isout], breaks=hy["breaks"], plot=False)
        if xlim is None:
            xlim = [float(min(hx_o["breaks"].min(), hx_i["breaks"].min())),
                    float(max(hx_o["breaks"].max(), hx_i["breaks"].max()))]
        if ylim is None:
            ylim = [float(min(hy_o["breaks"].min(), hy_i["breaks"].min())),
                    float(max(hy_o["breaks"].max(), hy_i["breaks"].max()))]
        if xhist:
            d_o = tr.density(est[isout], adjust=adjust[0], na_rm=True)
            d_i = tr.density(est[~isout], adjust=adjust[0], na_rm=True)
            tr.plot(x=None, xlim=list(xlim),
                    ylim=[0, max(hx_o["density"].max(), hx_i["density"].max(), d_o["y"].max(), d_i["y"].max())],
                    xlab="", ylab="", xaxt="n", yaxt="n", bty="n")
            tr.rect(hx_i["breaks"][:-1], 0, hx_i["breaks"][1:], hx_i["density"], col=col_hist_i, border=border[0])
            tr.rect(hx_o["breaks"][:-1], 0, hx_o["breaks"][1:], hx_o["density"], col=col_hist_o, border=border[0])
            if lwd[0] > 0:
                tr.lines(d_i["x"], d_i["y"], lwd=lwd[0], col=col_line_i)
                tr.lines(d_o["x"], d_o["y"], lwd=lwd[0], col=col_line_o)
    tr.plot(est, hv, xlim=list(xlim), ylim=list(ylim), pch=pch, cex=cex_, col=col_pnts, bty="l", xlab=labels[0],
            ylab=labels[1])
    if missout:
        if yhist:
            d = tr.density(hv, adjust=adjust[1], na_rm=True)
            brks = hy["breaks"]
            tr.plot(x=None, xlim=[0, max(hy["density"].max(), d["y"].max())], ylim=list(ylim), xlab="", ylab="",
                    xaxt="n", yaxt="n", bty="n")
            tr.rect(0, brks[:-1], hy["density"], brks[1:], col=col_hist, border=border[1])
            if lwd[1] > 0:
                tr.lines(d["y"], d["x"], lwd=lwd[1], col=col_line)
    else:
        if yhist:
            d_o = tr.density(hv[isout], adjust=adjust[1], na_rm=True)
            d_i = tr.density(hv[~isout], adjust=adjust[1], na_rm=True)
            tr.plot(x=None, xlim=[0, max(hy_o["density"].max(), hy_i["density"].max(), d_o["y"].max(),
                                         d_i["y"].max())], ylim=list(ylim), xlab="", ylab="", xaxt="n", yaxt="n",
                    bty="n")
            tr.rect(0, hy_i["breaks"][:-1], hy_i["density"], hy_i["breaks"][1:], col=col_hist_i, border=border[1])
            tr.rect(0, hy_o["breaks"][:-1], hy_o["density"], hy_o["breaks"][1:], col=col_hist_o, border=border[1])
            if lwd[1] > 0:
                tr.lines(d_i["y"], d_i["x"], lwd=lwd[1], col=col_line_i)
                tr.lines(d_o["y"], d_o["x"], lwd=lwd[1], col=col_line_o)
    if xhist or yhist:
        tr.layout(mat=1)
    tr.groups = []   # the renderer reads the layout() records of this trace
    return finish(tr, {"value": 1}, draw, ax)
