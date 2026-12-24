# SPDX-License-Identifier: GPL-2.0-or-later
#
# Python version of metafor 5.3-4 (pinned commit 0031b3e) R/contrmat.r, R/pairmat.r, R/vec2mat.r and the exported
# wrapper of R/cmicalc.r. Original R code Copyright (C) Wolfgang Viechtbauer; GPL-2.0-or-later.
"""Contrast, pairwise-comparison and vector-to-matrix helpers.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.

* :func:`contrmat` -- R ``contrmat()``: contrast-matrix columns for (network) meta-analysis data.
* :func:`pairmat` -- R ``pairmat()``: pairwise-comparison matrix for the coefficients of a fitted model.
* :func:`vec2mat` -- R ``vec2mat()``: fill a symmetric matrix from the lower triangle.
* :func:`cmicalc` -- R ``cmicalc()``: small-sample bias correction factor.

Indices (``grp1``/``grp2`` positions, ``btt``) are 1-based, as in R.  In R, ``pairmat()`` called without a model
inside ``anova()`` / ``predict()`` takes the model those functions store in the package environment; here that
environment is the module-level dict ``_ENV`` (key ``"pairmat"``), which such callers may set.
"""

import warnings
from ._warn import MetaforWarning

import numpy as np

from .escalc import _cmicalc
from .reshape import (Factor, RFrame, _as_frame, _as_str, _charmatch, _ckey, _isna, _like_input, _make_names, _shorten,
                      _sort_unique, _wrap)
from .rma_uni import _set_btt

_ENV = {"pairmat": None}  # R: .metafor$pairmat (set by anova.rma / predict.rma in R)


# ---------------------------------------------------------------------------------------------------------------
# contrmat
# ---------------------------------------------------------------------------------------------------------------

def _is_scalar_number(v):
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, (bool, np.bool_))


def _unbox1(v):
    """length-1 list/array -> its element; otherwise the object itself (length checked by the caller)."""
    if isinstance(v, np.ndarray):
        return v.reshape(-1)[0] if v.size == 1 else v
    if isinstance(v, (list, tuple)):
        return v[0] if len(v) == 1 else v
    return v


def _length(v):
    if isinstance(v, np.ndarray):
        return v.size
    if isinstance(v, (list, tuple)):
        return len(v)
    return 1


def _varpos(arg, what, varnames):
    if arg is None:
        raise ValueError("Argument '%s' must be specified." % what)
    if _length(arg) != 1:
        raise ValueError("Argument '%s' must of length 1." % what)
    arg = _unbox1(arg)
    if not (isinstance(arg, str) or _is_scalar_number(arg)):
        raise ValueError("Argument '%s' must either be a character string or a number." % what)
    if isinstance(arg, str):
        pos = _charmatch(arg, varnames)
        if pos is None or pos == "zero":
            raise ValueError("Could not find or uniquely identify variable specified via the '%s' argument." % what)
        return pos
    pos = int(np.round(float(arg)))  # R round(): half to even, as numpy
    if pos < 1 or pos > len(varnames):
        raise ValueError("Specified position of '%s' variable does not exist in the data frame." % what)
    return pos - 1


def _labels(col):
    """as.character() of a column -> list of str/None."""
    if isinstance(col, Factor):
        return list(col.values)
    return [_as_str(v) for v in (col.tolist() if isinstance(col, np.ndarray) else list(col))]


def _factor_levels(col):
    """levels(factor(x)): sorted unique values (numbers sorted numerically) for a vector; the used levels, in
    level order, for a factor."""
    if isinstance(col, Factor):
        used = set(v for v in col.values if v is not None)
        return [l for l in col.levels if l in used]
    vals = col.tolist() if isinstance(col, np.ndarray) else list(col)
    return [_as_str(v) for v in _sort_unique(vals)]


def _table_levels(col):
    """the names of table(x): all levels of a factor, else levels(factor(x))."""
    return list(col.levels) if isinstance(col, Factor) else _factor_levels(col)


def contrmat(data=None, grp1=None, grp2=None, last=None, shorten=False, minlen=2, check=True, append=True):
    """Construct contrast-matrix columns from two group variables (R: contrmat()).

    ``grp1`` / ``grp2`` are a column name (partial matching, as R's ``charmatch()``) or a 1-based position.
    ``last`` names the group placed last (default: the most frequent level of ``grp2``; ``float('nan')`` or
    ``"NA"``-like missing -> the last level). With ``append=True`` returns an :class:`RFrame` (``data`` with the
    contrast columns added), else an R-style matrix (``RArray`` with dimnames).
    """
    if data is None:
        raise ValueError("Argument 'data' must be specified.")
    data_in, data = data, _as_frame(data)
    varnames = data.names

    p1 = _varpos(grp1, "grp1", varnames)
    g1 = data[p1]
    if any(v is None for v in _labels(g1)):
        raise ValueError("Variable specified via 'grp1' argument should not contain missing values.")
    p2 = _varpos(grp2, "grp2", varnames)
    g2 = data[p2]
    if any(v is None for v in _labels(g2)):
        raise ValueError("Variable specified via 'grp2' argument should not contain missing values.")

    if isinstance(g1, Factor) and isinstance(g2, Factor) and list(g1.levels) == list(g2.levels):
        lvls = list(g1.levels)
    else:
        # sort(union(levels(factor(grp1)), levels(factor(grp2)))) -- character sort
        lvls = sorted(dict.fromkeys(_factor_levels(g1) + _factor_levels(g2)), key=_ckey)

    lab1, lab2 = _labels(g1), _labels(g2)

    if last is None:
        # names(sort(table(grp2), decreasing = TRUE)[1]): most frequent level; ties -> first in level order
        tl = _table_levels(g2)
        counts = [sum(1 for v in lab2 if v == l) for l in tl]
        last = tl[int(np.argmax(counts))]
    if _length(last) != 1:
        raise ValueError("Argument 'last' must be of length one.")
    last = _unbox1(last)
    if _isna(last):
        last = lvls[-1]
    lpos = _charmatch(_as_str(last), lvls)
    if lpos is None or lpos == "zero":
        raise ValueError("Could not find or uniquely identify group specified via the 'last' argument.")
    lvls = lvls[:lpos] + lvls[lpos + 1:] + [lvls[lpos]]

    # model.matrix(~ 0 + grp1) - model.matrix(~ 0 + grp2)
    n = data.nrow
    X = np.zeros((n, len(lvls)))
    idx = {l: j for j, l in enumerate(lvls)}
    for i in range(n):
        X[i, idx[lab1[i]]] += 1.0
        X[i, idx[lab2[i]]] -= 1.0

    if shorten:
        lvls = _shorten(lvls, minlen)
    cn = _make_names(lvls, unique=True) if check else list(lvls)

    if append:
        out = data.copy()
        out._names = list(out._names)
        out._cols = list(out._cols)
        for j, nm in enumerate(cn):  # cbind.data.frame: duplicated names are kept
            out._names.append(nm)
            out._cols.append(X[:, j].copy())
        out.attrs.pop("digits", None)     # R: cbind.escalc() does not keep them
        return _like_input(data_in, out)
    return _wrap(X, [[str(i + 1) for i in range(n)], cn])


# ---------------------------------------------------------------------------------------------------------------
# pairmat
# ---------------------------------------------------------------------------------------------------------------

def _coef_names(x):
    for a in ("beta_names", "X_names", "xnames", "coefnames"):
        v = getattr(x, a, None)
        if v is not None:
            return list(v)
    raise ValueError("Cannot determine the coefficient names of the model object.")


def _is_rma(x):
    try:
        from .bias_tests import _chkclass
        _chkclass(x, must="rma")
        return True
    except (ValueError, TypeError, AttributeError):
        return False


def _is_atomic(x):
    return isinstance(x, (str, int, float, bool, np.integer, np.floating, np.bool_, list, tuple, np.ndarray))


def pairmat(x=None, btt=None, btt2=None, **kwargs):
    """Pairwise-comparison matrix for the coefficients of a fitted model (R: pairmat()).

    ``btt`` selects the coefficients (1-based indices, negative to exclude, or a regular expression matched
    against the coefficient names; ``fixed=True`` matches the string literally). Each row of the result contrasts
    two of them (``-1`` / ``+1``), named ``"<name_i>-<name_j>"``. ``btt2`` prepends rows selecting single
    coefficients. If ``x`` is an index vector (or missing), it is taken as ``btt`` and the model comes from
    ``_ENV["pairmat"]``. Returns an ``RArray`` with row names.
    """
    if x is None:
        x = _ENV["pairmat"]
    elif _is_atomic(x):
        btt = x
        x = _ENV["pairmat"]
    if x is None:
        raise ValueError("Need to specify the 'x' argument.")
    if not _is_rma(x):
        raise ValueError("Argument 'x' must be an object of class \"rma\".")
    if x.int_only:
        raise ValueError("Cannot construct contrast matrices for intercept-only models.")
    if btt is None:
        raise ValueError("Need to specify the 'btt' argument.")

    extra = [k for k in kwargs if k != "fixed"]
    if extra:
        warnings.warn("Extra argument%s(%s) disregarded." % ("s " if len(extra) > 1 else " ",
                                                             ", ".join("'%s'" % k for k in extra)), MetaforWarning)
    fixed = kwargs.get("fixed", False) is True  # R: .chkddd(ddd$fixed, FALSE, isTRUE(ddd$fixed))

    p_x = int(x.p)
    names = _coef_names(x)
    bt = _set_btt(btt, p_x, x.int_incl, names, fixed=fixed)
    p = len(bt)
    if p == 1:
        raise ValueError("Need to specify multiple coefficients via argument 'btt' for pairwise comparisons.")

    nr = p * (p - 1) // 2
    X = np.zeros((nr, p_x))
    connames = [""] * nr
    row = 0
    for i in range(p - 1):
        bi = bt[i]
        for j in range(i + 1, p):
            bj = bt[j]
            X[row, bi - 1] = -1.0
            X[row, bj - 1] = 1.0
            connames[row] = "%s-%s" % (names[bi - 1], names[bj - 1])
            row += 1

    if btt2 is not None:
        b2 = _set_btt(btt2, p_x, x.int_incl, names, fixed=fixed)
        Xadd = np.zeros((len(b2), p_x))
        for i, b in enumerate(b2):
            Xadd[i, b - 1] = 1.0
        X = np.vstack([Xadd, X])
        connames = [names[b - 1] for b in b2] + connames

    return _wrap(X, [connames, None])


# ---------------------------------------------------------------------------------------------------------------
# vec2mat
# ---------------------------------------------------------------------------------------------------------------

def vec2mat(x, diag=False, corr=None, dimnames=None):
    """Fill a symmetric matrix from the lower triangle given column by column (R: vec2mat()).

    ``diag=True``: ``x`` includes the diagonal. ``corr`` (default ``not diag``) sets the diagonal to 1.
    Returns an ``RArray`` (with ``dimnames`` as row and column names when given).
    """
    if corr is None:
        corr = not diag
    x = np.atleast_1d(np.asarray([np.nan if v is None else v for v in np.atleast_1d(x).tolist()], dtype=float))
    p = x.size
    dims = np.sqrt(2 * p + 1 / 4) + (-1 / 2 if diag else 1 / 2)
    if abs(dims - np.round(dims)) >= np.sqrt(np.finfo(float).eps):
        raise ValueError("Length of 'x' does not correspond to a square matrix.")
    dims = int(np.round(dims))
    R = np.full((dims, dims), np.nan)
    dn = None
    if dimnames is not None:
        dimnames = [str(d) for d in (dimnames if isinstance(dimnames, (list, tuple, np.ndarray)) else [dimnames])]
        if len(dimnames) != dims:
            raise ValueError("Length of 'dimnames' (%d) does not correspond to the dimensions of the matrix (%d)."
                             % (len(dimnames), dims))
        dn = [list(dimnames), list(dimnames)]
    k = 1 if not diag else 0
    # R[lower.tri(R, diag)] <- x fills column-major; then the upper triangle mirrors it
    pos = [(i, j) for j in range(dims) for i in range(dims) if i - j >= k]
    for v, (i, j) in zip(x, pos):
        R[i, j] = v
        R[j, i] = v
    if corr:
        np.fill_diagonal(R, 1.0)
    return _wrap(R, dn)


# ---------------------------------------------------------------------------------------------------------------
# cmicalc
# ---------------------------------------------------------------------------------------------------------------

def cmicalc(mi, method="exact"):
    """Small-sample bias correction factor (R: cmicalc()).

    ``method``: ``"exact"`` (gamma-function form), ``"approx"`` (``1 - 3/(4*mi - 1)``), partial matches of
    these, or ``True`` / ``False`` (exact / no correction, i.e. 1). Values ``mi <= 1`` give NaN (R: NA).
    """
    mi = np.atleast_1d(np.asarray([np.nan if v is None else v for v in np.atleast_1d(mi).tolist()], dtype=float))
    return _cmicalc(mi, method)
