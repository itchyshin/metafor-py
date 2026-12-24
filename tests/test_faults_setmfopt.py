# SPDX-License-Identifier: GPL-2.0-or-later
"""setmfopt() input checks for R lists and NA (R metafor 5.3-4 stops for each of the rejected values)."""
import numpy as np
import pytest

import metafor as mf


@pytest.mark.parametrize("opt, value, message", [
    ("space", mf.RList([True]), "'space' must be a logical."),
    ("digits", mf.RList([2], ["est"]), "'digits' must be a numeric vector."),
    ("digits", mf.RList(), "'digits' must be a numeric vector."),
    ("digits", np.nan, "'digits' must be a numeric vector."),
    ("digits", [np.nan, np.nan], "'digits' must be a numeric vector."),
    ("digits", {"est": np.nan}, "'digits' must be a numeric vector."),
])
def test_rejected(opt, value, message):
    before = mf.getmfopt()
    with pytest.raises(ValueError) as e:
        mf.setmfopt(**{opt: value})
    assert str(e.value) == message and mf.getmfopt() == before


def test_partly_missing_numeric_vector_is_accepted():
    try:
        mf.setmfopt(digits=[2, np.nan])
        assert mf.getmfopt("digits")[0] == 2
    finally:
        mf.setmfopt(digits=None)
