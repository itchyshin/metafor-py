# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of forest.rma() from the R package 'metafor' 5.3-4 (forest.rma.r, forest.r;
# pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer.  Same
# licence (GPL-2.0-or-later).  See src/metafor/PROVENANCE-S4S7.md for what is copied versus adapted.
"""forest(): the R generic.  It sends ``x`` to the method R would pick:

* a fitted model (rma.uni, rma.uni.selmodel, rma.mh, rma.peto, rma.mv, rma.glmm): forest.rma()
* the result of cumul(): forest.cumul.rma()
* numbers (``forest(yi, vi)``, ``forest(yi, sei=)``, ``forest(yi, ci_lb=, ci_ub=)``): forest.default()

Every method records R's graphics calls in order (see plot_trace), draws them with matplotlib and
returns R's invisible list plus ``trace``.  The last forest plot stays open for addpoly(), as in R.
"""

import numpy as np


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


def _is_cumul(x):
    """A cumul() result: the list.rma/cumul.rma columns (estimate, se, ci.lb, ci.ub, slab), not a fitted model."""
    if hasattr(x, "yi_f") or isinstance(x, (np.ndarray, list, tuple)) or np.isscalar(x):
        return False
    try:
        return all(k in x for k in ("estimate", "ci_lb", "ci_ub", "slab"))
    except TypeError:
        return False


def forest(x, *args, **kw):
    """R: forest().  Dispatches on ``x`` like R (forest.rma, forest.cumul.rma, forest.default); see the module
    docstring.  ``draw=False`` only records the plot.  Returns R's invisible list with ``trace`` (and ``fig``/``ax``
    when drawn)."""
    from . import forest_plot
    if hasattr(x, "yi_f") or (hasattr(x, "beta") and hasattr(x, "method")):
        return forest_plot.forest_rma(x, *args, **kw)
    if _is_cumul(x):
        return forest_plot.forest_cumul(x, *args, **kw)
    if hasattr(x, "beta") or hasattr(x, "int_only"):
        raise ValueError("Information needed to construct the plot is not available in the model object.")
    if (hasattr(x, "keys") or isinstance(x, str)) and not args and all(kw.get(a) is None for a in ("vi", "sei", "ci_lb", "ci_ub")):
        # R: forest(dat) with an escalc() data frame goes to forest.default(), which needs the variances
        raise ValueError("Must specify either 'vi', 'sei', or ('ci.lb','ci.ub').")
    return forest_plot.forest_default(x, *args, **kw)


# ---------------------------------------------------------------------------------------------------------
# Predictive distribution (predstyle = "shade" / "dist", preddist=, predlim=, predtail=), shared by
# forest.rma() and addpoly.default(): the same block appears in both R functions.
# ---------------------------------------------------------------------------------------------------------

# R: funlist of forest.rma() / addpoly.default(): which transformation is used (1 to 10).  R compares the
# deparsed function; here the function name is compared.  plogis and pnorm are R's own functions, so their
# scipy counterparts (expit, ndtr) are accepted under the same kind.
_TRANSF_KIND = {"exp": 1, "transf_ztor": 2, "tanh": 3, "transf_ilogit": 4, "plogis": 5, "expit": 5,
                "transf_iarcsin": 6, "transf_iprobit": 7, "pnorm": 8, "ndtr": 8, "transf_iahw": 9,
                "transf_iabt": 10}


def transf_kind(transf):
    """R: funmatch.  0 when ``transf`` is not a function; error when it is not one of the ten supported."""
    if not callable(transf):
        return 0
    kind = _TRANSF_KIND.get(_fname(transf))
    if kind is None:
        raise ValueError("Chosen transformation not (currently) possible with this 'predstyle'.")
    return kind


def _predlim_inverse(kind, v):
    """R: the back-transformation applied to 'predlim' (log, atanh, qlogis, transf.arcsin, qnorm, transf.ahw,
    transf.abt); values outside the domain give NaN as in R (suppressWarnings)."""
    v = np.asarray(v, float)
    with np.errstate(all="ignore"):
        if kind == 1:
            return np.log(v)
        if kind in (2, 3):
            return np.arctanh(v)
        if kind in (4, 5):
            return np.log(v / (1 - v))
        if kind == 6:
            return np.arcsin(np.sqrt(v))
        if kind in (7, 8):
            from scipy import stats
            return stats.norm.ppf(v)
        if kind == 9:
            return 1 - (1 - v) ** (1.0 / 3)
        return -np.log(1 - v)


def _is_numvec(v):
    try:
        a = np.asarray(v, float)
    except (TypeError, ValueError):
        return False
    return a.ndim == 1


def process_preddist(pd, predlevel, trace=None):
    """R: the processing of 'preddist' in forest.rma() / addpoly.default().

    ``pd`` is one of: a numeric vector of draws (R: density() of it; the PI bounds are its quantiles), a pair
    ``(xs, ys)`` of equal length (R: a list; a third element may be a dict with ``level``, ``pi_lb``, ``pi_ub``),
    or a dict with ``x`` and ``y`` (or ``xs`` and ``ys``) plus the optional ``level``, ``pi_lb`` and ``pi_ub``
    (R: the elements of the list), or a dict with ``samples`` (R: a numeric vector carrying the attributes
    'level', 'pi.lb' and 'pi.ub').  Returns dict(xs, ys, pi_lb, pi_ub, level, density); pi_lb / pi_ub are None
    when 'preddist' does not carry them (the bounds then come from its cdf, see preddist_bounds()).  With ``trace`` the call
    R makes, ``density(preddist)`` (inside try()), is recorded in it, as R's traced density() is (addpoly.default, forest.rma)."""
    from .rma_uni import _level
    from .r_graphics_funs import r_density
    dens = r_density if trace is None else trace.density

    def get(o, *names):
        for nm in names:
            if hasattr(o, "keys") and nm in o:
                return o[nm]
        return None

    level = predlevel
    if hasattr(pd, "keys") and get(pd, "samples") is not None:
        s = get(pd, "samples")
        if not _is_numvec(s):
            raise ValueError("Argument 'preddist' must be a numeric vector.")
        s = np.asarray(s, float)
        lv = get(pd, "level")
        if lv is not None:
            level = _level(lv)
        try:
            if np.any(np.isnan(s)):
                raise ValueError("NA")
            d = dens(s)
        except Exception:
            raise ValueError("Could not construct the density from the 'preddist' values.")
        out = dict(xs=np.asarray(d["x"], float), ys=np.asarray(d["y"], float), pi_lb=None, pi_ub=None,
                   level=level, density=d)
        # R only tests that the attributes exist; when they do the bounds come from the cdf of the density
        if get(pd, "pi_lb") is None or get(pd, "pi_ub") is None:
            out["pi_lb"] = float(np.quantile(s, level / 2))
            out["pi_ub"] = float(np.quantile(s, 1 - level / 2))
        return out
    if hasattr(pd, "keys"):
        xs, ys = get(pd, "x", "xs"), get(pd, "y", "ys")
        if xs is None or ys is None:
            raise ValueError("Argument 'preddist' must be a list of length >= 2.")
        meta = pd
    elif isinstance(pd, (list, tuple)) and len(pd) >= 1 and not _is_numvec(pd):
        if len(pd) < 2:
            raise ValueError("Argument 'preddist' must be a list of length >= 2.")
        xs, ys = pd[0], pd[1]
        meta = pd[2] if len(pd) > 2 and hasattr(pd[2], "keys") else {}
    else:
        if not _is_numvec(pd):
            raise ValueError("Argument 'preddist' must be a numeric vector.")
        s = np.asarray(pd, float)
        try:
            if np.any(np.isnan(s)):
                raise ValueError("NA")
            d = dens(s)
        except Exception:
            raise ValueError("Could not construct the density from the 'preddist' values.")
        return dict(xs=np.asarray(d["x"], float), ys=np.asarray(d["y"], float),
                    pi_lb=float(np.quantile(s, level / 2)), pi_ub=float(np.quantile(s, 1 - level / 2)),
                    level=level, density=d)
    xs, ys = np.asarray(xs, float).ravel(), np.asarray(ys, float).ravel()
    if len(xs) != len(ys):
        raise ValueError("Length of 'preddist[[1]]' does not match the length of 'preddist[[2]]'.")
    lv = get(meta, "level")
    if lv is not None:
        level = _level(lv)
    lb, ub = get(meta, "pi_lb"), get(meta, "pi_ub")
    return dict(xs=xs, ys=ys, pi_lb=None if lb is None else float(np.ravel(lb)[0]),
                pi_ub=None if ub is None else float(np.ravel(ub)[0]), level=level, density=None)


def preddist_cdf_bounds(pdo, level):
    """R: PI bounds from the cdf of the supplied density (trapezoid rule) at level/2 and 1 - level/2."""
    pdxs, pdys = pdo["xs"], pdo["ys"]
    cdf = np.cumsum(np.diff(pdxs) * (pdys[1:] + pdys[:-1]) / 2)
    cdf = cdf / np.max(cdf)
    return (float(pdxs[int(np.argmin(np.abs(cdf - level / 2)))]),
            float(pdxs[int(np.argmin(np.abs(cdf - (1 - level / 2))))]))


_TAIL_NS = {"log": np.log, "exp": np.exp, "sqrt": np.sqrt, "log10": np.log10, "log2": np.log2,
            "tanh": np.tanh, "atanh": np.arctanh, "pi": np.pi, "abs": abs, "Inf": np.inf}


def parse_predtail(predtail, pred):
    """R: predtail handling of predstyle='dist'.  Returns (tail0, pred_lower_tail).  None gives 0 with the lower
    tail shaded when the estimate is above it; a string such as '<0', '>log(1.5)' gives the cutoff (the expression
    after removing <, = and >) and the lower tail when '<' occurs; an unparsable string gives NaN."""
    if predtail is None:
        tail0 = 0.0
        return tail0, bool(pred > tail0)
    txt = str(predtail)
    lower = "<" in txt
    expr = "".join(ch for ch in txt if ch not in "<=>")
    try:
        tail0 = float(eval(expr, {"__builtins__": {}}, dict(_TAIL_NS)))  # noqa: S307 (restricted namespace)
    except Exception:
        tail0 = np.nan
    return tail0, lower


def draw_pred_distribution(tr, predstyle, rowy, drow, pred0, pse, pdist, pddf, pdo, predlim, tail0, lower_tail,
                           predlevel, transf, alim, olim, col, border, barheight, efac4, pi_lb, pi_ub):
    """R: the predstyle 'shade' / 'dist' block of forest.rma() (rowy = -2, drow = -2.5) and addpoly.default()
    (rowy = rows[2], drow = rows[2] - 0.5).  ``pred0``, ``pse``, ``pdist``, ``pddf``: centre, SE, distribution
    ('norm' or 't') and df of the predictive distribution on the untransformed scale; ``pdo``: the processed
    'preddist' or None; ``tail0`` / ``lower_tail`` from parse_predtail(); ``pi_lb`` / ``pi_ub``: the PI bounds on
    the plotted scale (what R compares with)."""
    import warnings
    from scipy import stats
    from .plot_trace import NA, rseq
    from .r_graphics_funs import color_ramp, rgb_255
    from ._nmath_dt import dnorm_vec as _dnorm_vec, dt_vec as _dt_vec
    from ._nmath_gamma import qnorm as _qnorm
    from ._nmath_pt import qt as _qt

    kind = transf_kind(transf)
    if pdo is None and pdist != "norm" and pddf <= 1:
        raise ValueError("Cannot draw/shade the predictive distribution when df <= 1.")
    x_len = 10000
    if predstyle == "shade":
        q_lo, q_hi = predlevel / 2, 1 - predlevel / 2
    else:
        q_lo, q_hi = 0.0001, 0.9999

    ddf_ = float(np.asarray(pddf, float).item()) if pdo is None and pdist != "norm" else None

    def dens(v):
        # R's own dnorm() / dt() (nmath), not scipy's, and below R's own qnorm() / qt(): the shade colours at the
        # two ends of the range are decided by the last bits of the density there (see _nmath_dt, _nmath_pt)
        if pdist == "norm":
            return _dnorm_vec(v, pred0, pse)
        return _dt_vec((np.asarray(v, float) - pred0) / pse, ddf_) / pse

    if pdo is None:
        if predlim is None or predstyle == "shade":
            if pdist == "norm":
                c1, c2 = (_qnorm(q, pred0, pse, True, False) for q in (q_lo, q_hi))
            else:
                c1, c2 = (_qt(q, ddf_, True, False) * pse + pred0 for q in (q_lo, q_hi))
            xs = rseq(c1, c2, x_len)
            ys = dens(xs)
        else:
            if len(predlim) != 2:
                raise ValueError("Argument 'predlim' must be of length 2.")
            xs = rseq(predlim[0], predlim[1], x_len)
            if kind:
                xs = _predlim_inverse(kind, xs)
                xs = xs[np.isfinite(xs)]
            ys = dens(xs)
    else:
        xs, ys = np.array(pdo["xs"], float), np.array(pdo["ys"], float)
        if predlim is None:
            if predstyle == "shade":
                s = (xs >= pi_lb) & (xs <= pi_ub)
                ys, xs = ys[s], xs[s]
        else:
            if len(predlim) != 2:
                raise ValueError("Argument 'predlim' must be of length 2.")
            pl = np.asarray(predlim, float)
            if kind:
                pl = _predlim_inverse(kind, pl)
            with np.errstate(invalid="ignore"):
                s = (xs > pl[0]) & (xs < pl[1])
            ys, xs = ys[s], xs[s]

    with np.errstate(invalid="ignore"):
        sel_l0 = xs < tail0
        sel_g0 = xs > tail0
    if kind:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            xs = np.array([np.nan if np.isnan(v) else float(transf(float(v))) for v in xs])
        with np.errstate(all="ignore"):
            x_lo, x_hi = 0.01, 0.99
            if kind == 1:
                ys = ys / xs
                x_hi = np.inf
            elif kind in (2, 3):
                ys = ys / (1 - xs ** 2)
                x_lo = -0.99
            elif kind in (4, 5):
                ys = ys / (xs * (1 - xs))
            elif kind == 6:
                ys = ys / (2 * np.sqrt(xs * (1 - xs)))
            elif kind in (7, 8):
                ys = ys / stats.norm.pdf(stats.norm.ppf(xs))
            elif kind == 9:
                ys = ys / (3 * (1 - xs) ** (2.0 / 3))
            else:
                ys = ys / (1 - xs)
        if predlim is None:
            with np.errstate(invalid="ignore"):
                sel = (xs > x_lo) & (xs < x_hi)
            sel_l0, sel_g0, ys, xs = sel_l0[sel], sel_g0[sel], ys[sel], xs[sel]

    if predstyle == "shade":
        intensity = 1 - (ys - ys.min()) / (ys.max() - ys.min())
        sel = (xs >= alim[0]) & (xs <= alim[1])
        if olim is not None:
            sel = sel & (xs > olim[0]) & (xs < olim[1])
        ys, xs, intensity = ys[sel], xs[sel], intensity[sel]
        m = color_ramp([col[1], col[2]], intensity)
        rectcol = np.array([rgb_255(*r) for r in m], dtype=object)
        tr.rect(xs[1:], rowy - barheight, xs[:-1], rowy + barheight, col=rectcol, border=rectcol)
        return
    ys = ys / np.max(ys)
    sel = (ys > 0.005) if predlim is None else np.ones(len(ys), bool)
    ys = ys * efac4
    sel = sel & (xs >= alim[0]) & (xs <= alim[1])
    if olim is not None:
        sel = sel & (xs > olim[0]) & (xs < olim[1])
    if np.isnan(tail0):
        # R: an unparsable predtail gives NA, so xs[NA & sel] is NA at every selected position
        m = int(sel.sum())
        xl0 = xg0 = yl0 = yg0 = np.full(m, np.nan)
    else:
        xl0, xg0 = xs[sel_l0 & sel], xs[sel_g0 & sel]
        yl0, yg0 = ys[sel_l0 & sel], ys[sel_g0 & sel]
    xs, ys = xs[sel], ys[sel]
    ys = ys + drow
    yl0, yg0 = yl0 + drow, yg0 + drow

    def _isna(c):
        return c is NA or c is None or (isinstance(c, float) and np.isnan(c))

    def _bd(c):
        return NA if _isna(c) else border[1]

    c3, c4 = col[2], col[3]
    first, second = ((xg0, yg0, c4), (xl0, yl0, c3)) if lower_tail else ((xg0, yg0, c3), (xl0, yl0, c4))
    tr.polygon(x=np.r_[first[0], first[0][::-1]], y=np.r_[first[1], np.full(len(first[1]), drow)], col=first[2],
               border=_bd(first[2]))
    tr.polygon(x=np.r_[second[0], second[0][::-1]], y=np.r_[second[1], np.full(len(second[1]), drow)], col=second[2],
               border=_bd(second[2]))
    for lo_side in (True, False):
        s = (xs <= pi_lb) if lo_side else (xs >= pi_ub)
        tr.polygon(x=np.r_[xs[s], xs[s][::-1]], y=np.r_[ys[s], np.full(int(s.sum()), drow)], col=col[1],
                   border=_bd(col[1]))
    tr.lines(xs, np.full(len(ys), drow), col=border[1])
    tr.lines(xs, ys, col=border[1])


# ---------------------------------------------------------------------------
# fonts (forest.rma / forest.default / forest.cumul.rma / addpoly.default)
# ---------------------------------------------------------------------------

# Height of "M" in em for the font families of R's pdf() and postscript() devices (plain, bold, italic, bold
# italic), which is what strheight() returns there for a one-line string.
_M_HEIGHT = {"helvetica": (0.718, 0.718, 0.718, 0.718), "times": (0.662, 0.676, 0.653, 0.669),
             "courier": (0.562, 0.562, 0.562, 0.562), "palatino": (0.692, 0.681, 0.692, 0.681),
             "avantgarde": (0.740, 0.740, 0.740, 0.740), "bookman": (0.681, 0.681, 0.681, 0.681),
             "newcenturyschoolbook": (0.722, 0.722, 0.722, 0.722), "helvetica-narrow": (0.718, 0.718, 0.718, 0.718)}
_FAMILY_ALIAS = {"": "helvetica", "sans": "helvetica", "serif": "times", "mono": "courier"}


def strheight_em(family="", font=1):
    """R: strheight("O", units="inches") * 72 / pointsize on the pdf device for par(family=, font=).  A family the
    pdf device does not know gets the value of the default family (Helvetica)."""
    key = str(family).lower()
    key = _FAMILY_ALIAS.get(key, key)
    font = int(font) if int(font) in (1, 2, 3, 4) else 1
    return _M_HEIGHT.get(key, _M_HEIGHT["helvetica"])[font - 1]


def process_fonts(fonts, n, family=""):
    """R: the 'fonts' argument of forest() (n = 3: study labels, annotations, 'ilab') and addpoly() (n = 2).

    R takes a character vector of font families or a named vector whose names are the families and whose values are
    the font faces (1 plain, 2 bold, 3 italic, 4 bold italic).  Here: a string, a sequence of strings, a dict
    ``{family: face}`` or a sequence of ``(family, face)`` pairs.  ``None`` keeps the current family (``family``)
    with face 1, as R does.  Returns a list of n ``(family, face)`` pairs."""
    if fonts is None:
        return [(family, 1)] * n
    if isinstance(fonts, str):
        out = [(fonts, 1)]
    elif isinstance(fonts, dict):
        out = [(str(f), int(v)) for f, v in fonts.items()]
    else:
        out = [(f, 1) if isinstance(f, str) else (str(f[0]), int(f[1])) for f in fonts]
    if len(out) == 1:
        out = out * n
    if n == 3 and len(out) == 2:
        out = out + [out[0]]
    return out
