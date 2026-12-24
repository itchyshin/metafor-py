# SPDX-License-Identifier: GPL-2.0-or-later
"""w5r12 cluster py-C: port-bug fixes (expected values taken from R metafor 5.3-4 / base R 4.6.0)."""
import numpy as np
import pytest

from metafor import _print, bias_tests as W, reshape as RS


def test_w5r12_num2str_r_as_character():
    assert RS._num2str(1e5) == "1e+05"
    assert RS._num2str(123456.0) == "123456"
    assert RS._num2str(0.001) == "0.001"
    assert RS._num2str(1 / 3) == "0.333333333333333"
    assert RS._num2str(0.1 + 0.2) == "0.3"
    assert RS._num2str(float("nan")) == "NA"
    assert RS._num2str(-float("inf")) == "-Inf"
    assert RS._num2str(1e-10) == "1e-10"


def test_w5r12_set_digits_ignores_option_and_pval_floor():
    d = _print.set_digits(None)
    assert set(d.values()) == {4} or d["pval"] >= 2
    assert _print.set_digits(1)["pval"] == 2
    assert _print.set_digits(3)["est"] == 3


def test_w5r12_nomethod_texts():
    with pytest.raises(ValueError, match=r"no applicable method for 'trimfill' applied to an object of class \"c\('double', 'numeric'\)\""):
        W._nomethod_vec(np.array([0.1, 0.2]), "trimfill")
    with pytest.raises(ValueError, match=r"c\('integer', 'numeric'\)"):
        W._nomethod_vec(np.array([1, 2, 3]), "regtest")


def test_w5r12_solve_r_computationally_singular():
    with pytest.raises(np.linalg.LinAlgError):
        W._solve_r(np.array([[1.0, 1.0], [1.0, 1.0 + 1e-17]]))
    with pytest.raises(np.linalg.LinAlgError):
        W._solve_r(np.array([[1.0, 2.0], [2.0, 4.0]]))
    np.testing.assert_allclose(W._solve_r(np.eye(2) * 2), np.eye(2) / 2)


def test_w5r12_rframe_copy_is_deep():
    df = RS.RFrame(["a"], [np.array([1.0, 2.0, 3.0])])
    cp = df.copy()
    cp._cols[0][0] = 99.0
    assert df._cols[0][0] == 1.0
