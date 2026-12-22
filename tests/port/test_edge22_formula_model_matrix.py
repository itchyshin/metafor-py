# SPDX-License-Identifier: GPL-2.0-or-later
"""The formula engine against R's model.matrix() on 1200 generated formulas and data sets (22 Dec 2026).

The data sets have missing values in numbers, strings and logicals, a one-level string column, an all-TRUE logical,
a factor with an unused level (as a pandas categorical), and are given in three containers: a pandas data frame, a
dict of numpy arrays, and a data frame with pandas nullable columns.  The formulas use comparisons, logical
operators, is.na(), ifelse() and %in% inside and outside I(), factor() with levels, labels, exclude and ordered,
no intercept, nesting and interactions up to three ways.  R's column names, the number of rows, the position of
every NA and every value are compared; where R stops, the port has to stop as well.  A function the port does not
have has to give a FormulaError and never a different matrix.
"""
import gzip
import json
import os
import warnings

import numpy as np
import pandas as pd
import pytest

from metafor.formula_utils import FormulaError, model_matrix_rhs

_FIX = os.path.join(os.path.dirname(__file__), "data", "edge22_formula_R.json.gz")
_NOT_IN_PORT = ("interaction(", "cut(", "relevel(", "letters[")      # the port gives a FormulaError for these


def _cases():
    with gzip.open(_FIX, "rt") as f:
        return json.load(f)["cases"]


def _data(c):
    d = c["data"]
    na = lambda v: np.array([np.nan if z is None else z for z in v], dtype=float)
    df = pd.DataFrame({"x": na(d["x"]), "z": na(d["z"]), "n": np.array(d["n"], dtype=np.int64)})
    for nm in ["f", "s", "one"]:
        df[nm] = pd.Series(d[nm], dtype=object)
    b_na = any(z is None for z in d["b"])
    df["b"] = pd.Series(d["b"], dtype=object) if b_na else np.array(d["b"], dtype=bool)
    df["allT"] = np.array(d["allT"], dtype=bool)
    df["g"] = pd.Categorical(d["g"], categories=d["g_levels"], ordered=d["g_ordered"])
    kind = c["id"] % 3
    if kind == 1:
        df = {nm: (df[nm] if nm == "g" else (np.array(d[nm], dtype=object) if nm in ("f", "s", "one") or (nm == "b" and b_na)
                                             else np.asarray(df[nm]))) for nm in df.columns}
    elif kind == 2:
        df = df.astype({"x": "Float64", "z": "Float64", "n": "Int64", "f": "string", "s": "string", "one": "string",
                        "b": "boolean", "allT": "boolean"})
    return df, d["k"]


def _check(c):
    """None when the port agrees with R, otherwise a short description."""
    r, _, rwarn = c["r"].rpartition("|W:")
    df, k = _data(c)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            X, names = model_matrix_rhs(c["formula"][1:], df, k)
        except Exception as e:
            if r.startswith("ERR"):
                return None
            if isinstance(e, FormulaError) and any(t in c["formula"] for t in _NOT_IN_PORT):
                return None
            return "R gives a matrix, the port stops: %s: %s" % (type(e).__name__, e)
    if r.startswith("ERR"):
        return "R stops (%s), the port returns a matrix" % r[:80]
    rn, rk, rv = r[3:].rsplit("|", 2)
    names = ["(Intercept)" if n == "intrcpt" else n for n in names]
    if names != (rn.split("\t") if rn else []):
        return "column names: R %r, port %r" % (rn.split("\t"), names)
    if X.shape[0] != int(rk):
        return "rows: R %s, port %d" % (rk, X.shape[0])
    rvals = np.array([np.nan if t in ("NA", "NaN") else float.fromhex(t) for t in rv.split()])
    pvals = np.asarray(X, dtype=float).T.ravel()
    if rvals.shape != pvals.shape or not np.array_equal(np.isnan(rvals), np.isnan(pvals)):
        return "NA pattern differs"
    ok = ~np.isnan(rvals)
    inf = np.isinf(rvals)
    if not np.array_equal(rvals[inf], pvals[inf]):
        return "values differ (Inf)"
    ok &= ~inf
    if not np.all(np.abs(rvals[ok] - pvals[ok]) <= 1e-13 * np.maximum(1.0, np.abs(rvals[ok]))):
        return "values differ"
    if ("NaNs produced" in rwarn) != any("NaNs produced" in str(x.message) for x in w):
        return "the warning 'NaNs produced': R %r" % rwarn
    return None


@pytest.fixture(scope="module")
def cases():
    return _cases()


@pytest.mark.parametrize("seed", [1, 11, 12])
def test_model_matrix_as_r(cases, seed):
    bad = []
    n = 0
    for c in cases:
        if c["seed"] != seed:
            continue
        n += 1
        msg = _check(c)
        if msg is not None:
            bad.append("%s  [%s]" % (c["formula"], msg))
    assert n == 400
    assert not bad, "%d of %d formulas differ from R:\n%s" % (len(bad), n, "\n".join(bad[:25]))


def test_enough_formulas_are_compared_by_value(cases):
    """At least 300 formulas for which R returns a matrix and the port returns one too."""
    n = 0
    for c in cases:
        if c["r"].startswith("ERR"):
            continue
        df, k = _data(c)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                model_matrix_rhs(c["formula"][1:], df, k)
            except FormulaError:
                continue
        n += 1
    assert n >= 1000


@pytest.mark.parametrize("rhs", ["x > 0", "x == 1", "!b", "x > 0 + b"])
def test_comparison_outside_i_is_a_clear_error(rhs):
    """R takes such a term; the port does not, and says so instead of naming a piece of the term."""
    d = {"x": np.array([1.0, -1.0, np.nan]), "b": np.array([True, False, True])}
    with pytest.raises(FormulaError, match=r"inside I\(\)"):
        model_matrix_rhs(rhs, d, 3)
