# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of the methods of class "rma.glmm" of metafor 5.3-4 (pinned commit 0031b3e): print.rma.glmm,
# summary/coef/vcov/logLik/AIC/BIC/fitstats/nobs/df.residual/formula/model.matrix/se/residuals/predict/vif/update/
# labels as inherited from "rma", and the methods R refuses (confint.rma.glmm, anova, weights, ranef, ...).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""Methods for the result of :func:`metafor.rma_glmm.rma_glmm`.

The generic methods of ``uni_methods.py`` / ``bias_tests.py`` are written for ``RmaUni``; an ``rma.glmm`` object carries
the same fields (beta, vb, tau2, X, yi, ...), so they are applied to a view of the object (``_view``).  Methods that R
refuses for ``rma.glmm`` raise errors with R's text."""

import math
from ._warn import MetaforWarning

import numpy as np

from . import uni_methods as U
from ._print import (df_lines, fmtp, fmtt, fmtx, fmtx1, format_btt, named_vector_lines, symnum, table_text,
                     vector_lines)
from .rma_glmm import RmaGlmm, rma_glmm
from .rma_uni import RmaUni
from .mf_options import get_digits, space_on

_LEGEND = "0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1"
_NA_CLASS = "c('rma.glmm', 'rma')"

# labels(): the order of the fields of an rma.glmm object (R: names(res), rma.glmm.r)
R_FIELDS = (
    "b beta se zval pval ci.lb ci.ub vb tau2 se.tau2 sigma2 rho ci.lb.tau2 ci.ub.tau2 I2 H2 vt QE.Wld QEp.Wld QE.LRT "
    "QEp.LRT QE.df QM QMdf QMp k k.f k.yi k.eff k.all p p.eff parms int.only int.incl intercept yi vi X yi.f vi.f X.f "
    "chksumyi chksumvi chksumX outdat.f outdat ni ni.f ids not.na subset not.na.yivi slab slab.null measure method "
    "model weighted test dfs ddf btt m digits level control verbose add to drop00 fit.stats data se.warn formula.yi "
    "formula.mods version call time").split()


class LogLik(float):
    """R: an object of class "logLik" with attributes nall, nobs, df."""

    def __new__(cls, value, nall, nobs, df):
        o = super().__new__(cls, value)
        o.nall, o.nobs, o.df = nall, nobs, df
        return o


def _chk(x):
    if not isinstance(x, RmaGlmm):
        raise TypeError("Argument 'x' must be an object of class \"rma.glmm\".")


def _view(x):
    """RmaUni-typed view with the attributes the generic methods read (shares the arrays; read only)."""
    _chk(x)
    v = RmaUni.__new__(RmaUni)
    v.__dict__.update(x.__dict__)
    d = v.__dict__
    d.setdefault("X_names", list(x.beta_names))
    d.setdefault("weighted", True)
    d.setdefault("tau2_fix", False)
    d["weights"] = None
    d.setdefault("M", None)
    return v


# ----------------------------------------------------------------------------------------------------------------
# print / summary
# ----------------------------------------------------------------------------------------------------------------

def render_rma_glmm(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
    """R: print.rma.glmm() as a string (the text R writes to the console)."""
    _chk(x)
    if signif_legend is None:
        signif_legend = signif_stars
    dg = get_digits(x.digits if isinstance(x.digits, dict) else None, digits)
    out = []
    sp = "\n" if space_on() else ""
    out.append(sp)
    meth = x.method
    fe = meth in ("FE", "EE", "CE")
    if fe:
        if x.int_only:
            out.append({"FE": "Fixed-Effects Model", "EE": "Equal-Effects Model", "CE": "Common-Effects Model"}[meth])
        else:
            out.append("Fixed-Effects with Moderators Model")
        out.append(" (k = %d)" % x.k)
    else:
        out.append("Random-Effects Model" if x.int_only else "Mixed-Effects Model")
        out.append(" (k = %d; " % x.k)
        out.append("tau^2 estimator: %s)" % meth)
    if x.measure in ("OR", "IRR"):
        out.append("\n")
        out.append({"UM.FS": "Model Type: Unconditional Model with Fixed Study Effects",
                    "UM.RS": "Model Type: Unconditional Model with Random Study Effects",
                    "CM.AL": "Model Type: Conditional Model with Approximate Likelihood",
                    "CM.EL": "Model Type: Conditional Model with Exact Likelihood"}[x.model])
    if showfit:
        fs = x.fit_stats["ML"]
        out.append("\n\n")
        out.append(table_text(named_vector_lines(["logLik", "deviance", "AIC", "BIC", "AICc"],
                                                 fmtx([fs["ll"], fs["dev"], fs["AIC"], fs["BIC"], fs["AICc"]],
                                                      dg["fit"]), gap=2)))
        out.append("\n")
    else:
        out.append("\n\n")

    eps10 = np.finfo(float).eps * 10
    tau2 = float(np.atleast_1d(x.tau2)[0])
    se_tau2 = x.se_tau2
    se_tau2 = float("nan") if se_tau2 is None else float(np.atleast_1d(se_tau2)[0])
    if not fe:
        sevar = "" if math.isnan(se_tau2) else " (SE = %s)" % fmtx1(se_tau2, dg["sevar"])
        if x.int_only:
            out.append("tau^2 (estimated amount of total heterogeneity): " + fmtx1(tau2, dg["var"], thresh=eps10) + sevar + "\n")
            out.append("tau (square root of estimated tau^2 value):      " + fmtx1(math.sqrt(tau2), dg["var"], thresh=eps10) + "\n")
            out.append("I^2 (total heterogeneity / total variability):   " + fmtx1(x.I2, 2, "%") + "\n")
            out.append("H^2 (total variability / sampling variability):  " + fmtx1(x.H2, 2))
        else:
            out.append("tau^2 (estimated amount of residual heterogeneity):     " + fmtx1(tau2, dg["var"], thresh=eps10) + sevar + "\n")
            out.append("tau (square root of estimated tau^2 value):             " + fmtx1(math.sqrt(tau2), dg["var"], thresh=eps10) + "\n")
            out.append("I^2 (residual heterogeneity / unaccounted variability): " + fmtx1(x.I2, 2, "%") + "\n")
            out.append("H^2 (unaccounted variability / sampling variability):   " + fmtx1(x.H2, 2))
        out.append("\n\n")

    s2 = x.sigma2
    s2 = float("nan") if s2 is None else float(np.atleast_1d(s2)[0])
    if not math.isnan(s2):
        out.append("sigma^2 (estimated amount of study level variability): " + fmtx1(s2, dg["var"], thresh=eps10) + "\n")
        out.append("sigma (square root of estimated sigma^2 value):        " + fmtx1(math.sqrt(s2), dg["var"], thresh=eps10) + "\n\n")

    def _na(v):
        return v is None or (isinstance(v, float) and math.isnan(v))

    if not _na(x.QE_Wld) or not _na(x.QE_LRT):
        out.append("Tests for Heterogeneity:\n" if x.int_only else "Tests for Residual Heterogeneity:\n")
        out.append(fmtt(x.QE_Wld, "Wld", x.QEp_Wld, dg, df=x.QE_df) + "\n")
        out.append(fmtt(x.QE_LRT, "LRT", x.QEp_LRT, dg, df=x.QE_df) + "\n\n")

    t_test = x.test in ("knha", "adhoc", "t")
    if x.p > 1 and not _na(x.QM):
        out.append("Test of Moderators (coefficient%s%s):\n" % (" " if x.m == 1 else "s ", format_btt(x.btt)))
        qmdf = list(np.atleast_1d(x.QMdf))
        if t_test:
            out.append(fmtt(x.QM, "F", x.QMp, dg, df1=qmdf[0], df2=qmdf[1]))
        else:
            out.append(fmtt(x.QM, "QM", x.QMp, dg, df=qmdf[0]))
        out.append("\n\n")

    beta = np.atleast_1d(x.beta).ravel()
    names = ["estimate", "se", "tval" if t_test else "zval"]
    cols = [fmtx(beta, dg["est"]), fmtx(x.se, dg["se"]), fmtx(x.zval, dg["test"])]
    if t_test:
        from ._print import rnum
        names.append("df")
        ddf = np.atleast_1d(x.ddf).astype(float)
        cols.append([rnum(round(v, 2)) for v in (np.repeat(ddf, len(beta)) if len(ddf) == 1 else ddf)])
    names += ["pval", "ci.lb", "ci.ub"]
    cols += [fmtp(x.pval, dg["pval"]), fmtx(x.ci_lb, dg["ci"]), fmtx(x.ci_ub, dg["ci"])]
    rn = list(x.beta_names)
    if signif_stars:
        names.append("")
        cols.append(symnum(x.pval))
    if num:
        w = len(str(len(rn)))
        rn = ["%*d) %s" % (w, i + 1, r) for i, r in enumerate(rn)]
    out.append("Model Results:\n\n")
    if x.int_only:
        out.append(table_text(vector_lines(names, [c[0] for c in cols], gap=2)))
    else:
        out.append(table_text(df_lines(rn, names, cols, gap=2, left_cols={len(cols) - 1} if signif_stars else ())))
    if signif_legend:
        out.append("\n---")
        out.append("\nSignif. codes:  " + _LEGEND + "\n")
    out.append(sp)
    return "".join(out)


def print_rma_glmm(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, file=None, **ddd):
    import sys
    extra = [k for k in ddd if k != "num"]
    if extra:
        import warnings
        warnings.warn("Extra argument%s (%s) disregarded." % ("s" if len(extra) > 1 else "",
                                                               ", ".join("'%s'" % k for k in extra)), MetaforWarning)
    (file or sys.stdout).write(render_rma_glmm(x, digits, showfit, signif_stars, signif_legend, ddd.get("num", False)))


def summary(x, digits=None, **ddd):
    """R: summary.rma(): same fields with class c("summary.rma", "rma.glmm", "rma"); printing is print.rma.glmm."""
    _chk(x)
    import copy
    s = copy.copy(x)
    if digits is not None:
        s.digits = get_digits(x.digits if isinstance(x.digits, dict) else None, digits)
    s.summary_class = ("summary.rma", "rma.glmm", "rma")
    return s


# ----------------------------------------------------------------------------------------------------------------
# accessors
# ----------------------------------------------------------------------------------------------------------------

def coef(x, **ddd):
    return U.coef(_view(x))


def coef_summary(x, **ddd):
    """R: coef(summary(x)): the coefficient table (estimate, se, zval/tval, pval, ci.lb, ci.ub)."""
    _chk(x)
    t = x.test in ("knha", "adhoc", "t")
    cols = {"estimate": np.ravel(x.beta), "se": np.ravel(x.se), ("tval" if t else "zval"): np.ravel(x.zval)}
    if t:
        cols["df"] = np.repeat(np.atleast_1d(x.ddf).astype(float), len(np.ravel(x.beta))) \
            if np.size(x.ddf) == 1 else np.atleast_1d(x.ddf).astype(float)
    cols.update({"pval": np.ravel(x.pval), "ci.lb": np.ravel(x.ci_lb), "ci.ub": np.ravel(x.ci_ub)})
    return dict(rownames=list(x.beta_names), **cols)


def vcov(x, type="fixed", **ddd):
    return U.vcov(_view(x), type=type, **ddd)


def logLik(x, **ddd):
    _chk(x)
    return LogLik(x.fit_stats["ML"]["ll"], x.k_eff, x.k_eff, x.parms)


def AIC(x, **ddd):
    _chk(x)
    return x.fit_stats["ML"]["AIC"]


def BIC(x, **ddd):
    _chk(x)
    return x.fit_stats["ML"]["BIC"]


def fitstats(x, **ddd):
    _chk(x)
    fs = x.fit_stats["ML"]
    return dict(rownames=["logLik", "deviance", "AIC", "BIC", "AICc"], colnames=["ML"],
                values=np.array([[fs["ll"]], [fs["dev"]], [fs["AIC"]], [fs["BIC"]], [fs["AICc"]]]))


def nobs(x, **ddd):
    _chk(x)
    return x.k


def df_residual(x, **ddd):
    _chk(x)
    return x.k_eff - x.p_eff


def formula(x, **ddd):
    """R: formula(x) is the 'mods' formula (NULL when none was given)."""
    _chk(x)
    return x.formula_mods


def model_matrix(x, **ddd):
    _chk(x)
    return np.asarray(x.X, dtype=float)


def se(x, **ddd):
    _chk(x)
    return dict(zip(x.beta_names, np.ravel(x.se)))


def labels(x, **ddd):
    _chk(x)
    return list(R_FIELDS)


def residuals(x, type="response", **ddd):
    _chk(x)
    type = U.match_arg(type, ("response", "rstandard", "rstudent", "pearson", "cholesky"))
    if type == "pearson":
        raise ValueError("Extraction of Pearson residuals not available for objects of class \"rma.glmm\".")
    if type == "cholesky":
        raise ValueError("Extraction of Cholesky residuals not available for objects of class \"rma.mh\", "
                         "\"rma.peto\", or \"rma.glmm\".")
    if type == "rstandard":
        rstandard(x)
    if type == "rstudent":
        rstudent(x)
    return U.residuals(_view(x), type="response", **{k: v for k, v in ddd.items() if k == "na_action"})


def predict(x, newmods=None, **kw):
    """R: predict.rma() applied to an rma.glmm object (prediction intervals use the estimated tau^2)."""
    return U.predict(_view(x), newmods=newmods, **kw)


def vif(x, **kw):
    from . import bias_tests
    return bias_tests.vif(_view(x), **kw)


def update(x, **kw):
    """R: update(x, ...): refit with the changed arguments."""
    _chk(x)
    args = dict(x._call)
    args.update(args.pop("kwargs", None) or {})
    args.update(kw)
    return rma_glmm(**args)


def emmprep_class(x):
    """R: class(emmprep(x)) is "emmGrid" (emmeans package)."""
    _chk(x)
    return "emmGrid"


# ----------------------------------------------------------------------------------------------------------------
# methods R refuses for rma.glmm
# ----------------------------------------------------------------------------------------------------------------

def _not_available(*a, **k):
    raise ValueError("Method not available for objects of class \"rma.glmm\".")


def _no_method(name):
    def f(*a, **k):
        raise TypeError("no applicable method for '%s' applied to an object of class \"%s\"" % (name, _NA_CLASS))
    f.__name__ = name
    return f


confint = anova = weights = simulate = qqnorm = plot = fsn = regtest = _not_available
ranef = _no_method("ranef")
blup = _no_method("blup")
rstandard = _no_method("rstandard")
rstudent = _no_method("rstudent")
hatvalues = _no_method("hatvalues")
cooks_distance = _no_method("cooks.distance")
profile = _no_method("profile")
permutest = _no_method("permutest")
robust = _no_method("robust")
trimfill = _no_method("trimfill")


def as_data_frame(x, **ddd):
    raise TypeError("cannot coerce class ‘c(\"rma.glmm\", \"rma\")’ to a data.frame")
