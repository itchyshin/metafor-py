# SPDX-License-Identifier: GPL-2.0-or-later
#
# Text output for metafor objects, translated from metafor 5.3-4 (pinned commit 0031b3e):
# print.rma.uni.r, print.summary.rma.r, print.escalc.r, print.list.rma.r, print.confint.rma.r,
# print.anova.rma.r, formatters.r (fmtx, fmtp, fmtt) and the helpers .print.vector, .print.table,
# .format.btt, .get.digits in misc.func.hidden.r.  Original R code Copyright (C) Wolfgang
# Viechtbauer; distributed here under GPL-2.0-or-later.  See src/metafor/PROVENANCE-S5.md.
"""Character-for-character re-implementation of metafor's print methods (no colour styling).

Every ``render_*`` function returns what R's ``print()`` would write to the console, including
the leading/trailing blank lines produced by ``.space()``.  ``str(obj)`` is that text without the
final newline, which is what ``paste(capture.output(print(obj)), collapse="\\n")`` yields in R.
"""

import math

import numpy as np

_WIDTH = 80  # R: getOption("width")
_DIGIT_NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")
_LEGEND = "0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1"


# ---------------------------------------------------------------------------
# digits (R: .get.digits; metafor stores the full named vector in x$digits, default all 4)
# ---------------------------------------------------------------------------

def _digits_dict(d):
    """The 'digits' attribute of a conv_*() result is a named vector; as a dict (others are returned as they are)."""
    if hasattr(d, "names") and hasattr(d, "values") and not isinstance(d, dict):
        return {n: int(v) for n, v in zip(d.names, d.values)}
    return d


def get_digits(xdigits=None, digits=None):
    res = {n: 4 for n in _DIGIT_NAMES}

    def _apply(d):
        d = _digits_dict(d)
        if isinstance(d, dict):
            for key, val in d.items():
                hit = [n for n in _DIGIT_NAMES if n.startswith(key)]
                if hit:
                    res[hit[0]] = val
        else:
            for n in _DIGIT_NAMES:
                res[n] = d

    if xdigits is not None:
        _apply(xdigits)
    o = mfopt_digits()
    if o is not None:
        _apply(o)
    if digits is not None:
        _apply(digits)
    if res["pval"] <= 1:
        res["pval"] = 2
    return res


def set_digits(digits=None):
    """R: .set.digits(digits, dmiss), the digits a fit stores in ``x$digits``.  Unlike get_digits() it does NOT read the
    ``digits`` package option (R reads an old global ``.digits`` object there, not the option), so an object fitted
    under ``setmfopt(digits = 2)`` and printed after the option is removed prints with 4 digits."""
    res = {n: 4 for n in _DIGIT_NAMES}
    if digits is not None:
        if isinstance(digits, dict):
            for key, tgt in zip(list(digits), pmatch_names(list(digits))):
                if tgt is not None:
                    res[tgt] = digits[key]
        else:
            first = np.ravel(digits).tolist()[0]
            res = {n: first for n in _DIGIT_NAMES}
    if res["pval"] <= 1:
        res["pval"] = 2
    return res


def pmatch_names(names):
    """R pmatch(names, c("est", "se", ...)): exact match first, then a unique partial match."""
    out, used = [], set()
    for n in names:
        hit = [t for t in _DIGIT_NAMES if t == n and t not in used]
        if not hit and n != "":
            cand = [t for t in _DIGIT_NAMES if t.startswith(n) and t not in used]
            hit = cand if len(cand) == 1 else []
        if hit:
            used.add(hit[0])
        out.append(hit[0] if hit else None)
    return out


def mfopt_digits():
    """The ``digits`` package option (``setmfopt(digits=...)``) or None.  R's .get.digits() applies it after the
    digits stored in the object and before an explicit ``digits`` argument; an unnamed vector longer than one
    element has no names to match and is ignored, as in R."""
    from . import mf_options
    if not isinstance(mf_options._STATE["value"], dict):
        return None
    o = mf_options.getmfopt("digits")
    if isinstance(o, dict) and len(o) == 1:
        return next(iter(o.values()))     # R: a length-one digits option applies to every part, whatever its name
    if isinstance(o, (list, tuple, np.ndarray)):
        o = list(np.ravel(o))
        return o[0] if len(o) == 1 else None
    return o


def spaced(f):
    """Decorator for a print renderer: R's ``.space()`` adds one empty line before and one after the output; with
    ``setmfopt(space = FALSE)`` both are dropped (empty lines inside the output stay)."""
    import functools

    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        out = f(*args, **kwargs)
        from .mf_options import space_on
        if isinstance(out, str) and not space_on():
            out = out[1:] if out.startswith("\n") else out
            out = out[:-1] if out.endswith("\n") else out
        return out
    return wrapper


# ---------------------------------------------------------------------------
# formatters (R: fmtx, fmtp, fmtt)
# ---------------------------------------------------------------------------

def _isna(v):
    return v is None or (isinstance(v, float) and math.isnan(v)) or (isinstance(v, np.floating) and np.isnan(v))


def fmtx1(v, digits=4, postfix="", thresh=None):
    if _isna(v):
        return "NA" + postfix
    if thresh is not None and abs(v) <= thresh:
        digits = 0
    if math.isinf(v):  # R: formatC(Inf, format="f", digits=d) is "Inf" (or "-Inf") right-justified to width d + 1
        return ("Inf" if v > 0 else "-Inf").rjust(int(digits) + 1) + postfix
    return "%.*f" % (int(digits), float(v)) + postfix


def fmtx(x, digits=4, postfix="", thresh=None):
    return [fmtx1(v, digits, postfix, thresh) for v in np.atleast_1d(x)]


def fmtp1(p, digits=4, equal=False, sep=False):
    digits = max(int(digits), 1)
    cutoff = "." + "0" * (digits - 1) + "1"
    eq = "=" if equal else ""
    sp = " " if sep else ""
    if _isna(p):
        return eq + sp + "NA"
    p = min(max(float(p), 0.0), 1.0)
    if p >= float(cutoff):
        return eq + sp + "%.*f" % (digits, p)
    return "<" + sp + cutoff


def fmtp(p, digits=4):
    return [fmtp1(v, digits) for v in np.atleast_1d(p)]


def rnum(v):
    """R's as.character()/paste() of a number (15 significant digits)."""
    if _isna(v):
        return "NA"
    v = float(v)
    if np.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    return "%.15g" % v


def fmtt(val, tname, pval, digits, df=None, df1=None, df2=None):
    d_test, d_pval = digits["test"], digits["pval"]
    tail = "%s = %s, p-val %s" % (tname, fmtx1(val, d_test), fmtp1(pval, d_pval, equal=True, sep=True))
    if df is not None:
        return "%s(df = %s) = %s, p-val %s" % (tname, rnum(df), fmtx1(val, d_test), fmtp1(pval, d_pval, equal=True, sep=True))
    if df1 is not None and df2 is not None:
        return "%s(df1 = %s, df2 = %s) = %s, p-val %s" % (tname, rnum(df1), rnum(round(float(df2), 2)),
                                                          fmtx1(val, d_test), fmtp1(pval, d_pval, equal=True, sep=True))
    return tail


def format_btt(btt):
    btt = sorted(int(b) for b in btt)
    if len(btt) <= 1:
        return "".join(str(b) for b in btt)
    sav = []
    while btt:
        d = [btt[i + 1] - btt[i] for i in range(len(btt) - 1)]
        first_run = 0  # rle(diff(btt))$lengths[1] when diff(btt)[1] == 1
        if d and d[0] == 1:
            while first_run < len(d) and d[first_run] == 1:
                first_run += 1
            sav += [str(btt[0]), ":", str(btt[first_run])]
            btt = btt[first_run + 1:]
            sav.append(",")
        else:
            sav += [str(btt[0]), ","]
            btt = btt[1:]
    return "".join(sav[:-1])


def symnum(pvals):
    """R: symnum(p, corr=FALSE, na=FALSE, cutpoints=c(0,.001,.01,.05,.1,1), symbols=c('***','**','*','.',' '))."""
    out = []
    for p in np.atleast_1d(pvals):
        if _isna(p):
            out.append("")
        elif p <= 0.001:
            out.append("***")
        elif p <= 0.01:
            out.append("**")
        elif p <= 0.05:
            out.append("*")
        elif p <= 0.1:
            out.append(".")
        else:
            out.append(" ")
    return out


def _r_scientific(v, digits=7):
    """R: scientific() in format.c -- (neg, kpower, nsig, roundingwidens) of a finite double at 'digits' significant digits.
    The decimal expansion comes from the exact binary value (R scales in long double; the two differ only for
    values within about 1e-16 relative of a rounding boundary)."""
    if v == 0:
        return 0, 0, 1, False
    neg = 1 if v < 0 else 0
    r = abs(v)
    m, e = ("%.*e" % (digits - 1, r)).split("e")
    kp = int(e)
    mant = m.replace(".", "").rstrip("0")
    nsig = max(len(mant), 1)
    # rounding carried into the next power of ten by the scientific form only, not by fixed notation with
    # rgt decimals (R: r + 0.5 / 10^rgt < 10^kpower)
    rg = min(max(digits - kp, 0), 22)
    widens = 0 < kp <= 22 and r + 0.5 / 10.0 ** rg < 10.0 ** kp
    return neg, kp, nsig, widens


def rformat_num(vals):
    """R's format() of a numeric column (formatReal, digits = 7): the smallest number of significant digits (at most 7)
    that shows every element to 7 significant digits, in fixed notation when its width is at most that of scientific
    notation (scipen = 0), otherwise in scientific notation.  Integer-typed input is formatted as integers."""
    if len(vals) and all(isinstance(v, (int, np.integer)) and not isinstance(v, (bool, np.bool_)) for v in vals):
        return [str(int(v)) for v in vals]
    vals = [float(v) for v in vals]
    neg_any, mxsl, rgt, mxns, mxe, mne, mxl = 0, -10 ** 9, -10 ** 9, -10 ** 9, -10 ** 9, 10 ** 9, -10 ** 9
    anyfin = False
    for v in vals:
        if math.isnan(v) or math.isinf(v):
            continue
        anyfin = True
        neg, kp, nsig, widens = _r_scientific(v)
        left = kp + 1 - (1 if widens else 0)
        sleft = neg + (1 if left <= 0 else left)
        right = nsig - kp - 1
        neg_any |= neg
        rgt, mxl, mxsl, mxns = max(rgt, right), max(mxl, left), max(mxsl, sleft), max(mxns, nsig)
        mxe, mne = max(mxe, kp), min(mne, kp)
    fixed, dec, d = True, 0, 0
    if anyfin:
        if mxl < 0:
            mxsl = 1 + neg_any
        rgt = min(max(rgt, 0), 350)
        wF = mxsl + rgt + (1 if rgt else 0)
        e = 2 if (mxe >= 100 or mne <= -100) else 1
        d = mxns - 1
        w = neg_any + (1 if d > 0 else 0) + d + 4 + e
        fixed = wF <= w
        dec = rgt
    out = []
    for v in vals:
        if math.isnan(v):
            out.append("NA")
        elif math.isinf(v):
            out.append("Inf" if v > 0 else "-Inf")
        elif fixed:
            out.append("%.*f" % (dec, v + 0.0))      # + 0.0: R prints -0 as 0
        else:
            out.append("%.*e" % (d, v + 0.0))
    return out


# ---------------------------------------------------------------------------
# data-frame / matrix / vector layout (R: print.data.frame -> print.matrix, .print.vector, .print.table)
# ---------------------------------------------------------------------------

def df_lines(rownames, colnames, cols, gap=1, left_cols=()):
    """Lines of print(<df of strings>, quote=FALSE, right=TRUE, print.gap=gap), wrapped at width 80."""
    nr = len(rownames)
    rw = max([len(r) for r in rownames] + [0])
    widths = [max([len(colnames[j])] + [len(c) for c in cols[j]]) for j in range(len(cols))]
    chunks, cur, tot = [], [], rw
    for j, w in enumerate(widths):
        if cur and tot + gap + w >= _WIDTH:   # R printMatrix: a column is added only while width + w[j] < R_print.width
            chunks.append(cur)
            cur, tot = [], rw
        cur.append(j)
        tot += gap + w
    if cur or not chunks:
        chunks.append(cur)

    def cell(j, s):
        return s.ljust(widths[j]) if j in left_cols else s.rjust(widths[j])

    lines = []
    for ch in chunks:
        lines.append(" " * rw + "".join(" " * gap + cell(j, colnames[j]) for j in ch))
        for i in range(nr):
            lines.append(rownames[i].ljust(rw) + "".join(" " * gap + cell(j, cols[j][i]) for j in ch))
    return lines


def vector_lines(names, vals, gap=2):
    """R: .print.vector() (no padding beyond the column width, gap spaces between columns)."""
    w = [max(len(n), len(v)) for n, v in zip(names, vals)]
    g = " " * gap
    return [g.join(n.rjust(k) for n, k in zip(names, w)), g.join(v.rjust(k) for v, k in zip(vals, w))]


def named_vector_lines(names, vals, gap=2):
    """R: print(<named character vector>, quote=FALSE, print.gap=gap) -- common width, gap after each cell."""
    w = max(len(s) for s in list(names) + list(vals))
    g = " " * gap
    return ["".join(n.rjust(w) + g for n in names), "".join(v.rjust(w) + g for v in vals)]


def table_text(lines):
    """R: .print.table() -- cat(x[i], "\\n") appends a space to every line."""
    return "".join(s + " \n" for s in lines)


# ---------------------------------------------------------------------------
# print.rma.uni / print.summary.rma
# ---------------------------------------------------------------------------

@spaced
def render_rma_uni(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False):
    from .rma_uni import NotImplementedInPort
    if getattr(x, "model", "rma.uni") != "rma.uni":
        raise NotImplementedInPort("Printing of models of type '%s' is not implemented (only rma.uni)." % x.model)
    if signif_legend is None:
        signif_legend = signif_stars
    dg = get_digits(getattr(x, "digits", None), digits)
    out = ["\n"]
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
        out.append("user-specified tau^2 value)" if x.tau2_fix else "tau^2 estimator: %s)" % meth)
    out.append("\n")
    if showfit:
        fs = x.fit_stats["REML" if meth == "REML" else "ML"]
        out.append("\n")
        out.append(table_text(named_vector_lines(
            ["logLik", "deviance", "AIC", "BIC", "AICc"],
            fmtx([fs["ll"], fs["dev"], fs["AIC"], fs["BIC"], fs["AICc"]], dg["fit"]), gap=2)))
    out.append("\n")

    tau2 = float(np.atleast_1d(x.tau2)[0])
    se_tau2 = x.se_tau2
    se_tau2 = float(np.atleast_1d(se_tau2)[0]) if se_tau2 is not None else float("nan")
    eps10 = np.finfo(float).eps * 10
    spec = "specified" if x.tau2_fix else "estimated"
    sevar = "" if math.isnan(se_tau2) else " (SE = %s)" % fmtx1(se_tau2, dg["sevar"])
    I2, H2 = float(x.I2), float(x.H2)
    R2 = getattr(x, "R2", None)
    if not fe:
        if x.int_only:
            out.append("tau^2 (%s amount of total heterogeneity): " % spec)
            out.append(fmtx1(tau2, dg["var"], thresh=eps10) + sevar + "\n")
            out.append("tau (square root of %s tau^2 value):      " % spec)
            out.append(fmtx1(math.sqrt(tau2), dg["var"], thresh=eps10) + "\n")
        else:
            have = not math.isnan(I2) or not math.isnan(H2)
            out.append("tau^2 (%s amount of residual heterogeneity):%s" % (spec, "     " if have else " "))
            out.append(fmtx1(tau2, dg["var"], thresh=eps10) + sevar + "\n")
            out.append("tau (square root of %s tau^2 value):%s" % (spec, "             " if have else "         "))
            out.append(fmtx1(math.sqrt(tau2), dg["var"], thresh=eps10) + "\n")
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
            out.append(fmtt(x.QE, "Q", x.QEp, dg, df=x.k - x.p))
        else:
            out.append("Test for Residual Heterogeneity:\n")
            out.append(fmtt(x.QE, "QE", x.QEp, dg, df=x.k - x.p))
        out.append("\n\n")

    t_test = x.test in ("knha", "adhoc", "t")
    if x.p > 1 and not _isna(x.QM):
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
    out.append("\n")
    return "".join(out)


# ---------------------------------------------------------------------------
# print.escalc, print.list.rma (predict / leave1out / ...), print.confint.rma, print.anova.rma
# ---------------------------------------------------------------------------

def _col_strings(arr):
    arr = np.asarray(arr)
    if arr.dtype.kind in "fc":
        return rformat_num(arr)
    if arr.dtype.kind in "iub":
        return [str(int(v)) for v in arr]
    return ["NA" if _isna(v) else str(v) for v in arr]


@spaced
def render_escalc(x, digits=None):
    dg = get_digits(getattr(x, "digits", None), digits)
    k = len(x)
    cols, names = [], []
    for name in x.keys():
        v = x[name]
        if name == x.yi_name:
            cols.append(fmtx(v, dg["est"]))
        elif name == x.vi_name:
            cols.append(fmtx(v, dg["var"]))
        else:
            cols.append(_col_strings(v))
        names.append(name)
    rn = [str(i + 1) for i in range(k)]
    return "\n" + table_text(df_lines(rn, names, cols, gap=1)) + "\n"


_LIST_FMT = {"pred": "est", "resid": "est", "se": "se", "ci.lb": "ci", "ci.ub": "ci", "cr.lb": "ci", "cr.ub": "ci",
             "pi.lb": "ci", "pi.ub": "ci", "zval": "test", "tval": "test", "Q": "test", "z": "test", "X2": "test",
             "pval": "pval", "Qp": "pval", "I2": "het", "H2": "het", "tau2": "var"}


@spaced
def render_list_rma(x, digits=None):
    """R: print.list.rma(); x is a ListRma whose columns precede the 'slab' element."""
    dg = get_digits(getattr(x, "digits", None), digits)
    raw = x.to_dict()
    ordered = list(raw)
    pos = ordered.index("slab")
    cols_k = [k for k in ordered[:pos] if k not in ("cr_lb", "cr_ub")]
    transf = bool(raw.get("transf", False))
    if transf and "se" in cols_k:
        cols_k.remove("se")
    names, cols = [], []
    for k in cols_k:
        v = np.asarray(raw[k])
        nm = k.replace("_", ".")
        if v.ndim == 2:  # X matrix (left as R would: format())
            for j in range(v.shape[1]):
                names.append("X.%d" % (j + 1) if not getattr(x, "X_names", None) else "X." + x.X_names[j])
                cols.append(rformat_num(v[:, j]))
            continue
        names.append(nm)
        if v.dtype.kind in "iubUOS" or nm in ("tau2.level", "gamma2.level"):
            cols.append(_col_strings(v))
        elif nm in _LIST_FMT:
            cols.append(fmtx(v, dg[_LIST_FMT[nm]]))
        elif nm == "k":
            cols.append(fmtx(v, 0))
        else:
            cols.append(fmtx(v, dg["est"]))
    slab = ["" if (isinstance(s, str) and s == "") else str(s) for s in np.asarray(raw["slab"])]
    sel = raw.get("select")
    if sel is not None:
        idx = [i for i, s in enumerate(np.asarray(sel)) if s]
        cols = [[c[i] for i in idx] for c in cols]
        slab = [slab[i] for i in idx]
    return "\n" + table_text(df_lines(slab, names, cols, gap=1)) + "\n"


@spaced
def render_confint(x, digits=None):
    dg = get_digits(getattr(x, "digits", None), digits)
    out = ["\n"]
    has_fixed = "fixed" in x
    if has_fixed:
        m = np.asarray(x.fixed, dtype=float)
        rows = list(getattr(x, "fixed_rows", None) or ["%d" % (i + 1) for i in range(m.shape[0])])
        cols = [fmtx(m[:, 0], dg["est"]), fmtx(m[:, 1], dg["ci"]), fmtx(m[:, 2], dg["ci"])]
        out.append(table_text(df_lines(rows, list(x.fixed_cols), cols, gap=1)))
    if "random" in x:
        if has_fixed:
            out.append("\n")
        m = np.asarray(x.random, dtype=float)
        cols = [fmtx(m[:, j], dg["var"]) for j in range(3)]
        cols[1] = [x.lb_sign + s for s in cols[1]]
        cols[2] = [x.ub_sign + s for s in cols[2]]
        out.append(table_text(df_lines(list(x.random_rows), list(x.random_cols), cols, gap=1)))
    out.append("\n")
    return "".join(out)


@spaced
def render_anova(x, digits=None):
    from .rma_uni import NotImplementedInPort
    dg = get_digits(getattr(x, "digits", None), digits)
    out = ["\n"]
    if x.type == "Wald.btt":
        out.append("Test of Moderators (coefficient%s%s):\n" % (" " if x.m == 1 else "s ", format_btt(x.btt)))
        qmdf = list(np.atleast_1d(x.QMdf))
        if x.test in ("knha", "adhoc", "t"):
            out.append(fmtt(x.QM, "F", x.QMp, dg, df1=qmdf[0], df2=qmdf[1]))
        else:
            out.append(fmtt(x.QM, "QM", x.QMp, dg, df=qmdf[0]))
        out.append("\n")
    elif x.type == "LRT":
        ff, fr = x.fit_stats_f, x.fit_stats_r
        fe = x.method in ("FE", "EE", "CE")
        names = ["df", "AIC", "BIC", "AICc", "logLik", "LRT", "pval", "QE"]
        cols = [[rnum(x.parms_f), rnum(x.parms_r)],
                fmtx([ff["AIC"], fr["AIC"]], dg["fit"]), fmtx([ff["BIC"], fr["BIC"]], dg["fit"]),
                fmtx([ff["AICc"], fr["AICc"]], dg["fit"]), fmtx([ff["ll"], fr["ll"]], dg["fit"]),
                ["", fmtx1(x.LRT, dg["test"])], ["", fmtp1(x.pval, dg["pval"])],
                fmtx([x.QE_f, x.QE_r], dg["test"])]
        if not (fe or _isna(x.tau2_f) or _isna(x.tau2_r)):
            names.append("tau^2")
            cols.append(fmtx([x.tau2_f, x.tau2_r], dg["var"]))
        names.append("R^2")
        cols.append(["", fmtx1(x.R2, dg["het"], "%")])
        out.append(table_text(df_lines(["Full", "Reduced"], names, cols, gap=1)))
    else:
        raise NotImplementedInPort("Printing of anova type '%s' is not implemented." % x.type)
    out.append("\n")
    return "".join(out)


def r_formals(formals):
    """R's argument matching for the formals that come before '...': a unique prefix of one of ``formals`` (R's names
    with '.' written '_', separated by blanks) is that argument, unless it is also given in full; a prefix of several
    is an error.  What matches none stays where it is (the function's ``**ddd``)."""
    import functools
    import inspect
    names = formals.split()

    def deco(f):
        params = inspect.signature(f).parameters

        @functools.wraps(f)
        def g(*args, **kwargs):
            ren = {}
            for i, k in enumerate(kwargs):
                if k in names or k in params:
                    continue
                hit = [n for n in names if n.startswith(k) and n not in kwargs]
                if len(hit) > 1:
                    raise TypeError("argument %d matches multiple formal arguments" % (len(args) + i + 1))
                if hit:
                    if hit[0] in ren.values():
                        raise TypeError('formal argument "%s" matched by multiple actual arguments'
                                        % hit[0].replace("_", "."))
                    ren[k] = hit[0]
            if ren:
                kwargs = {ren.get(k, k): v for k, v in kwargs.items()}
            return f(*args, **kwargs)
        return g
    return deco


def warn_graphics_args(ddd):
    """forest(), funnel() and radial() pass '...' on to R's graphics functions.  This version draws with matplotlib and
    does not, so say that the arguments have no effect here."""
    if ddd:
        import warnings
        from ._rhelp import MetaforWarning
        warnings.warn("Extra argument%s(%s) not applied: R passes '...' on to its graphics functions, this Python "
                      "version (which draws with matplotlib) does not." % ("s " if len(ddd) > 1 else " ",
                                                                         ", ".join("'%s'" % k for k in ddd)),
                      MetaforWarning, stacklevel=3)


def warn_extra_args(ddd):
    """R's .chkdots(): arguments a function does not know are disregarded with a warning, not refused."""
    if ddd:
        import warnings
        from ._rhelp import MetaforWarning
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(ddd) > 1 else " ",
                                                             ", ".join("'%s'" % k for k in ddd)),
                      MetaforWarning, stacklevel=3)
