# SPDX-License-Identifier: GPL-2.0-or-later
"""cumul(): the data element when pandas is not installed.

With pandas the rows of the data given to the fit come back as a data frame.  Without pandas a dict of columns came
back as a dict of columns, but an escalc object (and any other data frame of this package) and a dict with a
single-value column gave no data element at all.  Now they give the columns of the rows shown, as a dict, with a
single value repeated for every row (which is what pandas does with such a dict).

pandas is hidden here by putting None into sys.modules, so the test does the same with and without pandas installed.

Run:  python3 -m pytest tests/port/test_cumul_data_without_pandas.py"""
import sys

import numpy as np
import pytest

import metafor as mf

TPOS = [4, 6, 3, 62, 33, 180]
TNEG = [119, 300, 228, 13536, 5036, 1361]
CPOS = [11, 29, 11, 248, 47, 372]
CNEG = [128, 274, 209, 12619, 5761, 1079]
YEAR = np.array([1948, 1949, 1960, 1977, 1973, 1953])
LAB = ["a", "b", "c", "d", "e", "f"]


@pytest.fixture
def no_pandas(monkeypatch):
    monkeypatch.setitem(sys.modules, "pandas", None)        # "import pandas" now raises ImportError
    with pytest.raises(ImportError):
        import pandas  # noqa: F401


def _escalc():
    return mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg",
                     data=dict(tpos=TPOS, tneg=TNEG, cpos=CPOS, cneg=CNEG, year=YEAR, lab=LAB))


def test_escalc_data_keeps_its_rows(no_pandas):
    dat = _escalc()
    cu = mf.cumul(mf.rma("yi", "vi", data=dat))
    d = cu["data"]
    assert isinstance(d, dict) and list(d) == ["tpos", "tneg", "cpos", "cneg", "year", "lab", "yi", "vi"]
    np.testing.assert_array_equal(d["year"], YEAR)
    assert [str(v) for v in d["lab"]] == LAB
    np.testing.assert_array_equal(d["yi"], np.asarray(dat["yi"]))


def test_escalc_data_in_the_order_of_the_analysis(no_pandas):
    dat = _escalc()
    cu = mf.cumul(mf.rma("yi", "vi", data=dat), order=YEAR)
    o = np.argsort(YEAR, kind="stable")
    np.testing.assert_array_equal(cu["data"]["year"], YEAR[o])
    assert [str(v) for v in cu["data"]["lab"]] == [LAB[i] for i in o]
    np.testing.assert_array_equal(cu["data"]["vi"], np.asarray(dat["vi"])[o])


def test_escalc_data_with_subset(no_pandas):
    dat = _escalc()
    keep = np.array([True, False, True, True, False, True])
    cu = mf.cumul(mf.rma("yi", "vi", data=dat, subset=keep))
    assert [str(v) for v in cu["data"]["lab"]] == ["a", "c", "d", "f"]     # the rows of the studies shown


def test_single_value_column_is_repeated(no_pandas):
    yi, vi = np.array([0.3, 0.2, 0.1, 0.5]), np.array([0.1, 0.2, 0.3, 0.1])
    cu = mf.cumul(mf.rma("yi", "vi", data=dict(yi=yi, vi=vi, const=5)))
    np.testing.assert_array_equal(cu["data"]["const"], [5, 5, 5, 5])
    np.testing.assert_array_equal(cu["data"]["yi"], yi)


def test_dict_of_columns_is_unchanged(no_pandas):
    yi, vi = np.array([0.3, 0.2, 0.1, 0.5]), np.array([0.1, 0.2, 0.3, 0.1])
    cu = mf.cumul(mf.rma("yi", "vi", data=dict(yi=yi, vi=list(vi), g=list("abcd"))), order=[4, 3, 2, 1])
    assert list(cu["data"]) == ["yi", "vi", "g"] and [str(v) for v in cu["data"]["g"]] == list("dcba")
    np.testing.assert_array_equal(cu["data"]["yi"], yi[::-1])
