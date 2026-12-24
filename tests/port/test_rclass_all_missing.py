# SPDX-License-Identifier: GPL-2.0-or-later
"""metafor.reshape.rclass(): an object array that holds only missing values is logical, not character.

R 4.6.0: class(c(NA, NA)) and class(NA) are "logical"; class(c(NA, "a")) is "character".  From 21 to 22 December 2026
an object array holding only None gave character (before that: TypeError), because the rule for a character column
of an escalc object accepted None for every element.  The rule now needs at least one string.

Run:  python3 -m pytest tests/port/test_rclass_all_missing.py"""
import numpy as np
import pytest

from metafor.reshape import rclass


@pytest.mark.parametrize("x", [np.array([None, None], dtype=object), np.array([None], dtype=object)])
def test_object_array_of_none_only_is_logical(x):
    assert rclass(x) == ["logical"]                        # R: class(c(NA, NA)) -> "logical"


@pytest.mark.parametrize("x", [np.array(["a", None], dtype=object), np.array([None, "b", None], dtype=object),
                               np.array(["a", "b"], dtype=object)])
def test_object_array_with_a_string_stays_character(x):
    assert rclass(x) == ["character"]                      # R: class(c(NA, "a")) -> "character"


def test_object_array_of_other_values_is_still_refused():
    with pytest.raises(TypeError, match="No R class mapping"):
        rclass(np.array([None, 1.5, "a"], dtype=object))
    with pytest.raises(TypeError, match="No R class mapping"):
        rclass(np.array([], dtype=object))
