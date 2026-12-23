# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of to.long(), to.table(), to.wide(), rcalc(), blsplit() and bldiag()
# from the R package 'metafor' 5.3-4 (to.long.r, to.table.r, to.wide.r, rcalc.r,
# blsplit.r, bldiag.r and the internal helpers they call; pinned commit 0031b3e).
# The computations, argument names, defaults and error messages follow the R source;
# original R code Copyright (C) Wolfgang Viechtbauer.  This version is distributed under
# the same licence (GPL-2.0-or-later).  See PROVENANCE-reshape.md.
"""Reshaping helpers: to_long, to_table, to_wide, rcalc, blsplit, bldiag.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.

Data representation
-------------------
* data frames   -> :class:`RFrame` (ordered, possibly duplicated column names; numpy columns
  or :class:`Factor`; character NA is ``None``, numeric NA is ``nan``).  Input ``data`` may be
  an RFrame, a dict of columns, an ``Escalc`` object or a 2-D array (with ``RArray`` colnames).
* arrays/matrices -> :class:`RArray` (numpy subclass carrying ``dimnames`` and ``cls``); plain
  2-D ndarrays are accepted wherever R takes a matrix.
* sparse matrices -> :class:`RSparse` (scipy.sparse CSC plus dimnames and an R class name).
* R lists -> ``dict`` (named) or ``list`` (unnamed).
* NSE arguments (``ai``, ``slab``, ...) accept a column name (str, looked up in ``data``) or
  an array; ``subset`` and numeric ``append``/``grpvars`` positions are 1-based as in R.
* R's ``getOption("na.action")`` is :data:`OPTIONS` ``["na.action"]``.
"""

import copy
import datetime
import math
import re
import unicodedata
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import sparse as _sp

OPTIONS = {"na.action": "na.omit"}

_VALID_NA_ACTIONS = ("na.omit", "na.exclude", "na.fail", "na.pass")


# ---------------------------------------------------------------------------
# small R-semantics helpers
# ---------------------------------------------------------------------------

def _isna(v):
    if v is None:
        return True
    if isinstance(v, (float, np.floating)):
        return bool(np.isnan(v))
    return False


def _is_number(v):
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))


def _num2str(v):
    """R's as.character() for a double (15 significant digits)."""
    if isinstance(v, (bool, np.bool_)):
        return "TRUE" if v else "FALSE"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    v = float(v)
    if math.isnan(v):
        return "NA"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    # R: 15 significant digits, then fixed notation unless scientific is shorter (1e+05, but 123456 and 0.001)
    mant, ex = ("%.14e" % abs(v)).split("e")
    ex = int(ex)
    digs = mant.replace(".", "").rstrip("0") or "0"
    nsig = len(digs)
    if v == 0:
        return "0"
    neg = 1 if v < 0 else 0
    w_sci = neg + (nsig + 1 if nsig > 1 else 1) + (4 if abs(ex) < 100 else 5)
    rgt = max(0, nsig - ex - 1)
    w_fix = neg + (ex + 1 if ex >= 0 else 1) + (rgt + 1 if rgt > 0 else 0)
    if w_fix <= w_sci:
        return "%.*f" % (rgt, v)
    return "%s%se%s%02d" % ("-" if neg else "", digs[0] + ("." + digs[1:] if nsig > 1 else ""), "-" if ex < 0 else "+", abs(ex))


def _as_str(v):
    if v is None:
        return None
    if isinstance(v, str):
        return v
    if _isna(v):
        return None
    return _num2str(v)


_PUNCT = " _-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$"


# secondary (accent) weights as in ICU/en: acute < grave < breve < circumflex < caron < ring < diaeresis < double acute
# < tilde < dot above < cedilla < ogonek < macron < dot below
_ACCENT = {"\u0301": 1, "\u0300": 2, "\u0306": 3, "\u0302": 4, "\u030c": 5, "\u030a": 6, "\u0308": 7, "\u030b": 8,
           "\u0303": 9, "\u0307": 10, "\u0327": 11, "\u0328": 12, "\u0304": 13, "\u0323": 14}
# letters without a canonical decomposition: (primary letters, secondary weight, extra tertiary weight)
_SPECIAL = {"\u00e6": ("ae", 0, 2), "\u00f8": ("o", 20, 0), "\u00df": ("ss", 0, 2), "\u0111": ("d", 20, 0),
            "\u00f0": ("d", 21, 0), "\u0127": ("h", 20, 0), "\u0142": ("l", 20, 0), "\u0153": ("oe", 0, 2),
            "\u0167": ("t", 20, 0), "\u017f": ("s", 0, 2),
            "\u0131": ("i\uffff", 0, 0), "\u0138": ("q\uffff", 0, 0), "\u014b": ("n\uffff", 0, 0)}


def _ckey(s):
    """Approximation of the collation order R's sort() uses for strings (ICU-like: punctuation
    < digits < letters; then accents; then case-insensitive first, lower case before upper case on ties).
    Combining marks (also in decomposed input) are secondary weights of the preceding letter."""
    prim, sec, ter = [], [], []
    for ch in unicodedata.normalize("NFKD", s):
        if unicodedata.combining(ch):
            if sec:
                sec[-1] = sec[-1] + (_ACCENT.get(ch, 30),)
            continue
        if ch in _PUNCT:
            prim.append((0, _PUNCT.index(ch)))
            sec.append(())
            ter.append(0)
            continue
        dg = unicodedata.digit(ch, None)
        if dg is not None:
            prim.append((1, str(dg)))
            sec.append(())
            ter.append(0)
            continue
        low = ch.lower()
        up = 0 if ch == low else 1
        sp = _SPECIAL.get(low)
        if sp is not None:
            letters, sw, tx = sp
            for i, l in enumerate(letters):
                prim.append((2, l))
                sec.append((sw,) if sw and i == 0 else ())
                ter.append(up + (tx if i == 0 else 0))
        else:
            prim.append((2, low))
            sec.append(())
            ter.append(up)
    return (prim, sec, ter)


def _lsorted(vals):
    """sorted(vals): character values in R's locale order, anything else in natural order."""
    vals = list(vals)
    if vals and all(isinstance(v, str) for v in vals):
        return sorted(vals, key=_ckey)
    try:
        return sorted(vals)
    except TypeError:
        return sorted(vals, key=str)


_TIMES = (datetime.date, datetime.timedelta, np.datetime64, np.timedelta64)


def _sort_unique(values):
    """R: sort(unique(x)) for a list of python scalars (NA dropped); numeric or character."""
    vals = []
    seen = set()
    for v in values:
        if _isna(v):
            continue
        k = v if isinstance(v, (str,) + _TIMES) else float(v) if not isinstance(v, (bool, np.bool_)) else bool(v)
        if k in seen:
            continue
        seen.add(k)
        vals.append(v)
    if all(isinstance(v, str) for v in vals):
        return sorted(vals, key=_ckey)
    if all(isinstance(v, _TIMES) for v in vals):      # dates and times: in time order
        return sorted(vals)
    return sorted(vals, key=lambda z: float(z))


def _nan_prep(values):
    """R: only NA is missing; a float NaN in numeric input is the value "NaN" (level "NaN", sorted last).
    -> (values with NaN replaced, flags of the NaN that stay numeric NaN).
    Among strings, a NaN in a plain list is R's coercion to the string "NaN"; in an array or pandas column it is
    the missing-value marker, so NA."""
    raw = list(values)
    isnan = [isinstance(v, (float, np.floating)) and v != v for v in raw]
    if not any(isnan):
        return raw, isnan
    others = [v for v, n in zip(raw, isnan) if not n and not _isna(v) and type(v).__name__ != "NaTType"]
    if all(isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_)) for v in others):
        return [None if n else v for v, n in zip(raw, isnan)], isnan
    fill = "NaN" if isinstance(values, (list, tuple)) else None
    return [fill if n else v for v, n in zip(raw, isnan)], [False] * len(raw)


def _chkdup(levels):
    """R: factor() stops on duplicated levels."""
    for i, l in enumerate(levels):
        if l in levels[:i]:
            raise ValueError("factor level [%d] is duplicated" % (i + 1))


def _kind(arr):
    arr = np.asarray(arr)
    return arr.dtype.kind


def _msg(msg):
    return ValueError(msg)


# ---------------------------------------------------------------------------
# containers
# ---------------------------------------------------------------------------

class Factor:
    """R factor: string labels (None = NA) and an ordered list of levels."""

    def __init__(self, values, levels=None, ordered=False):
        raw, isnan = _nan_prep(values)
        if levels is None:
            lv = [_as_str(v) for v in _sort_unique(raw)]
            if any(isnan):
                lv = lv + ["NaN"]
        else:
            lv = [_as_str(v) for v in levels]
            _chkdup(lv)
        vals = ["NaN" if n else _as_str(v) for v, n in zip(raw, isnan)]
        lvset = set(lv)
        self.levels = lv
        self.values = np.array([v if v in lvset else None for v in vals], dtype=object)
        self.ordered = bool(ordered)

    @property
    def codes(self):
        idx = {l: i for i, l in enumerate(self.levels)}
        return np.array([idx[v] if v is not None else -1 for v in self.values], dtype=int)

    def as_character(self):
        return self.values.copy()

    def take(self, idx):
        f = Factor.__new__(Factor)
        f.levels = list(self.levels)
        f.values = self.values[np.asarray(idx, dtype=int)]
        f.ordered = self.ordered
        return f

    def __len__(self):
        return len(self.values)

    def __getitem__(self, i):
        return self.take(i) if not isinstance(i, (int, np.integer)) else self.values[i]

    def __repr__(self):
        return "Factor(%r, levels=%r)" % (list(self.values), self.levels)


class RArray(np.ndarray):
    """numpy array carrying R's dimnames (list of lists/None, one per dimension) and class.

    As in R: an operation that keeps the shape (``x * 2``, ``np.exp(x)``, ``x > 0``, a copy) keeps the dimnames and
    class; ``x.T`` / ``np.transpose`` / ``swapaxes`` permute the dimnames (R: ``t()``, ``aperm()``); indexing keeps
    the names of the selected rows / columns per axis (an integer drops its axis, R's drop); a logical mask of the
    array's shape gives a plain 1-d array of the selected values in column-major order (R: ``x[x > 2]``)."""
    dimnames = None
    cls = None

    def __array_finalize__(self, obj):
        # dimnames / cls only when the shape is unchanged (elementwise results, copies, views of the whole array);
        # transpose / swapaxes reset them below; indexing sets them in __getitem__
        if obj is not None and getattr(obj, "shape", None) == self.shape:
            self.dimnames = getattr(obj, "dimnames", None)
            self.cls = getattr(obj, "cls", None)

    def transpose(self, *axes):
        out = np.ndarray.transpose(self, *axes)
        if isinstance(out, RArray):
            ax = axes[0] if len(axes) == 1 and (axes[0] is None or not np.isscalar(axes[0])) else axes
            ax = list(range(self.ndim))[::-1] if ax is None or len(ax) == 0 else [int(a) % self.ndim for a in ax]
            out.dimnames = None if self.dimnames is None else [self.dimnames[a] for a in ax]
        return out

    @property
    def T(self):
        return self.transpose()

    def swapaxes(self, axis1, axis2):
        ax = list(range(self.ndim))
        a1, a2 = int(axis1) % self.ndim, int(axis2) % self.ndim
        ax[a1], ax[a2] = ax[a2], ax[a1]
        return self.transpose(ax)

    def __getitem__(self, key):
        dn = self.dimnames
        k = key.view(np.ndarray) if isinstance(key, RArray) else key
        if isinstance(k, np.ndarray) and k.dtype == bool and k.shape == self.shape and self.ndim > 1:
            # R: x[mask] runs through the array in column-major order and drops all attributes
            return np.asarray(self).ravel(order="F")[k.ravel(order="F")]
        out = np.ndarray.__getitem__(self, k)
        if not isinstance(out, RArray):
            return out
        out.cls = None
        out.dimnames = None if dn is None else _index_dimnames(dn, k, self.shape, out.ndim)
        return out

    @property
    def rownames(self):
        return None if self.dimnames is None else self.dimnames[0]

    @property
    def colnames(self):
        return None if self.dimnames is None or len(self.dimnames) < 2 else self.dimnames[1]

    def format(self):
        """What R's print() of this matrix / array writes (one ', , k' block per trailing slice)."""
        from ._rformat import array_lines
        if self.ndim == 2 and self.shape[0] == 0:
            if self.shape[1] == 0:
                return "<0 x 0 matrix>"
            # R pads the header of a zero-row matrix to the width of "[0,]" (4), then one space per column
            cn = self.colnames or ["[,%d]" % (j + 1) for j in range(self.shape[1])]
            return " " * 4 + "".join(" " + str(c) for c in cn)
        return "\n".join(array_lines(np.asarray(self), self.dimnames))


RMatrix = RArray


def _index_dimnames(dn, key, shape, out_ndim):
    """The dimnames of x[key] (R's x[i, j, ...]): per axis, an integer drops the axis, a slice / integer list /
    logical vector selects names.  Several advanced indices at once (numpy's pointwise indexing, no R analogue) or an
    index array of more than one dimension: no dimnames."""
    key = key if isinstance(key, tuple) else (key,)
    nidx = sum(1 for k in key if k is not None and k is not Ellipsis)
    if any(k is Ellipsis for k in key):
        i = next(j for j, k in enumerate(key) if k is Ellipsis)
        key = key[:i] + (slice(None),) * (len(shape) - nidx) + key[i + 1:]
    key = key + (slice(None),) * (len(shape) - sum(1 for k in key if k is not None))

    def advanced(k):
        return isinstance(k, (list, np.ndarray)) and not np.isscalar(k)
    if sum(1 for k in key if advanced(k)) > 1:
        return None
    out, ax = [], 0
    for k in key:
        if k is None:                               # np.newaxis: a new axis without names
            out.append(None)
            continue
        names = dn[ax] if ax < len(dn) else None
        n = shape[ax]
        ax += 1
        if isinstance(k, (int, np.integer)):
            continue
        if isinstance(k, slice):
            out.append(None if names is None else list(names)[k])
            continue
        a = np.asarray(k)
        if a.ndim != 1:
            return None
        if a.dtype == bool:
            a = np.flatnonzero(a)
        out.append(None if names is None else [list(names)[int(i)] for i in np.arange(n)[a]])
    if len(out) != out_ndim or all(d is None for d in out):
        return None
    return out


def _wrap(arr, dimnames=None, cls=None):
    out = np.asarray(arr).view(RArray)
    if dimnames is not None and all(d is None for d in dimnames):
        dimnames = None
    out.dimnames = None if dimnames is None else [None if d is None else list(d) for d in dimnames]
    out.cls = cls
    return out


def _dimnames_of(x):
    return getattr(x, "dimnames", None)


def _cls_of(x):
    return getattr(x, "cls", None)


class RSparse:
    """Sparse matrix (scipy CSC) with dimnames and an R-style class name (e.g. 'dgCMatrix')."""

    def __init__(self, m, dimnames=None, cls="dgCMatrix"):
        self.m = _sp.csc_matrix(m)
        self.dimnames = dimnames
        self.cls = cls

    @property
    def shape(self):
        return self.m.shape

    def toarray(self):
        return _wrap(self.m.toarray(), self.dimnames, None)

    def subset(self, rows, cols):
        rows = np.asarray(rows, dtype=int)
        cols = np.asarray(cols, dtype=int)
        dn = None
        if self.dimnames is not None:
            dn = [None if self.dimnames[0] is None else [self.dimnames[0][i] for i in rows],
                  None if self.dimnames[1] is None else [self.dimnames[1][i] for i in cols]]
        return RSparse(self.m[rows, :][:, cols], dn, self.cls)


class RFrame:
    """Minimal R data.frame: ordered columns (names may repeat), row names, numpy/Factor columns."""

    r_class = ("data.frame",)

    def __init__(self, names, columns, row_names=None, attrs=None, col_attrs=None):
        self._names = [str(n) for n in names]
        self._cols = list(columns)
        n = self._len(self._cols[0]) if self._cols else 0
        self.row_names = list(row_names) if row_names is not None else [str(i + 1) for i in range(n)]
        self.attrs = dict(attrs or {})  # R: attributes(df) beyond names / row.names / class
        self.col_attrs = dict(col_attrs or {})  # R: attributes(df$col), keyed by column name

    @staticmethod
    def _len(c):
        return len(c)

    @property
    def names(self):
        return list(self._names)

    @property
    def columns(self):
        return list(self._names)

    def keys(self):
        return list(self._names)

    @property
    def nrow(self):
        return len(self.row_names)

    @property
    def ncol(self):
        return len(self._cols)

    def __len__(self):
        return self.ncol

    def __contains__(self, key):
        return key in self._names

    def __getitem__(self, key):
        if isinstance(key, (int, np.integer)) and not isinstance(key, bool):
            return self._cols[int(key)]
        # as for an escalc object: a slice, row positions or a logical vector take rows, names take columns
        if isinstance(key, slice):
            return self.take(np.arange(self.nrow)[key])
        if isinstance(key, (list, np.ndarray)):
            k = np.asarray(key)
            if k.dtype.kind in "US":
                return self.select([self._names.index(n) for n in key])
            if k.dtype == bool:
                if len(k) != self.nrow:
                    raise IndexError("The logical index must have one value per row.")
                return self.take(np.flatnonzero(k))
            return self.take(np.arange(self.nrow)[k.astype(int)])
        return self._cols[self._names.index(key)]

    def get_col(self, i):
        return self._cols[i]

    def to_dict(self):
        """The columns by name.  A name that occurs more than once (R keeps both columns, for example when
        to_long() adds a column ``n`` to data that already has one) gets R's make.unique() suffix (``n.1``), so
        no column is lost; ``x["n"]`` still returns the first one, as ``x$n`` does in R."""
        return dict(zip(_make_unique(self._names, "."), self._cols))

    def take(self, idx):
        idx = np.asarray(idx, dtype=int)
        # R: `[.data.frame` makes repeated row names unique (2, 2.1)
        out = RFrame(self._names, [_take(c, idx) for c in self._cols],
                     _make_unique([self.row_names[i] for i in idx], "."))
        for nm in self.attrs.get("yi.names", []):      # R: `[.escalc` takes the rows of 'ni' and 'slab' along
            if nm in self.col_attrs:
                out.col_attrs[nm] = {k: (np.asarray(v)[idx] if k in ("ni", "slab") else copy.deepcopy(v))
                                     for k, v in self.col_attrs[nm].items() if k in ("ni", "slab", "measure")}
        out.attrs = copy.deepcopy(self.attrs) if "yi.names" in self.attrs else {}
        return out

    def select(self, positions):
        positions = list(positions)
        source_names = [self._names[i] for i in positions]
        names = _make_unique(source_names, ".")
        attrs = {name: copy.deepcopy(self.col_attrs[source])
                 for name, source in zip(names, source_names) if source in self.col_attrs}
        keep = {}
        if "yi.names" in self.attrs:                   # R: `[.escalc` keeps the roles of the columns that are left
            for k, v in copy.deepcopy(self.attrs).items():
                v = [n for n in v if n in names] if k.endswith(".names") else v
                if k == "digits" or v:
                    keep[k] = v
        return RFrame(names, [self._cols[i] for i in positions], self.row_names, col_attrs=attrs, attrs=keep)

    def set_col(self, name, col):
        if name in self._names:
            self._cols[self._names.index(name)] = col
        else:
            self._names = _make_unique(self._names, ".") + [name]
            self._cols.append(col)

    def copy(self):
        # R has value semantics: a change to the copy must not reach the original
        return RFrame(self._names, [copy.deepcopy(c) for c in self._cols], self.row_names, copy.deepcopy(self.attrs),
                      copy.deepcopy(self.col_attrs))

    def head(self, n=6):
        """R head.data.frame: the first n rows (n < 0: all but the last |n|)."""
        n = min(n, self.nrow) if n >= 0 else max(self.nrow + n, 0)
        return self.take(np.arange(n))

    def format(self):
        """What R's print.data.frame() writes."""
        from ._rformat import frame_lines
        return "\n".join(frame_lines(self._names, self._cols, self.row_names))

    def __repr__(self):
        return self.format()


def _take(col, idx):
    if isinstance(col, Factor):
        return col.take(idx)
    return np.asarray(col)[np.asarray(idx, dtype=int)]


def _as_col(v):
    if isinstance(v, Factor):
        return v
    a = np.asarray(v)
    if a.ndim == 0:
        a = a.reshape(1)
    if a.dtype.kind in "US":
        return np.array([None if _isna(z) else str(z) for z in a], dtype=object)
    if a.dtype.kind == "O":
        vals = list(a)
        if any(isinstance(z, str) for z in vals):
            return np.array([None if _isna(z) else z for z in vals], dtype=object)
        if all(z is None or isinstance(z, (bool, np.bool_)) for z in vals) and any(z is not None for z in vals):
            return a  # logical with NA
        return np.array([np.nan if _isna(z) else float(z) for z in vals], dtype=float)
    return a


def _as_frame(data):
    """R: data.frame(data) for a list/matrix/Escalc/RFrame input."""
    if isinstance(data, RFrame):
        return data
    if isinstance(data, np.ndarray) and data.ndim == 2:
        cn = _colnames_of(data)
        names = cn if cn is not None else ["X%d" % (j + 1) for j in range(data.shape[1])]
        a = np.asarray(data)
        return RFrame(names, [_as_col(a[:, j]) for j in range(a.shape[1])])
    from .escalc import Escalc
    if isinstance(data, Escalc):
        from .escalc_methods import _public_cattrs, _table
        t = _table(data)
        cols = [_as_col(c) if lv is None else Factor(list(c), list(lv), type(lv).__name__ == "_OrderedLevels")
                for c, lv in zip(t.cols, t.levels)]
        return RFrame(t.names, cols, t.rn, copy.deepcopy(t.attrs), _public_cattrs(t))
    if hasattr(data, "columns") and hasattr(data, "to_dict") and hasattr(data, "iloc"):
        data = {c: data[c].to_numpy() for c in data.columns}  # pandas DataFrame
    if hasattr(data, "to_dict") and hasattr(data, "keys") and not isinstance(data, dict):
        data = data.to_dict()
    if isinstance(data, dict):
        names = [str(k) for k in data.keys()]
        cols = [_as_col(v) for v in data.values()]
        return RFrame(names, cols)
    raise ValueError("Cannot coerce 'data' to a data frame.")


def _like_input(data, frame):
    """R: rows and columns taken from an object of class escalc, and cbind() with one, give class escalc again.  ``data``
    is the user's object; ``frame`` (an RFrame) is the result, with the attributes in ``attrs`` and ``col_attrs``."""
    from .escalc import Escalc
    if not isinstance(data, Escalc) or len(set(frame.names)) != len(frame.names):
        return frame                    # (an Escalc cannot hold two columns of one name, which cbind() in R allows)
    from .escalc_methods import Table, _infer_kind, _make_escalc, _norm, _table_cattrs
    from .formula_utils import _OrderedLevels
    cols, kinds, levels, seen = [], [], [], set()
    cattrs = []
    for nm, c in zip(frame.names, frame._cols):
        fac = isinstance(c, Factor)
        kind = "factor" if fac else _infer_kind(c)
        cols.append(_norm(np.array(c.values, dtype=object) if fac else c, kind))
        kinds.append(kind)
        levels.append(None if not fac else (_OrderedLevels if c.ordered else list)(c.levels))
        cattrs.append(None if nm in seen else _table_cattrs(frame.col_attrs.get(nm, {})))
        seen.add(nm)
    rn = [str(r) for r in frame.row_names]
    auto = rn == [str(i + 1) for i in range(len(rn))]
    return _make_escalc(Table(frame.names, cols, kinds, cattrs, levels, rn, all(r.isdigit() for r in rn), auto, frame.attrs))


def _colnames_of(x):
    dn = _dimnames_of(x)
    return None if dn is None or len(dn) < 2 else dn[1]


def _col_values(col):
    """Python list of scalars (None for NA) of a column."""
    if isinstance(col, Factor):
        return list(col.values)
    out = []
    for v in np.asarray(col):
        out.append(None if _isna(v) else v)
    return out


def _as_character(col):
    """R: as.character() of a column -> list of str/None."""
    if isinstance(col, Factor):
        return list(col.values)
    return [_as_str(v) for v in _col_values(col)]


def _make_names(names, unique=True):
    out = []
    reserved = {"if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE",
                "NULL", "Inf", "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_", "in"}
    for n in names:
        s = re.sub(r"[^\w.]", ".", str(n), flags=re.UNICODE)
        if s == "" or not (s[0].isalpha() or s[0] == ".") or (s[0] == "." and len(s) > 1 and s[1].isdigit()):
            s = "X" + s
        if s in reserved:
            s = s + "."
        out.append(s)
    if unique:
        out = _make_unique(out, ".")
    return out


def _make_unique(names, sep="."):
    names = list(names)
    seen = set(names)
    counts = {}
    used = set()
    out = []
    for n in names:
        if n not in used:
            used.add(n)
            out.append(n)
        else:
            cnt = counts.get(n, 0)
            while True:
                cnt += 1
                cand = "%s%s%d" % (n, sep, cnt)
                if cand not in seen and cand not in used:
                    break
            counts[n] = cnt
            used.add(cand)
            out.append(cand)
    return out


def _make_unique_slab(x):
    """R: .make.unique()"""
    x = [_as_str(v) for v in x]
    x2 = list(x)
    for u in dict.fromkeys(x):
        pos = [i for i, v in enumerate(x) if v == u]
        if len(pos) == 1:
            continue
        for j, i in enumerate(pos):
            x2[i] = "%s.%d" % (u, j + 1)
    return x2


def _cbind_frames(a, b, check_names=False):
    names = a.names + b.names
    cols = list(a._cols) + list(b._cols)
    if check_names:
        names = _make_names(names, unique=True)
        return RFrame(names, cols, a.row_names, None, a.col_attrs)       # R: data.frame() keeps no class escalc
    # R: cbind.escalc() keeps the roles of the columns, but not the digits
    return RFrame(names, cols, a.row_names, {k: v for k, v in a.attrs.items() if k != "digits"}, a.col_attrs)


# ---------------------------------------------------------------------------
# argument helpers (R: .getx, .chksubset, replmiss, .equal.length, ...)
# ---------------------------------------------------------------------------

def _getx(val, data, name, checknumeric=True):
    """Return a float64 array (NA -> nan) or None. Strings name a column of ``data``."""
    if val is None:
        return None
    if isinstance(val, str):
        if data is None:
            raise ValueError("Cannot find the object/variable ('%s') specified for the '%s' argument." % (val, name))
        if val not in data:
            raise ValueError("Cannot find the object/variable ('%s') specified for the '%s' argument." % (val, name))
        val = data[val]
    if isinstance(val, Factor):
        arr = np.asarray(val.values, dtype=object)
    else:
        arr = np.atleast_1d(np.asarray(val))
    if arr.size == 0:
        return np.zeros(0)
    if checknumeric:
        first = arr.flat[0]
        if not _isna(first):
            if arr.dtype.kind in "US" or isinstance(first, str) or arr.dtype.kind == "b" or isinstance(first, (bool, np.bool_)):
                raise ValueError("The object/variable specified for the '%s' argument is not numeric." % name)
    if arr.dtype.kind == "O":
        return np.array([np.nan if _isna(z) else float(z) for z in arr], dtype=float)
    return arr.astype(float)


def _equal_length(*arrs):
    ks = [len(a) for a in arrs if a is not None and len(a) > 0]
    return len(set(ks)) <= 1


def _all_specified(*arrs):
    return all(a is not None and len(a) > 0 for a in arrs)


def _replmiss(x, y):
    if y is None or len(y) == 0:
        return x
    if x is None or len(x) == 0:
        x = np.full(len(y), np.nan)
    else:
        x = x.copy()
    if len(y) == 1 and len(x) > 1:
        y = np.repeat(y, len(x))
    if len(x) != len(y):
        raise ValueError("Length of 'x' and 'y' are not the same.")
    m = np.isnan(x)
    x[m] = y[m]
    return x


def _any(x):
    return bool(np.any(np.asarray(x, dtype=bool)))


def _chksubset(x, k, stoponk0=True):
    """R: .chksubset(); the shared helper in _rhelp (1-based numbers, negative drops, boolean masks)."""
    from ._rhelp import chksubset
    return chksubset(x, k, "subset", stoponk0=stoponk0)


def _sub(x, mask):
    if x is None or mask is None:
        return x
    return x[mask]


# ---------------------------------------------------------------------------
# to.long / to.table : shared preprocessing (identical in both R functions)
# ---------------------------------------------------------------------------

_M2X2 = ("RR OR RD AS PETO PHI YUQ YUY RTET PBIT OR2D OR2DN OR2DL MPRD MPRR MPOR MPORC MPPETO MPORM").split()
_MIR2 = ("IRR", "IRD", "IRSD")
_MCONT = ("MD SMD SMDH ROM RPB RBIS D2OR D2ORN D2ORL").split()
_MCOR = ("COR", "UCOR", "ZCOR")
_MPROP = ("PR PLN PLO PRZ PAS PFT").split()
_MIR1 = ("IR", "IRLN", "IRS", "IRFT")
_MMN = ("MN", "SMN", "MNLN")
_MCHG = ("MC", "SMCC", "SMCR", "SMCRH", "ROMC", "CVRC")
_MALPHA = ("ARAW", "AHW", "ABT")
_MEASURES = set(_M2X2 + list(_MIR2) + _MCONT + list(_MCOR) + _MPROP + list(_MIR1) + list(_MMN) + list(_MCHG)
                + list(_MALPHA) + ["VR", "CVR", "PCOR", "ZPCOR", "SPCOR", "R2", "ZR2", "R2F", "ZR2F",
                                   "SDLN", "CVLN", "VRC"])
_NOT_AVAILABLE = {"VR", "CVR", "PCOR", "ZPCOR", "SPCOR", "ICC", "ZICC", "R2", "ZR2", "R2F", "ZR2F", "SDLN", "CVLN",
                  "VRC", "POMPMD", "POMPMN", "POMPMC"}

_CANNOT = "Cannot compute outcomes. Check that all of the required information is specified\n  via the appropriate arguments (i.e., %s)."
_SAMELEN = "Supplied data vectors are not all of the same length."


def _add_cells(vs, names, to, add):
    """The 'to'/'add' handling shared by all families; vs is modified in place."""
    cells = [vs[n] for n in names]
    if to == "all":
        for n in names:
            vs[n] = vs[n] + add
    elif to in ("only0", "if0all"):
        id0 = np.zeros(len(cells[0]), dtype=bool)
        for c in cells:
            id0 |= (c == 0)
        if to == "only0":
            for n in names:
                v = vs[n].copy()
                v[id0] = v[id0] + add
                vs[n] = v
        elif id0.any():
            for n in names:
                vs[n] = vs[n] + add


def _prepare(measure, a, data, subset, to, add, drop00):
    """Return (family, vars-dict, k_before_subset) following R's per-family block."""
    g = lambda n: _getx(a.get(n), data, n)  # noqa: E731
    vs = {}
    if measure in _M2X2:
        fam = "2x2"
        ai, bi, ci, di, n1i, n2i = (g(n) for n in ("ai", "bi", "ci", "di", "n1i", "n2i"))
        if not _equal_length(ai, bi, ci, di, n1i, n2i):
            raise ValueError(_SAMELEN)
        if _all_specified(ai, bi, n1i) and _any(n1i != ai + bi):
            raise ValueError("One or more 'n1i' values are not equal to 'ai + bi'.")
        if _all_specified(ci, di, n2i) and _any(n2i != ci + di):
            raise ValueError("One or more 'n2i' values are not equal to 'ci + di'.")
        bi = _replmiss(bi, None if (n1i is None or ai is None) else n1i - ai)
        di = _replmiss(di, None if (n2i is None or ci is None) else n2i - ci)
        if not _all_specified(ai, bi, ci, di):
            raise ValueError(_CANNOT % "ai, bi, ci, di or ai, n1i, ci, n2i")
        k = len(ai)
        mask = _chksubset(subset, k)
        ai, bi, ci, di = (_sub(v, mask) for v in (ai, bi, ci, di))
        n1i = ai + bi
        n2i = ci + di
        if _any(np.concatenate([ai > n1i, ci > n2i])):
            raise ValueError("One or more event counts are larger than the corresponding group sizes.")
        if _any(np.concatenate([ai, bi, ci, di]) < 0):
            raise ValueError("One or more counts are negative.")
        if _any(np.concatenate([n1i < 0, n2i < 0])):
            raise ValueError("One or more group sizes are negative.")
        vs = dict(ai=ai.copy(), bi=bi.copy(), ci=ci.copy(), di=di.copy())
        if drop00:
            id00 = ((vs["ai"] == 0) & (vs["ci"] == 0)) | ((vs["bi"] == 0) & (vs["di"] == 0))
            for n in vs:
                vs[n][id00] = np.nan
        _add_cells(vs, ("ai", "ci", "bi", "di"), to, add)
    elif measure in _MIR2:
        fam = "ir2"
        x1i, x2i, t1i, t2i = (g(n) for n in ("x1i", "x2i", "t1i", "t2i"))
        if not _all_specified(x1i, x2i, t1i, t2i):
            raise ValueError(_CANNOT % "x1i, x2i, t1i, t2i")
        if not _equal_length(x1i, x2i, t1i, t2i):
            raise ValueError(_SAMELEN)
        k = len(x1i)
        mask = _chksubset(subset, k)
        x1i, x2i, t1i, t2i = (_sub(v, mask) for v in (x1i, x2i, t1i, t2i))
        if _any(np.concatenate([x1i, x2i]) < 0):
            raise ValueError("One or more counts are negative.")
        if _any(np.concatenate([t1i, t2i]) <= 0):
            raise ValueError("One or more person-times are <= 0.")
        vs = dict(x1i=x1i.copy(), x2i=x2i.copy(), t1i=t1i, t2i=t2i)
        if drop00:
            id00 = (vs["x1i"] == 0) & (vs["x2i"] == 0)
            vs["x1i"][id00] = np.nan
            vs["x2i"][id00] = np.nan
        _add_cells(vs, ("x1i", "x2i"), to, add)
    elif measure in _MCONT:
        fam = "cont"
        names = ("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i")
        m1i, m2i, sd1i, sd2i, n1i, n2i = (g(n) for n in names)
        if not _all_specified(m1i, m2i, sd1i, sd2i, n1i, n2i):
            raise ValueError(_CANNOT % "m1i, m2i, sd1i, sd2i, n1i, n2i")
        if not _equal_length(m1i, m2i, sd1i, sd2i, n1i, n2i):
            raise ValueError(_SAMELEN)
        k = len(n1i)
        mask = _chksubset(subset, k)
        m1i, m2i, sd1i, sd2i, n1i, n2i = (_sub(v, mask) for v in (m1i, m2i, sd1i, sd2i, n1i, n2i))
        if _any(np.concatenate([sd1i, sd2i]) < 0):
            raise ValueError("One or more standard deviations are negative.")
        if _any(np.concatenate([n1i, n2i]) <= 0):
            raise ValueError("One or more group sizes are <= 0.")
        vs = dict(m1i=m1i, m2i=m2i, sd1i=sd1i, sd2i=sd2i, n1i=n1i, n2i=n2i)
    elif measure in _MCOR:
        fam = "cor"
        ri, ni, ti = g("ri"), g("ni"), g("ti")
        if not _equal_length(ri, ni, ti):
            raise ValueError(_SAMELEN)
        y = None
        if ti is not None and ni is not None and len(ti) and len(ni):
            with np.errstate(all="ignore"):
                y = ti / np.sqrt(ni - 2 + ti ** 2)
        ri = _replmiss(ri, y)
        if not _all_specified(ri, ni):
            raise ValueError(_CANNOT % "ri, ni")
        k = len(ri)
        mask = _chksubset(subset, k)
        ri, ni = _sub(ri, mask), _sub(ni, mask)
        if _any(np.abs(ri) > 1):
            raise ValueError("One or more correlations are > 1 or < -1.")
        if _any(ni <= 0):
            raise ValueError("One or more sample sizes are <= 0.")
        vs = dict(ri=ri, ni=ni)
    elif measure in _MPROP:
        fam = "prop"
        xi, mi, ni = g("xi"), g("mi"), g("ni")
        if not _equal_length(xi, mi, ni):
            raise ValueError(_SAMELEN)
        if _all_specified(xi, mi, ni) and _any(ni != xi + mi):
            raise ValueError("One or more 'ni' values are not equal to 'xi + mi'.")
        mi = _replmiss(mi, None if (ni is None or xi is None) else ni - xi)
        if not _all_specified(xi, mi):
            raise ValueError(_CANNOT % "xi, mi or xi, ni")
        k = len(xi)
        mask = _chksubset(subset, k)
        xi, mi = _sub(xi, mask), _sub(mi, mask)
        ni = xi + mi
        if _any(xi > ni):
            raise ValueError("One or more event counts are larger than the corresponding group sizes.")
        if _any(np.concatenate([xi, mi]) < 0):
            raise ValueError("One or more counts are negative.")
        if _any(ni <= 0):
            raise ValueError("One or more group sizes are <= 0.")
        vs = dict(xi=xi.copy(), mi=mi.copy())
        _add_cells(vs, ("xi", "mi"), to, add)
    elif measure in _MIR1:
        fam = "ir1"
        xi, ti = g("xi"), g("ti")
        if not _all_specified(xi, ti):
            raise ValueError(_CANNOT % "xi, ti")
        if not _equal_length(xi, ti):
            raise ValueError(_SAMELEN)
        k = len(xi)
        mask = _chksubset(subset, k)
        xi, ti = _sub(xi, mask), _sub(ti, mask)
        if _any(xi < 0):
            raise ValueError("One or more counts are negative.")
        if _any(ti <= 0):
            raise ValueError("One or more person-times are <= 0.")
        vs = dict(xi=xi.copy(), ti=ti)
        _add_cells(vs, ("xi",), to, add)
    elif measure in _MMN:
        fam = "mn"
        mi, sdi, ni = g("mi"), g("sdi"), g("ni")
        if not _all_specified(mi, sdi, ni):
            raise ValueError(_CANNOT % "mi, sdi, ni")
        if not _equal_length(mi, sdi, ni):
            raise ValueError(_SAMELEN)
        k = len(ni)
        mask = _chksubset(subset, k)
        mi, sdi, ni = _sub(mi, mask), _sub(sdi, mask), _sub(ni, mask)
        if _any(sdi < 0):
            raise ValueError("One or more standard deviations are negative.")
        if _any(ni <= 0):
            raise ValueError("One or more sample sizes are <= 0.")
        if measure in ("MNLN", "CVLN") and _any(mi < 0):
            raise ValueError("One or more means are negative.")
        vs = dict(mi=mi, sdi=sdi, ni=ni)
    elif measure in _MCHG:
        fam = "chgr" if measure == "SMCR" else "chg"
        m1i, m2i, sd1i, sd2i, ri, ni = (g(n) for n in ("m1i", "m2i", "sd1i", "sd2i", "ri", "ni"))
        k = len(m1i) if m1i is not None else 0
        if fam == "chg":
            if not _all_specified(m1i, m2i, sd1i, sd2i, ni, ri):
                raise ValueError(_CANNOT % "m1i, m2i, sd1i, sd2i, ni, ri")
            if not _equal_length(m1i, m2i, sd1i, sd2i, ni, ri):
                raise ValueError(_SAMELEN)
        else:
            if not _all_specified(m1i, m2i, sd1i, ni, ri):
                raise ValueError(_CANNOT % "m1i, m2i, sd1i, ni, ri")
            if not _equal_length(m1i, m2i, sd1i, ni, ri):
                raise ValueError(_SAMELEN)
        mask = _chksubset(subset, k)
        m1i, m2i, sd1i, sd2i, ni, ri = (_sub(v, mask) for v in (m1i, m2i, sd1i, sd2i, ni, ri))
        if fam == "chg":
            if _any(np.concatenate([sd1i, sd2i]) < 0):
                raise ValueError("One or more standard deviations are negative.")
        elif _any(sd1i < 0):
            raise ValueError("One or more standard deviations are negative.")
        if _any(np.abs(ri) > 1):
            raise ValueError("One or more correlations are > 1 or < -1.")
        if _any(ni <= 0):
            raise ValueError("One or more sample sizes are <= 0.")
        vs = dict(m1i=m1i, m2i=m2i, sd1i=sd1i)
        if fam == "chg":
            vs["sd2i"] = sd2i
        vs["ni"] = ni
        vs["ri"] = ri
    else:
        fam = "alpha"
        ai, mi, ni = g("ai"), g("mi"), g("ni")
        if not _all_specified(ai, mi, ni):
            raise ValueError(_CANNOT % "ai, mi, ni")
        if not _equal_length(ai, mi, ni):
            raise ValueError(_SAMELEN)
        k = len(ai)
        mask = _chksubset(subset, k)
        ai, mi, ni = _sub(ai, mask), _sub(mi, mask), _sub(ni, mask)
        if _any(ai > 1):
            raise ValueError("One or more alpha values are > 1.")
        if _any(mi < 2):
            raise ValueError("One or more mi values are < 2.")
        if _any(ni <= 0):
            raise ValueError("One or more sample sizes are <= 0.")
        vs = dict(ai=ai, mi=mi, ni=ni)
    return fam, vs, k, mask


_NA_FIELDS = {
    "2x2": ("ai", "bi", "ci", "di"),
    "ir2": ("x1i", "x2i", "t1i", "t2i"),
    "cont": ("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i"),
    "cor": ("ri", "ni"),
    "prop": ("xi", "mi"),
    "ir1": ("xi", "ti"),
    "mn": ("mi", "sdi", "ni"),
    "chg": ("m1i", "m2i", "sd1i", "sd2i", "ni", "ri"),
    "chgr": ("m1i", "m2i", "sd1i", "ni", "ri"),
    "alpha": ("ai", "mi", "ni"),
}


def _setup(measure, a, data, slab, subset, add, to, drop00, extra_slab_data):
    """Everything R does before the family-specific output block (shared by to.long/to.table).

    Returns (fam, vs, slab, data, k, na_msgs)."""
    if measure is None:
        raise ValueError("Must specify an effect size or outcome measure via the 'measure' argument.")
    if not isinstance(measure, str):
        raise ValueError("The 'measure' argument must be a character string.")
    if measure not in _MEASURES:
        raise ValueError("Unknown 'measure' specified.")
    if measure in _NOT_AVAILABLE:
        raise ValueError("Function not available for this outcome measure.")
    na_act = OPTIONS.get("na.action", "na.omit")
    if na_act not in _VALID_NA_ACTIONS:
        raise ValueError("Unknown 'na.action' specified under options().")
    if not isinstance(to, str) or to not in ("all", "only0", "if0all", "none"):
        raise ValueError("Unknown 'to' argument specified.")
    return na_act


def _slab_and_na(fam, vs, k, mask, slab, data, has_data, na_act, data_subset):
    """slab / subset / duplicate handling and NA handling (R: second half of the preamble)."""
    if slab is None:
        slab = np.arange(1, k + 1)
        slab_list = list(slab)
    else:
        if isinstance(slab, str):
            if data is None or slab not in data:
                raise ValueError("Cannot find the object/variable ('%s') specified for the 'slab' argument." % slab)
            slab = data[slab]
        if isinstance(slab, Factor):
            slab_list = _as_character(slab)
        else:
            slab_list = _col_values(np.atleast_1d(np.asarray(slab)))
        if any(v is None for v in slab_list):
            raise ValueError("NAs in study labels.")
        if len(slab_list) != k:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the dataset (%d)."
                             % (len(slab_list), k))
        if isinstance(slab, Factor):
            slab_list = [str(v) for v in slab_list]
    if mask is not None:
        slab_list = [v for v, m in zip(slab_list, mask) if m]
        if has_data and data_subset:
            data = data.take(np.nonzero(mask)[0])
    if len(set(slab_list)) != len(slab_list):
        slab_list = _make_unique_slab(slab_list)

    fields = _NA_FIELDS[fam]
    has_na = np.zeros(len(vs[fields[0]]), dtype=bool)
    for f in fields:
        has_na |= np.isnan(vs[f])
    if has_na.any():
        not_na = ~has_na
        if na_act == "na.omit":
            for f in vs:
                vs[f] = vs[f][not_na]
            slab_list = [v for v, m in zip(slab_list, not_na) if m]
            if has_data and data_subset:
                data = data.take(np.nonzero(not_na)[0])
            n = int(has_na.sum())
            warnings.warn("%d %s with NAs omitted." % (n, "tables" if n > 1 else "table"), MetaforWarning)
        if na_act == "na.fail":
            raise ValueError("Missing values in tables.")
    k = len(vs[fields[0]])
    if k < 1:
        raise ValueError("Processing terminated since k = 0.")
    return vs, slab_list, data, k


def _interleave(*cols):
    """R: c(rbind(a, b, ...))"""
    return np.stack([np.asarray(c, dtype=float) for c in cols], axis=1).ravel()


def _slab_vec(slab_list):
    """The raw slab as stored in the study column before factor(): numeric stays numeric."""
    if all(isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool) for v in slab_list):
        return list(slab_list)
    return [str(v) for v in slab_list]


def _factor_from(values_list):
    return Factor(values_list)


def to_long(measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None,
            t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None, sd2i=None, xi=None, mi=None, ri=None,
            ti=None, sdi=None, ni=None, data=None, slab=None, subset=None, add=0.5, to="none",
            drop00=False, vlong=False, append=True, var_names=None):
    """Convert summary data from vector format to long format.

    Takes summary data held in vectors (one element per study), as used by
    ``escalc``, and builds the corresponding long-format data set (R:
    ``to.long()``).

    For 2x2 table data (``ai``, ``bi``, ``ci``, ``di``, or ``ai``, ``ci``,
    ``n1i``, ``n2i``), the long format has two rows per study: a factor
    ``study``, a group indicator ``group`` (coded 1 and 2) and the counts
    ``out1`` and ``out2`` of the two outcomes. With ``vlong=True`` there
    are four rows per study: ``study``, ``group``, an outcome indicator
    ``outcome`` (1 and 2) and the frequency ``freq``.

    Parameters
    ----------
    measure : str
        Effect size measure matching the supplied summary data (for example
        ``"OR"``, ``"RR"`` or ``"RD"`` for 2x2 tables). Which specific measure
        is chosen does not matter, as long as it corresponds to the type of
        summary data given. See ``escalc`` for the data types.
    ai, bi, ci, di : array_like or str, optional
        Cell frequencies of 2x2 tables (upper left, upper right, lower left,
        lower right).
    n1i, n2i : array_like or str, optional
        Group sizes or row totals (first and second group/row).
    x1i, x2i : array_like or str, optional
        Numbers of events in the first and second group.
    t1i, t2i : array_like or str, optional
        Total person-times in the first and second group.
    m1i, m2i : array_like or str, optional
        Means in the first and second group (or at the first and second time
        point).
    sd1i, sd2i : array_like or str, optional
        Standard deviations in the first and second group (or time point).
    xi : array_like or str, optional
        Frequencies of the event of interest.
    mi : array_like or str, optional
        Frequencies of the complement of the event of interest, or group
        means.
    ri : array_like or str, optional
        Raw correlation coefficients.
    ti : array_like or str, optional
        Total person-times.
    sdi : array_like or str, optional
        Standard deviations.
    ni : array_like or str, optional
        Sample or group sizes.
    data : data frame, dict or None, optional
        Data containing the variables named in the arguments above.
    slab : array_like or str, optional
        Study labels.
    subset : array_like, optional
        Logical vector or 1-based positions selecting the studies to keep.
    add, to, drop00 :
        As in ``escalc`` (continuity correction amount, when to apply it, and
        whether to drop studies with two zero cells). Defaults 0.5, "none",
        False.
    vlong : bool, default False
        Whether to use a very long format (only for 2x2 or 1x2 table data).
    append : bool, int, str or array_like, default True
        If True and ``data`` is given, the long-format data are appended to
        ``data`` (rows repeated as needed). A vector of 1-based column
        positions or (partial) column names selects which variables of
        ``data`` to append. False appends nothing.
    var_names : sequence of str, optional
        Variable names for the long-format data (the length depends on the
        data type). If None, defaults are used.

    Returns
    -------
    RFrame
        A data frame with ``k``, ``2 * k`` or ``4 * k`` rows (``k`` studies)
        and a number of columns that depends on the data type. Use
        ``.to_dict()`` to get the columns.

    See Also
    --------
    to_table : Convert summary data to an array of tables.
    to_wide : Convert arm-level data from long to wide format.
    escalc : Compute effect sizes from the same inputs.

    References
    ----------
    Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
    package. *Journal of Statistical Software*, 36(3), 1-48.

    Examples
    --------
    >>> import metafor as mf
    >>> out = mf.to_long(measure="OR", ai=[10, 12], bi=[90, 88],
    ...                  ci=[20, 25], di=[80, 75])
    >>> out.nrow
    4
    >>> list(out.to_dict())
    ['study', 'group', 'out1', 'out2']
    >>> out["out1"].tolist()
    [10.0, 20.0, 12.0, 25.0]

    The very long format:

    >>> out = mf.to_long(measure="OR", ai=[10, 12], bi=[90, 88],
    ...                  ci=[20, 25], di=[80, 75], vlong=True)
    >>> out.nrow
    8
    >>> out["freq"].tolist()
    [10.0, 90.0, 20.0, 80.0, 12.0, 88.0, 25.0, 75.0]
    """
    na_act = _setup(measure, None, None, None, None, add, to, drop00, False)
    data_in = data
    has_data = data is not None
    if has_data:
        data = _as_frame(data)
    doappend = False
    appendvars = None
    if has_data and isinstance(append, (bool, np.bool_)) and append:
        doappend = True
        appendvars = list(range(data.ncol))
    elif has_data and not isinstance(append, (bool, np.bool_)) and append is not None:
        arr = np.atleast_1d(np.asarray(append))
        if arr.dtype.kind in "US" or (arr.dtype.kind == "O" and any(isinstance(z, str) for z in arr)):
            doappend = True
            uniq = list(dict.fromkeys(str(z) for z in arr))
            pos = [_pmatch(u, data.names) for u in uniq]
            appendvars = [p for p in pos if p is not None]
        elif arr.dtype.kind in "fiu" or arr.dtype.kind == "O":
            doappend = True
            vals = [float(z) for z in arr if not _isna(z)]
            vals = list(dict.fromkeys(int(v) for v in np.round(vals)))
            vals = [v for v in vals if 1 <= v <= data.ncol]
            appendvars = [v - 1 for v in vals]

    a = dict(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i, m1i=m1i,
             m2i=m2i, sd1i=sd1i, sd2i=sd2i, xi=xi, mi=mi, ri=ri, ti=ti, sdi=sdi, ni=ni)
    fam, vs, k, mask = _prepare(measure, a, data, subset, to, add, drop00)
    # slab and subset arguments are evaluated before the family block in R (errors on them come later)
    vs, slab_list, data, k = _slab_and_na(fam, vs, k, mask, slab, data, has_data, na_act, True)

    def check_vn(n):
        if var_names is not None and len(var_names) != n:
            raise ValueError("Variable names not of length %d." % n)

    def names_or(default, n):
        if var_names is None:
            return list(default)
        check_vn(n)
        return [str(v) for v in var_names]

    sl = _slab_vec(slab_list)

    def rep_each(vals, each):
        return [v for v in vals for _ in range(each)]

    def study_col(each):
        return Factor(rep_each(sl, each))

    def grp_col(pattern, k_):
        return Factor(list(pattern) * k_, levels=[2, 1])

    def finish(dat, repeat, mode):
        """append the original data; mode 'cbind' (check.names=FALSE) or 'frame' (data.frame())."""
        if doappend:
            if repeat == 1:
                idx = np.arange(k)
            else:
                idx = np.repeat(np.arange(k), repeat)
            sub = data.take(idx).select(appendvars)
            dat = _cbind_frames(sub, dat, check_names=(mode == "frame"))
        dat.row_names = [str(i + 1) for i in range(dat.nrow)]
        return _like_input(data_in if doappend and mode != "frame" else None, dat)

    if fam == "2x2":
        ai_, bi_, ci_, di_ = vs["ai"], vs["bi"], vs["ci"], vs["di"]
        if measure in ("MPRD", "MPRR", "MPOR"):
            if vlong:
                nm = names_or(("study", "time", "outcome", "freq"), 4)
                cols = [study_col(4), grp_col((1, 1, 2, 2), k), grp_col((1, 2, 1, 2), k),
                        _interleave(ai_ + bi_, ci_ + di_, ai_ + ci_, bi_ + di_)]
                return finish(RFrame(nm, cols), 4, "frame")
            nm = names_or(("study", "time", "out1", "out2"), 4)
            cols = [study_col(2), grp_col((1, 2), k), _interleave(ai_ + bi_, ai_ + ci_),
                    _interleave(ci_ + di_, bi_ + di_)]
            return finish(RFrame(nm, cols), 2, "cbind")
        if measure in ("MPORC", "MPPETO"):
            if vlong:
                nm = names_or(("study", "out.time1", "out.time2", "freq"), 4)
                cols = [study_col(4), grp_col((1, 1, 2, 2), k), grp_col((1, 2, 1, 2), k),
                        _interleave(ai_, bi_, ci_, di_)]
                return finish(RFrame(nm, cols), 4, "cbind")
            nm = names_or(("study", "out.time1", "out1.time2", "out2.time2"), 4)
            cols = [study_col(2), grp_col((1, 2), k), _interleave(ai_, ci_), _interleave(bi_, di_)]
            return finish(RFrame(nm, cols), 2, "cbind")
        if vlong:
            nm = names_or(("study", "group", "outcome", "freq"), 4)
            cols = [study_col(4), grp_col((1, 1, 2, 2), k), grp_col((1, 2, 1, 2), k),
                    _interleave(ai_, bi_, ci_, di_)]
            return finish(RFrame(nm, cols), 4, "cbind")
        nm = names_or(("study", "group", "out1", "out2"), 4)
        cols = [study_col(2), grp_col((1, 2), k), _interleave(ai_, ci_), _interleave(bi_, di_)]
        return finish(RFrame(nm, cols), 2, "cbind")
    if fam == "ir2":
        nm = names_or(("study", "group", "events", "ptime"), 4)
        cols = [study_col(2), grp_col((1, 2), k), _interleave(vs["x1i"], vs["x2i"]), _interleave(vs["t1i"], vs["t2i"])]
        return finish(RFrame(nm, cols), 2, "cbind")
    if fam == "cont":
        nm = names_or(("study", "group", "mean", "sd", "n"), 5)
        cols = [study_col(2), grp_col((1, 2), k), _interleave(vs["m1i"], vs["m2i"]),
                _interleave(vs["sd1i"], vs["sd2i"]), _interleave(vs["n1i"], vs["n2i"])]
        return finish(RFrame(nm, cols), 2, "cbind")
    if fam == "cor":
        nm = names_or(("study", "r", "n"), 3)
        return finish(RFrame(nm, [Factor(sl), vs["ri"], vs["ni"]]), 1, "cbind")
    if fam == "prop":
        if vlong:
            nm = names_or(("study", "outcome", "freq"), 3)
            cols = [study_col(2), grp_col((1, 2), k), _interleave(vs["xi"], vs["mi"])]
            return finish(RFrame(nm, cols), 2, "cbind")
        nm = names_or(("study", "out1", "out2"), 3)
        return finish(RFrame(nm, [Factor(sl), vs["xi"], vs["mi"]]), 1, "cbind")
    if fam == "ir1":
        nm = names_or(("study", "events", "ptime"), 3)
        return finish(RFrame(nm, [Factor(sl), vs["xi"], vs["ti"]]), 1, "cbind")
    if fam == "mn":
        nm = names_or(("study", "mean", "sd", "n"), 4)
        return finish(RFrame(nm, [Factor(sl), vs["mi"], vs["sdi"], vs["ni"]]), 1, "cbind")
    if fam == "chg":
        nm = names_or(("study", "mean1", "mean2", "sd1", "sd2", "n", "r"), 7)
        cols = [Factor(sl), vs["m1i"], vs["m2i"], vs["sd1i"], vs["sd2i"], vs["ni"], vs["ri"]]
        return finish(RFrame(nm, cols), 1, "cbind")
    if fam == "chgr":
        nm = names_or(("study", "mean1", "mean2", "sd1", "n", "r"), 6)
        cols = [Factor(sl), vs["m1i"], vs["m2i"], vs["sd1i"], vs["ni"], vs["ri"]]
        return finish(RFrame(nm, cols), 1, "cbind")
    nm = names_or(("study", "alpha", "m", "n"), 4)
    return finish(RFrame(nm, [Factor(sl), vs["ai"], vs["mi"], vs["ni"]]), 1, "frame")


def _pmatch(x, table):
    """R: pmatch(x, table) for one string; None for NA (exact match preferred; unique partial)."""
    if x in table:
        return table.index(x)
    part = [i for i, t in enumerate(table) if t.startswith(x)]
    return part[0] if len(part) == 1 else None


def _charmatch(x, table):
    """R: charmatch(x, table) for one string. Returns an index, 'zero' (ambiguous) or None (NA)."""
    exact = [i for i, t in enumerate(table) if t == x]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        return "zero"
    part = [i for i, t in enumerate(table) if t.startswith(x)]
    if len(part) == 1:
        return part[0]
    if len(part) > 1:
        return "zero"
    return None


def to_table(measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None,
             t1i=None, t2i=None, m1i=None, m2i=None, sd1i=None, sd2i=None, xi=None, mi=None, ri=None,
             ti=None, sdi=None, ni=None, data=None, slab=None, subset=None, add=0.5, to="none",
             drop00=False, rows=None, cols=None, **kwargs):
    """Convert summary data from vector format to table format.

    Takes summary data held in vectors (one element per study), as used by
    ``escalc``, and builds an array of ``k`` tables, one per study (R:
    ``to.table()``). For 2x2 table data the result has shape ``(2, 2, k)``.

    Parameters
    ----------
    measure : str
        Effect size measure matching the supplied summary data (for example
        ``"OR"``, ``"RR"`` or ``"RD"`` for 2x2 tables). Which specific measure
        is chosen does not matter, as long as it corresponds to the type of
        summary data given. See ``escalc`` for the data types.
    ai, bi, ci, di : array_like or str, optional
        Cell frequencies of 2x2 tables (upper left, upper right, lower left,
        lower right).
    n1i, n2i : array_like or str, optional
        Group sizes or row totals (first and second group/row).
    x1i, x2i : array_like or str, optional
        Numbers of events in the first and second group.
    t1i, t2i : array_like or str, optional
        Total person-times in the first and second group.
    m1i, m2i : array_like or str, optional
        Means in the first and second group (or at the first and second time
        point).
    sd1i, sd2i : array_like or str, optional
        Standard deviations in the first and second group (or time point).
    xi : array_like or str, optional
        Frequencies of the event of interest.
    mi : array_like or str, optional
        Frequencies of the complement of the event of interest, or group
        means.
    ri : array_like or str, optional
        Raw correlation coefficients.
    ti : array_like or str, optional
        Total person-times.
    sdi : array_like or str, optional
        Standard deviations.
    ni : array_like or str, optional
        Sample or group sizes.
    data : data frame, dict or None, optional
        Data containing the variables named in the arguments above.
    slab : array_like or str, optional
        Study labels.
    subset : array_like, optional
        Logical vector or 1-based positions selecting the studies to keep.
    add, to, drop00 :
        As in ``escalc`` (continuity correction amount, when to apply it, and
        whether to drop studies with two zero cells). Defaults 0.5, "none",
        False.
    rows : sequence of str, optional
        Row (group) names for the tables.
    cols : sequence of str, optional
        Column (outcome) names for the tables.
    **kwargs
        Not used. Unsupported arguments (for example ``append``, ``vlong``,
        ``var_names``) raise an "unused argument" ``TypeError``.

    Returns
    -------
    RArray
        An array of shape ``(nrow, ncol, k)`` (1 or 2 rows, and a number of
        columns that depends on the data type) with dimension names (rows,
        columns, study labels) in the ``dimnames`` attribute.

    See Also
    --------
    to_long : Convert summary data to long format.
    escalc : Compute effect sizes from the same inputs.

    References
    ----------
    Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor
    package. *Journal of Statistical Software*, 36(3), 1-48.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> tab = mf.to_table(measure="OR", ai=[10, 12], bi=[90, 88],
    ...                   ci=[20, 25], di=[80, 75], slab=["s1", "s2"])
    >>> tab.shape
    (2, 2, 2)
    >>> np.asarray(tab)[:, :, 0].tolist()
    [[10.0, 90.0], [20.0, 80.0]]
    >>> [str(s) for s in tab.dimnames[2]]
    ['s1', 's2']

    With row and column names:

    >>> tab = mf.to_table(measure="OR", ai=[10, 12], bi=[90, 88],
    ...                   ci=[20, 25], di=[80, 75],
    ...                   rows=["trt", "ctl"], cols=["yes", "no"])
    >>> tab.dimnames[:2]
    [['trt', 'ctl'], ['yes', 'no']]
    """
    if kwargs:
        def rv(v):
            return "TRUE" if v is True else "FALSE" if v is False else repr(v)
        raise TypeError("unused argument%s (%s)" % ("s" if len(kwargs) > 1 else "",
                                                    ", ".join("%s = %s" % (str(k).replace("_", "."), rv(v))
                                                              for k, v in kwargs.items())))
    na_act = _setup(measure, None, None, None, None, add, to, drop00, False)
    has_data = data is not None
    if has_data:
        data = _as_frame(data)
    a = dict(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i, m1i=m1i,
             m2i=m2i, sd1i=sd1i, sd2i=sd2i, xi=xi, mi=mi, ri=ri, ti=ti, sdi=sdi, ni=ni)
    fam, vs, k, mask = _prepare(measure, a, data, subset, to, add, drop00)
    vs, slab_list, data, k = _slab_and_na(fam, vs, k, mask, slab, data, has_data, na_act, False)

    def rc(default_rows, default_cols):
        r = list(default_rows) if rows is None else [str(v) for v in np.atleast_1d(np.asarray(rows, dtype=object))]
        if rows is not None and len(r) != len(default_rows):
            raise ValueError("Group names not of length %d." % len(default_rows))
        c = list(default_cols) if cols is None else [str(v) for v in np.atleast_1d(np.asarray(cols, dtype=object))]
        if cols is not None and len(c) != len(default_cols):
            raise ValueError("Outcome names not of length %d." % len(default_cols))
        return r, c

    sl = [_as_str(v) for v in slab_list]

    def build(r, c, tables):
        arr = np.full((len(r), len(c), k), np.nan)
        for i, t in enumerate(tables):
            arr[:, :, i] = t
        return _wrap(arr, [r, c, sl], None)

    if fam == "2x2":
        ai_, bi_, ci_, di_ = vs["ai"], vs["bi"], vs["ci"], vs["di"]
        if measure in ("MPRD", "MPRR", "MPOR"):
            r, c = rc(("Time1", "Time2"), ("Out1", "Out2"))
            tabs = [np.array([[ai_[i] + bi_[i], ci_[i] + di_[i]], [ai_[i] + ci_[i], bi_[i] + di_[i]]]) for i in range(k)]
        elif measure in ("MPORC", "MPPETO"):
            r, c = rc(("Time1.Out1", "Time1.Out2"), ("Time2.Out1", "Time2.Out2"))
            tabs = [np.array([[ai_[i], bi_[i]], [ci_[i], di_[i]]]) for i in range(k)]
        else:
            r, c = rc(("Grp1", "Grp2"), ("Out1", "Out2"))
            tabs = [np.array([[ai_[i], bi_[i]], [ci_[i], di_[i]]]) for i in range(k)]
        return build(r, c, tabs)
    if fam == "ir2":
        r, c = rc(("Grp1", "Grp2"), ("Events", "Person-Time"))
        return build(r, c, [np.array([[vs["x1i"][i], vs["t1i"][i]], [vs["x2i"][i], vs["t2i"][i]]]) for i in range(k)])
    if fam == "cont":
        r, c = rc(("Grp1", "Grp2"), ("Mean", "SD", "n"))
        return build(r, c, [np.array([[vs["m1i"][i], vs["sd1i"][i], vs["n1i"][i]],
                                      [vs["m2i"][i], vs["sd2i"][i], vs["n2i"][i]]]) for i in range(k)])
    one = ("Grp",)
    if fam == "cor":
        r, c = rc(one, ("r", "n"))
        return build(r, c, [np.array([[vs["ri"][i], vs["ni"][i]]]) for i in range(k)])
    if fam == "prop":
        r, c = rc(one, ("Out1", "Out2"))
        return build(r, c, [np.array([[vs["xi"][i], vs["mi"][i]]]) for i in range(k)])
    if fam == "ir1":
        r, c = rc(one, ("Events", "Person-Time"))
        return build(r, c, [np.array([[vs["xi"][i], vs["ti"][i]]]) for i in range(k)])
    if fam == "mn":
        r, c = rc(one, ("Mean", "SD", "n"))
        return build(r, c, [np.array([[vs["mi"][i], vs["sdi"][i], vs["ni"][i]]]) for i in range(k)])
    if fam == "chg":
        r, c = rc(one, ("Mean1", "Mean2", "SD1", "SD2", "n", "r"))
        return build(r, c, [np.array([[vs["m1i"][i], vs["m2i"][i], vs["sd1i"][i], vs["sd2i"][i], vs["ni"][i],
                                       vs["ri"][i]]]) for i in range(k)])
    if fam == "chgr":
        r, c = rc(one, ("Mean1", "Mean2", "SD1", "n", "r"))
        return build(r, c, [np.array([[vs["m1i"][i], vs["m2i"][i], vs["sd1i"][i], vs["ni"][i], vs["ri"][i]]])
                            for i in range(k)])
    r, c = rc(one, ("alpha", "m", "n"))
    return build(r, c, [np.array([[vs["ai"][i], vs["mi"][i], vs["ni"][i]]]) for i in range(k)])


# ---------------------------------------------------------------------------
# to.wide
# ---------------------------------------------------------------------------

def _shorten(x, minlen):
    """R: .shorten(x, minlen) on a list of strings (None = NA)."""
    y = list(x)
    xs = [v for v in x if v is not None]
    ux = sorted(dict.fromkeys(xs), key=_ckey)
    n = len(ux)
    maxlen = max(len(v) for v in ux)
    l = 0
    for l in range(1, maxlen + 1):
        pref = {v: v[:l] for v in ux}
        upref = sorted(dict.fromkeys(pref.values()), key=_ckey)
        if len(upref) == n and all(pref[v] == upref[i] for i, v in enumerate(ux)):
            break
    if minlen is not None and l < minlen:
        if minlen > maxlen:
            minlen = maxlen
        l = int(minlen)
    return [None if v is None else v[:l] for v in y]


def _scalar_arg(v):
    if isinstance(v, np.ndarray) and v.size == 1:
        return v.reshape(-1)[0]
    return v


def to_wide(data=None, study=None, grp=None, ref=None, grpvars=None, postfix=(".1", ".2"), addid=True,
            addcomp=True, adddesign=True, minlen=2, var_names=("id", "comp", "design")):
    """Convert data from long format to wide format.

    Restructures arm-level (long format) data, with one row per study group
    (for example treatment arm), to a wide format in which each group of a
    study is contrasted against a reference group (R: ``to.wide()``).

    A two-group study gives one row (first group against the second, the
    reference). A study with more than two groups gives several rows, with
    the reference group repeated as often as needed. If a study does not
    contain the reference group, another group of that study is used: the
    last level (of the factor ``grp``) that occurs in the study. The names of
    the group-level variables get the strings in ``postfix`` appended for the
    first and second group.

    Parameters
    ----------
    data : data frame or dict
        Data in long format.
    study : str or int
        Name (partial matching is allowed) or 1-based position of the study
        variable.
    grp : str or int
        Name (partial matching is allowed) or 1-based position of the group
        variable.
    ref : str, optional
        Reference group (must be one of the groups in ``grp``). If None, the
        most frequently occurring group is used.
    grpvars : sequence of str or int
        Names or 1-based positions of the group-level variables. The other
        variables are treated as study-level variables.
    postfix : sequence of str, default (".1", ".2")
        Two strings appended to the names of the group-level variables for
        the first and second group.
    addid : bool, default True
        Whether to add a row id variable.
    addcomp : bool, default True
        Whether to add a comparison id variable (which two groups are
        compared).
    adddesign : bool, default True
        Whether to add a design id variable (which groups the study
        included).
    minlen : int, default 2
        Minimum length of the shortened group names used in the comparison
        and design variables (they may be longer to stay unique).
    var_names : sequence of str, default ("id", "comp", "design")
        Names of the id, comparison and design variables.

    Returns
    -------
    RFrame
        A data frame with rows contrasting groups against a reference group
        and columns for the study-level variables, the two sets of
        group-level variables and the requested id variables. Studies with
        a single group get missing values in the second set of columns.

    See Also
    --------
    to_long : Convert summary data to long format.

    Examples
    --------
    >>> import metafor as mf
    >>> dat = {"study": [1, 1, 2, 2, 2],
    ...        "trt": ["A", "B", "A", "B", "C"],
    ...        "n": [20, 22, 30, 31, 29],
    ...        "mean": [1.0, 1.5, 2.0, 2.2, 2.9]}
    >>> out = mf.to_wide(dat, study="study", grp="trt",
    ...                  grpvars=["n", "mean"])
    >>> out.nrow
    3
    >>> list(out.to_dict())  # doctest: +NORMALIZE_WHITESPACE
    ['study', 'trt.1', 'n.1', 'mean.1', 'trt.2', 'n.2', 'mean.2', 'id',
     'comp', 'design']
    >>> out["comp"].tolist()
    ['B-A', 'B-A', 'C-A']
    """
    if data is None:
        raise ValueError("Argument 'data' must be specified.")
    data_in, data = data, _as_frame(data)
    varnames = data.names
    nvars = len(varnames)

    vn = list(np.atleast_1d(np.asarray(var_names, dtype=object))) if not isinstance(var_names, (list, tuple)) else list(var_names)
    if len(vn) != 3:
        raise ValueError("Argument 'var.names' must of length 3.")
    if not all(isinstance(v, str) for v in vn):
        raise ValueError("Argument 'var.names' must of vector with character strings.")
    mn = _make_names(vn, unique=True)
    if any(a != b for a, b in zip(vn, mn)):
        vn = mn
        warnings.warn("Argument 'var.names' does not contain syntactically valid variable names.\n"
                      "Variable names adjusted to: var.names = c('%s','%s','%s')." % (vn[0], vn[1], vn[2]), MetaforWarning)

    def getpos(arg, label):
        if arg is None:
            raise ValueError("Argument '%s' must be specified." % label)
        arg = _scalar_arg(arg)
        if isinstance(arg, (list, tuple, np.ndarray)):
            if len(arg) != 1:
                raise ValueError("Argument '%s' must of length 1." % label)
            arg = arg[0]
        if isinstance(arg, (bool, np.bool_)) or not (isinstance(arg, str) or _is_number(arg)):
            raise ValueError("Argument '%s' must either be a character string or a scalar." % label)
        if isinstance(arg, str):
            p = _charmatch(arg, varnames)
            if p is None or p == "zero":
                raise ValueError("Could not find or uniquely identify variable specified via the '%s' argument." % label)
            return p
        p = int(np.round(float(arg)))
        if p < 1 or p > nvars:
            raise ValueError("Specified position of '%s' variable does not exist in the data frame." % label)
        return p - 1

    study_pos = getpos(study, "study")
    study_col = data[study_pos]
    if any(v is None for v in _col_values(study_col)):
        raise ValueError("Variable specified via 'study' argument should not contain missing values.")
    grp_pos = getpos(grp, "grp")
    grp_col = data[grp_pos]
    gvals = _col_values(grp_col)
    if any(v is None for v in gvals):
        raise ValueError("Variable specified via 'grp' argument should not contain missing values.")

    if isinstance(grp_col, Factor):
        lvls = list(grp_col.levels)
        lvl_str = list(lvls)
    else:
        lvls_raw = _sort_unique(gvals)
        lvls = lvls_raw
        lvl_str = [_as_str(v) for v in lvls_raw]

    gstr = [_as_str(v) for v in gvals]
    ref = _scalar_arg(ref)
    if ref is None:
        counts = [sum(1 for v in gstr if v == l) for l in lvl_str]
        best = max(counts)
        ref = lvl_str[counts.index(best)]
    if isinstance(ref, (list, tuple, np.ndarray)):
        if len(ref) != 1:
            raise ValueError("Argument 'ref' must be of length one.")
        ref = ref[0]
    ref = _as_str(ref)
    ref_pos = _charmatch(ref, lvl_str)
    if ref_pos is None or ref_pos == "zero":
        raise ValueError("Could not find or uniquely identify reference group specified via the 'ref' argument.")

    lvl_str = lvl_str[:ref_pos] + lvl_str[ref_pos + 1:] + [lvl_str[ref_pos]]
    rank = {l: i for i, l in enumerate(lvl_str)}

    if isinstance(study_col, Factor):
        skey = list(study_col.codes)
        study_groups_order = None
    else:
        svals = _col_values(study_col)
        if all(isinstance(v, str) for v in svals):
            order_u = {v: i for i, v in enumerate(sorted(set(svals), key=_ckey))}
            skey = [order_u[v] for v in svals]
        else:
            skey = [float(v) for v in svals]
    order = sorted(range(data.nrow), key=lambda i: (skey[i], rank[gstr[i]]))
    data = data.take(order)
    study_col = data[study_pos]
    grp_col = data[grp_pos]
    skey = [skey[i] for i in order]

    if grpvars is None:
        raise ValueError('argument "grpvars" is missing, with no default')
    gv = grpvars
    if isinstance(gv, (str, bool, np.bool_)) or _is_number(gv):
        gv = [gv]
    gv = list(np.asarray(gv, dtype=object).ravel()) if not isinstance(gv, (list, tuple)) else list(gv)
    if all(isinstance(v, str) for v in gv):
        pos = []
        for v in gv:
            p = _charmatch(v, varnames)
            if p is None or p == "zero":
                raise ValueError("Could not find or uniquely identify variable(s) specified via the 'grpvars' argument.")
            if p not in pos:
                pos.append(p)
        gvpos = pos
    elif all(_is_number(v) for v in gv):
        pos = []
        for v in gv:
            p = int(np.round(float(v)))
            if p not in pos:
                pos.append(p)
        if any(p < 1 for p in pos) or any(p > nvars for p in pos):
            raise ValueError("Specified positions of 'grpvars' variables do not exist in the data frame.")
        gvpos = [p - 1 for p in pos]
    else:
        raise ValueError("Argument 'grpvars' must either be a string or numeric vector.")
    gvpos = [grp_pos] + [p for p in gvpos if p != grp_pos]

    # split by study (rows are sorted by study already)
    groups = []
    start = 0
    n = data.nrow
    while start < n:
        end = start
        while end + 1 < n and skey[end + 1] == skey[start]:
            end += 1
        groups.append(list(range(start, end + 1)))
        start = end + 1

    rows_main = []
    rows_extra = []  # index of the reference row, or None (NA)
    for g in groups:
        if len(g) > 1:
            for i in g[:-1]:
                rows_main.append(i)
                rows_extra.append(g[-1])
        else:
            rows_main.append(g[0])
            rows_extra.append(None)

    if all(len(g) == 1 for g in groups):
        # R quirk: do.call(rbind, <plain lists>) yields a list-matrix, returned here flattened (see RList)
        return _wide_all_onearm(data, gvpos, rows_main, nvars, postfix, addid, addcomp, adddesign, vn)

    cols = []
    for j in range(nvars):
        cols.append(_take(data[j], rows_main))
    extra_cols = []
    for p in gvpos:
        col = data[p]
        extra_cols.append(_take_na(col, rows_extra))
    names = list(varnames)
    for p in gvpos:
        names[p] = varnames[p] + postfix[0]
    names += [varnames[p] + postfix[1] for p in gvpos]
    dat = RFrame(names, cols + extra_cols)
    if "yi.names" in data.attrs:        # the rows of an escalc object keep its attributes (R: `[.escalc`)
        dat.attrs = copy.deepcopy(data.attrs)
        for nm, a in data.take(rows_main).col_attrs.items():
            p = varnames.index(nm)
            if any(len(g) == 1 for g in groups):     # R: rbind.escalc() keeps 'ni' and 'slab' only if all parts have them
                a = {k: v for k, v in a.items() if k == "measure"}
            elif "slab" in a:
                a["slab"] = np.array(_make_unique_slab(a["slab"]), dtype=object)
            dat.col_attrs[names[p]] = a
            if p in gvpos:                           # R: rbind.data.frame() takes them from the first of the parts
                g = next(g for g in groups if len(g) > 1)
                dat.col_attrs[varnames[p] + postfix[1]] = data.take([g[-1]] * (len(g) - 1)).col_attrs[nm]

    grps = _shorten(_as_character(grp_col), minlen)
    comp, design = [], []
    for g in groups:
        x = [grps[i] for i in g]
        if len(x) > 1:
            comp += ["%s-%s" % (v, x[-1]) for v in x[:-1]]
            design += ["-".join(x)] * (len(x) - 1)
        else:
            comp.append(None)
            design.append(None)
    nrow = dat.nrow
    if addid:
        dat.set_col(vn[0], np.arange(1, nrow + 1))
    if addcomp:
        dat.set_col(vn[1], np.array(comp, dtype=object))
    if adddesign:
        dat.set_col(vn[2], np.array(design, dtype=object))
    return _like_input(data_in, dat)


class RList(list):
    """An R list: a Python list of items with an R ``names`` attribute (may hold None and duplicates)."""

    def __init__(self, items=(), names=None):
        super().__init__(items)
        self.names = None if names is None else list(names)

    def format(self, prefix=""):
        """What R's print() of this list writes ('$name' / '[[i]]' tags; nested lists get compound tags)."""
        from ._rformat import list_lines
        return "\n".join(list_lines(list(self), self.names, prefix))



def rclass(x):
    """Return the R class vector for a supported container, scalar or fitted model."""
    from ._rhelp import RDataFrame, RFactor
    from .plot_common import rclass as model_rclass
    from .rma_uni import SummaryRma
    from .tr_rma_model_object_utilities import _rclass
    from .uni_methods import LogLik, NamedVec

    if isinstance(x, RFrame):
        return list(x.r_class)
    if isinstance(x, RDataFrame):
        return list(x.cls)
    if isinstance(x, RList):
        return ["list"]
    if isinstance(x, (Factor, RFactor)):
        return ["ordered", "factor"] if getattr(x, "ordered", False) else ["factor"]
    if isinstance(x, LogLik):
        return ["logLik"]
    if isinstance(x, SummaryRma):                          # R: c("summary.rma", class(object))
        return ["summary.rma"] + rclass(x._obj)
    if isinstance(x, NamedVec):
        x = np.asarray(x)
    if isinstance(x, np.ndarray) and x.ndim > 1:
        return ["matrix", "array"] if x.ndim == 2 else ["array"]
    if isinstance(x, (np.ndarray, np.generic, bool, int, float, complex, str)):
        kind = np.asarray(x).dtype.kind
        classes = {"b": "logical", "i": "integer", "u": "integer", "f": "numeric",
                   "c": "complex", "U": "character", "S": "character"}
        if kind in classes:
            return [classes[kind]]
        if kind == "O" and np.size(x) and all(isinstance(v, str) or v is None for v in np.ravel(x)):
            # a character column of an escalc object (object dtype); only missing values: R's all-NA vector is logical
            return ["character"] if any(isinstance(v, str) for v in np.ravel(x)) else ["logical"]
        if kind == "O" and np.size(x) and all(isinstance(v, (bool, np.bool_)) or v is None for v in np.ravel(x)):
            return ["logical"]                             # R: class(c(TRUE, NA)) is "logical"
    classes = _rclass(x)
    if classes:
        classes = model_rclass(x) or classes
        if classes[0] == "robust.rma":                     # R: c("robust.rma", "rma", "rma.uni") / (..., "rma.mv")
            classes = ["robust.rma", "rma"] + [c for c in classes[1:] if c != "rma"]
        return classes
    raise TypeError(f"No R class mapping for {type(x).__name__}.")


def _wide_all_onearm(data, gpos, rows, nvars, postfix, addid, addcomp, adddesign, vn):
    """to.wide() when every study has a single arm: R returns a malformed unnamed list-matrix, flattened
    column-major into a plain list with ``nrow * (nvars + length(grpvars))`` cells followed by the
    id/comp/design columns (names from ``names(dat)[...] <- ...`` on the short vector: the rest are NA)."""
    n = len(rows)
    nc = nvars + len(gpos)
    items = []
    for c in range(nc):
        for r in range(n):
            items.append(_take(data[c], [rows[r]]) if c < nvars else np.array([None], dtype=object))
    pf = lambda i: postfix[i - 1] if i <= len(postfix) else "NA"
    nm = [None] * nc
    for j in gpos:
        nm[j] = pf(1)
    for j in range(nvars, nc):
        nm[j] = "NA" + pf(2)
    names = [nm[q] if q < nc else None for q in range(n * nc)]
    if addid:
        items.append(np.arange(1, n + 1))
        names.append(vn[0])
    if addcomp:
        items.append(np.array([None] * n, dtype=object))
        names.append(vn[1])
    if adddesign:
        items.append(np.array([None] * n, dtype=object))
        names.append(vn[2])
    return RList(items, names)


def _take_na(col, idx):
    """Rows of a column with None entries giving NA."""
    ids = np.array([0 if i is None else i for i in idx], dtype=int)
    isn = np.array([i is None for i in idx])
    if isinstance(col, Factor):
        f = col.take(ids)
        f.values = f.values.copy()
        f.values[isn] = None
        return f
    arr = np.asarray(col)[ids]
    if not isn.any():
        return arr
    if arr.dtype.kind == "O":
        arr = arr.copy()
        arr[isn] = None
        return arr
    if arr.dtype.kind in "iu":
        arr = arr.astype(float)
    elif arr.dtype.kind == "b":
        arr = arr.astype(float)
    arr = arr.copy()
    arr[isn] = np.nan
    return arr


# ---------------------------------------------------------------------------
# bldiag / blsplit
# ---------------------------------------------------------------------------

def _diag_scalar_or_vector(x):
    """R: .diag(x) = diag(x, nrow=NROW(x), ncol=NROW(x))"""
    if isinstance(x, (list, dict)):
        raise ValueError("'list' object cannot be coerced to type 'double'")
    arr = np.atleast_1d(np.asarray(x))
    if arr.dtype.kind in "US" or (arr.dtype.kind == "O" and any(isinstance(z, str) for z in arr)):
        vals = []
        bad = False
        for z in arr:
            try:
                vals.append(float(z))
            except (TypeError, ValueError):
                vals.append(np.nan)
                bad = True
        if bad:
            warnings.warn("NAs introduced by coercion", MetaforWarning)
        arr = np.array(vals)
    arr = arr.astype(float)
    if arr.ndim > 1:
        arr = arr.ravel()
    n = len(arr)
    if n == 0:
        return np.zeros((0, 0))
    return np.diag(arr)


def _to_dense(x):
    if isinstance(x, RSparse):
        return np.asarray(x.toarray())
    if _sp.issparse(x):
        return np.asarray(x.toarray())
    return x


def bldiag(*blocks, order=None, order_called=False):
    """Construct a block-diagonal matrix.

    Builds a block-diagonal matrix from individual matrices or a list of
    matrices (R: ``bldiag()``). Off-diagonal blocks are filled with zeros.
    Scalars and vectors become diagonal matrices, sparse inputs are
    converted to dense matrices, and empty (0 x n or n x 0) matrices are
    skipped.

    Parameters
    ----------
    *blocks : array_like or list of array_like
        Matrices, either as separate arguments (``bldiag(m1, m2)``) or as a
        single list (``bldiag([m1, m2])``).
    order : array_like, optional
        A variable by which the rows and columns of the (square) result are
        reordered, for example a cluster or time variable of the stacked
        blocks. The rows and columns are permuted as in R by
        ``out[s, s] <- out`` with ``s = order(order)``.
    order_called : bool, default False
        In R the ordering is applied differently when ``order`` is given as
        the expression ``order(...)``; set this to True to mimic that case.

    Returns
    -------
    ndarray
        The block-diagonal matrix.

    See Also
    --------
    blsplit : Split a block-diagonal matrix into its blocks.
    rma_mv : Model fitting function that accepts such a matrix for ``V``.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> b1 = np.array([[1.0, 0.5], [0.5, 1.0]])
    >>> b2 = np.array([[2.0]])
    >>> np.asarray(mf.bldiag(b1, b2)).tolist()
    [[1.0, 0.5, 0.0], [0.5, 1.0, 0.0], [0.0, 0.0, 2.0]]
    >>> np.asarray(mf.bldiag([b1, b2])).shape
    (3, 3)
    """
    mlist = list(blocks)
    if len(mlist) == 1 and isinstance(mlist[0], (list, tuple, dict)):
        inner = mlist[0]
        mlist = list(inner.values()) if isinstance(inner, dict) else list(inner)
    is_vcov = any(m is not None and "vcovmat" in (_cls_of(m) or ()) for m in mlist)
    out_list = []
    for x in mlist:
        x = _to_dense(x)
        if x is None:
            out_list.append(np.zeros((0, 0)))
            continue
        if isinstance(x, np.ndarray) and x.ndim == 2:
            out_list.append(x)
        else:
            out_list.append(_diag_scalar_or_vector(x))
    if len(out_list) == 0:
        return np.zeros((0, 0), dtype=bool)
    is00 = [(m.shape[0] == 0 or m.shape[1] == 0) for m in out_list]
    if all(is00):
        return np.zeros((0, 0), dtype=bool)
    keep = [i for i, z in enumerate(is00) if not z]
    mats = [out_list[i] for i in keep]
    nr = sum(m.shape[0] for m in mats)
    nc = sum(m.shape[1] for m in mats)
    out = np.zeros((nr, nc))
    r = c = 0
    for m in mats:
        mm = np.asarray(m)
        out[r:r + mm.shape[0], c:c + mm.shape[1]] = mm.astype(float)
        r += mm.shape[0]
        c += mm.shape[1]
    if order is not None:
        if out.shape[0] != out.shape[1]:
            raise ValueError("Can only use 'order' argument for square matrices.")
        ordv = np.atleast_1d(np.asarray(order))
        if len(ordv) != out.shape[0]:
            raise ValueError("Length of the 'order' argument (%d) does not correspond to the dimensions of the matrix "
                             "(%dx%d)." % (len(ordv), out.shape[0], out.shape[1]))
        if order_called:
            sv = ordv.astype(int) - 1
        else:
            sv = _r_order(ordv)
        new = out.copy()
        new[np.ix_(sv, sv)] = out
        out = new
    if is_vcov:
        return _wrap(out, None, ("vcovmat", "matrix", "array"))
    return out


def _r_order(v):
    """R: order(v) (0-based result, stable, NA last) for numbers or strings."""
    vals = list(v)
    if all(isinstance(z, str) for z in vals):
        return np.array(sorted(range(len(vals)), key=lambda i: (_ckey(vals[i]), i)), dtype=int)
    return np.array(sorted(range(len(vals)), key=lambda i: (np.isnan(float(vals[i])), float(vals[i]), i)), dtype=int)


def _symmetric(x, tol=100 * np.finfo(float).eps):
    """R: isSymmetric() for a numeric matrix (dimnames must agree, all.equal with t(x))."""
    a = np.asarray(x, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1]:
        return False
    dn = _dimnames_of(x)
    if dn is not None and len(dn) == 2 and dn[0] != dn[1]:
        return False
    t = a.T
    if (np.isnan(a) != np.isnan(t)).any():
        return False
    ok = ~np.isnan(a)
    if not ok.any():
        return True
    diff = np.abs(a[ok] - t[ok])
    xy = diff.mean()
    xn = np.abs(a[ok]).mean()
    if np.isfinite(xn) and xn > tol:
        xy = xy / xn
    return bool(xy <= tol)


def _resolve_fun(fun):
    if callable(fun):
        return fun
    if isinstance(fun, str):
        for mod in (np, np.linalg, math):
            f = getattr(mod, fun, None)
            if callable(f):
                return f
        raise ValueError("Could not find function '%s'." % fun)
    raise ValueError("Argument 'fun' must be a function or the name of a function.")


def blsplit(x, cluster=None, fun=None, args=None, sort=False):
    """Split a block-diagonal matrix into a list of sub-matrices.

    Splits a (block-diagonal) matrix into the blocks belonging to each value
    of a clustering variable (R: ``blsplit()``).

    Parameters
    ----------
    x : array_like
        A square symmetric matrix (typically block diagonal). Sparse
        matrices are accepted.
    cluster : array_like
        Clustering variable (one value per row of ``x``) used for the
        split.
    fun : callable or str, optional
        A function (or the name of a numpy function) applied to each
        sub-matrix.
    args : dict, list, tuple or None, optional
        Additional arguments for ``fun``: a dict gives named arguments, a
        list or tuple gives positional arguments.
    sort : bool, default False
        Whether to sort the result by the unique cluster values. If False,
        blocks are in order of first appearance.

    Returns
    -------
    dict
        Sub-matrices (or the results of ``fun``) keyed by the cluster
        label (as a string; the key ``None`` stands for a missing cluster
        value).

    Raises
    ------
    ValueError
        If ``cluster`` is missing, or ``x`` is not a symmetric matrix.

    See Also
    --------
    bldiag : Construct a block-diagonal matrix.
    vcalc : Construct a variance-covariance matrix of dependent estimates.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> V = mf.bldiag(np.array([[1.0, 0.5], [0.5, 1.0]]), np.array([[2.0]]))
    >>> blocks = mf.blsplit(V, cluster=[1, 1, 2])
    >>> list(blocks)
    ['1', '2']
    >>> np.asarray(blocks["1"]).tolist()
    [[1.0, 0.5], [0.5, 1.0]]
    >>> {k: v.tolist() for k, v in mf.blsplit(V, [1, 1, 2], fun=np.diag).items()}
    {'1': [1.0, 1.0], '2': [2.0]}
    """
    if cluster is None:
        raise ValueError("Must specify the 'cluster' variable.")
    is_sparse = isinstance(x, RSparse) or _sp.issparse(x)
    if is_sparse and not isinstance(x, RSparse):
        x = RSparse(x, None, "dgCMatrix")
    if not (is_sparse or (isinstance(x, np.ndarray) and x.ndim == 2)):
        raise ValueError("Argument 'x' must be a matrix.")
    dense = x.toarray() if is_sparse else x
    if not _symmetric(dense):
        raise ValueError("Argument 'x' must be a symmetric matrix.")
    k = dense.shape[0]
    if isinstance(cluster, Factor):
        cl = list(cluster.values)
        cl_levels = cluster.levels
    else:
        cl = _col_values(np.atleast_1d(np.asarray(cluster)))
        cl_levels = None
    if len(cl) != k:
        raise ValueError("Length of the variable specified via 'cluster' (%d) does not correspond to the dimensions "
                         "of the matrix (%dx%d)." % (len(cl), k, k))
    uniq = []
    for v in cl:
        key = None if v is None else (v if isinstance(v, str) else float(v))
        if key not in uniq:
            uniq.append(key)
    if sort:
        nn = [u for u in uniq if u is not None]
        if cl_levels is not None:
            nn = sorted(nn, key=lambda z: cl_levels.index(z))
        elif all(isinstance(u, str) for u in nn):
            nn = sorted(nn, key=_ckey)
        else:
            nn = sorted(nn)
        uniq = nn
    res = {}
    dn = _dimnames_of(dense)
    for u in uniq:
        if u is None:
            idx = [None] * k
        else:
            idx = []
            for v in cl:
                if v is None:
                    idx.append(None)
                else:
                    kv = v if isinstance(v, str) else float(v)
                    idx.append(kv == u)
        name = None if u is None else (u if isinstance(u, str) else _num2str(u))
        res[name] = _blsub(x, dense, dn, idx, is_sparse)
    if fun is not None:
        f = _resolve_fun(fun)
        if args is None:
            pos, kw = (), {}
        elif isinstance(args, dict):
            pos, kw = (), args
        else:
            pos, kw = tuple(args), {}
        for key in list(res):
            r = f(res[key], *pos, **kw)
            if isinstance(r, np.ndarray) and r.ndim == 0:
                r = r[()]
            res[key] = r
    return res


def _blsub(x, dense, dn, idx, is_sparse):
    """x[idx, idx, drop=FALSE] with a logical index that may contain NA (None)."""
    sel = [i for i, v in enumerate(idx) if v is None or v]
    na = [idx[i] is None for i in sel]
    if is_sparse:
        if any(na):
            raise ValueError("Cannot use NA indices with a sparse matrix.")
        return x.subset(sel, sel)
    a = np.asarray(dense, dtype=float)
    out = a[np.ix_(sel, sel)].copy()
    nav = np.array(na, dtype=bool)
    out[nav, :] = np.nan
    out[:, nav] = np.nan
    if dn is not None:
        rn = None if dn[0] is None else [None if nav[j] else dn[0][i] for j, i in enumerate(sel)]
        cn = None if dn[1] is None else [None if nav[j] else dn[1][i] for j, i in enumerate(sel)]
        return _wrap(out, [rn, cn], _cls_of(dense))
    if any(na):
        return _wrap(out, [[None] * len(sel), [None] * len(sel)], _cls_of(dense))
    return _wrap(out, None, _cls_of(dense)) if _cls_of(dense) else out


# ---------------------------------------------------------------------------
# rcalc
# ---------------------------------------------------------------------------

_RCALC_DDD = ("upper", "simplify", "rowid", "vnames", "noid")
_NFUN_CHOICES = ("min", "harmonic", "mean")


def _split_by(id_col):
    """R: split(x, id) group order: labels (as.character) and index lists."""
    if isinstance(id_col, Factor):
        labels = list(id_col.levels)
        strs = list(id_col.values)
    else:
        vals = _col_values(id_col)
        uniq = _sort_unique(vals)
        labels = [_as_str(v) for v in uniq]
        strs = [_as_str(v) for v in vals]
    return labels, [[i for i, s in enumerate(strs) if s == l] for l in labels]


def _parse_formula(x):
    if "~" not in x:
        raise ValueError("Argument 'x' must be either a formula, a matrix, or a list of matrices.")
    lhs, rhs = x.split("~", 1)
    names = [lhs.strip()]
    for part in rhs.replace("|", "+").split("+"):
        names.append(part.strip())
    return names


def _r_atanh(r):
    with np.errstate(all="ignore"):
        return np.arctanh(r)


def rcalc(x, ni=None, data=None, rtoz=False, nfun="min", sparse=False, **kwargs):
    """Calculate the variance-covariance matrix of dependent correlations.

    Builds a data set of correlation coefficients, and the matching
    variance-covariance matrix, for correlations computed from the same
    sample of subjects (R: ``rcalc()``). The result can then be analyzed
    with ``rma_mv``.

    Two cases are distinguished when computing the covariance of two
    correlations: *overlapping* (one variable in common, as in ``r12`` and
    ``r13``; the covariance depends on ``r23``) and *non-overlapping* (no
    variable in common, as in ``r12`` and ``r34``; it depends on ``r13``,
    ``r14``, ``r23`` and ``r24``). The equations are in Steiger (1980) and
    Olkin and Finn (1990). Raw correlations use ``n - 1`` in the
    denominator, consistent with the usual sampling variance of a
    correlation.

    Parameters
    ----------
    x : str, array_like or list of array_like
        A formula string of the form ``"ri ~ var1 + var2 | study"`` (the
        study part may be omitted for a single study), or a correlation
        matrix, or a list (or dict) of correlation matrices.
    ni : array_like, scalar or str
        Sample sizes on which the correlations are based. With a formula,
        the name of the sample size variable in ``data``. With a matrix, the
        (common) sample size. With a list of matrices, one value per matrix.
    data : data frame, dict or None, optional
        Data containing the variables of the formula (and the sample sizes).
    rtoz : bool, default False
        If True, use Fisher's r-to-z transformation and compute the
        variance-covariance matrix for the transformed values.
    nfun : {"min", "harmonic", "mean"} or callable, default "min"
        How the common sample size within a study is computed when the sample
        sizes differ across the correlations of the study. ``"min"`` (the
        default) is conservative; ``"harmonic"`` and ``"mean"`` give the
        harmonic and arithmetic mean.
    sparse : bool, default False
        Whether to return the variance-covariance matrix as a sparse matrix.
    **kwargs
        Further options. ``upper`` (bool, default False): for a matrix input,
        read the correlations from the upper instead of the lower triangle.
        ``simplify`` (bool, default True): for a list of matrices, combine
        the results into one data set and one block-diagonal matrix instead
        of returning a list. ``rowid``, ``vnames`` and ``noid`` are
        used internally for the formula interface. Other names are ignored
        with a warning.

    Returns
    -------
    dict
        A dict with components ``"dat"`` (data frame with study, variable
        and variable-pair identifiers, the correlations, possibly
        r-to-z transformed, and the common sample sizes) and ``"V"`` (the
        variance-covariance matrix; sparse when ``sparse=True``). For a
        matrix of size 1 x 1 or smaller both are None. With
        ``simplify=False`` and several matrices, a list of such dicts.

    Notes
    -----
    A covariance can only be computed if all correlations in its equation
    are in the data; otherwise it is missing. Matrices are computed only for
    studies with a common sample size of at least 5.

    See Also
    --------
    rma_mv : Fit multivariate/multilevel models using the result.
    escalc : Compute effect sizes from correlations.

    References
    ----------
    Fisher, R. A. (1921). On the "probable error" of a coefficient of
    correlation deduced from a small sample. *Metron*, 1, 1-32.

    Olkin, I., & Finn, J. D. (1990). Testing correlated correlations.
    *Psychological Bulletin*, 108(2), 330-333.

    Steiger, J. H. (1980). Tests for comparing elements of a correlation
    matrix. *Psychological Bulletin*, 87(2), 245-251.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> R = np.array([[1.0, 0.3, 0.4],
    ...               [0.3, 1.0, 0.5],
    ...               [0.4, 0.5, 1.0]])
    >>> out = mf.rcalc(R, ni=100)
    >>> out["dat"]["var1.var2"].tolist()
    ['x1.x2', 'x1.x3', 'x2.x3']
    >>> out["dat"]["yi"].tolist()
    [0.3, 0.4, 0.5]
    >>> np.round(np.diag(out["V"]), 4).tolist()
    [0.0084, 0.0071, 0.0057]

    With the formula interface and Fisher's r-to-z transformation:

    >>> dat = {"study": [1, 1, 1], "v1": ["a", "a", "b"],
    ...        "v2": ["b", "c", "c"], "ri": [0.3, 0.4, 0.5],
    ...        "ni": [100, 100, 100]}
    >>> out = mf.rcalc("ri ~ v1 + v2 | study", ni="ni", data=dat, rtoz=True)
    >>> np.round(out["dat"]["yi"], 4).tolist()
    [0.3095, 0.4236, 0.5493]
    >>> np.asarray(out["V"]).shape
    (3, 3)
    """
    if not (isinstance(x, (str, list, tuple, dict)) or (isinstance(x, np.ndarray) and x.ndim == 2)):
        raise ValueError("Argument 'x' must be either a formula, a matrix, or a list of matrices.")
    if isinstance(x, str) and "~" not in x:
        raise ValueError("Argument 'x' must be either a formula, a matrix, or a list of matrices.")
    if ni is None:
        raise ValueError("Argument 'ni' must be specified.")
    nfun_s = _scalar_arg(nfun)
    if isinstance(nfun_s, str):
        hits = [c for c in _NFUN_CHOICES if c == nfun_s] or [c for c in _NFUN_CHOICES if c.startswith(nfun_s)]
        if len(hits) != 1:
            raise ValueError("'arg' should be one of “min”, “harmonic”, “mean”")
        nfun = hits[0]
    ddd = dict(kwargs)
    extra = [k for k in ddd if k not in _RCALC_DDD]
    if extra:
        warnings.warn("Extra argument%s (%s) disregarded." % ("s" if len(extra) > 1 else "",
                                                              ", ".join("'%s'" % k for k in extra)), MetaforWarning)
    upper = bool(_scalar_arg(ddd.get("upper", False)))
    simplify = bool(_scalar_arg(ddd.get("simplify", True)))
    rtoz = bool(_scalar_arg(rtoz))
    sparse = bool(_scalar_arg(sparse))

    if isinstance(x, str):
        return _rcalc_formula(x, ni, data, rtoz, nfun, sparse, simplify)

    if isinstance(x, (list, tuple, dict)):
        k = len(x)
        nia = np.atleast_1d(np.asarray(ni, dtype=float)) if not isinstance(ni, np.ndarray) else np.atleast_1d(ni)
        if k != len(nia):
            raise ValueError("Argument 'ni' must be of the same length as there are elements in 'x'.")
        items = list(x.values()) if isinstance(x, dict) else list(x)
        names = [str(n) for n in x.keys()] if isinstance(x, dict) else [str(i + 1) for i in range(k)]
        res = []
        for i in range(k):
            if "upper" in ddd:
                warnings.warn("Extra argument ('upper') disregarded.", MetaforWarning)
            sub = {kk: vv for kk, vv in ddd.items() if kk != "upper"}
            res.append(rcalc(items[i], nia[i], rtoz=rtoz, sparse=sparse, upper=upper, **sub))
        if simplify:
            ki = [0 if r["dat"] is None else r["dat"].nrow for r in res]
            ids = [n for n, kk in zip(names, ki) for _ in range(kk)]
            dats = [r["dat"] for r in res if r["dat"] is not None]
            blocks = [r["V"] for r in res if r["V"] is not None]
            if dats:
                dnames = dats[0].names
                cols = [np.array(ids, dtype=object)]
                for j in range(len(dnames)):
                    cols.append(_concat_cols([d[j] for d in dats]))
                dat = RFrame(["id"] + dnames, cols)
            else:
                dat = RFrame(["id"], [np.array([], dtype=object)])
            rn = [v for r in res if r["V"] is not None for v in (_dimnames_of(r["V"])[0] if _dimnames_of(r["V"]) else [])]
            if sparse:
                bd = _sp.block_diag([np.asarray(_to_dense(b), dtype=float) for b in blocks], format="csc") if blocks else _sp.csc_matrix((0, 0))
                dense_bd = bd.toarray()
                cls = "dsCMatrix" if _symmetric(dense_bd) else "dgCMatrix"
                V = RSparse(bd, [list(rn), list(rn)], cls)
            else:
                V = bldiag(blocks)
                V = _wrap(np.asarray(V), [list(rn), list(rn)], _cls_of(V) if _cls_of(V) else None)
            rowid = ddd.get("rowid")
            if rowid is not None:
                keys = ["%s.%s.%s.%s" % (a, b, a, c) for a, b, c in zip(dat[0], dat[1], dat[2])]
                pos = {}
                for i, kk in enumerate(keys):
                    pos.setdefault(kk, i)
                ridx = np.array([pos[r] for r in rowid], dtype=int)
                dat = dat.take(ridx)
                if sparse:
                    V = V.subset(ridx, ridx)
                else:
                    a = np.asarray(V)
                    dn = _dimnames_of(V)
                    V = _wrap(a[np.ix_(ridx, ridx)], [[dn[0][i] for i in ridx], [dn[1][i] for i in ridx]], _cls_of(V))
            vnames = ddd.get("vnames")
            if vnames is not None:
                nm = dat.names
                nm[0:3] = [vnames[3], vnames[1], vnames[2]]
                nm[3] = "%s.%s" % (vnames[1], vnames[2])
                dat._names = nm
            if ddd.get("noid"):
                dat = RFrame(dat.names[1:], dat._cols[1:])
            dat.row_names = [str(i + 1) for i in range(dat.nrow)]
            return {"dat": dat, "V": V}
        return {n: r for n, r in zip(names, res)}

    # matrix
    a = np.asarray(x, dtype=float)
    if a.ndim != 2:
        raise ValueError("Argument 'x' must be a matrix.")
    if a.shape[0] != a.shape[1]:
        raise ValueError("Argument 'x' must be a square matrix.")
    dimsx = a.shape[0]
    dn = _dimnames_of(x)
    dnames = ["x%d" % (i + 1) for i in range(dimsx)]
    if dn is not None and dn[0] is not None:
        dnames = list(dn[0])
    if dn is not None and len(dn) > 1 and dn[1] is not None:
        dnames = list(dn[1])
    if dimsx <= 1:
        return {"dat": None, "V": None}
    xm = a.copy()
    il, jl = np.tril_indices(dimsx, -1)   # lower.tri, row-major
    iu, ju = np.triu_indices(dimsx, 1)    # upper.tri
    if upper:
        xm[il, jl] = xm[jl, il]
    else:
        xm[iu, ju] = xm[ju, iu]
    # column-major order of the triangle
    if upper:
        pairs = [(i, j) for j in range(dimsx) for i in range(j)]
    else:
        pairs = [(i, j) for j in range(dimsx) for i in range(j + 1, dimsx)]
    I = np.array([p[0] for p in pairs], dtype=int)
    J = np.array([p[1] for p in pairs], dtype=int)
    ri = xm[I, J]
    if _any(np.abs(ri) > 1):
        raise ValueError("One or more correlations are > 1 or < -1.")
    ni_arr = np.atleast_1d(np.asarray(ni, dtype=float)) if not isinstance(ni, str) else None
    if ni_arr is not None and len(ni_arr) == 1 and ni_arr[0] <= 0:
        raise ValueError("One or more sample sizes are <= 0.")
    if rtoz:
        ri = _r_atanh(ri)
    with np.errstate(all="ignore"):
        i_ = I[:, None]
        j_ = J[:, None]
        k_ = I[None, :]
        l_ = J[None, :]
        X = xm
        V = (0.5 * X[i_, j_] * X[k_, l_] * (X[i_, k_] ** 2 + X[i_, l_] ** 2 + X[j_, k_] ** 2 + X[j_, l_] ** 2)
             + X[i_, k_] * X[j_, l_] + X[i_, l_] * X[j_, k_]
             - (X[i_, j_] * X[i_, k_] * X[i_, l_] + X[j_, i_] * X[j_, k_] * X[j_, l_]
                + X[k_, i_] * X[k_, j_] * X[k_, l_] + X[l_, i_] * X[l_, j_] * X[l_, k_]))
        if rtoz:
            V = V / ((1 - X[i_, j_] ** 2) * (1 - X[k_, l_] ** 2))
        if ni_arr is not None and len(ni_arr) == 1 and ni_arr[0] >= 5:
            V = V / (ni_arr[0] - 3) if rtoz else V / (ni_arr[0] - 1)
        else:
            V = np.nan * V
    dmat = [tuple(sorted([dnames[i], dnames[j]], key=_ckey)) for i, j in zip(I, J)]
    v1 = np.array([d[0] for d in dmat], dtype=object)
    v2 = np.array([d[1] for d in dmat], dtype=object)
    v12 = np.array(["%s.%s" % d for d in dmat], dtype=object)
    names12 = list(v12)
    Vm = _wrap(V, [names12, names12], None if sparse else ("vcovmat", "matrix", "array"))
    nrow = len(ri)
    if ni_arr is None or len(ni_arr) == 0:
        nic = np.full(nrow, np.nan)
    elif len(ni_arr) == nrow:
        nic = ni_arr
    elif nrow % len(ni_arr) == 0:
        nic = np.tile(ni_arr, nrow // len(ni_arr))
    else:
        raise ValueError("arguments imply differing number of rows: %d, %d" % (nrow, len(ni_arr)))
    dat = RFrame(["var1", "var2", "var1.var2", "yi", "ni"], [v1, v2, v12, ri, nic])
    return {"dat": dat, "V": Vm}


def _concat_cols(cols):
    if isinstance(cols[0], Factor):     # R: the result takes the class of the first, new values become new levels
        from .formula_utils import _level_label
        cols = [c if isinstance(c, Factor) else
                Factor([None if _isna(v) else _level_label(v) for v in c],
                       list(dict.fromkeys(_level_label(v) for v in c if not _isna(v)))) for c in cols]
        levels = list(dict.fromkeys(l for c in cols for l in c.levels))
        return Factor([v for c in cols for v in c.values], levels, cols[0].ordered)
    return np.concatenate([c.values if isinstance(c, Factor) else np.asarray(c) for c in cols])


def _rcalc_formula(x, ni, data, rtoz, nfun, sparse, simplify):
    if data is None:
        raise ValueError("Must specify the 'data' argument when 'x' is a formula.")
    data = _as_frame(data)
    nrow_data = data.nrow
    ni = _getx(ni, data, "ni")
    vars_ = _parse_formula(x)
    cols = []
    for v in vars_:
        if v not in data:
            raise ValueError("object '%s' not found" % v)
        cols.append(data[v])
    noid = False
    if len(cols) == 3:
        cols.append(np.ones(nrow_data))
        noid = True
    vnames = list(vars_) + (["V4"] if noid else [])
    if len(cols) != 4:
        raise ValueError("Formula should contain 4 variables, but contains %d variables." % len(cols))
    if any(v is None for v in _col_values(cols[1])) or any(v is None for v in _col_values(cols[2])):
        raise ValueError("No missing values allowed in variable identifiers.")
    if len(ni) != nrow_data:
        raise ValueError("Argument 'ni' must be of the same length as the data frame specified via 'data'.")
    idcol = cols[3]
    if any(v is None for v in _col_values(idcol)):
        raise ValueError("No missing values allowed in study identifier.")
    id_s = _as_character(idcol)
    v1s = _as_character(cols[1])
    v2s = _as_character(cols[2])
    k1 = ["%s.%s" % (a, b) for a, b in zip(id_s, v1s)]
    k2 = ["%s.%s" % (a, b) for a, b in zip(id_s, v2s)]
    flip = [_ckey(p) > _ckey(q) for p, q in zip(k1, k2)]
    s1 = [q if f else p for p, q, f in zip(k1, k2, flip)]
    s2 = [p if f else q for p, q, f in zip(k1, k2, flip)]
    rowid = ["%s.%s" % (p, q) for p, q in zip(s1, s2)]
    labels, groups = _split_by(idcol)
    ri_all = np.asarray(cols[0], dtype=float)
    Rlist = {}
    nmi = np.full(len(groups), np.nan)
    for gi, (lab, idx) in enumerate(zip(labels, groups)):
        nis = ni[idx]
        study = lab
        if _any(nis[~np.isnan(nis)] <= 0):
            raise ValueError("One or more sample sizes are <= 0 in study %s." % study)
        if callable(nfun):
            r = np.atleast_1d(np.asarray(nfun(nis)))
            if r.size != 1:
                raise ValueError("Function specified via 'nfun' does not return a single value.")
            nmi[gi] = float(r[0])
        else:
            ok = nis[~np.isnan(nis)]
            if nfun == "min":
                if ok.size == 0:
                    warnings.warn("no non-missing arguments to min; returning Inf", MetaforWarning)
                    nmi[gi] = np.inf
                else:
                    nmi[gi] = ok.min()
            elif nfun == "harmonic":
                with np.errstate(all="ignore"):
                    inv = 1.0 / nis
                    inv = inv[~np.isnan(inv)]
                    nmi[gi] = 1.0 / (inv.mean() if inv.size else np.nan)
            else:
                nmi[gi] = ok.mean() if ok.size else np.nan
        var1 = [v1s[i] for i in idx]
        var2 = [v2s[i] for i in idx]
        v12 = ["%s.%s" % (a, b) for a, b in zip(var1, var2)]
        eq = [a == b for a, b in zip(var1, var2)]
        if any(eq):
            nsel = [p for p, e in zip(v12, eq) if e]
            raise ValueError("Identical var1-var2 pair%s (%s) in study %s." % ("s" if len(nsel) >= 2 else "", ", ".join(nsel), study))
        seen = set()
        dup = []
        for p in v12:
            if p in seen:
                dup.append(p)
            seen.add(p)
        if dup:
            raise ValueError("Duplicated var1-var2 pair%s (%s) in study %s." % ("s" if len(dup) >= 2 else "", ", ".join(dup), study))
        ri = ri_all[idx]
        if _any(np.abs(ri[~np.isnan(ri)]) > 1):
            raise ValueError("One or more correlations are > 1 or < -1 in study %s." % study)
        vars_u = sorted(dict.fromkeys(var1 + var2), key=_ckey)
        n = len(vars_u)
        Ri = np.full((n, n), np.nan)
        np.fill_diagonal(Ri, 1.0)
        pos = {v: i for i, v in enumerate(vars_u)}
        for j in range(len(var1)):
            Ri[pos[var1[j]], pos[var2[j]]] = ri[j]
            Ri[pos[var2[j]], pos[var1[j]]] = ri[j]
        Rlist[lab] = _wrap(Ri, [vars_u, vars_u], None)
    return rcalc(Rlist, ni=nmi, simplify=simplify, rtoz=rtoz, sparse=sparse, rowid=rowid, vnames=vnames, noid=noid)
