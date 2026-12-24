# SPDX-License-Identifier: GPL-2.0-or-later
#
# Recording helper for the Python version of the plot functions of the R package 'metafor' 5.3-4
# (pinned commit 0031b3e).  Original R code Copyright (C) Wolfgang Viechtbauer; same licence
# (GPL-2.0-or-later).  The recorded primitives (plot, points, lines, ...) are R's own graphics
# primitives; the R-side oracle (the R trace library script) records the same calls from real R.
"""Trace recorder.

Every translated plot function calls the methods of a :class:`Trace` in the order R calls its graphics
primitives.  A record is ``{"fn": name, "args": {R argument name: value}}`` (``plot`` records also
carry ``"usr"``).  Positional arguments are mapped to R's formal names (``points(x, y)``,
``segments(x0, y0, x1, y1)``, ``text(x, y, labels)``, ...) exactly as the oracle does.  Argument names
with a dot in R (``cex.lab``) are written with an underscore in Python (``cex_lab``) and stored with
the dot.  ``NA`` is the R missing value inside character/mixed vectors; ``None`` is R's NULL.
"""

import math

import numpy as np

from ._plot_utils import coladj_light


class _NAType:
    """R's NA for non-numeric slots (numeric vectors simply use ``nan``)."""

    _inst = None

    def __new__(cls):
        if cls._inst is None:
            cls._inst = super().__new__(cls)
        return cls._inst

    def __repr__(self):
        return "NA"

    def __bool__(self):
        raise TypeError("NA has no truth value")


NA = _NAType()

# formal argument names of the primitives (same table as the R trace library script)
FORM = dict(plot=("x", "y"), points=("x", "y"), lines=("x", "y"), segments=("x0", "y0", "x1", "y1"),
            text=("x", "y", "labels"), polygon=("x", "y"), axis=("side", "at", "labels"), abline=("a", "b"),
            arrows=("x0", "y0", "x1", "y1"), rect=("xleft", "ybottom", "xright", "ytop"),
            mtext=("text", "side", "line"), title=("main", "sub", "xlab", "ylab"),
            legend=("x", "y", "legend"), rug=("x",), box=(), grid=("nx", "ny"), contour=("x", "y", "z"),
            image=("x", "y", "z"), hist=("x",), curve=("expr", "from", "to"), symbols=("x", "y"),
            layout=("mat",), qqline=("y",), qqnorm=("y",), lowess=("x", "y"), density=("x",))

_TEXT_FNS = ("text", "mtext", "axis", "title", "legend")     # primitives that draw text in the current font


# ---------------------------------------------------------------------------
# small R helpers shared by the translated plot functions
# ---------------------------------------------------------------------------

def rseq(a, b, n):
    """R: seq(a, b, length.out=n) (from + i*by, last element exactly b)."""
    n = int(n)
    if not math.isfinite(a):   # R: seq.default() stops for a missing or infinite end point
        raise ValueError("'from' must be a finite number")
    if not math.isfinite(b):
        raise ValueError("'to' must be a finite number")
    if n == 1:
        return np.array([float(a)])
    by = (b - a) / (n - 1)
    out = a + np.arange(n) * by
    if n > 1:
        out[0] = a
        out[-1] = b
    return out


def ppoints(n):
    """R: ppoints(n)."""
    a = 3 / 8 if n <= 10 else 1 / 2
    return (np.arange(1, n + 1) - a) / (n + 1 - 2 * a)


def r_order(x, decreasing=False):
    """R: order(x, decreasing=) (stable, also for ties when decreasing); returns 0-based indices."""
    x = np.asarray(x, float)
    return np.argsort(-x if decreasing else x, kind="stable")


def r_rank(x):
    """R: rank(x) (ties.method='average')."""
    from scipy.stats import rankdata
    return rankdata(np.asarray(x, float), method="average")


def r_pretty_ge(lo, hi, ndiv=5):
    """R's GEPretty() (graphics engine; R_pretty with min_n=1, shrink_sml=0.25, high_u_fact=(.8, 1.7, 1.125),
    eps_correction=2): returns (ns*unit, nu*unit, ndiv) as stored in par("xaxp") / par("yaxp")."""
    h, h5, f_min = 0.8, 1.7, 1.125
    dbl_eps = np.finfo(float).eps
    dbl_min = np.finfo(float).tiny
    rounding_eps = 1e-10
    lo, hi = float(lo), float(hi)
    dx = hi - lo
    if dx == 0 and hi == 0:
        cell = 1.0
        i_small = True
    else:
        cell = max(abs(lo), abs(hi))
        U = 1 + (1 / (1 + h) if h5 >= 1.5 * h + 0.5 else 1.5 / (1 + h5))
        U *= max(1, ndiv) * dbl_eps
        i_small = dx < cell * U * 3
    if i_small:
        if cell > 10:
            cell = 9 + cell / 10
        cell *= 0.25
    else:
        cell = dx
        if ndiv > 1:
            cell /= ndiv
    subsmall = f_min * dbl_min
    if cell < subsmall:
        cell = subsmall
    base = 10.0 ** math.floor(math.log10(cell))
    unit = base
    if 2 * base - cell < h * (cell - unit):
        unit = 2 * base
        if 5 * base - cell < h5 * (cell - unit):
            unit = 5 * base
            if 10 * base - cell < h * (cell - unit):
                unit = 10 * base
    ns = math.floor(lo / unit + rounding_eps)
    nu = math.ceil(hi / unit - rounding_eps)
    lo2 = lo * (1 - dbl_eps) if lo != 0 else -dbl_min   # eps_correction = 2: always applied
    hi2 = hi * (1 + dbl_eps) if hi != 0 else dbl_min
    while ns * unit > lo2 + rounding_eps * unit:
        ns -= 1
    while nu * unit < hi2 - rounding_eps * unit:
        nu += 1
    k = int(0.5 + nu - ns)
    min_n = 1
    if k < min_n:
        k = min_n - k
        if ns >= 0:
            nu += k // 2
            ns -= k // 2 + k % 2
        else:
            ns -= k // 2
            nu += k // 2 + k % 2
        nd = min_n
    else:
        nd = k
    # GEPretty()'s own adjustment
    if nu >= ns + 1:
        mod = 0
        if ns * unit < lo - rounding_eps * unit:
            ns += 1
            mod += 1
        if nu > ns + 1 and nu * unit > hi + rounding_eps * unit:
            nu -= 1
            mod += 1
        if mod:
            nd = int(nu - ns)
    return ns * unit, nu * unit, nd


def ax_ticks(lo, hi, n=5):
    """R: axTicks(side) for a linear axis whose par("usr") range is (lo, hi) (par("lab")[1] = 5)."""
    a, b, nd = r_pretty_ge(min(lo, hi), max(lo, hi), n)
    r = rseq(a, b, nd + 1)
    big_n = 100 * max(1, int(nd))
    r[np.abs(r) < abs(b / big_n - a / big_n)] = 0.0     # R: ticks within rounding error of 0 are set to 0
    return r


def usr_from_lim(lim, style="r"):
    """par("usr") for one axis after plot.window(): lim extended by 4% for xaxs/yaxs 'r' (the default)."""
    lo, hi = float(lim[0]), float(lim[1])
    if lo == hi:   # R's GScale: degenerate range
        d = 0.4 * abs(lo) if lo != 0 else 1.0
        lo, hi = lo - d, hi + d
    if style == "i":
        return lo, hi
    d = 0.04 * (hi - lo)
    return lo - d, hi + d


def rng(x):
    """R: range(x, na.rm=TRUE)."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    return float(x.min()), float(x.max())


def fmtx(x, digits, drop0ifint=False):
    """R: fmtx() -> formatC(x, format='f', digits=, drop0trailing=drop0ifint) (NA gives 'NA').  As in R, trailing
    zeros are dropped only when ``digits`` is an integer (R 2L, Python int), not for a double (Python float)."""
    out = []
    for v in np.atleast_1d(np.asarray(x, dtype=float)):
        if np.isnan(v):
            out.append("NA")
            continue
        s = "%.*f" % (int(digits), v)
        if drop0ifint and isinstance(digits, (int, np.integer)) and not isinstance(digits, bool) and "." in s:
            s = s.rstrip("0").rstrip(".")
        out.append(s)
    return np.array(out, dtype=object)


def fchar(f):
    """R: deparse(transf) for the label logic: 'FALSE' for no function, else the function's name."""
    if f is None or f is False:
        return "FALSE"
    if callable(f):
        return getattr(f, "__name__", "function")
    return "FALSE"


# R's .setlab() (misc.func.hidden.r): per measure the short and the long label, and for each back-transformation that R
# recognises (family, short label, long label for transf=, long label for atransf=). R's plotmath labels are plain text here.
_BACK_FUNS = {
    "exp": {"exp", "transf_exp_int"}, "ztor": {"tanh", "transf_ztor", "transf_ztor_int"}, "ztor2": {"transf_ztor2"},
    "ilogit": {"transf_ilogit", "transf_ilogit_int", "plogis", "expit"},
    "iprobit": {"transf_iprobit", "transf_iprobit_int", "pnorm"}, "iarcsin": {"transf_iarcsin", "transf_iarcsin_int"},
    "ipft": {"transf_ipft_hm"}, "isqrt": {"transf_isqrt"}, "iahw": {"transf_iahw", "transf_iahw_int"},
    "iabt": {"transf_iabt", "transf_iabt_int"}}
_LABELS = {}
for _ms, _short, _long, _back in (
    ("RR MPRR", "Log[RR]", "Log Risk Ratio",
     [("exp", "Risk Ratio", "Risk Ratio", "Risk Ratio (log scale)")]),
    ("OR PETO D2OR D2ORN D2ORL MPOR MPORC MPPETO MPORM", "Log[OR]", "Log Odds Ratio",
     [("exp", "Odds Ratio", "Odds Ratio", "Odds Ratio (log scale)")]),
    ("RD MPRD", "Risk Difference", "Risk Difference",
     []),
    ("AS", "Arcsine RD", "Arcsine Transformed Risk Difference",
     []),
    ("PHI", "Phi", "Phi Coefficient",
     []),
    ("ZPHI", "Fisher's z[phi]", "Fisher's z Transformed Phi Coefficient",
     [("ztor", "Phi", "Phi Coefficient", "Phi Coefficient")]),
    ("YUQ", "Yule's Q", "Yule's Q",
     []),
    ("YUY", "Yule's Y", "Yule's Y",
     []),
    ("IRR", "Log[IRR]", "Log Incidence Rate Ratio",
     [("exp", "Rate Ratio", "Incidence Rate Ratio", "Incidence Rate Ratio (log scale)")]),
    ("IRD", "IRD", "Incidence Rate Difference",
     []),
    ("IRSD", "IRSD", "Square Root Transformed Incidence Rate Difference",
     []),
    ("MD", "MD", "Mean Difference",
     []),
    ("POMPMD", "POMPMD", "POMP Mean Difference",
     []),
    ("SMD SMDH SMD1 SMD1H PBIT OR2D OR2DN OR2DL", "SMD", "Standardized Mean Difference",
     []),
    ("ROM ROMC", "Log[RoM]", "Log Ratio of Means",
     [("exp", "Ratio of Means", "Ratio of Means", "Ratio of Means (log scale)")]),
    ("RPB", "Correlation", "Point-Biserial Correlation Coefficient",
     []),
    ("ZPB", "Fisher's z[phi]", "Fisher's z Transformed Point-Biserial Correlation Coefficient",
     [("ztor", "Correlation", "Point-Biserial Correlation Coefficient", "Point-Biserial Correlation Coefficient")]),
    ("VR VRC", "Log[VR]", "Log Variability Ratio",
     [("exp", "VR", "Variability Ratio", "Variability Ratio (log scale)")]),
    ("CVR CVRC", "Log[CVR]", "Log Coefficient of Variation Ratio",
     [("exp", "CVR", "Coefficient of Variation Ratio", "Coefficient of Variation Ratio (log scale)")]),
    ("COR UCOR RTET RBIS", "Correlation", "Correlation Coefficient",
     []),
    ("ZCOR ZTET ZBIS", "Fisher's z[r]", "Fisher's z Transformed Correlation Coefficient",
     [("ztor", "Correlation", "Correlation Coefficient", "Correlation Coefficient")]),
    ("PCOR", "Correlation", "Partial Correlation Coefficient",
     []),
    ("ZPCOR", "Fisher's z[r]", "Fisher's z Transformed Partial Correlation Coefficient",
     [("ztor", "Correlation", "Partial Correlation Coefficient", "Partial Correlation Coefficient")]),
    ("SPCOR", "Correlation", "Semi-Partial Correlation Coefficient",
     []),
    ("ZSPCOR", "Fisher's z[r]", "Fisher's z Transformed Semi-Partial Correlation Coefficient",
     [("ztor", "Correlation", "Semi-Partial Correlation Coefficient", "Semi-Partial Correlation Coefficient")]),
    ("R2 R2F", "R²", "Coefficient of Determination",
     []),
    ("ZR2 ZR2F", "z[R²]", "z Transformed Coefficient of Determination",
     [("ztor2", "R²", "Coefficient of Determination", "Coefficient of Determination")]),
    ("PR", "Proportion", "Proportion",
     []),
    ("PLN", "Log[Pr]", "Log Proportion",
     [("exp", "Proportion", "Proportion", "Proportion (log scale)")]),
    ("PLO", "Log[Odds]", "Log Odds",
     [("ilogit", "Proportion", "Proportion", "Proportion (logit scale)"), ("exp", "Odds", "Odds", "Odds (log scale)")]),
    ("PRZ", "Phi^-1(p)", "Probit Transformed Proportion",
     [("iprobit", "Proportion", "Proportion", "Proportion (probit scale)")]),
    ("PAS", "arcsin(sqrt(p))", "Arcsine Transformed Proportion",
     [("iarcsin", "Proportion", "Proportion", "Proportion (arcsine scale)")]),
    ("PFT", "PFT", "Double Arcsine Transformed Proportion",
     [("ipft", "Proportion", "Proportion", "Proportion")]),
    ("IR", "Rate", "Incidence Rate",
     []),
    ("IRLN", "Log[IR]", "Log Incidence Rate",
     [("exp", "Rate", "Incidence Rate", "Incidence Rate (log scale)")]),
    ("IRS", "Sqrt[IR]", "Square Root Transformed Incidence Rate",
     [("isqrt", "Rate", "Incidence Rate", "Incidence Rate (square root scale)")]),
    ("IRFT", "IRFT", "Freeman-Tukey Transformed Incidence Rate",
     []),
    ("MN", "Mean", "Mean",
     []),
    ("POMPMN", "POMP Mean", "POMP Mean",
     []),
    ("SMN", "Std. Mean", "Standardized Mean",
     []),
    ("MNLN", "Log[Mean]", "Log Mean",
     [("exp", "Mean", "Mean", "Mean (log scale)")]),
    ("SDLN", "Log[SD]", "Log Standard Deviation",
     [("exp", "SD", "Standard Deviation", "Standard Deviation (log scale)")]),
    ("CVLN", "Log[CV]", "Log Coefficient of Variation",
     [("exp", "CV", "Coefficient of Variation", "Coefficient of Variation (log scale)")]),
    ("MC", "Mean Change", "Mean Change",
     []),
    ("POMPMC", "POMPMC", "POMP Mean Change",
     []),
    ("SMCC SMCR SMCRH SMCRP SMCRPH", "SMC", "Standardized Mean Change",
     []),
    ("ARAW", "Alpha", "Cronbach's alpha",
     []),
    ("AHW", "Alpha[HW]", "Transformed Cronbach's alpha",
     [("iahw", "Alpha", "Cronbach's alpha", "Cronbach's alpha")]),
    ("ABT", "Alpha[B]", "Transformed Cronbach's alpha",
     [("iabt", "Alpha", "Cronbach's alpha", "Cronbach's alpha")]),
    ("REH", "Log[REH]", "Log Relative Excess Heterozygosity",
     [("exp", "REH", "Relative Excess Heterozygosity", "Relative Excess Heterozygosity (log scale)")]),
    ("CLES CLESN CLESCN", "CLES", "Common Language Effect Size",
     []),
    ("AUC AUCN AUCCN", "AUC", "Area under the Curve",
     []),
    ("HR", "Log[HR]", "Log Hazard Ratio",
     [("exp", "HR", "Hazard Ratio", "Hazard Ratio (log scale)")]),
    ("HD", "HD", "Hazard Difference",
     []),
):
    for _m in _ms.split():
        _LABELS[_m] = (_short, _long, _back)


def setlab(measure, transf_char, atransf_char, gentype, short=False):
    """R: .setlab(). The axis label (or, with short=True, the column header) of a measure; a measure that R does not
    label gets the generic label."""
    lab = {1: "Observed Outcome", 2: "Overall Estimate", 3: "Estimate"}[gentype]
    if measure not in _LABELS:
        return lab
    sh, lg, back = _LABELS[measure]
    if transf_char == "FALSE" and atransf_char == "FALSE":
        return sh if short else lg
    if not short:
        lab = lg if lg.startswith("Transformed ") else "Transformed " + lg
    for fam, bshort, blong, ascale in back:
        if atransf_char in _BACK_FUNS[fam]:
            lab = bshort if short else ascale
        if transf_char in _BACK_FUNS[fam]:
            lab = bshort if short else blong
    return lab


# ---------------------------------------------------------------------------
# the recorder
# ---------------------------------------------------------------------------

def _norm_key(k):
    return k.replace("_", ".")


_DOTS_FNS = ("plot", "abline", "segments", "polygon", "text", "axis", "mtext", "points", "lines", "rect", "arrows")


class Trace:
    """Ordered list of recorded graphics-primitive calls (see the module docstring)."""

    def __init__(self):
        self.records = []
        self.usr = None
        self.xpd = False   # R: par(xpd=TRUE) (draw outside the plot region); marked on the records, not compared
        self.family = ""   # R: par("family") and par("font"); text-like records carry them when not the default
        self.font = 1
        self.dots = None   # R: the '...' that a function hands to every drawing call (forest, radial); set by the caller
        self.dots_skip = ()

    # list-like access ------------------------------------------------------
    def __len__(self):
        return len(self.records)

    def __iter__(self):
        return iter(self.records)

    def __getitem__(self, i):
        return self.records[i]

    def fns(self):
        return [r["fn"] for r in self.records]

    # recording ---------------------------------------------------------------
    def _add(self, fn, pos, kw):
        kw = {_norm_key(k): v for k, v in kw.items()}
        free = [f for f in FORM[fn] if f not in kw]
        args = {}
        for i, v in enumerate(pos):
            args[free[i]] = v
        args.update(kw)
        if self.dots and fn not in self.dots_skip and fn in _DOTS_FNS:
            for k, v in self.dots.items():
                args.setdefault(_norm_key(k), v)
        rec = {"fn": fn, "args": args}
        if self.xpd:
            rec["xpd"] = True
        if fn in _TEXT_FNS and (self.family != "" or self.font != 1):
            rec["par"] = {"family": self.family, "font": self.font}
        self.records.append(rec)
        return rec

    def set_font(self, family="", font=1):
        """R: par(family=, font=): the family and face (1 plain, 2 bold, 3 italic, 4 bold italic) of later text."""
        self.family, self.font = str(family), int(font)

    def plot(self, *pos, **kw):
        rec = self._add("plot", pos, kw)
        a = rec["args"]
        xlim = a.get("xlim")
        ylim = a.get("ylim")
        if xlim is None and a.get("x") is not None and not np.all(np.isnan(np.asarray(a["x"], float))):
            xlim = rng(a["x"])
        if ylim is None and a.get("y") is not None and not np.all(np.isnan(np.asarray(a["y"], float))):
            ylim = rng(a["y"])
        if xlim is None or ylim is None:
            raise ValueError("plot(): need xlim and ylim (or x and y) to determine par('usr').")
        for nm, lim in (("xlim", xlim), ("ylim", ylim)):   # R: plot.window()
            if not np.all(np.isfinite(np.asarray(lim, float))):
                raise ValueError("need finite '%s' values" % nm)
        logax = a.get("log") or ""
        if "x" in logax:
            xlim = [math.log10(v) for v in xlim]
        if "y" in logax:
            ylim = [math.log10(v) for v in ylim]
        ux = usr_from_lim(xlim, a.get("xaxs", "r"))
        uy = usr_from_lim(ylim, a.get("yaxs", "r"))
        self.usr = [ux[0], ux[1], uy[0], uy[1]]
        rec["usr"] = list(self.usr)
        return rec

    def legend(self, *pos, **kw):
        """R: legend(x, y, legend, ...).  A character ``x`` is a position keyword and goes through
        match.arg() (partial matching, as in R), so legend="oops" stops with R's message."""
        x = pos[0] if pos else kw.get("x")
        if isinstance(x, str) or (isinstance(x, (list, tuple, np.ndarray)) and len(x) > 0
                                  and all(isinstance(v, str) for v in x)):
            if not isinstance(x, str):
                if len(x) > 1:
                    raise ValueError("'arg' must be of length 1")
                x = x[0]
            from ._rhelp import match_arg
            match_arg(x, ["bottomright", "bottom", "bottomleft", "left", "topleft", "top", "topright", "right",
                          "center"])
        return self._add("legend", pos, kw)

    def qqnorm(self, y, **kw):
        """R: qqnorm(y, ...) (draws via plot.default): x = qnorm(ppoints(n))[order(order(y))]."""
        from scipy.stats import norm
        rec = self._add("qqnorm", (y,), kw)
        y = np.asarray(y, float)
        n = int(np.sum(~np.isnan(y)))
        if n == 0:   # R: qqnorm.default()
            raise ValueError("y is empty or has only NAs")
        x = np.full(len(y), np.nan)
        ok = ~np.isnan(y)
        x[ok] = norm.ppf(ppoints(n))[np.argsort(np.argsort(y[ok], kind="stable"), kind="stable")]
        ux = usr_from_lim(rng(x))
        uy = usr_from_lim(rng(y))
        self.usr = [ux[0], ux[1], uy[0], uy[1]]
        rec["usr"] = list(self.usr)
        rec["ret"] = {"x": x, "y": y}
        return {"x": x, "y": y}

    def hist(self, x, **kw):
        """R: hist(x, breaks=, plot=FALSE): records the call and R's histogram (breaks, counts, density)."""
        from .r_graphics_funs import r_hist
        rec = self._add("hist", (x,), kw)
        h = r_hist(x, kw.get("breaks", "Sturges"))
        rec["ret"] = {"breaks": h["breaks"], "counts": h["counts"], "density": h["density"], "x": None,
                      "y": None, "bw": None}
        return h

    def density(self, x, **kw):
        """R: density(x, adjust=, na.rm=TRUE): records the call and R's kernel density estimate."""
        from .r_graphics_funs import r_density
        rec = self._add("density", (x,), kw)
        d = r_density(x, adjust=kw.get("adjust", 1))
        rec["ret"] = {"breaks": None, "counts": None, "density": None, "x": d["x"], "y": d["y"], "bw": d["bw"]}
        return d

    def to_json(self):
        return [{k: _enc(v) for k, v in r.items()} for r in self.records]


def _make(fn):
    def method(self, *pos, **kw):
        return self._add(fn, pos, kw)
    method.__name__ = fn
    return method


for _fn in FORM:
    if not hasattr(Trace, _fn):
        setattr(Trace, _fn, _make(_fn))


def _enc(v):
    """JSON-ready copy in the oracle's schema (NA/NaN/Inf become strings, numpy becomes lists)."""
    if v is None:
        return None
    if v is NA:
        return "NA"
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if math.isnan(v):
            return "NA"
        if math.isinf(v):
            return "Inf" if v > 0 else "-Inf"
        return v
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        return {str(k): _enc(x) for k, x in v.items()}
    if callable(v):
        return "<function>"
    if isinstance(v, np.ndarray):
        if v.ndim > 1:
            v = v.ravel(order="F")
        return [_enc(x) for x in v.tolist()]
    if isinstance(v, (list, tuple)):
        return [_enc(x) for x in v]
    return str(v)


def encode(v):
    """Public alias of the oracle-schema encoder (used by the tests to dump translation traces)."""
    return _enc(v)


def coladj(light_value):
    """R: .coladj(par('bg','fg'), dark=, light=light_value) on the default (white) device background."""
    return coladj_light(light_value)
