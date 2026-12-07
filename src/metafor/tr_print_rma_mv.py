# SPDX-License-Identifier: GPL-2.0-or-later
#
# print.rma.mv (and print.summary.rma for rma.mv fits, i.e. showfit=TRUE), translated from metafor 5.3-4
# (print.rma.mv.r; helpers .get.footsym, .addfootsym, .print.vector from misc.func.hidden.r) and R's
# abbreviate() (base R, src/main/character.c stripchars(); ASCII names).
# Original R code Copyright (C) Wolfgang Viechtbauer; distributed here under GPL-2.0-or-later.
"""R-style console text for ``rma_mv()`` fits: ``render_rma_mv(x, ...)`` returns what R's ``print(x)`` prints."""
import math
import re
import statistics

import numpy as np

from ._print import _LEGEND, _isna, fmtp, fmtt, fmtx, fmtx1, format_btt, named_vector_lines, rnum, spaced, symnum, table_text
from .print_rma import _dfcol, df_lines, dg, vector_lines

_FOOTSYM = ("¹", "1)", "²", "2)", "³", "3)")    # R: .get.footsym() default
_SP_G = ("SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH", "PHYBM", "PHYPL", "PHYPD", "GEN", "GDIAG")
_CS_G = ("CS", "AR", "CAR", "ID", "SPEXP", "SPGAU", "SPLIN", "SPRAT", "SPSPH", "PHYBM", "PHYPL", "PHYPD")


# ---------------------------------------------------------------------------
# base R abbreviate(names, minlength = 4) (method "left.kept", use.classes = TRUE)
# ---------------------------------------------------------------------------

def _stripchars(s, minlen):
    """R's C routine stripchars() on an ASCII string (buffer semantics kept, including the fixed loop bound)."""
    b = list(s) + ["\0", "\0"]

    def slen():
        return b.index("\0")

    def rm(i):
        del b[i]
        b.append("\0")

    def sp(c):
        return c in " \t\n\r\f\v"

    def first(i):
        return sp(b[i - 1])

    def last(i):
        return (not sp(b[i - 1])) and (b[i + 1] == "\0" or sp(b[i + 1]))

    def vowel(i):
        return b[i] in "aeiou"

    def lower(i):
        return "a" <= b[i] <= "z"

    upper = slen() - 1
    j = 0
    for i in range(upper):
        if sp(b[i]):
            j += 1
        else:
            break
    b = b[j:] + ["\0"] * j
    upper = slen() - 1
    nspace = 0
    done = slen() < minlen
    if not done:
        jj = 1
        for i in range(upper, 0, -1):
            if sp(b[i]):
                if jj:
                    b[i] = "\0"
                else:
                    nspace += 1
            else:
                jj = 0
            if slen() - nspace <= minlen:
                done = True
                break
    if not done:
        for test in (lambda i: vowel(i) and last(i), lambda i: vowel(i) and not first(i),
                     lambda i: lower(i) and last(i), lambda i: lower(i) and not first(i)):
            for i in range(upper, 0, -1):
                if test(i):
                    rm(i)
                if slen() - nspace <= minlen:
                    done = True
                    break
            if done:
                break
    if not done:
        upper = slen() - 1
        for i in range(upper, 0, -1):
            if not first(i) and not sp(b[i]):
                rm(i)
            if slen() - nspace <= minlen:
                break
    n = slen()
    if n > minlen:
        for i in range(n - 1, 0, -1):
            if sp(b[i]):
                rm(i)
    return "".join(b[:slen()])


def abbreviate(names, minlength=4):
    """R: abbreviate(names.arg, minlength) with the defaults (use.classes = TRUE, method = "left.kept")."""
    old = [re.sub(r" +$", "", re.sub(r"^ +", "", str(s))) for s in names]
    uniq = list(dict.fromkeys(old))
    x = list(uniq)
    dup2 = [True] * len(uniq)
    while True:
        these = [i for i in range(len(uniq)) if dup2[i]]
        for i in these:
            x[i] = _stripchars(uniq[i], minlength)
        seen, dupl = set(), [False] * len(x)
        for i, v in enumerate(x):
            dupl[i] = v in seen
            seen.add(v)
        if not any(dupl):
            break
        minlength += 1
        dset = {x[i] for i in range(len(x)) if dupl[i]}
        dup2 = [dupl[i] or (x[i] in dset) for i in range(len(x))]
    m = dict(zip(uniq, x))
    return [m[s] for s in old]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def _vec(v):
    return [] if v is None else list(np.atleast_1d(v))


def _yn(v, n=None):
    v = [bool(z) for z in _vec(v)]
    if n is not None and len(v) == 1:
        v = v * n
    return ["yes" if z else "no" for z in v]


def _sqrt(v):
    return [math.sqrt(z) if not _isna(z) and z >= 0 else float("nan") for z in _vec(v)]


def _chr(v):
    return [rnum(z) if isinstance(z, (int, float, np.integer, np.floating)) and not isinstance(z, bool) else str(z)
            for z in _vec(v)]


def _inner_term(formula):
    """R: trimws(paste0(strsplit(paste0(x$formulas[[1]], collapse=""), "|", fixed=TRUE)[[1]][1], collapse=""))
    (a formula deparses as "~" followed by the right-hand side), cut to 15 characters + "[...]"."""
    f = str(formula)
    rhs = f.split("|")[0].strip()
    rhs = rhs[1:] if rhs.startswith("~") else rhs
    rhs = re.sub(r"\s+", " ", rhs).strip()
    rhs = re.sub(r"\s*([+*/-])\s*", r" \1 ", rhs).strip()
    inner = ("~" + rhs).strip()
    if len(inner) > 15:
        inner = inner[:15] + "[...]"
    return inner


def _mat(rn, cn, cols):
    """print(<character matrix>, quote=FALSE, right=TRUE, print.gap=2) through .print.table()."""
    return table_text(df_lines(rn, cn, cols, gap=2))


def _tcl_counts(tcl):
    if isinstance(tcl, dict) and "counts" in tcl:
        return [int(c) for c in tcl["counts"]]
    if isinstance(tcl, dict):
        return [int(c) for c in tcl.values()]
    return [int(c) for c in np.atleast_1d(tcl)]


def _rnum_g(v):
    """formatC(<number>) without digits: C's %g (as .print.vector() shows a numeric data frame cell)."""
    return "NA" if _isna(v) else "%g" % float(v)


def _cs_block(est, sqrt_, fix_e, corr, fix_c, struct, r1, r2):
    rn = [r1, r2]
    cols = [[est[0], corr[0] if corr else "NA"], [sqrt_[0], ""], [fix_e[0], fix_c[0] if fix_c else "no"]]
    if struct == "ID":
        rn, cols = rn[:1], [c[:1] for c in cols]
    return _mat(rn, ["estim", "sqrt", "fixed"], cols)


def _vc_term(x, which, d):
    """One '~ inner | outer' term (which = 'g' or 'h'): the outer/inner lines and the table(s)."""
    g = which == "g"
    struct = x.struct[0 if g else 1]
    names = list(getattr(x, which + "_names"))
    nlev = _vec(getattr(x, which + "_nlevels"))
    nlev_f = _vec(getattr(x, which + "_nlevels_f"))
    lev_f = getattr(x, which + "_levels_f")
    lev_k = _vec(getattr(x, which + "_levels_k"))
    comb_k = _vec(getattr(x, which + "_levels_comb_k"))
    v2 = x.tau2 if g else x.gamma2
    cr = x.rho if g else x.phi
    fix_v = x.vc_fix["tau2" if g else "gamma2"]
    fix_c = x.vc_fix["rho" if g else "phi"]
    est, sq, crs = fmtx(_vec(v2), d["var"]), fmtx(_sqrt(v2), d["var"]), fmtx(_vec(cr), d["var"])
    vnm, cnm = ("tau^2", "rho") if g else ("gamma^2", "phi")
    out = []
    sp = struct in _SP_G
    if sp:
        inner = _inner_term(x.formulas[0 if g else 1])
    else:
        inner = names[0]
    outer = names[-1]
    mng = max(len(inner), len(outer))
    out.append("outer factor: " + outer + " " * max(0, mng - len(outer)) + " (nlvls = " + rnum(nlev[1]) + ")")
    out.append("\n")
    lab = "inner term:   " if sp else "inner factor: "
    out.append(lab + inner + " " * max(0, mng - len(inner)) + " (nlvls = " + rnum(nlev_f[0]) + ")")
    out.append("\n\n")
    if struct in _CS_G:
        r1 = "tau^2    " if g else "gamma^2  "
        out.append(_cs_block(est, sq, _yn(fix_v), crs, _yn(fix_c), struct, r1, cnm))
    if struct in ("HCS", "HAR", "DIAG"):
        lv = [str(z) for z in lev_f[0]]
        cols = [est + [crs[0] if crs else "NA"], sq + [""], _chr(lev_k) + [""], _yn(fix_v) + _yn(fix_c)[:1],
                lv + [""]]
        if len(est) == 1:
            rn = ["tau^2   " if g else "gamma^2 ", cnm]
        else:
            rn = ["%s.%d  " % (vnm, i + 1) for i in range(len(est))] + [cnm]
        if struct == "DIAG":
            rn, cols = rn[:len(est)], [c[:len(est)] for c in cols]
        out.append(_mat(rn, ["estim", "sqrt", "k.lvl", "fixed", "level"], cols))
    if struct in ("UN", "UNR"):
        lv = [str(z) for z in lev_f[0]]
        nk = len(lev_k)
        if struct == "UN":
            cols = [est, sq, _chr(lev_k), _yn(fix_v), lv]
        else:
            cols = [est * nk, sq * nk, _chr(lev_k), _yn(fix_v, nk) if len(_vec(fix_v)) == 1 else _yn(fix_v), lv]
        rn = [vnm] if nk == 1 else ["%s.%d  " % (vnm, i + 1) for i in range(nk)]
        out.append(_mat(rn, ["estim", "sqrt", "k.lvl", "fixed", "level"], cols))
        out.append("\n")
        n = 2 if len(crs) == 1 else int(nlev_f[0])
        G = [["NA"] * n for _ in range(n)]
        Gi = [["NA"] * n for _ in range(n)]
        low = [(i, j) for j in range(n) for i in range(n) if i > j]     # R: lower.tri() in column-major order
        ck = _chr(comb_k)
        fc = _yn(fix_c, len(low)) if len(_vec(fix_c)) == 1 else _yn(fix_c)
        for t, (i, j) in enumerate(low):
            G[i][j] = crs[t % len(crs)]
            G[j][i] = ""
            Gi[j][i] = ck[t % len(ck)]
            Gi[i][j] = fc[t % len(fc)]
        for i in range(n):
            G[i][i] = "1"
            Gi[i][i] = "-"
        ab = abbreviate(lv)
        cn = ["%s.%s" % (cnm, a) for a in ab] + [""] + ab
        cols = [[G[i][j] for i in range(n)] for j in range(n)] + [[""] * n] + [[Gi[i][j] for i in range(n)] for j in range(n)]
        out.append(_mat(lv, cn, cols))
    if struct == "GEN":
        rn = names[:-1]
        Gm = np.asarray(x.G if g else x.H, dtype=float)
        sd = np.sqrt(np.diag(Gm))
        C = Gm / np.outer(sd, sd)
        np.fill_diagonal(C, 1.0)                  # R: cov2cor() sets the diagonal to exactly 1
        n = C.shape[0]
        info = [[fmtx1(C[i, j], d["var"]) for j in range(n)] for i in range(n)]
        low = [(i, j) for j in range(n) for i in range(n) if i > j]
        fc = _yn(fix_c, len(low)) if len(_vec(fix_c)) == 1 else _yn(fix_c)
        for t, (i, j) in enumerate(low):
            info[i][j] = fc[t]
        for i in range(n):
            info[i][i] = "-"
        cn = ["estim", "sqrt", "fixed", "rho:" if g else "phi:"] + abbreviate(rn)
        cols = [est, sq, _yn(fix_v), [""] * len(est)] + [[info[i][j] for i in range(n)] for j in range(n)]
        out.append(_mat(rn, cn, cols))
    if struct == "GDIAG":
        out.append(_mat(names[:-1], ["estim", "sqrt", "fixed"], [est, sq, _yn(fix_v)]))
    out.append("\n")
    return out


# ---------------------------------------------------------------------------
# print.rma.mv
# ---------------------------------------------------------------------------

@spaced
def render_rma_mv(x, digits=None, showfit=False, signif_stars=True, signif_legend=None, num=False, legend=None):
    """R: print.rma.mv(x, digits, showfit, signif.stars, signif.legend, ...) as a string.

    ``legend``: R's ``legend`` argument passed through ``...``: None (default: TRUE for robust fits), True/False, or
    float('nan') / "NA" (no legend and no footnote symbols).  ``num``: number the rows of the coefficient table.
    """
    if not hasattr(x, "sigma2") or not hasattr(x, "k"):        # R: .chkclass(class(x), must="rma.mv")
        raise TypeError("Argument 'x' must be an object of class \"rma.mv\".")
    if signif_legend is None:
        signif_legend = signif_stars
    d = dg(getattr(x, "digits", None), digits)
    is_rob = type(x).__name__.startswith("Robust") or getattr(x, "robumethod", None) is not None
    footsym = list(_FOOTSYM)
    if legend is None:
        legend = bool(is_rob)
    elif (isinstance(legend, str) and legend == "NA") or (isinstance(legend, float) and math.isnan(legend)):
        legend = False
        footsym = [""] * 6
    else:
        legend = bool(legend)
    out = ["\n"]
    out.append("Multivariate Meta-Analysis Model (k = %d; method: %s)" % (x.k, x.method))
    if showfit:
        out.append("\n")
        fs = x.fit_stats["REML" if x.method == "REML" else "ML"]
        out.append("\n")
        out.append(table_text(named_vector_lines(
            ["logLik", "Deviance", "AIC", "BIC", "AICc"],
            fmtx([fs["ll"], fs["dev"], fs["AIC"], fs["BIC"], fs["AICc"]], d["fit"]), gap=2)))
        out.append("\n")
    else:
        out.append("\n\n")
    out.append("Variance Components:")
    if not x.withS and not x.withG and not x.withH:
        out.append(" none")
        out.append("\n\n")
    else:
        out.append("\n\n")
        if x.withS:
            s2 = _vec(x.sigma2)
            cols = [fmtx(s2, d["var"]), fmtx(_sqrt(s2), d["var"]), _chr(x.s_nlevels), _yn(x.vc_fix["sigma2"]),
                    [str(z) for z in _vec(x.s_names)], _yn(getattr(x, "Rfix", [False] * len(s2)), len(s2))]
            cn = ["estim", "sqrt", "nlvls", "fixed", "factor", "R"]
            if not x.withR:
                cols, cn = cols[:5], cn[:5]
            rn = ["sigma^2  "] if len(s2) == 1 else ["sigma^2.%d" % (i + 1) for i in range(len(s2))]
            out.append(_mat(rn, cn, cols))
            out.append("\n")
        if x.withG:
            out += _vc_term(x, "g", d)
        if x.withH:
            out += _vc_term(x, "h", d)
    if not _isna(x.QE):
        if x.int_only:
            out.append("Test for Heterogeneity:\n")
            out.append(fmtt(x.QE, "Q", x.QEp, d, df=x.QEdf))
        else:
            out.append("Test for Residual Heterogeneity:\n")
            out.append(fmtt(x.QE, "QE", x.QEp, d, df=x.QEdf))
        out.append("\n\n")
    if is_rob:
        out.append("Number of estimates:   " + rnum(x.k) + "\n")
        out.append("Number of clusters:    " + rnum(x.n) + "\n")
        out.append("Estimates per cluster: ")
        tcl = _tcl_counts(x.tcl)
        if all(t == tcl[0] for t in tcl):
            out.append(rnum(tcl[0]))
        else:
            out.append("%d-%d (mean: %s, median: %s)" % (min(tcl), max(tcl), fmtx1(float(np.mean(tcl)), 2),
                                                          rnum(round(float(statistics.median(tcl)), 2))))
        out.append("\n\n")
    t_test = x.test in ("knha", "adhoc", "t")
    if x.p > 1 and not _isna(x.QM):
        out.append("Test of Moderators (coefficient%s%s):%s\n" % (" " if x.m == 1 else "s ", format_btt(x.btt),
                                                                   footsym[0] if is_rob else ""))
        qmdf = list(np.atleast_1d(x.QMdf))
        if t_test:
            out.append(fmtt(x.QM, "F", x.QMp, d, df1=qmdf[0], df2=qmdf[1]))
        else:
            out.append(fmtt(x.QM, "QM", x.QMp, d, df=qmdf[0]))
        out.append("\n\n")
    beta = np.atleast_1d(x.beta).ravel()
    p = len(beta)
    names = ["estimate", "se", "tval" if t_test else "zval"]
    cols = [fmtx(beta, d["est"]), fmtx(x.se, d["se"]), fmtx(x.zval, d["test"])]
    footed = t_test and is_rob and footsym[0] != ""
    if t_test:
        names.append("df")
        ddf = np.round(np.atleast_1d(np.asarray(x.ddf, dtype=float)), 2)
        ddf = np.repeat(ddf, p) if len(ddf) == 1 else ddf
        if footed:
            cols.append([rnum(v) for v in ddf])          # .addfootsym() paste0()s the numeric column
        elif x.int_only:
            cols.append([_rnum_g(ddf[0])])               # .print.vector(): formatC() of the numeric cell
        else:
            cols.append(_dfcol(ddf, p))                  # print.data.frame(): format() of the column
    names += ["pval", "ci.lb", "ci.ub"]
    cols += [fmtp(x.pval, d["pval"]), fmtx(x.ci_lb, d["ci"]), fmtx(x.ci_ub, d["ci"])]
    if footed:                                           # R: .addfootsym(res.table, 2:7, footsym[1])
        for j in range(1, 7):
            names[j] = names[j] + footsym[0]
            cols[j] = [c + " " for c in cols[j]]
    rn = [str(z) for z in (getattr(x, "xnames", None) if getattr(x, "xnames", None) is not None else getattr(x, "beta_names"))]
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
        out.append(table_text(df_lines(rn, names, cols, gap=2)))
    if signif_legend or legend:
        out.append("\n---")
    if signif_legend:
        out.append("\nSignif. codes:  " + _LEGEND + "\n")
    if is_rob and legend:
        out.append("\n")
        out.append(footsym[1] + " results based on cluster-robust inference (var-cov estimator: " + str(x.vbest))
        what = "t-test and confidence interval" if x.int_only else "t/F-tests and confidence intervals"
        if getattr(x, "robumethod", "default") == "default":
            out.append(",\n   approx " + what + ", df: residual method)")
        elif (getattr(x, "coef_test", None) == "Satterthwaite" and getattr(x, "conf_test", None) == "Satterthwaite"
              and getattr(x, "wald_test", None) == "HTZ"):
            out.append(",\n   approx " + what + ", df: Satterthwaite approx)")
        else:
            out.append(")")
        out.append("\n")
    out.append("\n")
    return "".join(out)


def render_summary_rma_mv(x, digits=None, signif_stars=True, signif_legend=None, **ddd):
    """R: print(summary(x)) for an rma.mv fit (print.summary.rma -> print.rma.mv with showfit = TRUE)."""
    return render_rma_mv(x, digits=digits, showfit=True, signif_stars=signif_stars, signif_legend=signif_legend, **ddd)
