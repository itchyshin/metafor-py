"""NamedVec subsetting and comparisons return named vectors, with NA for NA elements (base R named vectors).

Oracle: tests/oracle_r19/rcontainers.json ("namedvec"), written by tests/r19_rcontainers_make_oracle.R."""
import numpy as np
import pytest

import metafor as mf
from r19_rcontainers_common import ORACLE, nv, same

R = ORACLE["namedvec"]


def v():
    return mf.NamedVec([("a", 1.0), ("b", mf.NA), ("c", 3.0)])


def w():
    return mf.NamedVec([("ll", -12.5), ("dev", 25.0), ("AIC", 29.0), ("BIC", 30.2), ("AICc", 33.0)])


CASES = {
    "v_slice12": [lambda: v()[0:2]],
    "v_elems31": [lambda: v()[[2, 0]], lambda: v()[np.array([2, 0])]],
    "v_mask": [lambda: v()[[True, False, True]], lambda: v()[np.array([True, False, True])]],
    "v_byname": [lambda: v()[["c", "a"]], lambda: v()[np.array(["c", "a"])]],
    "v_gt0": [lambda: v() > 0, lambda: 0 < v()],
    "v_eq1": [lambda: v() == 1],
    "v_ne1": [lambda: v() != 1],
    "v_le1": [lambda: v() <= 1],
    "w_slice23": [lambda: w()[1:3]],
    "w_gt26": [lambda: w() > 26],
    "w_mask_gt26": [lambda: (lambda x: x[x > 26])(w())],
    "w_elems": [lambda: w()[[4, 0, 1]]],
    "w_lt_vec": [lambda: w() < np.array([0, 30, 0, 0, 40])],
    "v_gt0_and": [lambda: (v() > 0) & np.array([True, True, False]), lambda: np.array([True, True, False]) & (v() > 0)],
    "v_gt0_and_f": [lambda: (v() > 0) & np.array([False, False, False])],
    "v_gt0_or": [lambda: (v() > 0) | np.array([False, False, False]), lambda: np.array([False] * 3) | (v() > 0)],
    "v_gt0_or_t": [lambda: (v() > 0) | np.array([True, True, True])],
    "v_gt0_not": [lambda: ~(v() > 0)],
    "v_gt0_mask": [lambda: (lambda x: x[x > 0])(v())],
}


@pytest.mark.parametrize("case,i", [(c, i) for c, fs in CASES.items() for i in range(len(fs))])
def test_namedvec_matches_r(case, i):
    out = CASES[case][i]()
    assert isinstance(out, mf.NamedVec), type(out)
    got = nv(out)
    assert same(got, R[case]), (case, i, got, R[case])


def test_int_key_is_scalar():
    assert float(w()[1]) == R["w_pos2"]["values"][0]
    assert float(w()["dev"]) == 25.0


def test_bool_result_as_array():
    assert np.asarray(w() > 26).dtype == bool
    assert np.asarray(w() > 26).tolist() == [False, False, True, True, True]


def test_repeated_names_give_plain_values():
    # R keeps c(b=2, a=1, b=2); a dict cannot repeat a key, so the port returns the values
    out = w()[["dev", "ll", "dev"]]
    assert isinstance(out, np.ndarray) and out.tolist() == [25.0, -12.5, 25.0]


def test_logical_with_na_as_numpy_mask():
    # NA (None) in a logical NamedVec becomes False in a numpy bool array
    assert np.asarray(v() > 0).tolist() == [True, False, True]


def test_whole_dict_equality_kept():
    assert w() == w()
    assert not (w() != w())
