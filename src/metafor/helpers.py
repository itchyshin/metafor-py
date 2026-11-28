# SPDX-License-Identifier: GPL-2.0-or-later
#
# Port of replmiss.r and dfround.r from the R package 'metafor' (5.3-4, commit 0031b3e).
# Original R code Copyright (C) Wolfgang Viechtbauer; this Python port is distributed under
# the same licence (GPL-2.0-or-later).
"""replmiss and dfround."""

import warnings

import numpy as np

from ._rhelp import (NamedVector, RDataFrame, RFactor, RMatrix, as_frame, expand1, formatC_f, getx, is_na_arr,
                     r_round)


def _is_na_elem(v):
    return v is None or (isinstance(v, float) and v != v)


def _fill(xa, ya):
    """x[is.na(x)] <- y[is.na(x)] for equal-length plain arrays."""
    m = is_na_arr(xa)
    if xa.dtype.kind in "fiu" and ya.dtype.kind in "fiu":
        out = np.array(xa, dtype=float, copy=True)
        out[m] = np.asarray(ya, dtype=float)[m]
        return out
    out = np.array(xa, dtype=object, copy=True)
    out[m] = np.asarray(ya, dtype=object)[m]
    return out


def replmiss(x, y, data=None):
    """R: ``replmiss(x, y, data)``.  ``x`` / ``y`` may be vectors, matrices, data frames, an R list
    (a Python ``list``), a factor, or a ``str`` naming a column of ``data``."""
    if data is not None and not isinstance(data, RDataFrame):
        data = as_frame(data)
    if isinstance(x, str) or isinstance(y, str):
        # a str is a column name only when ``data`` is given (R's non-standard evaluation)
        pass
    xs = x
    x = getx("x", x, data, checknull=False) if (isinstance(x, str) or x is None) else x
    y = getx("y", y, data, checknull=False) if (isinstance(y, str) or y is None) else y

    def _len(v):
        if v is None:
            return 0
        if isinstance(v, RDataFrame):
            return v.nrow * v.ncol
        if isinstance(v, RMatrix):
            return int(np.size(v.values))
        if isinstance(v, NamedVector):
            return len(v)
        return int(np.size(v)) if not isinstance(v, (list, RFactor)) else len(v)

    if _len(y) == 0:
        return x

    # whole data frames / matrices
    if isinstance(x, RDataFrame):
        yy = as_frame(y) if not isinstance(y, RDataFrame) else y
        out = x.copy()
        for k in out.names:
            if k in yy.names:
                out[k] = _fill(np.atleast_1d(np.asarray(out[k])), np.atleast_1d(np.asarray(yy[k])))
        return out
    if isinstance(x, RMatrix) or (isinstance(x, np.ndarray) and x.ndim == 2):
        xv = x.values if isinstance(x, RMatrix) else x
        yv = y.values if isinstance(y, RMatrix) else np.asarray(y)
        yv = np.atleast_1d(yv)
        if yv.size == 1:
            yv = np.full(xv.shape, yv.ravel()[0])
        if xv.size != yv.size:
            raise ValueError("Length of 'x' and 'y' are not the same.")
        res = _fill(xv.ravel(order="F"), yv.ravel(order="F")).reshape(xv.shape, order="F")
        return RMatrix(res, x.rownames, x.colnames) if isinstance(x, RMatrix) else res

    names = None
    if isinstance(x, NamedVector):
        names, x = list(x.names), x.values
    if isinstance(y, NamedVector):
        y = y.values

    if _len(x) == 0:
        n = _len(y)
        x = np.full(n, np.nan)
    if isinstance(x, list):  # R list
        y = list(np.atleast_1d(np.asarray(y, dtype=object))) if not isinstance(y, list) else y
        if len(y) == 1:
            y = y * len(x)
        if len(x) != len(y):
            raise ValueError("Length of 'x' and 'y' are not the same.")
        return [y[i] if _is_na_elem(v) else v for i, v in enumerate(x)]
    if isinstance(y, list):  # numeric/character x, list y -> result is a list
        y = list(y)
        xl = list(np.atleast_1d(np.asarray(x, dtype=object)))
        if len(y) == 1:
            y = y * len(xl)
        if len(xl) != len(y):
            raise ValueError("Length of 'x' and 'y' are not the same.")
        return [y[i] if _is_na_elem(v) else v for i, v in enumerate(xl)]
    if isinstance(x, RFactor):
        ya = np.atleast_1d(np.asarray(y, dtype=object))
        ya = expand1(ya, len(x))
        if len(x) != len(ya):
            raise ValueError("Length of 'x' and 'y' are not the same.")
        out = x.copy()
        bad = False
        for i in np.where(out.codes < 0)[0]:
            v = ya[i]
            if v in out.levels:
                out.codes[i] = out.levels.index(v)
            else:
                bad = True
        if bad:
            warnings.warn("invalid factor level, NA generated", stacklevel=2)
        return out
    xa = np.atleast_1d(np.asarray(x))
    ya = np.atleast_1d(np.asarray(y))
    ya = expand1(ya, len(xa))
    if len(xa) != len(ya):
        raise ValueError("Length of 'x' and 'y' are not the same.")
    res = _fill(xa, ya)
    return NamedVector(res, names) if names is not None else res


def dfround(x, digits=None, drop0=True):
    """R: ``dfround(x, digits, drop0)``."""
    if isinstance(x, RMatrix) or (isinstance(x, np.ndarray) and x.ndim == 2):
        m = x if isinstance(x, RMatrix) else RMatrix(x)
        cn = m.colnames if m.colnames is not None else [str(j + 1) for j in range(m.values.shape[1])]
        x = RDataFrame({n: m.values[:, j].copy() for j, n in enumerate(cn)}, row_names=m.rownames)
    elif hasattr(x, "columns") and hasattr(x, "index") and not isinstance(x, RDataFrame):
        x = as_frame(x)
    if not isinstance(x, RDataFrame):
        raise ValueError('Argument \'x\' must be an object of class "data.frame".')
    x = x.copy()
    p = x.ncol
    if digits is None:
        digits = 0
    dg = np.atleast_1d(np.asarray(digits, dtype=object if isinstance(digits, (str, list)) and
                                  any(isinstance(d, str) for d in np.atleast_1d(digits)) else float))
    d0 = np.atleast_1d(np.asarray(drop0, dtype=object))
    dg = expand1(dg, p)
    d0 = expand1(d0, p)
    if p != len(dg):
        raise ValueError("Number of columns in 'x' (%d) does not match the length of 'digits' (%d)." % (p, len(dg)))
    if p != len(d0):
        raise ValueError("Number of columns in 'x' (%d) does not match the length of 'drop0' (%d)." % (p, len(d0)))
    if dg.dtype.kind not in "fiu":
        raise ValueError("Argument 'digits' must be a numeric vector.")
    if not all(isinstance(v, (bool, np.bool_)) or v is None for v in d0):
        raise ValueError("Argument 'drop0' must be a logical vector.")
    for i, name in enumerate(x.names):
        col = x[name]
        if isinstance(col, RFactor):
            continue
        a = np.asarray(col)
        if a.dtype.kind not in "fiu":
            continue
        if d0[i]:
            x[name] = r_round(a.astype(float), dg[i]) if a.dtype.kind == "f" else (
                a if dg[i] >= 0 else r_round(a.astype(float), dg[i]))
        else:
            x[name] = np.array(formatC_f(a.astype(float), digits=dg[i]), dtype=object)
    return x
