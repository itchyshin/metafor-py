# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of formatters.r from the R package 'metafor' (5.3-4, commit 0031b3e):
# fmtp, fmtp2, fmtx and fmtt.  Original R code Copyright (C) Wolfgang Viechtbauer;
# this Python translation is distributed under the same licence (GPL-2.0-or-later).
"""Formatters: fmtp (p-values), fmtp2, fmtx (numbers), fmtt (test statistic strings)."""

import math

import numpy as np

from ._rhelp import (NamedVector, RDataFrame, RMatrix, RStrVec, formatC_f, is_r_na, r_as_character_num, r_round)


class RCall(str):
    """Deparsed R call (the result of ``fmtt(..., call = TRUE)``)."""


def _xn(x):
    """Split a numeric input into (float array, names or None)."""
    if isinstance(x, NamedVector):
        return np.atleast_1d(np.asarray(x.values, dtype=float)), list(x.names)
    return np.atleast_1d(np.asarray(x, dtype=float)), None


def _nonempty_scalar(v, name):
    a = np.atleast_1d(np.asarray(v))
    if len(a) == 0:
        raise ValueError("argument is of length zero")
    return a


# ---------------------------------------------------------------------------

def fmtp(p, digits=4, pname="", equal=False, sep=False, add0=False, quote=False):
    pa, names = _xn(p)
    pa = pa.copy()
    with np.errstate(invalid="ignore"):
        pa[pa < 0] = 0.0
        pa[pa > 1] = 1.0
    dg = np.atleast_1d(np.asarray(digits, dtype=float))
    digits = max(float(np.max(dg)) if len(dg) else -math.inf, 1.0)
    nd = int(digits - 1)
    cutoff = "." + "0" * nd + "1"
    ncutoff = float(cutoff)
    equal_s = "=" if equal else ""
    if sep:
        if pname != "":
            pname = pname + " "
        sep_s = " "
    else:
        sep_s = ""
    fc = formatC_f(pa, digits=digits)
    out = []
    for v, f in zip(pa, fc):
        if v != v:
            out.append(pname + equal_s + sep_s + "NA")
        elif v >= ncutoff:
            out.append(pname + equal_s + sep_s + f)
        else:
            out.append(pname + "<" + sep_s + ("0" if add0 else "") + cutoff)
    return RStrVec(out, names=names, noquote=not quote)


def fmtp2(p, cutoff=(0.001, 0.06), pname="p", sep=True, add0=False, quote=False):
    pa, names = _xn(p)
    pa = pa.copy()
    with np.errstate(invalid="ignore"):
        pa[pa < 0] = 0.0
        pa[pa > 1] = 1.0
    cutoff = np.atleast_1d(np.asarray(cutoff, dtype=float))
    if len(cutoff) == 1:
        raise ValueError("Argument 'cutoff' must be of length 2.")
    cutoff = np.sort(cutoff)
    if cutoff[0] == 0:
        raise ValueError("The lower 'cutoff' value must be > 0.")
    digits1 = len(formatC_f(cutoff[0], digits=10, drop0trailing=True)[0]) - 2
    digits2 = len(formatC_f(cutoff[1], digits=10, drop0trailing=True)[0]) - 2
    if sep:
        if pname != "":
            pname = pname + " "
        sep_s = " "
    else:
        sep_s = ""
    out = []
    for x in pa:
        if x != x:
            out.append(pname + "=" + sep_s + "NA")
        elif x < cutoff[0]:
            out.append(pname + "<" + sep_s + formatC_f(cutoff[0], digits=digits1)[0])
        elif x < cutoff[1]:
            out.append(pname + "=" + sep_s + formatC_f(x, digits=digits1)[0])
        else:
            out.append(pname + "=" + sep_s + formatC_f(x, digits=digits2)[0])
    if not add0:
        out = [s.replace("0.", ".") for s in out]
    return RStrVec(out, names=names, noquote=not quote)


def fmtx(x, digits=4.0, flag="", quote=False, **ddd):
    """R: ``fmtx(x, digits, flag, quote, ...)``; ``...`` accepts addwidth, drop0ifint, add0, thresh, postfix.

    ``digits`` follows the R type rule: only an ``int`` (R ``2L``) lets ``drop0ifint`` act.
    """
    mat = None
    if isinstance(x, RDataFrame):
        mat = (np.column_stack([np.asarray(x[c], dtype=float) for c in x.names]) if x.ncol else np.empty((x.nrow, 0)),
               x.rownames() if x.row_names is not None else None, x.names)
    elif isinstance(x, RMatrix):
        mat = (np.asarray(x.values, dtype=float), x.rownames, x.colnames)
    elif isinstance(x, np.ndarray) and x.ndim == 2:
        mat = (np.asarray(x, dtype=float), None, None)
    if mat is not None:
        vals, rn, cn = mat
        nc = vals.shape[1]
        dg = [digits] * nc if np.ndim(digits) == 0 or len(digits) == 1 else list(digits)
        if np.ndim(digits) > 0 and len(digits) == 1:
            dg = [np.atleast_1d(digits)[0]] * nc
        cols = []
        for j in range(nc):
            if j >= len(dg):
                raise ValueError("subscript out of bounds")
            cols.append(fmtx(vals[:, j], digits=dg[j], flag=flag, **ddd).values)
        flat = [s for c in cols for s in c]
        return RStrVec(flat, noquote=not quote, dim=(vals.shape[0], nc), dimnames=[rn, cn], right=not quote)

    xa, names = _xn(x)
    addwidth = ddd.get("addwidth")
    width = None if addwidth is None else np.atleast_1d(np.asarray(digits, dtype=float)) + addwidth
    if width is not None:
        if len(width) > 1:
            raise ValueError("the condition has length > 1")
        width = int(width[0]) if width[0] == width[0] else width[0]
    drop0ifint = bool(ddd.get("drop0ifint", False))
    add0 = bool(ddd.get("add0", True))
    thresh = ddd.get("thresh")
    if thresh is not None:
        if len(xa) != 1:
            raise ValueError("Can only use 'thresh' when 'x' is a scalar.")
        if abs(xa[0]) <= thresh:
            digits = 0
    postfix = ddd.get("postfix", "")
    out = []
    for v in xa:
        if v != v:
            out.append("NA" + postfix)
            continue
        s = formatC_f(v, digits=digits, width=width, flag=flag,
                      drop0trailing=drop0ifint and isinstance(digits, (int, np.integer)) and not isinstance(digits, bool))[0]
        if not add0:
            s = s.replace("0.", ".")
        out.append(s + postfix)
    return RStrVec(out, names=names, noquote=not quote, right=not quote)


# ---------------------------------------------------------------------------

def _q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _num(v):
    return r_as_character_num(float(v))


def _missing(name):
    return ValueError('argument "%s" is missing, with no default' % name)


def fmtt(val, tname=None, df=None, df1=None, df2=None, pval=None, digits=4.0, pname="p-val", format=1,
         sep=True, quote=False, call=False, **ddd):
    va = np.atleast_1d(np.asarray(val, dtype=float))
    if len(va) != 1:
        raise ValueError("Argument 'val' must be a scalar.")
    fmt_ = np.atleast_1d(np.asarray(format, dtype=float))
    if not (len(fmt_) >= 1 and np.all(np.isin(fmt_, [1, 2]))):
        raise ValueError("Argument 'format' can only be equal to 1 or 2.")
    if pval is None:
        raise ValueError("Must specify the 'pval' argument.")
    sepset = bool(sep)
    sep_s = " " if sep else ""
    flag = ddd.get("flag", "")

    if isinstance(digits, NamedVector):
        dnames, dvals = list(digits.names), list(np.asarray(digits.values, dtype=float))
    else:
        dvals = list(np.atleast_1d(np.asarray(digits, dtype=float)))
        dnames = [""] * len(dvals)
    if len(dvals) == 1:
        dnames, dvals = ["test", "pval"], [dvals[0], dvals[0]]
    if len(dvals) == 2:
        dnames = ["test", "pval"]
    if "test" not in dnames or "pval" not in dnames:
        raise ValueError("Argument 'digits' must have a 'test' and a 'pval' element.")
    dtest = dvals[dnames.index("test")]
    dpval = dvals[dnames.index("pval")]

    if tname is None:
        raise _missing("tname")
    fx = fmtx(va, dtest, flag=flag)
    fp = fmtp(pval, dpval, equal=True, sep=sepset)
    fx_s, fp_s = fx.values[0], fp.values[0]

    # each piece is (kind, text): "s" string, "n" number, "x" fmtx noquote, "p" fmtp noquote
    P = []

    def S(t):
        P.append(("s", t))

    def N(v):
        P.append(("n", _num(v)))

    f1 = int(fmt_[0])
    has_df = df is not None
    has_12 = df1 is not None and df2 is not None
    if f1 == 1:
        if not has_df:
            if has_12:
                S(tname); S("(df1"); S(sep_s); S("="); S(sep_s); N(df1); S(","); S(sep_s); S("df2"); S(sep_s)
                S("="); S(sep_s); N(r_round(float(df2), 2)); S(")"); S(sep_s); S("="); S(sep_s)
            else:
                S(tname); S(sep_s); S("="); S(sep_s)
        else:
            S(tname); S("(df"); S(sep_s); S("="); S(sep_s); N(df); S(")"); S(sep_s); S("="); S(sep_s)
    else:
        if not has_df:
            if has_12:
                S(tname); S(sep_s); S("="); S(sep_s)
                P.append(("x", fx_s)); S(", df1"); S(sep_s); S("="); S(sep_s); N(df1); S(", df2"); S(sep_s)
                S("="); S(sep_s); N(r_round(float(df2), 2)); S(", ")
                S(pname); S(sep_s); P.append(("p", fp_s))
                return _finish(P, call, quote)
            S(tname); S(sep_s); S("="); S(sep_s)
        else:
            S(tname); S(sep_s); S("="); S(sep_s)
            P.append(("x", fx_s)); S(", df"); S(sep_s); S("="); S(sep_s); N(df); S(", ")
            S(pname); S(sep_s); P.append(("p", fp_s))
            return _finish(P, call, quote)
        P.append(("x", fx_s)); S(", ")
        S(pname); S(sep_s); P.append(("p", fp_s))
        return _finish(P, call, quote)
    P.append(("x", fx_s)); S(", ")
    S(pname); S(sep_s); P.append(("p", fp_s))
    return _finish(P, call, quote)


def _finish(P, call, quote):
    if call:
        parts = []
        for kind, t in P:
            if kind == "s":
                parts.append(_q(t))
            elif kind == "n":
                parts.append(t)
            elif kind == "x":
                parts.append('structure(%s, class = c(right = "noquote"))' % _q(t))
            else:
                parts.append('structure(%s, class = "noquote")' % _q(t))
        return RCall("paste(" + ", ".join(parts) + ")")
    out = "".join(t for _, t in P)
    return RStrVec([out], noquote=not quote)
