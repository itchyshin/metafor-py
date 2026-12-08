# SPDX-License-Identifier: GPL-2.0-or-later
"""Elementwise == of a named vector with a number, and selection by a list of names."""
import numpy as np

from metafor.uni_methods import NamedVec


def test_compare_with_number_is_elementwise():
    w = NamedVec(a=1.0, b=2.0, c=1.0)
    assert (w == w[0]).tolist() == [True, False, True]
    assert (w != 1.0).tolist() == [False, True, False]
    assert w == {"a": 1.0, "b": 2.0, "c": 1.0} and w == NamedVec(w) and not (w != NamedVec(w))


def test_select_by_list_of_names():
    w = NamedVec(a=1.0, b=2.0)
    assert w[["b"]].tolist() == [2.0]
    assert w[["b", "a", "b"]].tolist() == [2.0, 1.0, 2.0]
    assert w[np.array(["a"])].tolist() == [1.0]
    assert w[[0, 0]].tolist() == [1.0, 1.0] and w["a"] == 1.0
