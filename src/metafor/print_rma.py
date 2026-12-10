# SPDX-License-Identifier: GPL-2.0-or-later
#
# Print methods, translated from metafor 5.3-4 (pinned commit 0031b3e): print.rma.uni.r (rma.uni and rma.ls),
# print.rma.mh.r, print.rma.peto.r, print.summary.rma.r, print.list.rma.r, print.confint.rma.r,
# print.list.confint.rma.r, print.anova.rma.r (all Wald types and LRT), print.vcovmat (methods.vcovmat.r).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""Print renderers for the rma.uni, rma.mh and rma.peto objects.  They reuse the formatters of ``_print`` and return R's console text."""
import math

import numpy as np

from ._rhelp import r_as_character_num

from ._print import (_DIGIT_NAMES, _LEGEND, _isna, fmtp1, fmtt, fmtx, fmtx1, format_btt, get_digits, named_vector_lines, spaced,
                     rformat_num, rnum, symnum, table_text, vector_lines, _col_strings, _LIST_FMT)

_WIDTH = 80


def dg(x_digits, digits):
    """R: .get.digits(): an unnamed digits vector means its first element for every field."""
    if isinstance(digits, (list, tuple, np.ndarray)):
        digits = digits[0]
    if isinstance(x_digits, (list, tuple, np.ndarray)):
        # the nine stored values are R's named digits vector (est, se, test, pval, ci, var, sevar, fit, het)
        x_digits = dict(zip(_DIGIT_NAMES, x_digits)) if len(x_digits) == len(_DIGIT_NAMES) else x_digits[0]
    return get_digits(x_digits, digits)


def dg_stored(x_digits, digits):
    """R's print methods for result objects have ``digits = x$digits`` and pass ``dmiss = FALSE``: the digits stored
    with the object win over the ``digits`` package option."""
    if digits is None and x_digits is not None:
        if isinstance(x_digits, (list, tuple, np.ndarray)):
            x_digits = dict(zip(_DIGIT_NAMES, x_digits)) if len(x_digits) == len(_DIGIT_NAMES) else x_digits[0]
        d = get_digits(x_digits, x_digits)
        return d
    return dg(x_digits, digits)


def df_lines(rownames, colnames, cols, gap=1):
    """print(<data frame of strings>, quote=FALSE, right=TRUE, print.gap=gap), wrapped as R's printMatrix does
    (a further column is added to the current block only while the line stays below the width of 80)."""
    nr = len(rownames)
    rw = max([len(r) for r in rownames] + [0])
    widths = [max([len(colnames[j])] + [len(c) for c in cols[j]]) for j in range(len(cols))]
    chunks, cur, tot = [], [], rw
    for j, w in enumerate(widths):
        if cur and tot + gap + w >= _WIDTH:
            chunks.append(cur)
            cur, tot = [], rw
        cur.append(j)
        tot += gap + w
    if cur or not chunks:
        chunks.append(cur)
    lines = []
    for ch in chunks:
        lines.append(" " * rw + "".join(" " * gap + colnames[j].rjust(widths[j]) for j in ch))
        for i in range(nr):
            lines.append(rownames[i].ljust(rw) + "".join(" " * gap + cols[j][i].rjust(widths[j]) for j in ch))
    return lines


def _fmtp_add0(p, digits):
    digits = max(int(digits), 1)
    if _isna(p):
        return "= NA"
    p = min(max(float(p), 0.0), 1.0)
    if p >= float("." + "0" * (digits - 1) + "1"):
        return "= " + "%.*f" % (digits, p)
    return "< 0." + "0" * (digits - 1) + "1"


def _stars(pvals):
    return symnum(pvals)


def _results_table(names, cols, rn, signif_stars, pvals, nrow1):
    if signif_stars:
        names = names + [""]
        cols = cols + [_stars(pvals)]
    if nrow1:
        return table_text(vector_lines(names, [c[0] for c in cols], gap=2))
    return table_text(df_lines(rn, names, cols, gap=2))


def _dfcol(ddf, n):
    d = np.round(np.atleast_1d(np.asarray(ddf, dtype=float)), 2)
    d = np.repeat(d, n) if len(d) == 1 else d
    return rformat_num(d)


def _numrn(rn, num):
    if not num:
        return rn
    w = len(str(len(rn)))
    return ["%*d) %s" % (w, i + 1, r) for i, r in enumerate(rn)]


def render_uni(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
    """R: print.rma.uni() for rma.uni and rma.ls objects."""
    if signif_legend is None:
        signif_legend = signif_stars
    d = dg(getattr(x, "digits", None), digits)
    is_ls = type(x).__name__ == "RmaLs"
    meth = x.method
    fe = meth in ("FE", "EE", "CE")
    out = ["\n"]
    if is_ls:
        out.append("Location-Scale Model (k = %d; " % x.k)
        out.append("user-specified tau^2 value)" if x.tau2_fix else "tau^2 estimator: %s)" % meth)
    elif fe:
        if x.int_only:
            out.append({"FE": "Fixed-Effects Model", "EE": "Equal-Effects Model", "CE": "Common-Effects Model"}[meth])
        else:
            out.append("Fixed-Effects with Moderators Model")
        out.append(" (k = %d)" % x.k)
    else:
        out.append("Random-Effects Model" if x.int_only else "Mixed-Effects Model")
        out.append(" (k = %d; " % x.k)
        out.append("user-specified tau^2 value)" if x.tau2_fix else "tau^2 estimator: %s)" % meth)
    out.append("\n")
    if showfit:
        fs = x.fit_stats["REML" if meth == "REML" else "ML"]
        out.append("\n")
        out.append(table_text(named_vector_lines(
            ["logLik", "deviance", "AIC", "BIC", "AICc"],
            fmtx([fs["ll"], fs["dev"], fs["AIC"], fs["BIC"], fs["AICc"]], d["fit"]), gap=2)))
    out.append("\n")
    I2, H2 = float(np.atleast_1d(x.I2)[0]), float(np.atleast_1d(x.H2)[0])
    R2 = getattr(x, "R2", None)
    if not is_ls:
        eps10 = np.finfo(float).eps * 10
        tau2 = float(np.atleast_1d(x.tau2)[0])
        se_tau2 = x.se_tau2
        se_tau2 = float(np.atleast_1d(se_tau2)[0]) if se_tau2 is not None else float("nan")
        spec = "specified" if x.tau2_fix else "estimated"
        sevar = "" if math.isnan(se_tau2) else " (SE = %s)" % fmtx1(se_tau2, d["sevar"])
        if not fe:
            if x.int_only:
                out.append("tau^2 (%s amount of total heterogeneity): " % spec)
                out.append(fmtx1(tau2, d["var"], thresh=eps10) + sevar + "\n")
                out.append("tau (square root of %s tau^2 value):      " % spec)
                out.append(fmtx1(math.sqrt(tau2) if tau2 >= 0 else float("nan"), d["var"], thresh=eps10) + "\n")
            else:
                have = not math.isnan(I2) or not math.isnan(H2)
                out.append("tau^2 (%s amount of residual heterogeneity):%s" % (spec, "     " if have else " "))
                out.append(fmtx1(tau2, d["var"], thresh=eps10) + sevar + "\n")
                out.append("tau (square root of %s tau^2 value):%s" % (spec, "             " if have else "         "))
                out.append(fmtx1(math.sqrt(tau2) if tau2 >= 0 else float("nan"), d["var"], thresh=eps10) + "\n")
        if x.int_only:
            if not math.isnan(I2):
                out.append("I^2 (total heterogeneity / total variability):   " + fmtx1(I2, 2, "%") + "\n")
            if not math.isnan(H2) and not math.isinf(H2):
                out.append("H^2 (total variability / sampling variability):  " + fmtx1(H2, 2) + "\n")
        else:
            if not math.isnan(I2):
                out.append("I^2 (residual heterogeneity / unaccounted variability): " + fmtx1(I2, 2, "%") + "\n")
            if not math.isnan(H2) and not math.isinf(H2):
                out.append("H^2 (unaccounted variability / sampling variability):   " + fmtx1(H2, 2) + "\n")
        if not x.int_only and R2 is not None:
            have = not math.isnan(I2) or not math.isnan(H2)
            out.append("R^2 (amount of heterogeneity accounted for):%s" % ("            " if have else "        "))
            out.append(fmtx1(float(R2), 2, "%") + "\n")
        if not fe or not math.isnan(I2) or not math.isnan(H2) or R2 is not None:
            out.append("\n")
    if not _isna(x.QE):
        if x.int_only:
            out.append("Test for Heterogeneity:\n")
            out.append(fmtt(x.QE, "Q", x.QEp, d, df=x.k - x.p))
        else:
            out.append("Test for Residual Heterogeneity:\n")
            out.append(fmtt(x.QE, "QE", x.QEp, d, df=x.k - x.p))
        out.append("\n\n")
    t_test = x.test in ("knha", "adhoc", "t")
    if x.p > 1 and not _isna(x.QM):
        what = "Location Coefficients" if is_ls else "Moderators"
        out.append("Test of %s (coefficient%s%s):\n" % (what, " " if x.m == 1 else "s ", format_btt(x.btt)))
        qmdf = list(np.atleast_1d(x.QMdf))
        if t_test:
            out.append(fmtt(x.QM, "F", x.QMp, d, df1=qmdf[0], df2=qmdf[1]))
        else:
            out.append(fmtt(x.QM, "QM", x.QMp, d, df=qmdf[0]))
        out.append("\n\n")
    beta = np.atleast_1d(x.beta).ravel()
    names = ["estimate", "se", "tval" if t_test else "zval"]
    cols = [fmtx(beta, d["est"]), fmtx(x.se, d["se"]), fmtx(x.zval, d["test"])]
    if t_test:
        names.append("df")
        cols.append(_dfcol(x.ddf, len(beta)))
    names += ["pval", "ci.lb", "ci.ub"]
    cols += [_fmtp_list(x.pval, d["pval"]), fmtx(x.ci_lb, d["ci"]), fmtx(x.ci_ub, d["ci"])]
    rn = _numrn(list(x.beta_names), num)
    out.append("Model Results (Location):\n\n" if is_ls else "Model Results:\n\n")
    out.append(_results_table(names, cols, rn, signif_stars, x.pval, x.int_only))
    if is_ls:
        alpha = np.atleast_1d(x.alpha).ravel()
        q = x.q
        if q > 1 and not _isna(x.QS):
            out.append("\n")
            out.append("Test of Scale Coefficients (coefficient%s%s):\n" % (" " if x.m_alpha == 1 else "s ", format_btt(x.att)))
            qsdf = list(np.atleast_1d(x.QSdf))
            if t_test:
                out.append(fmtt(x.QS, "F", x.QSp, d, df1=qsdf[0], df2=qsdf[1]))
            else:
                out.append(fmtt(x.QS, "QM", x.QSp, d, df=qsdf[0]))
            out.append("\n")
        names = ["estimate", "se", "tval" if t_test else "zval"]
        cols = [fmtx(alpha, d["est"]), fmtx(x.se_alpha, d["se"]), fmtx(x.zval_alpha, d["test"])]
        if t_test:
            names.append("df")
            cols.append(_dfcol(x.ddf_alpha, len(alpha)))
        names += ["pval", "ci.lb", "ci.ub"]
        cols += [_fmtp_list(x.pval_alpha, d["pval"]), fmtx(x.ci_lb_alpha, d["ci"]), fmtx(x.ci_ub_alpha, d["ci"])]
        stars = _stars(x.pval_alpha) if signif_stars else None
        fix = np.atleast_1d(getattr(x, "alpha_fix", np.zeros(len(alpha), dtype=bool)))
        for j in range(len(alpha)):
            for c in cols:
                if c[j] == "NA":
                    c[j] = "---" if fix[j] else "NA"
        rn = _numrn(list(x.alpha_names), num)
        if getattr(x, "randhet", False):
            om = [fmtx1(x.omega2, d["var"]), fmtx1(x.se_omega2, d["se"]), "---", "---",
                  fmtx1(x.ci_lb_omega2, d["ci"]), fmtx1(x.ci_ub_omega2, d["ci"])]
            if t_test:
                om = om[:2] + ["---"] + om[2:]
            for c, v in zip(cols, om):
                c.append(v)
            rn = rn + ["omega^2"]
            if stars is not None:
                stars = list(stars) + [""]
        nrow1 = len(rn) == 1
        if signif_stars:
            names = names + [""]
            cols = cols + [stars]
        out.append("\n")
        out.append("Model Results (Scale):\n\n")
        if nrow1:
            out.append(table_text(vector_lines(names, [c[0] for c in cols], gap=2)))
        else:
            out.append(table_text(df_lines(rn, names, cols, gap=2)))
    if signif_legend:
        out.append("\n---")
        out.append("\nSignif. codes:  " + _LEGEND + "\n")
    out.append("\n")
    return "".join(out)


def _fmtp_list(p, digits):
    from ._print import fmtp
    return fmtp(p, digits)


def _mh_tables(x, d):
    est = [fmtx1(x.beta[0], d["est"]), fmtx1(x.se, d["se"]), fmtx1(x.zval, d["test"]), fmtp1(x.pval, d["pval"]),
           fmtx1(x.ci_lb, d["ci"]), fmtx1(x.ci_ub, d["ci"])]
    nm = ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub"]
    ex = [fmtx1(math.exp(x.beta[0]), d["est"]), fmtx1(math.exp(x.ci_lb), d["ci"]), fmtx1(math.exp(x.ci_ub), d["ci"])]
    return nm, est, ["estimate", "ci.lb", "ci.ub"], ex


def render_mh(x, digits=None, showfit=False, **ddd):
    """R: print.rma.mh() and print.rma.peto()."""
    d = dg(getattr(x, "digits", None), digits)
    peto = type(x).__name__ == "RmaPeto"
    out = ["\n", "Equal-Effects Model (k = %d)\n" % x.k]
    if showfit:
        fs = x.fit_stats["ML"]
        out.append("\n")
        out.append(table_text(named_vector_lines(
            ["logLik", "deviance", "AIC", "BIC", "AICc"],
            fmtx([fs["ll"], fs["dev"], fs["AIC"], fs["BIC"], fs["AICc"]], d["fit"]), gap=2)))
    out.append("\n")
    I2, H2, QE = float(x.I2), float(x.H2), x.QE
    if not math.isnan(I2):
        out.append("I^2 (total heterogeneity / total variability):  " + fmtx1(I2, 2) + "%\n")
    if not math.isnan(H2):
        out.append("H^2 (total variability / sampling variability): " + fmtx1(H2, 2) + "\n")
    if not _isna(QE):
        out.append("\nTest for Heterogeneity: \n")
        dfq = (x.k_pos - 1) if peto else (x.k_yi - 1 if x.k_yi - 1 >= 0 else 0)
        out.append(fmtt(QE, "Q", x.QEp, d, df=dfq))
    if not (math.isnan(I2) and math.isnan(H2) and _isna(QE)):
        out.append("\n\n")
    nm, est, nm2, ex = _mh_tables(x, d)
    if peto or x.measure in ("OR", "RR", "IRR"):
        scale = "OR" if peto else x.measure
        out.append("Model Results (log scale):\n\n")
        out.append(table_text(vector_lines(nm, est, gap=2)))
        out.append("\nModel Results (%s scale):\n\n" % scale)
        out.append(table_text(vector_lines(nm2, ex, gap=2)))
        if not peto and x.measure == "OR":
            out.append("\n")
            MH, TA = fmtx1(x.MH, d["test"]), fmtx1(x.TA, d["test"])
            # R: fmtx() returns the text "NA" for a missing value, and is.na("NA") is FALSE, so R prints
            # "CMH = NA, df = 1, p-val = NA" (never "test value not computable") when every study is a double zero
            width = 1 if (MH == "NA" and TA == "NA") else max(len(MH), len(TA))
            out.append("Cochran-Mantel-Haenszel Test:    ")
            out.append("CMH = %s, df = 1,%s p-val %s\n" % (MH.rjust(width), " " * (len(str(x.k_pos)) - 1),
                                                            _fmtp_add0(x.MHp, d["pval"])))
            out.append("Tarone's Test for Heterogeneity: ")
            out.append("X^2 = %s, df = %s, p-val %s" % (TA.rjust(width), rnum(x.k_pos - 1),
                                                        _fmtp_add0(x.TAp, d["pval"])))
            out.append("\n")
        if not peto and x.measure == "IRR":
            out.append("\nMantel-Haenszel Test: ")
            if _isna(x.MH):
                out.append("test value not computable for these data")
            else:
                out.append("MH = %s, df = 1, p-val %s" % (fmtx1(x.MH, d["test"]), fmtp1(x.MHp, d["pval"], equal=True, sep=True)))
            out.append("\n")
    else:
        out.append("Model Results:\n\n")
        out.append(table_text(vector_lines(nm, est, gap=2)))
    out.append("\n")
    return "".join(out)


@spaced
def render_rma(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
    """print() for any rma object handled here."""
    if isinstance(x, tuple):
        raise TypeError
    n = type(x).__name__
    if n in ("RmaMh", "RmaPeto"):
        return render_mh(x, digits=digits, showfit=showfit)
    return render_uni(x, digits=digits, showfit=showfit, signif_stars=signif_stars, signif_legend=signif_legend, num=num)


# ---------------------------------------------------------------------------
# list.rma (predict, leave1out, blup, ...), vcovmat, confint, anova
# ---------------------------------------------------------------------------

def render_vcovmat(m, digits=4, tol=None):
    names = getattr(m, "names", None)
    if names is not None and any(z == "" for z in names):
        names = None
    m = np.asarray(m, dtype=float)
    if tol is None:
        tol = 10 * np.finfo(float).eps

    def fc(v, dgt, flag):
        if np.isnan(v):
            return None
        s = "%.*f" % (dgt, v)
        if flag == " " and v >= 0:
            s = " " + s
        return s

    def drop0(s):
        if "." in s:
            s = s.rstrip("0").rstrip(".") if False else s.rstrip("0")
            if s.endswith("."):
                s = s[:-1]
        return s

    xx = [[fc(v, digits, " ") for v in row] for row in m]
    nch = [len(drop0(s)) if s is not None else 0 for row in xx for s in row]
    dgt = max(0, min(digits, max(nch) - 3))
    flag = " " if np.any(m[~np.isnan(m)] < 0) else ""
    cells = []
    for row in m:
        r = []
        for v in row:
            if np.isnan(v):
                r.append("NA")
            elif abs(v) <= tol:
                r.append(".")
            else:
                r.append(fc(v, dgt, flag))
        cells.append(r)
    n = m.shape[0]
    cn = list(names) if names is not None else [str(i + 1) for i in range(m.shape[1])]
    rn = list(names) if names is not None else [str(i + 1) for i in range(n)]
    cols = [[cells[i][j] for i in range(n)] for j in range(m.shape[1])]
    return "\n" + table_text(df_lines(rn, cn, cols, gap=1)) + "\n"


def _row_name(s):
    """R: data.frame(row.names=) takes as.character() of numbers and logicals (1, not 1.0; TRUE, not True)."""
    if isinstance(s, (bool, np.bool_)):
        return "TRUE" if s else "FALSE"
    if isinstance(s, (float, np.floating)):
        return r_as_character_num(s)
    return str(s)


@spaced
def render_list(x, digits=None):
    """R: print.list.rma() (and print.default() of list(pred=<predict.rma>, vcov=<vcovmat>))."""
    raw = x.to_dict()
    if "pred" in raw and "vcov" in raw and hasattr(raw["pred"], "to_dict"):
        return ("$pred\n" + render_list(raw["pred"], digits) + "\n$vcov\n"
                + render_vcovmat(raw["vcov"]) + "\n")
    d = dg_stored(getattr(x, "digits", None), digits)
    if "transf" in raw and isinstance(raw["transf"], str):
        raise ValueError("invalid 'y' type in 'x && y'")
    ordered = list(raw)
    pos = ordered.index("slab")
    cols_k = [k for k in ordered[:pos] if k not in ("cr_lb", "cr_ub", "X_names", "Z_names")]
    transf = bool(raw.get("transf", False))
    if transf and "se" in cols_k:
        cols_k.remove("se")
    names, cols = [], []
    for k in cols_k:
        v = np.asarray(raw[k])
        nm = k.replace("_", ".")
        if v.ndim == 2:
            pre = "Z" if k == "Z" else "X"
            xn = getattr(x, pre + "_names", None)
            for j in range(v.shape[1]):
                if v.shape[1] == 1:   # data.frame(): a one-column matrix keeps its own column name
                    names.append(xn[j] if xn else pre)
                else:
                    names.append("%s.%s" % (pre, xn[j] if xn else (j + 1)))
                cols.append(rformat_num(v[:, j]))
            continue
        names.append(nm)
        if v.dtype.kind in "iubUOS" or nm in ("tau2.level", "gamma2.level"):
            cols.append(_col_strings(v))
        elif nm in _LIST_FMT:
            cols.append(fmtx(v, d[_LIST_FMT[nm]]))
        elif nm == "k":
            cols.append(fmtx(v, 0))
        else:
            cols.append(fmtx(v, d["est"]))
    from ._rhelp import make_names
    names = make_names(names)   # data.frame(check.names=TRUE)
    slab = [_row_name(s) for s in np.asarray(raw["slab"])]
    sel = raw.get("select")
    if sel is not None:
        idx = [i for i, s in enumerate(np.asarray(sel)) if s]
        cols = [[c[i] for i in idx] for c in cols]
        slab = [slab[i] for i in idx]
    return "\n" + table_text(df_lines(slab, names, cols, gap=1)) + "\n"


def render_confint_one(x, digits=None):
    d = dg_stored(getattr(x, "digits", None), digits)
    out = ["\n"]
    has_fixed = "fixed" in x
    if has_fixed:
        m = np.asarray(x.fixed, dtype=float)
        rows = list(getattr(x, "fixed_rows", None) or ["%d" % (i + 1) for i in range(m.shape[0])])
        cols = [fmtx(m[:, 0], d["est"]), fmtx(m[:, 1], d["ci"]), fmtx(m[:, 2], d["ci"])]
        out.append(table_text(df_lines(rows, list(x.fixed_cols), cols, gap=1)))
    if "random" in x:
        if has_fixed:
            out.append("\n")
        m = np.asarray(x.random, dtype=float)
        cols = [fmtx(m[:, j], d["var"]) for j in range(3)]
        cols[1] = [x.lb_sign[i] + s if not isinstance(x.lb_sign, str) else x.lb_sign + s for i, s in enumerate(cols[1])]
        cols[2] = [x.ub_sign[i] + s if not isinstance(x.ub_sign, str) else x.ub_sign + s for i, s in enumerate(cols[2])]
        out.append(table_text(df_lines(list(x.random_rows), list(x.random_cols), cols, gap=1)))
    out.append("\n")
    return "".join(out)


@spaced
def render_confint(x, digits=None):
    """print.confint.rma() / print.list.confint.rma() (a list of confint.rma objects)."""
    parts = getattr(x, "parts", None)
    if parts is not None:
        return "\n" + "\n".join(render_confint_one(p, digits)[1:-1] for p in parts) + "\n"
    return render_confint_one(x, digits)


@spaced
def render_anova(x, digits=None):
    d = dg_stored(getattr(x, "digits", None), digits)
    out = ["\n"]
    t_test = getattr(x, "test", "z") in ("knha", "adhoc", "t")
    cls = getattr(x, "class_", None) or []
    if x.type == "Wald.btt":
        what = "Location Coefficients" if "rma.ls" in cls else "Moderators"
        out.append("Test of %s (coefficient%s%s):\n" % (what, " " if x.m == 1 else "s ", format_btt(x.btt)))
        qmdf = list(np.atleast_1d(x.QMdf))
        out.append(fmtt(x.QM, "F", x.QMp, d, df1=qmdf[0], df2=qmdf[1]) if t_test else fmtt(x.QM, "QM", x.QMp, d, df=qmdf[0]))
        out.append("\n")
    elif x.type == "Wald.att":
        out.append("Test of Scale Coefficients (coefficient%s%s):\n" % (" " if x.m == 1 else "s ", format_btt(x.att)))
        qsdf = list(np.atleast_1d(x.QSdf))
        out.append(fmtt(x.QS, "F", x.QSp, d, df1=qsdf[0], df2=qsdf[1]) if t_test else fmtt(x.QS, "QS", x.QSp, d, df=qsdf[0]))
        out.append("\n")
    elif x.type in ("Wald.Xb", "Wald.Za"):
        xb = x.Xb if x.type == "Wald.Xb" else x.Za
        QM, QMdf, QMp = (x.QM, x.QMdf, x.QMp) if x.type == "Wald.Xb" else (x.QS, x.QSdf, x.QSp)
        qn = "QM" if x.type == "Wald.Xb" else "QS"
        out.append("Hypothesis:" if x.m == 1 else "Hypotheses:")
        hyp = list(x.hyp["1"])
        hrn = list(x.hyp[".rownames"])
        hw = max([len(h) for h in hyp] + [0])
        rw = max(len(r) for r in hrn)
        out.append(" " * rw + " " + "".ljust(hw) + " \n")
        for r, h in zip(hrn, hyp):
            out.append(r.ljust(rw) + " " + h.rjust(hw) + " \n")
        out.append("\nResults:\n")
        xb = np.atleast_1d(np.asarray(xb, dtype=float)).ravel()
        names = ["estimate", "se", "tval" if t_test else "zval"]
        cols = [fmtx(xb, d["est"]), fmtx(x.se, d["se"]), fmtx(x.zval, d["test"])]
        if t_test:
            names.append("df")
            cols.append(_dfcol(x.ddf, len(xb)))
        names.append("pval")
        cols.append(_fmtp_list(x.pval, d["pval"]))
        names.append("")
        cols.append(_stars(x.pval))
        rn = ["%d:" % (i + 1) for i in range(x.m)]
        out.append(table_text(df_lines(rn, names, cols, gap=1)))
        if not _isna(QM):
            out.append("\n")
            out.append("Test of Hypothesis:\n" if x.m == 1 else "Omnibus Test of Hypotheses:\n")
            qd = list(np.atleast_1d(QMdf))
            out.append(fmtt(QM, "F", QMp, d, df1=qd[0], df2=qd[1]) if t_test else fmtt(QM, qn, QMp, d, df=qd[0]))
            out.append("\n")
    elif x.type == "LRT":
        ff, fr = x.fit_stats_f, x.fit_stats_r
        fe = x.method in ("FE", "EE", "CE")
        names = ["df", "AIC", "BIC", "AICc", "logLik", "LRT", "pval", "QE"]
        cols = [[rnum(x.parms_f), rnum(x.parms_r)],
                fmtx([ff["AIC"], fr["AIC"]], d["fit"]), fmtx([ff["BIC"], fr["BIC"]], d["fit"]),
                fmtx([ff["AICc"], fr["AICc"]], d["fit"]), fmtx([ff["ll"], fr["ll"]], d["fit"]),
                ["", fmtx1(x.LRT, d["test"])], ["", fmtp1(x.pval, d["pval"])],
                fmtx([x.QE_f, x.QE_r], d["test"])]
        if not (fe or _isna(x.tau2_f) or _isna(x.tau2_r)):
            names.append("tau^2")
            cols.append(fmtx([x.tau2_f, x.tau2_r], d["var"]))
        cls_f = getattr(x, "class_f", [])
        if not ("rma.mv" in cls_f or "rma.ls" in cls_f):
            names.append("R^2")
            cols.append(["", fmtx1(x.R2, d["het"], "%")])
        out.append(table_text(df_lines(["Full", "Reduced"], names, cols, gap=1)))
    else:
        raise ValueError("Unknown anova type.")
    out.append("\n")
    return "".join(out)
