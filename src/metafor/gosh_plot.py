# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of gosh.rma() and plot.gosh.rma() from the R package 'metafor' 5.3-4 (gosh.rma.r,
# plot.gosh.rma.r, misc.func.hidden.profile.r; pinned commit 0031b3e).  gosh() enumerates all subsets exactly and
# refits each one with this version's own rma_uni / rma_mh / rma_peto (using R's closed forms where R does); the plot
# records every graphics primitive in R's order (plot_trace).  Original R code Copyright (C) Wolfgang Viechtbauer;
# same licence (GPL-2.0-or-later).
"""Graphical display of study influence on heterogeneity statistics (GOSH plot)."""

import sys
import threading
import time as _time
import warnings
from ._print import r_formals as _r_formals
from math import comb

import numpy as np

from . import r_rng
from ._rhelp import make_names, quantile7 as _q7
from .r_sample import dbinom, sample_noreplace, sample_prob_replace
from .rma_mh_peto import rma_mh, rma_peto
from .rma_uni import _r_linalg_scope, rma_uni
from ._plot_utils import PlotData
from .plot_common import chkclass, cls, finish, scalar
from .r_graphics_funs import rgb_unit
from .plot_trace import Trace, coladj, setlab

_RES_COLS = ("k", "QE", "I2", "H2", "tau2", "tau")


_SCOPE_LOCK = threading.Lock()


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


class _FitFailed:
    """A subset whose model could not be fitted (R: the try-error that gosh() turns into a row of NA); keeps the
    error so that it can be reported."""

    def __init__(self, exc):
        self.exc = exc


def _fit_subset(x, mask, model, kind, fast):
    """One subset: the R list(beta, k, QE, I2, H2, tau2, coef.na), None for a fit with NA coefficients, or a
    _FitFailed holding the error of a fit that raised."""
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
        # R: try(suppressWarnings(rma.uni(...))); the warning filter is process-wide, so it is set under the lock
        with _SCOPE_LOCK, warnings.catch_warnings():
            warnings.simplefilter("ignore")
            if kind == "uni":
                tau2_fix = bool(getattr(x, "tau2_fix", False))
                # R refits every subset with rma.uni(); its matrix arithmetic (LINPACK .invcalc, BLAS call order) is
                # what decides the last digits of QE for an ill-conditioned subset (uncentred moderator), so the
                # refit uses it.  The scope is one module flag: a thread executor (cl=) must not leave it half way
                with _r_linalg_scope():
                    res = rma_uni(np.asarray(x.yi, float), np.asarray(x.vi, float), weights=getattr(x, "weights", None),
                                  mods=np.asarray(x.X, float), intercept=False, method=x.method, weighted=x.weighted,
                                  test=x.test, level=x.level, control=x.control,
                                  tau2=scalar(x.tau2) if tau2_fix else None, subset=mask, skipr2=True)
            else:
                od = x.outdat_f
                nn = np.asarray(x.not_na, bool)
                # R (.profile.rma.mh): ai, bi, ci, di for OR, RR, RD; x1i, x2i, t1i, t2i for IRR, IRD
                names = ("x1i", "x2i", "t1i", "t2i") if (kind == "mh" and x.measure in ("IRR", "IRD")) \
                    else ("ai", "bi", "ci", "di")
                cnt = {k_: np.asarray(od[k_], float)[nn] for k_ in names}
                if kind == "mh":
                    res = rma_mh(measure=x.measure, add=x.add, to=x.to, drop00=x.drop00, correct=x.correct,
                                 level=x.level, subset=mask, **cnt)
                else:
                    res = rma_peto(add=x.add, to=x.to, drop00=x.drop00, level=x.level, subset=mask, **cnt)
    except Exception as exc:    # R: try(..., silent=TRUE); the failed subset becomes NA and the error is kept
        return _FitFailed(exc)
    coef_na = np.atleast_1d(getattr(res, "coef_na", False))
    if np.any(coef_na):
        return None
    return dict(beta=np.ravel(np.asarray(res.beta, float)), k=int(res.k), QE=scalar(res.QE), I2=scalar(res.I2),
                H2=scalar(res.H2), tau2=scalar(res.tau2))


def _fit_chunk(job):
    """The fits of one block of subsets (run in a worker process)."""
    x, masks, model, kind, fast = job
    return [_fit_subset(x, m, model, kind, fast) for m in masks]


def _fit_all(x, incl, model, kind, fast, parallel, ncpus, cl):
    """All subset fits in the order of ``incl``: one after another, or in ``ncpus`` worker processes (R:
    pbapply / parLapply / mclapply; the result does not depend on the choice)."""
    if parallel == "no" or len(incl) == 0:
        return [_fit_subset(x, incl[i], model, kind, fast) for i in range(len(incl))]
    nblock = min(len(incl), max(1, ncpus) * 8)
    jobs = [(x, incl[idx], model, kind, fast) for idx in np.array_split(np.arange(len(incl)), nblock)]
    if cl is not None:
        blocks = list(cl.map(_fit_chunk, jobs))
    else:
        import multiprocessing
        from concurrent.futures import ProcessPoolExecutor
        try:
            ctx = multiprocessing.get_context("fork" if parallel == "multicore" else "spawn")
        except ValueError:
            raise ValueError("parallel='multicore' needs process forking, which this platform does not have; use "
                             "parallel='snow'.") from None
        with ProcessPoolExecutor(max_workers=ncpus, mp_context=ctx) as ex:
            blocks = list(ex.map(_fit_chunk, jobs))
    return [f for blk in blocks for f in blk]


def _fmt_count(n):
    """as.character() of a whole number in R's paste0() (fixed notation unless scientific is shorter)."""
    n = int(n)
    fixed = str(n)
    mant = fixed.rstrip("0")
    e = len(fixed) - 1
    sci = (mant[0] + ("." + mant[1:] if len(mant) > 1 else "")) + "e+%02d" % e
    return sci if len(fixed) > len(sci) else fixed


def random_subsets(k, p, n, seed=None, _prob=None):
    """The inclusion matrix of ``n`` random subsets of ``k`` studies, drawn exactly as R's gosh() draws them.

    R: ``j <- sample(p:k, n, replace=TRUE, prob=dbinom(p:k, k, 0.5))`` (the subset sizes), then for each size m
    ``seq_len(k) %in% sample(k, m)``.  The draws come from the translation of R's generator (r_rng); ``seed``
    is R's ``set.seed(seed)``, and without it the current stream continues.  Returns a boolean (n, k) array."""
    if seed is not None:
        r_rng.set_seed(seed)
    sizes = list(range(int(p), int(k) + 1))
    prob = [dbinom(m, k, 0.5) for m in sizes] if _prob is None else list(_prob)
    j = sample_prob_replace(len(sizes), int(n), prob) + int(p) - 1
    incl = np.zeros((int(n), int(k)), bool)
    for i, m in enumerate(j):
        incl[i, sample_noreplace(k, int(m))] = True
    return incl


@_r_formals("x subsets progbar parallel ncpus cl")
def gosh(x, subsets=None, progbar=True, parallel="no", ncpus=1, cl=None, seed=None, fast=True, _prob=None, **ddd):
    """R: gosh() for rma.uni, rma.mh and rma.peto objects: the model fitted to all (or to random) subsets.

    Parameters
    ----------
    x : fitted model (rma.uni, rma.mh or rma.peto).
    subsets : int, optional
        Number of subsets.  With at most 10^6 possible subsets (or at most ``subsets``) every subset of at
        least p studies is fitted; otherwise ``subsets`` (default 10^6) random subsets are fitted.
    progbar : bool
        As in R, the message "Fitting <n> models (based on all possible / random subsets)." is written to
        standard error when True (the default).  No progress bar is drawn.
    parallel : {"no", "snow", "multicore"}
        "multicore" fits the subsets in ``ncpus`` forked worker processes (not on Windows), "snow" in ``ncpus``
        newly started ones (a script that uses "snow" needs the usual ``if __name__ == "__main__":`` guard).
        As in R, ``ncpus`` > 1 with ``parallel="no"`` selects "snow", and "snow" with one process runs serially.
        The result is the same as without parallel processing.
    ncpus : int
        Number of worker processes.
    cl : concurrent.futures.Executor, optional
        An executor to run the fits on (takes the place of R's cluster object; selects "snow").
    seed : int, optional
        Seed of the random subsets (R: ``seed=`` passed through ``...``, that is ``set.seed(seed)``).  The
        subsets are drawn with a translation of R's generator and of R's ``sample()`` and ``dbinom()``, so the
        same seed selects the subsets R selects, in the same order.  Without ``seed`` the current stream of the
        generator continues (as in R).
    fast : bool
        True uses the closed forms R uses for weighted intercept-only FE and DL models; False refits every
        subset with rma_uni (an independent check of the closed forms).

    Returns
    -------
    Gosh
        R's 'gosh.rma' list: ``res`` (columns k, QE, I2, H2, tau2, tau and the coefficient(s)), ``incl``
        (boolean matrix, one row per subset, ordered by subset size), ``fit``, ``k``, ``int.only``, ``method``,
        ``measure``, ``digits``.
    """
    from ._print import warn_extra_args
    # R: .chkdots(ddd, c("seed", "time", "LB", "code1", "code2")); none of the last four changes the fits here
    t_start = _time.perf_counter()
    warn_extra_args({k: v for k, v in ddd.items() if k not in ("time", "LB", "code1", "code2")})
    if parallel not in ("no", "snow", "multicore"):
        raise ValueError("'arg' should be one of “no”, “snow”, “multicore”")
    ncpus = int(ncpus)
    if parallel == "no" and ncpus > 1:
        parallel = "snow"
    if cl is not None:
        parallel = "snow"
    elif parallel == "snow" and ncpus < 2:
        parallel = "no"
    if parallel != "no" and ncpus < 1:
        raise ValueError("Argument 'ncpus' must be >= 1.")
    chkclass(x, must="rma", notav=("rma.glmm", "rma.mv", "robust.rma", "rma.ls", "rma.gen", "rma.uni.selmodel"))
    c = cls(x)
    kind = {"RmaUni": "uni", "RmaUniTrimfill": "uni", "RmaMh": "mh", "RmaPeto": "peto"}[c]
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
        if not exact:
            n_tot = subsets
    else:
        exact = n_tot <= 10 ** 6
        if not exact:
            n_tot = 10 ** 6
    if progbar:
        sys.stderr.write("Fitting %s models (based on %s subsets).\n"
                         % (_fmt_count(n_tot), "all possible" if exact else "random"))
    if exact:
        rr = np.arange(2 ** k)
        incl = ((rr[:, None] >> np.arange(k)[None, :]) & 1).astype(bool)  # expand.grid: 1st column varies fastest
        incl = incl[incl.sum(axis=1) >= p]
    else:
        incl = random_subsets(k, p, n_tot, seed=seed, _prob=_prob)
    model = 0
    no_w = getattr(x, "weights", None) is None
    if kind == "uni":
        if x.method in ("FE", "EE", "CE") and x.weighted and no_w and x.int_only:
            model = 1
        if x.method == "DL" and x.weighted and no_w and x.int_only:
            model = 2
    fits = _fit_all(x, incl, model, kind, fast, parallel, ncpus, cl)
    failed = [f for f in fits if isinstance(f, _FitFailed)]
    fits = [None if isinstance(f, _FitFailed) else f for f in fits]
    if all(f is None for f in fits):
        why = ""
        if failed:
            why = " First error: %s: %s" % (type(failed[0].exc).__name__, failed[0].exc)
        raise ValueError("All model fits failed." + why)
    # R gives no warning when some of the fits fail (their rows are NA in the result)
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
        names = list(getattr(x, "beta_names", None) or getattr(x, "colnames", None)
                     or ["X%d" % (j + 1) for j in range(ncoef)])
    names = make_names(names)[:len(names)]      # R: data.frame(het, beta) makes syntactic column names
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
    if ddd.get("time") is True:     # R: if (isTRUE(ddd$time)) .print.time(...)
        from .influence_diagnostics import _print_time
        _print_time(_time.perf_counter() - t_start)
    return out


_HET_LABEL = {"QE": "expression(Q)", "I2": "expression(I^2)", "H2": "expression(H^2)",
              "tau2": "expression(tau^2)", "tau": "expression(tau)"}


def _trim_rows(res, het, trim):
    """R: the rows plot.gosh.rma(trim=) drops: those below the trim quantile or above the 1 - trim quantile of
    the heterogeneity statistic or of any coefficient (rows with missing values are kept)."""
    names = list(res)
    cols = [np.asarray(res[het], float)] + [np.asarray(res[nm], float) for nm in names[6:]]
    if isinstance(trim, dict):
        trim = list(trim.values())
    if not isinstance(trim, (list, tuple)):
        trim = list(np.atleast_1d(trim))
    if len(trim) == 1 and np.ndim(trim[0]) == 0:
        trim = list(trim) * (len(names) - 4)   # R: .expand1(trim, ncol(x$res) - 4)
    trim = [list(np.atleast_1d(t)) for t in trim]
    if len(trim) < len(cols):
        raise IndexError("subscript out of bounds")
    dele = np.zeros(len(cols[0]), bool)
    for i, v in enumerate(cols):
        lo = _q7(v, float(trim[i][0]), na_rm=True)
        hi = _q7(v, 1 - float(trim[i][-1]), na_rm=True)
        with np.errstate(invalid="ignore"):
            dele |= (v < lo) | (v > hi)
    return dele


def _render_pairs(rec, panels, figsize=(7.0, 7.0)):
    """Draw the scatterplot matrix of plot.gosh.rma() for models with moderators (R: pairs() with histograms
    and kernel density estimates on the diagonal)."""
    import matplotlib.pyplot as plt
    from .plot_render import _color, _label

    a = rec["args"]
    X = np.asarray(a["x"], float)
    n = X.shape[1]
    labels = list(a["labels"])
    cols = a["col"]
    cols = _color(cols) if isinstance(cols, str) else [_color(c) for c in cols]
    fig, axs = plt.subplots(n, n, figsize=figsize, squeeze=False)
    fig.subplots_adjust(hspace=0.08, wspace=0.08)
    for i in range(n):
        for j in range(n):
            ax = axs[i, j]
            tick_kw = dict(labelsize=7, labelbottom=(i == n - 1 and j % 2 == 0), labelleft=(j == 0 and i % 2 == 1),
                           labeltop=(i == 0 and j % 2 == 1), labelright=(j == n - 1 and i % 2 == 0),
                           top=True, right=True)
            ax.tick_params(**tick_kw)
            if i != j:
                ax.scatter(X[:, j], X[:, i], s=(6 * float(a["cex"])) ** 2 / 4, c=cols, marker="o", linewidths=0)
                continue
            lo, hi = np.nanmin(X[:, i]), np.nanmax(X[:, i])
            pad = 0.04 * (hi - lo)
            ax.set_xlim(lo - pad, hi + pad)
            ax.set_ylim(lo - pad, hi + pad)
            ax2 = ax.twinx()
            ax.tick_params(**tick_kw)      # twinx() moves the y labels to side 2; R keeps them on side 4 here
            ax2.set_ylim(0, a["ymax"])
            ax2.set_yticks([])
            for r in panels[i]:
                ra = r["args"]
                if r["fn"] == "rect":
                    xl, xr = np.asarray(ra["xleft"], float), np.asarray(ra["xright"], float)
                    ax2.bar(xl, np.asarray(ra["ytop"], float), width=xr - xl, align="edge", color=_color(ra["col"]),
                            edgecolor=_color(ra["border"]), linewidth=0.5)
                elif r["fn"] == "lines":
                    ax2.plot(ra["x"]["x"], ra["x"]["y"], color=_color(ra["col"]), linewidth=float(ra["lwd"]))
            ax2.text(0.5, 0.9, _label(labels[i]), transform=ax2.transAxes, ha="center", va="center", fontsize=11)
    return fig, axs


def plot_gosh(x, het="I2", pch=16, cex=None, out=None, col=None, alpha=None, border=None, xlim=None, ylim=None,
              xhist=True, yhist=True, hh=0.3, breaks=None, adjust=None, lwd=None, labels=None, draw=True, ax=None,
              **ddd):
    """R: plot.gosh.rma(): GOSH plot of the results of gosh().

    For models without moderators: the scatterplot of the heterogeneity statistic against the pooled estimate
    over all fitted subsets, with marginal histograms and kernel density estimates.  For models with
    moderators: the scatterplot matrix (R's ``pairs()``) of the heterogeneity statistic and the model
    coefficients, with histograms and density estimates on the diagonal.

    Parameters
    ----------
    x : Gosh
        Result of ``gosh()``.
    het : {"I2", "QE", "H2", "tau2", "tau"}
        Heterogeneity statistic to plot ("I^2", "H^2" and "tau^2" are accepted too).
    pch, cex : plotting symbol and its size (R's default size is 0.5).
    out : int, optional
        Number (1-based) of a study; subsets with and without it are drawn in two colors.
    col : color (or two colors when ``out`` is given; default red and blue).
    alpha : float or list
        Transparency of the points (default ``nrow ** -0.2``), the histograms (0.5) and the density lines (0.9).
    border, xlim, ylim, xhist, yhist, hh, breaks, adjust, lwd, labels :
        As in R (``hh``: height of the histograms; ``breaks``, ``adjust``, ``lwd``: one value or one per margin).
    trim : float, list, optional (keyword)
        Fraction of the subsets to trim from each tail before plotting: rows whose heterogeneity statistic or
        coefficient lies below the ``trim`` quantile or above the ``1 - trim`` quantile are dropped.  One value
        per plotted variable can be given, and a list of pairs gives separate lower and upper fractions.

    Returns
    -------
    PlotData
        ``value`` is what R's function returns (1, the value of the final ``layout(matrix(1))``, for models
        without moderators; None for the scatterplot matrix), plus ``trace`` with every graphics primitive in
        R's order.  For the scatterplot matrix the trace holds the primitives of the diagonal panels followed
        by one ``pairs`` record (the plotted matrix, symbols, colors and labels).
    """
    if not isinstance(x, Gosh):       # R: .chkclass(class(x), must = "gosh.rma") comes before match.arg(het)
        raise ValueError("Argument 'x' must be an object of class \"gosh.rma\".")
    if het not in ("QE", "I2", "I^2", "H2", "H^2", "tau2", "tau^2", "tau"):
        raise ValueError("'arg' should be one of “QE”, “I2”, “I^2”, “H2”, “H^2”, “tau2”, “tau^2”, “tau”")
    het = het.replace("^", "")
    if het in ("tau2", "tau") and x["method"] in ("FE", "EE", "CE"):
        raise ValueError("Cannot plot 'tau2' for equal/fixed-effects models.")
    trim = ddd.pop("trim", None)      # what is left in ddd goes to plot() / pairs(), as R's '...' does
    if trim is not None:
        keep = ~_trim_rows(x["res"], het, trim)
        x = Gosh(x)
        x["res"] = {nm: np.asarray(v)[keep] for nm, v in x["res"].items()}
        x["incl"] = np.asarray(x["incl"], bool)[keep]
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
        from .r_graphics_funs import col2rgb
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
        from .r_graphics_funs import col2rgb
        co = [v / 255 for v in col2rgb(col[0])]
        ci_ = [v / 255 for v in col2rgb(col[1])]
        col_pnts_o, col_pnts_i = rgb_unit(*co, alpha[0]), rgb_unit(*ci_, alpha[0])
        col_pnts = np.where(incl[:, out - 1], col_pnts_o, col_pnts_i).astype(object)
        col_hist_o, col_hist_i = rgb_unit(*co, alpha[1]), rgb_unit(*ci_, alpha[1])
        col_line_o, col_line_i = rgb_unit(*co, alpha[2]), rgb_unit(*ci_, alpha[2])
    border = coladj(-0.1) if border is None else border
    border = [border, border] if isinstance(border, str) else list(border)
    hh = [hh, hh] if np.ndim(hh) == 0 else list(hh)
    if x["int.only"] and (any(v < 0 for v in hh) or any(v > 1 for v in hh)):
        raise ValueError("Invalid value(s) specified for 'hh' argument.")
    breaks = "Sturges" if breaks is None else breaks
    breaks = [breaks, breaks] if (isinstance(breaks, str) or np.ndim(breaks) == 0) else list(breaks)
    adjust = 1 if adjust is None else adjust
    adjust = [adjust, adjust] if np.ndim(adjust) == 0 else list(adjust)
    lwd = 2 if lwd is None else lwd
    lwd = [lwd, lwd] if np.ndim(lwd) == 0 else list(lwd)
    if labels is None:
        hlab = _HET_LABEL[het]
        if het == "QE" and not x["int.only"]:
            hlab = "expression(Q[E])"
        if x["int.only"]:
            labels = [setlab(x["measure"], "FALSE", "FALSE", 2), hlab]
        else:
            labels = [hlab] + list(res)[6:]
    cex_ = 0.5 if cex is None else cex

    if not x["int.only"]:
        # R: pairs(X, pch=, cex=, diag.panel=panel.hist, col=col.pnts, labels=labels)
        tr = Trace()
        X = np.column_stack([np.asarray(res[het], float)] + [np.asarray(res[nm], float) for nm in list(res)[6:]])
        isout = None if missout else incl[:, out - 1]
        panels = []
        for jv in range(X.shape[1]):
            n0 = len(tr.records)
            v = X[:, jv]
            h = tr.hist(v, plot=False, breaks=breaks[0])
            if missout:
                brks = h["breaks"]
                yv_ = h["density"]
                tr.rect(brks[:-1], 0, brks[1:], yv_ / yv_.max(), col=col_hist, border=border[0])
                d = tr.density(v, adjust=adjust[0], na_rm=True)
                if lwd[0] > 0:
                    tr.records.append({"fn": "lines", "args": {"x": {"x": d["x"], "y": d["y"] / yv_.max()},
                                                               "lwd": lwd[0], "col": col_line}})
            else:
                h_o = tr.hist(v[isout], plot=False, breaks=h["breaks"])
                h_i = tr.hist(v[~isout], plot=False, breaks=h["breaks"])
                top = max(h_o["density"].max(), h_i["density"].max())
                tr.rect(h_i["breaks"][:-1], 0, h_i["breaks"][1:], h_i["density"] / top, col=col_hist_i,
                        border=border[0])
                tr.rect(h_o["breaks"][:-1], 0, h_o["breaks"][1:], h_o["density"] / top, col=col_hist_o,
                        border=border[0])
                d_o = tr.density(v[isout], adjust=adjust[0], na_rm=True)
                d_i = tr.density(v[~isout], adjust=adjust[0], na_rm=True)
                if lwd[0] > 0:
                    tr.records.append({"fn": "lines", "args": {"x": {"x": d_i["x"], "y": d_i["y"] / top},
                                                               "lwd": lwd[0], "col": col_line_i}})
                    tr.records.append({"fn": "lines", "args": {"x": {"x": d_o["x"], "y": d_o["y"] / top},
                                                               "lwd": lwd[0], "col": col_line_o}})
            tr.box()
            panels.append(tr.records[n0:])
        rec = {"fn": "pairs", "args": {"x": X, "pch": pch, "cex": cex_, "col": col_pnts, "labels": list(labels),
                                       "ymax": 1.2 + hh[0]}}
        rec["args"].update({k_.replace("_", "."): v for k_, v in ddd.items()})
        tr.records.append(rec)
        res_out = PlotData({"value": None})
        res_out["trace"] = tr
        res_out["usr"] = None
        res_out["fig"] = None
        res_out["ax"] = None
        if draw:
            res_out["fig"], res_out["ax"] = _render_pairs(rec, panels)
        return res_out

    est = np.asarray(res["estimate"], float)
    hv = np.asarray(res[het], float)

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
            ylab=labels[1], **ddd)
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
