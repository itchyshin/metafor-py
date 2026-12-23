# SPDX-License-Identifier: GPL-2.0-or-later
#
# Container methods and data-frame coercions, translated from metafor 5.3-4 (Copyright (C) Wolfgang Viechtbauer,
# GPL-2.0-or-later): methods.list.rma.r ([.list.rma, $<-.list.rma, head/tail.list.rma, as.data.frame.list.rma,
# as.matrix.list.rma), methods.vcovmat.r ([.vcovmat), methods.anova.rma.r (as.data.frame.anova.rma,
# as.data.frame.list.anova.rma), print.list.anova.rma.r, methods.confint.rma.r (as.data.frame.confint.rma,
# as.data.frame.list.confint.rma) and methods.vif.rma.r (as.data.frame.vif.rma).
"""Subsetting, head/tail and coercion of the list-like result objects.

Index conventions are Python's: integer positions are 0-based (negative positions count from the end, as in
numpy), boolean masks and slices work, and ``i`` may be a callable that receives the object (the analogue of R
evaluating ``i`` within the object, e.g. ``subset_list_rma(pr, lambda p: p.pred > 0)``). Data frames are
returned as :class:`metafor.reshape.RFrame` and matrices as :class:`metafor.reshape.RArray`.

print.list.confint.rma is already translated (``print_rma.render_confint``); it is not repeated here."""
import numpy as np

from ._print import spaced as _spaced
from .reshape import RFrame, RArray, _wrap
from ._rhelp import make_names
from .uni_methods import ListRma, NamedVec, PredictRma, _CumulList

__all__ = ["subset_list_rma", "set_list_rma", "head_list_rma", "tail_list_rma", "as_data_frame_list_rma",
           "as_matrix_list_rma", "as_vcovmat", "vcov_mat", "subset_vcovmat", "format_vcovmat", "as_data_frame_anova",
           "as_data_frame_list_anova", "format_list_anova", "print_list_anova", "as_data_frame_confint",
           "as_data_frame_list_confint", "as_data_frame_vif", "as_data_frame", "as_matrix"]

# Python-only companions of a matrix column (its column names); they are not row-indexed
_NAME_KEYS = ("X_names", "X_colnames", "Z_names")


def _rname(key):
    return key.replace("_", ".")


def _pkey(name):
    return name.replace(".", "_")


def _col_keys(d):
    """Names of the elements before 'slab' (the columns of the table), in order."""
    keys = list(d)
    if "slab" not in keys:
        raise ValueError("Object has no 'slab' element (not a 'list.rma' object).")
    return [k for k in keys[:keys.index("slab")] if k not in _NAME_KEYS]


# ---------------------------------------------------------------------------------------------------------------
# list.rma
# ---------------------------------------------------------------------------------------------------------------

def _resolve_index(i, x, n):
    """Positions selected by `i`; None when a position lies outside 1..n (R then gets an NA slab)."""
    if callable(i):
        i = i(x)
    if isinstance(i, slice):
        return np.arange(n)[i]
    a = np.asarray(i)
    if a.dtype == bool:
        if a.ndim != 1 or len(a) != n:
            raise IndexError("Logical index must have length %d." % n)
        return np.flatnonzero(a)
    a = np.atleast_1d(a).astype(int)
    if np.any(a >= n) or np.any(a < -n):
        return None
    return np.where(a < 0, a + n, a)


def subset_list_rma(x, i=None):
    """R: ``[.list.rma``: the rows `i` of every element before 'slab' (rows of matrix elements); None when the
    selection is empty or reaches outside the object.

    An influence() result (class infl.rma.uni in R, a list without a 'slab' element) has no method for ``[`` in R,
    so the default list subsetting applies: the selected elements are returned as a plain dict, e.g. ``x[0:2]``
    gives ``{"inf": ..., "dfbs": ...}`` as in print.infl.rma.uni."""
    d = x.to_dict()
    if "slab" not in d and "inf" in d and "dfbs" in d and "is_infl" in d:
        keys = list(d)
        n = len(keys)
        idx = _resolve_index(i, x, n) if i is not None else np.arange(n)
        if idx is None:
            return {None: None}
        return {keys[j]: d[keys[j]] for j in idx}
    cols = _col_keys(d)
    slab = np.asarray(d["slab"])
    n = len(np.atleast_1d(d[cols[0]])) if cols else 0
    out = dict(d)
    if i is not None:
        idx = _resolve_index(i, x, n)
        if idx is None:
            return None
        for k in cols:
            v = np.asarray(d[k])
            out[k] = v[idx, :] if v.ndim == 2 else v[idx]
        out["slab"] = slab[idx]
    if cols and len(np.atleast_1d(out[cols[0]])) == 0:
        return None
    # R: the subset of a predict.rma or cumul.rma object is just "list.rma"
    cls = ListRma if type(x) in (PredictRma, _CumulList) else type(x)
    return cls(**out)


def set_list_rma(x, name, value):
    """R: ``$<-.list.rma``: replace element `name`, or add it as a new column just before 'slab'."""
    d = x.to_dict()
    key = _pkey(name)
    if key in d:
        d[key] = value
        return type(x)(**d)
    keys = list(d)
    pos = keys.index("slab")
    new = {k: d[k] for k in keys[:pos]}
    new[key] = value
    new.update({k: d[k] for k in keys[pos:]})
    return type(x)(**new)


def _nrows(x):
    d = x.to_dict()
    return len(np.atleast_1d(d[_col_keys(d)[0]]))


def head_list_rma(x, n=6):
    """R: head.list.rma(): the first n rows (n < 0: all but the last |n|)."""
    nrx = _nrows(x)
    n = max(nrx + n, 0) if n < 0 else min(n, nrx)
    return subset_list_rma(x, np.arange(n))


def tail_list_rma(x, n=6):
    """R: tail.list.rma(): the last n rows (n < 0: all but the first |n|)."""
    nrx = _nrows(x)
    n = max(nrx + n, 0) if n < 0 else min(n, nrx)
    return subset_list_rma(x, np.arange(nrx - n, nrx))


def _is_transf(d):
    return "transf" in d and bool(d["transf"])


def _matrix_colnames(d, k, m):
    nm = d.get(k + "_names", d.get(k + "_colnames"))
    if nm is None:
        nm = getattr(m, "colnames", None)
    return [str(c) for c in nm] if nm is not None else None


def as_data_frame_list_rma(x):
    """R: as.data.frame.list.rma(): the elements before 'slab' as a data frame with the study labels as row names
    (cr.lb/cr.ub dropped; 'se' dropped when the values were transformed)."""
    d = {k: v for k, v in x.to_dict().items() if k not in ("cr_lb", "cr_ub")}
    names, cols = [], []
    for k in _col_keys(d):
        v = np.asarray(d[k])
        if v.ndim == 2:   # data.frame() splits a matrix into columns <name>.<colname> (<name>.<j> without colnames)
            cn = _matrix_colnames(d, k, d[k]) or [str(j + 1) for j in range(v.shape[1])]
            for j in range(v.shape[1]):
                # a matrix with one column gives a column with the name of that column (<name> without colnames)
                names.append(_rname(k) + "." + cn[j] if v.shape[1] > 1 else cn[j] if _matrix_colnames(d, k, d[k]) else _rname(k))
                cols.append(v[:, j])
        else:
            names.append(_rname(k))
            cols.append(v.ravel())
    names = make_names(names)      # R: data.frame(check.names = TRUE)
    slab = [str(s) for s in np.atleast_1d(d["slab"])]
    if not cols or len(cols[0]) == 0:
        return RFrame([], [], [])
    if _is_transf(d) and "se" in names:
        j = names.index("se")
        del names[j], cols[j]
    return RFrame(names, cols, slab)


def as_matrix_list_rma(x):
    """R: as.matrix.list.rma(): cbind() of the elements before 'slab' (rows named by the study labels)."""
    d = {k: v for k, v in x.to_dict().items() if k not in ("cr_lb", "cr_ub")}
    names, cols = [], []
    for k in _col_keys(d):
        v = np.asarray(d[k], dtype=float)
        if v.ndim == 2:   # cbind() keeps the colnames of a matrix argument
            cn = _matrix_colnames(d, k, d[k]) or [""] * v.shape[1]
            names.extend(cn)
            cols.extend(v[:, j] for j in range(v.shape[1]))
        else:
            names.append(_rname(k))
            cols.append(v.ravel())
    out = np.column_stack(cols) if cols else np.empty((0, 0))
    if _is_transf(d) and "se" in names:
        keep = [j for j, nm in enumerate(names) if nm != "se"]
        out = out[:, keep]
        names = [names[j] for j in keep]
        if out.shape[0] == 1:   # R: out[, -which(colnames(out) == "se")] drops a one-row matrix to a named vector
            return NamedVec(zip(names, out[0]))
    return _wrap(out, [[str(s) for s in np.atleast_1d(d["slab"])], names])


# ---------------------------------------------------------------------------------------------------------------
# vcovmat
# ---------------------------------------------------------------------------------------------------------------

_VCOVMAT = ("vcovmat", "matrix", "array")


def as_vcovmat(m, rownames=None, colnames=None):
    """A matrix of class 'vcovmat' (what vcov(type='obs'/'fitted'/'resid') returns in R)."""
    m = np.asarray(m, dtype=float)
    if m.ndim == 0:   # R: a 1 x 1 result is dropped to a bare number of class c("vcovmat", "numeric")
        return _wrap(m, None, ("vcovmat", "numeric"))
    if colnames is None:
        colnames = rownames
    return _wrap(m, [None if rownames is None else [str(s) for s in rownames],
                     None if colnames is None else [str(s) for s in colnames]], _VCOVMAT)


def vcov_mat(x, type="fixed", **ddd):
    """R: vcov.rma() with R's classes: types 'obs'/'marginal', 'fitted' and 'resid' give a 'vcovmat' matrix whose
    dimnames are the study labels (na.action = 'na.omit'); the other types are returned as by ``vcov()``."""
    from .uni_methods import vcov, match_arg
    t = match_arg(type, ("fixed", "beta", "alpha", "delta", "obs", "marginal", "fitted", "resid"))
    if t == "resid" and x.__class__.__name__ in ("RmaMh", "RmaPeto"):    # R: vcov.rma() calls hatvalues(), which has no method
        raise ValueError("no applicable method for 'hatvalues' applied to an object of class \"c('%s', 'rma')\""
                         % ("rma.mh" if x.__class__.__name__ == "RmaMh" else "rma.peto"))
    out = vcov(x, type=type, **ddd)
    if t in ("obs", "marginal", "fitted", "resid"):
        if np.ndim(out) == 0:
            return as_vcovmat(out)
        nn = np.asarray(x.not_na, dtype=bool)
        slab = np.asarray(x.slab)
        slab = slab[nn] if len(slab) == len(nn) else slab
        return as_vcovmat(out, slab)
    return out


def _axis_index(sel, names, n):
    """Positions for one subscript of R's matrix `[` (None = all); returns (positions, scalar-subscript?)."""
    if sel is None:
        return np.arange(n)
    if isinstance(sel, slice):
        return np.arange(n)[sel]
    if isinstance(sel, str) or (isinstance(sel, (list, tuple, np.ndarray)) and len(sel) > 0
                                and all(isinstance(s, str) for s in sel)):
        sel = [sel] if isinstance(sel, str) else list(sel)
        if names is None:
            raise IndexError("subscript out of bounds")
        try:
            return np.array([names.index(s) for s in sel], dtype=int)
        except ValueError:
            raise IndexError("subscript out of bounds")
    a = np.asarray(sel)
    if a.dtype == bool:
        return np.flatnonzero(a)
    a = np.atleast_1d(a).astype(int)
    if np.any(a >= n) or np.any(a < -n):
        raise IndexError("subscript out of bounds")
    return np.where(a < 0, a + n, a)


def subset_vcovmat(x, i=None, j=None, drop=True):
    """R: ``[.vcovmat``: matrix subsetting that keeps the 'vcovmat' class while the result is still a matrix.
    With drop=True a single row/column gives a named vector (:class:`NamedVec`) and a single cell a float."""
    m = np.asarray(x, dtype=float)
    cls = getattr(x, "cls", None)
    if m.ndim == 0:   # R: the bare number that vcov(type = "obs"/"fitted") gives for k = 1; R's `[` stops on it ("incorrect number of dimensions"), a fault of R that is not copied
        m, cls = m.reshape(1, 1), _VCOVMAT           # it is the 1 x 1 matrix it should be (what `[` does on the 1 x 1 matrix of type = "resid")
    dn = getattr(x, "dimnames", None) or [None, None]
    rn, cn = dn[0], dn[1] if len(dn) > 1 else None
    ii = _axis_index(i, rn, m.shape[0])
    jj = _axis_index(j, cn, m.shape[1])
    out = m[np.ix_(ii, jj)]
    rsub = None if rn is None else [rn[k] for k in ii]
    csub = None if cn is None else [cn[k] for k in jj]
    if drop and (out.shape[0] == 1 or out.shape[1] == 1):
        if out.shape == (1, 1):
            return float(out[0, 0])
        vals, nms = (out[0, :], csub) if out.shape[0] == 1 else (out[:, 0], rsub)
        if nms is None:
            return vals.copy()
        return NamedVec(zip(nms, vals))
    return _wrap(out, [rsub, csub], cls if cls is not None and "vcovmat" in cls else None)


def format_vcovmat(x, digits=4, tol=None, zero=".", na="NA"):
    """R: print.vcovmat() with separate row and column names (the text that print() writes)."""
    from .print_rma import df_lines, table_text
    m = np.asarray(x, dtype=float)
    if m.ndim == 0:   # the bare number of a k = 1 model (see subset_vcovmat): R's print() stops on it ("argument of length 0"), not copied; print it as the 1 x 1 matrix
        m = m.reshape(1, 1)
    if any(s == 0 for s in m.shape):
        return "< table of extent %s >\n" % " x ".join(str(s) for s in m.shape)
    if tol is None:
        tol = 10 * np.finfo(float).eps

    def fc(v, dgt, flag):   # formatC(v, format="f", digits=dgt, flag=flag)
        if np.isnan(v):
            return "NA"
        s = "%.*f" % (dgt, v)
        return " " + s if flag and v >= 0 else s

    def drop0(s):
        if "." in s:
            s = s.rstrip("0")
            s = s[:-1] if s.endswith(".") else s
        return s

    nch = [len(drop0(fc(v, digits, True))) for v in m.ravel()]
    dgt = max(0, min(digits, max(nch) - 3))
    flag = bool(np.any(m[~np.isnan(m)] < 0))
    cells = [[na if np.isnan(v) else (zero if zero != "0" and abs(v) <= tol else fc(v, dgt, flag)) for v in row]
             for row in m]
    dn = getattr(x, "dimnames", None) or [None, None]
    cn = list(dn[1]) if len(dn) > 1 and dn[1] is not None else [str(j + 1) for j in range(m.shape[1])]
    rn = list(dn[0]) if dn[0] is not None else [str(j + 1) for j in range(m.shape[1])]
    cols = [[cells[i][j] for i in range(m.shape[0])] for j in range(m.shape[1])]
    return "\n" + table_text(df_lines(rn, cn, cols, gap=1)) + "\n"


# ---------------------------------------------------------------------------------------------------------------
# anova.rma / list.anova.rma
# ---------------------------------------------------------------------------------------------------------------

def _format_btt(b):
    from ._print import format_btt
    return format_btt(list(np.atleast_1d(b)))


def _df_pair(df):
    a = list(np.atleast_1d(np.asarray(df, dtype=float)))
    return a + [np.nan] * (2 - len(a))


def _round2(v):
    return float(np.round(float(v), 2))


def _t_test(x):
    return getattr(x, "test", "z") in ("knha", "adhoc", "t")


def as_data_frame_anova(x):
    """R: as.data.frame.anova.rma(): the table of an anova() result (Wald.btt, Wald.att, Wald.Xb, Wald.Za, LRT)."""
    tp = getattr(x, "type", None)
    if tp not in ("Wald.btt", "Wald.att", "Wald.Xb", "Wald.Za", "LRT"):
        raise TypeError("Argument 'x' must be an object of class \"anova.rma\".")
    if tp in ("Wald.btt", "Wald.att"):
        b, Q, Qdf, Qp, qn = ((x.btt, x.QM, x.QMdf, x.QMp, "QM") if tp == "Wald.btt"
                             else (x.att, x.QS, x.QSdf, x.QSp, "QS"))
        df1, df2 = _df_pair(Qdf)
        if _t_test(x):
            return RFrame(["coefs", "Fval", "df1", "df2", "pval"],
                          [np.array([_format_btt(b)], dtype=object), np.array([float(Q)]), np.array([_round2(df1)]),
                           np.array([_round2(df2)]), np.array([float(Qp)])])
        return RFrame(["coefs", qn, "df", "pval"],
                      [np.array([_format_btt(b)], dtype=object), np.array([float(Q)]), np.array([_round2(df1)]),
                       np.array([float(Qp)])])
    if tp in ("Wald.Xb", "Wald.Za"):
        est = np.atleast_1d(np.asarray(x.Xb if tp == "Wald.Xb" else x.Za, dtype=float)).ravel()
        hyp = np.array(list(x.hyp["1"]), dtype=object)
        rn = ["%d:" % (k + 1) for k in range(x.m)]
        se = np.atleast_1d(np.asarray(x.se, dtype=float))
        zv = np.atleast_1d(np.asarray(x.zval, dtype=float))
        pv = np.atleast_1d(np.asarray(x.pval, dtype=float))
        if _t_test(x):
            ddf = np.round(np.atleast_1d(np.asarray(x.ddf, dtype=float)), 2)
            ddf = np.repeat(ddf, x.m) if len(ddf) == 1 else ddf
            return RFrame(["hyp", "estimate", "se", "tval", "df", "pval"], [hyp, est, se, zv, ddf, pv], rn)
        return RFrame(["hyp", "estimate", "se", "zval", "pval"], [hyp, est, se, zv, pv], rn)
    # LRT
    ff, fr = x.fit_stats_f, x.fit_stats_r
    names = ["df", "AIC", "BIC", "AICc", "logLik", "LRT", "pval", "QE", "tau^2", "R^2"]
    cols = [np.array([x.parms_f, x.parms_r], dtype=float),
            np.array([ff["AIC"], fr["AIC"]], dtype=float), np.array([ff["BIC"], fr["BIC"]], dtype=float),
            np.array([ff["AICc"], fr["AICc"]], dtype=float), np.array([ff["ll"], fr["ll"]], dtype=float),
            np.array([np.nan, x.LRT], dtype=float), np.array([np.nan, x.pval], dtype=float),
            np.array([x.QE_f, x.QE_r], dtype=float), np.array([x.tau2_f, x.tau2_r], dtype=float),
            np.array([np.nan, x.R2], dtype=float)]
    tau2_na = np.isnan(float(x.tau2_f)) or np.isnan(float(x.tau2_r))
    if x.method in ("FE", "EE", "CE") or tau2_na:
        j = names.index("tau^2")
        del names[j], cols[j]
    cls_f = list(getattr(x, "class_f", []) or [])
    if "rma.mv" in cls_f or "rma.ls" in cls_f:
        j = names.index("R^2")
        del names[j], cols[j]
    return RFrame(names, cols, ["Full", "Reduced"])


def _chkclass(ok, cls):
    """R: .chkclass(class(x), must = cls)."""
    if not ok:
        raise ValueError("Argument 'x' must be an object of class \"%s\"." % cls)


def _looks_like_list_anova(x):
    if not isinstance(x, (ListRma, dict)):
        return False
    _, items = _list_items(x)
    return len(items) > 0 and all(hasattr(a, "type") for a in items)


def _list_items(x):
    """(spec names, anova results) of a list.anova.rma object (a ListRma or dict keyed by the specification)."""
    d = x.to_dict() if hasattr(x, "to_dict") else dict(x)
    return list(d.keys()), list(d.values())


def as_data_frame_list_anova(x):
    """R: as.data.frame.list.anova.rma(): one row per test of anova(x, btt=<list>) / anova(x, att=<list>)."""
    _chkclass(_looks_like_list_anova(x), "list.anova.rma")
    spec, items = _list_items(x)
    first = items[0]
    if first.type == "Wald.btt":
        cols = [np.array(spec, dtype=object), np.array([_format_btt(a.btt) for a in items], dtype=object),
                np.array([float(a.QM) for a in items]), np.array([_round2(_df_pair(a.QMdf)[0]) for a in items]),
                np.array([float(a.QMp) for a in items])]
        names = ["spec", "coefs", "QM", "df", "pval"]
        df2 = [_round2(_df_pair(a.QMdf)[1]) for a in items]
    elif first.type == "Wald.att":
        cols = [np.array(spec, dtype=object), np.array([_format_btt(a.att) for a in items], dtype=object),
                np.array([float(a.QS) for a in items]), np.array([_round2(_df_pair(a.QSdf)[0]) for a in items]),
                np.array([float(a.QSp) for a in items])]
        names = ["spec", "coefs", "QS", "df", "pval"]
        df2 = [_round2(_df_pair(a.QSdf)[1]) for a in items]
    else:
        raise ValueError("object 'tab' not found")
    if _t_test(first):
        names[2:4] = ["Fval", "df1"]
        names = names[:4] + ["df2"] + names[4:]
        cols = cols[:4] + [np.array(df2)] + cols[4:]
    if all(str(s)[:1] in "123456789" and str(s)[:1] != "" for s in spec):
        del names[0], cols[0]
    return RFrame(names, cols)


@_spaced
def format_list_anova(x, digits=None):
    """R: print.list.anova.rma(): the text that print() writes."""
    from .print_rma import dg_stored, df_lines, table_text, _stars
    from ._print import fmtx, fmtp, rformat_num
    _chkclass(_looks_like_list_anova(x), "list.anova.rma")
    _, items = _list_items(x)
    d = dg_stored(getattr(items[0], "digits", None), digits)
    tab = as_data_frame_list_anova(x)
    names, cols = [], []
    for nm in tab.names:
        v = tab[nm]
        if nm in ("QM", "QS", "Fval"):
            s = fmtx(v, d["test"])
        elif nm == "pval":
            s = fmtp(v, d["pval"])
        elif nm in ("df", "df1", "df2"):
            s = rformat_num(np.asarray(v, dtype=float))
        else:
            s = [str(a) for a in v]
        names.append(nm)
        cols.append(list(s))
    names.append("")
    cols.append(list(_stars(tab["pval"])))
    rn = [str(r) for r in tab.row_names]
    return "\n" + table_text(df_lines(rn, names, cols, gap=1)) + "\n"


def print_list_anova(x, digits=None, file=None):
    import sys
    (file or sys.stdout).write(format_list_anova(x, digits))


# ---------------------------------------------------------------------------------------------------------------
# confint.rma / list.confint.rma
# ---------------------------------------------------------------------------------------------------------------

def as_data_frame_confint(x, fixed=None, random=None):
    """R: as.data.frame.confint.rma(): the fixed and/or random tables stacked (rbind) into one matrix."""
    _chkclass(isinstance(x, ListRma) and ("fixed_cols" in x or "random_cols" in x), "confint.rma")
    has_f, has_r = "fixed" in x, "random" in x
    fixed = has_f if fixed is None else bool(fixed)
    random = has_r if random is None else bool(random)
    blocks, rows = [], []
    if fixed and has_f:
        m = np.asarray(x.fixed, dtype=float)
        blocks.append(m)
        rows += list(getattr(x, "fixed_rows", None) or [str(k + 1) for k in range(m.shape[0])])
    if random and has_r:
        m = np.asarray(x.random, dtype=float)
        blocks.append(m)
        rows += list(x.random_rows)
    if not blocks:
        return None
    cn = list(getattr(x, "fixed_cols", None) or getattr(x, "random_cols", None) or ["estimate", "ci.lb", "ci.ub"])
    return _wrap(np.vstack(blocks), [rows, cn])


def as_data_frame_list_confint(x):
    """R: as.data.frame.list.confint.rma(): rbind() of the tables of a list of confint.rma objects."""
    parts = getattr(x, "parts", None)
    if parts is None:
        raise TypeError("Argument 'x' must be an object of class \"list.confint.rma\".")
    tabs = [as_data_frame_confint(p) for p in parts]
    tabs = [t for t in tabs if t is not None]
    rows = sum((list(t.rownames) for t in tabs), [])
    return _wrap(np.vstack([np.asarray(t) for t in tabs]), [rows, list(tabs[0].colnames)])


# ---------------------------------------------------------------------------------------------------------------
# vif.rma
# ---------------------------------------------------------------------------------------------------------------

def as_data_frame_vif(x):
    """R: as.data.frame.vif.rma(): one row per (set of) coefficient(s); a dict(beta=, alpha=) of two frames for a
    location-scale model with VIFs for both parts."""
    _chkclass(getattr(x, "_cls", None) == "vif.rma", "vif.rma")
    if getattr(x, "alpha", None) is not None:
        return dict(beta=as_data_frame_vif(x.beta), alpha=as_data_frame_vif(x.alpha))
    v = x.vif
    names = ["spec", "coefs", "m", "vif", "sif"]
    cols = [np.array([a["spec"] for a in v], dtype=object), np.array([a["coefs"] for a in v], dtype=object),
            np.array([a["m"] for a in v], dtype=float), np.array([a["vif"] for a in v], dtype=float),
            np.array([a["sif"] for a in v], dtype=float)]
    if getattr(x, "prop", None) is not None:
        names.append("prop")
        cols.append(np.asarray(x.prop, dtype=float))
    if all(str(s)[:1] != "" and str(s)[:1] in "123456789" for s in cols[0]):
        del names[0], cols[0]
    if getattr(x, "bttspec", False) or getattr(x, "attspec", False):
        rn = None
    else:
        rn = [str(s) for s in x.names]
    return RFrame(names, cols, rn)


# ---------------------------------------------------------------------------------------------------------------
# dispatch
# ---------------------------------------------------------------------------------------------------------------

def _is_list_anova(x):
    if not isinstance(x, (ListRma, dict)):
        return False
    _, items = _list_items(x)
    return len(items) > 0 and all(getattr(a, "type", None) in ("Wald.btt", "Wald.att") for a in items)


def as_data_frame(x, **ddd):
    """R: as.data.frame() for list.rma, anova.rma, list.anova.rma, confint.rma, list.confint.rma and vif.rma."""
    if getattr(x, "cls", None) == "vif.rma" or (hasattr(x, "vif") and hasattr(x, "vifs")) or \
            (hasattr(x, "beta") and hasattr(x, "alpha") and hasattr(getattr(x, "beta", None), "vifs")):
        return as_data_frame_vif(x)
    if not isinstance(x, ListRma):
        raise TypeError("No as.data.frame method for this object.")
    d = x.to_dict()
    if d.get("type") in ("Wald.btt", "Wald.att", "Wald.Xb", "Wald.Za", "LRT"):
        return as_data_frame_anova(x)
    if "parts" in d:
        return as_data_frame_list_confint(x)
    if "fixed_cols" in d or "random_cols" in d:
        return as_data_frame_confint(x, **ddd)
    if "slab" in d:
        return as_data_frame_list_rma(x)
    if _is_list_anova(x):
        return as_data_frame_list_anova(x)
    raise TypeError("No as.data.frame method for this object.")


def as_matrix(x):
    """R: as.matrix.list.rma(); any other matrix (for example a 'vcovmat') is returned unchanged, as base R's
    as.matrix.default does."""
    if isinstance(x, ListRma):
        return as_matrix_list_rma(x)
    if isinstance(x, np.ndarray) and x.ndim == 0:   # R: as.matrix() of a bare number gives a 1 x 1 matrix
        return np.array(x, dtype=float).reshape(1, 1)
    if isinstance(x, RArray) or (isinstance(x, np.ndarray) and x.ndim == 2):
        return x
    return as_matrix_list_rma(x)
