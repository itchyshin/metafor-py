# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of print.permutest.rma.uni() (print.permutest.rma.uni.r, incl. its permutest.rma.ls branches),
# print.gosh.rma() (print.gosh.rma.r), print.profile.rma() (print.profile.rma.r) and the "rma.uni.selmodel" branch
# of print.rma.uni() (print.rma.uni.r) from the R package 'metafor' 5.3-4, with the helpers .get.footsym(),
# .addfootsym() and .print.vector() (misc.func.hidden.r) and R's format() of numbers (formatReal, digits = 7).
# Original R code Copyright (C) Wolfgang Viechtbauer.  Same licence (GPL-2.0-or-later).
"""Print renderers.  Each ``render_*`` returns what R's ``print()`` writes to the console (no colour styling);
``paste(capture.output(print(x)), collapse = "\\n")`` in R is the returned text without its final newline.

Objects are read by attribute (R names with '.' replaced by '_'); gosh and profile results are the dicts that
``gosh_plot.gosh`` and ``profile_likelihood.profile`` return.  Not implemented: crayon styling (mstyle) and options other than
the defaults (width 80, scipen 0, show.signif.stars, metafor's 'space' and 'footsym' options).
"""

import math

import numpy as np
from ._rhelp import quantile7 as _q7

from ._print import _LEGEND, _isna, fmtt, fmtx, fmtx1, format_btt, named_vector_lines, spaced, symnum, table_text, vector_lines
from .print_rma import _dfcol, _fmtp_list, df_lines, dg, dg_stored

_FOOTSYM = ("¹", "1)", "²", "2)", "³", "3)")    # R: .get.footsym() default
_TTESTS = ("knha", "adhoc", "t")

__all__ = ["render_permutest", "render_gosh", "render_profile", "render_selmodel", "format_real"]


# ---------------------------------------------------------------------------------------------- helpers

def _f(v):
    return float("nan") if v is None else float(v)


def _vec(v):
    return np.array([np.nan if z is None else z for z in np.atleast_1d(np.asarray(v, dtype=object)).ravel()],
                    dtype=float)


def _get(x, name, default=None):
    if isinstance(x, dict):
        return x.get(name, x.get(name.replace("_", "."), default))
    return getattr(x, name, default)


def _legend_arg(legend, default):
    """R: ddd$legend -- NULL gives the default, NA gives FALSE (and blank footnote symbols), else isTRUE()."""
    if legend is None:
        return default, False
    if isinstance(legend, float) and math.isnan(legend) or (isinstance(legend, str) and legend == "NA"):
        return False, True
    return legend is True, False


def _addfootsym(names, cols, idx, sym):
    """R: .addfootsym(x, cols, footsym) -- the symbol is appended to the column names, a space to the cells."""
    for j in idx:
        names[j] = names[j] + sym
        cols[j] = [s + " " for s in cols[j]]


def _numrn(rn, num):
    if not num:
        return rn
    w = len(str(len(rn)))
    return ["%*d) %s" % (w, i + 1, r) for i, r in enumerate(rn)]


def _table(names, cols, rn, onerow):
    if onerow:
        return table_text(vector_lines(names, [c[0] for c in cols], gap=2))   # R: .print.vector(res.table)
    return table_text(df_lines(rn, names, cols, gap=2))                       # print(.., right=TRUE, print.gap=2)


def _coef_cols(est, se, zval, ddf, pval, cil, ciu, d, t_test):
    n = len(est)
    names = ["estimate", "se", "tval" if t_test else "zval"]
    cols = [fmtx(est, d["est"]), fmtx(se, d["se"]), fmtx(zval, d["test"])]
    if t_test:
        names.append("df")
        cols.append(_dfcol(ddf, n))
    names += ["pval", "ci.lb", "ci.ub"]
    cols += [_fmtp_list(pval, d["pval"]), fmtx(cil, d["ci"]), fmtx(ciu, d["ci"])]
    return names, cols


def _coef_names(x, attr, n, default):
    nm = _get(x, attr)
    if nm is None:
        return list(default[:n]) if default is not None and len(default) >= n else ["X%d" % (j + 1) for j in range(n)]
    return [str(s) for s in nm]


# ---------------------------------------------------------------------------------------------- formatReal

_KP_MAX = 22


def _scientific(x, digits):
    """R: scientific() in format.c (arm64 build: long double is double) -- (kpower, nsig, roundingwidens) of |x|
    rounded to `digits` significant digits."""
    if x == 0:
        return 0, 1, False
    r = abs(x)
    kp = int(math.floor(math.log10(r))) - digits + 1
    if abs(kp) < 10:
        r_prec = r / 10.0 ** kp if kp > 0 else (r * 10.0 ** (-kp) if kp < 0 else r)
    elif kp <= -307:
        r_prec = (r * 1e303) / 10.0 ** (kp + 303)
    else:
        r_prec = r / 10.0 ** kp
    if r_prec < 10.0 ** (digits - 1):
        r_prec *= 10.0
        kp -= 1
    alpha = float(np.rint(r_prec))
    nsig = digits
    for _ in range(digits):
        alpha /= 10.0
        if alpha == math.floor(alpha):
            nsig -= 1
        else:
            break
    if nsig == 0 and digits > 0:
        nsig = 1
        kp += 1
    kpower = kp + digits - 1
    rgt = min(max(digits - kpower, 0), _KP_MAX)
    fuzz = 0.5 / 10.0 ** rgt
    widens = 0 < kpower <= _KP_MAX and r < 10.0 ** kpower - fuzz
    return kpower, nsig, widens


def format_real(vals, digits=7, nan_text="NaN"):
    """R's format() of a numeric vector (formatReal with R_print.digits = digits, scipen = 0): fixed notation
    with a common number of decimals unless scientific notation is narrower; common width.  As in R, None is NA
    and prints "NA", and NaN prints "NaN" (owner ruling of 13 December 2026).  The package itself stores a missing
    value as NaN: its own printers pass ``nan_text="NA"`` so that a missing value keeps printing "NA"."""
    na = [z is None for z in np.atleast_1d(np.asarray(vals, dtype=object)).ravel()]
    v = _vec(vals)
    fin = [z for z in v if math.isfinite(z)]
    wfin = 0
    naflag = any(math.isnan(z) for z in v)
    if fin:
        neg = any(z < 0 for z in fin)
        mxsl, rgt, mxe, mne, mxns = -10 ** 9, 0, -10 ** 9, 10 ** 9, 1
        for z in fin:
            kp, nsig, widens = _scientific(z, digits)
            left = kp + 1 - (1 if widens else 0)
            sleft = (z < 0) + (left if left > 0 else 1)
            mxsl, rgt = max(mxsl, sleft), max(rgt, max(0, nsig - kp - 1))
            mxe, mne, mxns = max(mxe, kp), min(mne, kp), max(mxns, nsig)
        wF = mxsl + rgt + (rgt != 0)
        e = 2 if (mxe >= 100 or mne <= -99) else 1
        dsci = mxns - 1
        wE = neg + (dsci > 0) + dsci + 4 + e
        fixed = wF <= wE
        wfin = wF if fixed else wE
    out = []
    for z, isna in zip(v, na):
        if math.isnan(z):
            out.append("NA" if isna else nan_text)
        elif math.isinf(z):
            out.append("Inf" if z > 0 else "-Inf")
        elif fixed:
            out.append("%.*f" % (rgt, z + 0.0))      # R drops the sign of negative zero
        else:
            out.append("%.*e" % (dsci, z + 0.0))
    w = max([len(s) for s in out] + [wfin, 2 if naflag else 0])
    return [s.rjust(w) for s in out]


def _chk(ok, arg, cls):
    """R: .chkclass(class(x), must = cls)."""
    if not ok:
        raise TypeError("Argument '%s' must be an object of class \"%s\"." % (arg, cls))


# ---------------------------------------------------------------------------------------------- permutest

@spaced
def render_permutest(x, digits=None, signif_stars=True, signif_legend=None, num=False, legend=None,
                     beta_names=None, alpha_names=None):
    """R: print.permutest.rma.uni() (objects of class "permutest.rma.uni" and c("permutest.rma.ls", ...)).

    ``legend`` is R's ``...`` argument (None = default TRUE, NaN = FALSE); ``beta_names`` / ``alpha_names`` give
    the coefficient names when the object does not carry them (R: rownames(x$beta))."""
    _chk(all(hasattr(x, a) for a in ("QMp", "btt", "skip_beta")), "x", "permutest.rma.uni")
    if signif_legend is None:
        signif_legend = signif_stars
    d = dg_stored(_get(x, "digits"), digits)
    is_ls = type(x).__name__ == "PermutestRmaLs" or _get(x, "alpha") is not None
    legend, _ = _legend_arg(legend, True)
    footsym = _FOOTSYM          # R re-reads .get.footsym() after the legend = NA branch, so NA keeps the symbols
    t_test = x.test in _TTESTS
    int_only = bool(x.int_only)
    out = ["\n"]
    if not int_only:
        what = "Location Coefficients" if is_ls else "Moderators"
        btt = np.atleast_1d(x.btt)
        out.append("Test of %s (coefficient%s%s):%s\n" % (what, " " if x.m == 1 else "s ", format_btt(btt),
                                                          "" if x.skip_beta else footsym[0]))
        qmdf = list(np.atleast_1d(x.QMdf))
        if t_test:
            out.append(fmtt(x.QM, "F", x.QMp, d, df1=qmdf[0], df2=qmdf[1]))
        else:
            out.append(fmtt(x.QM, "QM", x.QMp, d, df=qmdf[0]))
        out.append("\n\n")
    beta = _vec(x.beta)
    names, cols = _coef_cols(beta, _vec(x.se), _vec(x.zval), _get(x, "ddf"), _vec(x.pval), _vec(x.ci_lb),
                             _vec(x.ci_ub), d, t_test)
    pcol = 4 if t_test else 3
    if not x.skip_beta and footsym[0] != "":
        _addfootsym(names, cols, [pcol], footsym[0])
    if _get(x, "permci", False) and footsym[0] != "":
        _addfootsym(names, cols, [pcol + 1, pcol + 2], footsym[0])
    rn = beta_names if beta_names is not None else _coef_names(x, "beta_names", len(beta), ["intrcpt"])
    pv = _vec(x.pval)
    if signif_stars:
        names, cols = names + [""], cols + [symnum(pv)]
    rn = _numrn(list(rn), num)
    out.append("Model Results (Location):\n\n" if is_ls else "Model Results:\n\n")
    out.append(_table(names, cols, rn, int_only))
    if is_ls:
        out.append("\n")
        z_int_only = bool(x.Z_int_only)
        if not z_int_only:
            att = np.atleast_1d(x.att)
            m_alpha = _get(x, "m_alpha")
            m_alpha = len(att) if m_alpha is None else m_alpha
            out.append("Test of Scale Coefficients (coefficient%s%s):%s\n" % (
                " " if m_alpha == 1 else "s ", format_btt(att), "" if x.skip_alpha else footsym[0]))
            qsdf = list(np.atleast_1d(x.QSdf))
            if t_test:
                out.append(fmtt(x.QS, "F", x.QSp, d, df1=qsdf[0], df2=qsdf[1]))
            else:
                out.append(fmtt(x.QS, "QS", x.QSp, d, df=qsdf[0]))
            out.append("\n\n")
        alpha = _vec(x.alpha)
        ddfa = _get(x, "ddf_alpha")
        names, cols = _coef_cols(alpha, _vec(x.se_alpha), _vec(x.zval_alpha), ddfa, _vec(x.pval_alpha),
                                 _vec(x.ci_lb_alpha), _vec(x.ci_ub_alpha), d, t_test)
        if not x.skip_alpha and footsym[0] != "":
            _addfootsym(names, cols, [pcol], footsym[0])
        rn = alpha_names if alpha_names is not None else _coef_names(x, "alpha_names", len(alpha), ["intrcpt"])
        if signif_stars:
            names, cols = names + [""], cols + [symnum(_vec(x.pval_alpha))]
        rn = _numrn(list(rn), num)
        out.append("Model Results (Scale):\n\n")
        out.append(_table(names, cols, rn, z_int_only))
    if signif_legend or legend:
        out.append("\n---")
    if signif_legend:
        out.append("\nSignif. codes:  " + _LEGEND + "\n")
    if legend:
        out.append("\n")
        if is_ls:
            out.append(footsym[1] + " p-values based on permutation testing")
        else:
            out.append("%s p-value%s%s based on permutation testing" % (
                footsym[1], "" if int_only else "s", " and CI bounds" if _get(x, "permci", False) else ""))
        out.append("\n")
    out.append("\n")
    return "".join(out)


# ---------------------------------------------------------------------------------------------- gosh

# R quantile(x, p, na.rm=TRUE) type 7: _rhelp.quantile7 (R's exact formula); verified in
# tests/test_base_functions_r.py against R 4.6.0.


def _r_mean(v):
    """R: mean() of doubles (summary.c): the sequential sum divided by n, then one correction pass that adds the
    mean of the deviations (arm64 R, where long double is double).  At an exact tie the result can differ from
    sum/n in the last place: 120 values with sum 441 give 3.6750000000000016, which prints as 3.68."""
    n = len(v)
    s = 0.0
    for t in v:
        s += float(t)
    s /= n
    t = 0.0
    for u in v:
        t += float(u) - s
    return s + t / n


@spaced
def render_gosh(x, digits=None):
    """R: print.gosh.rma()."""
    _chk(_get(x, "res") is not None and _get(x, "fit") is not None, "x", "gosh.rma")
    d = dg_stored(_get(x, "digits"), digits)
    res = _get(x, "res")
    cn = list(res.keys())
    fit = np.asarray(_get(x, "fit"), dtype=bool)
    out = ["\n", "Model fits attempted: %d\n" % len(fit), "Model fits succeeded: %d\n\n" % int(fit.sum())]
    rows = []
    for nm in cn:
        v = _vec(res[nm])
        nn = v[~np.isnan(v)]
        rows.append(fmtx([_r_mean(nn) if len(nn) else np.nan, nn.min() if len(nn) else np.nan,
                          _q7(v, 0.25, na_rm=True), _q7(v, 0.5, na_rm=True), _q7(v, 0.75, na_rm=True),
                          nn.max() if len(nn) else np.nan], d["est"]))
    rn = list(cn)
    if len(cn) == 6:
        rn[1] = "Q"
    if len(cn) > 6:
        rows = rows[:5] + [[""] * 6] + rows[5:]
        rn = rn[:5] + [""] + rn[5:]
    if _get(x, "method") in ("FE", "EE", "CE"):
        del rows[4], rn[4]
    cols = [[r[j] for r in rows] for j in range(6)]
    out.append(table_text(df_lines(rn, ["mean", "min", "q1", "median", "q3", "max"], cols, gap=1)))
    out.append("\n")
    return "".join(out)


# ---------------------------------------------------------------------------------------------- profile

def _frame2(names, v1, v2):
    """R: print(data.frame(x[1], x[2])) -- two numeric columns, row names 1..n."""
    c1, c2 = format_real(v1, nan_text="NA"), format_real(v2, nan_text="NA")
    rn = [str(i + 1) for i in range(len(c1))]
    return df_lines(rn, list(names), [c1, c2], gap=1)


def _parts(x):
    if "parts" in x:
        return list(x["parts"]), x.get("part_names")
    keys = [k for k in x if k != "comps"]
    return [x[k] for k in keys], keys


def render_profile(x):
    """R: print.profile.rma().  ``x`` is a profile result (dict); with several components either R's layout
    (list of parts plus 'comps') or this version's {"parts": [...], "comps": n}."""
    _chk(isinstance(x, dict) and "comps" in x, "x", "profile.rma")
    if x["comps"] == 1:
        keys = [k for k in x if k != "comps"] if "parts" not in x else None
        p = x if keys is not None else x["parts"][0]
        k = [kk for kk in p if kk != "comps"][:2]
        return "\n".join(_frame2(k, p[k[0]], p[k[1]])) + "\n"
    parts, names = _parts(x)
    lines = []
    for i, p in enumerate(parts):
        k = [kk for kk in p if kk != "comps"][:2]
        nm = names[i] if names is not None and i < len(names) else None
        lines.append("$%s" % nm if nm not in (None, "") else "[[%d]]" % (i + 1))
        lines += _frame2(k, p[k[0]], p[k[1]])
        lines.append("")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------------------------- selmodel

def _ptable(pt):
    if pt is None:
        return None, None
    if isinstance(pt, dict) and "names" in pt and "k" in pt:
        return list(pt["names"]), [int(v) for v in np.atleast_1d(pt["k"])]
    if isinstance(pt, dict):
        return list(pt.keys()), [int(v) for v in pt.values()]
    return [str(a) for a, _ in pt], [int(b) for _, b in pt]


def render_selmodel(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, legend=None):
    """R: print.rma.uni() for an object of model "rma.uni.selmodel" (class c("rma.uni.selmodel", "rma.uni", "rma"))."""
    _chk(all(hasattr(x, a) for a in ("method", "int_only", "k")), "x", "rma.uni")
    if signif_legend is None:
        signif_legend = signif_stars
    d = dg(_get(x, "digits"), digits)
    legend, _ = _legend_arg(legend, False)
    meth = x.method
    fe = meth in ("FE", "EE", "CE")
    int_only = bool(x.int_only)
    tau2_fix = bool(_get(x, "tau2_fix", False))
    out = ["\n"]
    if fe:
        if int_only:
            out.append({"FE": "Fixed-Effects Model", "EE": "Equal-Effects Model", "CE": "Common-Effects Model"}[meth])
        else:
            out.append("Fixed-Effects with Moderators Model")
        out.append(" (k = %d)" % x.k)
    else:
        out.append("Random-Effects Model" if int_only else "Mixed-Effects Model")
        out.append(" (k = %d; " % x.k)
        out.append("user-specified tau^2 value)" if tau2_fix else "tau^2 estimator: %s)" % meth)
    out.append("\n")
    if showfit:
        fs = _get(x, "fit_stats")["REML" if meth == "REML" else "ML"]
        fs = [fs[k] for k in ("ll", "dev", "AIC", "BIC", "AICc")] if isinstance(fs, dict) else list(fs)
        out.append("\n")
        out.append(table_text(named_vector_lines(["logLik", "deviance", "AIC", "BIC", "AICc"], fmtx(fs, d["fit"]),
                                                 gap=2)))
    out.append("\n")
    I2, H2 = _f(np.ravel([_get(x, "I2")])[0]), _f(np.ravel([_get(x, "H2")])[0])
    R2 = _get(x, "R2")
    eps10 = np.finfo(float).eps * 10
    if not fe:
        tau2 = _f(np.ravel([x.tau2])[0])
        se_tau2 = _f(np.ravel([_get(x, "se_tau2")])[0])
        spec = "specified" if tau2_fix else "estimated"
        sevar = "" if math.isnan(se_tau2) else " (SE = %s)" % fmtx1(se_tau2, d["sevar"])
        if int_only:
            out.append("tau^2 (%s amount of total heterogeneity): " % spec)
            out.append(fmtx1(tau2, d["var"], thresh=eps10) + sevar + "\n")
            out.append("tau (square root of %s tau^2 value):      " % spec)
            out.append(fmtx1(math.sqrt(max(tau2, 0.0)), d["var"], thresh=eps10) + "\n")
        else:
            have = not math.isnan(I2) or not math.isnan(H2)
            out.append("tau^2 (%s amount of residual heterogeneity):%s" % (spec, "     " if have else " "))
            out.append(fmtx1(tau2, d["var"], thresh=eps10) + sevar + "\n")
            out.append("tau (square root of %s tau^2 value):%s" % (spec, "             " if have else "         "))
            out.append(fmtx1(math.sqrt(max(tau2, 0.0)), d["var"], thresh=eps10) + "\n")
    if int_only:
        if not math.isnan(I2):
            out.append("I^2 (total heterogeneity / total variability):   " + fmtx1(I2, 2, "%") + "\n")
        if not math.isnan(H2) and not math.isinf(H2):
            out.append("H^2 (total variability / sampling variability):  " + fmtx1(H2, 2) + "\n")
    else:
        if not math.isnan(I2):
            out.append("I^2 (residual heterogeneity / unaccounted variability): " + fmtx1(I2, 2, "%") + "\n")
        if not math.isnan(H2) and not math.isinf(H2):
            out.append("H^2 (unaccounted variability / sampling variability):   " + fmtx1(H2, 2) + "\n")
    if not int_only and R2 is not None:
        have = not math.isnan(I2) or not math.isnan(H2)
        out.append("R^2 (amount of heterogeneity accounted for):%s" % ("            " if have else "        "))
        out.append(fmtx1(float(R2), 2, "%") + "\n")
    if not fe or not math.isnan(I2) or not math.isnan(H2) or R2 is not None:
        out.append("\n")
    if not _isna(_get(x, "QE")):
        out.append("Test for Heterogeneity:\n" if int_only else "Test for Residual Heterogeneity:\n")
        out.append(fmtt(x.QE, "Q" if int_only else "QE", x.QEp, d, df=x.k - x.p))
        out.append("\n\n")
    if not _isna(_get(x, "LRT_tau2")):
        out.append("Test for Heterogeneity:\n" if int_only else "Test for Residual Heterogeneity:\n")
        out.append(fmtt(x.LRT_tau2, "LRT", x.LRTp_tau2, d, df=1))
        out.append("\n\n")
    t_test = x.test in _TTESTS
    if x.p > 1 and not _isna(_get(x, "QM")):
        out.append("Test of Moderators (coefficient%s%s):\n" % (" " if x.m == 1 else "s ",
                                                                format_btt(np.atleast_1d(x.btt))))
        qmdf = list(np.atleast_1d(_get(x, "QMdf", [x.m, None])))
        if t_test:
            out.append(fmtt(x.QM, "F", x.QMp, d, df1=qmdf[0], df2=qmdf[1]))
        else:
            out.append(fmtt(x.QM, "QM", x.QMp, d, df=qmdf[0]))
        out.append("\n\n")
    beta = _vec(x.beta)
    names, cols = _coef_cols(beta, _vec(x.se), _vec(x.zval), _get(x, "ddf"), _vec(x.pval), _vec(x.ci_lb),
                             _vec(x.ci_ub), d, t_test)
    if signif_stars:
        names, cols = names + [""], cols + [symnum(_vec(x.pval))]
    rn = _numrn(_coef_names(x, "beta_names", len(beta), ["intrcpt"]), num)
    out.append("Model Results:\n\n")
    out.append(_table(names, cols, rn, int_only))
    # ---- the selmodel branch
    if not _isna(_get(x, "LRT")):
        out.append("\n")
        out.append("Test for Selection Model Parameters:\n")
        out.append(fmtt(x.LRT, "LRT", x.LRTp, d, df=x.LRTdf))
        out.append("\n")
    delta = _vec(x.delta)
    names = ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub"]
    cols = [fmtx(delta, d["est"]), fmtx(_vec(x.se_delta), d["se"]), fmtx(_vec(x.zval_delta), d["test"]),
            _fmtp_list(_vec(x.pval_delta), d["pval"]), fmtx(_vec(x.ci_lb_delta), d["ci"]),
            fmtx(_vec(x.ci_ub_delta), d["ci"])]
    if x.type in ("stepfun", "stepcon"):
        rn, kk = _ptable(_get(x, "ptable"))
        names, cols = ["k"] + names, [[str(v) for v in kk]] + cols
    else:
        rn = ["delta.%d" % (j + 1) for j in range(len(delta))]
    if signif_stars:
        names, cols = names + [""], cols + [symnum(_vec(x.pval_delta))]
    fix = np.atleast_1d(np.asarray(_get(x, "delta_fix"), dtype=bool))
    for j in range(len(delta)):
        for c in cols:
            if c[j] == "NA":
                c[j] = "---" if fix[j] else "NA"
    out.append("\n")
    k1 = _get(x, "k1", x.k)
    out.append("Selection Model Results:" if x.k == k1 else "Selection Model Results (k_subset = %d):" % k1)
    out.append("\n\n")
    out.append(_table(names, cols, rn, len(delta) == 1))
    if signif_legend or legend:
        out.append("\n---")
    if signif_legend:
        out.append("\nSignif. codes:  " + _LEGEND + "\n")
    out.append("\n")
    return "".join(out)
