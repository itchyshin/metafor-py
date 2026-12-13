# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of plot.permutest.rma.uni(), plot.vif.rma(), points.regplot() and the "method not available" stubs
# plot.rma.mv(), plot.rma.glmm(), qqnorm.rma.mv(), qqnorm.rma.glmm() from the R package 'metafor' 5.3-4
# (plot.permutest.rma.uni.r, plot.vif.rma.r, points.regplot.r, plot.rma.mv.r, plot.rma.glmm.r, qqnorm.rma.mv.r,
# qqnorm.rma.glmm.r; helper .coltail() from misc.func.hidden.r).  Every graphics primitive is recorded in R's order
# (plot_trace) with R's argument names; hist() records carry par("usr") as R's plot.histogram() sets it.
# Original R code Copyright (C) Wolfgang Viechtbauer; same licence (GPL-2.0-or-later).
"""Histograms of permutation distributions and VIF simulations; points() for regplot objects; R's stubs."""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import quantile7 as _q7
from scipy import stats

from ._plot_utils import PlotData
from .rma_uni import _set_btt
from .r_graphics_funs import r_density, r_hist
from .plot_trace import Trace, ax_ticks, coladj, rseq, usr_from_lim

_COL_OUT = "#FF000080"           # R: rgb(1, 0, 0, 0.5) (light theme)
_COL_DENSITY = "blue"


# ---------------------------------------------------------------------------------------------- small R helpers

def _g(x, name, default=None):
    """x$name for this version's result objects (attribute names use '_' for R's '.') and for dicts."""
    if isinstance(x, dict):
        if name in x:
            return x[name]
        return x.get(name.replace(".", "_"), default)
    return getattr(x, name.replace(".", "_"), default)


def _rclass(x):
    """R's class(x) for the objects handled here."""
    rc = _g(x, "rclass")
    if rc is not None:
        return [rc] if isinstance(rc, str) else list(rc)
    if isinstance(x, dict) and isinstance(x.get("class"), (list, str)):
        return [x["class"]] if isinstance(x["class"], str) else list(x["class"])
    c = type(x).__name__
    cl = getattr(x, "_cls", None)
    if cl is not None:
        return [cl]
    m = {"PermutestRmaUni": ["permutest.rma.uni"], "PermutestRmaLs": ["permutest.rma.ls", "permutest.rma.uni"],
         "RmaUni": ["rma.uni", "rma"], "RmaLs": ["rma.ls", "rma.uni", "rma"], "RmaMh": ["rma.mh", "rma"],
         "RmaPeto": ["rma.peto", "rma"], "RmaMv": ["rma.mv", "rma"], "RmaGlmm": ["rma.glmm", "rma"],
         "RmaUniSelmodel": ["rma.uni.selmodel", "rma.uni", "rma"]}
    if c in m:
        out = list(m[c])
        if c == "RmaUni" and getattr(x, "model", "rma.uni") == "rma.ls":
            out = ["rma.ls", "rma.uni", "rma"]
        return out
    if isinstance(x, PlotData) and "xi" in x and "order" in x:
        return ["regplot"]
    return [c]


def _chkclass(x, must=None, notav=(), argname="x"):
    """R: .chkclass(class(x), must=, notav=)."""
    cl = _rclass(x)
    if must is not None and must not in cl:
        raise ValueError("Argument '%s' must be an object of class \"%s\"." % (argname, must))
    if any(c in cl for c in notav):
        raise ValueError("Method not available for objects of class \"%s\"." % cl[0])


def _coladj_fg(light):
    """R: .coladj(par("fg"), dark=, light=light) for the default black foreground."""
    g = int(min(255, max(0, round(light * 255))))
    return "#%02X%02X%02X" % (g, g, g)


def _match_arg(val, choices, name):
    if val is None:
        return None
    hits = [c for c in choices if c.startswith(val)]
    if val in choices:
        return val
    if len(hits) != 1:
        raise ValueError("'arg' should be one of %s" % ", ".join("“%s”" % c for c in choices))
    return hits[0]


def _isna(v):
    if v is None:
        return True
    if isinstance(v, str):
        return v in ("NA", "NaN")
    try:
        return bool(np.isnan(float(v)))
    except (TypeError, ValueError):
        return False


def _all_na(v):
    return all(_isna(z) for z in (v if isinstance(v, (list, tuple, np.ndarray)) else [v]))


def _scalar(v):
    if v is None:
        return math.nan
    a = np.ravel(np.asarray(v, dtype=object))
    if a.size == 0:
        return math.nan
    z = a[0]
    return math.nan if _isna(z) else float(z)


def _num(v):
    if isinstance(v, dict) and "data" in v:      # an R matrix as encoded by the oracle (dim, colnames, data)
        v = v["data"]
    return np.array([math.nan if _isna(z) else float(z) for z in np.ravel(np.asarray(v, dtype=object))], float)


# R quantile(x, p, na.rm=TRUE) type 7: _rhelp.quantile7 (R's exact formula); verified in
# tests/test_base_functions_r.py against R 4.6.0.


def _rsubset(x, cond):
    """R: x[cond] for a logical index that may be NA (an NA index gives an NA element)."""
    keep = cond | np.isnan(x)
    out = x[keep].copy()
    return out


def _nclass_scott(x):
    """R: nclass.scott(x)."""
    h = 3.5 * math.sqrt(float(np.var(x, ddof=1))) * len(x) ** (-1 / 3)
    if h > 0:
        return max(1, math.ceil((x.max() - x.min()) / h))
    return 1


def _nclass_fd(x, digits=5):
    """R: nclass.FD(x, digits = 5) (Freedman-Diaconis: bin width 2 IQR n^(-1/3) of the values rounded to 5
    significant digits; a zero IQR is replaced by narrower and narrower quantile ranges)."""
    from ._rhelp import quantile7
    xs = np.array([float("%.*e" % (digits - 1, v)) for v in x])
    h = 2 * float(quantile7(xs, 0.75) - quantile7(xs, 0.25))
    if h == 0:
        al = 1 / 4
        while h == 0:
            al = al / 2
            if al < 1 / 512:
                break
            h = float(quantile7(xs, 1 - al) - quantile7(xs, al)) / (1 - 2 * al)
    if h > 0:
        return max(1, math.ceil((x.max() - x.min()) / (h * len(x) ** (-1 / 3))))
    return 1


def _breaks_value(x, breaks):
    """hist.default's breaks after its nclass.*() step: the algorithm names R accepts ("Sturges", "Scott", "FD" /
    "Freedman-Diaconis"; case is ignored and unique abbreviations are allowed, as with R's match.arg())."""
    if isinstance(breaks, str):
        key = breaks.lower()
        choices = ("sturges", "fd", "freedman-diaconis", "scott")
        hits = [c for c in choices if c == key] or [c for c in choices if key != "" and c.startswith(key)]
        if len(hits) != 1:
            raise ValueError("'arg' should be one of “sturges”, “fd”, “freedman-diaconis”, “scott”")
        key = hits[0]
        xf = x[np.isfinite(x)]
        if key == "scott":
            return _nclass_scott(xf)
        if key == "sturges":
            return "Sturges"
        return _nclass_fd(xf)
    return breaks


def _n2mfrow(n):
    """R: n2mfrow(n) (asp = 1)."""
    if n <= 3:
        return (n, 1)
    if n <= 6:
        return ((n + 1) // 2, 2)
    if n <= 12:
        return ((n + 2) // 3, 3)
    nc = math.ceil(math.sqrt(n))
    return (math.ceil(n / nc), nc)


def _hist(tr, x, breaks, plot=True, **kw):
    """R: hist(x, breaks=, plot=, ...).  Records the call (R's argument values) and the histogram; a plotted
    histogram sets par("usr") as plot.histogram() does (xlim = range(breaks), ylim = ylim or range(y, 0))."""
    x = np.asarray(x, float)
    h = r_hist(x, _breaks_value(x, breaks))
    use_br = not (isinstance(breaks, str) or np.ndim(breaks) == 0)
    d = np.diff(h["breaks"])
    h["equidist"] = (not use_br) or (d.max() - d.min() < 1e-7 * d.mean())
    h["xname"] = kw.pop("_xname", "x")
    args = dict(breaks=breaks)
    if not plot:
        args["plot"] = False
    args.update(kw)
    rec = tr._add("hist", (x,), args)
    rec["ret"] = {"breaks": h["breaks"], "counts": h["counts"], "density": h["density"], "x": None, "y": None,
                  "bw": None}
    if plot:
        freq = bool(kw.get("freq", False))
        ylim = kw.get("ylim")
        if ylim is None:
            y = h["counts"] if freq else h["density"]
            ylim = [min(0.0, float(np.min(y))), max(0.0, float(np.max(y)))]
        if not all(np.isfinite(np.asarray(ylim, float))):
            raise ValueError("need finite 'ylim' values")
        ux = usr_from_lim([float(h["breaks"][0]), float(h["breaks"][-1])])
        uy = usr_from_lim(ylim)
        tr.usr = [ux[0], ux[1], uy[0], uy[1]]
        rec["usr"] = list(tr.usr)
    return h


def _density(tr, x, adjust, n=None, na_rm=True):
    """R: density(x, adjust=, na.rm=, n=): records the call; returns R's density object fields."""
    x = np.asarray(x, float)
    kw = {"adjust": adjust}
    if na_rm:
        kw["na.rm"] = True
    elif np.any(np.isnan(x)):
        raise ValueError("'x' contains missing values")
    if n is not None:
        kw["n"] = n
    rec = tr._add("density", (x,), kw)
    d = r_density(x, adjust=adjust, n=512 if n is None else n)
    rec["ret"] = {"breaks": None, "counts": None, "density": None, "x": d["x"], "y": d["y"], "bw": d["bw"]}
    return dict(x=d["x"], y=d["y"], bw=d["bw"], n=d["n"])


def _coltail(tr, h, val, tail="upper", mult=1, col=None, border=None, freq=False, **ddd):
    """R: .coltail(h, val, tail, mult, col, border, freq, ...): redraws the bars beyond val (lines(h, ...))."""
    if _isna(val):
        raise ValueError("missing value where TRUE/FALSE needed")
    br = np.array(h["breaks"], float)
    counts = np.asarray(h["counts"], float) * mult
    dens = np.asarray(h["density"], float) * mult
    mids = np.asarray(h["mids"], float)
    if tail == "lower":
        above = np.nonzero(br > val)[0]
        if len(above) > 0:
            br[above[0]] = val
        sel = br <= val
        if sel.sum() >= 2:
            keep = sel[1:]
            hh = dict(breaks=br[sel], counts=counts[keep], density=dens[keep], mids=mids[keep])
        else:
            return
    else:
        below = np.nonzero(br < val)[0]
        if len(below) > 0:
            br[below[-1]] = val
        sel = br >= val
        if sel.sum() >= 2:
            ln = len(below)
            keep = np.delete(sel, ln - 1) if ln >= 1 else np.zeros(0, bool)     # R: sel[-len] (sel[-0] is empty)
            hh = dict(breaks=br[sel], counts=counts[keep], density=dens[keep], mids=mids[keep])
        else:
            return
    hh["xname"] = h.get("xname", "x")
    hh["equidist"] = h.get("equidist", True)
    tr.lines(hh, col=col, border=border, freq=freq, **ddd)


def _plot_height_in(nrow):
    """Height (inches) of the plot region on R's 7 x 7 inch pdf device with par(mfrow = c(nrow, .)) and the
    default mar = c(5.1, 4.1, 4.1, 2.1) (9.2 lines of 0.2 inches)."""
    return 7.0 / nrow - 9.2 * 0.2


def _render_trace(tr):
    """A drawable copy of a trace: hist(plot=TRUE) becomes plot() + rect() + title(), lines(<histogram>) becomes
    rect(), lines(<density>) becomes lines(x, y) (the plot renderer draws only those primitives)."""
    out = Trace()
    out.groups = []
    gmap = dict(getattr(tr, "groups", []) or [])
    for i, r in enumerate(tr.records):
        if i in gmap:
            out.groups.append((len(out.records), gmap[i]))
        fn, a = r["fn"], r["args"]
        if fn == "hist":
            if a.get("plot") is False:
                continue
            h = r["ret"]
            br = np.asarray(h["breaks"], float)
            freq = bool(a.get("freq", False))
            y = np.asarray(h["counts"] if freq else h["density"], float)
            u = r["usr"]
            p = out.plot(x=None, xlim=[(u[0] + u[1]) / 2 - (u[1] - u[0]) / 2.08, (u[0] + u[1]) / 2 + (u[1] - u[0]) / 2.08],
                         ylim=[(u[2] + u[3]) / 2 - (u[3] - u[2]) / 2.08, (u[2] + u[3]) / 2 + (u[3] - u[2]) / 2.08],
                         xlab="", ylab="", xaxt=a.get("xaxt", "s"), bty="n")
            p["usr"] = list(u)
            out.rect(br[:-1], 0, br[1:], y, col=a.get("col"), border=a.get("border"))
            out.title(main=a.get("main", ""), xlab=a.get("xlab", ""), ylab="Frequency" if freq else "Density")
        elif fn == "density":
            continue
        elif fn == "lines" and isinstance(a.get("x"), dict) and "breaks" in a["x"]:
            h = a["x"]
            br = np.asarray(h["breaks"], float)
            y = np.asarray(h["counts"] if a.get("freq") else h["density"], float)
            out.rect(br[:-1], 0, br[1:], y, col=a.get("col"), border=a.get("border"))
        elif fn == "lines" and isinstance(a.get("x"), dict):
            out.lines(a["x"]["x"], a["x"]["y"], **{k: v for k, v in a.items() if k not in ("x", "y")})
        else:
            rec = dict(r)
            rec["args"] = dict(a)
            out.records.append(rec)
    return out


def _finish(tr, draw, ax):
    out = PlotData({})
    out["trace"] = tr
    out["usr"] = None if tr.usr is None else list(tr.usr)
    out["fig"] = None
    out["ax"] = None
    if draw:
        from .plot_render import render
        fig, ax_ = render(_render_trace(tr), ax=ax)
        out["fig"], out["ax"] = fig, ax_
    return out


def _perm_cols(x, name, idx):
    """x$<name>[idx] for a permutation matrix (columns = coefficients); idx 1-based."""
    m = _g(x, name)
    if m is None and name == "zval.perm" and len(idx) > 0:
        # R: ``perm1 <- x$zval.perm[beta]`` is NULL[...] = NULL when the field is missing, and the next use, ``seq_len(ncol(perm1))``, stops with
        # R's own internal message (R does not check this field; its check for QM.perm is separate).  Same text, so the case matches R.
        raise ValueError("argument must be coercible to non-negative integer")
    if isinstance(m, dict):                       # data frame as a dict of columns (R's column order)
        m = np.column_stack([_num(v) for v in m.values()]) if m else np.zeros((0, 0))
    if m is None or (np.ndim(m) == 0 and _isna(m)):
        m = np.zeros((0, 0))
    m = np.asarray(m, dtype=float)
    if m.ndim == 1:
        m = m.reshape(-1, 1)
    return [m[:, j - 1] for j in idx]


def _coef_names(x, which, n):
    nm = _g(x, "perm.names" if which == "beta" else "perm.names.alpha")
    if nm is None:
        nm = _g(x, "names" if which == "beta" else "alpha.names")
        if nm is None and which == "beta":
            nm = _g(x, "beta.names")
    if isinstance(nm, str):
        nm = [nm]
    if nm is None:
        nm = ["X%d" % (j + 1) for j in range(n)]
    return list(nm)


def _expand_lwd_perm(lwd):
    lwd = [float(v) for v in np.atleast_1d(lwd)]
    if len(lwd) == 1:
        lwd = [lwd[0], lwd[0], lwd[0], 4.0]
    elif len(lwd) == 2:
        lwd = [lwd[0], lwd[1], lwd[1], 4.0]
    elif len(lwd) == 3:
        lwd = [lwd[0], lwd[1], lwd[1], lwd[2]]
    return lwd


def _pmatch_names(names, table):
    """R: pmatch(names, table) (exact first, then unique partial matches; NA otherwise)."""
    out, used = [], set()
    for n in names:
        if n in table and n not in used:
            out.append(n)
            used.add(n)
            continue
        hits = [t for t in table if t.startswith(n) and t not in used] if n else []
        if len(hits) == 1:
            out.append(hits[0])
            used.add(hits[0])
        else:
            out.append(None)
    return out


def _lims(lwd, ys, den_y, hdens):
    return [0, max(0 if lwd[1] == 0 else float(np.max(ys)), 0 if lwd[2] == 0 else float(np.max(den_y)),
                   float(np.max(hdens)))]


# ---------------------------------------------------------------------------------------------- plot.permutest

def plot_permutest(x, beta=None, alpha=None, QM=False, QS=False, breaks="Scott", freq=False, col=None, border=None,
                   col_out=None, col_ref=None, col_density=None, trim=0, adjust=1, lwd=(2, 0, 0, 4), legend=False,
                   draw=True, ax=None, **ddd):
    """Plot the permutation distributions of the test statistics (or coefficients) from :func:`permutest`.

    R: ``plot.permutest.rma.uni()``.  A histogram of each permutation distribution is drawn, the bars beyond the
    observed value (as defined by ``alternative`` / ``p2defn`` of the permutation test) are shaded, the observed
    value is marked by a dashed line, and the theoretical null density (``lwd[1]``) and a kernel density estimate
    of the permutation distribution (``lwd[2]``) can be superimposed.

    Parameters
    ----------
    x : PermutestRmaUni or PermutestRmaLs
        Result of ``permutest()`` / ``permutest_ls()``.
    beta, alpha : int, str, list or None
        Location (scale) coefficients whose permutation distributions are shown (R's ``beta`` / ``alpha``;
        None = R's missing argument, ``np.nan`` = R's NA, which shows none).
    QM, QS : bool
        Also show the omnibus test(s) of the location (scale) coefficients.
    breaks : str, int or sequence
        Passed to R's ``hist()`` ("Scott" by default).
    freq : bool
        Counts instead of densities (the density curves are then not drawn).
    col, border, col_out, col_ref, col_density : str or None
        Colours of the bars, their borders, the shaded tail(s), the null density and the kernel density.
    trim : float
        Fraction (< 0.5) of the permutation distribution trimmed in the tails before drawing the histogram.
    adjust : float
        Bandwidth adjustment of the kernel density estimate.
    lwd : sequence
        Widths of the observed-value line, the null density, the kernel density and the line at zero.
    legend : bool, str or dict
        Add a legend (position string, or a dict with R's ``x``, ``y``, ``inset``, ``cex``).
    draw : bool
        Render with matplotlib.
    **ddd
        R's ``...``: ``alternative``, ``p2defn``, ``stat`` (override the values stored in ``x``) and further
        graphical arguments passed to the recorded calls.

    Returns
    -------
    PlotData
        ``trace`` (the recorded graphics calls), ``usr``, and ``fig`` / ``ax`` when drawn.
    """
    _chkclass(x, must="permutest.rma.uni")
    cl = _rclass(x)
    is_ls = "permutest.rma.ls" in cl
    col = coladj(-0.3) if col is None else col
    border = coladj(-0.1) if border is None else border
    col_out = _COL_OUT if col_out is None else col_out
    col_ref = _coladj_fg(0.3) if col_ref is None else col_ref
    col_density = _COL_DENSITY if col_density is None else col_density
    ddd = {k.replace("_", "."): v for k, v in ddd.items()}
    alternative = _match_arg(ddd.get("alternative"), ["two.sided", "less", "greater"], "alternative") \
        or _g(x, "alternative")
    p2defn = _match_arg(ddd.get("p2defn"), ["abs", "px2"], "p2defn") or _g(x, "p2defn")
    stat = _match_arg(ddd.get("stat"), ["test", "coef"], "stat") or _g(x, "stat")
    if ddd.get("layout") is not None:
        warnings.warn("Argument 'layout' has been deprecated.", MetaforWarning)
    if trim >= 0.5:
        raise ValueError("The value of 'trim' must be < 0.5.")
    lwd = _expand_lwd_perm(lwd)
    if freq:
        lwd[1] = lwd[2] = 0.0
    gdd = {k: v for k, v in ddd.items() if k not in ("alternative", "p2defn", "stat", "layout")}   # lhist() etc.
    p = int(_g(x, "p"))
    int_only, int_incl = bool(_g(x, "int.only")), bool(_g(x, "int.incl"))
    ddf = _scalar(_g(x, "ddf"))

    if bool(_g(x, "skip.beta", False)):
        beta = None
        bsel = []
    elif beta is None:
        bsel = [1] if int_only else (list(range(2, p + 1)) if int_incl else list(range(1, p + 1)))
    elif _all_na(beta):
        bsel = []
    else:
        bsel = _set_btt(beta, p, int_incl, _coef_names(x, "beta", p))
    perm1 = _perm_cols(x, "beta.perm" if stat == "coef" else "zval.perm", bsel)
    obs_all = _num(_g(x, "beta") if stat == "coef" else _g(x, "zval"))
    obs1 = [obs_all[j - 1] for j in bsel]
    names1 = _coef_names(x, "beta", p)
    names1 = [names1[j - 1] for j in bsel]
    QM_perm = None if (int_only or bool(_g(x, "skip.beta", False)) or not QM or _g(x, "QM.perm") is None) \
        else _num(_g(x, "QM.perm"))

    if is_ls and not bool(_g(x, "skip.alpha", False)):
        q = int(_g(x, "q"))
        zio, zii = bool(_g(x, "Z.int.only")), bool(_g(x, "Z.int.incl"))
        if alpha is None:
            asel = [1] if zio else (list(range(2, q + 1)) if zii else list(range(1, q + 1)))
        elif _all_na(alpha):
            asel = []
        else:
            asel = _set_btt(alpha, q, zii, [])          # R passes names(x$zval.perm.alpha), which is NULL
        perm2 = _perm_cols(x, "alpha.perm" if stat == "coef" else "zval.alpha.perm", asel)
        oa = _num(_g(x, "alpha") if stat == "coef" else _g(x, "zval.alpha"))
        obs2 = [oa[j - 1] for j in asel]
        names2 = _coef_names(x, "alpha", q)
        names2 = [names2[j - 1] for j in asel]
        QS_perm = _num(_g(x, "QS.perm")) if QS and _g(x, "QS.perm") is not None else None
    else:
        asel, QS_perm, perm2 = [], None, None

    lopts_state = {"legend": legend}

    def addlegend(tr):
        lg = lopts_state["legend"]
        lopts = {"x": "topright", "y": None, "inset": 0.01, "cex": 1}
        if isinstance(lg, dict):
            pos = _pmatch_names(list(lg), list(lopts))
            for nm, m in zip(lg, pos):
                if m is not None:
                    lopts[m] = lg[nm]
            lg = True
        elif isinstance(lg, str):
            lopts["x"] = lg
            lg = True
        elif not isinstance(lg, (bool, np.bool_)):
            raise ValueError("Argument 'legend' must either be logical, a string, or a list.")
        if lg and any(v > 0 for v in lwd[1:3]):
            ltxt = ["Kernel Density Estimate of\nthe Permutation Distribution", "Theoretical Null Distribution"]
            lwds = [lwd[2], lwd[1]]
            lcols = [col_density, col_ref]
            keep = [v > 0 for v in lwds]
            tr.legend(x=lopts["x"], y=lopts["y"], inset=lopts["inset"], bg="#FFFFFF",
                      lwd=[v for v, k in zip(lwds, keep) if k], col=[c for c, k in zip(lcols, keep) if k],
                      lty=[s for s, k in zip(["solid", "solid"], keep) if k],
                      legend=[s for s, k in zip(ltxt, keep) if k], cex=lopts["cex"])
        lopts_state["legend"] = False

    n_plot = len(bsel) + len(asel) + (QM_perm is not None) + (QS_perm is not None)
    if n_plot == 0:
        raise ValueError("Must select at least one elements to plot.")
    tr = Trace()
    tr.groups = [(0, _n2mfrow(n_plot))] if n_plot > 1 else []

    def omnibus(pdist, df1, df2, obs, main):
        pdist = np.asarray(pdist, float)
        mx = float(np.nanmax(pdist))
        if math.isnan(df2):
            xs = rseq(0.0, max(stats.chi2.ppf(0.995, df1), mx), 1000)
            ys = stats.chi2.pdf(xs, df1)
        else:
            xs = rseq(0.0, max(stats.f.ppf(0.995, df1, df2), mx), 1000)
            ys = stats.f.pdf(xs, df1, df2)
        den = _density(tr, pdist, adjust, n=8192)
        if trim > 0:
            bound = _q7(pdist, 1 - trim, na_rm=True)
            pdist = _rsubset(pdist, pdist <= bound)
        common = dict(col=col, border=border, main=main, xlab="Value of Test Statistic", freq=freq, _xname="pdist")
        if lwd[1] == 0 and lwd[2] == 0:
            tmp = _hist(tr, pdist, breaks, **common, **gdd)
        else:
            t0 = _hist(tr, pdist, breaks, plot=False, _xname="pdist")
            tmp = _hist(tr, pdist, breaks, **common, ylim=_lims(lwd, ys, den["y"], t0["density"]), **gdd)
        _coltail(tr, tmp, val=obs, tail="upper", col=col_out, border=border, freq=freq, **ddd)
        if lwd[0] > 0:
            tr.abline(v=obs, lwd=lwd[0], lty="dashed", **gdd)
        if lwd[1] > 0:
            tr.lines(xs, ys, lwd=lwd[1], col=col_ref, **gdd)
        if lwd[2] > 0:
            tr.lines(den, lwd=lwd[2], col=col_density, **gdd)
        addlegend(tr)

    def coefs(perm, obs, names, df, prefix):
        for i in range(len(perm)):
            pdist = np.asarray(perm[i], float)
            lo, hi = float(np.nanmin(pdist)), float(np.nanmax(pdist))
            if math.isnan(df):
                xs = rseq(min(-stats.norm.ppf(0.995), lo), max(stats.norm.ppf(0.995), hi), 1000)
                ys = stats.norm.pdf(xs)
            else:
                xs = rseq(min(-stats.t.ppf(0.995, df), lo), max(stats.t.ppf(0.995, df), hi), 1000)
                ys = stats.t.pdf(xs, df)
            den = _density(tr, pdist, adjust, n=8192)
            if trim > 0:
                b = _q7(pdist, [trim / 2, 1 - trim / 2], na_rm=True)
                pdist = _rsubset(pdist, (pdist >= b[0]) & (pdist <= b[1]))
            common = dict(col=col, border=border, main="" if n_plot == 1 else prefix + str(names[i]),
                          xlab="Value of Test Statistic" if stat == "test" else "Value of Coefficient", freq=freq,
                          _xname="pdist")
            if lwd[1] == 0 and lwd[2] == 0:
                tmp = _hist(tr, pdist, breaks, **common, **gdd)
            else:
                t0 = _hist(tr, pdist, breaks, plot=False, _xname="pdist")
                tmp = _hist(tr, pdist, breaks, **common, ylim=_lims(lwd, ys, den["y"], t0["density"]), **gdd)
            o = obs[i]
            tk = dict(col=col_out, border=border, freq=freq, **ddd)
            if alternative == "two.sided":
                if p2defn == "abs":
                    _coltail(tr, tmp, val=-abs(o), tail="lower", **tk)
                    _coltail(tr, tmp, val=abs(o), tail="upper", **tk)
                    if lwd[0] > 0:
                        tr.abline(v=[-o, o], lwd=lwd[0], lty="dashed", **gdd)
                else:
                    if _isna(o):
                        raise ValueError("missing value where TRUE/FALSE needed")
                    if o > float(np.nanmedian(pdist)):
                        _coltail(tr, tmp, val=abs(o), tail="upper", mult=2, **tk)
                        if lwd[0] > 0:
                            tr.abline(v=o, lwd=lwd[0], lty="dashed", **gdd)
                    else:
                        _coltail(tr, tmp, val=-abs(o), tail="lower", mult=2, **tk)
                        if lwd[0] > 0:
                            tr.abline(v=-abs(o), lwd=lwd[0], lty="dashed", **gdd)
            if alternative == "less":
                _coltail(tr, tmp, val=o, tail="lower", **tk)
                if lwd[0] > 0:
                    tr.abline(v=o, lwd=lwd[0], lty="dashed", **gdd)
            if alternative == "greater":
                _coltail(tr, tmp, val=o, tail="upper", **tk)
                if lwd[0] > 0:
                    tr.abline(v=o, lwd=lwd[0], lty="dashed", **gdd)
            if lwd[1] > 0:
                tr.lines(xs, ys, lwd=lwd[1], col=col_ref, **gdd)
            if lwd[2] > 0:
                tr.lines(den, lwd=lwd[2], col=col_density, **gdd)
            if lwd[3] > 0:
                tr.abline(v=0, lwd=lwd[3], **gdd)
            addlegend(tr)

    if QM_perm is not None:
        omnibus(QM_perm, len(np.atleast_1d(_g(x, "btt"))), ddf, _scalar(_g(x, "QM")),
                "Omnibus Test of Location Coefficients" if is_ls else "Omnibus Test of Coefficients")
    coefs(perm1, obs1, names1, ddf, "Location Coefficient: " if is_ls else "Coefficient: ")
    if is_ls:
        if perm2 is None:
            raise ValueError("object 'perm2' not found")
        dfa = _scalar(_g(x, "ddf.alpha"))
        if QS_perm is not None:
            omnibus(QS_perm, len(np.atleast_1d(_g(x, "att"))), dfa, _scalar(_g(x, "QS")),
                    "Omnibus Test of Scale Coefficients")
        coefs(perm2, obs2, names2, dfa, "Scale Coefficient: ")
    return _finish(tr, draw, ax)


# ---------------------------------------------------------------------------------------------- plot.vif.rma

def plot_vif(x, breaks="Scott", freq=False, col=None, border=None, col_out=None, col_density=None, trim=0,
             adjust=1, lwd=(2, 0), draw=True, ax=None, **ddd):
    """Plot the distributions of the simulated VIFs from :func:`vif` (``sim=True``).

    R: ``plot.vif.rma()``.  One histogram per (G)VIF of the values obtained when the moderators are randomly
    permuted, with the bars at or beyond the observed (G)VIF shaded and the observed value marked by a dashed line
    (``lwd[0]``; an arrow when it lies beyond the x-axis limit); ``lwd[1] > 0`` adds a kernel density estimate.

    Parameters
    ----------
    x : vif result
        Object of class "vif.rma" holding ``vifs``, ``vif`` (with ``m``), ``names`` and the simulation matrix
        ``sim`` (one column per (G)VIF); for location-scale models, ``beta`` and ``alpha`` parts.
    breaks, freq, col, border, col_out, col_density, trim, adjust, lwd :
        As for :func:`plot_permutest` (``lwd`` = widths of the observed-value line and of the density curve).
    draw : bool
        Render with matplotlib.
    **ddd
        R's ``...`` (``mainadd``, ``setmfrow``, ``tail``; other graphical arguments are recorded).

    Returns
    -------
    PlotData
        ``trace``, ``usr``, and ``fig`` / ``ax`` when drawn.
    """
    _chkclass(x, must="vif.rma")
    col = coladj(-0.3) if col is None else col
    border = coladj(-0.1) if border is None else border
    col_out = _COL_OUT if col_out is None else col_out
    col_density = _COL_DENSITY if col_density is None else col_density
    tr = ddd.pop("_trace", None)
    own = tr is None
    tr = Trace() if own else tr
    if own:
        tr.groups = []
    if _g(x, "alpha") is not None:
        xb, xa = _g(x, "beta"), _g(x, "alpha")
        kw = dict(breaks=breaks, freq=freq, col=col, border=border, trim=trim, col_out=col_out,
                  col_density=col_density, adjust=adjust, lwd=lwd, draw=False, _trace=tr, **ddd)
        if _g(xa, "sim") is None:
            plot_vif(xb, mainadd="Location ", **kw)
        elif _g(xb, "sim") is None:
            plot_vif(xa, mainadd="Scale ", **kw)
        else:
            n_plot = len(np.atleast_1d(_g(xb, "vifs"))) + len(np.atleast_1d(_g(xa, "vifs")))
            if n_plot > 1:
                tr.groups = [(len(tr.records), _n2mfrow(n_plot))]
            plot_vif(xb, mainadd="Location ", setmfrow=False, **kw)
            plot_vif(xa, mainadd="Scale ", setmfrow=False, **kw)
        return _finish(tr, draw, ax)
    ddd = {k.replace("_", "."): v for k, v in ddd.items()}
    _match_arg(ddd.get("tail"), ["lower", "upper"], "tail")
    setmfrow = ddd.get("setmfrow", True)
    mainadd = ddd.get("mainadd", "")
    if ddd.get("layout") is not None:
        warnings.warn("Argument 'layout' has been deprecated.", MetaforWarning)
    gdd = {k: v for k, v in ddd.items() if k not in ("tail", "setmfrow", "mainadd", "layout")}
    sim = _g(x, "sim")
    if sim is None:
        raise ValueError("Can only plot 'vif.rma' objects when 'sim=TRUE' was used.")
    vifs = _num(_g(x, "vifs")).copy()
    n_plot = len(vifs)
    nrow = 1
    if setmfrow and n_plot > 1:
        nrow = _n2mfrow(n_plot)[0]
        tr.groups = [(len(tr.records), _n2mfrow(n_plot))]
    elif not setmfrow:
        gr = getattr(tr, "groups", []) or []
        nrow = gr[-1][1][0] if gr else 1
    lwd = [float(v) for v in np.atleast_1d(lwd)]
    if len(lwd) == 1:
        lwd = [lwd[0], lwd[0]]
    if freq:
        lwd[1] = 0.0
    if trim >= 0.5:
        raise ValueError("The value of 'trim' must be < 0.5.")
    if isinstance(sim, dict) and "dim" in sim:
        sim = _num(sim["data"]).reshape(tuple(int(d) for d in sim["dim"]), order="F")
    sim = np.asarray(sim, float)
    if sim.ndim == 1:
        sim = sim.reshape(-1, 1)
    names = _g(x, "names")
    names = [names] if isinstance(names, str) else list(names or ["X%d" % (j + 1) for j in range(n_plot)])
    items = _g(x, "vif")
    ms = _g(x, "m")
    for i in range(n_plot):
        if ms is not None:
            m = float(np.atleast_1d(ms)[i])
        else:
            it = items[i] if items is not None else {}
            m = float(_g(it, "m", 1))
        pvif = sim[:, i]
        pvif = pvif[np.isfinite(pvif)]
        den = _density(tr, pvif, adjust, na_rm=False)
        if trim > 0:
            bound = _q7(pvif, 1 - trim, na_rm=True)
            pvif = pvif[pvif <= bound]
        t0 = _hist(tr, pvif, breaks, plot=False, _xname="pvif")
        ylim = [0, max(0 if lwd[1] == 0 else float(np.max(den["y"])), float(np.max(t0["density"])))]
        tmp = _hist(tr, pvif, breaks, col=col, border=border,
                    main=mainadd + "Coefficient" + ("s" if m > 1 else "") + ": " + str(names[i]),
                    xlab="Value of VIF", freq=freq, ylim=ylim, xaxt="n", _xname="pvif", **gdd)
        usr = list(tr.usr)
        xat = ax_ticks(usr[0], usr[1])
        tr.axis(side=1, at=xat, labels=xat)
        _coltail(tr, tmp, val=vifs[i], col=col_out, border=border, freq=freq, **ddd)
        if vifs[i] > usr[1] and lwd[0] > 0:
            yt = ax_ticks(usr[2], usr[3])
            ya = (yt[0] + yt[-1]) / 2
            tr.arrows(usr[1] - 0.08 * (usr[1] - usr[0]), ya, usr[1] - 0.01 * (usr[1] - usr[0]), ya,
                      length=0.02 * _plot_height_in(nrow))
        vifs[i] = min(vifs[i], usr[1])
        tr.xpd = True
        if lwd[0] > 0:
            tr.segments(vifs[i], usr[2], vifs[i], usr[3], lwd=lwd[0], lty="dashed", **gdd)
        tr.xpd = False
        if lwd[1] > 0:
            tr.lines(den, lwd=lwd[1], col=col_density, **gdd)
    return _finish(tr, draw and own, ax)


# ---------------------------------------------------------------------------------------------- points.regplot

_POINTS_ARGS = ("x", "y", "pch", "cex", "col", "bg")
_TEXT_ARGS = ("x", "y", "labels", "cex")


def points_regplot(x, trace=None, **ddd):
    """Add the points of a :func:`regplot` result to a plot (R: ``points.regplot()``).

    The points are redrawn in R's order (largest first), with their symbols, sizes and colours, and the labels of
    the studies marked by ``label`` are placed above or below the points as in the original plot.

    Parameters
    ----------
    x : PlotData
        Return value of ``regplot()``.
    trace : Trace or None
        Trace to append the calls to (e.g. ``x["trace"]``, to redraw the bubble plot); a new one if None.
    **ddd
        R's ``...``: further graphical arguments recorded on the ``points()`` and ``text()`` calls.

    Returns
    -------
    PlotData
        ``trace`` (the calls), ``value`` (None, R's invisible NULL).
    """
    _chkclass(x, must="regplot")
    ddd = {k.replace("_", "."): v for k, v in ddd.items()}
    for a in _POINTS_ARGS:
        if a in ddd:
            raise TypeError('formal argument "%s" matched by multiple actual arguments' % a)
    tr = Trace() if trace is None else trace
    o = np.asarray(x["order"], int) - 1
    xi, yi = np.asarray(x["xi"], float), np.asarray(x["yi"], float)
    vec = lambda v: np.asarray(v, dtype=object)
    tr.points(x=xi[o], y=yi[o], pch=vec(x["pch"])[o], cex=np.asarray(x["psize"], float)[o], col=vec(x["col"])[o],
              bg=vec(x["bg"])[o], **ddd)
    label = np.asarray(x["label"], bool)
    if label.any():
        for a in _TEXT_ARGS:
            if a in ddd:
                raise TypeError('formal argument "%s" matched by multiple actual arguments' % a)
        off = [float(v) for v in np.atleast_1d(x["offset"])]
        labsize = x["labsize"]
        pred = x.get("pred")
        psize = np.asarray(x["psize"], float)
        slab = vec(x["slab"])
        for i in np.nonzero(label)[0]:
            above = pred is not None and len(np.atleast_1d(pred)) > i and yi[i] > float(np.atleast_1d(pred)[i])
            if above:
                tr.text(xi[i], yi[i] + off[0] + off[1] * psize[i] ** off[2], slab[i], cex=labsize, **ddd)
            else:
                tr.text(xi[i], yi[i] - off[0] - off[1] * psize[i] ** off[2], slab[i], cex=labsize, **ddd)
    out = PlotData({"value": None})
    out["trace"] = tr
    return out


# ---------------------------------------------------------------------------------------------- stubs

def plot_rma_mv(x, qqplot=False, **kw):
    """R: ``plot.rma.mv()`` -- not available in metafor: raises R's error."""
    _chkclass(x, must="rma.mv", notav=("rma.mv",))


def plot_rma_glmm(x, qqplot=False, **kw):
    """R: ``plot.rma.glmm()`` -- not available in metafor: raises R's error."""
    _chkclass(x, must="rma.glmm", notav=("rma.glmm",))


def qqnorm_rma_mv(y, **kw):
    """R: ``qqnorm.rma.mv()`` -- not available in metafor: raises R's error."""
    _chkclass(y, must="rma.mv", notav=("rma.mv",), argname="y")


def qqnorm_rma_glmm(y, **kw):
    """R: ``qqnorm.rma.glmm()`` -- not available in metafor: raises R's error."""
    _chkclass(y, must="rma.glmm", notav=("rma.glmm",), argname="y")


__all__ = ["plot_permutest", "plot_vif", "points_regplot", "plot_rma_mv", "plot_rma_glmm", "qqnorm_rma_mv",
           "qqnorm_rma_glmm"]
