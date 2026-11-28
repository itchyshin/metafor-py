# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python port of to.long(), to.table(), to.wide(), rcalc(), blsplit() and bldiag()
# from the R package 'metafor' 5.3-4 (to.long.r, to.table.r, to.wide.r, rcalc.r,
# blsplit.r, bldiag.r and the internal helpers they call; pinned commit 0031b3e).
# The computations, argument names, defaults and error messages follow the R source;
# original R code Copyright (C) Wolfgang Viechtbauer.  This port is distributed under
# the same licence (GPL-2.0-or-later).  See PROVENANCE-W1-reshape.md.
"""Reshaping helpers (group 'reshape'): to_long, to_table, to_wide, rcalc, blsplit, bldiag.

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

import math
import re
import unicodedata
import warnings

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
    if v == int(v) and abs(v) < 1e15:
        return str(int(v))
    s = "%.15g" % v
    if "e" in s:
        m, e = s.split("e")
        s = "%se%s%02d" % (m, e[0], int(e[1:]))
    return s


def _as_str(v):
    if v is None:
        return None
    if isinstance(v, str):
        return v
    if _isna(v):
        return None
    return _num2str(v)


_PUNCT = " _-,;:!?.'\"()[]{}@*/\\&#%`^+<=>|~$"


def _ckey(s):
    """Approximation of the collation order R's sort() uses for strings (ICU-like: punctuation
    < digits < letters; case-insensitive first, lower case before upper case on ties)."""
    prim, ter = [], []
    for ch in s:
        if ch in _PUNCT:
            prim.append((0, _PUNCT.index(ch)))
            ter.append(0)
        elif ch.isdigit():
            prim.append((1, ch))
            ter.append(0)
        else:
            base = unicodedata.normalize("NFKD", ch)
            base0 = base[0] if base else ch
            prim.append((2, base0.lower()))
            ter.append(0 if ch == ch.lower() else 1)
    return (prim, ter)


def _sort_unique(values):
    """R: sort(unique(x)) for a list of python scalars (NA dropped); numeric or character."""
    vals = []
    seen = set()
    for v in values:
        if _isna(v):
            continue
        k = v if isinstance(v, str) else float(v) if not isinstance(v, (bool, np.bool_)) else bool(v)
        if k in seen:
            continue
        seen.add(k)
        vals.append(v)
    if all(isinstance(v, str) for v in vals):
        return sorted(vals, key=_ckey)
    return sorted(vals, key=lambda z: float(z))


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
        raw = list(values)
        if levels is None:
            lv = [_as_str(v) for v in _sort_unique(raw)]
        else:
            lv = [_as_str(v) for v in levels]
        vals = [_as_str(v) for v in raw]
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
    """numpy array carrying R's dimnames (list of lists/None, one per dimension) and class."""
    dimnames = None
    cls = None

    @property
    def rownames(self):
        return None if self.dimnames is None else self.dimnames[0]

    @property
    def colnames(self):
        return None if self.dimnames is None or len(self.dimnames) < 2 else self.dimnames[1]


RMatrix = RArray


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

    def __init__(self, names, columns, row_names=None):
        self._names = [str(n) for n in names]
        self._cols = list(columns)
        n = self._len(self._cols[0]) if self._cols else 0
        self.row_names = list(row_names) if row_names is not None else [str(i + 1) for i in range(n)]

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
        return self._cols[self._names.index(key)]

    def get_col(self, i):
        return self._cols[i]

    def to_dict(self):
        out = {}
        for n, c in zip(self._names, self._cols):
            out.setdefault(n, c)
        return out

    def take(self, idx):
        idx = np.asarray(idx, dtype=int)
        return RFrame(self._names, [_take(c, idx) for c in self._cols],
                      [self.row_names[i] for i in idx])

    def select(self, positions):
        return RFrame([self._names[i] for i in positions], [self._cols[i] for i in positions], self.row_names)

    def set_col(self, name, col):
        if name in self._names:
            self._cols[self._names.index(name)] = col
        else:
            self._names.append(name)
            self._cols.append(col)

    def copy(self):
        return RFrame(self._names, list(self._cols), self.row_names)

    def __repr__(self):
        return "RFrame(names=%r, nrow=%d)" % (self._names, self.nrow)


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
    if hasattr(data, "to_dict") and hasattr(data, "keys") and not isinstance(data, dict):
        data = data.to_dict()
    if isinstance(data, dict):
        names = [str(k) for k in data.keys()]
        cols = [_as_col(v) for v in data.values()]
        return RFrame(names, cols)
    raise ValueError("Cannot coerce 'data' to a data frame.")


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
    return RFrame(names, cols, a.row_names)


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
    """R: .chksubset (numeric subsets are 1-based positions); returns a boolean mask or None."""
    if x is None:
        return None
    arr = np.atleast_1d(np.asarray(x))
    if arr.size == 0:
        raise ValueError("Argument 'subset' is of length 0.")
    if arr.dtype.kind in "US" or (arr.dtype.kind == "O" and any(isinstance(z, str) for z in arr)):
        raise ValueError("Argument 'subset' is not a logical or numeric vector.")
    if arr.dtype.kind == "b" or (arr.dtype.kind == "O" and all(z is None or isinstance(z, (bool, np.bool_)) for z in arr)):
        mask = np.array([False if z is None else bool(z) for z in arr], dtype=bool)
        if len(mask) != k:
            raise ValueError("Length of the 'subset' argument (%d) is not of length k = %d." % (len(mask), k))
    else:
        v = np.array([np.nan if _isna(z) else float(z) for z in arr], dtype=float)
        v = v[~np.isnan(v)]
        v = np.round(v).astype(int)
        v = v[v != 0]
        if (v > 0).any() and (v < 0).any():
            raise ValueError("Cannot mix positive and negative values in 'subset' argument.")
        if (v > 0).all():
            if (v > k).any():
                raise ValueError("Argument 'subset' includes values larger than k = %d." % k)
            mask = np.isin(np.arange(1, k + 1), v)
        else:
            if (v < -k).any():
                raise ValueError("Argument 'subset' includes values larger than k = %d." % k)
            mask = ~np.isin(np.arange(1, k + 1), np.abs(v))
    if stoponk0 and not mask.any():
        raise ValueError("Stopped because k = 0 after subsetting.")
    return mask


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
            warnings.warn("%d %s with NAs omitted." % (n, "tables" if n > 1 else "table"))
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
    """Convert summary data to the long format (R: to.long()).

    Returns an :class:`RFrame`.  ``ai``, ``bi``, ... (and ``slab``) are arrays or names of columns
    of ``data``; ``subset`` is a logical mask or 1-based positions (R semantics); ``append`` is
    True/False, 1-based column positions or (partial) column names; ``var_names`` replaces R's
    ``var.names``.  The na.action is read from :data:`OPTIONS`.
    """
    na_act = _setup(measure, None, None, None, None, add, to, drop00, False)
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
        return dat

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
    """Convert summary data to an array of (k) tables (R: to.table()); returns an :class:`RArray`
    of shape (nrow, ncol, k) with dimnames (rows, cols, study labels).

    R has no ``append``/``vlong``/``var.names`` arguments for this function; passing them raises
    the same 'unused argument' error as R.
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
    """Restructure arm-level data to a wide (one row per contrast) format (R: to.wide()).

    ``study``/``grp`` are a column name (partial matching, as R's charmatch) or a 1-based
    position; ``grpvars`` a list of names/positions.  Studies with a single arm get NA in the
    second set of columns.  Returns an :class:`RFrame`.
    """
    if data is None:
        raise ValueError("Argument 'data' must be specified.")
    data = _as_frame(data)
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
                      "Variable names adjusted to: var.names = c('%s','%s','%s')." % (vn[0], vn[1], vn[2]))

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
    return dat


class RList(list):
    """An R list: a Python list of items with an R ``names`` attribute (may hold None and duplicates)."""

    def __init__(self, items=(), names=None):
        super().__init__(items)
        self.names = None if names is None else list(names)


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
            warnings.warn("NAs introduced by coercion")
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
    """Construct a block-diagonal matrix (R: bldiag()).

    ``bldiag(m1, m2, ...)`` or ``bldiag([m1, m2, ...])``.  Scalars/vectors become diagonal
    matrices, sparse inputs are densified, 0x? / ?x0 matrices are skipped.  ``order`` permutes
    rows and columns as in R: ``out[s, s] <- out`` with ``s = order(order)``, except when
    ``order_called`` is True (R decides this from the expression ``order(...)``; set it when
    ``order`` is itself the result of ``order()``), in which case ``s = order``.
    Returns an :class:`RArray` (class 'vcovmat' is kept when any input has it).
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
    """Split a (block-diagonal) matrix into a dict of blocks by cluster (R: blsplit()).

    Keys are the cluster labels (as.character); ``None`` is the key of an NA cluster.  ``fun`` is a
    callable (or the name of a numpy function) applied to each block; ``args`` is a dict (named
    extra arguments), a list/tuple (positional extra arguments) or None.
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
            raise ValueError("Cannot use NA indices with a sparse matrix in this port.")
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
    """Construct correlation-coefficient data and its var-cov matrix (R: rcalc()).

    ``x`` is a formula string ('ri ~ var1 + var2 | study'), a square matrix or a list/dict of
    matrices.  Returns ``{'dat': RFrame, 'V': RArray}`` (or the list of such dicts if
    ``simplify=False``; ``{'dat': None, 'V': None}`` for a 0x0/1x1 matrix).  Optional keyword
    arguments (R's ``...``): upper, simplify, rowid, vnames, noid.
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
                                                              ", ".join("'%s'" % k for k in extra)))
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
                warnings.warn("Extra argument ('upper') disregarded.")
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
    if isinstance(cols[0], Factor):
        levels = list(dict.fromkeys(l for c in cols for l in c.levels))
        return Factor([v for c in cols for v in c.values], levels=levels)
    return np.concatenate([np.asarray(c) for c in cols])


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
                    warnings.warn("no non-missing arguments to min; returning Inf")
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
