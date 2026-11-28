# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of the methods for objects of class "escalc" from the R package
# 'metafor' 5.3-4 (pinned commit 0031b3e): methods.escalc.r ("[.escalc", "$<-.escalc",
# cbind.escalc, rbind.escalc), summary.escalc.r, print.escalc.r, aggregate.escalc.r, plus
# the pieces of base R / metafor helpers they rely on (data.frame row-name rules, make.names,
# make.unique, .level, .get.digits, .chksubset, .psort, .applyolim, .anyNAv, .chkpd).
# Original R code Copyright (C) Wolfgang Viechtbauer; this port is distributed under the same
# licence (GPL-2.0-or-later).  See PROVENANCE-W1-escalc-methods.md.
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
import warnings

import numpy as np
from scipy import linalg, stats

from ._print import fmtp, fmtx, get_digits, rformat_num, table_text
from .escalc import Escalc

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
    x = [_rchar(v) if not isinstance(v, str) else v for v in x]
    ux = []
    for v in x:
        if v not in ux:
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
    """The full named ``digits`` vector escalc() stores (all entries equal to ``v``)."""
    return {n: v for n in _DIGIT_NAMES}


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
        if na.any():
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
                  [(list(l) if l is not None else None) for l in self.levels], self.rn, self.rn_int, self.auto,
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


def _make_escalc(t):
    """Build an Escalc instance around a Table."""
    first_yi = next((nm for nm in t.attrs.get("yi.names", []) if nm in t.names), None)
    first_vi = next((nm for nm in t.attrs.get("vi.names", []) if nm in t.names), None)
    measure = ni = None
    if first_yi is not None:
        ca = t.cattrs[t.col(first_yi)] or {}
        m = ca.get("measure")
        measure = m[0] if m is not None and len(m) else None
        ni = ca.get("ni")
    cols = {}
    for nm, c in zip(t.names, t.cols):
        cols.setdefault(nm, c)
    try:
        x = Escalc(cols, measure=measure, ni=None if ni is None else np.asarray(ni, dtype=float),
                   yi_name=first_yi or "yi", vi_name=first_vi or "vi")
    except TypeError:  # constructor changed
        x = Escalc(cols)
    x._cols = cols
    x._meta = t
    return x


def _table(x):
    """The Table of an Escalc object (built / re-synchronised when necessary)."""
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
    kinds = [_infer_kind(v) for v in d.values()]
    cols = [_norm(v, k) for v, k in zip(d.values(), kinds)]
    yi_name = getattr(x, "yi_name", "yi")
    vi_name = getattr(x, "vi_name", "vi")
    cattrs = [None] * len(names)
    if yi_name in names:
        a = {}
        ni = getattr(x, "ni", None)
        if ni is not None:
            a["ni"] = np.asarray(ni, dtype=float)
        slab = getattr(x, "slab", None)
        if slab is not None:
            a["slab"] = np.asarray(slab, dtype=object)
        measure = getattr(x, "measure", None)
        if measure is not None:
            a["measure"] = [measure]
        cattrs[names.index(yi_name)] = a or None
    attrs = {"digits": getattr(x, "digits", None) if getattr(x, "digits", None) is not None else default_digits(),
             "yi.names": [yi_name] if yi_name in names else [], "vi.names": [vi_name] if vi_name in names else []}
    attrs = {k: v for k, v in attrs.items() if v != []}
    n = len(cols[0]) if cols else 0
    t = Table(names, cols, kinds, cattrs, rn=[str(i + 1) for i in range(n)], rn_int=True, auto=True, attrs=attrs)
    x._meta = t
    _sync_cols(x, t)
    return t


# ---------------------------------------------------------------------------------------------
# construction helpers
# ---------------------------------------------------------------------------------------------

def new_escalc(columns, *, kinds=None, colattrs=None, attrs=None, row_names=None, auto=None, levels=None,
               cls=("escalc", "data.frame"), digits=_MISSING):
    """Build an Escalc object carrying the full set of R attributes.

    columns   : ordered dict name -> array-like (or list of (name, array) pairs, so names may repeat)
    kinds     : name -> 'double' | 'integer' | 'logical' | 'character' | 'factor' (default: inferred)
    colattrs  : name -> dict of column attributes, e.g. {'ni': [...], 'slab': [...], 'measure': ['RR']}
    attrs     : object attributes (``yi.names``, ``vi.names``, ``sei.names`` ..., ``digits``)
    row_names : list of row names (ints or strings); default 1..n (automatic)
    digits    : value of the ``digits`` attribute (default: all 4; ``None`` for none)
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
            lv.append(list(given) if given is not None else sorted({v for v in c if v is not None}))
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
    """Deep copy (R has copy-on-modify semantics; the mutating functions here work in place)."""
    return _make_escalc(_table(x).copy())


def escalc_info(x):
    """Introspection used by tests: names, kinds, column attributes, row names and object attributes."""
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
    """R: ``x[i, j, drop]`` ("[.escalc").  ``list_style=True`` is R's ``x[j]`` (columns, no drop)."""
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
        if rows is None:
            return AttrArray(t.cols[k].copy(), _copy.deepcopy(t.cattrs[k]), t.kinds[k])
        return AttrArray(_take(t.cols[k], t.kinds[k], rows), None, t.kinds[k])
    if drop and rows is not None and len(rows) == 1 and len(cols) > 1:
        raise NotImplementedError("drop=TRUE with a single row returns a list in R (not ported).")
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
    """R: ``x$name <- value`` ("$<-.escalc"); ``value=None`` removes the variable.  Works in place."""
    t = _table(x)
    if value is None:
        while name in t.names:
            k = t.names.index(name)
            for lst in (t.names, t.cols, t.kinds, t.cattrs, t.levels):
                del lst[k]
            break
    else:
        kind = _infer_kind(value)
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
            t.levels[t.names.index(name)] = sorted({s for s in v if s is not None})
    for an in _VAR_ATTRS:
        if t.attrs.get(an) is not None:
            kept = [v for v in t.attrs[an] if v in t.names]
            if kept:
                t.attrs[an] = kept
            else:
                del t.attrs[an]
    _sync_cols(x, t)
    first_yi = next((nm for nm in t.attrs.get("yi.names", []) if nm in t.names), None)
    if first_yi is not None:
        ca = t.cattrs[t.col(first_yi)] or {}
        x.measure = ca["measure"][0] if ca.get("measure") else None
        x.ni = ca.get("ni")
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


def cbind_escalc(*args, **named):
    """R: cbind(...) with dispatch on the first argument (cbind.escalc / cbind.data.frame).

    Positional arguments are Escalc objects or dicts of columns; keyword arguments are either
    1-d vectors/scalars (a new variable, recycled) or tables (columns get the prefix ``name.``).
    """
    items = [(None, a) for a in args] + list(named.items())
    first_is_escalc = isinstance(items[0][1], Escalc)
    parts = []  # (names, cols, kinds, cattrs, levels, table-or-None, is_escalc)
    nrows = []
    for nm, a in items:
        if isinstance(a, (Escalc, dict)):
            t, is_e = _as_table(a)
            names = list(t.names)
            if nm is not None and len(names) > 1:
                names = [nm + "." + s for s in names]
            parts.append((names, list(t.cols), list(t.kinds), [_copy.deepcopy(c) for c in t.cattrs],
                          list(t.levels), t, is_e))
            nrows.append(t.n)
        else:
            v = np.asarray(a)
            if v.ndim == 0:
                v = v.reshape(1)
            kind = _infer_kind(a)
            parts.append(([nm], [_norm(v, kind)], [kind], [_copy.deepcopy(getattr(a, "attrs", None)) or None],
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


def rbind_escalc(*args, deparse_level=1):
    """R: rbind.escalc() (rbind.data.frame plus the 'ni' / 'slab' bookkeeping of the yi variables)."""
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
            new_levels.append(lv)
        else:
            new_levels.append(None)
    # row names (R: positions for automatic-looking names, own names otherwise)
    labels, all_seq, nrow = [], True, 0
    for t in tabs:
        if t.isseq():
            labels += [str(nrow + i + 1) for i in range(t.n)]
        else:
            labels += list(t.rn)
            all_seq = False
        nrow += t.n
    if all_seq:
        rn, rn_int, auto = [str(i + 1) for i in range(nrow)], True, True
    else:
        rn, rn_int, auto = _make_unique(labels, sep=""), False, False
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
    """R: summary.escalc().  ``transf`` is a callable applied elementwise (extra keyword arguments are
    passed on, as ``...`` is in R's mapply); the result is a new Escalc object."""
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
                      UserWarning)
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
                          "Variable names adjusted to: var.names = c('%s','%s')." % tuple(var_names), UserWarning)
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
        if cur and tot + 1 + w > width:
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


def format_escalc(x, digits=None, row_names=True, right=True, max=None, width=80):
    """Text that R's print.escalc() writes (leading/trailing blank lines included).

    ``width`` is R's ``getOption("width")``; ``row_names``, ``right`` and ``max`` are the
    ``print.data.frame`` arguments passed on through ``...``.
    """
    t = _table(x)
    _chkclass(t, "x")
    dg = get_digits(t.attrs.get("digits"), digits)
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
        if j in fmt:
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
        lines += _layout([t.rn[i] for i in idx], names, cols, width, right=right, show_rn=row_names)
        if omit:
            lines.append(" [ reached 'max' / getOption(\"max.print\") -- omitted %d rows ]" % (n - n0))
    return "\n" + table_text(lines[1:]) + "\n"


builtins_max = max


def print_escalc(x, digits=None, file=None, **kwargs):
    """R: print.escalc()."""
    import sys
    (file or sys.stdout).write(format_escalc(x, digits, **kwargs))


def head_escalc(x, n=6):
    """R: head(<escalc>) -- ``x[seq_len(n), , drop=FALSE]``."""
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
    """R: .chksubset(subset, k) for a user-supplied logical / numeric vector."""
    if subset is None:
        return None
    s = np.asarray(subset, dtype=object) if not isinstance(subset, np.ndarray) else subset
    if len(s) == 0:
        raise ValueError("Argument 'subset' is of length 0.")
    if s.dtype.kind in "US" or any(isinstance(v, str) for v in s):
        raise ValueError("Argument 'subset' is not a logical or numeric vector.")
    if all(isinstance(v, (bool, np.bool_)) or v is None for v in s):
        if len(s) != k:
            raise ValueError("Length of the 'subset' argument (%d) is not of length k = %d." % (len(s), k))
        x = np.array([bool(v) if v is not None else False for v in s], dtype=bool)
    else:
        v = np.array([float(a) for a in s if a is not None and not (isinstance(a, float) and math.isnan(a))])
        v = np.round(v).astype(int)
        v = v[v != 0]
        if (v > 0).any() and (v < 0).any():
            raise ValueError("Cannot mix positive and negative values in 'subset' argument.")
        if v.size == 0 or (v > 0).all():
            if (v > k).any():
                raise ValueError("Argument 'subset' includes values larger than k = %d." % k)
            x = np.isin(np.arange(1, k + 1), v)
        else:
            if (v < -k).any():
                raise ValueError("Argument 'subset' includes values larger than k = %d." % k)
            x = ~np.isin(np.arange(1, k + 1), np.abs(v))
    if not x.any():
        raise ValueError("Stopped because k = 0 after subsetting.")
    return x


def _anynav(V):
    k = V.shape[0]
    not_na = ~np.isnan(np.diag(V))
    nd = not_na.copy()
    for i in np.where(nd)[0]:
        not_na[i] = not np.isnan(V[i, nd]).any()
    return ~not_na


def _mode_chr(vals, na_rm, levels=None):
    """R: tail(names(sort(table(x))), 1) -- ties go to the last name in level order."""
    present = [v for v in vals if v is not None]
    if levels is None:
        lv = sorted(set(present))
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
    """R: aggregate.escalc().  See the module docstring for how ``cluster``/``time``/``obs``/``V``/
    ``subset`` are interpreted; ``select`` is a list of column names or 0-based positions."""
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
            tm = np.asarray(tm, dtype=float)
            if len(tm) != k:
                raise ValueError("Length of the variable specified via 'time' (%d) does not match the length of the "
                                 "data (%d)." % (len(tm), k))
            if struct == "CS*CAR":
                if ob is None:
                    raise ValueError("Must specify an 'obs' variable for this var-cov structure.")
                ob = np.asarray(ob, dtype=float)
                if len(ob) != k:
                    raise ValueError("Length of the variable specified via 'obs' (%d) does not match the length of "
                                     "the data (%d)." % (len(ob), k))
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
                R[blk] = np.where(eq, 1.0, rho[i]) * phi[i] ** np.abs(tm[ix][:, None] - tm[ix][None, :])
        np.fill_diagonal(R, 1.0)
        S = np.sqrt(vi)
        Vm = S[:, None] * R * S[None, :]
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
                              "to different clusters." % _rchar(u), UserWarning)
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
                    warnings.warn("'V' appears to be not positive definite in cluster %s." % _rchar(u), UserWarning)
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
            out_levels.append(sorted({s for s in arr if s is not None}))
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


def _esc_str(self):
    return format_escalc(self)[:-1]


def _esc_format(self, digits=None, **kw):
    return format_escalc(self, digits, **kw)


def _esc_print(self, digits=None, file=None, **kw):
    print_escalc(self, digits, file=file, **kw)


def register_escalc_methods(cls=Escalc):
    """Attach the escalc methods to ``Escalc`` (the lead calls this once, e.g. from ``__init__``).

    Adds / replaces: ``__getitem__`` (R ``[`` and ``[[``/``$`` for a string key), ``__setitem__``
    (R ``$<-``; ``None`` removes), ``__len__`` (number of rows), ``__str__``/``__repr__`` and
    ``format``/``print`` (print.escalc), ``head``, ``summary``, ``aggregate`` and the static
    ``cbind`` / ``rbind``.  ``unregister_escalc_methods`` undoes this.
    """
    table = {
        "__getitem__": _esc_getitem, "__setitem__": _esc_setitem, "__len__": _esc_len, "__str__": _esc_str,
        "__repr__": _esc_str, "summary": summary_escalc, "aggregate": aggregate_escalc, "print": _esc_print,
        "format": _esc_format, "head": head_escalc, "cbind": staticmethod(cbind_escalc),
        "rbind": staticmethod(rbind_escalc),
    }
    for name, fn in table.items():
        if (cls, name) not in _SAVED:
            _SAVED[(cls, name)] = cls.__dict__.get(name, _MISSING)
        setattr(cls, name, fn)


def unregister_escalc_methods(cls=Escalc):
    for name in _ATTACH:
        key = (cls, name)
        if key in _SAVED:
            old = _SAVED.pop(key)
            if old is _MISSING:
                delattr(cls, name)
            else:
                setattr(cls, name, old)
