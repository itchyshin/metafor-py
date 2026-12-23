# SPDX-License-Identifier: GPL-2.0-or-later
#
# Shared helpers for the "helpers" group (transf.*, conv.*, fmt*, replmiss, dfround):
# emulation of the small pieces of R base/stats that metafor relies on
# (round(), formatC(), integrate(), optimize(), uniroot(), optim(method="BFGS"), seq(),
# make.names(), noquote) plus light data-frame / vector containers.
#
# Translated from R-core (GPL-2.0-or-later): src/nmath/fround.c, src/appl/fmin.c (Brent_fmin),
# src/library/stats/src/zeroin.c (R_zeroin2), src/appl/optim.c (vmmin, numerical gradient),
# R/formatC.R.  metafor itself: Copyright (C) Wolfgang Viechtbauer (GPL-2.0-or-later).
"""R-compatibility helpers for the helpers group."""

import math
import re
import struct
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np
from scipy import integrate as _sp_integrate
from scipy import special as _sp_special

from ._fma import fma as _fma

# R's NA_real_ is a NaN whose low word is 1954; reproducing the payload lets this version tell NA
# from NaN where R does (formatC / fmtx output).  Plain np.nan counts as NaN.
R_NA = struct.unpack("<d", struct.pack("<Q", 0x7FF00000000007A2))[0]


def is_r_na(v):
    """True if ``v`` is NaN carrying R's NA payload."""
    try:
        bits = struct.unpack("<Q", struct.pack("<d", float(v)))[0]
    except Exception:
        return False
    return (bits & 0xFFFFFFFF) == 1954 and (bits & 0x7FF0000000000000) == 0x7FF0000000000000


DBL_EPSILON = sys.float_info.epsilon
DBL_MAX = sys.float_info.max

try:  # the pilot defines the shared "not implemented" exception
    from .rma_uni import NotImplementedInPort  # noqa: F401
except Exception:  # pragma: no cover - keeps this module importable on its own
    class NotImplementedInPort(NotImplementedError):
        """Raised for R functionality that is deliberately not implemented."""


# ---------------------------------------------------------------------------
# containers
# ---------------------------------------------------------------------------

class NamedVector:
    """An R atomic vector with a ``names`` attribute (``c(tau2 = 0.1)``).

    Plain Python lists / numpy arrays play the role of unnamed R vectors and ``dict``
    plays the role of a (named) R list.
    """

    def __init__(self, values, names):
        self.values = np.atleast_1d(np.asarray(values))
        self.names = [str(n) for n in names]
        self.names += [None] * (len(self.values) - len(self.names))   # R: names<- pads short names with NA
        if len(self.names) != len(self.values):
            raise ValueError("'names' attribute must be the same length as the vector.")

    def __len__(self):
        return len(self.values)

    def __repr__(self):
        return "NamedVector(%r, %r)" % (self.values.tolist(), self.names)


class RFactor:
    """Minimal R factor: integer codes (0-based, -1 = NA) and levels."""

    def __init__(self, values, levels=None):
        from .reshape import _nan_prep
        values, isnan = _nan_prep(values)
        vals = [None if (v is None or type(v).__name__ == "NaTType") else v for v in values]
        has_nan = any(isnan)
        from .reshape import _chkdup, _sort_unique
        explicit = levels
        if levels is None:
            levels = _sort_unique([v for v in vals if v is not None])   # R: locale collation, not code points
        levels = list(levels)
        if all(isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))
               for v in levels + [v for v in vals if v is not None]):
            # R: the levels of a numeric factor are character strings, as.character() of the sorted values
            from .reshape import _num2str
            vals = [None if v is None else _num2str(v) for v in vals]
            levels = [_num2str(v) for v in levels]
        if has_nan:
            vals = [("NaN" if n else v) for v, n in zip(vals, isnan)]
            if explicit is None:
                levels = levels + ["NaN"]
        _chkdup(levels)
        self.levels = levels
        idx = {lv: i for i, lv in enumerate(self.levels)}
        self.codes = np.array([-1 if v is None else idx.get(v, -1) for v in vals], dtype=int)

    def __len__(self):
        return len(self.codes)

    def as_list(self):
        return [None if c < 0 else self.levels[c] for c in self.codes]

    def format(self):
        """What R's print.factor() writes."""
        from ._rformat import factor_lines
        return "\n".join(factor_lines(self.as_list(), self.levels))

    def copy(self):
        out = RFactor([], self.levels)
        out.codes = self.codes.copy()
        return out


class RStrVec:
    """Character vector / matrix; ``noquote=True`` mimics R's ``noquote`` class.

    ``values`` is a list of ``str`` (``None`` = NA_character_), ``names`` the optional names,
    ``dim`` / ``dimnames`` describe a matrix (column-major ``values``).
    """

    def __init__(self, values, names=None, noquote=True, dim=None, dimnames=None, right=False):
        self.values = list(values)
        self.names = None if names is None else list(names)
        self.noquote = noquote
        self.dim = dim
        self.dimnames = dimnames
        self.right = right

    def __len__(self):
        return len(self.values)

    def __iter__(self):
        return iter(self.values)

    def __getitem__(self, i):
        return self.values[i]

    def tolist(self):
        return list(self.values)

    def __eq__(self, other):
        if isinstance(other, RStrVec):
            return self.values == other.values
        return self.values == list(other)

    def __str__(self):
        """What R's print() writes: cells padded to a common width, NA as <NA> (noquote) or NA, long vectors wrapped
        with '[i]' labels, named vectors with their names above, a matrix with its dimnames, zero length as
        character(0)."""
        from ._rformat import vector_lines, named_lines
        from ._print import df_lines
        na = "<NA>" if self.noquote else "NA"
        cells = [na if v is None else (str(v) if self.noquote else '"%s"' % v) for v in self.values]
        if self.dim is not None:
            nr, nc = self.dim
            dn = self.dimnames or [None, None]
            rn = list(dn[0]) if dn[0] is not None else ["[%d,]" % (i + 1) for i in range(nr)]
            cn = list(dn[1]) if dn[1] is not None else ["[,%d]" % (j + 1) for j in range(nc)]
            cols = [cells[j * nr:(j + 1) * nr] for j in range(nc)]
            return "\n".join(df_lines(rn, cn, cols, gap=1, left_cols=() if self.right else set(range(nc))))
        if not cells:
            return "character(0)"
        if self.names is not None:
            return "\n".join(named_lines(["<NA>" if n is None else str(n) for n in self.names], cells, right=True))
        return "\n".join(vector_lines(cells, right=False))

    def _rows(self):
        nr, nc = self.dim
        return [[self.values[i + j * nr] for j in range(nc)] for i in range(nr)]

    __repr__ = __str__


class RMatrix:
    """2-d array with optional dimnames (input to ``dfround`` / ``replmiss`` data=)."""

    def __init__(self, values, rownames=None, colnames=None):
        self.values = np.asarray(values)
        if self.values.ndim != 2:
            raise ValueError("RMatrix needs a 2-d array.")
        self.rownames = None if rownames is None else list(rownames)
        self.colnames = None if colnames is None else list(colnames)


class RDataFrame:
    """Small data-frame container: ordered numpy columns plus R-style attributes.

    ``col_attrs`` maps a column name to its attribute dict (e.g. ``{"ni": ..., "measure": ...}``),
    ``attrs`` holds the frame attributes (``digits``, ``yi.names``, ``vi.names``) and ``cls`` the
    class vector (``["data.frame"]`` or ``["escalc", "data.frame"]``).  ``row_names`` is ``None``
    for automatic row names ``1..n``.
    """

    def __init__(self, columns=None, row_names=None, attrs=None, col_attrs=None, cls=None):
        self._cols = {}
        for k, v in (columns or {}).items():
            self._cols[k] = v
        self.row_names = None if row_names is None else [str(r) for r in row_names]
        self.attrs = dict(attrs or {})
        self.col_attrs = {k: dict(v) for k, v in (col_attrs or {}).items()}
        self.cls = list(cls) if cls else ["data.frame"]

    # -- access ----------------------------------------------------------
    @property
    def names(self):
        return list(self._cols)

    columns = names

    def keys(self):
        return list(self._cols)

    def __contains__(self, key):
        return key in self._cols

    def __getitem__(self, key):
        return self._cols[key]

    def __setitem__(self, key, value):
        self._cols[key] = value

    def __len__(self):
        """R: length() of a data frame, the number of columns (as RFrame); the number of rows is ``nrow``."""
        return self.ncol

    @property
    def nrow(self):
        for v in self._cols.values():
            return len(v)
        return 0 if self.row_names is None else len(self.row_names)

    @property
    def ncol(self):
        return len(self._cols)

    def rownames(self):
        if self.row_names is None:
            return [str(i + 1) for i in range(self.nrow)]
        return list(self.row_names)

    def copy(self):
        cols = {k: (v.copy() if hasattr(v, "copy") else list(v)) for k, v in self._cols.items()}
        return RDataFrame(cols, self.row_names, self.attrs, self.col_attrs, self.cls)

    def to_dict(self):
        return dict(self._cols)

    def to_pandas(self):  # pragma: no cover - optional dependency
        import pandas as pd
        cols = {k: (v.as_list() if isinstance(v, RFactor) else v) for k, v in self._cols.items()}
        return pd.DataFrame(cols, index=None if self.row_names is None else self.row_names)

    def __repr__(self):
        return "RDataFrame(%s; nrow=%d)" % (", ".join(self.names), self.nrow)


PANDAS_NI_KEY = "metafor.ni"
PANDAS_MEASURE_KEY = "metafor.measure"


def _ni_cell_key(v):
    """A plain, exactly comparable string for one cell (missing values compare equal to each other)."""
    try:
        if v is None or v != v:
            return "\x00NA"
    except (TypeError, ValueError):
        pass
    if isinstance(v, (bool, np.bool_)):
        return repr(bool(v))
    if isinstance(v, (int, float, np.integer, np.floating)):
        return repr(float(v))
    return "s:" + str(v)


def ni_row_keys(df, names):
    """Per-row fingerprints of a pandas DataFrame ``df`` over the columns ``names`` (a tuple of tuples of strings)."""
    cols = [[_ni_cell_key(v) for v in df[c].tolist()] for c in names]
    return tuple(zip(*cols)) if cols else tuple(() for _ in range(len(df)))


def pandas_ni(obj, name):
    """R: ``attr(data[[name]], "ni")`` for a pandas DataFrame or an ``RDataFrame`` ``obj`` and column name ``name``.

    ``load_dataset()`` keeps R's per-study ``ni`` attribute of an escalc data set in ``DataFrame.attrs[PANDAS_NI_KEY]``
    as ``{column: {"labels": tuple, "ni": tuple, "names": tuple, "rows": tuple}}`` (plain tuples, so that pandas can
    compare ``attrs`` with ``==`` in concat / merge; ``rows`` holds a fingerprint of every row over the columns
    ``names``); pandas copies ``attrs`` to subsets, reordered frames and copies (not reliably to a column taken with
    ``df["yi"]``; ``yi_attributes`` says what a bare column has).  R moves the attribute with the rows
    (``[.escalc``); here the rows are matched by their labels, and the attribute is used only when (1) the labels are
    unique and known, (2) every row still holds, in every stored column that the frame still has, the values stored for
    its label, and (3) no row could be confused with another stored row of a different sample size (two stored rows
    equal in all those columns but with different ``ni``).  Otherwise there is no ``ni`` (never a guessed one): e.g.
    after relabelling (``reset_index`` after a reorder), after a change to any stored column, or when the remaining
    columns cannot tell rows apart."""
    if isinstance(obj, RDataFrame):     # e.g. the output of conv_delta() / conv_wald(): attr(x[[name]], "ni")
        ni = obj.col_attrs.get(name, {}).get("ni") if name in obj.names else None
        return None if ni is None else np.atleast_1d(np.asarray(ni, dtype=float)).copy()
    attrs = getattr(obj, "attrs", None)
    if not isinstance(attrs, dict) or PANDAS_NI_KEY not in attrs or not hasattr(obj, "index"):
        return None
    try:
        col = obj[name]
    except (KeyError, IndexError, TypeError):
        return None
    ent = attrs[PANDAS_NI_KEY].get(name) if isinstance(attrs[PANDAS_NI_KEY], dict) else None
    if not isinstance(ent, dict) or getattr(col, "ndim", 0) != 1:
        return None
    try:
        import pandas as pd
        lab = pd.Index(ent["labels"])
        sni = np.asarray(ent["ni"], dtype=float)
        names, rows = tuple(ent["names"]), tuple(ent["rows"])
    except (KeyError, TypeError, ValueError):
        return None
    idx = obj.index
    if len(sni) != len(lab) or len(rows) != len(lab) or name not in names:
        return None
    if not idx.is_unique or not lab.is_unique or not idx.isin(lab).all():
        return None
    # the stored columns the frame still has (a column now holding several columns cannot be compared: left out)
    cols = [j for j, c in enumerate(names) if c in obj.columns and getattr(obj[c], "ndim", 0) == 1]
    if names.index(name) not in cols:
        return None
    try:
        cur = ni_row_keys(obj, [names[j] for j in cols])
    except (TypeError, ValueError):
        return None
    pos = lab.get_indexer(idx)
    stored = [tuple(rows[i][j] for j in cols) for i in range(len(rows))]
    if any(cur[r] != stored[pos[r]] for r in range(len(pos))):
        return None
    seen = {}
    for i, key in enumerate(stored):
        seen.setdefault(key, set()).add(repr(float(sni[i])))
    if any(len(seen[stored[p]]) > 1 for p in pos):
        return None
    return sni[pos].copy()


def pandas_measure(obj, name):
    """R: ``attr(data[[name]], "measure")`` for a bundled data set loaded with ``load_dataset()``.

    The measure is kept in ``DataFrame.attrs[PANDAS_MEASURE_KEY]`` as ``{column: {"measure", "labels", "vals"}}`` and is
    returned only when the column still holds exactly the stored values at the stored row labels (a replaced or
    recomputed column has no ``measure``).  Otherwise ``None``."""
    attrs = getattr(obj, "attrs", None)
    if not isinstance(attrs, dict) or PANDAS_MEASURE_KEY not in attrs or not hasattr(obj, "index"):
        return None
    ent = attrs[PANDAS_MEASURE_KEY].get(name) if isinstance(attrs[PANDAS_MEASURE_KEY], dict) else None
    if not isinstance(ent, dict):
        return None
    try:
        import pandas as pd
        col = obj[name]
        if getattr(col, "ndim", 0) != 1:
            return None
        lab = pd.Index(ent["labels"])
        if not obj.index.is_unique or not lab.is_unique or not obj.index.isin(lab).all():
            return None
        pos = lab.get_indexer(obj.index)
        cur = [_ni_cell_key(v) for v in col.tolist()]
        return ent["measure"] if all(cur[r] == ent["vals"][pos[r]] for r in range(len(pos))) else None
    except (KeyError, IndexError, TypeError, ValueError):
        return None


def _parent_frame(col):
    """``(frame, name)`` when the pandas Series ``col`` is still the column ``name`` of a DataFrame (the very object that
    ``frame[name]`` returns), so that its rows are those of the frame and the other columns identify them as for
    ``data=``; else ``(None, None)``.  A copy, a subset, a reordering or the result of arithmetic is a new object and has
    no such frame, as has every column with pandas 3 or copy-on-write (pandas' private ``_cacher``)."""
    try:
        name, ref = col._cacher
        frame = ref()
        # (col.pop() and del col[i] shorten the cached column and leave the frame as it was)
        if frame is not None and frame[name] is col and len(col) == len(frame):
            return frame, name
    except (AttributeError, KeyError, TypeError, ValueError):
        pass
    return None, None


def yi_attributes(yi, data=None):
    """R: the attributes 'measure', 'ni' and 'slab' of the vector ``yi`` (a dict with those that are there).

    ``yi`` is a vector, or the name of a column of ``data``.  escalc() puts the three on the yi column, and in R they
    stay with the column through summary(), row subsetting, rbind(), a second escalc() call and the conv.*() functions,
    also when the column is taken out (``dat$yi``); a column replaced by a plain vector has none."""
    at = {}
    if isinstance(yi, str):
        if data is None:
            return at
        if isinstance(getattr(data, "col_attrs", None), dict):       # Escalc, RDataFrame, RFrame
            at = data.col_attrs.get(yi, {})
        elif isinstance(data, dict):
            at = getattr(data[yi], "attrs", None) if isinstance(data.get(yi), np.ndarray) else None
        else:
            at = {"measure": pandas_measure(data, yi), "ni": pandas_ni(data, yi)}
    elif isinstance(yi, np.ndarray):
        at = getattr(yi, "attrs", None)
    elif hasattr(yi, "to_frame") and getattr(yi, "attrs", None):     # a pandas column of a bundled escalc data set
        fr, name = _parent_frame(yi)
        if fr is None:      # on its own: a sample size only if the values themselves settle it (see pandas_ni)
            fr, name = yi.to_frame(), yi.name
            fr.attrs = yi.attrs
        at = {"measure": pandas_measure(fr, name), "ni": pandas_ni(fr, name)}
    at = {k: v for k, v in (at or {}).items() if k in ("measure", "ni", "slab") and v is not None}
    for k in at:                                    # copies: R has value semantics
        at[k] = str(np.atleast_1d(at[k])[0]) if k == "measure" else np.array(at[k])
    return at


def is_default_index(index):
    """True for pandas' default index (a RangeIndex 0, 1, ...), which stands for R's automatic row names 1..n.  Any
    other index holds the user's own row labels, which are kept as they are."""
    return type(index).__name__ == "RangeIndex" and index.start == 0 and index.step == 1


def pandas_row_names(df):
    """R row names for the index of a pandas DataFrame: 1..n for the default index, else its labels as they are."""
    if is_default_index(df.index):
        return [str(i + 1) for i in range(len(df.index))]
    return [str(v) for v in df.index]


def as_frame(data):
    """R: ``data.frame(data)`` for the inputs the helper functions accept."""
    if isinstance(data, RDataFrame):
        return data.copy()
    if hasattr(data, "_cols") and hasattr(data, "yi_name"):  # pilot Escalc object
        cols = {k: np.asarray(v) for k, v in data._cols.items()}
        fr = RDataFrame(cols, attrs={"yi.names": [data.yi_name], "vi.names": [data.vi_name]},
                        cls=["escalc", "data.frame"])
        ca = {}
        if getattr(data, "measure", None) is not None:
            ca["measure"] = data.measure
        if getattr(data, "ni", None) is not None:
            ca["ni"] = np.asarray(data.ni, dtype=float)
        if ca:
            fr.col_attrs[data.yi_name] = ca
        return fr
    if hasattr(data, "get_col"):      # an RFrame: the result of to_long(), to_wide(), contrmat(), ...
        cols = {n: RFactor(c.values, c.levels) if hasattr(c, "levels") else np.array(c, copy=True)
                for n, c in data.to_dict().items()}
        auto = data.row_names == [str(i + 1) for i in range(data.nrow)]
        return RDataFrame(cols, row_names=None if auto else data.row_names, attrs=data.attrs, col_attrs=data.col_attrs)
    if isinstance(data, RMatrix):
        nc = data.values.shape[1]
        names = data.colnames if data.colnames is not None else ["X%d" % (j + 1) for j in range(nc)]
        return RDataFrame({n: data.values[:, j].copy() for j, n in enumerate(names)}, row_names=data.rownames)
    if isinstance(data, np.ndarray) and data.ndim == 2:
        return as_frame(RMatrix(data))
    if hasattr(data, "columns") and hasattr(data, "to_dict") and hasattr(data, "index"):  # pandas
        cols = {str(c): np.asarray(data[c]) for c in data.columns}
        fr = RDataFrame(cols, row_names=None if is_default_index(data.index) else pandas_row_names(data))
        for c in cols:     # R: the yi column of a bundled escalc data set keeps attr(yi, "ni") and attr(yi, "measure")
            a = yi_attributes(c, data)
            if a:
                fr.col_attrs[c] = a
        return fr
    if isinstance(data, dict):
        cols = {}
        n = max([np.size(v) for v in data.values()] + [0])
        for k, v in data.items():
            a = v if isinstance(v, RFactor) else np.atleast_1d(np.asarray(v))
            if not isinstance(a, RFactor) and len(a) == 1 and n > 1:
                a = np.repeat(a, n)
            cols[str(k)] = a
        return RDataFrame(cols)
    raise ValueError("Cannot coerce 'data' to a data frame.")


# ---------------------------------------------------------------------------
# argument helpers (R: .getx, .expand1, .chksubset, .equal.length, ...)
# ---------------------------------------------------------------------------

def dense(x):
    """R: ``as.matrix()`` of a sparse matrix (scipy, or the ``RSparse`` of rcalc()); anything else is returned as is."""
    return np.asarray(x.toarray()) if hasattr(x, "toarray") else x


def is_numeric_vec(a):
    """R: ``.is.numeric(x)``: TRUE for all-NA vectors, else ``is.numeric`` (logical is not numeric)."""
    a = np.asarray(a)
    if a.size == 0:
        return a.dtype.kind in "fiu"
    if a.dtype.kind in "fiu":
        return True
    if a.dtype.kind == "b":
        return False
    if a.dtype.kind in "OUS":
        return all(v is None or (isinstance(v, float) and v != v) for v in a.ravel())
    return False


def getx(name, val, data=None, checknumeric=False, default=None, checknull=True):
    """R: ``.getx()``.  ``val`` is ``None`` (not specified), a string (column of ``data``) or a vector."""
    out = val
    spec = val is not None
    if isinstance(val, str):
        if data is None or val not in data:
            raise ValueError("Cannot find the object/variable ('%s') specified for the '%s' argument." % (val, name))
        out = data[val]
    if out is None and not spec and default is not None:
        out = default
    if out is None:
        return None
    if isinstance(out, RFactor):
        return out
    a = np.atleast_1d(np.asarray(out))
    if checknumeric and not is_numeric_vec(a[:1]) :
        raise ValueError("The object/variable specified for the '%s' argument is not numeric." % name)
    if a.dtype.kind in "fiu":
        return a.astype(float)
    if a.dtype.kind == "b":
        return a
    return a


def col_attrs_of(val, data):
    """Attributes of the vector ``val``, or of the data-frame column it names (R: attributes of the vector from .getx)."""
    if isinstance(val, str) and isinstance(data, RDataFrame) and val in data.col_attrs:
        return dict(data.col_attrs[val])
    return yi_attributes(val) if not isinstance(val, str) else {}


def expand1(x, k):
    x = np.atleast_1d(x)
    return np.repeat(x, k) if len(x) == 1 else x


def equal_length(*arrs):
    ks = [len(a) for a in arrs if a is not None and len(a) > 0]
    return len(set(ks)) <= 1


def maxlength(*arrs):
    return max([0 if a is None else len(a) for a in arrs])


def chksubset(x, k, argname="include", stoponk0=False):
    """R: ``.chksubset()`` (logical or numeric index to logical mask of length k).

    This is the one helper behind every ``subset=`` (and ``include=``) argument.  As in R, numbers
    are 1-based study positions, negative numbers drop those studies (positive and negative values
    cannot be mixed), 0 and NaN are ignored, and a boolean mask of length k is used as given (None in
    a mask counts as False).  The result is always a boolean mask, so the order of the numbers does
    not matter and the studies keep their original order."""
    if x is None:
        return None
    x = np.atleast_1d(np.asarray(x))
    if len(x) == 0:
        raise ValueError("Argument '%s' is of length 0." % argname)
    if x.dtype.kind == "O":
        if any(isinstance(v, str) for v in x):
            raise ValueError("Argument '%s' is not a logical or numeric vector." % argname)
        if all(v is None or isinstance(v, (bool, np.bool_)) for v in x):
            x = np.array([False if v is None else bool(v) for v in x], dtype=bool)
        else:
            x = np.array([np.nan if v is None else float(v) for v in x], dtype=float)
    if x.dtype.kind in "OUS":
        raise ValueError("Argument '%s' is not a logical or numeric vector." % argname)
    if x.dtype.kind == "b":
        if len(x) != k:
            raise ValueError("Length of the '%s' argument (%d) is not of length k = %d." % (argname, len(x), k))
        if stoponk0 and not np.any(x):
            raise ValueError("Stopped because k = 0 after subsetting.")
        return x.copy()
    x = x.astype(float)
    x = x[~np.isnan(x)]
    x = np.array([int(round_half_even(v)) for v in x], dtype=int)
    x = x[x != 0]
    if np.any(x > 0) and np.any(x < 0):
        raise ValueError("Cannot mix positive and negative values in '%s' argument." % argname)
    if len(x) == 0 or np.all(x > 0):
        if np.any(x > k):
            raise ValueError("Argument '%s' includes values larger than k = %d." % (argname, k))
        out = np.isin(np.arange(1, k + 1), x)
    else:
        if np.any(x < -k):
            raise ValueError("Argument '%s' includes values larger than k = %d." % (argname, k))
        out = ~np.isin(np.arange(1, k + 1), np.abs(x))
    if stoponk0 and not np.any(out):
        raise ValueError("Stopped because k = 0 after subsetting.")
    return out


def r_logical_index(v, mask):
    """R: ``v[mask]`` with a logical ``mask`` of another length: the shorter mask is recycled, and a TRUE beyond the end
    of ``v`` gives NA (``None`` in the resulting object array)."""
    v, mask = np.asarray(v), np.asarray(mask, dtype=bool)
    if len(v) == len(mask):
        return v[mask]
    pos = np.flatnonzero(np.resize(mask, max(len(v), len(mask))))
    if len(pos) == 0 or pos[-1] < len(v):
        return v[pos]
    return np.array([v[i] if i < len(v) else None for i in pos], dtype=object)


def quantile7(x, probs, na_rm=False):
    """R: ``quantile(x, probs, type = 7, names = FALSE)``, transcribed from R 4.6.0 ``stats::quantile.default``.

    R interpolates as ``(1 - h) * x[lo] + h * x[hi]`` (no fuzz for type 7), and only where ``x[hi] != x[lo]``;
    numpy's 'linear' method uses a different expression and can differ from R in the last few bits.  With
    ``na_rm=True`` NaN values are removed first (R: ``na.rm = TRUE``); otherwise a NaN is an error, as in R.
    A scalar ``probs`` gives a float, a vector an array."""
    x = np.asarray(x, dtype=float).ravel()
    nan = np.isnan(x)
    if nan.any():
        if not na_rm:
            raise ValueError("missing values and NaN's not allowed if 'na.rm' is FALSE")
        x = x[~nan]
    scalar = np.ndim(probs) == 0
    p = np.atleast_1d(np.asarray(probs, dtype=float)).copy()
    eps = 100 * np.finfo(float).eps
    if np.any((p < -eps) | (p > 1 + eps)):
        raise ValueError("'probs' outside [0,1]")
    p = np.maximum(0.0, np.minimum(1.0, p))
    n = len(x)
    if n == 0:
        qs = np.full(len(p), np.nan)
    else:
        xs = np.sort(x)
        index = 1 + max(n - 1, 0) * p
        lo = np.floor(index).astype(int)
        hi = np.ceil(index).astype(int)
        qs = xs[lo - 1].copy()
        xhi = xs[hi - 1]
        i = (index > lo) & (xhi != qs)
        h = (index - lo)[i]
        qs[i] = (1 - h) * qs[i] + h * xhi[i]
    return float(qs[0]) if scalar else qs


NA_FLAG = "missing value where TRUE/FALSE needed"
LEN0 = "argument is of length zero"


def check_flag(v, str_msg, vec_msg, str_if=False, empty=None, empty_chr=None, strT=None):
    """What R does with a logical flag ``v`` at the place it uses it: a string is no logical (``str_msg``; with
    ``str_if`` the strings "TRUE", "true", "T", "True" and their FALSE counterparts pass, as they do in ``if ()``,
    unless ``strT`` gives the message of a later use of the flag that refuses them) and a vector of length two or
    more stops with ``vec_msg`` (``%d`` is the length).  NaN is R's NA (``NA_FLAG``); an empty list or array is
    ``logical(0)`` (``empty``; an empty array of strings is ``character(0)``, ``empty_chr``, which is ``empty`` if not
    given); with no message for it the empty vector passes.  ``None`` is R's NULL (a flag has no default of its own that
    is None).  Numbers and logicals pass."""
    if v is None:
        raise ValueError(LEN0 if str_if else str_msg)
    if isinstance(v, (list, tuple, np.ndarray)):
        a = np.ravel(v)
        if len(a) > 1:
            raise ValueError(vec_msg % len(a) if "%d" in vec_msg else vec_msg)
        if len(a) == 0:
            chr_ = isinstance(v, np.ndarray) and v.dtype.kind in "US"
            msg = (empty_chr if empty_chr is not None else empty) if chr_ else empty
            if msg is not None:
                raise ValueError(msg)
            return
        v = a[0]
    if isinstance(v, (float, np.floating)) and v != v:
        raise ValueError(NA_FLAG)
    if isinstance(v, (str, np.str_)):
        if str_if and v in ("TRUE", "true", "T", "True", "FALSE", "false", "F", "False"):
            if strT is not None:
                raise ValueError(strT)
            return
        raise ValueError(str_msg)


IF_FLAG = ("argument is not interpretable as logical", "the condition has length > 1", True)    # if (flag)
NOT_FLAG = ("invalid argument type", "'length = %d' in coercion to 'logical(1)'", False)        # !flag
AND_FLAG = ("invalid 'x' type in 'x && y'", "'length = %d' in coercion to 'logical(1)'", False)  # flag && ..
OR_FLAG = ("invalid 'x' type in 'x || y'", "'length = %d' in coercion to 'logical(1)'", False)   # flag || ..
# the same flags with what R says for logical(0) and character(0) where the flag is used, and for "T" where a later
# use of the flag (&&, ||, arithmetic) refuses a string that if () took
IF_K = dict(empty=LEN0)
NOT_NA = dict(empty=NA_FLAG)
NOT_K = dict(empty=LEN0)
IF_AND_K = dict(empty=LEN0, strT="invalid 'x' type in 'x && y'")
IF_OR_K = dict(empty=LEN0, strT="invalid 'x' type in 'x || y'")
AND_K = dict(empty=NA_FLAG, empty_chr="invalid 'x' type in 'x && y'")
OR_K = dict(empty=NA_FLAG)


def chkdots(extra_names, ok):
    """R: ``.chkdots()`` (warns about unused ``...`` arguments)."""
    bad = [n for n in extra_names if n not in ok]
    if bad:
        warnings.warn("Extra argument%s(%s) disregarded." % (
            "s " if len(bad) > 1 else " ", ", ".join("'%s'" % b for b in bad)), MetaforWarning, stacklevel=3)


_RESERVED = {"if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE", "NULL",
             "Inf", "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_", "in"}


def make_unique(names, sep="."):
    seen = {}
    out = list(names)
    used = set(names)
    counts = {}
    for i, n in enumerate(names):
        if n in counts:
            c = counts[n]
            while True:
                cand = "%s%s%d" % (n, sep, c)
                c += 1
                if cand not in used:
                    break
            counts[n] = c
            out[i] = cand
            used.add(cand)
        else:
            counts[n] = 1
    return out


def make_names(names, unique=True):
    """R: ``make.names(x, unique=)`` (UTF-8 locale: the letters of every alphabet are kept)."""
    out = []
    for n in names:
        s = re.sub(r"[^\w.]", ".", str(n))
        if s == "" or not re.match(r"^([^\W\d_]|\.(?![0-9]))", s):
            s = "X" + s
        if s in _RESERVED:
            s += "."
        out.append(s)
    return make_unique(out) if unique else out


def check_var_names(var_names, n):
    """Shared ``var.names`` validation of conv.*: returns the (possibly adjusted) names."""
    var_names = [str(v) for v in np.atleast_1d(np.asarray(var_names, dtype=object))]
    if len(var_names) != n:
        raise ValueError("Argument 'var.names' must be of length %d." % n)
    if any(a != b for a, b in zip(var_names, make_names(var_names, unique=True))):
        var_names = make_names(var_names, unique=True)
        warnings.warn("Argument 'var.names' does not contain syntactically valid variable names.\n"
                      "Variable names adjusted to: var.names = c(%s)." % ",".join("'%s'" % v for v in var_names),
                      MetaforWarning, stacklevel=3)
    return var_names


def match_arg_replace(replace):
    """R: logical-to-string handling plus ``match.arg(replace, c("ifna","all","complete"))``."""
    if isinstance(replace, (bool, np.bool_)):
        return "all" if replace else "ifna"
    opts = ["ifna", "all", "complete"]
    return match_arg(replace, opts)


def match_arg(arg, choices):
    """R: ``match.arg()`` with partial matching (exact match wins)."""
    if isinstance(arg, (list, tuple, np.ndarray)):
        arg = arg[0] if len(arg) else None
    if arg in choices:
        return arg
    hits = [c for c in choices if isinstance(arg, str) and c.startswith(arg)] if arg else []
    if len(hits) != 1:
        raise ValueError("'arg' should be one of %s" % ", ".join("“%s”" % c for c in choices))
    return hits[0]


# ---------------------------------------------------------------------------
# replmiss on arrays (R: replmiss())
# ---------------------------------------------------------------------------

def is_na_arr(x):
    x = np.asarray(x)
    if x.dtype.kind == "f":
        return np.isnan(x)
    if x.dtype.kind == "O" or x.dtype.kind == "U":
        return np.array([v is None or (isinstance(v, float) and v != v) for v in x.ravel()]).reshape(x.shape)
    return np.zeros(x.shape, dtype=bool)


def replmiss_vec(x, y):
    """Numeric ``replmiss(x, y)`` for plain vectors (x, y may be None)."""
    if y is None or len(y) == 0:
        return x
    y = np.atleast_1d(np.asarray(y, dtype=float))
    x = np.full(len(y), np.nan) if x is None or len(x) == 0 else np.array(x, dtype=float, copy=True)
    y = expand1(y, len(x))
    if len(x) != len(y):
        raise ValueError("Length of 'x' and 'y' are not the same.")
    m = np.isnan(x)
    x[m] = y[m]
    return x


# ---------------------------------------------------------------------------
# numerics
# ---------------------------------------------------------------------------

def round_half_even(x):
    """R: ``round(x)`` (digits = 0, i.e. nearbyint)."""
    return float(np.round(x))


def _fround1(x, dig):
    """R >= 4.0.0 ``round(x, dig)`` (nmath/fround.c, 'private_round')."""
    if x != x or math.isinf(x) or x == 0.0:
        return x
    if dig > 323 + 15:
        return x
    if dig < -323:
        return 0.0
    neg = x < 0
    if neg:
        x = -x
    # sml: when x has fewer digits than requested no rounding is needed
    l10x = 0.30102999566398119521 * (0.5 + math.floor(math.log2(x)))
    if l10x + dig > 15:
        return -x if neg else x
    p10 = 10.0 ** abs(dig)
    if dig > 0:
        x10 = p10 * x
        i10 = math.floor(x10)
        xd = i10 / p10
        xu = math.ceil(x10) / p10
    else:
        x10 = x / p10
        i10 = math.floor(x10)
        xd = i10 * p10
        xu = math.ceil(x10) * p10
    du = xu - x
    dd = x - xd
    r = xd if (dd < du or (dd == du and math.fmod(i10, 2.0) == 0.0)) else xu
    return -r if neg else r


def r_round(x, digits=0):
    """Vectorised R ``round(x, digits)``; ``digits`` may be a scalar or vector (recycled)."""
    xa = np.asarray(x, dtype=float)
    scalar = xa.ndim == 0
    xa = np.atleast_1d(xa)
    da = np.atleast_1d(np.asarray(digits, dtype=float))
    if len(da) == 1:
        da = np.repeat(da, len(xa))
    out = np.empty(len(xa))
    for i, (xv, dv) in enumerate(zip(xa, da)):
        if xv != xv or dv != dv:
            out[i] = float(xv) + float(dv)    # python float add: R's NA + x is silent, np.float64 add warns
        elif math.isinf(dv):
            out[i] = xv if dv > 0 else 0.0
        else:
            out[i] = _fround1(float(xv), int(math.floor(dv + 0.5)))
    return float(out[0]) if scalar else out


def rseq(frm, to, length):
    """R: ``seq(from, to, length=n)`` (seq.default)."""
    n1 = length - 1
    if length > 2:
        if frm == to:
            return np.full(length, float(frm))
        by = (to - frm) / n1
        return np.concatenate([[frm], frm + np.arange(1, n1) * by, [to]])
    return np.array([frm, to], dtype=float)[:length]


def dnorm(x, mu=0.0, sd=1.0):
    """R's dnorm() (nmath/dnorm.c), vectorised."""
    x = np.asarray(x, dtype=float)
    mu = np.asarray(mu, dtype=float)
    sd = np.asarray(sd, dtype=float)
    x, mu, sd = np.broadcast_arrays(x, mu, sd)
    out = np.empty(x.shape)
    M_1_SQRT_2PI = 0.398942280401432677939946059934
    with np.errstate(all="ignore"):
        for idx in np.ndindex(x.shape):
            xv, m, s = float(x[idx]), float(mu[idx]), float(sd[idx])
            if xv != xv or m != m or s != s:
                out[idx] = xv + m + s
                continue
            if s < 0:
                out[idx] = np.nan
                continue
            if math.isinf(s):
                out[idx] = 0.0
                continue
            if math.isinf(xv) and m == xv:
                out[idx] = np.nan
                continue
            if s == 0:
                out[idx] = math.inf if xv == m else 0.0
                continue
            z = abs((xv - m) / s)
            if math.isinf(z) or z >= 2 * math.sqrt(DBL_MAX):
                out[idx] = 0.0
            elif z < 5:
                out[idx] = M_1_SQRT_2PI * math.exp(-0.5 * z * z) / s
            elif z > math.sqrt(-2 * math.log(2) * (-1021 + 1 - 53)):
                out[idx] = 0.0
            else:
                x1 = math.ldexp(float(np.round(math.ldexp(z, 16))), -16)
                x2 = z - x1
                out[idx] = M_1_SQRT_2PI / s * (math.exp(-0.5 * x1 * x1) * math.exp((-0.5 * x2 - x1) * x2))
    return out


def pnorm(x):
    return _sp_special.ndtr(np.asarray(x, dtype=float))


def qnorm(p):
    return _sp_special.ndtri(np.asarray(p, dtype=float))


def plogis(x):
    return _sp_special.expit(np.asarray(x, dtype=float))


def qlogis(p):
    p = np.asarray(p, dtype=float)
    with np.errstate(all="ignore"):
        return np.log(p / (1.0 - p))


# -- optimize() (Brent_fmin) -------------------------------------------------

def brent_fmin(f, ax, bx, tol):
    """R-core ``Brent_fmin`` (src/appl/fmin.c): minimises ``f`` on [ax, bx]."""
    c = (3.0 - math.sqrt(5.0)) * 0.5
    eps = math.sqrt(DBL_EPSILON)
    a, b = ax, bx
    v = _fma(c, b - a, a)  # R is built with fused multiply-add (arm64); see PROVENANCE-helpers.md
    w = v
    x = v
    d = 0.0
    e = 0.0
    fx = f(x)
    fv = fx
    fw = fx
    tol3 = tol / 3.0
    while True:
        xm = (a + b) * 0.5
        tol1 = _fma(eps, abs(x), tol3)
        t2 = tol1 * 2.0
        if abs(x - xm) <= t2 - (b - a) * 0.5:
            break
        p = 0.0
        q = 0.0
        r = 0.0
        if abs(e) > tol1:
            r = (x - w) * (fx - fv)
            q = (x - v) * (fx - fw)
            p = _fma(x - v, q, -((x - w) * r))
            q = (q - r) * 2.0
            if q > 0.0:
                p = -p
            else:
                q = -q
            r = e
            e = d
        if abs(p) >= abs(q * 0.5 * r) or p <= q * (a - x) or p >= q * (b - x):
            e = (b - x) if x < xm else (a - x)
            d = c * e
        else:
            d = p / q
            u = x + d
            if u - a < t2 or b - u < t2:
                d = tol1
                if x >= xm:
                    d = -d
        if abs(d) >= tol1:
            u = x + d
        elif d > 0.0:
            u = x + tol1
        else:
            u = x - tol1
        fu = f(u)
        if fu <= fx:
            if u < x:
                b = x
            else:
                a = x
            v = w
            w = x
            x = u
            fv = fw
            fw = fx
            fx = fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v = w
                fv = fw
                w = u
                fw = fu
            elif fu <= fv or v == x or v == w:
                v = u
                fv = fu
    return x


def optimize_max(f, lower, upper, tol=DBL_EPSILON ** 0.25):
    """R: ``optimize(f, lower=, upper=, maximum=TRUE)$maximum`` (incl. NA/Inf -> DBL_MAX warning)."""

    def fneg(arg):
        v = -float(f(arg))
        if not math.isfinite(v):
            warnings.warn("NA/Inf replaced by maximum positive value", MetaforWarning, stacklevel=4)
            return DBL_MAX
        return v

    return brent_fmin(fneg, lower, upper, tol)


# -- uniroot() (R_zeroin2) -----------------------------------------------------

def zeroin2(f, ax, bx, fa, fb, tol, maxit):
    """R-core ``R_zeroin2``; returns ``(root, iterations)`` (iterations -1 = not converged)."""
    f64 = np.float64
    a, b = f64(ax), f64(bx)
    fa, fb = f64(fa), f64(fb)
    c, fc = a, fa
    maxit_left = maxit + 1
    EPS = DBL_EPSILON
    with np.errstate(all="ignore"):
        if fa == 0.0:
            return float(a), 0
        if fb == 0.0:
            return float(b), 0
        while maxit_left:
            maxit_left -= 1
            prev_step = b - a
            if abs(fc) < abs(fb):
                a = b
                b = c
                c = a
                fa = fb
                fb = fc
                fc = fa
            tol_act = _fma(2 * EPS, abs(b), tol / 2)
            new_step = (c - b) / 2
            if abs(new_step) <= tol_act or fb == 0.0:
                return float(b), maxit - maxit_left
            if abs(prev_step) >= tol_act and abs(fa) > abs(fb):
                cb = c - b
                if a == c:
                    t1 = fb / fa
                    p = cb * t1
                    q = 1.0 - t1
                else:
                    q = fa / fc
                    t1 = fb / fc
                    t2 = fb / fa
                    p = t2 * _fma(cb * q, q - t1, -((b - a) * (t1 - 1.0)))
                    q = (q - 1.0) * (t1 - 1.0) * (t2 - 1.0)
                if p > 0:
                    q = -q
                else:
                    p = -p
                if p < _fma(0.75 * cb, q, -(abs(tol_act * q) / 2)) and p < abs(prev_step * q / 2):
                    new_step = p / q
            if abs(new_step) < tol_act:
                new_step = tol_act if new_step > 0 else -tol_act
            a = b
            fa = fb
            b = b + new_step
            fb = f64(f(float(b)))
            if (fb > 0 and fc > 0) or (fb < 0 and fc < 0):
                c = a
                fc = fa
        return float(b), -1


def uniroot_root(f, lower, upper, tol=DBL_EPSILON ** 0.25, maxiter=1000):
    """R: ``uniroot(f, lower=, upper=)$root`` (errors as in R: caller catches -> NA)."""
    f_lower = f(lower)
    f_upper = f(upper)
    if f_lower != f_lower:
        raise ValueError("f.lower = f(lower) is NA")
    if f_upper != f_upper:
        raise ValueError("f.upper = f(upper) is NA")
    if f_lower * f_upper > 0:
        raise ValueError("f() values at end points not of opposite sign")

    def f2(x):
        v = float(f(x))
        if not math.isfinite(v):
            if v == -math.inf:
                warnings.warn("-Inf replaced by maximally negative value", MetaforWarning, stacklevel=4)
                return -DBL_MAX
            warnings.warn("NA/Inf replaced by maximum positive value", MetaforWarning, stacklevel=4)
            return DBL_MAX
        return v

    # R passes f.lower / f.upper on to zeroin2 as given, but the C code works on them as +-DBL_MAX when they are
    # infinite (reproduces R's iteration path, e.g. qlogis(0) = -Inf in transf.ilogit.mode)
    fl = DBL_MAX if f_lower == math.inf else (-DBL_MAX if f_lower == -math.inf else f_lower)
    fu = DBL_MAX if f_upper == math.inf else (-DBL_MAX if f_upper == -math.inf else f_upper)
    root, it = zeroin2(f2, lower, upper, fl, fu, tol, maxiter)
    if it < 0:
        warnings.warn(("_NOT_ converged in %d iteration%s" % (maxiter, "" if maxiter == 1 else "s")), MetaforWarning, stacklevel=3)
    return root


# -- integrate() (QUADPACK dqags / dqagi via scipy) ------------------------------

def r_integrate(f, lower, upper, subdivisions=100, rel_tol=DBL_EPSILON ** 0.25, abs_tol=None):
    """R: ``integrate(f, lower, upper)$value``; raises ``ValueError`` where R would stop()."""
    if abs_tol is None:
        abs_tol = rel_tol
    if lower != lower or upper != upper:
        raise ValueError("a limit is NA or NaN")

    def g(x):
        v = float(f(x))
        if not math.isfinite(v):
            raise ValueError("non-finite function value")
        return v

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = _sp_integrate.quad(g, lower, upper, epsabs=abs_tol, epsrel=rel_tol, limit=subdivisions,
                                 full_output=1)
    if len(res) > 3:  # ier != 0
        raise ValueError("integration failed: %s" % res[3])
    return res[0]


# -- optim(method = "BFGS") (vmmin + numerical gradient) -----------------------------

def optim_bfgs(fn, par, maxit=100, reltol=math.sqrt(DBL_EPSILON), abstol=-math.inf, ndeps=1e-3):
    """R: ``optim(par, fn, method="BFGS")`` with numerical gradient; returns the parameter vector.

    Raises ``ValueError`` where R raises (non-finite initial value / finite-difference value).
    """
    stepredn, acctol, reltest = 0.2, 0.0001, 10.0
    b = np.array(par, dtype=float)
    n = len(b)

    def fminfn(p):
        return float(fn(np.array(p)))

    def fmingr(p):
        df = np.empty(n)
        x = np.array(p)
        for i in range(n):
            x[i] = p[i] + ndeps
            val1 = fminfn(x)
            x[i] = p[i] - ndeps
            val2 = fminfn(x)
            df[i] = (val1 - val2) / (2 * ndeps)
            if not math.isfinite(df[i]):
                raise ValueError("non-finite finite-difference value [%d]" % (i + 1))
            x[i] = p[i]
        return df

    if maxit <= 0:
        return b
    t = np.zeros(n)
    X = np.zeros(n)
    c = np.zeros(n)
    B = np.zeros((n, n))
    f = fminfn(b)
    if not math.isfinite(f):
        raise ValueError("initial value in 'vmmin' is not finite")
    Fmin = f
    funcount = gradcount = 1
    g = fmingr(b)
    it = 1
    ilast = gradcount
    count = 0
    while True:
        if ilast == gradcount:
            B[:] = 0.0
            for i in range(n):
                B[i, i] = 1.0
        X[:] = b
        c[:] = g
        gradproj = 0.0
        for i in range(n):
            s = 0.0
            for j in range(i + 1):
                s = _fma(-B[i, j], g[j], s)
            for j in range(i + 1, n):
                s = _fma(-B[j, i], g[j], s)
            t[i] = s
            gradproj = _fma(s, g[i], gradproj)
        if gradproj < 0.0:
            steplength = 1.0
            accpoint = False
            while True:
                count = 0
                for i in range(n):
                    b[i] = _fma(steplength, t[i], X[i])
                    if reltest + X[i] == reltest + b[i]:
                        count += 1
                if count < n:
                    f = fminfn(b)
                    funcount += 1
                    accpoint = math.isfinite(f) and (f <= _fma(gradproj * steplength, acctol, Fmin))
                    if not accpoint:
                        steplength *= stepredn
                if count == n or accpoint:
                    break
            enough = (f > abstol) and abs(f - Fmin) > reltol * (abs(Fmin) + reltol)
            if not enough:
                count = n
                Fmin = f
            if count < n:
                Fmin = f
                g = fmingr(b)
                gradcount += 1
                it += 1
                D1 = 0.0
                for i in range(n):
                    t[i] = steplength * t[i]
                    c[i] = g[i] - c[i]
                    D1 = _fma(t[i], c[i], D1)
                if D1 > 0:
                    D2 = 0.0
                    for i in range(n):
                        s = 0.0
                        for j in range(i + 1):
                            s = _fma(B[i, j], c[j], s)
                        for j in range(i + 1, n):
                            s = _fma(B[j, i], c[j], s)
                        X[i] = s
                        D2 = _fma(s, c[i], D2)
                    D2 = 1.0 + D2 / D1
                    for i in range(n):
                        for j in range(i + 1):
                            B[i, j] += _fma(-t[i], X[j], _fma(D2 * t[i], t[j], -(X[i] * c[j]))) / D1
                else:
                    ilast = gradcount
            else:
                if ilast < gradcount:
                    count = 0
                    ilast = gradcount
        else:
            count = 0
            if ilast == gradcount:
                count = n
            else:
                ilast = gradcount
        if it >= maxit:
            break
        if gradcount - ilast > 2 * n:
            ilast = gradcount
        if not (count != n or ilast != gradcount):
            break
    return b


def optim_bfgs_blas(fn, par, maxit=100, reltol=math.sqrt(DBL_EPSILON), abstol=-math.inf, ndeps=1e-3):
    """R: ``optim(par, fn, method="BFGS")`` with the arithmetic of the Julia version (``_optim_bfgs``).

    Same algorithm as :func:`optim_bfgs`, but the inner products and ``B %*% v`` are fused multiply-add
    chains (as BLAS ``ddot``/``dgemv`` give) while the line-search step and the rank-2 update of ``B`` are
    plain (unfused) arithmetic.  This reproduces R's path for ``conv.2x2(method="optim")`` on the degenerate
    objective of case ``conv.2x2-diag-inconsistent-stats`` (the fully fused ``optim_bfgs`` does not).
    Returns the parameter vector.
    """
    stepredn, acctol, reltest = 0.2, 0.0001, 10.0
    b = np.array(par, dtype=float)
    n = len(b)

    def fminfn(p):
        return float(fn(np.array(p)))

    def fmingr(p):
        df = np.empty(n)
        x = np.array(p)
        for i in range(n):
            x[i] = p[i] + ndeps
            val1 = fminfn(x)
            x[i] = p[i] - ndeps
            val2 = fminfn(x)
            df[i] = (val1 - val2) / (2 * ndeps)
            if not math.isfinite(df[i]):
                raise ValueError("non-finite finite-difference value [%d]" % (i + 1))
            x[i] = p[i]
        return df

    def dot(u, v):
        s = 0.0
        for i in range(n):
            s = _fma(u[i], v[i], s)
        return s

    def gemv(M, v):
        return np.array([dot(M[i], v) for i in range(n)])

    if maxit <= 0:
        return b
    f = fminfn(b)
    if not math.isfinite(f):
        raise ValueError("initial value in 'vmmin' is not finite")
    Fmin = f
    gradcount = 1
    g = fmingr(b)
    it = 1
    ilast = gradcount
    B = np.eye(n)
    count = 0
    while True:
        if ilast == gradcount:
            B = np.eye(n)
        X = b.copy()
        c = g.copy()
        t = -gemv(B, g)
        gradproj = dot(t, g)
        if gradproj < 0.0:
            steplength = 1.0
            accpoint = False
            while True:
                b = X + steplength * t
                count = int(sum(reltest + X[i] == reltest + b[i] for i in range(n)))
                if count < n:
                    f = fminfn(b)
                    accpoint = math.isfinite(f) and (f <= Fmin + gradproj * steplength * acctol)
                    if not accpoint:
                        steplength *= stepredn
                if count == n or accpoint:
                    break
            enough = (f > abstol) and abs(f - Fmin) > reltol * (abs(Fmin) + reltol)
            if not enough:
                count = n
                Fmin = f
            if count < n:
                Fmin = f
                g = fmingr(b)
                gradcount += 1
                it += 1
                t = steplength * t
                c = g - c
                D1 = dot(t, c)
                if D1 > 0:
                    Xv = gemv(B, c)
                    D2 = 1.0 + dot(Xv, c) / D1
                    B = B + (D2 * np.outer(t, t) - np.outer(Xv, t) - np.outer(t, Xv)) / D1
                else:
                    ilast = gradcount
            else:
                if ilast < gradcount:
                    count = 0
                    ilast = gradcount
        else:
            count = 0
            if ilast == gradcount:
                count = n
            else:
                ilast = gradcount
        if it >= maxit:
            break
        if gradcount - ilast > 2 * n:
            ilast = gradcount
        if not (count != n or ilast != gradcount):
            break
    return b


# ---------------------------------------------------------------------------
# formatC(x, format = "f") and friends
# ---------------------------------------------------------------------------

def r_as_character_num(x):
    """R: ``as.character(<double>)`` (15 significant digits, fixed vs scientific by width)."""
    x = float(x)
    if x != x:
        return "NA"
    if math.isinf(x):
        return "Inf" if x > 0 else "-Inf"
    if x == 0:
        return "0"
    s = "%.15g" % x
    if "e" in s:
        m, e = s.split("e")
        sign = e[0]
        digits = e[1:].lstrip("0") or "0"
        e = sign + digits.rjust(2, "0")
        sci = m + "e" + e
        fixed = ("%.15f" % x).rstrip("0").rstrip(".") if abs(x) < 1e15 else None
        if fixed is not None and len(fixed) <= len(sci):
            return fixed
        return sci
    # fixed notation chosen by %g; compare with scientific width as R does
    m = ("%.14e" % x)
    mant, ex = m.split("e")
    mant = mant.rstrip("0").rstrip(".")
    sci = mant + "e" + ex[0] + ex[1:].lstrip("0").rjust(2, "0")
    return sci if len(sci) < len(s) else s


def _format_default_str(strs, width, left):
    w = max([width] + [len(s) for s in strs])
    return [s.ljust(w) if left else s.rjust(w) for s in strs]


def _drop0trailing(s):
    # prettyNum(drop0trailing = TRUE) on formatC output
    m = re.match(r"^(\s*)(.*?)(e[+-]?\d+)?$", s)
    pre, body, ex = m.group(1), m.group(2), m.group(3) or ""
    if "." in body:
        body = body.rstrip("0")
        if body.endswith("."):
            body = body[:-1]
    return pre + body + ex


def formatC_f(x, digits=None, width=None, flag="", drop0trailing=False):
    """R: ``formatC(x, format = "f", digits=, width=, flag=, drop0trailing=)`` for numeric ``x``.

    Returns a list of strings.  ``digits`` must be a scalar (R errors with 'the condition has
    length > 1' otherwise).  ``width=None`` reproduces R >= 4.x (width = digits + 1).
    """
    xa = np.atleast_1d(np.asarray(x, dtype=float))
    if not set(flag) <= set("0+- #'I"):
        raise ValueError("'flag' should contain only characters from [0+- #'I]")
    if digits is None:
        digits_v = 4.0
    else:
        dd = np.atleast_1d(np.asarray(digits, dtype=float))
        if len(dd) > 1:
            raise ValueError("the condition has length > 1")
        digits_v = float(dd[0])
        if digits_v != digits_v:
            raise ValueError("missing value where TRUE/FALSE needed")
    if len(xa) == 0:
        return []
    if digits_v < 0:
        digits_v = 6
    else:
        max_digits = math.ceil(-(-53 + -1022) / math.log2(10))  # ceiling(-(.Machine$double.neg.ulp.digits + .Machine$double.min.exp)/log2(10))
        if digits_v > max_digits:
            warnings.warn("'digits' reduced to %d" % max_digits, MetaforWarning, stacklevel=3)
            digits_v = max_digits
    dig = int(digits_v)
    if width is None:
        w = dig + 1
    elif width == 0:
        w = dig
    else:
        w = int(width)
    cflag = "".join(ch for ch in flag if ch in "0+- #")
    left = "-" in flag
    if w < 0:
        left = True
        w = -w
        cflag = cflag + "-"
    out = []
    spec_idx = []
    spec_str = []
    for i, v in enumerate(xa):
        if math.isfinite(v):
            out.append(("%" + cflag + "*.*f") % (w, dig, v))
        else:
            out.append(None)
            spec_idx.append(i)
            spec_str.append(("NA" if is_r_na(v) else "NaN") if v != v else ("Inf" if v > 0 else "-Inf"))
    if spec_idx:
        padded = _format_default_str(spec_str, w, left)
        for i, s in zip(spec_idx, padded):
            out[i] = s
    if drop0trailing:
        out = [_drop0trailing(s) for s in out]
    return out


def noquote_from(values, names=None, right=False):
    return RStrVec(values, names=names, noquote=True, right=right)


def _qt_upper_half(p, d):
    """Upper-tail t quantile for 0 < p <= 0.5 and finite df > 0: scipy's isf, then Newton steps on the (accurate) sf."""
    from scipy import stats as _st
    x = float(_st.t.isf(p, d))
    if not math.isfinite(x):
        return x
    for _ in range(3):
        dens = float(_st.t.pdf(x, d))
        if not dens > 0:
            break
        x += (float(_st.t.sf(x, d)) - p) / dens
    return x


def _qt_one(p, d, lower_tail):
    from scipy import stats as _st
    if math.isnan(p) or math.isnan(d) or d <= 0 or p < 0 or p > 1:
        return math.nan
    if math.isinf(d):
        return float(_st.norm.ppf(p) if lower_tail else _st.norm.isf(p))
    if p == 0:
        return -math.inf if lower_tail else math.inf
    if p == 1:
        return math.inf if lower_tail else -math.inf
    if p == 0.5:
        return 0.0
    # the upper quantile of the smaller tail, mirrored by symmetry
    small = p < 0.5
    q = _qt_upper_half(p if small else 1 - p, d)
    return (-q if lower_tail else q) if small else (q if lower_tail else -q)


def qt_exact(p, df, lower_tail=True):
    """R: ``qt(p, df, lower.tail = lower_tail)``, equal to R to about 1e-15 relative.

    scipy's ``t.isf``/``t.ppf`` are inexact (scipy 1.16: relative error up to 4.7e-11, worst near df = 100), which moves
    confidence limits and prediction bounds by more than the comparison tolerance; Newton steps on the accurate
    distribution function remove the error.  Scalar in, ``float`` out; otherwise broadcast arrays.  NaN for NaN
    arguments, ``df <= 0`` and ``p`` outside [0, 1]; ``df = inf`` is the normal quantile; p = 0/1 give +-inf."""
    pa, da = np.broadcast_arrays(np.asarray(p, dtype=float), np.asarray(df, dtype=float))
    if pa.ndim == 0:
        return _qt_one(float(pa), float(da), lower_tail)
    out = np.empty(pa.shape)
    for i, (pp, dd) in enumerate(zip(pa.ravel(), da.ravel())):
        out.flat[i] = _qt_one(float(pp), float(dd), lower_tail)
    return out
