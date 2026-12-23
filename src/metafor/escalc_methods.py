# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of the methods for objects of class "escalc" from the R package
# 'metafor' 5.3-4 (pinned commit 0031b3e): methods.escalc.r ("[.escalc", "$<-.escalc",
# cbind.escalc, rbind.escalc), summary.escalc.r, print.escalc.r, aggregate.escalc.r, plus
# the pieces of base R / metafor helpers they rely on (data.frame row-name rules, make.names,
# make.unique, .level, .get.digits, .chksubset, .psort, .applyolim, .anyNAv, .chkpd).
# Original R code Copyright (C) Wolfgang Viechtbauer; this version is distributed under the same
# licence (GPL-2.0-or-later).  See PROVENANCE-escalc-methods.md.
"""Methods of the ``escalc`` class: ``[``, ``$<-``, cbind, rbind, summary, print/head, aggregate.

Design
------
The existing :class:`metafor.escalc.Escalc` class only stores named numpy columns
(``_cols``) plus ``measure``/``ni``.  R's escalc object is a data frame with attributes
(row names, per-column ``ni``/``slab``/``measure`` attributes, ``digits``, ``yi.names`` ...).
The extra state lives in a private ``Table`` object stored on the Escalc instance as
``x._meta``; it is built lazily from the public Escalc fields when absent, and re-synchronised
when ``x._cols`` was changed behind its back.  Nothing in escalc.py is edited.

All functions are module level; ``register_escalc_methods()`` attaches them to ``Escalc``
(``[`` as ``__getitem__`` / ``__setitem__``, ``summary``, ``aggregate``, ``print``, ``format``,
``head``, ``__len__``, ``__str__``, and static ``cbind`` / ``rbind``).  ``unregister_escalc_methods()``
restores the original attributes.  Construct fully attributed objects with :func:`new_escalc`.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.

Conventions
-----------
* Row indices are Python style: 0-based integer arrays, boolean masks (``None`` entries are NA),
  slices, lists of row-name strings, or a callable ``f(columns_dict) -> index`` (the analogue of
  R's non-standard evaluation of ``i`` in ``x[i, ]``).  An out-of-range / ``None`` index gives an
  all-NA row named ``"NA"``, as in R.  (R's negative-index exclusion is not offered; pass a mask.)
* Column selection: names, 0-based ints, boolean masks or slices.
* ``subset`` in :func:`aggregate_escalc` follows R (``.chksubset``): logical, or 1-based numeric
  with R's negative-exclusion semantics.
* For ``cluster``/``time``/``obs``/``V``/``subset`` a ``str`` is a column name (R: bare name), a
  callable receives the columns dict (R: expression evaluated in the data), anything else is a value.
"""

import copy as _copy
import math
import re
import sys
import warnings
from ._print import spaced as _spaced
from ._warn import MetaforWarning

import numpy as np
from scipy import linalg, stats

from ._rhelp import NamedVector, RDataFrame, RFactor, yi_attributes
from ._print import fmtp, fmtx, get_digits, rformat_num, table_text
from .escalc import Escalc
from .reshape import _sort_unique

_MISSING = object()
_VAR_ATTRS = ("yi.names", "vi.names", "sei.names", "zi.names", "pval.names", "ci.lb.names", "ci.ub.names")
_DIGIT_NAMES = ("est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het")
_EPS = np.finfo(float).eps

__all__ = [
    "AttrArray", "new_escalc", "default_digits", "copy_escalc", "getitem_escalc", "dollar_assign_escalc",
    "cbind_escalc", "rbind_escalc", "summary_escalc", "aggregate_escalc", "print_escalc",
    "format_escalc", "head_escalc", "escalc_info", "register_escalc_methods", "unregister_escalc_methods",
]


# ---------------------------------------------------------------------------------------------
# a numpy vector that carries R-style attributes ("ni", "slab", "measure")
# ---------------------------------------------------------------------------------------------

class AttrArray(np.ndarray):
    """1-d numpy array with an ``attrs`` dict (R vector attributes) and an R ``kind``."""

    def __new__(cls, values, attrs=None, kind=None):
        obj = np.asarray(values).view(cls)
        obj.attrs = dict(attrs) if attrs else {}
        obj.kind = kind
        return obj

    def __array_finalize__(self, obj):
        self.attrs = _copy.deepcopy(getattr(obj, "attrs", None)) or {}
        self.kind = getattr(obj, "kind", None)

    def __reduce__(self):
        """numpy pickles the data only; add the attributes and the kind."""
        func, args, state = super().__reduce__()
        return func, args, (state, self.attrs, self.kind)

    def __setstate__(self, state):
        if len(state) == 3:      # (numpy's state, attrs, kind); otherwise an older pickle with numpy's state only
            state, attrs, kind = state
            super().__setstate__(state)
            self.attrs, self.kind = attrs, kind
        else:
            super().__setstate__(state)

    def __getitem__(self, key):
        out = super().__getitem__(key)
        if isinstance(out, AttrArray):   # R: x[i] drops the attributes (arithmetic keeps them)
            out.attrs = {}
        return out

    def __array_wrap__(self, arr, context=None, return_scalar=False):
        out = super().__array_wrap__(arr, context, return_scalar)
        if isinstance(out, AttrArray):
            if out.ndim == 0:           # R: sum(x), mean(x), max(x) are plain numbers
                return out.view(np.ndarray)[()]
            if out.dtype == bool:       # R: x > 0 and is.na(x) drop the attributes
                out.attrs = {}
        return out

    def round(self, decimals=0, out=None):
        """R: round() keeps the attributes (``np.round(x)`` comes here too)."""
        if out is not None:
            return self.view(np.ndarray).round(decimals, out=out)
        res = np.asarray(self).round(decimals).view(AttrArray)
        res.attrs, res.kind = _copy.deepcopy(self.attrs), self.kind
        return res

    def sort(self, *args, **kwargs):       # also np.sort(x); R: sort(x) drops the attributes
        super().sort(*args, **kwargs)
        self.attrs = {}

    def cumsum(self, *args, **kwargs):     # also np.cumsum(x); R: cumsum(x) drops the attributes
        return np.asarray(self).cumsum(*args, **kwargs).view(AttrArray)

    def cumprod(self, *args, **kwargs):
        return np.asarray(self).cumprod(*args, **kwargs).view(AttrArray)


# ---------------------------------------------------------------------------------------------
# small R helpers
# ---------------------------------------------------------------------------------------------

def _rchar(v):
    """R: as.character() of a scalar (15 significant digits for doubles)."""
    if v is None or (isinstance(v, (float, np.floating)) and math.isnan(v)):
        return "NA"
    if isinstance(v, (bool, np.bool_)):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        v = float(v)
        if v == int(v) and abs(v) < 1e15:
            return str(int(v))
        return "%.15g" % v
    return str(v)


def _make_unique(strs, sep="."):
    """R: make.unique()."""
    strs = list(strs)
    seen = set(strs)
    counts = {}
    first = set()
    out = []
    for s in strs:
        if s not in first:
            first.add(s)
            out.append(s)
            continue
        k = counts.get(s, 0) + 1
        while True:
            cand = "%s%s%d" % (s, sep, k)
            if cand not in seen:
                break
            k += 1
        counts[s] = k
        seen.add(cand)
        out.append(cand)
    return out


def _make_slab_unique(x):
    """R: .make.unique() of metafor (every member of a duplicated set is numbered)."""
    x = [v if isinstance(v, str) else (None if v is None or v != v else _rchar(v)) for v in x]
    ux = []
    for v in x:
        if v is not None and v not in ux:
            ux.append(v)
    x = list(x)
    for u in ux:
        pos = [i for i, v in enumerate(x) if v == u]
        if len(pos) == 1:
            continue
        for n, i in enumerate(pos, 1):
            x[i] = "%s.%d" % (u, n)
    return x


_RESERVED = {"if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE", "NULL",
             "Inf", "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_", "in"}


def _make_names(names, unique=True):
    """R: make.names()."""
    res = []
    for s in names:
        t = re.sub(r"[^A-Za-z0-9._]", ".", str(s))
        if t == "" or not (t[0].isalpha() or (t[0] == "." and not (len(t) > 1 and t[1].isdigit()))):
            t = "X" + t
        if t in _RESERVED:
            t += "."
        res.append(t)
    return _make_unique(res) if unique else res


def _level(level):
    """R: .level() for a single value."""
    if np.ndim(level) != 0 and len(level) != 1:
        raise ValueError("Argument 'level' must specify a single value.")
    level = float(np.ravel(level)[0])
    if level > 100 or level < 0:
        raise ValueError("Argument 'level' must be between 0 and 100.")
    if level == 0:
        return 1.0
    if level >= 1:
        return (100 - level) / 100
    if level > 0.5:
        return 1 - level
    return level


def default_digits(v=4):
    """Default ``digits`` setting stored in an ``Escalc`` object.

    Parameters
    ----------
    v : int, default 4
        Number of decimal places.

    Returns
    -------
    dict
        Dictionary with the entries ``est``, ``se``, ``test``, ``pval``, ``ci``, ``var``, ``sevar``,
        ``fit`` and ``het`` (the groups of quantities that are printed), all set to ``v``.

    See Also
    --------
    escalc : The ``digits`` argument sets these values.
    format_escalc : Uses them when formatting an ``Escalc`` object.

    Examples
    --------
    >>> import metafor as mf
    >>> mf.default_digits(3)["est"]
    3
    >>> sorted(mf.default_digits())
    ['ci', 'est', 'fit', 'het', 'pval', 'se', 'sevar', 'test', 'var']
    """
    res = {n: v for n in _DIGIT_NAMES}
    if res["pval"] <= 1:      # R: the digits for the p-value are at least 2
        res["pval"] = 2
    return res


def _get_digits(xdigits, digits=_MISSING):
    """R: .get.digits(digits, xdigits, dmiss) -- returns the (named) digits object."""
    if xdigits is None:
        res = None
    elif isinstance(xdigits, dict):
        res = dict(xdigits)
    else:
        res = default_digits(float(xdigits) if not float(xdigits).is_integer() else int(xdigits)) \
            if np.ndim(xdigits) == 0 else default_digits(np.ravel(xdigits)[0])
    if digits is not _MISSING and digits is not None:
        if isinstance(digits, dict):
            if res is None:
                res = default_digits()
            for key, val in digits.items():
                hit = [n for n in _DIGIT_NAMES if n.startswith(key)]
                if hit:
                    res[hit[0]] = val
        else:
            d = digits[0] if np.ndim(digits) else digits
            res = default_digits(d)
    if res is not None and res.get("pval") is not None and res["pval"] <= 1:
        res["pval"] = 2
    return res


# ---------------------------------------------------------------------------------------------
# the table behind an Escalc object
# ---------------------------------------------------------------------------------------------

def _infer_kind(a):
    if isinstance(a, AttrArray) and a.kind:
        return a.kind
    a = np.asarray(a)
    k = a.dtype.kind
    if k == "b":
        return "logical"
    if k in "iu":
        return "integer"
    if k == "f":
        return "double"
    vals = [v for v in a.ravel() if v is not None and not (isinstance(v, float) and math.isnan(v))]
    if a.size and all(v is None for v in a.ravel()):
        return "logical"                                   # R: a vector of NA only is logical (class(c(NA, NA)))
    if vals and all(isinstance(v, (bool, np.bool_)) for v in vals):
        return "logical"
    if vals and all(isinstance(v, (int, np.integer)) and not isinstance(v, (bool, np.bool_)) for v in vals):
        return "integer"
    if vals and all(isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))
                    for v in vals):
        return "double"
    return "character"


def _norm(a, kind):
    """Canonical storage: double float64; integer int64 (float64 with NaN if NA); others object with None."""
    if isinstance(a, (list, tuple)):
        a = np.array(a, dtype=object) if any(v is None for v in a) or kind in ("character", "logical", "factor") \
            else np.array(a)
    a = np.asarray(a).ravel() if np.ndim(a) == 0 else np.asarray(a)
    if kind == "double":
        if a.dtype == object:
            return np.array([np.nan if v is None else v for v in a], dtype=float)
        return a.astype(float)
    if kind == "integer":
        if a.dtype == object:
            a = np.array([np.nan if v is None else v for v in a], dtype=float)
        if a.dtype.kind == "f":
            return a.astype(float) if np.isnan(a).any() else a.astype(np.int64)
        return a.astype(np.int64)
    out = np.empty(len(a), dtype=object)
    for i, v in enumerate(a):
        if v is None or (isinstance(v, float) and math.isnan(v)):
            out[i] = None
        elif kind == "logical":
            out[i] = bool(v)
        else:
            out[i] = str(v)
    return out


def _isna_arr(a):
    a = np.asarray(a)
    if a.dtype.kind == "f":
        return np.isnan(a)
    if a.dtype == object:
        return np.array([v is None or (isinstance(v, float) and math.isnan(v)) for v in a], dtype=bool)
    return np.zeros(len(a), dtype=bool)


def _take(a, kind, idx):
    """Row selection with NA fill for idx < 0 or idx >= len."""
    idx = np.asarray(idx, dtype=int)
    a = np.asarray(a)
    na = (idx < 0) | (idx >= len(a))
    if len(a) == 0:
        na = np.ones(len(idx), dtype=bool)
        safe = np.zeros(len(idx), dtype=int)
        base = np.array([np.nan]) if kind in ("double", "integer") else np.array([None], dtype=object)
        out = base[safe].copy()
    else:
        safe = np.where(na, 0, idx)
        out = a[safe]
    if kind == "double":
        out = out.astype(float)
        out[na] = np.nan
    elif kind == "integer":
        if na.any() or (out.dtype.kind == "f" and np.isnan(out).any()):   # an integer column with NA is float64
            out = out.astype(float)
            out[na] = np.nan
        else:
            out = out.astype(np.int64)
    else:
        out = np.array(out, dtype=object)
        out[na] = None
    return out


def _take_attr(val, idx):
    """Subset an attribute vector (ni / slab) like attr(x, 'ni')[i]."""
    idx = np.asarray(idx, dtype=int)
    arr = np.asarray(val)
    na = (idx < 0) | (idx >= len(arr))
    if arr.dtype.kind in "fiub":
        out = arr.astype(float)[np.where(na, 0, idx)] if len(arr) else np.full(len(idx), np.nan)
        out = np.array(out, dtype=float)
        out[na] = np.nan
        return out
    out = np.array(arr, dtype=object)[np.where(na, 0, idx)] if len(arr) else np.array([None] * len(idx), dtype=object)
    out = np.array(out, dtype=object)
    out[na] = None
    return out


class Table:
    """Data frame with R attributes: the state behind an Escalc object."""

    def __init__(self, names, cols, kinds, cattrs=None, levels=None, rn=None, rn_int=True, auto=True,
                 attrs=None, cls=("escalc", "data.frame")):
        self.names = list(names)
        self.cols = list(cols)
        self.kinds = list(kinds)
        self.cattrs = list(cattrs) if cattrs is not None else [None] * len(self.names)
        self.levels = list(levels) if levels is not None else [None] * len(self.names)
        n = len(self.cols[0]) if self.cols else (len(rn) if rn is not None else 0)
        self.rn = list(rn) if rn is not None else [str(i + 1) for i in range(n)]
        self.rn_int = rn_int
        self.auto = auto
        self.attrs = dict(attrs) if attrs else {}
        self.cls = list(cls)
        self.n = len(self.rn)

    def copy(self):
        t = Table(self.names, [c.copy() for c in self.cols], self.kinds,
                  [(_copy.deepcopy(a) if a else None) for a in self.cattrs],
                  [(_copy.copy(l) if l is not None else None) for l in self.levels], self.rn, self.rn_int, self.auto,
                  _copy.deepcopy(self.attrs), self.cls)
        return t

    def col(self, name):
        return self.names.index(name)

    def isseq(self):
        """Row names are the integers 1..n (R: rbind/data.frame treat these as automatic)."""
        return self.rn_int and self.rn == [str(i + 1) for i in range(self.n)]


def _sync_cols(x, t):
    x._cols = {}
    for nm, c in zip(t.names, t.cols):
        if nm not in x._cols:
            x._cols[nm] = c


def _public_cattrs(t):
    """The column attributes of a Table as ``Escalc.col_attrs`` holds them ('measure' is a plain string there)."""
    out = {}
    for nm, a in zip(t.names, t.cattrs):
        if a and nm not in out:
            a = _copy.deepcopy(a)
            m = a.get("measure")
            if m is not None and not isinstance(m, str):
                a["measure"] = m[0] if len(m) else None
            if a.get("ni") is not None:
                a["ni"] = np.asarray(a["ni"], dtype=float)
            out[nm] = {k: v for k, v in a.items() if v is not None}
    return out


def _table_cattrs(a):
    """One entry of ``col_attrs`` as a Table holds it (the inverse of ``_public_cattrs``)."""
    a = {k: _copy.deepcopy(v) for k, v in a.items() if v is not None}
    if a.get("ni") is not None:
        a["ni"] = np.asarray(a["ni"], dtype=float)
    if a.get("slab") is not None:
        a["slab"] = np.asarray(a["slab"], dtype=object)
    if isinstance(a.get("measure"), str):
        a["measure"] = [a["measure"]]
    return a or None


def _make_escalc(t):
    """Build an Escalc instance around a Table."""
    first_yi = next((nm for nm in t.attrs.get("yi.names", []) if nm in t.names), None)
    first_vi = next((nm for nm in t.attrs.get("vi.names", []) if nm in t.names), None)
    cols = {}
    for nm, c in zip(t.names, t.cols):
        cols.setdefault(nm, c)
    t.levels = [_copy.copy(lv) for lv in t.levels]
    try:
        x = Escalc(cols, yi_name=first_yi or "yi", vi_name=first_vi or "vi",
                   row_names=list(t.rn), attrs=_copy.deepcopy(t.attrs), col_attrs=_public_cattrs(t))
    except TypeError:  # constructor changed
        x = Escalc(cols)
    x._cols = cols
    x._meta = t
    return x


PANDAS_ESCALC_KEY = "metafor.escalc"   # DataFrame.attrs key: R's class and object attributes of a bundled data set


def _is_pandas(x):
    return hasattr(x, "iloc") and hasattr(x, "columns") and hasattr(x, "index") and hasattr(x, "attrs")


def _table_pandas(df):
    """The Table of a pandas DataFrame, with the R attributes that ``load_dataset()`` keeps in ``df.attrs``.

    R's bundled escalc data sets (dat.bangertdrowns2004, ...) are escalc objects: class c("escalc", "data.frame"),
    object attributes ``yi.names``, ``vi.names``, ``digits``, and ``measure`` / ``ni`` on the yi columns.  A column's
    ``measure`` and ``ni`` are used only while ``_rhelp.pandas_measure`` / ``pandas_ni`` still recognise the column.
    A DataFrame without the stored class is a plain data.frame (class "data.frame")."""
    from ._rhelp import pandas_measure, pandas_ni, pandas_row_names
    meta = df.attrs.get(PANDAS_ESCALC_KEY) if isinstance(df.attrs, dict) else None
    meta = meta if isinstance(meta, dict) else {}
    rkinds = meta.get("kinds") if isinstance(meta.get("kinds"), dict) else {}
    names, cols, kinds, cattrs, levels = [], [], [], [], []
    for nm in df.columns:
        s = df[nm]
        if getattr(s, "ndim", 1) != 1:
            raise ValueError("Column name '%s' is not unique." % nm)
        if getattr(s.dtype, "categories", None) is not None:
            from .formula_utils import categorical_column
            kind, (vals, lv) = "factor", categorical_column(s)
        else:
            vals, lv = s.to_numpy(), None
            kind = _infer_kind(vals)
            if kind == "double" and rkinds.get(str(nm)) == "integer":   # R integer with NA: float64 in pandas
                v = np.asarray(vals, dtype=float)
                ok = ~np.isnan(v)
                if np.all(v[ok] == np.round(v[ok])):
                    kind = "integer"
        names.append(str(nm))
        cols.append(_norm(vals, kind))
        kinds.append(kind)
        levels.append(lv)
        a = {}
        ni = pandas_ni(df, nm)
        if ni is not None:
            a["ni"] = np.asarray(ni, dtype=float)
        m = pandas_measure(df, nm)
        if m:
            a["measure"] = [str(m)]
        cattrs.append(a or None)
    rn = pandas_row_names(df)
    n = len(rn)
    rn_int = all(re.fullmatch(r"-?[0-9]+", r) is not None for r in rn)
    auto = df.index.name is None and not meta.get("row_names_given") and rn == [str(i + 1) for i in range(n)] \
        and all(isinstance(v, (int, np.integer)) for v in df.index.tolist())
    attrs = {}
    if meta.get("digits") is not None:
        dg = meta["digits"]
        attrs["digits"] = dict(dg) if isinstance(dg, dict) else dg
    for key in _VAR_ATTRS:
        if meta.get(key) is not None:
            attrs[key] = [str(v) for v in meta[key]]
    cls = tuple(meta.get("class") or ("data.frame",))
    return Table(names, cols, kinds, cattrs, levels, rn, rn_int, auto, attrs, cls)


def _table(x):
    """The Table of an Escalc object (built / re-synchronised when necessary)."""
    if _is_pandas(x):      # a bundled data set from load_dataset(): R's escalc object, attributes from df.attrs
        return _table_pandas(x)
    t = getattr(x, "_meta", None)
    cols = getattr(x, "_cols", None)
    if t is not None:
        ok = cols is not None and set(cols) == set(t.names)
        if ok:
            for nm, c in cols.items():
                if c is not t.cols[t.col(nm)]:
                    ok = False
                    break
        if ok:
            return t
        if cols is not None:  # somebody modified x._cols directly: re-synchronise (new columns appended)
            names, ccols, kinds, cattrs, levels = [], [], [], [], []
            for nm, c, k, a, lv in zip(t.names, t.cols, t.kinds, t.cattrs, t.levels):
                if nm in cols:
                    names.append(nm)
                    ccols.append(cols[nm])
                    kinds.append(k if cols[nm] is c else _infer_kind(cols[nm]))
                    cattrs.append(a)
                    levels.append(lv)
            for nm, c in cols.items():
                if nm not in names:
                    names.append(nm)
                    ccols.append(c)
                    kinds.append(_infer_kind(c))
                    cattrs.append(None)
                    levels.append(None)
            t.names, t.cols, t.kinds, t.cattrs, t.levels = names, ccols, kinds, cattrs, levels
            _sync_cols(x, t)
            return t
    # synthesise from the public Escalc fields
    d = x.to_dict()
    names = list(d)
    flv = getattr(x, "_factor_levels", {})
    kinds = ["factor" if n in flv else _infer_kind(v) for n, v in d.items()]
    cols = [_norm(v, k) for v, k in zip(d.values(), kinds)]
    levels = [_copy.copy(flv[n]) if n in flv else None for n in names]
    yi_name = getattr(x, "yi_name", "yi")
    vi_name = getattr(x, "vi_name", "vi")
    # every column keeps its own attributes, and every yi/vi/sei/... column its role (R: attributes(x), attributes(x$yi))
    cattrs = [_table_cattrs(x.col_attrs.get(n, {})) for n in names]
    dg = getattr(x, "digits", None)
    attrs = {"digits": default_digits() if dg is None else _digits_dict(dg)}
    for an in _VAR_ATTRS:
        attrs[an] = [n for n in (x.attrs.get(an) or []) if n in names]
    if not attrs["yi.names"] and yi_name in names:
        attrs["yi.names"] = [yi_name]
    if not attrs["vi.names"] and vi_name in names:
        attrs["vi.names"] = [vi_name]
    attrs = {k: v for k, v in attrs.items() if v != []}
    n = len(cols[0]) if cols else 0
    auto_rn = [str(i + 1) for i in range(n)]
    rn = [str(r) for r in getattr(x, "row_names", auto_rn)]
    if len(rn) != n:
        rn = auto_rn
    t = Table(names, cols, kinds, cattrs, levels, rn=rn, rn_int=all(re.fullmatch(r"[0-9]+", r) for r in rn),
              auto=rn == auto_rn, attrs=attrs)
    x._meta = t
    _sync_cols(x, t)
    return t


def _digits_dict(dg):
    """The digits as a Table holds them (the conv_*() functions store R's named vector)."""
    return dict(zip(dg.names, np.asarray(dg.values).tolist())) if isinstance(dg, NamedVector) else dg


def _to_rdataframe(x):
    """An independent RDataFrame with everything an escalc object (or a bundled escalc data set) holds."""
    t = _table(x).copy()
    names = _make_unique(t.names)
    fr = RDataFrame(dict(zip(names, t.cols)), row_names=None if t.auto else t.rn, attrs=t.attrs,
                    col_attrs=_public_cattrs(t), cls=t.cls)
    fr._src = {id(c): (c, k, l) for c, k, l in zip(t.cols, t.kinds, t.levels)}   # storage type and levels of a column
    return fr


def _from_rdataframe(fr):
    """The Escalc object of an RDataFrame of class escalc (the inverse of ``_to_rdataframe``)."""
    src = getattr(fr, "_src", {})
    cols, kinds, levels = [], [], []
    for nm in fr.names:
        v = fr[nm]
        if isinstance(v, RFactor):
            k, l, v = "factor", list(v.levels), np.array(v.as_list(), dtype=object)
        else:
            _, k, l = src.get(id(v), (None, _infer_kind(v), None))
        cols.append(_norm(v, k))
        kinds.append(k)
        levels.append(l)
    rn = fr.rownames()
    dg = fr.attrs.get("digits")
    x = _make_escalc(Table(fr.names, cols, kinds, [_table_cattrs(fr.col_attrs.get(nm, {})) for nm in fr.names], levels,
                              rn=rn, rn_int=all(re.fullmatch(r"[0-9]+", r) for r in rn), auto=fr.row_names is None,
                              attrs=dict(fr.attrs, digits=_digits_dict(dg)) if dg is not None else fr.attrs))
    if dg is not None:
        x.attrs["digits"] = dg
    return x


# ---------------------------------------------------------------------------------------------
# construction helpers
# ---------------------------------------------------------------------------------------------

def new_escalc(columns, *, kinds=None, colattrs=None, attrs=None, row_names=None, auto=None, levels=None,
               cls=("escalc", "data.frame"), digits=_MISSING):
    """Build an ``Escalc`` object with the full set of attributes.

    Use this to turn ordinary columns into an object that behaves like the output of
    :func:`~metafor.escalc`, with control over column types, per-column attributes (such as ``ni``,
    ``slab``, ``measure``), row names and object attributes such as ``yi.names`` and ``digits``.
    Most users get such objects from :func:`~metafor.escalc` and do not need this function.

    Parameters
    ----------
    columns : dict or list of tuple
        Ordered mapping of column name to array_like, or a list of ``(name, array)`` pairs (so that
        names may repeat).
    kinds : dict, optional
        Column name to storage type: ``"double"``, ``"integer"``, ``"logical"``, ``"character"``
        or ``"factor"``. The default is to infer the type from the values.
    colattrs : dict, optional
        Column name to a dict of column attributes, for example
        ``{"yi": {"ni": [...], "slab": [...], "measure": ["RR"]}}``.
    attrs : dict, optional
        Object attributes, for example ``yi.names``, ``vi.names``, ``sei.names``, ``zi.names``,
        ``pval.names``, ``ci.lb.names``, ``ci.ub.names`` (lists of the column names that hold these
        quantities) and ``digits``.
    row_names : list, optional
        Row names (int or str). Default is 1, 2, ... (automatic).
    auto : bool, optional
        Whether the row names are automatic. Inferred from ``row_names`` when None.
    levels : dict, optional
        Column name to the levels of a ``"factor"`` column.
    cls : tuple of str, default ("escalc", "data.frame")
        Class labels stored on the object.
    digits : int or dict or None, optional
        Value of the ``digits`` attribute. If not given, all groups use 4 decimals; None stores no
        ``digits`` attribute.

    Returns
    -------
    Escalc
        The new object.

    See Also
    --------
    escalc : Compute effect sizes and sampling variances.
    escalc_info : Inspect the attributes of an object.
    copy_escalc : Deep copy of an object.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.new_escalc({"yi": [0.1, 0.2], "vi": [0.01, 0.02]},
    ...                     attrs={"yi.names": ["yi"], "vi.names": ["vi"]},
    ...                     row_names=["s1", "s2"], digits=2)
    >>> mf.escalc_info(dat)["row_names"]
    ['s1', 's2']
    >>> len(dat)
    2
    """
    items = list(columns.items()) if hasattr(columns, "items") else list(columns)
    names = [n for n, _ in items]
    kinds = kinds or {}
    ks = [kinds.get(n) or _infer_kind(v) for n, v in items]
    cols = [_norm(v, k) for (n, v), k in zip(items, ks)]
    cattrs = []
    seen = set()
    for n in names:
        a = (colattrs or {}).get(n)
        cattrs.append(_copy.deepcopy(a) if a and n not in seen else None)
        seen.add(n)
    lv = []
    for n, c, k in zip(names, cols, ks):
        if k == "factor":
            given = (levels or {}).get(n)
            lv.append(list(given) if given is not None else _sort_unique([v for v in c if v is not None]))
        else:
            lv.append(None)
    nrow = len(cols[0]) if cols else 0
    if row_names is None:
        rn, rn_int, aut = [str(i + 1) for i in range(nrow)], True, True
    else:
        rn_int = all(isinstance(r, (int, np.integer)) for r in row_names)
        rn, aut = [str(r) for r in row_names], False
    if auto is not None:
        aut = auto
    at = dict(attrs or {})
    if digits is _MISSING:
        if "digits" not in at:
            at["digits"] = default_digits()
    elif digits is not None:
        at["digits"] = digits
    return _make_escalc(Table(names, cols, ks, cattrs, lv, rn, rn_int, aut, at, cls))


def copy_escalc(x):
    """Return a deep copy of an ``Escalc`` object.

    The functions that modify an object (:func:`dollar_assign_escalc` and item assignment) work in
    place, so copy first when the original must stay unchanged.

    Parameters
    ----------
    x : Escalc
        Object to copy.

    Returns
    -------
    Escalc
        Independent copy that includes all column and object attributes.

    See Also
    --------
    dollar_assign_escalc : Add, replace or remove a column in place.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2], vi=[0.01, 0.02])
    >>> dat2 = mf.copy_escalc(dat)
    >>> dat2 = mf.dollar_assign_escalc(dat2, "year", [2000, 2001])
    >>> dat2.keys()
    ['yi', 'vi', 'year']
    >>> dat.keys()
    ['yi', 'vi']
    """
    return _make_escalc(_table(x).copy())


def escalc_info(x):
    """Summarise the structure and attributes of an ``Escalc`` object.

    Parameters
    ----------
    x : Escalc
        Object to inspect.

    Returns
    -------
    dict
        With keys ``names`` (column names), ``kinds`` (storage types), ``cattrs`` (column
        attributes), ``levels`` (factor levels), ``row_names``, ``row_names_auto`` (whether the row
        names are the automatic 1, 2, ...), ``attrs`` (object attributes such as ``digits`` and
        ``yi.names``), ``class`` and ``nrow``.

    See Also
    --------
    new_escalc : Build an object with explicit attributes.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2], vi=[0.01, 0.02])
    >>> info = mf.escalc_info(dat)
    >>> info["names"], info["nrow"], info["class"]
    (['yi', 'vi'], 2, ['escalc', 'data.frame'])
    >>> info["attrs"]["yi.names"]
    ['yi']
    """
    t = _table(x)
    return {"names": list(t.names), "kinds": list(t.kinds), "cattrs": _copy.deepcopy(t.cattrs),
            "levels": _copy.deepcopy(t.levels), "row_names": list(t.rn), "row_names_auto": t.auto,
            "attrs": _copy.deepcopy(t.attrs), "class": list(t.cls), "nrow": t.n}


def _colvec(t, j):
    """Column j as an AttrArray with its attributes."""
    return AttrArray(t.cols[j], t.cattrs[j], t.kinds[j])


def _coldict(t):
    d = {}
    for j, nm in enumerate(t.names):
        d.setdefault(nm, _colvec(t, j))
    return d


# ---------------------------------------------------------------------------------------------
# "[.escalc"
# ---------------------------------------------------------------------------------------------

def _rows_by_name(i):
    """True when ``i`` selects rows by character row names (R: attr(.)[i] is then NA for ni / slab)."""
    if isinstance(i, (list, tuple, np.ndarray)) and len(i) and all(isinstance(v, str) for v in i):
        return True
    return False


def _resolve_rows(i, t):
    n = t.n
    if callable(i):
        i = i(_coldict(t))
    if isinstance(i, slice):
        return np.arange(n)[i]
    if isinstance(i, (int, np.integer)) and not isinstance(i, (bool, np.bool_)):
        return np.array([int(i)])
    arr = np.asarray(i, dtype=object) if not isinstance(i, np.ndarray) else i
    if arr.ndim == 0:
        arr = arr.reshape(1)
    if len(arr) == 0:
        return np.array([], dtype=int)
    if all(isinstance(v, (bool, np.bool_)) or v is None for v in arr) and any(
            isinstance(v, (bool, np.bool_)) for v in arr) or arr.dtype == bool:
        if len(arr) != n:
            reps = int(math.ceil(n / len(arr)))
            arr = np.tile(arr, reps)[:max(n, len(arr))]
        out = []
        for k, v in enumerate(arr):
            if v is None:
                out.append(-1)
            elif v:
                out.append(k)
        return np.array(out, dtype=int)
    if arr.dtype.kind in "US" or all(isinstance(v, str) or v is None for v in arr):
        pos = {r: k for k, r in enumerate(t.rn)}
        return np.array([pos.get(v, -1) if v is not None else -1 for v in arr], dtype=int)
    out = []
    for v in arr:
        if v is None or (isinstance(v, float) and math.isnan(v)):
            out.append(-1)
        else:
            out.append(int(v))
    return np.array(out, dtype=int)


def _resolve_cols(j, t):
    if isinstance(j, slice):
        return list(range(len(t.names)))[j]
    if isinstance(j, str):
        j = [j]
    if isinstance(j, (int, np.integer)) and not isinstance(j, (bool, np.bool_)):
        j = [int(j)]
    arr = list(j)
    if arr and all(isinstance(v, (bool, np.bool_)) for v in arr):
        return [k for k, v in enumerate(arr) if v]
    out = []
    for v in arr:
        if isinstance(v, str):
            if v not in t.names:
                raise KeyError("undefined columns selected")
            out.append(t.names.index(v))
        else:
            v = int(v)
            if v >= len(t.names) or v < -len(t.names):
                raise KeyError("undefined columns selected")
            out.append(v % len(t.names))
    return out


def getitem_escalc(x, i=_MISSING, j=_MISSING, drop=_MISSING, list_style=False):
    """Select rows and columns of an ``Escalc`` object.

    Equivalent of ``x[i, j, drop]`` for objects of class ``escalc`` in R (``"[.escalc"``). Attributes
    such as ``ni``, ``slab`` and ``measure`` are carried along with the selected rows. The same
    selection is available as ``x[...]`` on an ``Escalc`` object.

    Parameters
    ----------
    x : Escalc
        Object to subset.
    i : array_like or slice or callable, optional
        Rows to keep: 0-based integers, a boolean mask (``None`` entries are missing), a slice, a
        list of row names (str), or a function ``f(columns)`` that receives a dict of the columns
        and returns one of these (this replaces R's evaluation of ``i`` inside the object, for
        example ``lambda c: c["alloc"] == "random"``). Out-of-range or missing indices give an
        all-missing row named ``"NA"``. Negative-index exclusion as in R is not offered; use a mask.
    j : str or int or list or slice, optional
        Columns to keep: names, 0-based integers, a boolean mask or a slice.
    drop : bool, optional
        Whether to return a single selected column as a vector. The default is True when only
        columns are selected (and only one remains) and False otherwise.
    list_style : bool, default False
        True mimics R's ``x[j]`` (select columns only, never drop).

    Returns
    -------
    Escalc or AttrArray
        An ``Escalc`` object with the selected rows and columns, or the column itself (a numpy
        array that carries its attributes) when a single column is dropped to a vector.

    See Also
    --------
    dollar_assign_escalc : Assign a column.
    head_escalc : First rows of an object.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2, 0.3], vi=[0.01, 0.02, 0.03],
    ...                 data={"alloc": ["random", "random", "alternate"]})
    >>> sub = mf.getitem_escalc(dat, lambda c: c["alloc"] == "random")
    >>> len(sub)
    2
    >>> mf.getitem_escalc(dat, [0, 2]).keys()
    ['alloc', 'yi', 'vi']
    >>> mf.getitem_escalc(dat, j="yi").tolist()
    [0.1, 0.2, 0.3]
    """
    t = _table(x)
    if "escalc" not in t.cls and "data.frame" not in t.cls:
        raise ValueError("Argument 'x' must be an object of class \"escalc\".")
    has_i = i is not _MISSING
    cols = list(range(len(t.names))) if j is _MISSING else _resolve_cols(j, t)
    rows = _resolve_rows(i, t) if has_i else None
    by_name = has_i and _rows_by_name(i(_coldict(t)) if callable(i) else i)
    if drop is _MISSING:
        drop = False if list_style else (True if not has_i else len(cols) == 1)
    names = [t.names[k] for k in cols]
    if drop and len(cols) == 1:
        k = cols[0]
        if rows is None or (isinstance(i, slice) and i == slice(None)):   # R: x[, "yi"]
            return AttrArray(t.cols[k].copy(), _copy.deepcopy(t.cattrs[k]), t.kinds[k])
        return AttrArray(_take(t.cols[k], t.kinds[k], rows), None, t.kinds[k])
    if drop and rows is not None and len(rows) == 1 and len(cols) > 1:
        raise NotImplementedError("drop=TRUE with a single row returns a list in R (not implemented).")
    new_cols, new_cattrs = [], []
    for k in cols:
        if rows is None:
            new_cols.append(t.cols[k].copy())
            new_cattrs.append(_copy.deepcopy(t.cattrs[k]))
        else:
            new_cols.append(_take(t.cols[k], t.kinds[k], rows))
            new_cattrs.append(None)
    if rows is not None:
        # R: re-attach 'ni' (subset), 'slab' (subset) and 'measure' to each yi variable still present
        yi_names = [nm for nm in t.attrs.get("yi.names", []) if nm in names]
        for nm in yi_names:
            src = t.cattrs[t.names.index(nm)] or {}
            pos = names.index(nm)
            a = {}
            arow = np.full(len(rows), -1) if by_name else rows
            if src.get("ni") is not None:
                a["ni"] = _take_attr(src["ni"], arow)
            if src.get("slab") is not None:
                a["slab"] = _take_attr(src["slab"], arow)
            if src.get("measure") is not None:
                a["measure"] = list(src["measure"])
            new_cattrs[pos] = a or None
    else:
        yi_names = [nm for nm in t.attrs.get("yi.names", []) if nm in names]
        for nm in yi_names:
            src = t.cattrs[t.names.index(nm)] or {}
            pos = names.index(nm)
            if src.get("measure") is not None:
                a = dict(new_cattrs[pos] or {})
                a["measure"] = list(src["measure"])
                new_cattrs[pos] = a
    attrs = {}
    for an in _VAR_ATTRS:
        old = t.attrs.get(an)
        if old and any(v in names for v in old):
            attrs[an] = [v for v in old if v in names]
    if t.attrs.get("digits") is not None:
        attrs["digits"] = _copy.deepcopy(t.attrs["digits"])
    if rows is None:
        rn, rn_int, auto = list(t.rn), t.rn_int, t.auto
    else:
        sel = [t.rn[r] if 0 <= r < t.n else None for r in rows]
        if any(s is None for s in sel) or len(set(sel)) != len(sel):
            rn = _make_unique(["NA" if s is None else s for s in sel])
            rn_int = False
        else:
            rn, rn_int = sel, t.rn_int
        auto = False
    new = Table(names, new_cols, [t.kinds[k] for k in cols], new_cattrs, [t.levels[k] for k in cols],
                rn, rn_int, auto, attrs, t.cls)
    new.n = len(rn)
    return _make_escalc(new)


# ---------------------------------------------------------------------------------------------
# "$<-.escalc"
# ---------------------------------------------------------------------------------------------

def dollar_assign_escalc(x, name, value):
    """Add, replace or remove a column of an ``Escalc`` object, in place.

    Equivalent of ``x$name <- value`` for objects of class ``escalc`` in R. If an estimate
    column (one named in ``yi.names`` and similar attributes) is removed, the attributes that name it
    are updated. The object is also changed by ``x[name] = value``.

    Parameters
    ----------
    x : Escalc
        Object to modify (changed in place).
    name : str
        Name of the column.
    value : array_like or None
        New values. A scalar or a vector whose length divides the number of rows is recycled;
        any other length raises an error. None removes the column.

    Returns
    -------
    Escalc
        The modified object ``x``.

    See Also
    --------
    getitem_escalc : Select rows and columns.
    cbind_escalc : Combine objects column-wise.
    copy_escalc : Copy before modifying.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2], vi=[0.01, 0.02])
    >>> dat = mf.dollar_assign_escalc(dat, "year", [2000, 2001])
    >>> dat.keys()
    ['yi', 'vi', 'year']
    >>> dat = mf.dollar_assign_escalc(dat, "year", None)
    >>> dat.keys()
    ['yi', 'vi']
    """
    t = _table(x)
    if value is None:
        while name in t.names:
            k = t.names.index(name)
            for lst in (t.names, t.cols, t.kinds, t.cattrs, t.levels):
                del lst[k]
            break
    else:
        kind = _infer_kind(value)
        if hasattr(value, "to_frame"):      # a pandas column: only R's attributes of a bundled escalc data set count
            attrs = _table_cattrs(yi_attributes(value))
        else:
            attrs = _copy.deepcopy(getattr(value, "attrs", None)) or None
        v = np.asarray(value)
        if v.ndim == 0:
            v = v.reshape(1)
        if len(v) != t.n:
            if len(v) == 0 or t.n % len(v) != 0:
                raise ValueError("replacement has %d row%s, data has %d" % (len(v), "" if len(v) == 1 else "s", t.n))
            v = np.tile(v, t.n // len(v))
        v = _norm(v, kind)
        if name in t.names:
            k = t.names.index(name)
            t.cols[k], t.kinds[k], t.cattrs[k], t.levels[k] = v, kind, attrs, None
        else:
            t.names.append(name)
            t.cols.append(v)
            t.kinds.append(kind)
            t.cattrs.append(attrs)
            t.levels.append(None)
        if kind == "factor":
            t.levels[t.names.index(name)] = _lsorted_chr({s for s in v if s is not None})
    for an in _VAR_ATTRS:
        if t.attrs.get(an) is not None:
            kept = [v for v in t.attrs[an] if v in t.names]
            if kept:
                t.attrs[an] = kept
            else:
                del t.attrs[an]
    _sync_cols(x, t)
    # the public fields follow: a column replaced by a plain vector has no 'measure', 'ni' and 'slab' any more
    x.attrs = _copy.deepcopy(t.attrs)
    x.col_attrs = _public_cattrs(t)
    x.yi_name = next((nm for nm in t.attrs.get("yi.names", []) if nm in t.names), x.yi_name)
    x.vi_name = next((nm for nm in t.attrs.get("vi.names", []) if nm in t.names), x.vi_name)
    return x


# ---------------------------------------------------------------------------------------------
# cbind / rbind
# ---------------------------------------------------------------------------------------------

def _as_table(a):
    """A positional argument of cbind/rbind: Escalc, Table-bearing object or dict of columns."""
    if isinstance(a, Escalc):
        return _table(a), True
    if isinstance(a, dict):
        d = dict(a)
        n = len(next(iter(d.values()))) if d else 0
        kinds = [_infer_kind(v) for v in d.values()]
        t = Table(list(d), [_norm(v, k) for v, k in zip(d.values(), kinds)], kinds,
                  [(_copy.deepcopy(getattr(v, "attrs", None)) or None) for v in d.values()],
                  rn=[str(i + 1) for i in range(n)], rn_int=True, auto=True, attrs={}, cls=("data.frame",))
        return t, False
    raise TypeError("unsupported argument for cbind/rbind: %r" % type(a))


def _rframe_as_dict(a):
    """An R data.frame (the port's RFrame) as a dict of its columns (R: cbind(escalc, data.frame))."""
    from .reshape import RFrame
    return dict(zip(a.names, a._cols)) if isinstance(a, RFrame) else a


def cbind_escalc(*args, **named):
    """Combine ``Escalc`` objects and variables column-wise.

    R: ``cbind()`` applied to objects of class ``escalc``. The first positional argument sets the
    class and attributes of the result (as in R, where dispatch is on the first argument).

    Parameters
    ----------
    *args : Escalc or dict
        Objects or dicts of columns to combine, in order. All must have the same number of rows.
    **named : array_like or Escalc or dict
        Named arguments. A vector or scalar becomes a new column (recycled to the number of rows);
        a table is added with the argument name as a prefix (``name.column``) when it has more than
        one column.

    Returns
    -------
    Escalc
        Object with the columns of all arguments side by side.

    See Also
    --------
    rbind_escalc : Stack objects row-wise.
    dollar_assign_escalc : Add a single column in place.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2], vi=[0.01, 0.02])
    >>> mf.cbind_escalc(dat, {"year": [2000, 2001]}).keys()
    ['yi', 'vi', 'year']
    >>> mf.cbind_escalc(dat, extra=[1, 2]).keys()
    ['yi', 'vi', 'extra']
    """
    items = [(None, _rframe_as_dict(a)) for a in args] + [(k, _rframe_as_dict(v)) for k, v in named.items()]
    first_is_escalc = isinstance(items[0][1], Escalc)
    parts = []  # (names, cols, kinds, cattrs, levels, table-or-None, is_escalc)
    nrows = []
    for nm, a in items:
        if isinstance(a, (Escalc, dict)):
            t, is_e = _as_table(a)
            names = list(t.names)
            if nm is not None and len(names) > 1:
                names = [nm + "." + s for s in names]
            parts.append((names, [c.copy() for c in t.cols], list(t.kinds), [_copy.deepcopy(c) for c in t.cattrs],
                          list(t.levels), t, is_e))
            nrows.append(t.n)
        else:
            v = np.asarray(a)
            if v.ndim == 0:
                v = v.reshape(1)
            kind = _infer_kind(a)
            parts.append(([nm], [_norm(v, kind).copy()], [kind], [_copy.deepcopy(getattr(a, "attrs", None)) or None],
                          [None], None, False))
            nrows.append(len(v))
    n = max(nrows)
    for p, k in zip(parts, nrows):
        if k != n and (k == 0 or n % k != 0):
            raise ValueError("arguments imply differing number of rows: %s" % ", ".join(str(v) for v in
                                                                                       dict.fromkeys(nrows)))
        if k != n:
            p[1][:] = [np.tile(c, n // k) for c in p[1]]
    names, cols, kinds, cattrs, levels = [], [], [], [], []
    rn, rn_int, auto = [str(i + 1) for i in range(n)], True, True
    got_rn = False
    for p in parts:
        names += p[0]
        cols += p[1]
        kinds += p[2]
        cattrs += p[3]
        levels += p[4]
        tb = p[5]
        if tb is not None and not got_rn and not tb.auto and tb.n == n:
            rn, rn_int, auto, got_rn = list(tb.rn), tb.rn_int, False, True
    if not first_is_escalc:
        return _make_escalc(Table(names, cols, kinds, cattrs, levels, rn, rn_int, auto, {}, ("data.frame",)))
    attrs = {}
    for an in _VAR_ATTRS:
        acc = []
        for p in parts:
            tb = p[5]
            if tb is not None and p[6]:
                acc = list(tb.attrs.get(an, [])) + acc
        acc = list(dict.fromkeys(acc))
        if acc:
            attrs[an] = acc
    last_t, last_is_e = parts[-1][5], parts[-1][6]
    if last_t is not None and last_is_e and last_t.attrs.get("digits") is not None:
        attrs["digits"] = _copy.deepcopy(last_t.attrs["digits"])
    return _make_escalc(Table(names, cols, kinds, cattrs, levels, rn, rn_int, auto, attrs, ("escalc", "data.frame")))


_KIND_RANK = {"logical": 0, "integer": 1, "double": 2}


def _concat(parts, kinds):
    if all(k in _KIND_RANK for k in kinds):
        kind = max(kinds, key=lambda k: _KIND_RANK[k])
        arrs = []
        for a, k in zip(parts, kinds):
            if k == "logical":
                a = np.array([np.nan if v is None else float(v) for v in a], dtype=float)
            arrs.append(a.astype(float) if kind == "double" or (kind == "integer" and a.dtype.kind == "f")
                        else a.astype(np.int64) if kind == "integer" else a)
        if kind == "logical":
            return _norm(np.concatenate([np.array(a, dtype=object) for a in arrs]), "logical"), "logical"
        out = np.concatenate(arrs)
        return _norm(out, kind), kind
    if any(k in ("character", "factor") for k in kinds):
        out = []
        for a, k in zip(parts, kinds):
            for v in a:
                if v is None or (isinstance(v, float) and math.isnan(v)):
                    out.append(None)
                elif isinstance(v, (bool, np.bool_)):
                    out.append("TRUE" if v else "FALSE")
                elif isinstance(v, (float, np.floating)):
                    out.append(_rchar(v))
                else:
                    out.append(str(v))
        kind = "factor" if all(k == "factor" for k in kinds) else "character"
        return np.array(out, dtype=object), kind
    raise TypeError("cannot combine columns")


def _rbind_labels(parts):
    """R: the row names of rbind.data.frame() from (row names, are they 1..n) of each argument -> (names, automatic).
    While every argument is numbered 1..n the result is numbered 1..N; after any other row names each argument keeps
    its own, with repeats made unique (a, b, 1, a1, b1, 11)."""
    labels, auto = [], True
    for own, seq in parts:
        auto = auto and seq
        labels += [str(len(labels) + i + 1) for i in range(len(own))] if auto else list(own)
    return (labels if auto else _make_unique(labels, sep="")), auto


def rbind_escalc(*args, deparse_level=1):
    """Stack ``Escalc`` objects row-wise.

    R: ``rbind()`` applied to objects of class ``escalc``. The columns are matched by name, and
    the ``ni`` and ``slab`` attributes of the estimate columns are combined along with the rows.

    Parameters
    ----------
    *args : Escalc or dict
        Objects (or dicts of columns) with the same set of column names.
    deparse_level : int, default 1
        Kept for compatibility with R's ``rbind``; it has no effect.

    Returns
    -------
    Escalc
        Object with all rows of the arguments. Row names are made unique.

    Raises
    ------
    ValueError
        If no arguments are given, or the columns of the arguments do not match.

    See Also
    --------
    cbind_escalc : Combine objects column-wise.

    Examples
    --------
    >>> import metafor as mf
    >>> a = mf.escalc("GEN", yi=[0.1, 0.2], vi=[0.01, 0.02])
    >>> b = mf.escalc("GEN", yi=[0.3], vi=[0.03])
    >>> len(mf.rbind_escalc(a, b))
    3
    """
    if not args:
        raise ValueError("no arguments")
    tabs = []
    for a in args:
        t, _ = _as_table(a)
        tabs.append(t)
    first = tabs[0]
    for t in tabs[1:]:
        if len(t.names) != len(first.names):
            raise ValueError("numbers of columns of arguments do not match")
        if set(t.names) != set(first.names) or len(set(t.names)) != len(t.names):
            raise ValueError("names do not match previous names")
    order = [[t.names.index(nm) for nm in first.names] for t in tabs]
    new_cols, new_kinds, new_levels = [], [], []
    for jj in range(len(first.names)):
        c, k = _concat([t.cols[o[jj]] for t, o in zip(tabs, order)], [t.kinds[o[jj]] for t, o in zip(tabs, order)])
        new_cols.append(c)
        new_kinds.append(k)
        if k == "factor":
            lv = []
            for t, o in zip(tabs, order):
                for s in (t.levels[o[jj]] or []):
                    if s not in lv:
                        lv.append(s)
            # R: the result is ordered when the first argument's factor is
            new_levels.append(type(first.levels[jj])(lv) if first.levels[jj] is not None else lv)
        else:
            new_levels.append(None)
    rn, auto = _rbind_labels([(t.rn, t.isseq()) for t in tabs])
    rn_int = auto
    attrs = _copy.deepcopy(first.attrs)
    cattrs = [_copy.deepcopy(first.cattrs[k]) for k in range(len(first.names))]
    names = list(first.names)
    yi_names = [nm for nm in attrs.get("yi.names", []) if nm in names]
    for nm in yi_names:
        pos_list = []
        for t in tabs:
            pos_list.append(t.names.index(nm) if nm in t.names else None)
        yi_pos = next((p for p in pos_list if p is not None), None)
        if yi_pos is None:
            continue
        ni_l, slab_l = [], []
        for t in tabs:
            ok = yi_pos < len(t.names) and t.names[yi_pos] == nm
            ca = (t.cattrs[yi_pos] or {}) if ok else {}
            ni_l.append(ca.get("ni") if ok else None)
            slab_l.append(ca.get("slab") if ok else None)
        ca = dict(cattrs[yi_pos] or {})
        if all(v is not None for v in ni_l):
            ca["ni"] = np.concatenate([np.asarray(v, dtype=float) for v in ni_l])
        else:
            ca.pop("ni", None)
        if all(v is not None for v in slab_l):
            ca["slab"] = np.array(_make_slab_unique([s for v in slab_l for s in v]), dtype=object)
        else:
            ca.pop("slab", None)
        cattrs[yi_pos] = ca or None
    return _make_escalc(Table(names, new_cols, new_kinds, cattrs, new_levels, rn, rn_int, auto, attrs, first.cls))


# ---------------------------------------------------------------------------------------------
# summary.escalc
# ---------------------------------------------------------------------------------------------

def _chkclass(t, argname):
    if "escalc" not in t.cls:
        raise ValueError("Argument '%s' must be an object of class \"escalc\"." % argname)


def _vec(v, kind="double"):
    return None if v is None else np.asarray(v, dtype=float)


def _set_col(t, name, value, kind="double", attrs=None):
    """R: dat[[name]] <- value (value None removes the column)."""
    if value is None:
        if name in t.names:
            k = t.names.index(name)
            for lst in (t.names, t.cols, t.kinds, t.cattrs, t.levels):
                del lst[k]
        return
    if name in t.names:
        k = t.names.index(name)
        t.cols[k], t.kinds[k], t.cattrs[k], t.levels[k] = _norm(value, kind), kind, attrs, None
    else:
        t.names.append(name)
        t.cols.append(_norm(value, kind))
        t.kinds.append(kind)
        t.cattrs.append(attrs)
        t.levels.append(None)


def summary_escalc(object, out_names=("sei", "zi", "pval", "ci.lb", "ci.ub"), var_names=None, H0=0, append=True,
                   replace=True, level=95, olim=None, digits=_MISSING, transf=None, **transf_args):
    """Add standard errors, test statistics and confidence intervals to an ``Escalc`` object.

    R: ``summary.escalc()``. For each estimate the function computes the standard error, the Wald
    test statistic for the null value ``H0``, its p-value and a Wald-type confidence interval. These
    are appended to the object (or returned alone). The same function is available as the
    ``summary`` method of an ``Escalc`` object.

    Parameters
    ----------
    object : Escalc
        Object created by :func:`~metafor.escalc`.
    out_names : sequence of str, default ("sei", "zi", "pval", "ci.lb", "ci.ub")
        Names of the new columns (standard errors, test statistics, p-values, lower and upper
        confidence bounds). Must have length 5; invalid names are adjusted with a warning.
    var_names : sequence of str, optional
        Names of the columns that hold the estimates and sampling variances. By default they are taken
        from the object.
    H0 : float, default 0
        Value of the estimate under the null hypothesis.
    append : bool, default True
        Whether to keep the columns of ``object`` and add the new columns to them.
    replace : bool, default True
        Whether existing values in columns named by ``out_names`` are overwritten (True) or only
        missing values are replaced (False).
    level : float, default 95
        Confidence level in percent (between 0 and 100). A value between 0.5 and 1 is read as a
        proportion (0.95 means 95).
    olim : sequence of float, optional
        Limits ``(lower, upper)`` to which the estimates and confidence bounds are truncated.
    digits : int or dict, optional
        Number of decimal places used for printing. Default is the value stored in ``object``.
    transf : callable, optional
        Function applied elementwise to the estimates and confidence bounds (for example
        ``numpy.exp``). The variances, standard errors, test statistics and p-values refer to the
        untransformed estimates and are then not included.
    **transf_args
        Extra keyword arguments passed on to ``transf``.

    Returns
    -------
    Escalc
        New object with the estimates, sampling variances and the columns named by ``out_names``.
        If ``transf`` is given, only the transformed estimates and the confidence bounds are added.

    Notes
    -----
    The intervals are Wald-type intervals, which may not be the most accurate choice for every
    outcome measure; for example, for log risk ratios it is usual to use ``transf=numpy.exp`` to
    report them on the ratio scale.

    See Also
    --------
    escalc : Compute the estimates and sampling variances.
    print_escalc : Print an ``Escalc`` object.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> dat = mf.escalc("RR", ai=[4, 6, 3, 10], bi=[119, 300, 228, 200],
    ...                 ci=[11, 29, 11, 30], di=[128, 274, 209, 190])
    >>> s = mf.summary_escalc(dat)
    >>> np.round(np.asarray(s["sei"]), 4)
    array([0.5706, 0.4411, 0.6445, 0.3522])
    >>> np.round(np.asarray(s["ci.lb"]), 4)
    array([-2.0077, -2.45  , -2.6113, -1.7423])
    >>> sr = mf.summary_escalc(dat, transf=np.exp)
    >>> sr.keys()
    ['yi', 'ci.lb', 'ci.ub']
    >>> np.round(np.asarray(sr["yi"]), 4)
    array([0.4109, 0.2049, 0.2597, 0.3492])
    """
    t0 = _table(object)
    _chkclass(t0, "object")
    t = t0.copy()
    level = _level(level)
    crit = stats.norm.isf(level / 2)
    out_names = list(out_names)
    if len(out_names) != 5:
        raise ValueError("Argument 'out.names' must be of length 5.")
    if any(a != b for a, b in zip(out_names, _make_names(out_names, unique=True))):
        out_names = _make_names(out_names, unique=True)
        warnings.warn("Argument 'out.names' does not contain syntactically valid variable names.\n"
                      "Variable names adjusted to: out.names = c('%s','%s','%s','%s','%s')." % tuple(out_names),
                      MetaforWarning)
    transf_on = callable(transf)
    if var_names is None:
        if t.attrs.get("yi.names"):
            yi_name = t.attrs["yi.names"][0]
        else:
            if "yi" not in t.names:
                raise ValueError("Cannot determine the name of the 'yi' variable.")
            yi_name = "yi"
        if t.attrs.get("vi.names"):
            vi_name = t.attrs["vi.names"][0]
        else:
            if "vi" not in t.names:
                raise ValueError("Cannot determine the name of the 'vi' variable.")
            vi_name = "vi"
    else:
        var_names = list(var_names)
        if len(var_names) != 2:
            raise ValueError("Argument 'var.names' must be of length 2.")
        if any(a != b for a, b in zip(var_names, _make_names(var_names, unique=True))):
            var_names = _make_names(var_names, unique=True)
            warnings.warn("Argument 'var.names' does not contain syntactically valid variable names.\n"
                          "Variable names adjusted to: var.names = c('%s','%s')." % tuple(var_names), MetaforWarning)
        yi_name, vi_name = var_names
    if yi_name not in t.names:
        raise ValueError("Cannot find variable '%s' in the data frame." % yi_name)
    if vi_name not in t.names:
        raise ValueError("Cannot find variable '%s' in the data frame." % vi_name)
    jy, jv = t.col(yi_name), t.col(vi_name)
    yi = t.cols[jy].astype(float)
    vi = t.cols[jv].astype(float)
    yi_attrs = t.cattrs[jy]
    H0 = np.asarray(H0, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        sei = np.sqrt(vi)
        zi = (yi - H0) / sei
        pval = 2 * stats.norm.sf(np.abs(zi))
        if transf_on:
            ci_lb = np.array([transf(v, **transf_args) for v in yi - crit * sei], dtype=float)
            ci_ub = np.array([transf(v, **transf_args) for v in yi + crit * sei], dtype=float)
            yi = np.array([transf(v, **transf_args) for v in yi], dtype=float)
            yi_attrs = None
            vi = sei = zi = pval = None
        else:
            ci_lb = yi - crit * sei
            ci_ub = yi + crit * sei
    flip = ci_lb > ci_ub
    flip[np.isnan(flip.astype(float))] = False
    lo, hi = np.where(flip, ci_ub, ci_lb), np.where(flip, ci_lb, ci_ub)
    ci_lb, ci_ub = lo, hi
    if olim is not None:
        olim = np.sort(np.asarray(olim, dtype=float)) if len(olim) == 2 else None
        if olim is None:
            raise ValueError("Argument 'olim' must be of length 2.")

        def apply(v):
            v = v.copy()
            with np.errstate(invalid="ignore"):
                v[v < olim[0]] = olim[0]
                v[v > olim[1]] = olim[1]
            return v
        yi, ci_lb, ci_ub = apply(yi), apply(ci_lb), apply(ci_ub)
    # x[[yi.name]] <- yi ; x[[vi.name]] <- vi
    t.cols[jy], t.cattrs[jy] = yi, yi_attrs
    if vi is None:
        _set_col(t, vi_name, None)
    else:
        t.cols[t.col(vi_name)] = vi
    if append:
        dat = Table(t.names, t.cols, t.kinds, t.cattrs, t.levels, t.rn, t.rn_int, t.auto, {}, ("data.frame",))
        if replace:
            for nm, v in zip(out_names, (sei, zi, pval, ci_lb, ci_ub)):
                _set_col(dat, nm, v)
        else:
            for nm, v in zip(out_names, (sei, zi, pval, ci_lb, ci_ub)):
                if nm in dat.names:
                    if v is None:
                        raise ValueError("replacement has length zero")
                    k = dat.names.index(nm)
                    cur = dat.cols[k].astype(float)
                    na = np.isnan(cur)
                    cur[na] = v[na]
                    dat.cols[k] = cur
                else:
                    _set_col(dat, nm, v)
    else:
        if transf_on:
            d_names, d_cols = [yi_name, out_names[3], out_names[4]], [yi, ci_lb, ci_ub]
            d_attrs = [yi_attrs, None, None]
        else:
            d_names = [yi_name, vi_name] + list(out_names)
            d_cols = [yi, vi, sei, zi, pval, ci_lb, ci_ub]
            d_attrs = [yi_attrs] + [None] * 6
        n = len(yi)
        dat = Table(d_names, [np.asarray(c, dtype=float) for c in d_cols], ["double"] * len(d_names), d_attrs,
                    rn=[str(i + 1) for i in range(n)], rn_int=True, auto=True, attrs={}, cls=("data.frame",))
    xdigits = t0.attrs.get("digits")
    if digits is not _MISSING:
        dg = _get_digits(xdigits, digits)
    else:
        dg = _copy.deepcopy(xdigits)
    if dg is None:
        dg = 4
    dat.attrs["digits"] = dg
    if var_names is not None:
        dat.attrs["yi.names"] = list(dict.fromkeys([var_names[0]] + t0.attrs.get("yi.names", [])))
        dat.attrs["vi.names"] = list(dict.fromkeys([var_names[1]] + t0.attrs.get("vi.names", [])))
    else:
        dat.attrs["yi.names"] = list(dict.fromkeys([yi_name] + t0.attrs.get("yi.names", [])))
        dat.attrs["vi.names"] = list(dict.fromkeys([vi_name] + t0.attrs.get("vi.names", [])))
    for an, nm in zip(("sei.names", "zi.names", "pval.names", "ci.lb.names", "ci.ub.names"), out_names):
        dat.attrs[an] = list(dict.fromkeys([nm] + t0.attrs.get(an, [])))
    dat.cls = ["escalc", "data.frame"]
    dat.n = len(dat.rn)
    return _make_escalc(dat)


# ---------------------------------------------------------------------------------------------
# print.escalc / head
# ---------------------------------------------------------------------------------------------

def _plain_strings(arr, kind):
    arr = np.asarray(arr)
    if kind in ("double", "integer"):  # format(): common width, right-justified
        s = rformat_num(arr) if kind == "double" else \
            ["NA" if (isinstance(v, float) and math.isnan(v)) else str(int(v)) for v in arr]
        w = builtins_max([len(v) for v in s] + [0])
        return [v.rjust(w) for v in s]
    if kind == "logical":
        s = ["NA" if v is None else ("TRUE" if v else "FALSE") for v in arr]
        w = max([len(v) for v in s] + [0])
        return [v.rjust(w) for v in s]
    return ["<NA>" if v is None else str(v) for v in arr]


def _layout(rownames, colnames, cols, width, right=True, show_rn=True):
    """R: print.matrix of a character matrix (quote=FALSE) with print.gap=1, wrapped at ``width``."""
    nr = len(rownames)
    rnames = list(rownames) if show_rn else [""] * nr
    rw = max([len(r) for r in rnames] + [0])
    widths = [max([len(colnames[j])] + [len(c) for c in cols[j]]) for j in range(len(cols))]
    chunks, cur, tot = [], [], rw
    for j, w in enumerate(widths):
        if cur and tot + 1 + w >= width:    # R (printMatrix): a column is added only while the line stays < width
            chunks.append(cur)
            cur, tot = [], rw
        cur.append(j)
        tot += 1 + w
    if cur or not chunks:
        chunks.append(cur)

    def cell(j, s):
        return s.rjust(widths[j]) if right else s.ljust(widths[j])

    lines = []
    for ch in chunks:
        lines.append(" " * rw + "".join(" " + cell(j, colnames[j]) for j in ch))
        for i in range(nr):
            lines.append(rnames[i].ljust(rw) + "".join(" " + cell(j, cols[j][i]) for j in ch))
    return lines


@_spaced
def format_escalc(x, digits=None, row_names=True, right=True, max=None, width=80):
    """Return the text that printing an ``Escalc`` object produces.

    The estimates, sampling variances, standard errors, test statistics, p-values and confidence
    bounds are rounded to the number of digits stored in the object (or ``digits``); other columns
    are formatted as they are. The values in the object itself are not rounded. Also available as
    the ``format`` method of an ``Escalc`` object.

    Parameters
    ----------
    x : Escalc
        Object to format.
    digits : int or dict, optional
        Number of decimal places. Default is the value stored in ``x`` (4 unless set otherwise).
    row_names : bool, default True
        Whether to show the row names.
    right : bool, default True
        Whether to right-align the columns (False left-aligns).
    max : int, optional
        Maximum number of cells to print; further rows are omitted.
    width : int, default 80
        Line width in characters. Wide tables are wrapped over several blocks of columns.

    Returns
    -------
    str
        Formatted table, starting and ending with a blank line.

    See Also
    --------
    print_escalc : Write this text to a stream.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1234, 0.2], vi=[0.01, 0.02])
    >>> mf.format_escalc(dat, digits=2).split()
    ['yi', 'vi', '1', '0.12', '0.01', '2', '0.20', '0.02']
    """
    t = _table(x)
    _chkclass(t, "x")
    # R: print.escalc() calls .get.digits(digits = digits, xdigits = attr(x, "digits"), dmiss = FALSE) with digits
    # defaulting to the stored attribute, so the stored digits override the 'digits' package option.
    dg = get_digits(None, digits if digits is not None else t.attrs.get("digits"))
    names = t.names

    def pos(attr):
        out = []
        for nm in t.attrs.get(attr, []):
            if nm in names:
                out.append(names.index(nm))
        return out

    fmt = {}
    for attr, kind, key in (("yi.names", "x", "est"), ("vi.names", "x", "var"), ("sei.names", "x", "se"),
                            ("zi.names", "x", "test"), ("pval.names", "p", "pval"), ("ci.lb.names", "x", "ci"),
                            ("ci.ub.names", "x", "ci")):
        for p in pos(attr):
            fmt[p] = (kind, dg[key])
    n = t.n
    n0 = n
    if max is not None and len(names) > 0:
        n0 = max // len(names)
    omit = n0 < n
    idx = np.arange(n0 if omit else n)
    cols = []
    for j, (nm, c, k) in enumerate(zip(names, t.cols, t.kinds)):
        c = c[idx]
        if j in fmt and k == "character":      # R: formatC() leaves strings alone (e.g. from dfround(drop0=FALSE))
            cols.append(["NA" if v is None else str(v) for v in c])
        elif j in fmt:
            kind, d = fmt[j]
            cols.append(fmtp(c, d) if kind == "p" else fmtx(c, d))
        else:
            cols.append(_plain_strings(c, k))
    lines = [""]
    if n == 0:
        w = builtins_max([len(s) for s in names] + [0])
        labw = len("[%d]" % len(names)) if names else 3
        per = builtins_max(1, (width - labw) // (w + 1))
        out = []
        for s in range(0, len(names), per):
            lab = ("[%d]" % (s + 1)).rjust(labw)
            out.append(lab + "".join(" " + nm.ljust(w) for nm in names[s:s + per]))
        lines += out + ["<0 rows> (or 0-length row.names)"]
    else:
        # R prints a repeated column name as name.1, name.2, ...
        shown = [n if n not in names[:j] else "%s.%d" % (n, names[:j].count(n)) for j, n in enumerate(names)]
        lines += _layout([t.rn[i] for i in idx], shown, cols, width, right=right, show_rn=row_names)
        if omit:
            lines.append(" [ reached 'max' / getOption(\"max.print\") -- omitted %d rows ]" % (n - n0))
    return "\n" + table_text(lines[1:]) + "\n"


builtins_max = max


def print_escalc(x, digits=None, file=None, **kwargs):
    """Print an ``Escalc`` object.

    R: ``print.escalc()``. Writes the text from :func:`format_escalc`, so the estimates and
    sampling variances are shown rounded (to 4 decimals by default) while the stored values keep
    full precision. Also available as the ``print`` method of an ``Escalc`` object.

    Parameters
    ----------
    x : Escalc
        Object to print.
    digits : int or dict, optional
        Number of decimal places. Default is the value stored in ``x``.
    file : file-like, optional
        Object with a ``write`` method. Default is standard output.
    **kwargs
        Further arguments for :func:`format_escalc` (``row_names``, ``right``, ``max``, ``width``).

    Returns
    -------
    None

    See Also
    --------
    format_escalc : Return the printed text as a string.
    summary_escalc : Add confidence intervals before printing.

    Examples
    --------
    >>> import io
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1234, 0.2], vi=[0.01, 0.02])
    >>> buf = io.StringIO()
    >>> mf.print_escalc(dat, digits=2, file=buf)
    >>> buf.getvalue().split()
    ['yi', 'vi', '1', '0.12', '0.01', '2', '0.20', '0.02']
    """
    import sys
    (file or sys.stdout).write(format_escalc(x, digits, **kwargs))


def head_escalc(x, n=6):
    """First rows of an ``Escalc`` object.

    Parameters
    ----------
    x : Escalc
        Object to subset.
    n : int, default 6
        Number of rows. A negative value drops that many rows from the end.

    Returns
    -------
    Escalc
        Object with the selected rows and all columns and attributes. Also available as the
        ``head`` method of an ``Escalc`` object.

    See Also
    --------
    getitem_escalc : General row and column selection.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2, 0.3], vi=[0.01, 0.02, 0.03])
    >>> len(mf.head_escalc(dat, 2))
    2
    >>> len(mf.head_escalc(dat, -1))
    2
    """
    k = _table(x).n
    n = int(n)
    m = min(n, k) if n >= 0 else builtins_max(k + n, 0)
    return getitem_escalc(x, np.arange(m), _MISSING, drop=False)


# ---------------------------------------------------------------------------------------------
# aggregate.escalc
# ---------------------------------------------------------------------------------------------

def _getx(arg, t, name):
    if arg is None:
        return None
    if callable(arg):
        return arg(_coldict(t))
    if isinstance(arg, str):
        if arg not in t.names:
            raise ValueError("Cannot find the object/variable ('%s') specified for the '%s' argument." % (arg, name))
        return _colvec(t, t.col(arg))
    return arg


def _chksubset(subset, k):
    """R: .chksubset(subset, k); the shared helper in _rhelp."""
    from ._rhelp import chksubset
    return chksubset(subset, k, "subset", stoponk0=True)


def _anynav(V):
    k = V.shape[0]
    not_na = ~np.isnan(np.diag(V))
    nd = not_na.copy()
    for i in np.where(nd)[0]:
        not_na[i] = not np.isnan(V[i, nd]).any()
    return ~not_na


def _lsorted_chr(vals):
    from .reshape import _lsorted
    return _lsorted(vals)


def _mode_chr(vals, na_rm, levels=None):
    """R: tail(names(sort(table(x))), 1) -- ties go to the last name in level order."""
    present = [v for v in vals if v is not None]
    if levels is None:
        from .reshape import _lsorted
        lv = _lsorted(set(present))
    else:
        lv = list(levels)
    counts = [(l, sum(1 for v in present if v == l)) for l in lv]
    if not na_rm and any(v is None for v in vals):
        counts.append((None, sum(1 for v in vals if v is None)))
    if not counts:
        raise ValueError("arguments imply differing number of rows: 1, 0")
    order = sorted(range(len(counts)), key=lambda i: counts[i][1])  # stable ascending
    return counts[order[-1]][0]


def _assemble(res):
    if all(r is None or isinstance(r, str) for r in res) and any(isinstance(r, str) for r in res):
        return np.array(res, dtype=object), "character"
    if all(isinstance(r, (bool, np.bool_)) for r in res):
        return np.array(res, dtype=object), "logical"
    if all(isinstance(r, (int, np.integer)) and not isinstance(r, (bool, np.bool_)) for r in res):
        return np.array(res, dtype=np.int64), "integer"
    return np.array([np.nan if r is None else float(r) for r in res], dtype=float), "double"


def aggregate_escalc(x, cluster=None, time=None, obs=None, V=None, struct="CS", rho=None, phi=None, weighted=True,
                     checkpd=True, fun=None, na_rm=True, addk=False, subset=None, select=None, digits=_MISSING,
                     var_names=None):
    """Aggregate multiple estimates within studies (or other clusters) into one.

    R: ``aggregate.escalc()``. Estimates that belong to the same cluster (for example, several
    effect sizes from one study) are combined into a single estimate using inverse-variance
    (generalized least squares) weighting, taking into account the assumed correlation between the
    sampling errors. Other variables are aggregated too: numeric ones are averaged, logical ones
    averaged (giving the proportion), and others take the most frequent value. Also available as
    the ``aggregate`` method of an ``Escalc`` object.

    Ideally, dependent estimates are analyzed with a multilevel or multivariate model (see
    :func:`~metafor.rma_mv`); aggregation is a simpler alternative.

    Parameters
    ----------
    x : Escalc
        Object created by :func:`~metafor.escalc` (a plain table does not work).
    cluster : array_like or str or callable
        Clustering variable (for example the study). A str is the name of a column of ``x``; a
        callable receives a dict of the columns and returns the variable (R: an expression
        evaluated in the data); anything else is taken as values. Missing values are not allowed.
    time : array_like or str or callable, optional
        Time points of the estimates; needed for ``struct`` ``"CAR"``, ``"CS+CAR"`` and ``"CS*CAR"``.
    obs : array_like or str or callable, optional
        Variable that distinguishes estimates at the same time point; needed for ``"CS*CAR"``.
    V : array_like or str or dict or Escalc, optional
        Variance-covariance matrix of the sampling errors (a full matrix, or a vector of variances),
        for example from :func:`~metafor.vcalc`. If given, ``struct``, ``time``, ``obs``, ``rho`` and
        ``phi`` are ignored.
    struct : {"CS", "ID", "CAR", "CS+CAR", "CS*CAR"}, default "CS"
        Structure of the correlations among the sampling errors within a cluster: independent
        (``"ID"``), compound symmetric (``"CS"``, correlation ``rho``), continuous-time autoregressive
        (``"CAR"``, correlation ``phi ** |time difference|``), or one of the two combinations.
    rho : float or array_like, optional
        Correlation within clusters (for ``"CS"``, ``"CS+CAR"``, ``"CS*CAR"``). Can have one value
        per cluster.
    phi : float or array_like, optional
        Autocorrelation within clusters (for ``"CAR"``, ``"CS+CAR"``, ``"CS*CAR"``). Can have one
        value per cluster.
    weighted : bool, default True
        True: inverse-variance weighting. False: unweighted averages (the correlations are still
        used for the variance of the aggregated estimate).
    checkpd : bool, default True
        Whether to check that the variance-covariance matrices within clusters are positive definite.
    fun : sequence of three callables, optional
        Functions used to aggregate other variables: for numeric, logical and all other types.
    na_rm : bool or sequence of two bool, default True
        Whether to drop missing values before aggregating; two values apply to the estimates and to
        the other variables respectively.
    addk : bool, default False
        Whether to add the cluster size as a column ``ki``.
    subset : array_like or str or callable, optional
        Logical or numeric vector (R conventions: 1-based, negative values exclude) selecting
        the rows to aggregate.
    select : list of str or int, optional
        Names (or 0-based positions) of the columns to keep in the result.
    digits : int or dict, optional
        Number of decimal places used for printing. Default is the value stored in ``x``.
    var_names : sequence of str, optional
        Names of the columns that hold the estimates and sampling variances. Detected from ``x`` by
        default.

    Returns
    -------
    Escalc
        Object with one row per cluster, holding the aggregated estimates, sampling variances and
        the aggregated other variables.

    See Also
    --------
    escalc : Create ``Escalc`` objects.
    summary_escalc : Confidence intervals for the aggregated estimates.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> dat = mf.escalc("GEN", yi=[0.2, 0.4, 0.1, 0.5], vi=[0.04, 0.04, 0.02, 0.06],
    ...                 data={"study": ["a", "a", "b", "b"]})
    >>> agg = mf.aggregate_escalc(dat, cluster="study", struct="ID", addk=True)
    >>> agg["study"].tolist()
    ['a', 'b']
    >>> np.round(np.asarray(agg["yi"]), 4)
    array([0.3, 0.2])
    >>> np.round(np.asarray(agg["vi"]), 4)
    array([0.02 , 0.015])
    >>> agg["ki"].tolist()
    [2, 2]
    """
    t = _table(x)
    _chkclass(t, "x")
    if struct not in ("ID", "CS", "CAR", "CS+CAR", "CS*CAR"):
        raise ValueError("Unknown 'struct' specified.")
    if cluster is None:
        raise ValueError("Must specify the 'cluster' variable.")
    na_rm = [na_rm, na_rm] if np.ndim(na_rm) == 0 or len(na_rm) == 1 else list(na_rm)
    na_rm = [bool(np.ravel(na_rm)[0]), bool(na_rm[1])] if len(na_rm) == 2 else [bool(na_rm[0])] * 2
    k = t.n
    Vg = _getx(V, t, "V")
    cl = _getx(cluster, t, "cluster")
    tm = _getx(time, t, "time")
    ob = _getx(obs, t, "obs")
    sub = _getx(subset, t, "subset")
    cl = np.asarray(cl, dtype=object) if not isinstance(cl, np.ndarray) else cl
    if any(v is None or (isinstance(v, float) and math.isnan(v)) for v in cl):
        raise ValueError("No missing values allowed in 'cluster' variable.")
    if len(cl) != k:
        raise ValueError("Length of the variable specified via 'cluster' (%d) does not match the length of the "
                         "data (%d)." % (len(cl), k))

    def uniq(a):
        seen, out = set(), []
        for v in a:
            if v not in seen:
                seen.add(v)
                out.append(v)
        return out

    ucl = uniq(list(cl))
    n = len(ucl)
    if var_names is None:
        if t.attrs.get("yi.names"):
            yi_name = t.attrs["yi.names"][0]
        else:
            if "yi" not in t.names:
                raise ValueError("Cannot determine the name of the 'yi' variable.")
            yi_name = "yi"
        if t.attrs.get("vi.names"):
            vi_name = t.attrs["vi.names"][0]
        else:
            if "vi" not in t.names:
                raise ValueError("Cannot determine the name of the 'vi' variable.")
            vi_name = "vi"
    else:
        if len(var_names) != 2:
            raise ValueError("Argument 'var.names' must be of length 2.")
        yi_name, vi_name = var_names
    if yi_name not in t.names:
        raise ValueError("Cannot find variable '%s' in the data frame." % yi_name)
    if vi_name not in t.names:
        raise ValueError("Cannot find variable '%s' in the data frame." % vi_name)
    if t.kinds[t.col(yi_name)] not in ("double", "integer"):
        raise ValueError("Variable '%s' is not numeric." % yi_name)
    if t.kinds[t.col(vi_name)] not in ("double", "integer"):
        raise ValueError("Variable '%s' is not numeric." % vi_name)
    yi = t.cols[t.col(yi_name)].astype(float)
    vi = t.cols[t.col(vi_name)].astype(float)

    def expand1(v, m):
        v = np.atleast_1d(np.asarray(v, dtype=float))
        return np.repeat(v, m) if len(v) == 1 else v

    if Vg is None:
        if struct in ("CS", "CS+CAR", "CS*CAR"):
            if rho is None:
                raise ValueError("Must specify 'rho' for this var-cov structure.")
            rho = expand1(rho, n)
            if len(rho) != n:
                raise ValueError("Length of 'rho' (%d) does not match the number of clusters (%d)." % (len(rho), n))
            if (rho > 1).any() or (rho < -1).any():
                raise ValueError("Value(s) of 'rho' must be in [-1,1].")
        if struct in ("CAR", "CS+CAR", "CS*CAR"):
            if phi is None:
                raise ValueError("Must specify 'phi' for this var-cov structure.")
            phi = expand1(phi, n)
            if len(phi) != n:
                raise ValueError("Length of 'phi' (%d) does not match the number of clusters (%d)." % (len(phi), n))
            if (phi > 1).any() or (phi < 0).any():
                raise ValueError("Value(s) of 'phi' must be in [0,1].")
            if tm is None:
                raise ValueError("Must specify a 'time' variable for this var-cov structure.")
            tm_text = np.asarray(tm).dtype.kind not in "biuf"   # R: outer() of the times stops further down
            if not tm_text:
                tm = np.asarray(tm, dtype=float)
            if len(tm) != k:
                raise ValueError("Length of the variable specified via 'time' (%d) does not match the length of the "
                                 "data (%d)." % (len(tm), k))
            if struct == "CS*CAR":
                if ob is None:
                    raise ValueError("Must specify an 'obs' variable for this var-cov structure.")
                ob = np.asarray(ob, dtype=float) if np.asarray(ob).dtype.kind in "biuf" else np.asarray(ob, dtype=object)   # R: any labels, compared with ==
                if len(ob) != k:
                    raise ValueError("Length of the variable specified via 'obs' (%d) does not match the length of "
                                     "the data (%d)." % (len(ob), k))
        if struct in ("CAR", "CS+CAR", "CS*CAR") and tm_text:
            raise ValueError("non-numeric argument to binary operator")
        R = np.zeros((k, k)) if struct != "ID" else np.eye(k)
        for i, u in enumerate(ucl):
            m = np.array([v == u for v in cl])
            ix = np.where(m)[0]
            blk = np.ix_(ix, ix)
            if struct == "CS":
                R[blk] = rho[i]
            elif struct == "CAR":
                R[blk] = phi[i] ** np.abs(tm[ix][:, None] - tm[ix][None, :])
            elif struct == "CS+CAR":
                R[blk] = rho[i] + (1 - rho[i]) * phi[i] ** np.abs(tm[ix][:, None] - tm[ix][None, :])
            elif struct == "CS*CAR":
                eq = ob[ix][:, None] == ob[ix][None, :]
                na_o = np.array([o is None or (isinstance(o, float) and o != o) for o in ob[ix]])
                cs = np.where(na_o[:, None] | na_o[None, :], np.nan, np.where(eq, 1.0, rho[i]))   # R: ifelse(NA, 1, rho) is NA
                R[blk] = cs * phi[i] ** np.abs(tm[ix][:, None] - tm[ix][None, :])
        np.fill_diagonal(R, 1.0)
        with np.errstate(invalid="ignore"):      # a missing vi
            S = np.sqrt(vi)
        Vm = S[:, None] * R * S[None, :]
        if np.isnan(R).any():
            # R: S %*% R %*% S with the dense diagonal matrix S, where 0 * NA is NA, so an NA anywhere in R gives NA
            # in every element of V
            Vm = np.full((k, k), np.nan)
    else:
        if isinstance(Vg, dict) or isinstance(Vg, Escalc):
            d = Vg.to_dict() if isinstance(Vg, Escalc) else Vg
            Vg = np.column_stack([np.asarray(v, dtype=float) for v in d.values()])
        Vg = np.asarray(Vg, dtype=float)
        if Vg.ndim == 0 or Vg.ndim == 1:
            Vv = expand1(Vg, k)
            if len(Vv) != k:
                raise ValueError("Length of 'V' (%d) does not match the length of the data frame (%d)." % (len(Vv), k))
            Vm = np.diag(Vv)
        else:
            Vm = Vg
            if Vm.shape[0] != Vm.shape[1]:
                raise ValueError("'V' must be a square matrix.")
            d = np.abs(Vm - Vm.T)
            ok = np.all(np.isnan(Vm) == np.isnan(Vm.T))
            if ok:
                msk = ~np.isnan(Vm)
                scale = np.mean(np.abs(Vm[msk])) if msk.any() else 0.0
                diff = np.mean(d[msk]) if msk.any() else 0.0
                ok = (diff / scale if scale > 0 else diff) < 100 * _EPS
            if not ok:
                raise ValueError("'V' must be a symmetric matrix.")
            if Vm.shape[0] != k:
                raise ValueError("Dimensions of 'V' (%dx%d) do not match the length of the data frame (%d)." %
                                 (Vm.shape[0], Vm.shape[1], k))
        for i, u in enumerate(ucl):
            m = np.array([v == u for v in cl])
            blk = np.abs(Vm[np.ix_(m, ~m)])
            if np.any(blk[~np.isnan(blk)] >= _EPS):
                warnings.warn("Estimates in cluster '%s' appear to have non-zero covariances with estimates belonging "
                              "to different clusters." % _rchar(u), MetaforWarning)
    keep = np.arange(k)
    if sub is not None:
        s = _chksubset(sub, k)
        keep = np.where(s)[0]
        yi = yi[keep]
        Vm = Vm[np.ix_(keep, keep)]
        cl = cl[keep]
        ucl = uniq(list(cl))
        n = len(ucl)
        if len(keep) == 0:
            raise ValueError("Processing terminated since k == 0.")
    if na_rm[0]:
        has_na = np.isnan(yi) | _anynav(Vm)
        if has_na.any():
            nk = ~has_na
            keep = keep[nk]
            yi = yi[nk]
            Vm = Vm[np.ix_(nk, nk)]
            cl = cl[nk]
        ucl = uniq(list(cl))
        n = len(ucl)
        if len(keep) == 0:
            raise ValueError("Processing terminated since k == 0.")
    kk = len(keep)
    masks = [np.array([v == u for v in cl]) for u in ucl]
    if checkpd:
        all_pd = True
        for i, u in enumerate(ucl):
            Vi = Vm[np.ix_(masks[i], masks[i])]
            if not np.isnan(Vi).any():
                if (np.linalg.eigvalsh(Vi) <= _EPS).any():
                    all_pd = False
                    warnings.warn("'V' appears to be not positive definite in cluster %s." % _rchar(u), MetaforWarning)
        if not all_pd:
            raise ValueError("Cannot aggregate estimates with a non-positive-definite 'V' matrix.")
    yi_agg = np.full(n, np.nan)
    vi_agg = np.full(n, np.nan)
    for i, u in enumerate(ucl):
        Vi = Vm[np.ix_(masks[i], masks[i])]
        if weighted:
            try:
                if not np.isfinite(Vi).all():
                    raise np.linalg.LinAlgError
                L = np.linalg.cholesky(Vi)
                Linv = linalg.solve_triangular(L, np.eye(len(Vi)), lower=True)
                Wi = Linv.T @ Linv
            except np.linalg.LinAlgError:
                raise ValueError("Cannot take inverse of 'V' in cluster %s." % _rchar(u))
            sw = Wi.sum()
            yi_agg[i] = (Wi @ yi[masks[i]]).sum() / sw
            vi_agg[i] = 1 / sw
        else:
            ki = masks[i].sum()
            yi_agg[i] = yi[masks[i]].sum() / ki
            vi_agg[i] = Vi.sum() / ki ** 2
    if fun is not None:
        if not isinstance(fun, (list, tuple)) or len(fun) != 3 or any(not callable(f) for f in fun):
            raise ValueError("Argument 'fun' must be a list of functions of length 3.")
        fun1, fun2, fun3 = fun
    else:
        def fun1(v):
            v = np.asarray(v, dtype=float)
            if na_rm[1]:
                v = v[~np.isnan(v)]
            m = v.mean() if len(v) else float("nan")
            return None if math.isnan(m) else m
        fun2 = fun1
        fun3 = None
    # per-cluster aggregation of every column of x[keep, ]
    out_cols, out_kinds, out_levels = [], [], []
    for j, (nm, c, kd) in enumerate(zip(t.names, t.cols, t.kinds)):
        c = c[keep]
        res = []
        for i in range(n):
            v = c[masks[i]]
            if kd in ("double", "integer"):
                r = fun1(v)
            elif kd == "logical":
                if any(e is None for e in v):
                    r = fun2(np.array([np.nan if e is None else float(e) for e in v]))
                else:
                    r = fun2(np.array([bool(e) for e in v]))
            else:
                if fun3 is None:
                    r = _mode_chr(list(v), na_rm[1], t.levels[j] if kd == "factor" else None)
                else:
                    r = fun3(np.array(v, dtype=object))
            if isinstance(r, np.generic):
                r = r.item()
            if isinstance(r, float) and math.isnan(r):
                r = None
            res.append(r)
        arr, kind = _assemble(res)
        if kd == "factor":
            kind = "factor"
            out_levels.append(_lsorted_chr({s for s in arr if s is not None}))
        else:
            out_levels.append(None)
        out_cols.append(arr)
        out_kinds.append(kind)
    names = list(t.names)
    for j, nm in enumerate(names):
        if nm == yi_name:
            out_cols[j], out_kinds[j] = yi_agg.copy(), "double"
        if nm == vi_name:
            out_cols[j], out_kinds[j] = vi_agg.copy(), "double"
    cattrs = [None] * len(names)
    if addk:
        names.append("ki")
        out_cols.append(np.array([int(m.sum()) for m in masks], dtype=np.int64))
        out_kinds.append("integer")
        out_levels.append(None)
        cattrs.append(None)
    measure = None
    ca = t.cattrs[t.col(yi_name)] or {}
    if ca.get("measure"):
        measure = ca["measure"]
    cattrs[names.index(yi_name)] = {"measure": list(measure) if measure else ["GEN"]}
    attrs = {"yi.names": [yi_name], "vi.names": [vi_name]}
    xd = t.attrs.get("digits")
    if digits is not _MISSING:
        dg = _get_digits(xd, digits)
    else:
        dg = _copy.deepcopy(xd)
    attrs["digits"] = dg if dg is not None else 4
    out = Table(names, out_cols, out_kinds, cattrs, out_levels, rn=[str(i + 1) for i in range(n)], rn_int=True,
                auto=True, attrs=attrs, cls=("escalc", "data.frame"))
    xagg = _make_escalc(out)
    if select is not None:
        sel = [names.index(s) if isinstance(s, str) else int(s) for s in select]
        xagg = getitem_escalc(xagg, _MISSING, sel, drop=False)
        tt = _table(xagg)
        tt.rn, tt.rn_int, tt.auto = [str(i + 1) for i in range(tt.n)], True, True
    return xagg


# ---------------------------------------------------------------------------------------------
# registration
# ---------------------------------------------------------------------------------------------

_SAVED = {}
_ATTACH = ("__getitem__", "__setitem__", "__len__", "__str__", "__repr__", "summary", "aggregate", "print", "format",
           "head", "cbind", "rbind")


def _esc_getitem(self, key):
    if isinstance(key, str):
        t = _table(self)
        if key not in t.names:
            raise KeyError(key)
        return _colvec(t, t.col(key))
    if isinstance(key, tuple):
        i, j = key if len(key) == 2 else (key[0], _MISSING)
        return getitem_escalc(self, _MISSING if i is None else i, _MISSING if j is None else j)
    if isinstance(key, slice):
        return getitem_escalc(self, key)
    if isinstance(key, (list, np.ndarray)) and len(key) and all(isinstance(v, str) for v in key):
        return getitem_escalc(self, _MISSING, list(key), list_style=True)
    return getitem_escalc(self, key)


def _esc_setitem(self, key, value):
    dollar_assign_escalc(self, key, value)


def _esc_len(self):
    return _table(self).n


def _esc_format(self, digits=None, **kw):
    t = _table(self)
    if list(t.cls) != ["data.frame"]:
        return format_escalc(self, digits, **kw)
    # R: print() of an object that is only a data frame uses print.data.frame (print.escalc() itself rejects it)
    cols = [_plain_strings(c, k) for c, k in zip(t.cols, t.kinds)]
    lines = _layout(list(t.rn), list(t.names), cols, kw.get("width", 80), right=kw.get("right", True),
                    show_rn=kw.get("row_names", True))
    return "".join(line.rstrip() + "\n" for line in lines)


def _esc_str(self):
    return _esc_format(self)[:-1]


def _esc_print(self, digits=None, file=None, **kw):
    (file or sys.stdout).write(_esc_format(self, digits, **kw))


def register_escalc_methods(cls=Escalc):
    """Attach the method functions to the ``Escalc`` class.

    After this call an ``Escalc`` object supports ``x[...]`` indexing and item assignment
    (:func:`getitem_escalc`, :func:`dollar_assign_escalc`), ``len(x)``, ``str(x)`` and ``repr(x)``,
    and the methods ``x.summary()``, ``x.aggregate()``, ``x.print()``, ``x.format()``
    and the static ``Escalc.cbind`` and ``Escalc.rbind``. The package calls this function on import,
    so it is only needed after :func:`unregister_escalc_methods`.

    Parameters
    ----------
    cls : type, default Escalc
        Class to modify.

    Returns
    -------
    None

    See Also
    --------
    unregister_escalc_methods : Undo this function.

    Examples
    --------
    >>> import metafor as mf
    >>> mf.unregister_escalc_methods()
    >>> mf.register_escalc_methods()
    >>> dat = mf.escalc("GEN", yi=[0.1, 0.2], vi=[0.01, 0.02])
    >>> len(dat), dat.head(1).keys()
    (2, ['yi', 'vi'])
    """
    table = {
        "__getitem__": _esc_getitem, "__setitem__": _esc_setitem, "__len__": _esc_len, "__str__": _esc_str,
        "__repr__": _esc_str, "summary": summary_escalc, "aggregate": aggregate_escalc, "print": _esc_print,
        "format": _esc_format, "cbind": staticmethod(cbind_escalc),
        "rbind": staticmethod(rbind_escalc),
    }
    for name, fn in table.items():
        if (cls, name) not in _SAVED:
            _SAVED[(cls, name)] = cls.__dict__.get(name, _MISSING)
        setattr(cls, name, fn)


def unregister_escalc_methods(cls=Escalc):
    """Restore the attributes that :func:`register_escalc_methods` replaced.

    Methods that the class did not have before are removed again, and replaced ones are put
    back. Calling it twice does nothing the second time.

    Parameters
    ----------
    cls : type, default Escalc
        Class to restore.

    Returns
    -------
    None

    See Also
    --------
    register_escalc_methods : Attach the method functions.

    Examples
    --------
    >>> import metafor as mf
    >>> mf.unregister_escalc_methods()
    >>> mf.register_escalc_methods()
    >>> mf.escalc("GEN", yi=[0.1], vi=[0.01])["yi"].tolist()
    [0.1]
    """
    for name in _ATTACH:
        key = (cls, name)
        if key in _SAVED:
            old = _SAVED.pop(key)
            if old is _MISSING:
                delattr(cls, name)
            else:
                setattr(cls, name, old)
