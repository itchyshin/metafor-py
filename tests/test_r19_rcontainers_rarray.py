"""RArray subsetting, transposition and elementwise operations keep R's dimnames (base R matrix / array).

Oracle: tests/oracle_r19/rcontainers.json ("rarray"), written by tests/r19_rcontainers_make_oracle.R."""
import numpy as np
import pytest

import metafor as mf
from r19_rcontainers_common import ORACLE, arr, same

R = ORACLE["rarray"]


def mk(values, dim, dimnames=None):
    a = np.asarray(values, dtype=float).reshape(dim, order="F").view(mf.RArray)
    a.dimnames = dimnames
    return a


def m():
    return mk([1, 2, 3, 4, 5, 6], (2, 3), [["r1", "r2"], ["a", "b", "c"]])


def s():
    return mk([1, 2, 3, 4], (2, 2), [["r1", "r2"], ["c1", "c2"]])


def a3():
    return mk(range(1, 9), (2, 2, 2), [["r1", "r2"], ["c1", "c2"], ["k1", "k2"]])


def a1():
    return mk([0.5, 1.5, 2.5], (3,), [["a", "b", "c"]])


def nodn():
    return mk([1.5, 2.5, 3.5, 4.5], (2, 2))


CASES = {
    "m_rows": [lambda: m()[[1, 0]], lambda: m()[np.array([1, 0])], lambda: m()[[1, 0], :]],
    "m_row1": [lambda: m()[0], lambda: m()[0, :]],
    "m_col2": [lambda: m()[:, 1]],
    "m_slice": [lambda: m()[0:2, 1:3]],
    "m_lglcols": [lambda: m()[:, [True, False, True]], lambda: m()[:, np.array([True, False, True])]],
    "m_mask": [lambda: (lambda x: x[x > 2])(m())],
    "m_t": [lambda: m().T, lambda: np.transpose(m()), lambda: m().transpose()],
    "m_mul2": [lambda: m() * 2, lambda: 2 * m()],
    "m_exp": [lambda: np.exp(m())],
    "m_gt2": [lambda: m() > 2],
    "m_neg": [lambda: -m()],
    "m_plus_m": [lambda: m() + m()],
    "m_rev_rows": [lambda: m()[::-1]],
    "s_t": [lambda: s().T, lambda: np.transpose(s()), lambda: s().transpose(1, 0), lambda: s().swapaxes(0, 1)],
    "s_rows": [lambda: s()[[1, 0]]],
    "s_mul2": [lambda: s() * 2],
    "a3_slice1": [lambda: a3()[:, :, 0], lambda: a3()[..., 0]],
    "a3_rows": [lambda: a3()[[1, 0]]],
    "a3_perm": [lambda: np.transpose(a3(), (1, 0, 2)), lambda: a3().transpose(1, 0, 2)],
    "a3_mask": [lambda: (lambda x: x[x > 4])(a3())],
    "a3_mul2": [lambda: a3() * 2],
    "a1_elems": [lambda: a1()[[2, 0]]],
    "a1_mul2": [lambda: a1() * 2],
    "a1_slice": [lambda: a1()[1:3]],
    "nodn_mask": [lambda: (lambda x: x[x > 2])(nodn())],
    "nodn_rows": [lambda: nodn()[[1, 0]]],
    "nodn_t": [lambda: nodn().T],
}


@pytest.mark.parametrize("case,i", [(c, i) for c, fs in CASES.items() for i in range(len(fs))])
def test_rarray_matches_r(case, i):
    got = arr(CASES[case][i]())
    assert same(got, R[case]), (case, i, got, R[case])


def test_cell_is_scalar_value():
    x = m()[0, 1]
    assert not isinstance(x, np.ndarray) and float(x) == R["m_cell"]["values"][0]


def test_mask_result_is_plain_column_major():
    x = m()
    out = x[x > 2]
    assert type(out) is np.ndarray and out.ndim == 1


def test_transpose_does_not_touch_source():
    x = s()
    _ = x.T
    assert x.dimnames == [["r1", "r2"], ["c1", "c2"]]


def test_reduction_drops_dimnames():
    assert getattr(m().sum(axis=0), "dimnames", None) is None
