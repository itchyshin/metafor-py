# SPDX-License-Identifier: GPL-2.0-or-later
"""A data column of escalc() that holds only missing values is logical, as in R (22 December 2026).

R 4.6.0, metafor 5.3-4:

    d <- data.frame(ai=c(4,6), n1i=c(100,200), ci=c(11,29), n2i=c(100,200), z=c(NA,NA), s=c("a",NA), f=c(1.5,NA), b=c(TRUE,NA))
    r <- escalc(measure="RR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=d)
    sapply(r, class)   # z "logical", s "character", f "numeric", b "logical", the rest "numeric"

Before this change the port stored the column z as float64, so rclass() gave "numeric", and rclass() of the column b (True and a missing
value) raised TypeError.  The printed text below is R's print(r) and was already equal.

Run:  python3 -m pytest tests/port/test_escalc_all_none_column_22dec.py"""
import numpy as np
import pytest

import metafor as mf
from metafor.reshape import rclass

DATA = {"ai": [4, 6], "n1i": [100, 200], "ci": [11, 29], "n2i": [100, 200],
        "z": [None, None], "s": ["a", None], "f": [1.5, None], "b": [True, None]}
R_CLASS = {"ai": "numeric", "n1i": "numeric", "ci": "numeric", "n2i": "numeric", "z": "logical", "s": "character", "f": "numeric",
           "b": "logical", "yi": "numeric", "vi": "numeric"}
R_PRINT = ["",
           "  ai n1i ci n2i  z    s   f    b      yi     vi ",
           "1  4 100 11 100 NA    a 1.5 TRUE -1.0116 0.3209 ",
           "2  6 200 29 200 NA <NA>  NA   NA -1.5755 0.1911 ",
           ""]


def _fit(data=DATA, **kw):
    return mf.escalc(measure="RR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=data, **kw)


def test_classes_of_the_columns_are_rs():
    r = _fit()
    assert {k: rclass(r[k])[0] for k in R_CLASS} == R_CLASS


def test_print_is_rs():
    assert _fit().format().split("\n")[:5] == R_PRINT


def test_all_missing_column_survives_subset_and_a_second_escalc():
    r = _fit(subset=[True, False])                         # R: sapply(escalc(..., subset=1), class)[["z"]] -> "logical"
    assert rclass(r["z"]) == ["logical"] and rclass(r["b"]) == ["logical"]
    again = _fit(data=_fit())
    assert rclass(again["z"]) == ["logical"] and again.format() == _fit().format()


def test_all_missing_column_used_as_a_number_gives_missing_results():
    # R: escalc(measure="RR", ai=ai, n1i=n1i, ci=ci, n2i=z, data=d)$yi -> NA NA (an all-NA column counts as numeric)
    r = mf.escalc(measure="RR", ai="ai", n1i="n1i", ci="ci", n2i="z", data=DATA)
    assert np.isnan(np.asarray(r["yi"], dtype=float)).all()


@pytest.mark.parametrize("col, cls", [([float("nan"), float("nan")], "numeric"), ([None, 2.5], "numeric"), ([None, "a"], "character"),
                                      ([True, False], "logical"), ([None, True], "logical")])
def test_other_columns_keep_their_class(col, cls):
    # R: class(c(NaN, NaN)) and class(c(NA, 2.5)) are "numeric"; c(NA, "a") is "character"; c(NA, TRUE) is "logical"
    r = _fit(data=dict(DATA, z=col))
    assert rclass(r["z"]) == [cls]
