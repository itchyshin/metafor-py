# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of metafor 5.3-4 (pinned commit 0031b3e) R/mfopt.r (getmfopt, setmfopt) plus the digits override of
# .get.digits() in misc.func.hidden.r.  Original R code Copyright (C) Wolfgang Viechtbauer; GPL-2.0-or-later.
"""Package options: R keeps them in ``options(metafor = list(...))``; here they live in one module-level state.

The state is ``None`` (R: NULL, the initial state), a dict (R: a list) or any other object (R: a non-list value,
which makes setmfopt() fail with "subscript out of bounds" because .get.mstyle() reads getmfopt("style")).
A named numeric vector (digits) is a dict; an unnamed vector a list or tuple.
"""

import math
import numbers
import re

import numpy as np
from scipy import stats

_STATE = {"value": None}

_THEMES = ("default", "light", "dark", "auto", "custom", "default2", "light2", "dark2", "auto2", "custom2")
_DIGIT_NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")
_MISSING = object()


class RSubscriptError(IndexError):
    """R: 'subscript out of bounds'."""


def _reset(value=None):
    """Set the raw option state (test helper; R: options(metafor = value))."""
    _STATE["value"] = value


def getmfopt(x=_MISSING, default=None):
    """R: getmfopt(x, default=NULL).  ``x`` is the option name as a string (R takes the unevaluated symbol)."""
    opt = _STATE["value"]
    if x is not _MISSING:
        if opt is None:
            opt = None
        elif isinstance(opt, dict):
            opt = opt.get(str(x))
        else:
            raise RSubscriptError("subscript out of bounds")
    return default if opt is None else opt


def _is_numeric_vector(v):
    if isinstance(v, bool) or isinstance(v, str):
        return False
    if isinstance(v, numbers.Real):
        return True
    if isinstance(v, dict):
        return all(_is_numeric_vector(e) and not isinstance(e, (list, tuple, dict)) for e in v.values())
    if isinstance(v, (list, tuple)):
        return all(isinstance(e, numbers.Real) and not isinstance(e, bool) for e in v)
    try:
        import numpy as np
        a = np.asarray(v)
        return a.dtype.kind in "iuf"
    except Exception:  # pragma: no cover
        return False


def _is_na(v):
    """NA of the logical type (the port's NA is a NaN with a payload; a bare NaN counts too)."""
    return isinstance(v, (float, np.floating)) and bool(np.isnan(v))


def setmfopt(*unnamed, **newopts):
    """R: setmfopt(...).  Unnamed arguments are ignored (R: names(list(...)) has no entry for them).

    A value of None removes the option (R: ``mfopts[[opt]] <- NULL``)."""
    # .get.mstyle() reads getmfopt("style") first: fails for a non-list option state
    if _STATE["value"] is not None and not isinstance(_STATE["value"], dict):
        raise RSubscriptError("subscript out of bounds")
    if _STATE["value"] is None:
        _STATE["value"] = {"space": True}
    mfopts = dict(_STATE["value"])
    for opt, val in newopts.items():
        if opt == "space" and val is not None and not isinstance(val, bool) and not _is_na(val):
            raise ValueError("'space' must be a logical.")
        if opt == "digits" and val is not None and not _is_numeric_vector(val):
            raise ValueError("'digits' must be a numeric vector.")
        if opt == "style" and val is not None and not isinstance(val, (bool, list, dict, tuple)):
            raise ValueError("'style' must be a list.")
        if opt == "theme" and val is not None:
            if isinstance(val, (list, tuple)) and len(val) != 1:
                raise ValueError("'length = %d' in coercion to 'logical(1)'" % len(val))
            v = val[0] if isinstance(val, (list, tuple)) else val
            if not (isinstance(v, str) and v in _THEMES):
                raise ValueError("'theme' must be either 'default(2)', 'light(2)', 'dark(2)', 'auto(2)', or "
                                 "'custom(2)'.")
        if opt in ("fg", "bg") and val is not None and not isinstance(val, str):
            raise ValueError("'%s' must be a character string." % opt)
        if val is None:
            mfopts.pop(opt, None)
        else:
            mfopts[opt] = val
    _STATE["value"] = mfopts


# ----------------------------------------------------------------------------------------------------------------
# digits (R: .get.digits(digits, xdigits, dmiss))
# ----------------------------------------------------------------------------------------------------------------

def _pmatch(names, target):
    """R pmatch(names, target) for a few names: exact match first, then unique partial match; None otherwise."""
    out = []
    used = set()
    for n in names:
        if n == "":
            out.append(None)
            continue
        hit = [t for t in target if t == n and t not in used]
        if not hit:
            cand = [t for t in target if t.startswith(n) and t not in used]
            hit = cand if len(cand) == 1 else []
        if hit:
            used.add(hit[0])
            out.append(hit[0])
        else:
            out.append(None)
    return out


def _apply_digits(res, d):
    if isinstance(d, dict):
        for key, tgt in zip(list(d), _pmatch(list(d), _DIGIT_NAMES)):
            if tgt is not None:
                res[tgt] = d[key]
    else:
        vals = list(d) if isinstance(d, (list, tuple)) else [d]
        if len(vals) == 1:
            for n in _DIGIT_NAMES:
                res[n] = vals[0]


def get_digits(xdigits=None, digits=None):
    """R: .get.digits(): object digits, then the 'digits' package option, then an explicit digits argument."""
    res = {n: 4 for n in _DIGIT_NAMES}
    if xdigits is not None:
        _apply_digits(res, xdigits)
    o = getmfopt("digits") if isinstance(_STATE["value"], dict) else None
    if o is not None:
        _apply_digits(res, o)
    if digits is not None:
        _apply_digits(res, digits)
    if res["pval"] <= 1:
        res["pval"] = 2
    return res


def space_on():
    """R: .space(): TRUE unless options(metafor=list(space=FALSE))."""
    v = getmfopt("space", default=True) if isinstance(_STATE["value"], (dict, type(None))) else True
    return v is True


# ----------------------------------------------------------------------------------------------------------------
# emmprep (R: emmprep.r; the grid is a quick-and-dirty reference grid, emmeans::qdrg())
# ----------------------------------------------------------------------------------------------------------------

_LOG_MEASURES = ("RR", "OR", "MPORM", "PETO", "MPRR", "MPOR", "MPORC", "MPPETO", "IRR", "ROM", "D2OR", "D2ORL",
                 "D2ORN", "VR", "CVR", "PLN", "IRLN", "MNLN", "SDLN", "CVLN", "ROMC", "VRC", "CVRC", "REH", "HR")


class EmmGrid:
    """What emmprep() hands to emmeans(): coefficients, var-cov matrix, df, sigma, transformation, formula, data.

    Ported: emmeans(spec) for ``~1``, factors and covariates (marginal means: equal weights over the factor levels,
    covariates at their mean), type "link" and "response" (log, logit).  Not ported: pairs(), contrast(),
    joint_tests(), regrid(), emtrends(), bias adjustment with sigma, ``at`` (also ignored by emmeans() on a grid)."""

    class_name = "emmGrid"

    def __init__(self, bhat, V, df, sigma, tran, formula, data, names):
        self.bhat, self.V, self.df, self.sigma, self.tran = bhat, V, df, sigma, tran
        self.formula, self.data, self.names = formula, data, names

    @property
    def dfargs(self):
        return self.df

    def emmeans(self, spec="1", type="link", level=0.95):
        import itertools
        from scipy import stats
        from .w2_formula import model_matrix
        data = self.data
        rhs = self.formula
        vars_ = []
        for tok in re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", rhs.replace("~", " ")):
            if tok in data and tok not in vars_:
                vars_.append(tok)
        fac = [v for v in vars_ if np.asarray(data[v]).dtype.kind in "OUS"]
        num = [v for v in vars_ if v not in fac]
        levels = {v: sorted(set(np.asarray(data[v], dtype=object).tolist())) for v in fac}
        combos = list(itertools.product(*[levels[v] for v in fac])) if fac else [()]
        k = len(combos)
        grid = {v: np.array([c[i] for c in combos], dtype=object) for i, v in enumerate(fac)}
        means = {v: float(np.nanmean(np.asarray(data[v], dtype=float))) for v in num}
        for v in num:
            grid[v] = np.full(k, means[v])
        X, nm = model_matrix(rhs.replace("~", "").strip() if False else rhs, grid, k)
        spec_vars = [t for t in re.findall(r"[A-Za-z_.][A-Za-z0-9_.]*", spec)] if spec.strip() not in ("1", "") else []
        sfac = [v for v in spec_vars if v in fac]
        snum = [v for v in spec_vars if v in num]
        keys = [tuple(c[fac.index(v)] for v in sfac) for c in combos]
        order = sorted(set(keys), key=lambda t: tuple(levels[v].index(z) for v, z in zip(sfac, t)))
        rows, cols = [], {v: [] for v in spec_vars}
        L = []
        for key in order:
            idx = [i for i, kk in enumerate(keys) if kk == key]
            L.append(X[idx].mean(axis=0))
            for v, z in zip(sfac, key):
                cols[v].append(z)
            for v in snum:
                cols[v].append(means[v])
        L = np.array(L)
        b = np.array([self.bhat[n] for n in self.names])
        est = L @ b
        se = np.sqrt(np.einsum("ij,jk,ik->i", L, self.V, L))
        dfv = self.df
        crit = stats.norm.isf((1 - level) / 2) if not np.isfinite(dfv) else stats.t.isf((1 - level) / 2, dfv)
        lo, hi = est - crit * se, est + crit * se
        label = "emmean"
        if type == "response" and self.tran in ("log", "logit"):
            label = "response"
            if self.tran == "log":
                e = np.exp(est)
                se, lo, hi, est = e * se, np.exp(lo), np.exp(hi), e
            else:
                f = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731
                e = f(est)
                se, lo, hi, est = e * (1 - e) * se, f(lo), f(hi), e
        out = dict(cols)
        if not spec_vars:
            out["1"] = ["overall"] * len(est)
        out[label] = est
        out["SE"] = se
        out["df"] = np.full(len(est), dfv if np.isfinite(dfv) else np.nan)
        lo_n, hi_n = ("asymp.LCL", "asymp.UCL") if not np.isfinite(dfv) else ("lower.CL", "upper.CL")
        out[lo_n], out[hi_n] = lo, hi
        return out


def _deparse_formula(f):
    s = str(f).strip().lstrip("~").strip()
    s = re.sub(r"\s*([+*:\-])\s*", r" \1 ", s)
    return "~" + s


def emmprep(x, verbose=False, file=None, **ddd):
    """R: emmprep(x, verbose=FALSE, ...)  (``data``, ``df``, ``sigma``, ``tran`` may be given via ...)."""
    import sys
    from .rma_uni import RmaUni
    from .rma_glmm import RmaGlmm
    from .uni_methods import _is_rma  # noqa: F401
    if not isinstance(x, (RmaUni, RmaGlmm)) and not hasattr(x, "beta_names"):
        raise TypeError("Argument 'x' must be an object of class \"rma\".")
    out = file or sys.stdout
    cna = getattr(x, "coef_na", None)
    if cna is not None and np.any(cna):
        raise ValueError("Cannot use function when some redundant predictors were dropped from the model.")
    formula = getattr(x, "formula_mods", None)
    if formula is None and x.int_only:
        formula = "~1"
    if formula is None:
        raise ValueError("Cannot use function when model was fitted without a formula specification.")
    formula = _deparse_formula(formula) if formula != "~1" else "~1"
    sp = "\n" if space_on() else ""
    if verbose:
        out.write(sp)
        out.write("Extracted formula:  ~ %s \n" % formula.lstrip("~").strip() if formula != "~1" else "Extracted formula:  ~ 1 \n")
    names = [n.replace("intrcpt", "(Intercept)") for n in x.beta_names]
    b = np.asarray(x.beta, float).ravel()
    bhat = dict(zip(names, b))
    V = np.asarray(x.vb, float)
    dat = ddd.pop("data", None)
    if dat is None:
        dat = getattr(x, "data", None)
        if dat is None:
            raise ValueError("Cannot use function when the model object does not contain the original data.")
        sub = getattr(x, "subset", None)
        if sub is not None:
            sub = np.asarray(sub)
            dat = {k: np.asarray(v)[sub] for k, v in dat.items()}
        nn = getattr(x, "not_na", None)
        if nn is not None:
            nn = np.asarray(nn, bool)
            dat = {k: np.asarray(v)[nn] for k, v in dat.items()}
    df = ddd.pop("df", None)
    if df is None:
        ddf = np.atleast_1d(np.asarray(x.ddf, float))
        df = np.inf if np.isnan(ddf[0]) else float(np.min(ddf))
    if verbose and np.isfinite(df):
        out.write("Degrees of freedom: %s \n" % repr(round(df, 2)).rstrip("0").rstrip(".") if False else
                  "Degrees of freedom: %s \n" % ("%g" % round(df, 2)))
    sigma = ddd.pop("sigma", None)
    if sigma is None:
        sigma = math.sqrt(float(np.atleast_1d(x.tau2)[0])) if hasattr(x, "tau2") else float("nan")
    if verbose and not math.isnan(sigma) and x.method not in ("FE", "EE", "CE"):
        out.write("Value of tau^2:     %s \n" % ("%g" % round(sigma ** 2, 4)))
    if math.isnan(sigma):
        sigma = 0.0
    tran = ddd.pop("tran", None)
    if tran is None:
        if x.measure in _LOG_MEASURES:
            tran = "log"
        elif x.measure == "PLO":
            tran = "logit"
        elif x.measure == "PRZ":
            tran = "probit"
        elif x.measure == "IRS":
            tran = "sqrt"
        if verbose and tran is not None:
            out.write("Transformation:     %s\n" % tran)
    elif verbose:
        out.write("Transformation:     %s \n" % tran)
    if verbose:
        out.write(sp)
    return EmmGrid(bhat, V, df, sigma, tran, formula, dat, names)


# ----------------------------------------------------------------------------------------------------------------
# reporter (R: reporter.rma.uni.r).  Ported: the argument checks and their messages, the file names, and the
# generated R Markdown text (header, setup chunk, methods, results, notes, references, footnote), line for line.
# NOT ported: rendering with rmarkdown/pandoc to html/pdf/docx, copying references.bib and apa.csl (they ship with R's
# metafor, not with this package), saving the model to .rdata, opening the report in a browser, the pdflatex warning,
# and the progress messages of verbose=TRUE.  The two plot chunks are written as text only (no figures).
# ----------------------------------------------------------------------------------------------------------------

_REP_TAU2 = {"FE": "", "HS": "Hunter-Schmidt", "HSk": "k-corrected Hunter-Schmidt", "HE": "Hedges'",
             "DL": "DerSimonian-Laird", "GENQ": "generalized Q-statistic",
             "GENQM": "(median-unbiased) generalized Q-statistic", "SJ": "Sidik-Jonkman",
             "ML": "maximum-likelihood", "REML": "restricted maximum-likelihood", "EB": "empirical Bayes",
             "PM": "Paule-Mandel", "PMM": "(median-unbiased) Paule-Mandel"}
_REP_REF = {("HS", "RE"): "[@hunter1990; @viechtbauer2005]", ("HS", "ME"): "[@hunter1990; @viechtbauer2015]",
            ("HSk", "RE"): "[@brannick2019; @hunter1990; @viechtbauer2005]",
            ("HSk", "ME"): "[@brannick2019; @hunter1990; @viechtbauer2015]",
            ("HE", "RE"): "[@hedges1985]", ("HE", "ME"): "[@hedges1992]",
            ("DL", "RE"): "[@dersimonian1986]", ("DL", "ME"): "[@raudenbush2009]",
            ("GENQ", "RE"): "[@dersimonian2007]", ("GENQ", "ME"): "[@jackson2014]",
            ("ML", "RE"): "[@hardy1996]", ("ML", "ME"): "[@raudenbush2009]",
            ("REML", "RE"): "[@viechtbauer2005]", ("REML", "ME"): "[@raudenbush2009]",
            ("EB", "RE"): "[@morris1983]", ("EB", "ME"): "[@berkey1995]",
            ("PM", "RE"): "[@paule1982]", ("PM", "ME"): "[@viechtbauer2015]"}
_REP_FIXED = {"FE": "fixed-effects", "EE": "equal-effects", "CE": "common-effects"}


def _rmd_measure(measure):
    """R: tolower(.setlab(measure, gentype=1)) followed by the sub() calls of reporter.rma.uni."""
    lab = {"RR": "Log Risk Ratio", "OR": "Log Odds Ratio", "PETO": "Log Odds Ratio", "RD": "Risk Difference",
           "AS": "Transformed Risk Difference", "PHI": "Phi Coefficient", "YUQ": "Yule's Q", "YUY": "Yule's Y",
           "IRR": "Log Incidence Rate Ratio", "IRD": "Incidence Rate Difference",
           "IRSD": "Square Root Transformed Incidence Rate Difference", "MD": "Raw Mean Difference",
           "SMD": "Standardized Mean Difference", "SMDH": "Standardized Mean Difference",
           "ROM": "Log Ratio of Means", "RPB": "Point-Biserial Correlation", "RBIS": "Biserial Correlation",
           "D2OR": "Log Odds Ratio", "D2ORN": "Log Odds Ratio", "D2ORL": "Log Odds Ratio",
           "COR": "Correlation Coefficient", "UCOR": "Correlation Coefficient", "ZCOR": "Fisher's z Transformed Correlation Coefficient",
           "PR": "Proportion", "PLN": "Log Proportion", "PLO": "Log Odds", "PAS": "Transformed Proportion",
           "PFT": "Transformed Proportion", "IR": "Incidence Rate", "IRLN": "Log Incidence Rate",
           "IRS": "Square Root Transformed Incidence Rate", "IRFT": "Transformed Incidence Rate",
           "MN": "Mean", "MNLN": "Log Mean", "CVLN": "Log Coefficient of Variation",
           "SDLN": "Log Standard Deviation", "GEN": "Observed Outcome"}.get(measure, "Observed Outcome")
    m = lab.lower()
    m = m.replace("observed outcome", "outcome", 1)
    m = m.replace("fisher's z", "Fisher r-to-z", 1)
    m = m.replace("yule", "Yule", 1)
    m = m.replace("freeman", "Freeman", 1)
    m = m.replace("tukey", "Tukey", 1)
    m = m.replace("log ratio of means", "response ratio", 1)
    return m


def _g(v):
    """R paste0 of a double (15 significant digits)."""
    return "%.15g" % v


def _rround(v):
    """R round() to an integer (half to even)."""
    return str(int(np.round(v)))


def _iqr7(v):
    """R IQR(x, na.rm=TRUE): type-7 quantiles."""
    q1, q3 = np.nanpercentile(v, [25, 75])
    return q3 - q1


def _rmd_check(x, dir, filename, forest, funnel, format):
    """The argument checks of reporter.rma.uni, in R's order, with R's messages."""
    import os
    from .rma_uni import RmaUni
    if not isinstance(x, RmaUni):
        raise TypeError("no applicable method for 'reporter' applied to an object of class \"%s\"" % type(x).__name__)
    if type(x).__name__ in ("RmaLs", "RmaGen", "RmaSelmodel", "RobustRma"):
        raise ValueError("Method not available for objects of class \"%s\"." % {
            "RmaLs": "rma.ls", "RmaGen": "rma.gen", "RmaSelmodel": "rma.uni.selmodel", "RobustRma": "robust.rma"}[type(x).__name__])
    if x.test not in ("z", "knha"):
        raise ValueError("Cannot only use reporter function when test='z' or test='knha'.")
    if not x.weighted:
        raise ValueError("Cannot use reporter function when 'weighted=FALSE'.")
    if getattr(x, "weights", None) is not None:
        raise ValueError("Cannot use reporter function for models with custom weights.")
    if not x.int_only:
        raise ValueError("Cannot currently use reporter function for models with moderators. This will be implemented eventually.")
    if x.k == 1:
        raise ValueError("Cannot use reporter function when k = 1.")
    fm = [f for f in ("html_document", "pdf_document", "word_document") if f.startswith(format)] if isinstance(format, str) else []
    if len(fm) != 1:
        raise ValueError("'arg' should be one of “html_document”, “pdf_document”, “word_document”")
    if dir is not None:
        if not isinstance(dir, str):
            raise ValueError("Argument 'dir' must be a character string.")
        if not os.path.exists(dir):
            raise ValueError("Specified directory does not exist.")
    if filename is not None and not isinstance(filename, str):
        raise ValueError("Argument 'filename' must be a character string.")
    for nm, v in (("forest", forest), ("funnel", funnel)):
        if v is not None and not isinstance(v, (bool, str)):
            raise ValueError("Argument '%s' must be a character string." % nm)
    return fm[0]


def reporter_rmd(x, dir_="<DIR>", filename="rep", format="html_document", digits=None, forest=None, funnel=None,
                 footnotes=False, object_name=None, call="", r_version="4.6.0", metafor_version="5.3.4"):
    """The R Markdown lines that reporter() writes (R: the paste0 chain of reporter.rma.uni; same text).  ``call`` is
    the deparsed model call (R: capture.output(x$call)); ``object_name`` the name of the model object (None: the
    unnamed 'reporter(rma(...))' usage, for which R omits the name)."""
    from . import uni_methods as U
    from . import w4_bias as B
    from ._print import fmtx1
    dg = get_digits(getattr(x, "digits", None), digits)
    plot_forest = forest is not False
    args_forest = (", " + forest) if isinstance(forest, str) else ""
    plot_funnel = funnel is not False
    args_funnel = (", " + funnel) if isinstance(funnel, str) else ""
    num_forest, num_funnel = (1, 2) if plot_forest else (None, 1)
    measure = _rmd_measure(x.measure)
    model = x.method if x.method in _REP_FIXED else "RE"
    model_name = {**_REP_FIXED, "RE": "random-effects"}[model]
    tau2_method = _REP_TAU2.get(x.method, "")
    tau2_ref = _REP_REF.get((x.method, model), "")
    if x.method == "GENQM" or x.method == "PMM":
        tau2_ref = "[@viechtbauer2021]"
    if x.method == "SJ":
        tau2_ref = "[@sidik2005]"
    qtest_ref = "[@cochran1954]"
    level = _g(100 * (1 - x.level))
    crit = float(stats.norm.isf(x.level / (2 * x.k)))
    infres = U.influence(x)

    def fpval(p, pd=None):
        pd = dg["pval"] if pd is None else pd
        thr = 10.0 ** (-pd)
        return "$p " + (("< " + fmtx1(thr, pd)) if p < thr else ("= " + fmtx1(p, pd))) + "$"

    header = "---\noutput:\n"
    if format == "html_document":
        header += "  html_document:\n    toc: true\n    toc_float:\n      collapsed: false\n"
    if format == "pdf_document":
        header += "  pdf_document:\n    toc: true\n"
    if format == "word_document":
        header += "  word_document\n"
    header += "title: Analysis Report\ntoc-title: Table of Contents\n"
    header += "author: Generated with the reporter() Function of the metafor Package\n"
    header += "bibliography: references.bib\ncsl: apa.csl\ndate: \"`r format(Sys.time(), '%d %B, %Y')`\"\n---\n"
    rsetup = "```{r, setup, include=FALSE}\nlibrary(metafor)\nload('%s/%s.rdata')\n```" % (dir_, filename)

    m = "\n## Methods\n\n"
    if x.measure != "GEN":
        m += "The analysis was carried out using the %s as the outcome measure. " % measure
    m += "A%s%s model was fitted to the data. " % ("n " if model_name == "equal-effects" else " ", model_name)
    if model == "RE":
        m += "The amount of heterogeneity (i.e., $\\tau^2$), was estimated using the %s estimator %s. " % (tau2_method, tau2_ref)
    if model in _REP_FIXED:
        m += "The $Q$-test for heterogeneity %s and the $I^2$ statistic [@higgins2002] are reported. " % qtest_ref
    if model == "RE":
        m += "In addition to the estimate of $\\tau^2$, the $Q$-test for heterogeneity %s and the $I^2$ statistic [@higgins2002] are reported. " % qtest_ref
        m += "In case any amount of heterogeneity is detected (i.e., $\\hat{\\tau}^2 > 0$, regardless of the results of the $Q$-test), a prediction interval for the true outcomes is also provided [@riley2011]. "
    if x.test == "knha":
        m += "Tests and confidence intervals were computed using the Knapp and Hartung method [@knapp2003]. "
    m += "Studentized residuals and Cook's distances are used to examine whether studies may be outliers and/or influential in the context of the model [@viechtbauer2010b]. "
    m += ("Studies with a studentized residual larger than the $100 \\times (1 - %s/(2 \\times k))$th percentile of a standard "
          "normal distribution are considered potential outliers (i.e., using a Bonferroni correction with two-sided "
          "$\\alpha = %s$ for $k$ studies included in the meta-analysis). " % (_g(x.level), _g(x.level)))
    m += "Studies with a Cook's distance larger than the median plus six times the interquartile range of the Cook's distances are considered to be influential."
    m += "[^cook] " if footnotes else " "
    m += "The rank correlation test [@begg1994] and the regression test [@sterne2005], using the standard error of the observed outcomes as predictor, are used to check for funnel plot asymmetry. "
    m += "The analysis was carried out using R (version %s) [@rcore2020] and the **metafor** package (version %s) [@viechtbauer2010a]. " % (r_version, metafor_version)

    yi = np.asarray(x.yi, float)
    beta = float(np.ravel(x.beta)[0])
    fe = model in _REP_FIXED
    r = "\n## Results\n\n"
    r += "A total of $k=%d$ studies were included in the analysis. " % x.k
    r += "The observed %ss ranged from $%s$ to $%s$, " % (measure, fmtx1(float(yi.min()), dg["est"]), fmtx1(float(yi.max()), dg["est"]))
    pos = float(np.mean(yi > 0))
    r += "with the majority of estimates being %s (%s%%). " % (
        "positive" if pos > 0.5 else "negative", _rround(100 * pos) if pos > 0.5 else _rround(100 * float(np.mean(yi < 0))))
    r += "The estimated average %s based on the %s model was %s%s$ " % (
        measure, model_name, "$\\hat{\\theta} = " if fe else "$\\hat{\\mu} = ", fmtx1(beta, dg["est"]))
    r += "(%s%% CI: $%s$ to $%s$). " % (level, fmtx1(float(np.ravel(x.ci_lb)[0]), dg["ci"]), fmtx1(float(np.ravel(x.ci_ub)[0]), dg["ci"]))
    pval = float(np.ravel(x.pval)[0])
    r += "Therefore, the average outcome %s significantly from zero ($%s = %s$, %s). " % (
        "did not differ" if pval > 0.05 else "differed", "z" if x.test == "z" else "t(%d)" % (x.k - 1),
        fmtx1(float(np.ravel(x.zval)[0]), dg["test"]), fpval(pval))
    if plot_forest:
        r += "A forest plot showing the observed outcomes and the estimate based on the %s model is shown in Figure %d.\n\n" % (model_name, num_forest)
        if format == "pdf_document":
            r += "```{r, forestplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Forest plot showing the observed outcomes and the estimate of the %s model\"" % model_name
        if format == "html_document":
            r += "```{r, forestplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Figure %d: Forest plot showing the observed outcomes and the estimate of the %s model\"" % (num_forest, model_name)
        if format == "word_document":
            r += "```{r, forestplot, echo=FALSE, fig.cap=\"Figure %d: Forest plot showing the observed outcomes and the estimate of the %s model\"" % (num_forest, model_name)
        r += ", dev.args=list(pointsize=9)}\npar(family=\"mono\")\npar(mar=c(5,4,1,2))\ntmp <- metafor::forest(x, addpred=TRUE, header=TRUE" + args_forest + ")\n```"
    r += "\n\n"
    QEp = float(x.QEp)
    if QEp > 0.10:
        r += "According to the $Q$-test, there was no significant amount of heterogeneity in the true outcomes "
    if 0.05 < QEp <= 0.10:
        r += "The $Q$-test for heterogeneity was not significant, but some heterogeneity may still be present in the true outcomes "
    if QEp <= 0.05:
        r += "According to the $Q$-test, the true outcomes appear to be heterogeneous "
    r += "($Q(%d) = %s$, %s" % (x.k - 1, fmtx1(float(x.QE), dg["test"]), fpval(QEp))
    tau2 = float(np.ravel(x.tau2)[0])
    if model == "RE":
        r += ", $\\hat{\\tau}^2 = %s$" % fmtx1(tau2, dg["var"])
    r += ", $I^2 = %s$%%). " % fmtx1(float(x.I2), dg["het"])
    if model == "RE" and tau2 > 0:
        pr = U.predict(x)
        pl, pu = float(np.ravel(pr.pi_lb)[0]), float(np.ravel(pr.pi_ub)[0])
        r += "A %s%% prediction interval for the true outcomes is given by $%s$ to $%s$. " % (level, fmtx1(pl, dg["ci"]), fmtx1(pu, dg["ci"]))
        if beta > 0 and pl < 0:
            r += "Hence, although the average outcome is estimated to be positive, in some studies the true outcome may in fact be negative."
        if beta < 0 and pu > 0:
            r += "Hence, although the average outcome is estimated to be negative, in some studies the true outcome may in fact be positive."
        if (beta > 0 and pl > 0) or (beta < 0 and pu < 0):
            r += "Hence, even though there may be some heterogeneity, the true outcomes of the studies are generally in the same direction as the estimated average outcome."
    r += "\n\n"
    slabs = [str(s) for s in np.asarray(x.slab).ravel()]
    large = np.asarray(U.weights(x), float) / 100 >= 3 / x.k
    if large.any():
        nm = [s for s, b in zip(slabs, large) if b]
        n = len(nm)
        if n == 1:
            r += "One study (%s) had a relatively large weight " % nm[0]
        if n == 2:
            r += "Two studies (%s) had relatively large weights " % "; ".join(nm)
        if n >= 3:
            r += "Several studies (%s) had relatively large weights " % "; ".join(nm)
        r += "compared to the rest of the studies (i.e., $\\mbox{weight} \\ge 3/k$, so a weight at least 3 times as large as having equal weights across studies). "
    inf = infres.inf if hasattr(infres, "inf") else infres
    zi = np.asarray(_inf_col(inf, "rstudent"), float)
    isl = [str(s) for s in np.asarray(_inf_col(inf, "slab")).ravel()] if _inf_has(inf, "slab") else slabs
    abszi = np.abs(zi)
    r += "An examination of the studentized residuals revealed that "
    big = (abszi >= crit) & ~np.isnan(abszi)
    nb = int(big.sum())
    sl = [s for s, b in zip(isl, big) if b]
    if np.all(abszi[~np.isnan(abszi)] < crit):
        r += "none of the studies had a value larger than $\\pm %s$ and hence there was no indication of outliers " % fmtx1(crit, dg["test"])
    if nb == 1:
        r += "one study (%s) had a value larger than $\\pm %s$ and may be a potential outlier " % (sl[0], fmtx1(crit, dg["test"]))
    if nb == 2:
        r += "two studies (%s) had values larger than $\\pm %s$ and may be potential outliers " % ("; ".join(sl), fmtx1(crit, dg["test"]))
    if nb >= 3:
        r += "several studies (%s) had values larger than $\\pm %s$ and may be potential outliers " % ("; ".join(sl), fmtx1(crit, dg["test"]))
    r += "in the context of this model. "
    cd = np.asarray(_inf_col(inf, "cook_d"), float)
    is_infl = cd > np.nanmedian(cd) + 6 * _iqr7(cd)
    is_infl = is_infl & ~np.isnan(cd)
    ni = int(is_infl.sum())
    sl = [s for s, b in zip(isl, is_infl & ~np.isnan(abszi)) if b]
    r += "According to the Cook's distances, "
    if not is_infl.any():
        r += "none of the studies "
    if ni == 1:
        r += "one study (%s) " % sl[0]
    if ni == 2:
        r += "two studies (%s) " % "; ".join(sl)
    if ni >= 3:
        r += "several studies (%s) " % "; ".join(sl)
    r += "could be considered to be overly influential."
    r += "\n\n"
    import warnings as _w
    with _w.catch_warnings():
        _w.simplefilter("ignore")
        rkp = float(B.ranktest(x).pval)
    rgp = float(B.regtest(x).pval)
    if plot_funnel:
        r += "A funnel plot of the estimates is shown in Figure %d. " % num_funnel
    if rkp > 0.05 and rgp > 0.05:
        r += "Neither the rank correlation nor the regression test indicated any funnel plot asymmetry "
        r += "(%s and %s, respectively). " % (fpval(rkp), fpval(rgp))
    if rkp <= 0.05 and rgp <= 0.05:
        r += "Both the rank correlation and the regression test indicated potential funnel plot asymmetry "
        r += "(%s and %s, respectively). " % (fpval(rkp), fpval(rgp))
    if rkp > 0.05 and rgp <= 0.05:
        r += "The regression test indicated funnel plot asymmetry (%s) but not the rank correlation test (%s). " % (fpval(rgp), fpval(rkp))
    if rkp <= 0.05 and rgp > 0.05:
        r += "The rank correlation test indicated funnel plot asymmetry ($%s) but not the regression test (%s). " % (fpval(rkp), fpval(rgp))
    if plot_funnel:
        if format == "pdf_document":
            r += "\n\n```{r, funnelplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Funnel plot\", dev.args=list(pointsize=9)}\npar(mar=c(5,4,2,2))\nmetafor::funnel(x" + args_funnel + ")\n```"
        if format == "html_document":
            r += "\n\n```{r, funnelplot, echo=FALSE, fig.align=\"center\", fig.cap=\"Figure %d: Funnel plot\", dev.args=list(pointsize=9)}\npar(mar=c(5,4,2,2))\nmetafor::funnel(x" % num_funnel + args_funnel + ")\n```"
        if format == "word_document":
            r += "\n\n```{r, funnelplot, echo=FALSE, fig.cap=\"Figure %d: Funnel plot\", dev.args=list(pointsize=9)}\npar(mar=c(5,4,2,2))\nmetafor::funnel(x" % num_funnel + args_funnel + ")\n```"

    n = "\n## Notes\n\n"
    n += "This analysis report was dynamically generated %s with the `reporter()` function of the **metafor** package. " % (
        ("for model object '`%s`'" % object_name) if object_name else "")
    n += "The model call that was used to fit the model was '`%s`'. " % call
    n += "This report provides an illustration of how the results of the model can be reported, but is not a substitute for a careful examination of the results."
    refs = "\n## References\n"
    parts = [header, rsetup, m, r, n, refs]
    if footnotes:
        parts.append("[^cook]: This is a somewhat arbitrary rule, but tends to detect 'spikes' in a plot of the Cook's distances fairly accurately. A better rule may be implemented in the future.")
    # writeLines() ends each element with a newline
    return "".join(p + "\n" for p in parts).split("\n")[:-1]


def _inf_has(inf, name):
    return (name in inf) if isinstance(inf, dict) else hasattr(inf, name)


def _inf_col(inf, name):
    return inf[name] if isinstance(inf, dict) else getattr(inf, name)


def reporter(x, dir=None, filename=None, format="html_document", open=False, digits=None, forest=None, funnel=None,
             footnotes=False, verbose=False, object_name=None, call=None):
    """R: reporter(x, ...).  Runs R's argument checks, writes the .rmd file and returns its path.  The rendering to
    html/pdf/docx (rmarkdown + pandoc), the copying of references.bib/apa.csl, the .rdata file and ``open`` are not
    ported.  ``object_name`` replaces R's deparse(substitute(x)); ``call`` replaces capture.output(x$call)."""
    import os
    import tempfile
    from .rma_glmm import RmaGlmm
    if isinstance(x, RmaGlmm):
        raise TypeError("no applicable method for 'reporter' applied to an object of class \"c('rma.glmm', 'rma')\"")
    fmt = _rmd_check(x, dir, filename, forest, funnel, format)
    if dir is None:
        dir = os.path.realpath(tempfile.gettempdir())
    has_name = object_name is not None and "rma(" not in object_name and "rma.uni(" not in object_name
    if not has_name:
        object_name = "res"
    stem = ("report_" + object_name) if filename is None else filename
    if call is None:
        call = str(getattr(x, "call", "") or "")
    lines = reporter_rmd(x, dir_=dir, filename=stem, format=fmt, digits=digits, forest=forest, funnel=funnel,
                         footnotes=footnotes, object_name=object_name if has_name else None, call=call)
    path = os.path.join(dir, stem + ".rmd")
    import builtins
    with builtins.open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return path
