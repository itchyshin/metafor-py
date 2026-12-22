# SPDX-License-Identifier: GPL-2.0-or-later
"""Two follow-ups to the all-missing data column of escalc() (22 December 2026).

R 4.6.0, metafor 5.3-4:

    z <- c(NA, NA, NA, NA)                 # class "logical"
    replmiss(z, 0)                         # numeric  0 0 0 0
    replmiss(z, 1:4)                       # 1 2 3 4
    replmiss(z, c("a", "b", "c", "d"))     # character
    replmiss(z, TRUE)                      # logical  TRUE TRUE TRUE TRUE

1. Since such a column is kept as missing values of no type, replmiss() on it with numbers returned an array of Python objects
   where it returned float64 before (and R gives numeric).
2. A pandas column that holds only pd.NA (object or boolean dtype) was class "character" and printed as <NA>; R's all-NA
   column is "logical" and prints as NA.  A column of the pandas string dtype stays "character", as R's NA_character_.

Run:  python3 -m pytest tests/port/test_escalc_all_missing_followup_22dec.py"""
import numpy as np
import pytest

import metafor as mf
from metafor.reshape import rclass

DATA = {"ai": [4, 6, 3, 9], "n1i": [100, 200, 50, 80], "ci": [11, 29, 7, 12], "n2i": [100, 200, 60, 90], "z": [None] * 4}


def _fit(data=DATA):
    return mf.escalc(measure="RR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=data)


@pytest.mark.parametrize("y, want", [(0, [0.0, 0.0, 0.0, 0.0]), (np.arange(1, 5), [1.0, 2.0, 3.0, 4.0]),
                                     (np.array([1.5, 2.0, 3.0, 4.0]), [1.5, 2.0, 3.0, 4.0])])
def test_replmiss_on_an_all_missing_column_with_numbers_is_numeric(y, want):
    out = mf.replmiss(_fit()["z"], y)
    assert isinstance(out, np.ndarray) and out.dtype == np.float64
    assert out.tolist() == want and rclass(out) == ["numeric"]


def test_replmiss_on_an_all_missing_column_with_other_values():
    z = _fit()["z"]
    assert list(mf.replmiss(z, ["a", "b", "c", "d"])) == ["a", "b", "c", "d"]
    assert list(mf.replmiss(z, True)) == [True, True, True, True]
    assert rclass(_fit()["z"]) == ["logical"]              # the column itself is not changed


def test_pandas_column_of_pd_na_only_is_logical():
    pd = pytest.importorskip("pandas")
    for col in ([pd.NA] * 4, pd.Series([pd.NA] * 4, dtype=object), pd.Series([pd.NA] * 4, dtype="boolean")):
        r = _fit(pd.DataFrame(dict(DATA, z=col)))
        assert rclass(r["z"]) == ["logical"]
        assert r.format().split("\n")[2] == "1  4 100 11 100 NA -1.0116 0.3209 "    # R prints NA for a logical, <NA> for a character
        assert r.format() == _fit().format()


def test_other_pandas_columns_keep_their_class():
    pd = pytest.importorskip("pandas")
    cases = [(pd.Series([pd.NA] * 4, dtype="string"), "character"), (pd.Series([pd.NA, "a", "b", "c"]), "character"),
             (pd.Series([np.nan] * 4), "numeric"), (pd.Series([pd.NA] * 4, dtype="Int64"), "numeric")]
    for col, cls in cases:
        assert rclass(_fit(pd.DataFrame(dict(DATA, z=col)))["z"]) == [cls]
