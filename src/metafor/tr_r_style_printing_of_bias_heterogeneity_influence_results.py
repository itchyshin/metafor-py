# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of print.fsn(), print.regtest(), print.ranktest(), print.tes(), print.hc.rma.uni(),
# print.hettest(), print.vif.rma() and print.infl.rma.uni() (with the parts of print.list.rma(),
# .print.vector(), .print.table() and .space() they use) from the R package 'metafor' 5.3-4.
# Original R code Copyright (C) Wolfgang Viechtbauer.  Same licence (GPL-2.0-or-later).
"""R-identical text for the results of fsn, regtest, ranktest, tes, hc, hettest, vif and influence.

Every ``render_*`` function returns what R's ``print()`` writes to the console (no colour styling),
including the blank lines that R's ``.space()`` adds.  ``render_bias_result()`` dispatches on the
result class.  Only differences from R:

* ``render_vif()`` with a coefficient table needs the full table (estimate, se, zval/tval, df, pval,
  ci.lb, ci.ub and row names).  ``vif(table=True)`` currently stores only estimate and se; pass a
  completed table, or the function raises ``NotImplementedError``.
* R's ``message("No values to print.")`` (``infonly=True`` with no influential study) goes to
  stderr in R; here the function returns ``""`` and sends the message as a Python warning.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.
"""

import math
import re
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import quantile7 as _q7

from ._print import df_lines, rformat_num, spaced, table_text, vector_lines
from .mf_options import space_on
from ._rhelp import r_as_character_num, r_round
from .fmt import fmtp as _fmtp
from .fmt import fmtt as _fmtt
from .fmt import fmtx as _fmtx

_DIGIT_NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")


# ---------------------------------------------------------------------------------------------------------
# helpers (R: .get.digits, fmtx/fmtp scalars, cat() of a number)
# ---------------------------------------------------------------------------------------------------------

def _apply_digits(res, d):
    if d is None:
        return
    if isinstance(d, dict):
        for key, val in d.items():
            hit = [n for n in _DIGIT_NAMES if n.startswith(key)]
            if hit:
                res[hit[0]] = val
        return
    if isinstance(d, (list, tuple, np.ndarray)):
        d = list(np.ravel(d))
        if len(d) == len(_DIGIT_NAMES):  # a full digits vector stored in a result (named in this order)
            for n, v in zip(_DIGIT_NAMES, d):
                res[n] = v
            return
        d = d[0]  # R: an unnamed vector means its first element for every field
    for n in _DIGIT_NAMES:
        res[n] = d


def get_digits(xdigits=None, digits=None):
    """R: .get.digits(digits, xdigits, dmiss = FALSE), including the setmfopt(digits=) override."""
    from ._print import mfopt_digits
    res = {n: 4 for n in _DIGIT_NAMES}
    _apply_digits(res, xdigits)
    _apply_digits(res, mfopt_digits())
    _apply_digits(res, digits)
    if res["pval"] <= 1:
        res["pval"] = 2
    return res


def print_digits(xdigits, digits):
    """R's print methods of these results have ``digits = x$digits`` and pass ``dmiss = FALSE``: the digits stored with
    the object win over the ``digits`` package option."""
    return get_digits(xdigits, xdigits if digits is None else digits)


def stored_digits(x, digits, model):
    """``x$digits`` as R's functions store it in a result: from a fitted model its digits and the package option
    (.get.digits()), else 4 (.set.digits()); an explicit ``digits`` wins in both cases."""
    if model:
        return get_digits(getattr(x, "digits", None), digits)
    res = {n: 4 for n in _DIGIT_NAMES}
    _apply_digits(res, digits)
    if res["pval"] <= 1:
        res["pval"] = 2
    return res


def _g(x, name, default=None):
    key = name.replace(".", "_")
    if isinstance(x, dict):
        return x.get(name, x.get(key, default))
    return getattr(x, key, getattr(x, name, default) if hasattr(x, name) else default)


def _isna(v):
    return v is None or (isinstance(v, (float, np.floating)) and math.isnan(v))


def _fx(v, digits, flag=""):
    return _fmtx(float("nan") if v is None else float(v), digits=float(digits), flag=flag).values[0]


def _fxv(v, digits):
    return list(_fmtx(np.asarray(v, dtype=float), digits=float(digits)).values)


def _fp(p, digits, equal=False, sep=False):
    return _fmtp(float("nan") if p is None else float(p), digits=float(digits), equal=equal, sep=sep).values[0]


def _cat_num(v):
    """cat(<double>): up to 7 significant digits."""
    v = float(v)
    if math.isnan(v):
        return "NA"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    s = "%.7g" % v
    if "e" in s:
        return s
    return s.rstrip("0").rstrip(".") if "." in s else s


def _paste_num(v):
    """paste()/as.character() of a number (15 significant digits)."""
    if isinstance(v, (int, np.integer)) and not isinstance(v, bool):
        return str(int(v))
    return r_as_character_num(float(v))


def _rsign(v):
    return 0.0 if v == 0 else math.copysign(1.0, v)


def _make_names(names):
    """R: make.names(names, unique = TRUE) as used by data.frame(check.names = TRUE)."""
    out = []
    for n in names:
        s = re.sub(r"[^A-Za-z0-9._]", ".", str(n))
        if s == "" or not re.match(r"^([A-Za-z]|\.(?![0-9]))", s):
            s = "X" + s
        out.append(s)
    seen = {}
    for i, s in enumerate(out):
        if s in seen:
            seen[s] += 1
            out[i] = "%s.%d" % (s, seen[s])
        else:
            seen[s] = 0
    return out


# ---------------------------------------------------------------------------------------------------------
# print.fsn
# ---------------------------------------------------------------------------------------------------------

def _chkclass(x, cls):
    """R: .chkclass(class(x), must=cls) of the print methods.  A mapping (the fields of a result) and a result object without a recorded class are
    let through; a result of another class, or something that is no result at all (a number, a string), stops with R's message."""
    if isinstance(x, (dict, list, tuple)):
        return
    c = getattr(x, "_cls", None)
    if c == cls or (c is None and (hasattr(x, "digits") or hasattr(x, "to_dict"))):
        return
    raise TypeError("Argument 'x' must be an object of class \"%s\"." % cls)


@spaced
def render_fsn(x, digits=None):
    """R: print.fsn()."""
    _chkclass(x, "fsn")
    d = print_digits(_g(x, "digits"), digits)
    typ = _g(x, "type")
    est, pval, alpha, target = _g(x, "est"), _g(x, "pval"), _g(x, "alpha"), _g(x, "target")
    o = ["\n", "Fail-safe N Calculation Using the %s Approach" % typ, "\n\n"]
    if typ in ("Rosenthal", "Binomial"):
        o += ["Observed Significance Level: ", _fp(pval, d["pval"]), "\n",
              "Target Significance Level:   ", _cat_num(r_round(alpha, d["pval"]))]
    if typ == "Orwin":
        o += ["Average Effect Size: ", _fx(est, d["est"]), "\n",
              "Target Effect Size:  ", _fx(target, d["est"])]
    if typ == "Rosenberg":
        fl = " " if (not _isna(est) and est < 0) else ""
        o += ["Average Effect Size:         ", _fx(est, d["est"], flag=fl), "\n",
              "Observed Significance Level: ", fl, _fp(pval, d["pval"]), "\n",
              "Target Significance Level:   ", fl, _cat_num(r_round(alpha, d["pval"]))]
    if typ == "General":
        est_fsn, fsnum = _g(x, "est.fsn"), _g(x, "fsnum")
        fl = " " if (not _isna(est) and est < 0) else ""
        fr = " " if (not _isna(est_fsn) and est_fsn < 0) else ""
        o += ["Average Effect Size:         ", _fx(est, d["est"], flag=fl)]
        if fsnum > 0:
            o += [" (with file drawer: ", _fx(est_fsn, d["est"], flag=fr), ")"]
        o.append("\n")
        if _g(x, "method") not in ("FE", "EE", "CE"):
            o += ["Amount of Heterogeneity:     ", _fx(_g(x, "tau2"), d["var"], flag=fl)]
            if fsnum > 0:
                o += [" (with file drawer: ", _fx(_g(x, "tau2.fsn"), d["var"], flag=fr), ")"]
            o.append("\n")
        o += ["Observed Significance Level: ", fl, _fp(pval, d["pval"])]
        if fsnum > 0:
            o += [" (with file drawer: ", fr, _fp(_g(x, "pval.fsn"), d["pval"]), ")"]
        o.append("\n")
        if _isna(target):
            o += ["Target Significance Level:   ", fl, _cat_num(r_round(alpha, d["pval"]))]
        else:
            o += ["Target Effect Size:          ", _fx(target, d["est"], flag=fl)]
    ub = _g(x, "ub.sign") or ""
    o += ["\n\n", "Fail-safe N: ", ub + _paste_num(_g(x, "fsnum")), "\n", "\n"]
    return "".join(o)


# ---------------------------------------------------------------------------------------------------------
# print.regtest
# ---------------------------------------------------------------------------------------------------------

_PRED_TEXT = {"sei": "Predictor: standard error", "vi": "Predictor: sampling variance", "ni": "Predictor: sample size",
              "ninv": "Predictor: inverse of the sample size", "sqrtni": "Predictor: square root sample size",
              "sqrtninv": "Predictor: inverse of the square root sample size"}
_LIMIT_TEXT = {"sei": "Limit Estimate (as sei -> 0):   ", "vi": "Limit Estimate (as vi -> 0):    ",
               "ninv": "Limit Estimate (as ni -> inf):  ", "sqrtninv": "Limit Estimate (as ni -> inf):  "}


def _fmt_pval_r(pv, digits):
    """R: format.pval(pv, digits = digits) for finite p-values (eps = .Machine$double.eps)."""
    from .tr_print_permutest_gosh_profile_selmodel import format_real
    eps = 2.220446049250313e-16
    pv = [float(v) for v in pv]
    r = [""] * len(pv)
    is0 = [v < eps for v in pv]
    rr = []
    if not all(is0):
        idx = [i for i, z in enumerate(is0) if not z]
        sub = [pv[i] for i in idx]
        expo = [math.floor(math.log10(v if v > 0 else 1e-50)) for v in sub]
        fixp = [e >= -3 or v == 0 for e, v in zip(expo, sub)]
        rr = [""] * len(sub)
        for sel in (True, False):
            ii = [i for i, f in enumerate(fixp) if f == sel]
            if ii:
                for i, s in zip(ii, format_real([sub[i] for i in ii], digits, nan_text="NA")):
                    rr[i] = s
        for i, s in zip(idx, rr):
            r[i] = s
    if any(is0):
        dg = max(1, digits - 2)
        if rr:
            nc = max(len(s) for s in rr)
            if dg > 1 and dg + 6 > nc:
                dg = max(1, nc - 7)
            sep = "" if (dg == 1 and nc <= 6) else " "
        else:
            sep = "" if dg == 1 else " "
        s0 = format_real([eps], dg, nan_text="NA")[0]
        for i, z in enumerate(is0):
            if z:
                r[i] = "<" + sep + s0
    return r


def _named_vector_text(names, vals):
    """R: print(<named numeric vector>) with the cells already formatted: common width, one space after each cell,
    wrapped at width 80."""
    w = max(len(s) for s in list(names) + list(vals))
    per = max(1, 80 // (w + 1))
    out = []
    for a in range(0, len(names), per):
        out.append("".join(n.rjust(w) + " " for n in names[a:a + per]) + "\n")
        out.append("".join(v.rjust(w) + " " for v in vals[a:a + per]) + "\n")
    return "".join(out)


def _print_summary_lm(fit, digits=4):
    """R: print(summary(lm(yi ~ 0 + X, weights = 1/vi))) as regtest(model = "lm", ret.fit = TRUE) prints it (full-rank
    model matrix, no intercept term in the formula, so the uncentred R-squared)."""
    from scipy import stats as _st
    from .tr_print_permutest_gosh_profile_selmodel import format_real
    w = np.asarray(fit["weights"], dtype=float)
    res = np.asarray(fit["residuals"], dtype=float)
    f = np.asarray(fit["fitted_values"], dtype=float)
    cn = list(fit["coef_names"])
    est, se, tv, pv = (np.asarray(fit[k], dtype=float) for k in ("coef", "se", "t", "p"))
    n, p, rdf = len(res), len(cn), int(fit["df_residual"])
    mss = float(np.sum(w * f ** 2))
    rss = float(np.sum(w * res ** 2))
    wr = np.sqrt(w) * res
    resvar = rss / rdf if rdf > 0 else float("nan")
    sigma = math.sqrt(resvar) if rdf > 0 else float("nan")
    o = ["\nCall:\nlm(formula = yi ~ 0 + X, weights = 1/vi)\n\n"]
    o.append(("Weighted " if float(np.ptp(w)) != 0 else "") + "Residuals:\n")
    if rdf > 5:
        rq = np.asarray(_q7(wr, [0, 0.25, 0.5, 0.75, 1]), dtype=float)
        mx = float(np.max(np.abs(rq)))
        rq = r_round(rq, math.floor(max(0.0, 5 - math.log10(mx)) + 0.5) if mx > 0 else 5)   # R >= 4.4 zapsmall(): no ceiling; round() takes floor(digits + 0.5)
        o.append(_named_vector_text(["Min", "1Q", "Median", "3Q", "Max"], format_real(list(rq), digits, nan_text="NA")))
    elif rdf > 0:
        o.append(_named_vector_text([str(i + 1) for i in range(n)], format_real(list(wr), digits, nan_text="NA")))
    else:
        o.append("ALL %d residuals are 0: no residual degrees of freedom!\n" % p)
    o.append("\nCoefficients:\n")
    # printCoefmat(): Estimate and Std. Error formatted jointly, t value to dig.tst digits, p-values by format.pval
    dig_tst = max(1, min(5, digits - 1))
    xm = {"e": est, "s": se, "t": tv, "p": pv}
    cs = np.concatenate([est, se])
    ina = {k: np.isnan(v) for k, v in xm.items()}
    cf = {k: [""] * p for k in xm}
    fin = np.isfinite(cs)
    if fin.any():
        acs = np.abs(cs[fin])
        acs = acs[acs != 0]
        digmin = 1 + (math.floor(math.log10(float(acs.min()))) if len(acs) else 0)
        rnd = max(1, digits - digmin)
        rcs = [float(v) for v in r_round(cs, rnd)]
        fm = format_real(rcs, digits, nan_text="NA")
        cf["e"], cf["s"] = [s.strip() for s in fm[:p]], [s.strip() for s in fm[p:]]
    cf["t"] = [s.strip() for s in format_real([float(v) for v in r_round(tv, dig_tst)], digits, nan_text="NA")]
    # elements that are 0 in one form but not the other are reformatted at digits - 1
    for k in ("e", "s"):
        bad = [i for i in range(p) if not ina[k][i] and cf[k][i] not in ("", "NaN", "NA")
               and ((xm[k][i] == 0) != (float(cf[k][i]) == 0))]
        if bad:
            for i, s in zip(bad, format_real([float(xm[k][i]) for i in bad], max(1, digits - 1), nan_text="NA")):
                cf[k][i] = s.strip()
    for k in xm:
        for i in range(p):
            if ina[k][i]:
                cf[k][i] = "NaN"
    okp = [i for i in range(p) if not np.isnan(pv[i])]
    stars = False
    if okp:
        for i, s in zip(okp, _fmt_pval_r([pv[i] for i in okp], dig_tst)):
            cf["p"][i] = s
        stars = any(pv[i] < 0.1 for i in okp)
    cols = [cf["e"], cf["s"], cf["t"], cf["p"]]
    names = ["Estimate", "Std. Error", "t value", "Pr(>|t|)"]
    if stars:
        sy = [("***" if v < 0.001 else "**" if v < 0.01 else "*" if v < 0.05 else "." if v < 0.1 else " ")
              if not np.isnan(v) else "" for v in pv]
        wsy = max(len(s) for s in sy)
        cols.append([s.ljust(wsy) for s in sy])
        names.append("")
    o.append("\n".join(df_lines(cn, names, cols)) + "\n")
    if stars:
        o.append("---\nSignif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1\n")
    sg = float("%.*g" % (digits, sigma)) if math.isfinite(sigma) else sigma
    o.append("\nResidual standard error: %s on %d degrees of freedom\n" % (format_real([sg], nan_text="NA")[0].strip(), rdf))
    r2 = mss / (mss + rss) if (mss + rss) != 0 else float("nan")
    adj = 1 - (1 - r2) * (n / rdf) if rdf > 0 else float("nan")
    fst = (mss / p) / resvar if rdf > 0 else float("nan")
    pf = float(_st.f.sf(fst, p, rdf)) if rdf > 0 and math.isfinite(fst) else float("nan")

    def fc(v):
        return "NaN" if math.isnan(v) else "%*.*g" % (digits + 1, digits, v)      # R: formatC(v, digits = digits)
    o.append("Multiple R-squared:  %s,\tAdjusted R-squared:  %s \nF-statistic: %s on %d and %d DF,  p-value: %s\n"
             % (fc(r2), fc(adj), fc(fst), p, rdf, _fmt_pval_r([pf], digits)[0] if not math.isnan(pf) else "NA"))
    o.append("\n")
    return "".join(o)


@spaced
def render_regtest(x, digits=None, ret_fit=None):
    """R: print.regtest()."""
    _chkclass(x, "regtest")
    d = print_digits(_g(x, "digits"), digits)
    if ret_fit is None:
        ret_fit = bool(_g(x, "ret.fit", False))
    model, pred = _g(x, "model"), _g(x, "predictor")
    zval, pval, ddf, est = _g(x, "zval"), _g(x, "pval"), _g(x, "ddf"), _g(x, "est")
    o = ["\n", "Regression Test for Funnel Plot Asymmetry", "\n\n"]
    if model == "lm":
        o.append("Model:     weighted regression with multiplicative dispersion")
    else:
        o.append("Model:     %s meta-regression model"
                 % ("fixed-effects" if _g(x, "method") in ("FE", "EE", "CE") else "mixed-effects"))
    o.append("\n")
    o.append(_PRED_TEXT.get(pred, ""))
    o.append("\n")
    if ret_fit:
        if model == "lm":
            o.append(_print_summary_lm(_g(x, "fit")))
        else:
            from . import print_rma
            gap = "" if space_on() else "\n"          # R: .space(FALSE) around print(x$fit)
            o += [gap, print_rma.render_rma(_g(x, "fit"), digits=digits), gap]
    else:
        o.append("\n")
    o.append("Test for Funnel Plot Asymmetry: ")
    flag = " " if (est is not None and _rsign(zval) != _rsign(est)) else ""
    dv = _digit_vector(d)
    if _isna(ddf):
        o.append(_fmtt(zval, "z", pval=pval, pname="p", format=2, digits=dv, flag=flag).values[0])
    else:
        o.append(_fmtt(zval, "t", df=ddf, pval=pval, pname="p", format=2, digits=dv, flag=flag).values[0])
    o.append("\n")
    if est is not None:
        o.append(_LIMIT_TEXT.get(pred, ""))
        o.append("b = %s (CI: %s, %s)" % (_fx(est, d["est"], flag=" " if _rsign(zval) != _rsign(est) else ""),
                                          _fx(_g(x, "ci.lb"), d["est"]), _fx(_g(x, "ci.ub"), d["est"])))
        o.append("\n")
    o.append("\n")
    return "".join(o)


def _digit_vector(d):
    from ._rhelp import NamedVector
    return NamedVector([float(d[n]) for n in _DIGIT_NAMES], list(_DIGIT_NAMES))


# ---------------------------------------------------------------------------------------------------------
# print.ranktest
# ---------------------------------------------------------------------------------------------------------

@spaced
def render_ranktest(x, digits=None):
    """R: print.ranktest()."""
    _chkclass(x, "ranktest")
    d = print_digits(_g(x, "digits"), digits)
    return "".join(["\n", "Rank Correlation Test for Funnel Plot Asymmetry", "\n\n",
                    "Kendall's tau = %s, p %s" % (_fx(_g(x, "tau"), d["est"]),
                                                  _fp(_g(x, "pval"), d["pval"], equal=True, sep=True)),
                    "\n", "\n"])


# ---------------------------------------------------------------------------------------------------------
# print.tes
# ---------------------------------------------------------------------------------------------------------

@spaced
def render_tes(x, digits=None):
    """R: print.tes()."""
    _chkclass(x, "tes")
    d = print_digits(_g(x, "digits"), digits)
    k = int(_g(x, "k"))
    theta = np.atleast_1d(np.asarray(_g(x, "theta"), dtype=float))
    o = ["\n", "Test of Excess Significance", "\n\n",
         "Observed Number of Significant Findings: ", _cat_num(_g(x, "O")), " (out of %d)" % k, "\n",
         "Expected Number of Significant Findings: ", _fx(_g(x, "E"), d["est"]), "\n",
         "Observed Number / Expected Number:       ", _fx(_g(x, "OEratio"), d["est"]), "\n\n"]
    if len(theta) == 1:
        o += ["Estimated Power of Tests (based on theta = ", _fx(theta[0], d["est"]), ")"]
    else:
        o.append("Estimated Power of Tests: ")
    o.append("\n\n")
    power = np.asarray(_g(x, "power"), dtype=float)
    if k > 5:
        vals = _q7(power, [0, 0.25, 0.5, 0.75, 1])  # R: quantile(type = 7)
        names = ["min", "q1", "median", "q3", "max"]
    else:
        vals = power
        names = [str(i + 1) for i in range(k)]
    o.append(table_text(vector_lines(names, _fxv(vals, d["pval"]), gap=2)))
    o.append("\n")
    test = _g(x, "test")
    o += ["Test of Excess Significance: ", "p " + _fp(_g(x, "pval"), d["pval"], equal=True, sep=True)]
    if test == "chi2":
        o.append(" (X^2 = %s, df = 1)" % _fx(_g(x, "X2"), d["test"]))
    if test == "binom":
        o.append(" (binomial test)")
    if test == "exact":
        o.append(" (exact test)")
    o.append("\n")
    lim = _g(x, "theta.lim")
    if lim is not None:
        lim = [float("nan") if v is None else float(v) for v in np.atleast_1d(lim)]
        o.append("Limit Estimate (theta_lim):  ")
        o.append("not estimable" if math.isnan(lim[0]) else _fx(lim[0], d["est"]))
        if len(lim) == 2:
            o.append(", ")
            o.append("not estimable" if math.isnan(lim[1]) else _fx(lim[1], d["est"]))
        if any(not math.isnan(v) for v in lim):
            a = float(_g(x, "tes.alpha"))
            o.append(" (where p = %s)" % _paste_num(a / 2 if _g(x, "tes.alternative") == "two.sided" else a))
        o.append("\n")
    o.append("\n")
    return "".join(o)


# ---------------------------------------------------------------------------------------------------------
# print.hc.rma.uni
# ---------------------------------------------------------------------------------------------------------

@spaced
def render_hc(x, digits=None):
    """R: print.hc.rma.uni()."""
    _chkclass(x, "hc.rma.uni")
    d = print_digits(_g(x, "digits"), digits)

    def two(a, b, dg):
        return [_fx(_g(x, a), dg), _fx(_g(x, b), dg)]

    names = ["method", "tau2", "estimate", "se", "ci.lb", "ci.ub"]
    cols = [[str(_g(x, "method.rma")), str(_g(x, "method"))], two("tau2.rma", "tau2", d["var"]),
            two("beta.rma", "beta", d["est"]), two("se.rma", "se", d["se"]), two("ci.lb.rma", "ci.lb", d["ci"]),
            two("ci.ub.rma", "ci.ub", d["ci"])]
    se = _g(x, "se")
    if _isna(se if np.ndim(se) == 0 else np.ravel(se)[0]):
        del names[3], cols[3]
    return "\n" + table_text(df_lines(["rma", "hc"], names, cols, gap=1)) + "\n"


# ---------------------------------------------------------------------------------------------------------
# print.hettest
# ---------------------------------------------------------------------------------------------------------

_HET_TYPES = {"lrt": "Likelihood ratio test", "wald": "Wald-type test", "score": "Score test",
              "ksn": "Kolmogorov-Smirnov test (normal)", "ksx2": "Kolmogorov-Smirnov test (chi-squared)",
              "adn": "Anderson-Darling test (normal)", "adx2": "Anderson-Darling test (chi-squared)"}


def render_hettest(x, digits=None):
    """R: print.hettest()."""
    _chkclass(x, "hettest")
    d = print_digits(_g(x, "digits"), digits)
    tests = [_g(x, "test")] if isinstance(_g(x, "test"), str) else list(_g(x, "test"))
    boot = np.atleast_1d(_g(x, "boot"))
    stat = np.atleast_1d(np.asarray(_g(x, "statistic"), dtype=float))
    df = np.atleast_1d(_g(x, "df"))
    pval = np.atleast_1d(np.asarray(_g(x, "pval"), dtype=float))
    sboot = _g(x, "statistic.boot")
    o = []
    sp = "\n" if space_on() else ""
    for j, t in enumerate(tests):
        o += [sp, "Test for Heteroscedastic Heterogeneity", "\n\n",
              "Estimation method: " + ("Maximum likelihood" if _g(x, "method") == "ML"
                                       else "Restricted maximum likelihood"), "\n",
              "Test type:         " + _HET_TYPES[t], "\n"]
        if bool(boot[j]):
            col = np.asarray(sboot, dtype=float)[:, j]
            b = "Yes (%d/%s iterations)" % (int(np.sum(~np.isnan(col))), _paste_num(_g(x, "iter")))
        else:
            b = "No"
        o += ["Bootstrapping:     " + b, "\n\n"]
        p = _fp(pval[j], d["pval"], equal=True, sep=True)
        if t in ("lrt", "wald", "score"):
            o.append("X^2(df = %s) = %s, p %s" % (_paste_num(df[j]), _fx(stat[j], d["test"]), p))
        else:
            o.append("statistic = %s, p %s" % (_fx(stat[j], d["test"]), p))
        o += ["\n", sp]
    return "".join(o)


# ---------------------------------------------------------------------------------------------------------
# print.vif.rma
# ---------------------------------------------------------------------------------------------------------

def _vif_items(x):
    return [dict(v) for v in _g(x, "vif")]


@spaced
def render_vif(x, digits=None, num=False):
    """R: print.vif.rma()."""
    _chkclass(x, "vif.rma")
    if _g(x, "alpha") is not None and not isinstance(_g(x, "alpha"), (int, float)):
        # R: the outer object stores no digits, so without print(digits=) both parts are shown with 4
        d = stored_digits(None, digits, False)
        if digits is None or isinstance(digits, dict):
            # R: without print(digits=), or with a NAMED digits vector, .get.digits() starts from the NULL digits of the outer object, so the named
            # values are dropped and every field of both tables keeps its default of 4 decimals, except that the p-value column is formatted with
            # one digit (0.3, <.1; verified against R 5.3-4, a fault of R that is copied here by the owner's ruling of 16 December 2026).
            d = {n: 4 for n in d}
            d["pval"] = 1
            d["_ls1"] = True      # marks this path: the inner print keeps the 1 digit (print_digits would raise a p-value digit of 1 to 2, as R's .get.digits() does when it runs)
        gap = "" if space_on() else "\n"           # R: .space(FALSE) between the two parts
        end = "" if space_on() else "\n"           # (kept: @spaced drops one newline at the end)
        return ("\n" + "Location Coefficients:\n" + render_vif(_g(x, "beta"), digits=d, num=num) + gap
                + "Scale Coefficients:\n" + render_vif(_g(x, "alpha"), digits=d, num=num) + end)
    d = print_digits(_g(x, "digits"), digits)
    if isinstance(digits, dict) and digits.get("_ls1"):
        d["pval"] = 1
    items = _vif_items(x)
    prop = _g(x, "prop")
    has_sim = _g(x, "sim") is not None
    o = ["\n"]
    if _g(x, "bttspec") is True or _g(x, "attspec") is True:
        if len(items) == 1:
            it = items[0]
            if it["m"] == 1:
                o.append("Collinearity Diagnostics (coefficient %s):\n" % it["coefs"])
                o.append("VIF = %s, SIF = %s" % (_fx(it["vif"], d["est"]), _fx(it["sif"], d["est"])))
            else:
                o.append("Collinearity Diagnostics (coefficients %s):\n" % it["coefs"])
                o.append("GVIF = %s, GSIF = %s" % (_fx(it["vif"], d["est"]), _fx(it["sif"], d["est"])))
            if has_sim:
                o.append(", prop = %s" % _fx(np.ravel(prop)[0], 2))
            o.append("\n")
        else:
            names = ["spec", "coefs", "m", "vif", "sif"]
            cols = [[str(it["spec"]) for it in items], [str(it["coefs"]) for it in items],
                    [_paste_num(it["m"]) for it in items], _fxv([it["vif"] for it in items], d["est"]),
                    _fxv([it["sif"] for it in items], d["est"])]
            if has_sim:
                names.append("prop")
                cols.append(_fxv(prop, 2))
            if all(s[:1] in "123456789" and s[:1] != "" for s in cols[0]):
                del names[0], cols[0]
            rn = [str(i + 1) for i in range(len(items))]
            o.append(table_text(df_lines(rn, names, cols, gap=1)))
    else:
        vifs = [it["vif"] for it in items]
        sifs = [it["sif"] for it in items]
        vnames = list(_g(x, "names") or [it.get("coefname", "") for it in items])
        table = _g(x, "table")
        if table is None:
            if not has_sim:
                o.append(table_text(vector_lines(vnames, _fxv(vifs, d["est"]), gap=2)))
            else:
                o.append(table_text(df_lines(vnames, ["vif", "prop"], [_fxv(vifs, d["est"]), _fxv(prop, 2)], gap=2)))
        else:
            need = ("estimate", "se", "pval", "ci.lb", "ci.ub", "rownames")
            missing = [k for k in need if _g(table, k) is None]
            if missing:
                raise NotImplementedError("print.vif.rma needs the full coefficient table; missing: " + ", ".join(missing))
            est = np.atleast_1d(np.asarray(_g(table, "estimate"), dtype=float))
            prop_v = None if prop is None else list(np.atleast_1d(prop))
            if len(vifs) != len(est):
                vifs = [float("nan")] + vifs
                sifs = [float("nan")] + sifs
                if prop_v is not None:
                    prop_v = [float("nan")] + prop_v
            if _g(x, "test") in ("knha", "adhoc", "t"):
                tv = _g(table, "tval")
                dfv = r_round(np.atleast_1d(np.asarray(_g(table, "df"), dtype=float)), 2)
                names = ["estimate", "se", "tval", "df", "pval", "ci.lb", "ci.ub", "vif", "sif"]
                cols = [_fxv(est, d["est"]), _fxv(_g(table, "se"), d["se"]), _fxv(tv, d["test"]),
                        rformat_num(np.atleast_1d(dfv)), list(_fmtp(np.asarray(_g(table, "pval"), dtype=float),
                                                                    digits=float(d["pval"])).values),
                        _fxv(_g(table, "ci.lb"), d["ci"]), _fxv(_g(table, "ci.ub"), d["ci"]),
                        _fxv(vifs, d["est"]), _fxv(sifs, d["est"])]
            else:
                names = ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub", "vif", "sif"]
                cols = [_fxv(est, d["est"]), _fxv(_g(table, "se"), d["se"]), _fxv(_g(table, "zval"), d["test"]),
                        list(_fmtp(np.asarray(_g(table, "pval"), dtype=float), digits=float(d["pval"])).values),
                        _fxv(_g(table, "ci.lb"), d["ci"]), _fxv(_g(table, "ci.ub"), d["ci"]),
                        _fxv(vifs, d["est"]), _fxv(sifs, d["est"])]
            rn = [str(r) for r in _g(table, "rownames")]
            if has_sim:
                names.append("prop")
                cols.append(_fxv(prop_v, 2))
            if num:
                w = len(str(len(rn)))
                rn = ["%*d) %s" % (w, i + 1, r) for i, r in enumerate(rn)]
            o.append(table_text(df_lines(rn, names, cols, gap=1)))
    o.append("\n")
    return "".join(o)


# ---------------------------------------------------------------------------------------------------------
# print.infl.rma.uni (via print.list.rma)
# ---------------------------------------------------------------------------------------------------------

_LIST_DIG = {"pred": "est", "resid": "est", "se": "se", "ci.lb": "ci", "ci.ub": "ci", "cr.lb": "ci", "cr.ub": "ci",
             "pi.lb": "ci", "pi.ub": "ci", "zval": "test", "tval": "test", "Q": "test", "z": "test", "X2": "test",
             "pval": "pval", "Qp": "pval", "I2": "het", "H2": "het", "tau2": "var"}


def _list_rma_text(names, cols, slab, d, select=None, rmspace=False):
    """R: print.list.rma() for a list without 'method' / 'transf' elements."""
    names = _make_names(names)
    out = []
    for nm, v in zip(names, cols):
        a = np.asarray(v)
        if a.dtype.kind in "biuUSO":
            out.append(["TRUE" if s is True else "FALSE" if s is False else str(s) for s in a.tolist()])
            continue
        a = a.astype(float)
        if nm in _LIST_DIG:
            out.append(_fxv(a, d[_LIST_DIG[nm]]))
        elif nm == "k":
            out.append(_fxv(a, 0))
        else:
            out.append(_fxv(a, d["est"]))
    rn = [str(s) for s in slab]
    if len(rn) == 0:
        raise ValueError("All values are NA.")
    if select is not None:
        idx = [i for i, s in enumerate(select) if s]
        out = [[c[i] for i in idx] for c in out]
        rn = [rn[i] for i in idx]
        if not rn:
            warnings.warn("No values to print.", MetaforWarning)
            return None
    txt = "\n" + table_text(df_lines(rn, names, out, gap=1))
    return txt if rmspace else txt + "\n"


@spaced
def render_infl(x, digits=None, infonly=False):
    """R: print.infl.rma.uni()."""
    _chkclass(x, "infl.rma.uni")
    d = print_digits(_g(x, "digits"), digits)
    inf, dfbs = _g(x, "inf"), _g(x, "dfbs")
    inf_d = inf.to_dict() if hasattr(inf, "to_dict") else dict(inf)
    dfbs_d = dfbs.to_dict() if hasattr(dfbs, "to_dict") else dict(dfbs)
    skip = ("slab", "digits", "select")
    dfbs_names = [k for k in dfbs_d if k not in skip]
    isinfl = np.atleast_1d(np.asarray(_g(x, "is.infl"), dtype=float))
    sel = [(not math.isnan(v)) and v == 1 for v in isinfl] if infonly else None
    slab = inf_d["slab"]
    keys = ["rstudent", "dffits", "cook.d", "cov.r", "tau2.del", "QE.del", "hat", "weight"]

    def col(dct, k):
        return dct[k] if k in dct else dct[k.replace(".", "_")]

    if int(_g(x, "p")) == 1:
        names = keys + ["dfbs", "inf"]
        cols = [col(inf_d, k) for k in keys] + [dfbs_d[dfbs_names[0]], col(inf_d, "inf")]
        txt = _list_rma_text(names, cols, slab, d, select=sel)
        return "" if txt is None else txt
    inf_names = [k.replace("_", ".") if k.replace("_", ".") in keys else k for k in inf_d if k not in skip]
    t1 = _list_rma_text(inf_names, [inf_d[k] for k in inf_d if k not in skip], slab, d, select=sel, rmspace=True)
    t2 = _list_rma_text(dfbs_names, [dfbs_d[k] for k in dfbs_names], dfbs_d["slab"], d, select=sel, rmspace=True)
    return "$inf\n" + (t1 or "") + "\n" + "$dfbs\n" + (t2 or "") + "\n"


# ---------------------------------------------------------------------------------------------------------
# dispatcher
# ---------------------------------------------------------------------------------------------------------

_RENDER = {"fsn": render_fsn, "regtest": render_regtest, "ranktest": render_ranktest, "tes": render_tes,
           "hc.rma.uni": render_hc, "hettest": render_hettest, "vif.rma": render_vif, "infl.rma.uni": render_infl}


def render_bias_result(x, **kw):
    """Text that R's print() writes for an fsn / regtest / ranktest / tes / hc / hettest / vif / influence result."""
    cls = getattr(x, "_cls", None)
    if cls is None and hasattr(x, "inf") and hasattr(x, "dfbs") and hasattr(x, "is_infl"):
        cls = "infl.rma.uni"
    if cls not in _RENDER:
        raise ValueError("No R print method is implemented for this object.")
    return _RENDER[cls](x, **kw)
