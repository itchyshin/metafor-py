# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of escalc() from the R package 'metafor' 5.3-4 (escalc.r, pinned
# commit 0031b3e).  The computations, argument names, defaults and error
# messages follow the R source; original R code Copyright (C) Wolfgang
# Viechtbauer.  This version is distributed under the same licence
# (GPL-2.0-or-later).  See PROVENANCE.md and PROVENANCE-escalc.md for what
# is copied vs adapted.
"""escalc(): effect sizes and sampling variances for all 90 measure codes of metafor 5.3-4.

Missing values: R distinguishes ``NA`` from ``NaN`` and escalc() depends on it in places (a finite yi with
an NA vi is kept; a NaN in yi or vi wipes both).  ``NA`` below is R's ``NA_real_`` (a NaN with R's payload
1954); ``None`` in any input is converted to it, ``numpy.nan`` is R's ``NaN``.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.
"""

import copy
import functools
import math
import re
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._rhelp import RDataFrame, qt_exact as _qt_exact
from scipy import special, stats

from ._rtet import rtet as _rtet
from ._nmath_gamma import lgammafn as _lgammafn
from .transf import transf_rtoz

_R_MEASURES = (
    "RR OR PETO RD AS PHI ZPHI YUQ YUY RTET ZTET PBIT OR2D OR2DN OR2DL MPRD MPRR "
    "MPOR MPORC MPPETO MPORM IRR IRD IRSD MD POMPMD SMD SMDH SMD1 SMD1H ROM VR CVR "
    "RPB ZPB RBIS ZBIS D2OR D2ORN D2ORL COR UCOR ZCOR PCOR ZPCOR SPCOR ZSPCOR R2 ZR2 "
    "R2F ZR2F PR PLN PLO PRZ PAS PFT IR IRLN IRS IRFT MN POMPMN SMN MNLN SDLN CVLN MC "
    "POMPMC SMCC SMCR SMCRH SMCRP SMCRPH CLESCN AUCCN ROMC VRC CVRC ARAW AHW ABT REH "
    "CLES CLESN AUC AUCN HR HD GEN").split()
_VTYPES = {"UB", "LS", "LS2", "LS3", "HO", "ST", "CS", "AV", "AV2", "AVHO", "H0", "H0a", "H0b", "MAX"}

_BIN = {"RR", "OR", "RD", "AS", "PETO", "PHI", "ZPHI", "YUQ", "YUY", "RTET", "ZTET", "PBIT", "OR2D", "OR2DN",
        "OR2DL", "MPRD", "MPRR", "MPOR", "MPORC", "MPPETO", "MPORM"}
_INC2 = {"IRR", "IRD", "IRSD"}
_CONT = {"MD", "POMPMD", "SMD", "SMDH", "SMD1", "SMD1H", "ROM", "RPB", "ZPB", "RBIS", "ZBIS", "D2OR", "D2ORN",
         "D2ORL", "VR", "CVR"}
_CLES = {"CLES", "AUC"}
_CLESN = {"CLESN", "AUCN"}
_COR = {"COR", "UCOR", "ZCOR"}
_PCOR = {"PCOR", "ZPCOR", "SPCOR", "ZSPCOR"}
_R2 = {"R2", "ZR2", "R2F", "ZR2F"}
_PROP = {"PR", "PLN", "PLO", "PRZ", "PAS", "PFT"}
_RATE = {"IR", "IRLN", "IRS", "IRFT"}
_MEAN = {"MN", "POMPMN", "SMN", "MNLN", "SDLN", "CVLN"}
_CHG = {"MC", "POMPMC", "SMCC", "SMCR", "SMCRH", "SMCRP", "SMCRPH", "CLESCN", "AUCCN", "ROMC", "VRC", "CVRC"}
_ALPHA = {"ARAW", "AHW", "ABT"}
IMPLEMENTED = (_BIN | _INC2 | _CONT | _CLES | _CLESN | _COR | _PCOR | _R2 | _PROP | _RATE | _MEAN | _CHG
               | _ALPHA | {"REH", "GEN", "HR", "HD"})

# R's NA_real_: a NaN whose low word is 1954 (R_IsNA)
_NA_BITS = np.array([0x7FF00000000007A2], dtype=np.uint64)


class _NAType(np.float64):
    """R's NA_real_ as a float64 (payload 1954).  As in R, a comparison with NA is NA (``NA == 1`` and ``NA == NA``
    give NA), and NA has no truth value (R: ``if (NA)`` stops: "missing value where TRUE/FALSE needed").  Arithmetic
    is float64 arithmetic and gives a plain ``numpy.float64`` NA; in arrays NA is an ordinary float64 element."""

    def __new__(cls):
        return np.float64.__new__(cls, _NA_BITS.view(np.float64)[0])

    def __reduce__(self):
        return (_NAType, ())

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    def __bool__(self):
        raise TypeError("missing value where TRUE/FALSE needed (R's NA has no truth value)")

    def __hash__(self):
        return np.float64.__hash__(self)


def _na_cmp(name):
    base = getattr(np.float64, name)

    def f(self, other):
        if isinstance(other, (int, float, np.number, np.bool_)):
            return NA
        return base(self, other)   # arrays and other objects: numpy's elementwise rules
    f.__name__ = name
    return f


for _n in ("__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__"):
    setattr(_NAType, _n, _na_cmp(_n))

NA = _NAType()


def _isna_payload(x):
    """True where x is R's NA (as opposed to NaN)."""
    x = np.ascontiguousarray(np.asarray(x, dtype=float))
    return np.isnan(x) & ((x.view(np.uint64) & np.uint64(0xFFFFFFFF)) == np.uint64(1954))


def _isNaN(x):
    """R: is.nan(x) -- NaN but not NA."""
    x = np.asarray(x, dtype=float)
    return np.isnan(x) & ~_isna_payload(x)


def _na_full(k):
    return np.full(k, NA)


def _keepna(res, *inputs):
    """scipy returns a default NaN for NaN input; R's NA must stay NA (e.g. pnorm(NA) is NA)."""
    res = np.array(res, dtype=float, copy=True)
    flag = np.zeros(res.shape, dtype=bool)
    for x in inputs:
        flag = flag | _isna_payload(np.broadcast_to(np.asarray(x, dtype=float), res.shape))
    res[np.isnan(res) & flag] = NA
    return res


def _ndtr(x):
    x = np.asarray(x, dtype=float)
    return _keepna(special.ndtr(x), x)


def _ndtri(x):
    x = np.asarray(x, dtype=float)
    return _keepna(special.ndtri(x), x)


# ---------------------------------------------------------------------------
# helpers (R: .getx, replmiss, .expand1, .wmean, .Fcalc, .convp2t, cmicalc, .chksubset, ...)
# ---------------------------------------------------------------------------

class _Frame:
    """Normalised data frame: ordered columns (numpy arrays), row names, object and column attributes."""

    def __init__(self, cols, row_names=None, attrs=None, col_attrs=None, levels=None):
        self.levels = dict(levels or {})   # column name -> factor levels
        self.cols = dict(cols)
        n = len(next(iter(self.cols.values()))) if self.cols else 0
        self.row_names = list(row_names) if row_names is not None else [str(i + 1) for i in range(n)]
        self.attrs = dict(attrs or {})
        self.col_attrs = {k: dict(v) for k, v in (col_attrs or {}).items()}

    @property
    def nrow(self):
        return len(self.row_names)

    def subset(self, mask):
        idx = np.flatnonzero(mask)
        k = len(mask)
        cols = {n: np.asarray(v)[idx] for n, v in self.cols.items()}
        cattrs = {}
        for n, d in self.col_attrs.items():
            if n not in (self.attrs.get("yi.names") or []):
                continue                    # R: only `[.escalc` carries attributes along, for the yi variables
            cattrs[n] = {a: (np.asarray(x)[idx] if hasattr(x, "__len__") and not isinstance(x, str) and len(x) == k else x)
                         for a, x in d.items()}
        return _Frame(cols, [self.row_names[i] for i in idx], self.attrs, cattrs, self.levels)

    def copy(self):
        return _Frame({n: np.array(v, copy=True) for n, v in self.cols.items()}, self.row_names, self.attrs,
                      self.col_attrs, self.levels)


def _is_num_scalar(x):
    return isinstance(x, (int, float, np.integer, np.floating)) and not isinstance(x, (bool, np.bool_))


def _to_array(v):
    """list / ndarray / pandas-like -> 1-d numpy array (numbers -> float64 with NA for None, else object)."""
    if hasattr(v, "to_numpy") and not isinstance(v, np.ndarray):
        v = v.to_numpy()
    if isinstance(v, np.ndarray):
        if v.dtype == object:
            if all(x is None or _is_num_scalar(x) for x in v):
                return np.array([NA if x is None else x for x in v], dtype=float)
            return v
        return v
    if isinstance(v, (list, tuple)):
        v = list(v)
        if all(x is None or _is_num_scalar(x) for x in v):
            return np.array([NA if x is None else x for x in v], dtype=float)
        if all(isinstance(x, (bool, np.bool_)) for x in v):
            return np.array(v, dtype=bool)
        return np.array(v, dtype=object)
    if isinstance(v, (bool, np.bool_)):
        return np.array([v], dtype=bool)
    if _is_num_scalar(v):
        return np.array([v], dtype=float)
    return np.array([v], dtype=object)


def _only_none(v):
    """True when every element of a data column is None or pandas' NA (R's logical NA), as opposed to NaN or a number.
    A column of the pandas string dtype is R's character vector, also when all of it is missing."""
    if str(getattr(v, "dtype", "")).startswith("str"):
        return False
    if hasattr(v, "to_numpy") and not isinstance(v, np.ndarray):
        v = v.to_numpy()
    if isinstance(v, np.ndarray):
        return v.dtype == object and all(x is None or type(x).__name__ == "NAType" for x in v.ravel())
    return isinstance(v, (list, tuple)) and all(x is None or type(x).__name__ == "NAType" for x in v)


def _make_frame(data):
    """Turn the ``data`` argument (dict, Escalc, pandas-like, 2-d ndarray) into a _Frame."""
    if data is None:
        return None
    if isinstance(data, _Frame):
        return data
    if isinstance(data, Escalc):
        meta = getattr(data, "_meta", None)
        lv = dict(getattr(data, "_factor_levels", {}))
        if meta is not None:
            lv.update({n: l for n, l in zip(meta.names, meta.levels) if l is not None})
        return _Frame({n: data[n] for n in data.keys()}, data.row_names, data.attrs, copy.deepcopy(data.col_attrs),
                      {n: copy.copy(l) for n, l in lv.items()})
    if isinstance(getattr(data, "attrs", None), dict) and hasattr(data, "iloc") and "metafor.escalc" in data.attrs \
            and data.columns.is_unique:
        # a bundled escalc data set from load_dataset(): the attributes of the object and of its yi columns
        from .escalc_methods import _public_cattrs, _table_pandas
        t = _table_pandas(data)
        fr = _make_frame({n: data[n] for n in data.columns})
        return _Frame(fr.cols, t.rn, t.attrs, _public_cattrs(t), fr.levels)
    if isinstance(data, np.ndarray) and data.ndim == 2:
        return _Frame({"X%d" % (j + 1): data[:, j] for j in range(data.shape[1])})
    if isinstance(data, dict) or hasattr(data, "columns") or hasattr(data, "keys"):
        names = list(data.columns) if hasattr(data, "columns") else list(data.keys())
        cols, levels, cattrs = {}, {}, {}
        values = None
        if len(set(names)) != len(names):      # R: data.frame(data) makes repeated names unique (study, study.1)
            from .reshape import RFrame, _make_unique as _uniq
            values = data._cols if isinstance(data, RFrame) else [data.iloc[:, j] for j in range(len(names))]
            names = _uniq([str(n) for n in names], ".")
        for j, n in enumerate(names):
            v = data[n] if values is None else values[j]
            if isinstance(v, np.ndarray) and getattr(v, "attrs", None):
                cattrs[str(n)] = dict(v.attrs)
            lv = getattr(v, "levels", None)
            if lv is not None and hasattr(v, "codes"):   # the port's Factor / RFactor
                from .formula_utils import _OrderedLevels
                levels[str(n)] = _OrderedLevels(lv) if getattr(v, "ordered", False) else list(lv)
                v = np.array([None if c < 0 else lv[c] for c in v.codes], dtype=object)
            else:
                if getattr(getattr(v, "dtype", None), "categories", None) is not None:   # pandas categorical
                    from .formula_utils import categorical_column
                    v, levels[str(n)] = categorical_column(v)
            arr = _to_array(v)
            if arr.dtype.kind in "fO" and arr.size and _only_none(v):
                arr = np.full(arr.size, None, dtype=object)   # R: a column of NA only is logical, not numeric (class(c(NA, NA)))
            cols[str(n)] = arr
        rn, attrs = None, None
        if isinstance(getattr(data, "col_attrs", None), dict):   # RDataFrame, RFrame
            attrs, rn = data.attrs, data.row_names
            cattrs.update(copy.deepcopy(data.col_attrs))
        from ._rhelp import is_default_index, pandas_row_names
        if hasattr(data, "index") and not is_default_index(data.index):
            try:
                rn = pandas_row_names(data)
            except TypeError:
                rn = None
        return _Frame(cols, rn, attrs, cattrs, levels)
    raise ValueError("Cannot interpret the 'data' argument.")


def _is_numeric(arr):
    """R: .is.numeric(): numeric, or all NA."""
    if arr.size == 0:
        return True
    if arr.dtype.kind in "fiu":
        return True
    if arr.dtype == object:
        return all(x is None or (isinstance(x, float) and math.isnan(x)) for x in arr)
    return False


def _getx(name, val, frame, checknumeric=True):
    """R: .getx(): a float array or None; strings are looked up in the data frame."""
    if val is None:
        return None
    if isinstance(val, str):
        if frame is None or val not in frame.cols:
            raise ValueError("Cannot find the object/variable ('%s') specified for the '%s' argument." % (val, name))
        val = frame.cols[val]
    arr = _to_array(val)
    if checknumeric and not _is_numeric(arr):
        raise ValueError("The object/variable specified for the '%s' argument is not numeric." % name)
    if arr.dtype.kind in "fiu":
        return np.array(arr, dtype=float, copy=True)
    return np.full(arr.shape, NA)


def _getany(name, val, frame):
    """.getx() without the numeric check (slab, subset, include, flip)."""
    if val is None:
        return None
    if isinstance(val, str) and frame is not None and val in frame.cols:
        return frame.cols[val]
    return val


def _equal_length(*arrs):
    ks = {len(a) for a in arrs if a is not None and len(a) > 0}
    return len(ks) <= 1


def _all_specified(*arrs):
    return all(a is not None and len(a) > 0 for a in arrs)


def _expand1(x, k):
    if x is None:
        return None
    x = np.atleast_1d(x)
    return np.repeat(x, k) if len(x) == 1 else x


def _maxlen(*arrs):
    return max([0] + [len(a) for a in arrs if a is not None])


def _replmiss(x, y):
    """R: replmiss(x, y) (fill the NAs of x with the corresponding elements of y)."""
    if y is None or len(y) == 0:
        return x
    y = np.atleast_1d(y).astype(float)
    x = _na_full(len(y)) if (x is None or len(x) == 0) else np.array(x, dtype=float, copy=True)
    y = _expand1(y, len(x))
    if len(x) != len(y):
        raise ValueError("Length of 'x' and 'y' are not the same.")
    m = np.isnan(x)
    x[m] = y[m]
    return x


def _wmean(x, w):
    """R: .wmean(x, w, na.rm=TRUE)."""
    m = ~(np.isnan(x) | np.isnan(w))
    return np.sum(x[m] * w[m]) / np.sum(w[m])


def _anyt(x):
    """R: any(x, na.rm=TRUE) for a boolean array whose NA comparisons are already False."""
    return bool(np.any(x))


def _fcalc(a, b, g, x):
    """Gaussian hypergeometric 2F1 (R: .Fcalc via gsl); NA unless g > a+b."""
    g, x = np.broadcast_arrays(np.atleast_1d(g).astype(float), np.atleast_1d(x).astype(float))
    ok = ~np.isnan(g) & ~np.isnan(x) & (g > (a + b))
    res = _na_full(g.shape)
    res[ok] = special.hyp2f1(a, b, g[ok], x[ok])
    for i in np.flatnonzero(ok & np.isnan(res)):  # scipy gives nan for some large c: sum the series directly
        res[i] = _hyp2f1_series(a, b, float(g[i]), float(x[i]))
    return res


def _hyp2f1_series(a, b, c, x):
    if x == 1.0:  # Gauss's theorem
        return math.exp(special.gammaln(c) + special.gammaln(c - a - b) - special.gammaln(c - a) - special.gammaln(c - b))
    term = total = 1.0
    for n in range(2000000):
        term *= (a + n) * (b + n) / ((c + n) * (n + 1)) * x
        total += term
        if abs(term) < 1e-17 * abs(total):
            break
    return total


def _convp2t(pval, df):
    if pval is None or df is None:
        return None
    df = np.where(df < 1, NA, df)
    pval = np.where(np.abs(pval) > 1, NA, pval)
    return _keepna(np.sign(pval) * _qt_exact(np.abs(pval) / 2, df, lower_tail=False), pval, df)


def _convp2f(pval, df1, df2):
    if pval is None:
        return None
    df1 = np.where(df1 < 1, NA, df1)
    df2 = np.where(df2 < 1, NA, df2)
    pval = np.where(pval < 0, NA, pval)
    pval = np.where(pval > 1, NA, pval)
    return _keepna(stats.f.isf(pval, df1, df2), pval, df1, df2)


_SQRT_DBL_EPS = 1.4901161193847656e-08   # sqrt(DBL_EPSILON)


def _cmicalc(mi, method=True):
    """R: cmicalc(); ``method`` is TRUE/FALSE or (partially matched) 'exact' / 'approx'."""
    if isinstance(method, (bool, np.bool_)) or method is None:
        method = "exact" if (method is True or method is np.True_) else "none"
    else:
        opts = ["exact", "approx"]
        s = str(method)
        hit = [s] if s in opts else ([o for o in opts if o.startswith(s)] if s != "" else [])
        if len(hit) != 1:
            raise ValueError("Correction method must be either 'exact' or 'approx'.")
        method = hit[0]
    mi = np.asarray(mi, dtype=float)
    if method == "none":
        return np.ones(mi.shape)
    with np.errstate(all="ignore"):
        if method == "exact":
            # R: exp(lgamma(mi/2) - log(sqrt(mi/2)) - lgamma((mi-1)/2)) with R's lgammafn() (nmath, fused multiply-adds
            # where R's build fuses them) and R's exp(), which gives 1 + x for |x| <= sqrt(DBL_EPSILON).  For large mi
            # the two lgamma terms cancel, so a 1-ulp difference in either (as scipy's gammaln gives) shows in cmi.
            def _one(m):
                if not m > 1:
                    return math.nan     # set to NA below, as R's ifelse(mi <= 1, NA, ...)
                z = _lgammafn(m / 2) - math.log(math.sqrt(m / 2)) - _lgammafn((m - 1) / 2)
                return 1.0 + z if abs(z) <= _SQRT_DBL_EPS else math.exp(z)
            cmi = np.array([_one(float(m)) for m in mi.ravel()], dtype=float).reshape(mi.shape)
        else:
            cmi = 1 - 3 / (4 * mi - 1)
    return np.where(mi <= 1, NA, cmi)


def _vlist(vtype):
    """vtype argument -> list of str / None (None = NA)."""
    if vtype is None:
        return [None]
    if isinstance(vtype, str):
        return [vtype]
    if isinstance(vtype, np.ndarray):
        vtype = vtype.tolist()
    if not isinstance(vtype, (list, tuple)):
        return [None]
    return [x if isinstance(x, str) else None for x in list(vtype)]


def _vtp(vtype, k, allowed, msg):
    """R: vtype <- .expand1(vtype, k); stop unless all vtype in allowed; then ``vtype[i]`` for i in 1..k."""
    v = _vlist(vtype)
    if len(v) == 1:
        v = v * k
    if not all(x in allowed for x in v):
        raise ValueError(msg)
    if len(v) < k:  # vtype[i] is NA for i > length(vtype): if (NA == "LS") fails
        raise ValueError("missing value where TRUE/FALSE needed")
    return np.array(v[:k], dtype=object)


def _vsel(vt, **forms):
    """Element-wise selection of the variance formula named by vtype[i] (R: the for-loop over i)."""
    out = _na_full(len(vt))
    for name, val in forms.items():
        out = np.where(vt == name, val, out)
    return out


def _need(msg_args, *arrs):
    if not _all_specified(*arrs):
        raise ValueError("Cannot compute outcomes. Check that all of the required information is specified\n"
                         "  via the appropriate arguments (i.e., %s)." % msg_args)


def _same_len(*arrs):
    if not _equal_length(*arrs):
        raise ValueError("Supplied data vectors are not all of the same length.")


def _chksubset(x, k, argname, stoponk0=True):
    """R: .chksubset(); the shared helper in _rhelp (1-based numbers, negative drops, boolean masks)."""
    from ._rhelp import chksubset
    return chksubset(x, k, argname, stoponk0=stoponk0)


def _getsubset(x, subset, name="x"):
    """R: .getsubset() for vectors."""
    if x is None or subset is None:
        return x
    if len(x) != len(subset):
        raise ValueError("Element '%s' is not of length %d." % (name, len(subset)))
    return np.asarray(x)[subset]


def _prep(o, k_all, **arrs):
    """Apply o.subset (R: ``if (!is.null(subset)) { subset <- .chksubset(...); x <- .getsubset(x, subset) }``)."""
    subset = None
    if o.subset is not None:
        subset = _chksubset(o.subset, k_all, "subset")
        arrs = {n: _getsubset(x, subset, n) for n, x in arrs.items()}
    return subset, arrs


def _make_unique(x):
    x = [str(v) for v in x]
    for u in dict.fromkeys(x):
        idx = [i for i, v in enumerate(x) if v == u]
        if len(idx) == 1:
            continue
        for j, i in enumerate(idx):
            x[i] = "%s.%d" % (u, j + 1)
    return x


_R_RESERVED = {"if", "else", "repeat", "while", "function", "for", "next", "break", "TRUE", "FALSE", "NULL", "Inf",
               "NaN", "NA", "NA_integer_", "NA_real_", "NA_character_", "in"}


def _make_names(names, unique=True):
    """R: make.names(names, unique=TRUE)."""
    out = []
    for n in names:
        n = re.sub(r"[^A-Za-z0-9._]", ".", str(n))
        if n == "" or not re.match(r"^([A-Za-z]|\.(?![0-9]))", n):
            n = "X" + n
        if n in _R_RESERVED:
            n = n + "."
        out.append(n)
    if unique:
        seen = {}
        res = []
        used = set(out)
        for n in out:
            if n in seen:
                i = seen[n]
                while True:
                    cand = "%s.%d" % (n, i)
                    i += 1
                    if cand not in used:
                        break
                seen[n] = i
                used.add(cand)
                res.append(cand)
            else:
                seen[n] = 1
                res.append(n)
        out = res
    return out


# ---------------------------------------------------------------------------
# result container
# ---------------------------------------------------------------------------

_DIGIT_NAMES = ["est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het"]


class Escalc(RDataFrame):
    """Result of escalc(): an ordered set of named numpy columns including the 'yi' and 'vi' columns.

    R: ``class(x)`` is ``c("escalc", "data.frame")``, so the class derives from the data-frame container
    (``RDataFrame``), whose ``cls`` vector it carries.  R's ``data.frame`` of class ``escalc`` is modelled as:
      * ``_cols``: ordered mapping column name -> numpy array (``obj[name]``, ``obj.keys()``);
      * ``row_names``: list of str;
      * ``col_attrs``: per-column attributes (the yi column carries ``ni``, ``measure`` and optionally ``slab``);
      * ``attrs``: object attributes (``digits`` (dict), ``yi.names``, ``vi.names`` and, if present, ``sei.names``,
        ``zi.names``, ``pval.names``, ``ci.lb.names``, ``ci.ub.names``).
    Not a pandas DataFrame subclass; ``pandas.DataFrame(obj.to_dict())`` converts.
    """

    cls = ["escalc", "data.frame"]       # R: class(x); read by RDataFrame.copy() and the helpers that take a data frame

    def __init__(self, columns, measure=None, ni=None, yi_name="yi", vi_name="vi", row_names=None, attrs=None,
                 col_attrs=None, slab=None):
        self._cols = dict(columns)
        n = len(next(iter(self._cols.values()))) if self._cols else 0
        self.row_names = [str(r) for r in row_names] if row_names is not None else [str(i + 1) for i in range(n)]
        self.attrs = dict(attrs or {})
        self.col_attrs = {k: dict(v) for k, v in (col_attrs or {}).items()}
        self.yi_name = yi_name
        self.vi_name = vi_name
        if measure is not None:
            self.measure = measure
        if ni is not None:
            self.ni = ni
        if slab is not None:
            self.slab = slab

    def _yattr(self, key, default=None):
        return self.col_attrs.get(self.yi_name, {}).get(key, default)

    def _set_yattr(self, key, value):
        d = self.col_attrs.setdefault(self.yi_name, {})
        if value is None:
            d.pop(key, None)
        else:
            d[key] = value
        meta = self.__dict__.get("_meta")     # the table behind the object (escalc_methods) holds the same attributes
        if meta is not None and self.yi_name in meta.names:
            from .escalc_methods import _table_cattrs
            meta.cattrs[meta.col(self.yi_name)] = _table_cattrs(d)

    measure = property(lambda s: s._yattr("measure"), lambda s, v: s._set_yattr("measure", v))
    ni = property(lambda s: s._yattr("ni"), lambda s, v: s._set_yattr("ni", v))
    slab = property(lambda s: s._yattr("slab"), lambda s, v: s._set_yattr("slab", v))

    @property
    def digits(self):
        return self.attrs.get("digits")

    @property
    def yi(self):
        """R: x$yi, the effect sizes with their attributes ('measure', 'ni', 'slab'), which rma() reads."""
        return self[self.yi_name]

    @property
    def vi(self):
        return self._cols[self.vi_name]

    def __getitem__(self, key):
        return self._cols[key]

    def __setitem__(self, key, value):
        self._cols[key] = np.asarray(value)

    def __contains__(self, key):
        return key in self._cols

    def __len__(self):
        return len(self.row_names)

    def keys(self):
        return list(self._cols)

    def copy(self):
        """An independent copy with all attributes (R: ``y <- x``), again an escalc object."""
        from .escalc_methods import copy_escalc
        return copy_escalc(self)

    def head(self, n=6):
        """First ``n`` rows. R has no ``head.escalc``: ``head()`` comes from ``data.frame``, so this method
        belongs to the class and is not one of those that ``register_escalc_methods`` adds."""
        from .escalc_methods import head_escalc
        return head_escalc(self, n)

    @property
    def columns(self):
        return self.keys()

    def to_dict(self):
        return dict(self._cols)

    # R: an escalc object is a data frame; these make it usable where Python code expects one
    def values(self):
        return list(self._cols.values())

    def items(self):
        return list(self._cols.items())

    @property
    def index(self):
        """The row names (R: rownames(x))."""
        return list(self.row_names)

    def __iter__(self):
        """One dict per row (column name -> value), so ``pandas.DataFrame(x)`` gives the data frame."""
        names = list(self._cols)
        cols = [np.asarray(self._cols[n]) for n in names]
        for i in range(len(self)):
            yield {n: c[i] for n, c in zip(names, cols)}

    def __getattr__(self, name):
        """R: x$name -- a column by attribute access (properties such as yi, vi, measure, ni come first)."""
        if not name.startswith("_"):
            cols = self.__dict__.get("_cols")
            if cols is not None and name in cols:
                return cols[name]
        raise AttributeError("'Escalc' object has no attribute or column '%s'" % name)

    def to_pandas(self):
        """R: as.data.frame(x) -- a pandas DataFrame (row names become the index unless they are 1, ..., k)."""
        import pandas as pd
        df = pd.DataFrame({n: np.asarray(v) for n, v in self._cols.items()})
        if self.row_names != [str(i + 1) for i in range(len(self))]:
            df.index = list(self.row_names)
        return df

    def format(self, digits=None):
        """Text that R's print.escalc() would write (ends with a blank line)."""
        from ._print import render_escalc
        return render_escalc(self, digits)

    def print(self, digits=None, file=None):
        import sys
        (file or sys.stdout).write(self.format(digits))

    def __str__(self):
        return self.format()[:-1]

    def head(self, n=6):
        """R: head(<escalc>) -- the first n rows (all attributes kept)."""
        k = len(self)
        cattrs = {c: {a: (np.array(x)[:n] if hasattr(x, "__len__") and not isinstance(x, str) and len(x) == k else x)
                      for a, x in d.items()} for c, d in self.col_attrs.items()}
        out = Escalc({c: v[:n].copy() for c, v in self._cols.items()}, yi_name=self.yi_name, vi_name=self.vi_name,
                     row_names=self.row_names[:n], attrs=copy.deepcopy(self.attrs), col_attrs=cattrs)
        levels = dict(getattr(self, "_factor_levels", {}))
        meta = getattr(self, "_meta", None)
        if meta is not None:
            levels.update({c: l for c, l in zip(meta.names, meta.levels) if l is not None})
        if levels:
            out._factor_levels = levels
        return out

    __repr__ = __str__

    # stubs for the R methods generated for class 'escalc' (methods.escalc.Rd); implemented elsewhere
    def _stub(self, *a, **k):
        raise NotImplementedError("Not implemented (outside this module).")

    aggregate = summary = rbind = cbind = _stub


# ---------------------------------------------------------------------------
# .set.digits, .chkyisize
# ---------------------------------------------------------------------------

def _set_digits(digits):
    res = {n: 4 for n in _DIGIT_NAMES}
    if digits is not None:
        if isinstance(digits, dict):
            for key, val in digits.items():
                hit = [n for n in _DIGIT_NAMES if n == key] or [n for n in _DIGIT_NAMES if n.startswith(key)]
                if len(hit) >= 1 and (key in _DIGIT_NAMES or len(hit) == 1):
                    v = val[0] if isinstance(val, (list, tuple, np.ndarray)) else val
                    res[hit[0]] = v
        else:
            d = digits[0] if isinstance(digits, (list, tuple, np.ndarray)) else digits
            res = {n: d for n in _DIGIT_NAMES}
    if res["pval"] <= 1:  # p-values are always given to at least 2 digits
        res["pval"] = 2
    return res


_YICHECKS = []  # R: .metafor$yichecks (yi vectors for which the size warning was already issued)


def _rnum(x):
    return ("%d" % x) if float(x) == int(x) else ("%.15g" % x)


def _chkyisize(yi, measure, cutoff):
    if cutoff is None:
        cutoff = np.nan
        addtxt = "Maybe SEs were used in place of SDs to compute them?" if measure in ("SMD", "SMDH", "SMD1", "SMD1H") else None
        have_addtxt = True
        if addtxt is not None:
            cutoff = 2.0
    else:
        have_addtxt = False  # R: 'addtxt' is only defined when cutoff is NULL (upstream bug, reproduced)
        if np.ndim(cutoff) != 0 and len(cutoff) != 1:
            raise ValueError("Argument 'cutoff' must specify a single value.")
        cutoff = np.atleast_1d(cutoff)[0]
        if isinstance(cutoff, (str, bool, np.bool_)):
            raise ValueError("Argument 'cutoff' must be numeric.")
        cutoff = np.nan if cutoff is None else abs(float(cutoff))
        addtxt = None
    sig = np.asarray(yi, dtype=float).tobytes()
    if sig not in _YICHECKS and not np.isnan(cutoff):
        if np.any(np.abs(yi[~np.isnan(yi)]) > cutoff):
            if not have_addtxt:
                raise ValueError("object 'addtxt' not found")
            txt = "One or more %s values are unusually large (i.e., abs(yi) > %s)." % (measure, _rnum(cutoff))
            if addtxt is not None:
                txt = txt + "\n" + addtxt
            warnings.warn(txt, MetaforWarning)
            _YICHECKS.insert(0, sig)
            del _YICHECKS[100:]


# ---------------------------------------------------------------------------
# escalc
# ---------------------------------------------------------------------------

class _O:
    """Options bundle."""


def _isTRUE(x):
    return x is True or x is np.True_


def _quiet_fp(fn):
    """R gives no floating-point warnings: Inf/NaN results are handled (and reported) by escalc itself."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        with np.errstate(all="ignore"):
            return fn(*args, **kwargs)
    return wrapper


@_quiet_fp
def escalc(measure=None, ai=None, bi=None, ci=None, di=None, n1i=None, n2i=None, x1i=None, x2i=None, t1i=None,
           t2i=None, m1i=None, m2i=None, sd1i=None, sd2i=None, xi=None, mi=None, ri=None, ti=None, fi=None, pi=None,
           sdi=None, r2i=None, mini=None, maxi=None, ni=None, yi=None, vi=None, sei=None, data=None, slab=None,
           flip=None, subset=None, include=None, add=None, to="only0", drop00=False, vtype="LS", correct=True,
           cutoff=None, var_names=("yi", "vi"), add_measure=False, append=True, replace=True, digits=None, **kwargs):
    """Calculate effect sizes and sampling variances.

    Computes one of 90 effect size or outcome measures commonly used in meta-analysis, together with
    the corresponding sampling variances (R: ``escalc()``). The measure is chosen with ``measure``;
    the input arguments (``ai`` to ``ni``) that are needed depend on the measure (see Notes). The
    result is an :class:`~metafor.escalc.Escalc` object that holds the estimates and sampling
    variances (by default in columns ``yi`` and ``vi``), optionally appended to the data supplied
    via ``data``. The object can be passed to :func:`~metafor.rma_uni` and other model-fitting
    functions.

    Measures fall into four groups: (1) contrasts of two independent groups, (2) measures of the
    association between two variables, (3) characteristics of a single group, and (4) change within
    a group or differences between matched samples. Within these, the response variable can be
    quantitative, binary, a count of events per unit time, or a mix.

    Parameters
    ----------
    measure : str
        Code of the effect size or outcome measure, for example ``"SMD"``, ``"ZCOR"``, ``"OR"``
        (see Notes for the codes and the inputs they need). Use ``"GEN"`` to wrap estimates that
        were already computed (via ``yi`` and ``vi`` or ``sei``). If None and ``yi`` is given,
        ``"GEN"`` is assumed.
    ai, bi, ci, di : array_like or str, optional
        Frequencies of a 2 x 2 table (upper left, upper right, lower left, lower right cell). For
        some measures ``ai`` is a CLES/AUC or alpha value and ``di`` a standardized mean difference.
    n1i, n2i : array_like or str, optional
        Group sizes or row totals (first and second group or row).
    x1i, x2i : array_like or str, optional
        Numbers of events (first and second group).
    t1i, t2i : array_like or str, optional
        Total person-times (first and second group).
    m1i, m2i : array_like or str, optional
        Means (first and second group or time point).
    sd1i, sd2i : array_like or str, optional
        Standard deviations (first and second group or time point).
    xi : array_like or str, optional
        Frequencies of the event of interest.
    mi : array_like or str, optional
        Frequencies of the complement of the event, group means, numbers of predictors or numbers of
        items, depending on the measure.
    ri : array_like or str, optional
        Raw correlation coefficients (or correlations between the two time points for
        change measures).
    ti : array_like or str, optional
        Total person-times or t-test statistics.
    fi : array_like or str, optional
        F-test statistics.
    pi : array_like or str, optional
        (Signed) p-values.
    sdi : array_like or str, optional
        Standard deviations (single group).
    r2i : array_like or str, optional
        R-squared values.
    mini, maxi : array_like or str, optional
        Theoretical (not observed) minimum and maximum of the scale, needed for the POMP measures.
    ni : array_like or str, optional
        Sample or group sizes.
    yi, vi, sei : array_like or str, optional
        Estimates, sampling variances and standard errors. Used with ``measure="GEN"`` (or any other
        measure code) to turn existing estimates into an ``Escalc`` object.
    data : dict or Escalc, optional
        Columns (name to array) that hold the variables. An input argument given as a string is
        then taken to be the name of a column of ``data`` (R: bare column names).
    slab : array_like or str, optional
        Study labels. Missing values are not allowed.
    flip : bool or array_like or str, optional
        True flips the sign of the estimates; a logical vector flips them for selected studies; a
        numeric vector is a multiplier (the sampling variances are adjusted accordingly).
    subset : array_like or str, optional
        Logical or numeric vector selecting the studies that are kept in the returned object. As in R,
        numbers are 1-based (``subset=[1, 2, 3]``) and negative numbers drop studies (``subset=[-1]``).
    include : array_like or str, optional
        Logical or numeric vector selecting the studies for which the measure is computed (the others
        get missing values; the rows are retained).
    add : float, optional
        Non-negative amount added to zero cells, counts or frequencies. Default 1/2, but 0 for the
        measures ``AS``, ``PHI``, ``ZPHI``, ``RTET``, ``ZTET``, ``IRSD``, ``PAS``, ``PFT``,
        ``IRS`` and ``IRFT``. Give a non-zero value to force the correction for these measures.
    to : {"only0", "all", "if0all", "none"}, default "only0"
        When ``add`` is added: only to studies with a zero cell (``"only0"``), to all studies
        (``"all"``), to all studies of a data set where at least one study has a zero cell
        (``"if0all"``), or never (``"none"``).
    drop00 : bool, default False
        Whether studies with no events (or only events) in both groups are dropped (set to missing)
        when computing the estimates.
    vtype : str or array_like of str, default "LS"
        Type of sampling variance. The codes available depend on the measure: for example ``"LS"``
        (large-sample approximation, the default), ``"UB"`` (unbiased estimate), ``"HO"`` (assume
        homoscedastic variances), ``"AV"`` (plug in the average estimate over studies), ``"ST"``
        and ``"CS"`` (alternative large-sample formulas for correlation-type measures). Can be a
        vector with one entry per study. See the R help for ``escalc`` for the options per measure.
    correct : bool, default True
        Whether to apply the bias correction (for example Hedges' g for ``"SMD"``, or the
        corrections used for ``"ROM"``, ``"VR"`` and ``"CVR"``).
    cutoff : float, optional
        Cutoff for flagging unusually large standardized mean differences (a warning is issued
        when an absolute estimate exceeds it).
    var_names : sequence of str, default ("yi", "vi")
        Names of the columns that hold the estimates and sampling variances. With
        ``add_measure=True`` a third name can be given for the column that holds the measure code.
        Names that are not syntactically valid are adjusted (with a warning).
    add_measure : bool, default False
        Whether to add a column (default name ``"measure"``) with the measure code.
    append : bool, default True
        Whether to return ``data`` together with the new columns (True) or only the new columns (False).
    replace : bool, default True
        Only relevant when ``append=True`` and ``data`` already has columns with the names in
        ``var_names``. True overwrites all existing values; False replaces only missing values.
    digits : int or dict, optional
        Number of decimal places used when printing (default 4). Values are stored unrounded.
    **kwargs
        Further keyword arguments. ``onlyo1`` (default False): for the 2 x 2 table measures, add
        ``add`` only to the cells ``ai`` and ``ci``. ``addyi`` and ``addvi`` (default True): whether
        the ``add`` correction enters the estimates and the sampling variances, respectively, of the
        2 x 2 table, event-rate and proportion measures. Other arguments are ignored with a warning.

    Returns
    -------
    Escalc
        Object holding the estimates and sampling variances in columns named by ``var_names``
        (``yi`` and ``vi`` by default); with ``data`` and ``append=True``, the columns of ``data``
        come first. Index it by column name (``dat["yi"]``); the ``yi`` column also carries the
        sample sizes (``ni``), study labels (``slab``) and the ``measure`` as attributes. Use
        :func:`~metafor.summary_escalc` to add confidence intervals and
        :func:`~metafor.aggregate_escalc` to combine multiple estimates per study.

    Notes
    -----
    Choosing an input layout. The table lists the measure codes and the arguments they need. The
    arguments in square brackets are alternatives from which the measure can be recovered when the
    primary inputs are not reported.

    ============================================  =====================================================
    Measure codes                                 Inputs
    ============================================  =====================================================
    ``MD``, ``SMD``, ``SMDH``, ``SMD1``,          ``m1i, sd1i, n1i, m2i, sd2i, n2i``; for ``SMD`` also
    ``SMD1H``, ``ROM``                            ``di`` or ``ri`` or ``ti`` or ``fi`` or ``pi`` with
                                                  ``n1i, n2i``
    ``POMPMD``                                    as ``MD`` plus ``mini, maxi``
    ``VR``, ``CVR``                               ``sd1i, n1i, sd2i, n2i`` (``CVR`` also ``m1i, m2i``)
    ``CLES``, ``AUC``                             ``ai, n1i, n2i`` (CLES or AUC value and group sizes)
    ``CLESN``, ``AUCN``                           ``m1i, sd1i, n1i, m2i, sd2i, n2i``
    ``RPB``, ``ZPB``, ``RBIS``, ``ZBIS``          ``ri, n1i, n2i``, or the means and standard
                                                  deviations as for ``SMD``
    ``D2OR``, ``D2ORN``, ``D2ORL``                as ``SMD``
    ``RR``, ``OR``, ``RD``, ``AS``, ``PETO``      ``ai, bi, ci, di`` (or ``ai, ci, n1i, n2i``)
    ``PHI``, ``ZPHI``, ``YUQ``, ``YUY``,          ``ai, bi, ci, di``
    ``RTET``, ``ZTET``, ``PBIT``, ``OR2D``,
    ``OR2DN``, ``OR2DL``
    ``IRR``, ``IRD``, ``IRSD``                    ``x1i, x2i, t1i, t2i``
    ``COR``, ``UCOR``, ``ZCOR``                   ``ri, ni`` (or ``ti, ni`` or ``pi, ni``)
    ``PCOR``, ``ZPCOR``                           ``ri, mi, ni`` (or ``ti`` or ``pi``); ``mi`` is the
                                                  number of predictors
    ``SPCOR``, ``ZSPCOR``                         as ``PCOR`` plus ``r2i``
    ``R2``, ``ZR2``, ``R2F``, ``ZR2F``            ``r2i, mi, ni`` (or ``fi`` or ``pi`` in place of
                                                  ``r2i``)
    ``PR``, ``PLN``, ``PLO``, ``PRZ``, ``PAS``,   ``xi, ni`` (or ``xi, mi``)
    ``PFT``
    ``IR``, ``IRLN``, ``IRS``, ``IRFT``           ``xi, ti``
    ``MN``, ``SMN``, ``MNLN``, ``CVLN``           ``mi, sdi, ni``
    ``SDLN``                                      ``sdi, ni``
    ``POMPMN``                                    ``mi, sdi, ni, mini, maxi``
    ``MC``, ``SMCRH``, ``SMCRP``, ``SMCRPH``,     ``m1i, m2i, sd1i, sd2i, ni, ri`` (``ri`` is the
    ``ROMC``, ``CLESCN``, ``AUCCN``, ``VRC``,     correlation between the two measurements)
    ``CVRC``
    ``SMCC``, ``SMCR``                            ``m1i, m2i, sd1i, sd2i, ni, ri``; ``SMCC`` also from
                                                  ``di``, ``ti`` or ``pi``
    ``POMPMC``                                    as ``MC`` plus ``mini, maxi``
    ``MPRR``, ``MPOR``, ``MPRD``, ``MPORC``,      ``ai, bi, ci, di`` (paired 2 x 2 table)
    ``MPPETO``, ``MPORM``
    ``ARAW``, ``AHW``, ``ABT``                    ``ai`` (alpha), ``mi`` (number of items), ``ni``
    ``REH``                                       ``ai, bi, ci`` (genotype counts)
    ``GEN``                                       ``yi`` and ``vi`` (or ``sei``)
    ============================================  =====================================================

    The exact definitions, variance formulas and the ``vtype`` options for each measure are as in the
    R function; see its help page and the references there for the details. Some points that matter
    in practice:

    * ``"SMD"`` is Hedges' g unless ``correct=False``. ``"ROM"`` is the log ratio of means and needs
      means of the same sign. ``"RR"``, ``"OR"`` and ``"ROM"`` are on the log scale.
    * Zero cells (2 x 2 tables, counts, proportions) are handled by ``add``, ``to`` and ``drop00``.
    * Estimates that are unusually large (for ``"SMD"`` and its variants) trigger a warning, since
      this often means that standard errors were entered instead of standard deviations.
    * Missing values: ``None`` and NaN in the inputs give missing estimates; R's ``NA`` and ``NaN``
      are distinguished internally.
    * Variable names in ``var_names`` should be valid names (they are adjusted if not).

    References
    ----------
    .. [1] Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package.
       *Journal of Statistical Software*, 36(3), 1-48.
    .. [2] Hedges, L. V. (1981). Distribution theory for Glass's estimator of effect size and
       related estimators. *Journal of Educational Statistics*, 6(2), 107-128.
    .. [3] Borenstein, M. (2009). Effect sizes for continuous data. In *The Handbook of Research
       Synthesis and Meta-Analysis* (2nd ed.), 221-235.

    See Also
    --------
    summary_escalc : Add standard errors, test statistics and confidence intervals.
    aggregate_escalc : Combine multiple estimates within clusters or studies.
    print_escalc : Print an ``Escalc`` object.
    rma_uni : Fit a random-effects or fixed-effect model to the estimates.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf

    Log risk ratios from the cell counts of four 2 x 2 tables:

    >>> dat = mf.escalc("RR", ai=[4, 6, 3, 10], bi=[119, 300, 228, 200],
    ...                 ci=[11, 29, 11, 30], di=[128, 274, 209, 190])
    >>> np.round(np.asarray(dat["yi"]), 4)
    array([-0.8893, -1.5854, -1.3481, -1.0521])
    >>> np.round(np.asarray(dat["vi"]), 4)
    array([0.3256, 0.1946, 0.4154, 0.124 ])

    Hedges' g, with the data held in a dict and variables referred to by column name:

    >>> d = {"m1": [10.0, 12.0], "s1": [2.0, 3.0], "n1": [20, 30],
    ...      "m2": [9.0, 10.0], "s2": [2.0, 2.5], "n2": [20, 30]}
    >>> es = mf.escalc("SMD", m1i="m1", sd1i="s1", n1i="n1", m2i="m2", sd2i="s2", n2i="n2", data=d)
    >>> es.keys()
    ['m1', 's1', 'n1', 'm2', 's2', 'n2', 'yi', 'vi']
    >>> np.round(np.asarray(es["yi"]), 4)
    array([0.4901, 0.7149])
    >>> es["yi"].attrs["measure"]
    ['SMD']

    Wrap estimates that were computed elsewhere:

    >>> g = mf.escalc("GEN", yi=[0.1, 0.2, 0.3], vi=[0.01, 0.02, 0.03])
    >>> np.round(np.asarray(g["vi"]), 2)
    array([0.01, 0.02, 0.03])
    """
    if measure is None and yi is None:
        raise ValueError("Must specify an effect size or outcome measure via the 'measure' argument.")
    if yi is not None and measure is None:
        measure = "GEN"
    if not isinstance(measure, str):
        raise ValueError("The 'measure' argument must be a character string.")
    if measure not in _R_MEASURES:
        raise ValueError("Unknown 'measure' specified.")
    if not isinstance(to, str) or to not in ("all", "only0", "if0all", "none"):
        raise ValueError("Unknown 'to' argument specified.")
    if not isinstance(drop00, (bool, np.bool_)):
        raise ValueError("Unknown 'drop00' argument specified.")
    if any(v not in _VTYPES for v in _vlist(vtype)):
        raise ValueError("Unknown 'vtype' argument specified.")

    var_names = [str(v) for v in (var_names if isinstance(var_names, (list, tuple, np.ndarray)) else [var_names])]
    if add_measure:
        if len(var_names) == 2:
            var_names = var_names + ["measure"]
        if len(var_names) != 3:
            raise ValueError("Argument 'var.names' must be of length 2 or 3.")
        if any(a != b for a, b in zip(var_names, _make_names(var_names))):
            var_names = _make_names(var_names)
            warnings.warn("Argument 'var.names' does not contain syntactically valid variable names.\n"
                          "Variable names adjusted to: var.names = c('%s','%s','%s')." % tuple(var_names), MetaforWarning)
    else:
        if len(var_names) == 3:
            var_names = var_names[:2]
        if len(var_names) != 2:
            raise ValueError("Argument 'var.names' must be of length 2.")
        if any(a != b for a, b in zip(var_names, _make_names(var_names))):
            var_names = _make_names(var_names)
            warnings.warn("Argument 'var.names' does not contain syntactically valid variable names.\n"
                          "Variable names adjusted to: var.names = c('%s','%s')." % tuple(var_names), MetaforWarning)

    if "formula" in kwargs or "weights" in kwargs:
        raise ValueError("The 'formula interface' to escalc() has been deprecated.")

    extra = [k for k in kwargs if k not in ("onlyo1", "addyi", "addvi")]
    if extra:
        warnings.warn("Extra argument%s (%s) disregarded." % ("s" if len(extra) > 1 else "",
                                                             ", ".join("'%s'" % k for k in extra)), MetaforWarning)
    onlyo1 = _isTRUE(kwargs["onlyo1"]) if kwargs.get("onlyo1") is not None else False
    addyi = _isTRUE(kwargs["addyi"]) if kwargs.get("addyi") is not None else True
    addvi = _isTRUE(kwargs["addvi"]) if kwargs.get("addvi") is not None else True

    digits = _set_digits(digits)

    frame = _make_frame(data)
    has_data = frame is not None

    slab = _getany("slab", slab, frame)
    subset = _getany("subset", subset, frame)
    include = _getany("include", include, frame)
    flip = _getany("flip", flip, frame)
    yi_attrs = {}
    if yi is not None and not isinstance(yi, str):
        from ._rhelp import yi_attributes
        yi_attrs = yi_attributes(yi) if hasattr(yi, "to_frame") else dict(getattr(yi, "attrs", {}) or {})
    elif isinstance(yi, str) and frame is not None:
        yi_attrs = dict(frame.col_attrs.get(yi, {}))
    yi = _getany("yi", yi, frame)

    if add is None:
        add = 0.5
        if measure in ("AS", "PHI", "ZPHI", "RTET", "ZTET", "IRSD", "PAS", "PFT", "IRS", "IRFT"):
            add = 0.0
    if measure in ("ROM", "VR", "CVR", "SDLN", "CVLN", "ROMC", "CVRC") and not isinstance(correct, (bool, np.bool_)):
        raise ValueError("Argument 'correct' must be a logical for this measure.")

    o = _O()
    o.to, o.add, o.drop00, o.vtype, o.correct = to, add, bool(drop00), vtype, correct
    o.onlyo1, o.addyi, o.addvi, o.subset = onlyo1, addyi, addvi, subset

    def g(name, val):
        return _getx(name, val, frame)

    with np.errstate(all="ignore"):
        if yi is None:
            a = dict(ai=ai, bi=bi, ci=ci, di=di, n1i=n1i, n2i=n2i, x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i, m1i=m1i,
                     m2i=m2i, sd1i=sd1i, sd2i=sd2i, xi=xi, mi=mi, ri=ri, ti=ti, fi=fi, pi=pi, sdi=sdi, r2i=r2i,
                     mini=mini, maxi=maxi, ni=ni)

            def pick(*names):
                # Python has one NaN: a NaN in the raw data (also how pandas stores a missing value) is a missing
                # value, R's NA, so it does not wipe an estimate that can still be computed; R's final
                # is.nan(yi) | is.nan(vi) step then acts only on a NaN produced by the computations
                out = {k: g(k, a[k]) for k in names}
                for arr in out.values():
                    if arr is not None and arr.dtype.kind == "f":
                        arr[np.isnan(arr)] = NA
                return out

            if measure in _BIN:
                res = _binary(measure, pick("ai", "bi", "ci", "di", "n1i", "n2i", "ri", "pi"), o)
            elif measure in _INC2:
                res = _incidence2(measure, pick("x1i", "x2i", "t1i", "t2i"), o)
            elif measure in _CONT:
                res = _continuous(measure, pick("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i", "di", "ti", "pi", "ri",
                                                "mini", "maxi"), o)
            elif measure in _CLES:
                res = _cles(measure, pick("ai", "n1i", "n2i", "mi"), o)
            elif measure in _CLESN:
                res = _clesn(measure, pick("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i", "di", "ti", "pi", "ai"), o)
            elif measure in _COR:
                res = _correlation(measure, pick("ri", "ni", "ti", "pi"), o)
            elif measure in _PCOR:
                res = _pcor(measure, pick("ri", "ti", "mi", "ni", "pi", "r2i"), o)
            elif measure in _R2:
                res = _r2(measure, pick("r2i", "mi", "ni", "fi", "pi"), o)
            elif measure in _PROP:
                res = _proportion(measure, pick("xi", "mi", "ni"), o)
            elif measure in _RATE:
                res = _rate(measure, pick("xi", "ti"), o)
            elif measure in _MEAN:
                res = _mean(measure, pick("mi", "sdi", "ni", "mini", "maxi"), o)
            elif measure in _CHG:
                res = _change(measure, pick("m1i", "m2i", "sd1i", "sd2i", "ri", "ni", "di", "ti", "pi", "mini", "maxi"), o)
            elif measure in _ALPHA:
                res = _alpha(measure, pick("ai", "mi", "ni"), o)
            elif measure == "REH":
                res = _reh(measure, pick("ai", "bi", "ci"), o)
            else:  # HR, HD (no code path in R) and GEN without yi
                raise ValueError('argument "vi" is missing, with no default')
            yi_, vi_, ni_u, k_all, subset_m = res
        else:
            # yi given: convert a regular data frame / vectors to an 'escalc' object
            yv = _to_array(yi)
            if not _is_numeric(yv):
                raise ValueError("The object/variable specified for the 'yi' argument is not numeric.")
            yv = np.array(yv, dtype=float) if yv.dtype.kind in "fiu" else np.full(yv.shape, NA)
            vv = g("vi", vi)
            seiv = g("sei", sei)
            niv = g("ni", ni)
            if vv is None:
                if seiv is None:
                    raise ValueError("Must specify the 'vi' or 'sei' argument.")
                vv = seiv ** 2
            if not _equal_length(yv, vv, niv):
                raise ValueError("Supplied data vectors are not all of the same length.")
            k_all = len(yv)
            if slab is None:
                slab = yi_attrs.get("slab")
                if slab is not None and len(slab) != k_all:
                    slab = None
            subset_m, arrs = _prep(o, k_all, yi=yv, vi=vv, ni=niv)
            yi_, vi_, ni_u = arrs["yi"], arrs["vi"], arrs["ni"]
        k = len(yi_)

        yi_ = np.asarray(yi_, dtype=float).ravel().copy()
        vi_ = np.asarray(vi_, dtype=float).ravel().copy()

        # infinite values -> NA
        is_inf = np.isinf(yi_) | np.isinf(vi_)
        if is_inf.any():
            warnings.warn("Some 'yi' and/or 'vi' values equal to +-Inf. Recoded to NAs.", MetaforWarning)
            yi_[is_inf] = NA
            vi_[is_inf] = NA
        # NaN (not NA) values wipe the pair
        is_nan = _isNaN(yi_) | _isNaN(vi_)
        if is_nan.any():
            yi_[is_nan] = NA
            vi_[is_nan] = NA

        _chkyisize(yi_, measure, cutoff)

        vi_ = np.where(vi_ < 0, NA, vi_)

    # study labels
    if slab is not None:
        slab = list(slab.tolist()) if isinstance(slab, np.ndarray) else ([slab] if isinstance(slab, str) else list(slab))
        if len(slab) != k_all:
            raise ValueError("Length of the 'slab' argument (%d) does not correspond to the size of the dataset (%d)."
                             % (len(slab), k_all))
        if subset_m is not None:
            slab = list(np.asarray(slab, dtype=object)[subset_m])
        if any(s is None or (isinstance(s, float) and math.isnan(s)) for s in slab):
            raise ValueError("NAs in study labels.")
        if len(set(map(str, slab))) != len(slab):
            slab = _make_unique(slab)

    # include / subset / flip
    if include is None:
        include = np.ones(k_all, dtype=bool)
    else:
        include = _chksubset(include, k_all, "include", stoponk0=False)
    if subset_m is None:
        subset_m = np.ones(k_all, dtype=bool)
    include = include[subset_m]

    if flip is None:
        flipv = np.ones(k_all)
    else:
        fl = [flip] if isinstance(flip, (bool, np.bool_)) else flip
        fl_list = list(fl.tolist()) if isinstance(fl, np.ndarray) else list(fl)
        if len(fl_list) and all(isinstance(x, (bool, np.bool_)) or x is None for x in fl_list) and \
                any(isinstance(x, (bool, np.bool_)) for x in fl_list):
            fl_list = fl_list * k_all if len(fl_list) == 1 else fl_list
            flipv = np.array([-1.0 if (x is True or x is np.True_) else 1.0 for x in fl_list])
        else:
            flipv = np.array([NA if x is None else x for x in fl_list], dtype=float)
    if len(flipv) != k_all:
        raise ValueError("Length of the 'flip' argument (%d) does not correspond to the size of the dataset (%d)."
                         % (len(flipv), k_all))
    flipv = flipv[subset_m]

    yi_[include] = flipv[include] * yi_[include]
    vi_[include] = flipv[include] ** 2 * vi_[include]

    # subset data frame
    dframe = frame
    if has_data and not subset_m.all():
        dframe = frame.subset(subset_m)

    col_attrs = {}
    if has_data and append:
        d = dframe.copy()
        cols = dict(d.cols)
        col_attrs = copy.deepcopy(d.col_attrs)
        row_names = d.row_names

        def _replflag(name):
            if replace or name not in cols:
                return np.ones(k, dtype=bool)
            cur = np.asarray(cols[name])
            if cur.dtype.kind in "fiu":
                return np.isnan(cur.astype(float))
            return np.array([x is None for x in cur], dtype=bool)

        yi_replace = _replflag(var_names[0])
        vi_replace = _replflag(var_names[1])
        if add_measure:
            if replace or var_names[2] not in cols:
                measure_replace = np.ones(k, dtype=bool)
            else:
                mc = np.asarray(cols[var_names[2]], dtype=object)
                measure_replace = np.array([(x is None) or (isinstance(x, float) and math.isnan(x)) or x == ""
                                            for x in mc])

        def _assign(name, idx, vals):
            cur = cols.get(name)
            if cur is None:
                cur = _na_full(k)
            else:
                cur = np.array(cur, dtype=float, copy=True) if np.asarray(cur).dtype.kind in "fiub" else \
                    np.array(cur, dtype=object, copy=True)
            cur[idx] = vals
            cols[name] = cur

        _assign(var_names[0], include & yi_replace, yi_[include & yi_replace])
        _assign(var_names[1], include & vi_replace, vi_[include & vi_replace])
        if add_measure:
            cur = cols.get(var_names[2])
            cur = np.full(k, None, dtype=object) if cur is None else np.array(cur, dtype=object, copy=True)
            cur[~np.isnan(yi_) & include & measure_replace] = measure
            cols[var_names[2]] = cur
        if ni_u is not None:
            idx = include & yi_replace
            old = col_attrs.get(var_names[0], {}).get("ni")
            new = _na_full(k) if old is None else np.array(old, dtype=float, copy=True)
            new[idx] = ni_u[idx]
            col_attrs.setdefault(var_names[0], {})["ni"] = new
    else:
        row_names = [str(i + 1) for i in range(k)]
        yv = _na_full(k)
        vv = _na_full(k)
        yv[include] = yi_[include]
        vv[include] = vi_[include]
        cols = {var_names[0]: yv, var_names[1]: vv}
        if add_measure:
            mcol = np.full(k, None, dtype=object)
            mcol[~np.isnan(yi_) & include] = measure
            cols[var_names[2]] = mcol
        if ni_u is not None:
            new = _na_full(k)
            new[include] = ni_u[include]
            col_attrs = {var_names[0]: {"ni": new}}

    if add_measure:
        mcol = np.asarray(cols[var_names[2]], dtype=object).copy()
        cols[var_names[2]] = np.array(["" if (x is None or (isinstance(x, float) and math.isnan(x))) else x
                                       for x in mcol], dtype=object)

    cattr_y = col_attrs.setdefault(var_names[0], {})
    if slab is not None:
        cattr_y["slab"] = np.array(slab, dtype=object) if any(isinstance(s, str) for s in slab) else np.array(slab, dtype=float)
    cattr_y["measure"] = measure

    attrs = {"digits": digits}
    data_attrs = frame.attrs if has_data else {}
    yin = [var_names[0]] + [n for n in data_attrs.get("yi.names", []) if n != var_names[0]]
    vin = [var_names[1]] + [n for n in data_attrs.get("vi.names", []) if n != var_names[1]]
    for key in ("sei.names", "zi.names", "pval.names", "ci.lb.names", "ci.ub.names"):
        if data_attrs.get(key) is not None:
            attrs[key] = list(data_attrs[key])
    attrs["yi.names"] = [n for n in yin if n in cols]
    attrs["vi.names"] = [n for n in vin if n in cols]

    res = Escalc(cols, yi_name=var_names[0], vi_name=var_names[1], row_names=row_names, attrs=attrs,
                 col_attrs={n: v for n, v in col_attrs.items() if v})
    if has_data and append and frame.levels:
        res._factor_levels = {n: l for n, l in frame.levels.items() if n in cols and n not in var_names}
    return res


# ---------------------------------------------------------------------------
# 2x2 table measures (R lines 154-707)
# ---------------------------------------------------------------------------

def _rep(x, n):
    """Recycle x to length n (R: arithmetic recycling, e.g. a vector 'add')."""
    x = np.atleast_1d(np.asarray(x, dtype=float))
    if len(x) == n:
        return x
    if n == 0:
        return x[:0]
    if max(n, len(x)) % min(n, len(x)) != 0:
        warnings.warn("longer object length is not a multiple of shorter object length", MetaforWarning)
    return np.resize(x, n)


def _rep_assign(x, n):
    """R: x[id0] <- x[id0] + add -- _rep(), plus R's warning when the replacement is longer than the n selected cells."""
    out = _rep(x, n)
    if n > 0 and np.size(x) > n:
        warnings.warn("number of items to replace is not a multiple of replacement length", MetaforWarning)
    return out


def _binary(measure, a, o):
    ai, bi, ci, di, n1i, n2i, ri, pi = (a[x] for x in ("ai", "bi", "ci", "di", "n1i", "n2i", "ri", "pi"))
    to, add, vtype, onlyo1, addyi, addvi = o.to, o.add, o.vtype, o.onlyo1, o.addyi, o.addvi
    _same_len(ai, bi, ci, di, n1i, n2i, ri, pi)
    if _all_specified(n1i, ai, bi) and _anyt(~np.isnan(n1i) & ~np.isnan(ai + bi) & (n1i != ai + bi)):
        raise ValueError("One or more 'n1i' values are not equal to 'ai + bi'.")
    if _all_specified(n2i, ci, di) and _anyt(~np.isnan(n2i) & ~np.isnan(ci + di) & (n2i != ci + di)):
        raise ValueError("One or more 'n2i' values are not equal to 'ci + di'.")
    if n1i is not None and ai is not None:
        bi = _replmiss(bi, n1i - ai)
    if n2i is not None and ci is not None:
        di = _replmiss(di, n2i - ci)
    _need("ai, bi, ci, di or ai, n1i, ci, n2i", ai, bi, ci, di)
    if measure == "MPORM" and not (_all_specified(ri) or _all_specified(pi)):
        raise ValueError("Need to specify also argument 'ri' (and/or 'pi') for this measure.")
    k_all = len(ai)
    subset, s = _prep(o, k_all, ai=ai, bi=bi, ci=ci, di=di, ri=ri, pi=pi)
    ai, bi, ci, di, ri, pi = (s[x] for x in ("ai", "bi", "ci", "di", "ri", "pi"))
    ai, bi, ci, di = ai.copy(), bi.copy(), ci.copy(), di.copy()

    n1i = ai + bi
    n2i = ci + di
    if _anyt(np.concatenate([ai > n1i, ci > n2i])):
        raise ValueError("One or more event counts are larger than the corresponding group sizes.")
    if _anyt(np.concatenate([ai, bi, ci, di]) < 0):
        raise ValueError("One or more counts are negative.")
    if _anyt(np.concatenate([n1i < 0, n2i < 0])):
        raise ValueError("One or more group sizes are negative.")
    if measure == "MPORM" and ri is not None and _anyt(np.abs(ri) > 1):
        raise ValueError("One or more correlations are > 1 or < -1.")
    if measure == "MPORM" and pi is not None and _anyt((pi < 0) | (pi > 1)):
        raise ValueError("One or more proportions are > 1 or < 0.")
    ni_u = ai + bi + ci + di
    if measure == "MPORM":
        ni_u = np.round(ni_u / 2)
    k = len(ai)

    if o.drop00:
        id00 = ((ai == 0) & (ci == 0)) | ((bi == 0) & (di == 0))
        for x in (ai, bi, ci, di):
            x[id00] = NA

    ai_u, bi_u, ci_u, di_u = ai.copy(), bi.copy(), ci.copy(), di.copy()
    n1i_u, n2i_u = ai + bi, ci + di

    if to == "all":
        ai, ci = ai + _rep(add, k), ci + _rep(add, k)
        if not onlyo1:
            bi, di = bi + _rep(add, k), di + _rep(add, k)
    if to in ("only0", "if0all"):
        id0 = (ai == 0) | (ci == 0) | (bi == 0) | (di == 0)
    if to == "only0":
        n0 = int(id0.sum())
        ai[id0] = ai[id0] + _rep_assign(add, n0)
        ci[id0] = ci[id0] + _rep_assign(add, n0)
        if not onlyo1:
            bi[id0] = bi[id0] + _rep_assign(add, n0)
            di[id0] = di[id0] + _rep_assign(add, n0)
    if to == "if0all" and id0.any():
        ai, ci = ai + _rep(add, k), ci + _rep(add, k)
        if not onlyo1:
            bi, di = bi + _rep(add, k), di + _rep(add, k)

    n1i = ai + bi
    n2i = ci + di
    ni = n1i + n2i
    if measure == "MPORM":
        ni = np.round(ni / 2)

    p1i_u, p2i_u = ai_u / n1i_u, ci_u / n2i_u
    p1i, p2i = ai / n1i, ci / n2i

    if addvi:
        mnwp1i, mnwp2i = _wmean(p1i, n1i), _wmean(p2i, n2i)
        ppi = (ai + ci) / (n1i + n2i)
    else:
        mnwp1i_u, mnwp2i_u = _wmean(p1i_u, n1i_u), _wmean(p2i_u, n2i_u)
        ppi_u = (ai_u + ci_u) / (n1i_u + n2i_u)

    yi = vi = None
    if measure == "RR":
        yi = np.log(p1i) - np.log(p2i) if addyi else np.log(p1i_u) - np.log(p2i_u)
        vt = _vtp(vtype, k, {"LS", "AV", "H0"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        if addvi:
            vi = _vsel(vt, LS=1 / ai - 1 / n1i + 1 / ci - 1 / n2i,
                       AV=(1 - mnwp1i) / (mnwp1i * n1i) + (1 - mnwp2i) / (mnwp2i * n2i),
                       H0=(1 - ppi) / ppi * (1 / n1i + 1 / n2i))
        else:
            vi = _vsel(vt, LS=1 / ai_u - 1 / n1i_u + 1 / ci_u - 1 / n2i_u,
                       AV=(1 - mnwp1i_u) / (mnwp1i_u * n1i_u) + (1 - mnwp2i_u) / (mnwp2i_u * n2i_u),
                       H0=(1 - ppi_u) / ppi_u * (1 / n1i_u + 1 / n2i_u))

    if measure in ("OR", "OR2D", "OR2DN", "OR2DL", "MPORM"):
        if addyi:
            yi = np.log(p1i / (1 - p1i)) - np.log(p2i / (1 - p2i))
        else:
            yi = np.log(p1i_u / (1 - p1i_u)) - np.log(p2i_u / (1 - p2i_u))
        vt = _vtp(vtype, k, {"LS", "AV", "H0"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        if addvi:
            vi = _vsel(vt, LS=1 / ai + 1 / bi + 1 / ci + 1 / di,
                       AV=1 / (mnwp1i * (1 - mnwp1i) * n1i) + 1 / (mnwp2i * (1 - mnwp2i) * n2i),
                       H0=1 / (ppi * (1 - ppi)) * (1 / n1i + 1 / n2i))
        else:
            # R uses n1i/n2i (adjusted) in the AV branch here; reproduced as is
            vi = _vsel(vt, LS=1 / ai_u + 1 / bi_u + 1 / ci_u + 1 / di_u,
                       AV=1 / (mnwp1i_u * (1 - mnwp1i_u) * n1i) + 1 / (mnwp2i_u * (1 - mnwp2i_u) * n2i),
                       H0=1 / (ppi_u * (1 - ppi_u)) * (1 / n1i_u + 1 / n2i_u))

    if measure == "RD":
        yi = p1i - p2i if addyi else p1i_u - p2i_u
        vt = _vtp(vtype, k, {"UB", "LS", "AV", "H0"},
                  "For this outcome measure, 'vtype' must be either 'UB', 'LS', or 'AV'.")
        if addvi:
            vi = _vsel(vt, UB=p1i * (1 - p1i) / (n1i - 1) + p2i * (1 - p2i) / (n2i - 1),
                       LS=p1i * (1 - p1i) / n1i + p2i * (1 - p2i) / n2i,
                       AV=mnwp1i * (1 - mnwp1i) / n1i + mnwp2i * (1 - mnwp2i) / n2i,
                       H0=(1 / n1i + 1 / n2i) * ppi * (1 - ppi))
        else:
            vi = _vsel(vt, UB=p1i_u * (1 - p1i_u) / (n1i_u - 1) + p2i_u * (1 - p2i_u) / (n2i_u - 1),
                       LS=p1i_u * (1 - p1i_u) / n1i_u + p2i_u * (1 - p2i_u) / n2i_u,
                       AV=mnwp1i_u * (1 - mnwp1i_u) / n1i_u + mnwp2i_u * (1 - mnwp2i_u) / n2i_u,
                       H0=(1 / n1i_u + 1 / n2i_u) * ppi_u * (1 - ppi_u))

    if measure == "PETO":
        xt = ai + ci
        yt = bi + di
        Ei = xt * n1i / ni
        Vi = xt * yt * (n1i / ni) * (n2i / ni) / (ni - 1)
        yi = (ai - Ei) / Vi
        vi = 1 / Vi

    if measure == "AS":
        yi = np.arcsin(np.sqrt(p1i)) - np.arcsin(np.sqrt(p2i))
        vi = 1 / (4 * n1i) + 1 / (4 * n2i)

    if measure in ("PHI", "ZPHI"):
        yi = (ai * di - bi * ci) / np.sqrt((ai + bi) * (ci + di) * (ai + ci) * (bi + di))
        q1i, q2i = 1 - p1i, 1 - p2i
        pi1_, pi2_ = (ai + bi) / ni, (ci + di) / ni
        pi_1, pi_2 = (ai + ci) / ni, (bi + di) / ni
        vt = _vtp(vtype, k, {"ST", "CS", "LS"}, "For this outcome measure, 'vtype' must be either 'ST', 'CS', or 'LS'.")
        st = ((n1i + n2i) ** 2 * (4 * n1i ** 3 * p1i ** 2 * p2i * q1i ** 2 * q2i
                                  + 4 * n2i ** 3 * p1i * p2i ** 2 * q1i * q2i ** 2
                                  + n1i * n2i ** 2 * p2i * q2i * (p2i * q1i + p1i * q2i) * (p2i * q1i + p1i * (4 * q1i + q2i))
                                  + n1i ** 2 * n2i * p1i * q1i * (p2i * q1i + p1i * q2i) * (p1i * q2i + p2i * (q1i + 4 * q2i)))
              ) / (4 * (ai + ci) ** 3 * (bi + di) ** 3)
        cs = 1 / ni * (1 - yi ** 2 + yi * (1 + 1 / 2 * yi ** 2) * (pi1_ - pi2_) * (pi_1 - pi_2) / np.sqrt(pi1_ * pi2_ * pi_1 * pi_2)
                       - 3 / 4 * yi ** 2 * ((pi1_ - pi2_) ** 2 / (pi1_ * pi2_) + (pi_1 - pi_2) ** 2 / (pi_1 * pi_2)))
        vi = _vsel(vt, ST=st, CS=cs, LS=cs)

    if measure == "YUQ":
        yi = (ai / bi) / (ci / di)
        yi = (yi - 1) / (yi + 1)
        vi = 1 / 4 * (1 - yi ** 2) ** 2 * (1 / ai + 1 / bi + 1 / ci + 1 / di)

    if measure == "YUY":
        yi = (ai / bi) / (ci / di)
        yi = (np.sqrt(yi) - 1) / (np.sqrt(yi) + 1)
        vi = 1 / 16 * (1 - yi ** 2) ** 2 * (1 / ai + 1 / bi + 1 / ci + 1 / di)

    if measure in ("RTET", "ZTET"):
        yi = _na_full(k)
        vi = _na_full(k)
        for i in range(k):
            if np.isnan([ai[i], bi[i], ci[i], di[i]]).any():
                continue
            yi[i], v = _rtet(ai[i], bi[i], ci[i], di[i], maxcor=0.9999)
            vi[i] = NA if v is None else v  # R: NA (not NaN), so escalc() keeps yi

    if measure in ("ZPHI", "ZTET"):
        vi = vi / (1 - np.where(yi ** 2 > 1, 1, yi ** 2)) ** 2
        yi = transf_rtoz(yi)

    if measure == "PBIT":
        z1i, z2i = _ndtri(p1i), _ndtri(p2i)
        yi = z1i - z2i
        vi = 2 * math.pi * p1i * (1 - p1i) * np.exp(z1i ** 2) / n1i + 2 * math.pi * p2i * (1 - p2i) * np.exp(z2i ** 2) / n2i

    if measure in ("OR2D", "OR2DL"):
        yi = math.sqrt(3) / math.pi * yi
        vi = 3 / math.pi ** 2 * vi

    if measure == "OR2DN":
        yi = yi / 1.65
        vi = vi / 1.65 ** 2

    if measure in ("MPRD", "MPRR", "MPOR"):
        pi12 = bi / ni
        pi21 = ci / ni
        pi1_ = (ai + bi) / ni
        pi_1 = (ai + ci) / ni

    if measure == "MPRD":
        yi = pi1_ - pi_1
        vi = pi12 * (1 - pi12) / ni + 2 * pi12 * pi21 / ni + pi21 * (1 - pi21) / ni

    if measure == "MPRR":
        yi = np.log(pi1_) - np.log(pi_1)
        vi = (pi12 + pi21) / (ni * pi1_ * pi_1)

    if measure == "MPOR":
        yi = np.log(pi1_ / (1 - pi1_)) - np.log(pi_1 / (1 - pi_1))
        vi = (pi12 * (1 - pi12) + pi21 * (1 - pi21) + 2 * pi12 * pi21) / (ni * pi1_ * (1 - pi1_) * pi_1 * (1 - pi_1))

    if measure == "MPORM":
        if pi is not None:
            ai_p = pi * (ai_u + bi_u)
            bi_p = ai_u - ai_p
            ci_p = ci_u - ai_p
            di_p = bi_u - ci_u + ai_p
            ri_p = (ai_p * di_p - bi_p * ci_p) / np.sqrt((ai_p + bi_p) * (ci_p + di_p) * (ai_p + ci_p) * (bi_p + di_p))
            ri_p = np.where((ri_p < -1) | (ri_p > 1), NA, ri_p)
            ri = _replmiss(ri, ri_p)
        if addvi:
            si = (ri * np.sqrt(ai * bi * ci * di) + (ai * bi)) / ni
            deltai = ni ** 2 * (ni * si - ai * bi) / (ai * bi * ci * di)
            vi = vi - 2 * deltai / ni
        else:
            si_u = (ri * np.sqrt(ai_u * bi_u * ci_u * di_u) + (ai_u * bi_u)) / ni_u
            deltai_u = ni_u ** 2 * (ni_u * si_u - ai_u * bi) / (ai_u * bi_u * ci_u * di_u)
            vi = vi - 2 * deltai_u / ni_u

    if measure == "MPORC":
        yi = np.log(bi) - np.log(ci)
        vi = 1 / bi + 1 / ci

    if measure == "MPPETO":
        Ei = (bi + ci) / 2
        Vi = (bi + ci) / 4
        yi = (bi - Ei) / Vi
        vi = 1 / Vi

    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# two-group person-time (incidence) data (R lines 712-849)
# ---------------------------------------------------------------------------

def _add_to1(counts, to, add, id0, k):
    """add/to logic shared by the single-count blocks; counts is a list of arrays."""
    if to == "all":
        return [c + _rep(add, k) for c in counts]
    if to == "only0":
        out = []
        n0 = int(id0.sum())
        for c in counts:
            c = c.copy()
            c[id0] = c[id0] + _rep_assign(add, n0)
            out.append(c)
        return out
    if to == "if0all" and id0.any():
        return [c + _rep(add, k) for c in counts]
    return counts


def _incidence2(measure, a, o):
    x1i, x2i, t1i, t2i = (a[x] for x in ("x1i", "x2i", "t1i", "t2i"))
    _need("x1i, x2i, t1i, t2i", x1i, x2i, t1i, t2i)
    _same_len(x1i, x2i, t1i, t2i)
    k_all = len(x1i)
    subset, s = _prep(o, k_all, x1i=x1i, x2i=x2i, t1i=t1i, t2i=t2i)
    x1i, x2i, t1i, t2i = (s[x] for x in ("x1i", "x2i", "t1i", "t2i"))
    x1i, x2i = x1i.copy(), x2i.copy()
    if _anyt(np.concatenate([x1i, x2i]) < 0):
        raise ValueError("One or more counts are negative.")
    if _anyt(np.concatenate([t1i, t2i]) <= 0):
        raise ValueError("One or more person-times are <= 0.")
    ni_u = t1i + t2i
    k = len(x1i)
    if o.drop00:
        id00 = (x1i == 0) & (x2i == 0)
        x1i[id00] = NA
        x2i[id00] = NA
    x1i_u, x2i_u = x1i.copy(), x2i.copy()
    id0 = (x1i == 0) | (x2i == 0)
    x1i, x2i = _add_to1([x1i, x2i], o.to, o.add, id0, k)
    ir1i_u, ir2i_u = x1i_u / t1i, x2i_u / t2i
    ir1i, ir2i = x1i / t1i, x2i / t2i
    if measure == "IRR":
        yi = np.log(ir1i) - np.log(ir2i) if o.addyi else np.log(ir1i_u) - np.log(ir2i_u)
        vi = 1 / x1i + 1 / x2i if o.addvi else 1 / x1i_u + 1 / x2i_u
    if measure == "IRD":
        yi = ir1i - ir2i if o.addyi else ir1i_u - ir2i_u
        vi = ir1i / t1i + ir2i / t2i if o.addvi else ir1i_u / t1i + ir2i_u / t2i
    if measure == "IRSD":
        yi = np.sqrt(ir1i) - np.sqrt(ir2i) if o.addyi else np.sqrt(ir1i_u) - np.sqrt(ir2i_u)
        vi = 1 / (4 * t1i) + 1 / (4 * t2i)
    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# two-group mean/SD measures (R lines 851-1297)
# ---------------------------------------------------------------------------

def _continuous(measure, a, o):
    m1i, m2i, sd1i, sd2i, n1i, n2i = (a[x] for x in ("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i"))
    di, ti, pi, ri, mini, maxi = (a[x] for x in ("di", "ti", "pi", "ri", "mini", "maxi"))
    vtype, correct = o.vtype, o.correct

    if measure in ("SMD", "RPB", "ZPB", "RBIS", "ZBIS", "D2OR", "D2ORN", "D2ORL"):
        _same_len(m1i, m2i, sd1i, sd2i, n1i, n2i, di, ti, pi, ri)
        if pi is not None:
            ti = _replmiss(ti, _convp2t(pi, (n1i + n2i - 2) if (n1i is not None and n2i is not None) else None))
        if ti is not None and n1i is not None and n2i is not None:
            di = _replmiss(di, ti * np.sqrt(1 / n1i + 1 / n2i))
        if ri is not None and n1i is not None and n2i is not None:
            mi_ = n1i + n2i - 2
            hi_ = mi_ / n1i + mi_ / n2i
            di = _replmiss(di, np.sqrt(hi_) * ri / np.sqrt(1 - ri ** 2))
        if di is not None:
            has = ~np.isnan(di)
            m1i = _na_full(len(di)) if m1i is None else m1i.copy()
            m2i = _na_full(len(di)) if m2i is None else m2i.copy()
            sd1i = _na_full(len(di)) if sd1i is None else sd1i.copy()
            sd2i = _na_full(len(di)) if sd2i is None else sd2i.copy()
            m1i[has], m2i[has], sd1i[has], sd2i[has] = di[has], 0, 1, 1
        _need("m1i, m2i, sd1i, sd2i, n1i, n2i (and di, ti, pi)", m1i, m2i, sd1i, sd2i, n1i, n2i)

    if measure in ("MD", "SMDH", "SMD1H", "ROM", "CVR"):
        _need("m1i, m2i, sd1i, sd2i, n1i, n2i", m1i, m2i, sd1i, sd2i, n1i, n2i)
        _same_len(m1i, m2i, sd1i, sd2i, n1i, n2i)

    if measure == "POMPMD":
        _need("m1i, m2i, sd1i, sd2i, n1i, n2i, mini, maxi", m1i, m2i, sd1i, sd2i, n1i, n2i, mini, maxi)
        _same_len(m1i, m2i, sd1i, sd2i, n1i, n2i, mini, maxi)
        m1i = 100 * (m1i - mini) / (maxi - mini)
        m2i = 100 * (m2i - mini) / (maxi - mini)
        sd1i = 100 * sd1i / (maxi - mini)
        sd2i = 100 * sd2i / (maxi - mini)

    if measure == "VR":
        _need("sd1i, sd2i, n1i, n2i", sd1i, sd2i, n1i, n2i)
        _same_len(sd1i, sd2i, n1i, n2i)

    if measure == "SMD1":
        _need("m1i, m2i, sd2i, n1i, n2i", m1i, m2i, sd2i, n1i, n2i)
        _same_len(m1i, m2i, sd2i, n1i, n2i)

    k_all = len(n1i)
    subset, s = _prep(o, k_all, m1i=m1i, m2i=m2i, sd1i=sd1i, sd2i=sd2i, n1i=n1i, n2i=n2i)
    m1i, m2i, sd1i, sd2i, n1i, n2i = (s[x] for x in ("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i"))

    sds = [x for x in (sd1i, sd2i) if x is not None]
    if _anyt(np.concatenate(sds) < 0):
        raise ValueError("One or more standard deviations are negative.")
    if _anyt(np.concatenate([n1i, n2i]) <= 0):
        raise ValueError("One or more group sizes are <= 0.")

    ni_u = n1i + n2i
    k = len(n1i)
    ni = ni_u
    nan_k = _na_full(k)
    m1i = nan_k if m1i is None else m1i
    m2i = nan_k if m2i is None else m2i
    sd1i = nan_k if sd1i is None else sd1i

    if measure in ("SMD1", "SMD1H"):
        mi, sdpi, npi = n2i - 1, sd2i, n2i
    else:
        mi = ni - 2
        sdpi = np.sqrt(((n1i - 1) * sd1i ** 2 + (n2i - 1) * sd2i ** 2) / mi)
        npi = ni
    di = (m1i - m2i) / sdpi

    yi = vi = None
    if measure in ("MD", "POMPMD"):
        yi = m1i - m2i
        vt = _vtp(vtype, k, {"LS", "UB", "HO"}, "For this outcome measure, 'vtype' must be either 'LS', 'UB', or 'HO'.")
        sv = sd1i ** 2 / n1i + sd2i ** 2 / n2i
        vi = _vsel(vt, LS=sv, UB=sv, HO=sdpi ** 2 * (1 / n1i + 1 / n2i))

    if measure in ("SMD", "SMD1"):
        cmi = _cmicalc(mi, correct)
        yi = cmi * di
        mnwyi = _wmean(yi, ni)
        vt = _vtp(vtype, k, {"LS", "LS2", "LS3", "UB", "AV", "H0"},
                  "For this outcome measure, 'vtype' must be either 'LS', 'LS2', 'UB', or 'H0'.")
        vi = _vsel(vt,
                   LS=1 / n1i + 1 / n2i + yi ** 2 / (2 * npi),
                   LS2=cmi ** 2 * (1 / n1i + 1 / n2i + di ** 2 / (2 * npi)),
                   LS3=1 / n1i + 1 / n2i + yi ** 2 / (2 * (npi - 3.94)),
                   UB=1 / n1i + 1 / n2i + (1 - (mi - 2) / (mi * cmi ** 2)) * yi ** 2,
                   AV=1 / n1i + 1 / n2i + mnwyi ** 2 / (2 * npi),
                   H0=np.where(mi > 2, cmi ** 2 * (1 / n1i + 1 / n2i) * mi / (mi - 2), NA))

    if measure == "SMDH":
        cmi = _cmicalc(mi, correct)
        sdpi = np.sqrt((sd1i ** 2 + sd2i ** 2) / 2)
        di = (m1i - m2i) / sdpi
        yi = cmi * di
        vt = _vtp(vtype, k, {"LS", "LS2", "LS3"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        vi = _vsel(vt,
                   LS=yi ** 2 * (sd1i ** 4 / (n1i - 1) + sd2i ** 4 / (n2i - 1)) / (8 * sdpi ** 4)
                   + (sd1i ** 2 / (n1i - 1) + sd2i ** 2 / (n2i - 1)) / sdpi ** 2,
                   LS2=sd1i ** 2 / (n1i * sdpi ** 2) + sd2i ** 2 / (n2i * sdpi ** 2)
                   + yi ** 2 / (8 * sdpi ** 4) * (sd1i ** 4 / n1i + sd2i ** 4 / n2i),
                   LS3=sd1i ** 2 / (n1i * sdpi ** 2) + sd2i ** 2 / (n2i * sdpi ** 2)
                   + yi ** 2 / (8 * sdpi ** 4) * (sd1i ** 4 / (n1i - 1) + sd2i ** 4 / (n2i - 1)))

    if measure == "SMD1H":
        cmi = _cmicalc(mi, correct)
        yi = cmi * di
        vi = (sd1i ** 2 / sd2i ** 2) / (n1i - 1) + 1 / (n2i - 1) + yi ** 2 / (2 * (n2i - 1))

    if measure == "ROM":
        if correct:
            yi = np.log(m1i / m2i) + 1 / 2 * (sd1i ** 2 / (n1i * m1i ** 2) - sd2i ** 2 / (n2i * m2i ** 2))
        else:
            yi = np.log(m1i / m2i)
        # R: log() of a negative ratio gives NaN with the warning "NaNs produced"
        if np.any(np.isnan(yi) & ~(np.isnan(m1i) | np.isnan(m2i) | np.isnan(sd1i) | np.isnan(sd2i)
                                    | np.isnan(n1i) | np.isnan(n2i))):
            warnings.warn("NaNs produced", MetaforWarning, stacklevel=2)
        mn1wcvi, mn2wcvi = _wmean(sd1i / m1i, n1i), _wmean(sd2i / m2i, n2i)
        ok = ~(np.isnan(n1i) | np.isnan(n2i) | np.isnan(sd1i / m1i) | np.isnan(sd2i / m2i))
        mnwcvi = (np.sum((n1i * (sd1i / m1i))[ok]) + np.sum((n2i * (sd2i / m2i))[ok])) / np.sum((n1i + n2i)[ok])
        vt = _vtp(vtype, k, {"LS", "HO", "AV", "AVHO", "LS2"},
                  "For this outcome measure, 'vtype' must be either 'LS', 'LS2', 'HO', 'AV', or 'AVHO'.")
        ls = sd1i ** 2 / (n1i * m1i ** 2) + sd2i ** 2 / (n2i * m2i ** 2)
        vi = _vsel(vt, LS=ls,
                   HO=sdpi ** 2 / (n1i * m1i ** 2) + sdpi ** 2 / (n2i * m2i ** 2),
                   AV=mn1wcvi ** 2 / n1i + mn2wcvi ** 2 / n2i,
                   AVHO=mnwcvi ** 2 * (1 / n1i + 1 / n2i),
                   LS2=ls + sd1i ** 4 / (2 * n1i ** 2 * m1i ** 4) + sd2i ** 4 / (2 * n2i ** 2 * m2i ** 4))

    if measure in ("RPB", "ZPB"):
        hi = mi / n1i + mi / n2i
        yi = di / np.sqrt(di ** 2 + hi)
        vt = _vtp(vtype, k, {"ST", "CS", "LS"}, "For this outcome measure, 'vtype' must be either 'ST', 'CS', or 'LS'.")
        st = hi ** 2 / (hi + di ** 2) ** 3 * (1 / n1i + 1 / n2i + di ** 2 / (2 * ni))
        cs = (1 - yi ** 2) ** 2 * (ni * yi ** 2 / (4 * n1i * n2i) + (2 - 3 * yi ** 2) / (2 * ni))
        vi = _vsel(vt, ST=st, LS=st, CS=cs)

    if measure in ("RBIS", "ZBIS"):
        hi = mi / n1i + mi / n2i
        yi = di / np.sqrt(di ** 2 + hi)
        p1i, p2i = n1i / ni, n2i / ni
        zi = -_ndtri(p1i)  # qnorm(p1i, lower.tail=FALSE)
        fzi = np.exp(-zi ** 2 / 2) / math.sqrt(2 * math.pi)
        yi = np.sqrt(p1i * p2i) / fzi * yi
        yi_t = np.where(np.abs(yi) > 1, np.sign(yi), yi)
        vi = 1 / (ni - 1) * (p1i * p2i / fzi ** 2 - (3 / 2 + (1 - p1i * zi / fzi) * (1 + p2i * zi / fzi)) * yi_t ** 2 + yi_t ** 4)

    if measure in ("ZPB", "ZBIS"):
        vi = vi / (1 - np.where(yi ** 2 > 1, 1, yi ** 2)) ** 2
        yi = transf_rtoz(yi)

    if measure in ("D2OR", "D2ORL"):
        yi = math.pi / math.sqrt(3) * di
        vi = math.pi ** 2 / 3 * (1 / n1i + 1 / n2i + di ** 2 / (2 * ni))

    if measure == "D2ORN":
        yi = 1.65 * di
        vi = 1.65 ** 2 * (1 / n1i + 1 / n2i + di ** 2 / (2 * ni))

    if measure == "VR":
        if correct:
            yi = np.log(sd1i / sd2i) + 1 / (2 * (n1i - 1)) - 1 / (2 * (n2i - 1))
        else:
            yi = np.log(sd1i / sd2i)
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        vi = _vsel(vt, LS=1 / (2 * (n1i - 1)) + 1 / (2 * (n2i - 1)),
                   LS2=1 / 2 * (n1i / (n1i - 1) ** 2 + n2i / (n2i - 1) ** 2))

    if measure == "CVR":
        if correct:
            yi = (np.log(sd1i / m1i) - np.log(sd2i / m2i) + 1 / (2 * (n1i - 1)) - 1 / (2 * (n2i - 1))
                  + 1 / 2 * (sd2i ** 2 / (n2i * m2i ** 2) - sd1i ** 2 / (n1i * m1i ** 2)))
        else:
            yi = np.log(sd1i / m1i) - np.log(sd2i / m2i)
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        vi = _vsel(vt, LS=1 / (2 * (n1i - 1)) + sd1i ** 2 / (n1i * m1i ** 2) + 1 / (2 * (n2i - 1)) + sd2i ** 2 / (n2i * m2i ** 2),
                   LS2=sd1i ** 2 / (n1i * m1i ** 2) + sd2i ** 2 / (n2i * m2i ** 2) + sd1i ** 4 / (2 * n1i ** 2 * m1i ** 4)
                   + sd2i ** 4 / (2 * n2i ** 2 * m2i ** 4) + 1 / 2 * (n1i / (n1i - 1) ** 2 + n2i / (n2i - 1) ** 2))

    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# CLES / AUC from the AUC value (R lines 1301-1378) and from means/SDs (R lines 1380-1522)
# ---------------------------------------------------------------------------

def _cles(measure, a, o):
    ai, n1i, n2i, mi = (a[x] for x in ("ai", "n1i", "n2i", "mi"))
    _need("ai, n1i, n2i", ai, n1i, n2i)
    _same_len(ai, n1i, n2i, mi)
    if mi is None:
        mi = np.zeros(len(ai))
    mi = mi.copy()
    mi[np.isnan(mi)] = 0
    k_all = len(ai)
    subset, s = _prep(o, k_all, ai=ai, n1i=n1i, n2i=n2i, mi=mi)
    ai, n1i, n2i, mi = (s[x] for x in ("ai", "n1i", "n2i", "mi"))
    if _anyt(np.concatenate([n1i, n2i]) <= 0):
        raise ValueError("One or more group sizes are <= 0.")
    if _anyt(ai < 0) or _anyt(ai > 1):
        raise ValueError("One or more AUC values are < 0 or > 1.")
    if _anyt(mi < 0) or _anyt(mi > 1):
        raise ValueError("One or more 'mi' values are < 0 or > 1.")
    ni_u = n1i + n2i
    k = len(ai)
    yi = ai
    navgi = (n1i + n2i) / 2
    q0 = ai * (1 - ai)
    q1 = ai / (2 - ai)
    q2 = 2 * ai ** 2 / (1 + ai)
    vt = _vtp(o.vtype, k, {"LS", "LS2", "H0", "MAX"}, "For this outcome measure, 'vtype' must be 'LS' or 'LS2'.")
    vi = _vsel(vt,
               LS=q0 / ((n1i - 1) * (n2i - 1)) * (2 * navgi - 1 - (3 * navgi - 3) / ((2 - ai) * (1 + ai))),
               LS2=(q0 - mi / 4 + (n1i - 1) * (q1 - ai ** 2) + (n2i - 1) * (q2 - ai ** 2)) / ((n1i - 1) * (n2i - 1)),
               H0=(n1i + n2i + 1) / (12 * n1i * n2i),
               MAX=q0 / (np.minimum(n1i, n2i) - 1))
    return yi, vi, ni_u, k_all, subset


def _clesn(measure, a, o):
    m1i, m2i, sd1i, sd2i, n1i, n2i, di, ti, pi, ai = (a[x] for x in ("m1i", "m2i", "sd1i", "sd2i", "n1i", "n2i",
                                                                    "di", "ti", "pi", "ai"))
    _same_len(m1i, m2i, sd1i, sd2i, n1i, n2i, di, ti, pi, ai)
    if not _all_specified(n1i, n2i):
        raise ValueError("Cannot compute outcomes. Check that all of the required information is specified\n"
                         "  via the appropriate arguments.")
    k_all = _maxlen(m1i, m2i, sd1i, sd2i, n1i, n2i, di, ti, pi, ai)
    vt = _vlist(o.vtype)
    if len(vt) == 1:
        vt = vt * k_all
    vt = np.array(vt + [None] * (k_all - len(vt)), dtype=object)
    if sd1i is None or sd2i is None:
        sd1i = _na_full(k_all)
        sd2i = _na_full(k_all)
    ti = _replmiss(ti, _convp2t(pi, n1i + n2i - 2))
    if ti is not None:
        di = _replmiss(di, ti * np.sqrt(1 / n1i + 1 / n2i))
    if di is not None:
        vt[~np.isnan(di)] = "HO"
    sdpi = np.where(vt == "HO", np.sqrt(((n1i - 1) * sd1i ** 2 + (n2i - 1) * sd2i ** 2) / (n1i + n2i - 2)),
                    np.sqrt((sd1i ** 2 + sd2i ** 2) / 2))
    if m1i is not None and m2i is not None:
        di = _replmiss(di, (m1i - m2i) / sdpi)
    if di is not None:
        ai = _replmiss(ai, _ndtr(di / math.sqrt(2)))
    if ai is None:
        raise ValueError("Cannot find the object/variable ('qnorm(ai) * sqrt(2)') specified for the 'y' argument.")
    di = _replmiss(di, _ndtri(ai) * math.sqrt(2))
    k_all = len(ai)
    sdsmiss = np.isnan(sd1i) | np.isnan(sd2i)
    sd1i = np.where(sdsmiss, 1, sd1i)
    sd2i = np.where(sdsmiss, 1, sd2i)
    vt[sdsmiss] = "HO"
    subset, s = _prep(o, k_all, vtype=vt, ai=ai, di=di, sd1i=sd1i, sd2i=sd2i, n1i=n1i, n2i=n2i)
    vt, ai, di, sd1i, sd2i, n1i, n2i = (s[x] for x in ("vtype", "ai", "di", "sd1i", "sd2i", "n1i", "n2i"))
    if _anyt(np.concatenate([sd1i, sd2i]) < 0):
        raise ValueError("One or more standard deviations are negative.")
    if _anyt(np.concatenate([n1i, n2i]) <= 0):
        raise ValueError("One or more group sizes are <= 0.")
    if _anyt(ai < 0) or _anyt(ai > 1):
        raise ValueError("One or more AUC values are < 0 or > 1.")
    ni_u = n1i + n2i
    yi = ai
    if not all(x in {"LS", "LS2", "LS3", "HO", "H0"} for x in vt):
        raise ValueError("For this outcome measure, 'vtype' must be 'LS' or 'HO'.")
    vri = sd1i ** 2 / (sd1i ** 2 + sd2i ** 2)
    pi_ = math.pi
    vi = _vsel(vt,
               LS=np.exp(-di ** 2 / 2) / (8 * pi_) * (di ** 2 * vri ** 2 / (n1i - 1) + di ** 2 * (1 - vri) ** 2 / (n2i - 1)
                                                      + 4 * vri / (n1i - 1) + 4 * (1 - vri) / (n2i - 1)),
               LS2=np.exp(-di ** 2 / 2) / (8 * pi_) * (di ** 2 * vri ** 2 / n1i + di ** 2 * (1 - vri) ** 2 / n2i
                                                       + 4 * vri / n1i + 4 * (1 - vri) / n2i),
               LS3=np.exp(-di ** 2 / 2) / (8 * pi_) * (di ** 2 * vri ** 2 / (n1i - 1) + di ** 2 * (1 - vri) ** 2 / (n2i - 1)
                                                       + 4 * vri / n1i + 4 * (1 - vri) / n2i),
               HO=np.exp(-di ** 2 / 2) / (4 * pi_) * (1 / n1i + 1 / n2i + di ** 2 / (2 * (n1i + n2i))),
               H0=1 / (8 * pi_) * (4 * vri / (n1i - 1) + 4 * (1 - vri) / (n2i - 1)))
    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# correlations (R lines 1525-1645) and (semi-)partial correlations (R lines 1649-1782)
# ---------------------------------------------------------------------------

def _correlation(measure, a, o):
    ri, ni, ti, pi = a["ri"], a["ni"], a["ti"], a["pi"]
    vtype = o.vtype
    _same_len(ri, ni, ti, pi)
    ti = _replmiss(ti, _convp2t(pi, (ni - 2) if ni is not None else None))
    if ti is not None and ni is not None:
        ri = _replmiss(ri, ti / np.sqrt(ti ** 2 + ni - 2))
    _need("ri, ni (and ti, pi)", ri, ni)
    k_all = len(ri)
    subset, s = _prep(o, k_all, ri=ri, ni=ni)
    ri, ni = s["ri"], s["ni"]
    if _anyt(np.abs(ri) > 1):
        raise ValueError("One or more correlations are > 1 or < -1.")
    if _anyt(ni <= 0):
        raise ValueError("One or more sample sizes are <= 0.")
    vl = _vlist(vtype)
    if measure != "UCOR":
        if any(x is None for x in vl):
            raise ValueError("missing value where TRUE/FALSE needed")
        if any(x == "UB" for x in vl):
            raise ValueError("Use of vtype='UB' only permitted when measure='UCOR'.")
    if measure == "UCOR" and _anyt(ni <= 4):
        warnings.warn("Cannot compute the bias-corrected correlation coefficient when ni <= 4.", MetaforWarning)
    if measure == "ZCOR" and _anyt(ni <= 3):
        warnings.warn("Cannot estimate the sampling variance when ni <= 3.", MetaforWarning)
    ni_u = ni
    k = len(ri)

    if measure == "COR":
        yi = ri
    if measure == "UCOR":
        yi = ri * _fcalc(1 / 2, 1 / 2, (ni - 2) / 2, 1 - ri ** 2)

    if measure in ("COR", "UCOR"):
        mnwyi = _wmean(yi, ni)
        if measure == "COR":
            vt = _vtp(vtype, k, {"LS", "UB", "AV", "H0", "H0a", "H0b"},
                      "For this outcome measure, 'vtype' must be either 'LS', 'UB', 'AV', or 'H0'.")
        else:
            vt = _vtp(vtype, k, {"LS", "UB", "AV"},
                      "For this outcome measure, 'vtype' must be either 'LS', 'UB', or 'AV'.")
        h0 = (1 - yi ** 2) / (ni - 2)
        vi = _vsel(vt, LS=(1 - yi ** 2) ** 2 / (ni - 1),
                   UB=yi ** 2 - (1 - (ni - 3) / (ni - 2) * (1 - ri ** 2) * _fcalc(1, 1, ni / 2, 1 - ri ** 2)),
                   AV=(1 - mnwyi ** 2) ** 2 / (ni - 1),
                   H0=h0, H0a=h0, H0b=1 / ni)

    if measure == "ZCOR":
        yi = transf_rtoz(ri)
        vi = 1 / (ni - 3)

    vi = np.where(ni <= 3, NA, vi)
    return yi, vi, ni_u, k_all, subset


def _pcor(measure, a, o):
    ri, ti, mi, ni, pi, r2i = (a[x] for x in ("ri", "ti", "mi", "ni", "pi", "r2i"))
    vtype = o.vtype
    _same_len(ri, ti, mi, ni, pi, r2i)
    if pi is not None and ni is not None and mi is not None:
        ti = _replmiss(ti, _convp2t(pi, ni - mi - 1))
    if measure in ("PCOR", "ZPCOR") and ti is not None and ni is not None and mi is not None:
        ri = _replmiss(ri, ti / np.sqrt(ti ** 2 + ni - mi - 1))
    if measure in ("SPCOR", "ZSPCOR") and ti is not None and ni is not None and mi is not None and r2i is not None:
        ri = _replmiss(ri, ti * np.sqrt(1 - r2i) / np.sqrt(ni - mi - 1))
    if measure in ("PCOR", "ZPCOR") and not _all_specified(ri, mi, ni):
        raise ValueError("Cannot compute outcomes. Check that all of the required information is specified\n"
                         "  via the appropriate arguments (i.e., ri, ti, mi, ni (and pi)).")
    if measure in ("SPCOR", "ZSPCOR") and not _all_specified(ri, mi, ni, r2i):
        raise ValueError("Cannot compute outcomes. Check that all of the required information is specified\n"
                         "  via the appropriate arguments (i.e., ri, ti, mi, ni, r2i (and pi)).")
    k_all = len(ri)
    subset, s = _prep(o, k_all, ri=ri, mi=mi, ni=ni, r2i=r2i)
    ri, mi, ni, r2i = (s[x] for x in ("ri", "mi", "ni", "r2i"))
    if _anyt(np.abs(ri) > 1):
        raise ValueError("One or more (semi-)partial correlations are > 1 or < -1.")
    if measure in ("SPCOR", "ZSPCOR") and _anyt((r2i > 1) | (r2i < 0)):
        raise ValueError("One or more R^2 values are > 1 or < 0.")
    if _anyt(ni <= 0):
        raise ValueError("One or more sample sizes are <= 0.")
    if _anyt(mi <= 0):
        raise ValueError("One or more mi values are <= 0.")
    if _anyt(ni - mi - 1 <= 0):
        raise ValueError("One or more dfs are <= 0.")
    ni_u = ni
    k = len(ri)
    yi = vi = None

    if measure == "PCOR":
        yi = ri
        mnwyi = _wmean(yi, ni)
        vt = _vtp(vtype, k, {"LS", "AV"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        vi = _vsel(vt, LS=(1 - yi ** 2) ** 2 / (ni - mi), AV=(1 - mnwyi ** 2) ** 2 / (ni - mi))

    if measure == "ZPCOR":
        yi = transf_rtoz(ri)
        vi = 1 / (ni - mi - 2)

    if measure in ("SPCOR", "ZSPCOR"):
        yi = ri
        mnwyi = _wmean(yi, ni)
        vt = _vtp(vtype, k, {"LS", "AV"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        vi = _vsel(vt,
                   LS=(r2i ** 2 - 2 * r2i + (r2i - yi ** 2) + 1 - (r2i - yi ** 2) ** 2) / ni,
                   AV=(r2i ** 2 - 2 * r2i + (r2i - mnwyi ** 2) + 1 - (r2i - mnwyi ** 2) ** 2) / ni)

    if measure == "ZSPCOR":
        vi = vi / (1 - np.where(yi ** 2 > 1, 1, yi ** 2)) ** 2
        yi = transf_rtoz(yi)

    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# R^2 (R lines 1844-1975)
# ---------------------------------------------------------------------------

def _r2(measure, a, o):
    r2i, mi, ni, fi, pi = (a[x] for x in ("r2i", "mi", "ni", "fi", "pi"))
    vtype = o.vtype
    _same_len(r2i, mi, ni)
    if pi is not None and mi is not None and ni is not None:
        fi = _replmiss(fi, _convp2f(pi, mi, ni - mi - 1))
    if fi is not None and mi is not None and ni is not None:
        r2i = _replmiss(r2i, mi * fi / (mi * fi + (ni - mi - 1)))
    _need("r2i, mi, ni (and fi, pi)", r2i, mi, ni)
    k_all = len(r2i)
    subset, s = _prep(o, k_all, r2i=r2i, mi=mi, ni=ni)
    r2i, mi, ni = (s[x] for x in ("r2i", "mi", "ni"))
    if _anyt((r2i > 1) | (r2i < 0)):
        raise ValueError("One or more R^2 values are > 1 or < 0.")
    if _anyt(ni <= 0):
        raise ValueError("One or more sample sizes are <= 0.")
    if _anyt(mi <= 0):
        raise ValueError("One or more mi values are <= 0.")
    if _anyt(ni - mi - 1 <= 0):
        raise ValueError("One or more dfs are <= 0.")
    ni_u = ni
    k = len(r2i)
    yi = vi = None

    if measure == "R2":
        yi = r2i
        mnwyi = _wmean(yi, ni)
        vt = _vtp(vtype, k, {"LS", "AV", "LS2", "AV2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        vi = _vsel(vt, LS=4 * yi * (1 - yi) ** 2 / ni,
                   AV=4 * mnwyi * (1 - mnwyi) ** 2 / ni,
                   LS2=4 * yi * (1 - yi) ** 2 * (ni - mi - 1) ** 2 / ((ni ** 2 - 1) * (ni + 3)),
                   AV2=4 * mnwyi * (1 - mnwyi) ** 2 * (ni - mi - 1) ** 2 / ((ni ** 2 - 1) * (ni + 3)))

    if measure == "ZR2":
        if not all(x == "LS" for x in _vlist(vtype)):
            raise ValueError("For this outcome measure, 'vtype' must be 'LS'.")
        yi = transf_rtoz(np.sqrt(r2i))
        vi = 1 / ni

    if measure in ("R2F", "ZR2F"):
        yi = r2i
        vi = _na_full(k)
        if not all(x == "LS" for x in _vlist(vtype)):
            raise ValueError("For this outcome measure, 'vtype' must be 'LS'.")
        R2s = np.linspace(0.0001, 0.9999, 10 ** 5)
        dR = R2s[1] - R2s[0]
        for i in range(k):
            if np.isnan(r2i[i]) or np.isnan(mi[i]) or np.isnan(ni[i]):
                continue
            Fval = (ni[i] - mi[i] - 1) / mi[i] * r2i[i] / (1 - r2i[i])
            ncps = (mi[i] + ni[i] - mi[i]) * R2s / (1 - R2s)
            den = stats.ncf.pdf(Fval, mi[i], ni[i] - mi[i] - 1, ncps)
            if Fval == 0 and mi[i] == 2:    # scipy gives 0 at x = 0 for df1 = 2; R (dnbeta) gives exp(-ncp/2)
                den = np.exp(-ncps / 2)
            tz = np.sum(np.diff(R2s) * (den[1:] + den[:-1])) / 2
            den = den / tz
            vi[i] = np.sum(dR * R2s ** 2 * den) - np.sum(dR * R2s * den) ** 2

    if measure == "ZR2F":
        vi = vi / (1 - yi ** 2) ** 2
        yi = transf_rtoz(np.sqrt(r2i))

    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# single proportions (R lines 1977-2258)
# ---------------------------------------------------------------------------

def _proportion(measure, a, o):
    xi, mi, ni = a["xi"], a["mi"], a["ni"]
    to, add, vtype, addyi, addvi = o.to, o.add, o.vtype, o.addyi, o.addvi
    _same_len(xi, mi, ni)
    if _all_specified(ni, xi, mi) and _anyt(~np.isnan(ni) & ~np.isnan(xi + mi) & (ni != xi + mi)):
        raise ValueError("One or more 'ni' values are not equal to 'xi + mi'.")
    if ni is not None and xi is not None:
        mi = _replmiss(mi, ni - xi)
    _need("xi, mi or xi, ni", xi, mi)
    k_all = len(xi)
    subset, s = _prep(o, k_all, xi=xi, mi=mi)
    xi, mi = s["xi"].copy(), s["mi"].copy()
    ni = xi + mi
    if _anyt(xi > ni):
        raise ValueError("One or more event counts are larger than the corresponding group sizes.")
    if _anyt(np.concatenate([xi, mi]) < 0):
        raise ValueError("One or more counts are negative.")
    if _anyt(ni <= 0):
        raise ValueError("One or more group sizes are <= 0.")
    ni_u = ni
    k = len(xi)
    xi_u, mi_u = xi.copy(), mi.copy()
    id0 = (xi == 0) | (mi == 0)
    xi, mi = _add_to1([xi, mi], to, add, id0, k)
    ni = xi + mi
    pri_u, pri = xi_u / ni_u, xi / ni
    yi = vi = None

    if measure in ("PR", "PLN", "PLO"):
        mnwpri = _wmean(pri, ni) if addvi else _wmean(pri_u, ni_u)
        x_, m_, n_, p_ = (xi, mi, ni, pri) if addvi else (xi_u, mi_u, ni_u, pri_u)

    if measure == "PR":
        yi = pri if addyi else pri_u
        vt = _vtp(vtype, k, {"LS", "UB", "AV"}, "For this outcome measure, 'vtype' must be either 'LS', 'UB', or 'AV'.")
        vi = _vsel(vt, LS=p_ * (1 - p_) / n_, UB=p_ * (1 - p_) / (n_ - 1), AV=mnwpri * (1 - mnwpri) / n_)
    if measure == "PLN":
        yi = np.log(pri if addyi else pri_u)
        vt = _vtp(vtype, k, {"LS", "AV"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        vi = _vsel(vt, LS=1 / x_ - 1 / n_, AV=1 / (mnwpri * n_) - 1 / n_)
    if measure == "PLO":
        pp = pri if addyi else pri_u
        yi = np.log(pp / (1 - pp))
        vt = _vtp(vtype, k, {"LS", "AV"}, "For this outcome measure, 'vtype' must be either 'LS' or 'AV'.")
        vi = _vsel(vt, LS=1 / x_ + 1 / m_, AV=1 / (mnwpri * n_) + 1 / ((1 - mnwpri) * n_))
    if measure == "PRZ":
        yi = _ndtri(pri)
        vi = 2 * math.pi * pri * (1 - pri) * np.exp(yi ** 2) / ni
    if measure == "PAS":
        yi = np.arcsin(np.sqrt(pri))
        vi = 1 / (4 * ni)
    if measure == "PFT":
        yi = 1 / 2 * (np.arcsin(np.sqrt(xi / (ni + 1))) + np.arcsin(np.sqrt((xi + 1) / (ni + 1))))
        vi = 1 / (4 * ni + 2)
    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# single-group incidence rates (R lines 2262-2391)
# ---------------------------------------------------------------------------

def _rate(measure, a, o):
    xi, ti = a["xi"], a["ti"]
    _need("xi, ti", xi, ti)
    _same_len(xi, ti)
    k_all = len(xi)
    subset, s = _prep(o, k_all, xi=xi, ti=ti)
    xi, ti = s["xi"].copy(), s["ti"]
    if _anyt(xi < 0):
        raise ValueError("One or more counts are negative.")
    if _anyt(ti <= 0):
        raise ValueError("One or more person-times are <= 0.")
    ni_u = ti
    k = len(xi)
    xi_u = xi.copy()
    (xi,) = _add_to1([xi], o.to, o.add, xi == 0, k)
    iri_u, iri = xi_u / ti, xi / ti
    if measure == "IR":
        yi = iri if o.addyi else iri_u
        vi = iri / ti if o.addvi else iri_u / ti
    if measure == "IRLN":
        yi = np.log(iri if o.addyi else iri_u)
        vi = 1 / xi if o.addvi else 1 / xi_u
    if measure == "IRS":
        yi = np.sqrt(iri if o.addyi else iri_u)
        vi = 1 / (4 * ti)
    if measure == "IRFT":
        yi = 1 / 2 * (np.sqrt(iri) + np.sqrt(iri + 1 / ti))
        vi = 1 / (4 * ti)
    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# single-group means (R lines 2395-2531)
# ---------------------------------------------------------------------------

def _mean(measure, a, o):
    mi, sdi, ni, mini, maxi = (a[x] for x in ("mi", "sdi", "ni", "mini", "maxi"))
    vtype, correct = o.vtype, o.correct
    if measure in ("MN", "SMN", "MNLN", "CVLN"):
        _need("mi, sdi, ni", mi, sdi, ni)
        _same_len(mi, sdi, ni)
    if measure == "POMPMN":
        _need("mi, sdi, ni, mini, maxi", mi, sdi, ni, mini, maxi)
        _same_len(mi, sdi, ni, mini, maxi)
        mi = 100 * (mi - mini) / (maxi - mini)
        sdi = 100 * sdi / (maxi - mini)
    if measure == "SDLN":
        _need("sdi, ni", sdi, ni)
        _same_len(sdi, ni)
    k_all = len(ni)
    subset, s = _prep(o, k_all, mi=mi, sdi=sdi, ni=ni)
    mi, sdi, ni = s["mi"], s["sdi"], s["ni"]
    if _anyt(sdi < 0):
        raise ValueError("One or more standard deviations are negative.")
    if _anyt(ni <= 0):
        raise ValueError("One or more sample sizes are <= 0.")
    if measure in ("MNLN", "CVLN") and _anyt(mi < 0):
        raise ValueError("One or more means are negative.")
    ni_u = ni
    k = len(ni)
    yi = vi = None

    if measure in ("MN", "POMPMN"):
        yi = mi
        sdpi = np.sqrt(_wmean(sdi ** 2, ni - 1))
        vt = _vtp(vtype, k, {"LS", "HO"}, "For this outcome measure, 'vtype' must be either 'LS' or 'HO'.")
        vi = _vsel(vt, LS=sdi ** 2 / ni, HO=sdpi ** 2 / ni)
    if measure == "SMN":
        cmi = _cmicalc(ni - 1, correct)
        yi = cmi * mi / sdi
        vi = 1 / ni + yi ** 2 / (2 * ni)
    if measure == "MNLN":
        yi = np.log(mi)
        vi = sdi ** 2 / (ni * mi ** 2)
    if measure == "SDLN":
        yi = np.log(sdi) + 1 / (2 * (ni - 1)) if correct else np.log(sdi)
        vi = 1 / (2 * (ni - 1))
    if measure == "CVLN":
        yi = np.log(sdi / mi) + 1 / (2 * (ni - 1)) if correct else np.log(sdi / mi)
        vi = 1 / (2 * (ni - 1)) + sdi ** 2 / (ni * mi ** 2)
    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# dependent-sample (pre-post / matched) measures (R lines 2535-2942)
# ---------------------------------------------------------------------------

def _change(measure, a, o):
    m1i, m2i, sd1i, sd2i, ri, ni, di, ti, pi, mini, maxi = (a[x] for x in ("m1i", "m2i", "sd1i", "sd2i", "ri", "ni",
                                                                          "di", "ti", "pi", "mini", "maxi"))
    vtype, correct = o.vtype, o.correct
    if ri is not None:
        ri = _expand1(ri, _maxlen(m1i, m2i, sd1i, sd2i, ni, di, ti, pi))

    if measure in ("MC", "SMCRH", "SMCRP", "SMCRPH", "CLESCN", "AUCCN", "ROMC", "CVRC"):
        _need("m1i, m2i, sd1i, sd2i, ni, ri", m1i, m2i, sd1i, sd2i, ri, ni)
        _same_len(m1i, m2i, sd1i, sd2i, ri, ni)

    if measure == "POMPMC":
        _need("m1i, m2i, sd1i, sd2i, ni, mini, maxi", m1i, m2i, sd1i, sd2i, ni, ri, mini, maxi)
        _same_len(m1i, m2i, sd1i, sd2i, ni, ri, mini, maxi)
        m1i = 100 * (m1i - mini) / (maxi - mini)
        m2i = 100 * (m2i - mini) / (maxi - mini)
        sd1i = 100 * sd1i / (maxi - mini)
        sd2i = 100 * sd2i / (maxi - mini)

    if measure == "SMCC":
        _same_len(m1i, m2i, sd1i, sd2i, ri, ni, di, ti, pi)
        if pi is not None:
            ti = _replmiss(ti, _convp2t(pi, (ni - 1) if ni is not None else None))
        if ti is not None and ni is not None:
            di = _replmiss(di, ti * np.sqrt(1 / ni))
        if di is not None:
            has = ~np.isnan(di)
            m1i, m2i, sd1i, sd2i, ri = (_na_full(len(di)) if x is None else x.copy() for x in (m1i, m2i, sd1i, sd2i, ri))
            m1i[has], m2i[has], sd1i[has], sd2i[has], ri[has] = di[has], 0, 1, 1, 0.5
        _need("m1i, m2i, sd1i, sd2i, ni, ri (and di, ti, pi)", m1i, m2i, sd1i, sd2i, ri, ni)

    if measure == "SMCR":
        _need("m1i, m2i, sd1i, ni, ri", m1i, m2i, sd1i, ri, ni)
        _same_len(m1i, m2i, sd1i, ri, ni)

    if measure == "VRC":
        _need("sd1i, sd2i, ni, ri", sd1i, sd2i, ri, ni)
        _same_len(sd1i, sd2i, ri, ni)

    k_all = len(ni)
    subset, s = _prep(o, k_all, m1i=m1i, m2i=m2i, sd1i=sd1i, sd2i=sd2i, ni=ni, ri=ri)
    m1i, m2i, sd1i, sd2i, ni, ri = (s[x] for x in ("m1i", "m2i", "sd1i", "sd2i", "ni", "ri"))

    if measure != "SMCR":
        sds = [x for x in (sd1i, sd2i) if x is not None]
        if _anyt(np.concatenate(sds) < 0):
            raise ValueError("One or more standard deviations are negative.")
    else:
        if _anyt(sd1i < 0):
            raise ValueError("One or more standard deviations are negative.")
    if _anyt(np.abs(ri) > 1):
        raise ValueError("One or more correlations are > 1 or < -1.")
    if _anyt(ni <= 0):
        raise ValueError("One or more sample sizes are <= 0.")

    ni_u = ni
    k = len(ni)
    mi = ni - 1
    nan_k = _na_full(k)
    m1i = nan_k if m1i is None else m1i
    m2i = nan_k if m2i is None else m2i
    sd2i = nan_k if sd2i is None else sd2i
    sddiffi = np.sqrt(sd1i ** 2 + sd2i ** 2 - 2 * ri * sd1i * sd2i)
    sdpi = np.sqrt((sd1i ** 2 + sd2i ** 2) / 2)
    yi = vi = None

    if measure in ("MC", "POMPMC"):
        yi = m1i - m2i
        vi = sddiffi ** 2 / ni

    if measure == "SMCC":
        cmi = _cmicalc(mi, correct)
        di = (m1i - m2i) / sddiffi
        yi = cmi * di
        vt = _vtp(vtype, k, {"LS", "LS2", "UB", "H0"},
                  "For this outcome measure, 'vtype' must be either 'LS', 'LS2', 'UB', or 'H0'.")
        vi = _vsel(vt, LS=1 / ni + yi ** 2 / (2 * ni),
                   LS2=cmi ** 2 * (1 / ni + di ** 2 / (2 * ni)),
                   UB=1 / ni + (1 - (mi - 2) / (mi * cmi ** 2)) * yi ** 2,
                   H0=np.where(mi > 2, cmi ** 2 / ni * mi / (mi - 2), NA))

    if measure == "SMCR":
        cmi = _cmicalc(mi, correct)
        di = (m1i - m2i) / sd1i
        yi = cmi * di
        vt = _vtp(vtype, k, {"LS", "LS2", "UB", "H0"},
                  "For this outcome measure, 'vtype' must be either 'LS', 'LS2', 'UB', or 'H0'.")
        rui = ri * _fcalc(1 / 2, 1 / 2, (ni - 2) / 2, 1 - ri ** 2)
        vi = _vsel(vt, LS=2 * (1 - ri) / ni + yi ** 2 / (2 * ni),
                   LS2=cmi ** 2 * (2 * (1 - ri) / ni + di ** 2 / (2 * ni)),
                   UB=2 * (1 - rui) / ni + (1 - (mi - 2) / (mi * cmi ** 2)) * yi ** 2,
                   H0=np.where(mi > 2, cmi ** 2 * 2 * (1 - rui) / ni * mi / (mi - 2), NA))

    if measure == "SMCRH":
        cmi = _cmicalc(mi, correct)
        di = (m1i - m2i) / sd1i
        yi = cmi * di
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        vi = _vsel(vt, LS=sddiffi ** 2 / (sd1i ** 2 * (ni - 1)) + yi ** 2 / (2 * (ni - 1)),
                   LS2=sddiffi ** 2 / (sd1i ** 2 * ni) + yi ** 2 / (2 * ni))

    if measure == "SMCRP":
        mi = 2 * (ni - 1) / (1 + ri ** 2)
        cmi = _cmicalc(mi, correct)
        di = (m1i - m2i) / sdpi
        yi = cmi * di
        vt = _vtp(vtype, k, {"LS"}, "For this outcome measure, 'vtype' must be 'LS'.")
        vi = _vsel(vt, LS=2 * (1 - ri) / ni + yi ** 2 * (1 + ri ** 2) / (4 * ni))

    if measure == "SMCRPH":
        mi = 2 * (ni - 1) / (1 + ri ** 2)
        cmi = _cmicalc(mi, correct)
        di = (m1i - m2i) / sdpi
        yi = cmi * di
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be 'LS' or 'LS2'.")
        cc = sd1i ** 4 + sd2i ** 4 + 2 * ri ** 2 * sd1i ** 2 * sd2i ** 2
        vi = _vsel(vt, LS=sddiffi ** 2 / (sdpi ** 2 * (ni - 1)) + yi ** 2 * cc / (8 * sdpi ** 4 * (ni - 1)),
                   LS2=sddiffi ** 2 / (sdpi ** 2 * ni) + yi ** 2 * cc / (8 * sdpi ** 4 * ni))

    if measure in ("CLESCN", "AUCCN"):
        di = (m1i - m2i) / sdpi
        yi = _ndtr(di / math.sqrt(2))
        vi = np.exp(-di ** 2 / 2) / (4 * math.pi) * (
            sddiffi ** 2 / (sdpi ** 2 * (ni - 1))
            + di ** 2 * (sd1i ** 4 + sd2i ** 4 + 2 * ri ** 2 * sd1i ** 2 * sd2i ** 2) / (8 * sdpi ** 4 * (ni - 1)))

    if measure == "ROMC":
        if correct:
            yi = np.log(m1i / m2i) + 1 / 2 * (sd1i ** 2 / (ni * m1i ** 2) - sd2i ** 2 / (ni * m2i ** 2))
        else:
            yi = np.log(m1i / m2i)
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        ls = sd1i ** 2 / (ni * m1i ** 2) + sd2i ** 2 / (ni * m2i ** 2) - 2 * ri * sd1i * sd2i / (m1i * m2i * ni)
        vi = _vsel(vt, LS=ls,
                   LS2=ls + sd1i ** 4 / (2 * ni ** 2 * m1i ** 4) + sd2i ** 4 / (2 * ni ** 2 * m2i ** 4)
                   - ri ** 2 * sd1i ** 2 * sd2i ** 2 / (ni ** 2 * m1i ** 2 * m2i ** 2))

    if measure == "VRC":
        yi = np.log(sd1i / sd2i)
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        vi = _vsel(vt, LS=(1 - ri ** 2) / (ni - 1), LS2=(1 - ri ** 2) / (ni - 1) + (1 - ri ** 4) / (ni - 1) ** 2)

    if measure == "CVRC":
        if correct:
            yi = np.log(sd1i / m1i) - np.log(sd2i / m2i) + 1 / 2 * (sd2i ** 2 / (ni * m2i ** 2) - sd1i ** 2 / (ni * m1i ** 2))
        else:
            yi = np.log(sd1i / m1i) - np.log(sd2i / m2i)
        vt = _vtp(vtype, k, {"LS", "LS2"}, "For this outcome measure, 'vtype' must be either 'LS' or 'LS2'.")
        ls = (sd1i ** 2 / (ni * m1i ** 2) + sd2i ** 2 / (ni * m2i ** 2) - 2 * ri * sd1i * sd2i / (m1i * m2i * ni)
              + (1 - ri ** 2) / (ni - 1))
        vi = _vsel(vt, LS=ls,
                   LS2=sd1i ** 2 / (ni * m1i ** 2) + sd2i ** 2 / (ni * m2i ** 2) - 2 * ri * sd1i * sd2i / (m1i * m2i * ni)
                   + sd1i ** 4 / (2 * ni ** 2 * m1i ** 4) + sd2i ** 4 / (2 * ni ** 2 * m2i ** 4)
                   - ri ** 2 * sd1i ** 2 * sd2i ** 2 / (ni ** 2 * m1i ** 2 * m2i ** 2)
                   + (1 - ri ** 2) / (ni - 1) + (1 - ri ** 4) / (ni - 1) ** 2)

    return yi, vi, ni_u, k_all, subset


# ---------------------------------------------------------------------------
# alpha measures and REH (R lines 2946-3040)
# ---------------------------------------------------------------------------

def _alpha(measure, a, o):
    ai, mi, ni = a["ai"], a["mi"], a["ni"]
    _need("ai, mi, ni", ai, mi, ni)
    _same_len(ai, mi, ni)
    k_all = len(ai)
    subset, s = _prep(o, k_all, ai=ai, mi=mi, ni=ni)
    ai, mi, ni = (s[x] for x in ("ai", "mi", "ni"))
    if _anyt(ai > 1):
        raise ValueError("One or more alpha values are > 1.")
    if _anyt(mi < 2):
        raise ValueError("One or more mi values are < 2.")
    if _anyt(ni <= 0):
        raise ValueError("One or more sample sizes are <= 0.")
    ni_u = ni
    if measure == "ARAW":
        yi = ai
        vi = 2 * mi * (1 - ai) ** 2 / ((mi - 1) * (ni - 2))
    if measure == "AHW":
        yi = 1 - (1 - ai) ** (1 / 3)
        vi = 18 * mi * (ni - 1) * (1 - ai) ** (2 / 3) / ((mi - 1) * (9 * ni - 11) ** 2)
    if measure == "ABT":
        yi = -np.log(1 - ai)
        vi = 2 * mi / ((mi - 1) * (ni - 2))
    return yi, vi, ni_u, k_all, subset


def _reh(measure, a, o):
    ai, bi, ci = a["ai"], a["bi"], a["ci"]
    _need("ai, bi, ci", ai, bi, ci)
    _same_len(ai, bi, ci)
    k_all = len(ai)
    subset, s = _prep(o, k_all, ai=ai, bi=bi, ci=ci)
    ai, bi, ci = (s[x] for x in ("ai", "bi", "ci"))
    if _anyt(ai < 0) or _anyt(bi < 0) or _anyt(ci < 0):
        raise ValueError("One or more group sizes are negative.")
    ni = ai + bi + ci
    ni_u = ni
    p0i, p1i, p2i = ai / ni, bi / ni, ci / ni
    yi = np.log(p1i) - np.log(2 * np.sqrt(p0i * p2i))
    vi = ((1 - p1i) / (4 * p0i * p2i) + 1 / p1i) / ni
    return yi, vi, ni_u, k_all, subset
