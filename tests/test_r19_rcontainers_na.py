"""mf.NA (R's NA_real_): comparisons give NA, arithmetic gives a plain float64 NA (payload 1954).

Oracle: tests/oracle_r19/rcontainers.json ("na"), written by tests/r19_rcontainers_make_oracle.R."""
import copy
import operator
import pickle

import numpy as np
import pytest

import metafor as mf
from r19_rcontainers_common import ORACLE, enc, is_r_na

R = ORACLE["na"]
NA = mf.NA

CMP = {"eq1": lambda: NA == 1, "eq_na": lambda: NA == NA, "ne1": lambda: NA != 1, "lt1": lambda: NA < 1,
       "gt1": lambda: NA > 1, "le1": lambda: NA <= 1, "ge1": lambda: NA >= 1, "one_eq": lambda: 1 == NA,
       "one_lt": lambda: 1 < NA}


@pytest.mark.parametrize("case", sorted(CMP))
def test_comparison_is_na(case):
    r = CMP[case]()
    assert [enc(r)] == R[case]
    assert r is NA


@pytest.mark.parametrize("case", ["one_eq", "one_lt"])
def test_comparison_with_float64_on_left(case):
    op = {"one_eq": operator.eq, "one_lt": operator.lt}[case]
    assert op(np.float64(1.0), NA) is NA and op(1.0, NA) is NA


@pytest.mark.parametrize("case,f", [("add1", lambda: NA + 1), ("mul2", lambda: NA * 2)])
def test_arithmetic_is_plain_float64_na(case, f):
    r = f()
    assert type(r) is np.float64
    assert [enc(r)] == R[case] and is_r_na(r) == R["is_na_add1"]


def test_numpy_interop():
    assert bool(np.isnan(NA)) and is_r_na(NA)
    a = np.array([1.0, NA])
    assert a.dtype == np.float64 and is_r_na(a[1])
    assert is_r_na(np.float64(NA)) and is_r_na(float(NA))


def test_pickle_and_copy():
    for y in (pickle.loads(pickle.dumps(NA)), copy.deepcopy(NA), copy.copy(NA)):
        assert is_r_na(y)
        assert (y == 1) is y or (y == 1) is NA


def test_hashable():
    assert {NA: 1}[NA] == 1


def test_truth_value_is_an_error():
    # R: if (NA) stops with "missing value where TRUE/FALSE needed"
    with pytest.raises(TypeError):
        bool(NA)
