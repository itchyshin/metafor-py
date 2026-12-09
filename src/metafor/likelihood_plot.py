# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of llplot() from the R package 'metafor' 5.3-4 (llplot.r, plus .dnchgi() and .trapezoid()
# of misc.func.hidden*.r; pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer;
# same licence (GPL-2.0-or-later).
"""llplot(): plot of the study-level likelihoods (measure "GEN" or "OR").

The "OR" likelihood is R's ``BiasedUrn::dFNCHypergeo(precision=1e-10)`` (Fisher's non-central hypergeometric
distribution); see :func:`dfnchypergeo` and PROVENANCE-plots-radial-labbe.md for how closely it reproduces BiasedUrn
(about 2e-10 relative at worst on the BCG data: BiasedUrn's own floating-point noise).
"""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import stats

from .escalc import escalc
from .rma_uni import _level
from .plot_common import finish
from .plot_trace import Trace, coladj, r_rank, rseq


def dfnchypergeo(x, m1, m2, n, odds, precision=1e-10):
    """Probability mass of Fisher's non-central hypergeometric distribution at x (R: BiasedUrn::dFNCHypergeo).

    P(X=x) = C(m1,x) C(m2,n-x) odds^x / sum_y C(m1,y) C(m2,n-y) odds^y, y from max(0,n-m2) to min(n,m1).

    The terms are built by the recurrence f(y+1)/f(y) = (m1-y)(n-y) odds / ((y+1)(m2-n+y+1)) in log space, so
    the result is accurate to about 1e-13 (relative) and the normalising sum is complete (``precision`` is
    accepted for signature parity and ignored: it is the limit precision -> 0 of BiasedUrn's truncated sum).
    BiasedUrn itself evaluates log-factorials of magnitude ~1e6 (Stirling), so its own values carry
    cancellation noise of about 1e-10 relative when m1 or m2 is large (e.g. BCG trial 8: 88 000 per arm); that
    noise cannot be reproduced without BiasedUrn's exact floating-point operation sequence (PROVENANCE-plots-radial-labbe.md).
    """
    x, m1, m2, n = int(round(x)), int(round(m1)), int(round(m2)), int(round(n))
    xmin, xmax = max(0, n - m2), min(n, m1)
    if x < xmin or x > xmax:
        return 0.0
    if xmin == xmax:
        return 1.0
    ys = np.arange(xmin, xmax)
    r = (np.log((m1 - ys) * 1.0) + np.log((n - ys) * 1.0) - np.log((ys + 1) * 1.0)
         - np.log((m2 - n + ys + 1) * 1.0) + math.log(odds))
    lf = np.concatenate([[0.0], np.cumsum(r)])
    w = np.exp(lf - lf.max())
    return float(w[x - xmin] / w.sum())


def _dnchgi(logor, ai, bi, ci, di, prec=1e-10):
    """R: .dnchgi(logOR, ai, bi, ci, di, random=FALSE, dnchgcalc='dFNCHypergeo', dnchgprec=prec)."""
    pw = 12
    logor = min(max(logor, math.log(10.0 ** -pw)), math.log(10.0 ** pw))
    return dfnchypergeo(ai, ai + bi, ci + di, ai + ci, math.exp(logor), prec)


def llplot(measure=None, yi=None, vi=None, sei=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None,
           data=None, subset=None, drop00=True, xvals=1000, xlim=None, ylim=None, xlab=None, ylab=None, scale=True,
           lty=None, lwd=None, col=None, level=99.99, refline=0, onlyo1=False, addyi=True, addvi=True, draw=True,
           ax=None):
    """R: llplot().  Returns a PlotData with ``lls`` (the k x xvals likelihood matrix R returns), trace, fig, ax, usr."""
    if measure is None:
        raise ValueError("Must specify an effect size or outcome measure via the 'measure' argument.")
    if measure not in ("GEN", "OR"):
        raise ValueError('Currently only measure="GEN" or measure="OR" can be specified.')
    if xlab is None:
        xlab = "Observed Outcome" if measure == "GEN" else "Log Odds Ratio"
    if ylab is None:
        ylab = "Scaled Likelihood" if scale else "Likelihood"
    level = _level(level)

    def getx(v):
        if isinstance(v, str):
            if data is None:
                raise ValueError("Argument '%s' refers to a column but 'data' is not specified." % v)
            v = data[v]
        return None if v is None else np.atleast_1d(np.asarray(v, float))

    def getsub(v, sub):
        if v is None or sub is None:
            return v
        return np.asarray(v)[np.asarray(sub)]

    id0 = id00 = None
    if measure == "GEN":
        yi, vi, sei = getx(yi), getx(vi), getx(sei)
        if vi is None:
            if sei is None:
                raise ValueError("Must specify the 'vi' or 'sei' argument.")
            vi = sei ** 2
        if yi is None or vi is None:
            raise ValueError("Cannot construct plot. Check that all of the required information is specified\n"
                             "  via the appropriate arguments (i.e., yi, vi).")
        if len(yi) != len(vi):
            raise ValueError("Supplied data vectors are not all of the same length.")
        k = len(yi)
        if subset is not None:
            yi, vi = getsub(yi, subset), getsub(vi, subset)
    else:
        ai, bi, ci, di, n1i, n2i = (getx(v) for v in (ai, bi, ci, di, n1i, n2i))
        lens = {len(v) for v in (ai, bi, ci, di, n1i, n2i) if v is not None}
        if len(lens) > 1:
            raise ValueError("Supplied data vectors are not all of the same length.")
        if n1i is not None and ai is not None and bi is not None and np.any(n1i != ai + bi):
            raise ValueError("One or more 'n1i' values are not equal to 'ai + bi'.")
        if n2i is not None and ci is not None and di is not None and np.any(n2i != ci + di):
            raise ValueError("One or more 'n2i' values are not equal to 'ci + di'.")
        if bi is None and n1i is not None:
            bi = n1i - ai
        if di is None and n2i is not None:
            di = n2i - ci
        if ai is None or bi is None or ci is None or di is None:
            raise ValueError("Cannot construct plot. Check that all of the required information is specified\n"
                             "  via the appropriate arguments (i.e., ai, bi, ci, di or ai, n1i, ci, n2i).")
        n1i, n2i = ai + bi, ci + di
        if np.any(ai > n1i) or np.any(ci > n2i):
            raise ValueError("One or more event counts are larger than the corresponding group sizes.")
        if np.any(np.concatenate([ai, bi, ci, di]) < 0):
            raise ValueError("One or more counts are negative.")
        if np.any(n1i < 0) or np.any(n2i < 0):
            raise ValueError("One or more group sizes are negative.")
        k = len(ai)
        id0 = (ai == 0) | (bi == 0) | (ci == 0) | (di == 0)
        id00 = ((ai == 0) & (ci == 0)) | ((bi == 0) & (di == 0))
        if drop00:
            ai, bi, ci, di = ai.copy(), bi.copy(), ci.copy(), di.copy()
            for v in (ai, bi, ci, di):
                v[id00] = np.nan
        if subset is not None:
            ai, bi, ci, di = (getsub(v, subset) for v in (ai, bi, ci, di))
        dat = escalc("OR", ai=ai, bi=bi, ci=ci, di=di, drop00=drop00, onlyo1=onlyo1, addyi=addyi, addvi=addvi,
                     cutoff=np.nan)
        yi, vi = np.array(dat.yi, float), np.array(dat.vi, float)

    ids = np.arange(1, k + 1)
    lty = None if lty is None else np.array(np.broadcast_to(np.asarray(lty, dtype=object), (k,)) if np.ndim(lty) == 0
                                            else lty, dtype=object)
    lwd = None if lwd is None else np.array(np.broadcast_to(np.asarray(lwd, float), (k,)) if np.ndim(lwd) == 0
                                            else lwd, float)
    col = None if col is None else np.array(np.broadcast_to(np.asarray(col, dtype=object), (k,)) if np.ndim(col) == 0
                                            else col, dtype=object)
    for nm, v in (("lty", lty), ("lwd", lwd), ("col", col)):
        if v is not None and len(v) != k:
            raise ValueError("Length of the '%s' argument (%d) does not match the length of the data (%d)."
                             % (nm, len(v), k))
    if subset is not None:
        ids = getsub(ids, subset)
        lty, lwd, col = (None if v is None else getsub(v, subset) for v in (lty, lwd, col))
        if id0 is not None:
            id0, id00 = getsub(id0, subset), getsub(id00, subset)
    k = len(yi)

    has_na = (np.isnan(yi) | np.isnan(vi)) if measure == "GEN" else (np.isnan(ai) | np.isnan(bi) | np.isnan(ci)
                                                                     | np.isnan(di))
    not_na = ~has_na
    if has_na.any():
        yi, vi = yi[not_na], vi[not_na]
        if measure == "OR":
            ai, bi, ci, di, id0, id00 = (v[not_na] for v in (ai, bi, ci, di, id0, id00))
        k = len(yi)
        ids = ids[not_na]
        lty, lwd, col = (None if v is None else v[not_na] for v in (lty, lwd, col))
        warnings.warn("%d %s with NAs omitted from plotting." % (has_na.sum(), "studies" if has_na.sum() > 1
                                                                 else "study"), MetaforWarning)
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")

    if lty is None:
        if measure == "GEN":
            lty = np.array(["solid"] * k, dtype=object)
        else:
            lty = np.array(["dotted" if b00 else ("dashed" if b0 else "solid") for b0, b00 in zip(id0, id00)],
                           dtype=object)
    rk = r_rank(vi)
    if lwd is None:
        lwd = rseq(4.0, 0.4, k)[rk.astype(int) - 1]   # R truncates a non-integer (tied) rank when indexing
    if col is None:
        cols = np.array([coladj(-x) for x in rseq(0.8, 0.2, k)], dtype=object)
        col = cols[rk.astype(int) - 1]

    zc = float(stats.norm.isf(level / 2))
    ci_lb = yi - zc * np.sqrt(vi)
    ci_ub = yi + zc * np.sqrt(vi)
    if xlim is None:
        xlim = [ci_lb.min(), ci_ub.max()]
    else:
        xl = [float(v) for v in np.atleast_1d(np.asarray(xlim, dtype=float)).ravel()] if len(np.atleast_1d(xlim)) else []
        if not xl:
            raise ValueError("'from' must be of length 1")    # R: sort(NULL)[1] is NULL
        xlim = sorted(v for v in xl if not math.isnan(v))     # R: sort() drops NA
        if not xlim:
            raise ValueError("'from' must be a finite number")
    if len(xlim) == 1:
        raise ValueError("'to' must be a finite number")     # R: seq(xlim[1], xlim[2], length.out = xvals) with xlim[2] = NA
    if len(xlim) != 2:
        raise ValueError("invalid 'xlim' value")             # R: plot.window() accepts a length-2 xlim only
    xs = rseq(xlim[0], xlim[1], xvals)

    out = np.ones((k, int(xvals)), bool)
    for i in range(k):
        out[i] = ~((xs >= ci_lb[i]) & (xs <= ci_ub[i]))
    if measure == "GEN":
        lls = stats.norm.pdf(yi[:, None], loc=xs[None, :], scale=np.sqrt(vi)[:, None])
    else:
        lls = np.full((k, int(xvals)), np.nan)
        for i in range(k):
            for j in range(int(xvals)):
                lls[i, j] = _dnchgi(xs[j], ai[i], bi[i], ci[i], di[i])
    if scale:
        for i in range(k):
            ok = ~np.isnan(lls[i])
            xx, yy = xs[ok], lls[i, ok]
            tot = float(np.sum(np.diff(xx) * (yy[1:] + yy[:-1])) / 2)
            lls[i] = lls[i] / tot
    lls[out] = np.nan

    ylim = [0.0, float(np.nanmax(lls))] if ylim is None else sorted(float(v) for v in ylim)

    tr = Trace()
    tr.plot(np.nan, np.nan, xlim=list(xlim), ylim=list(ylim), xlab=xlab, ylab=ylab)
    for i in np.arange(k)[np.argsort(1 / vi, kind="stable")]:
        tr.lines(xs, lls[i], lty=lty[i], lwd=float(lwd[i]), col=col[i])
    if isinstance(refline, (int, float, np.integer, np.floating)) and not isinstance(refline, bool):
        tr.abline(v=refline, lty="solid", lwd=2)
    return finish(tr, dict(lls=lls), draw, ax)
