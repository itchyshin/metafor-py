# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of replmiss.r and dfround.r from the R package 'metafor' (5.3-4, commit 0031b3e).
# Original R code Copyright (C) Wolfgang Viechtbauer; this Python translation is distributed under
# the same licence (GPL-2.0-or-later).
"""Small data helpers: ``replmiss`` and ``dfround``.

Adapted from the R package metafor (Viechtbauer), GPL-2.0-or-later.
"""

import copy
import warnings
from ._warn import MetaforWarning

import numpy as np

from .escalc import Escalc
from .escalc_methods import AttrArray, _table_cattrs
from ._rhelp import (NamedVector, RDataFrame, RFactor, RMatrix, as_frame, expand1, formatC_f, getx, is_na_arr,
                     r_round)


def _is_na_elem(v):
    return v is None or (isinstance(v, float) and v != v)


def _fill(xa, ya):
    """x[is.na(x)] <- y[is.na(x)] for equal-length plain arrays."""
    if xa.dtype == object and xa.size and all(v is None for v in xa.ravel()):
        xa = np.full(xa.shape, np.nan)                     # R: a vector of NA only has no type of its own and takes that of y
    m = is_na_arr(xa)
    if xa.dtype.kind in "fiu" and ya.dtype.kind in "fiu":
        out = np.array(xa, dtype=float, copy=True)
        out[m] = np.asarray(ya, dtype=float)[m]
        return out
    out = np.array(xa, dtype=object, copy=True)
    out[m] = np.asarray(ya, dtype=object)[m]
    return out


def replmiss(x, y, data=None):
    """Replace missing values in a vector.

    Replaces the missing values (NaN / None) in ``x`` with the corresponding
    values of ``y`` (R: ``replmiss()``). Non-missing values of ``x`` are never
    changed.

    Parameters
    ----------
    x : array_like, str or None
        Vector that may contain missing values. Matrices, data frames, lists
        and factors are also accepted (elementwise replacement). A string is
        taken as a column name in ``data``.
    y : array_like, scalar or str
        Either a single value or a vector of the same length as ``x`` with
        the replacement values. A string is taken as a column name in
        ``data``. If ``y`` is empty, ``x`` is returned unchanged.
    data : data frame, dict or None, optional
        Data containing the variables named in ``x`` and ``y``.

    Returns
    -------
    array_like
        ``x`` with its missing values replaced by the values of ``y``
        (a named vector stays named). Raises ``ValueError`` if the lengths of
        ``x`` and ``y`` differ and ``y`` is not a single value.

    See Also
    --------
    conv_delta, conv_wald : Functions that fill in missing effect sizes.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> x = np.array([1.0, np.nan, 3.0])
    >>> mf.replmiss(x, 0.0).tolist()
    [1.0, 0.0, 3.0]
    >>> mf.replmiss(x, np.array([9.0, 8.0, 7.0])).tolist()
    [1.0, 8.0, 3.0]

    With column names and ``data``:

    >>> dat = {"a": [1.0, np.nan, 3.0], "b": [4.0, 5.0, np.nan]}
    >>> mf.replmiss("a", "b", data=dat).tolist()
    [1.0, 5.0, 3.0]
    """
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
            warnings.warn("invalid factor level, NA generated", MetaforWarning, stacklevel=2)
        return out
    xa = np.atleast_1d(np.asarray(x))
    ya = np.atleast_1d(np.asarray(y))
    ya = expand1(ya, len(xa))
    if len(xa) != len(ya):
        raise ValueError("Length of 'x' and 'y' are not the same.")
    res = _fill(xa, ya)
    if isinstance(x, AttrArray) and x.attrs:       # R: x[is.na(x)] <- y keeps the attributes of x (also of dat$yi)
        res = AttrArray(res, copy.deepcopy(x.attrs), x.kind)
    return NamedVector(res, names) if names is not None else res


def dfround(x, digits=None, drop0=True):
    """Round the numeric variables in a data frame.

    A convenience function to round the numeric variables of a data frame,
    possibly to different numbers of digits (R: ``dfround()``). Non-numeric
    variables are left as they are.

    Parameters
    ----------
    x : data frame
        A data frame (``RDataFrame`` or a pandas ``DataFrame``). A matrix is
        also accepted and treated as a data frame.
    digits : int or array_like, optional
        Either a single integer (used for all numeric variables) or a vector
        with one value per column of ``x``. For non-numeric columns any
        value (or missing) can be given. Defaults to 0.
    drop0 : bool or array_like of bool, default True
        Whether trailing zeros after the decimal mark are removed. May be a
        vector with one value per column.

    Returns
    -------
    data frame
        A copy of ``x`` with the numeric variables rounded. Variables for
        which ``drop0=False`` are formatted to exactly ``digits`` decimals
        and are returned as character (string) variables.

    Raises
    ------
    ValueError
        If ``x`` is not a data frame, or if ``digits`` or ``drop0`` have a
        length that does not match the number of columns.

    See Also
    --------
    replmiss : Replace missing values.

    Examples
    --------
    >>> import numpy as np
    >>> import metafor as mf
    >>> dat = mf.RDataFrame({"yi": np.array([0.12345, -0.5]),
    ...                      "vi": np.array([0.0123, 0.2])})
    >>> out = mf.dfround(dat, 2)
    >>> out["yi"].tolist(), out["vi"].tolist()
    ([0.12, -0.5], [0.01, 0.2])

    Different digits per column, keeping trailing zeros (gives text):

    >>> out = mf.dfround(dat, [2, 3], drop0=False)
    >>> out["yi"].tolist(), out["vi"].tolist()
    (['0.12', '-0.50'], ['0.012', '0.200'])
    """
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
    col_attrs = copy.deepcopy(x.col_attrs)      # R: round() and formatC() keep the attributes of a column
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
        if name in col_attrs:
            x[name] = AttrArray(np.asarray(x[name]), _table_cattrs(col_attrs[name])) if isinstance(x, Escalc) else x[name]
    return x
