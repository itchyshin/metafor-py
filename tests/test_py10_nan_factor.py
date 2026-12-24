"""R: factor(c(1, NaN, NA, 2)) keeps NaN as the level "NaN"; only NA is missing.
Values from R 5.3-4: levels "1" "2" "NaN"; codes 1 3 NA 2; as.character "1" "NaN" NA "2"."""
import numpy as np
import metafor as mf

NAN = float("nan")


def test_factor_nan_is_a_level():
    f = mf.Factor([1, NAN, None, 2])
    assert list(f.levels) == ["1", "2", "NaN"]
    assert [int(c) for c in f.codes] == [0, 2, -1, 1]
    assert list(f.as_character()) == ["1", "NaN", None, "2"]


def test_rfactor_nan_is_a_level():
    f = mf.RFactor([1, NAN, None, 2])
    assert list(f.levels) == ["1", "2", "NaN"]
    assert [int(c) for c in f.codes] == [0, 2, -1, 1]
    assert f.as_list() == ["1", "NaN", None, "2"]
    assert f.format() == "[1] 1    NaN  <NA> 2   \nLevels: 1 2 NaN"


def test_rfactor_explicit_levels_without_nan():
    # R: factor(c(1, NaN), levels = c(1, 2)): levels 1 2, codes 1 NA
    f = mf.RFactor([1, NAN], levels=[1, 2])
    assert list(f.levels) == ["1", "2"] and [int(c) for c in f.codes] == [0, -1]
    g = mf.Factor([1, NAN], levels=[1, 2])
    assert list(g.levels) == ["1", "2"] and [int(c) for c in g.codes] == [0, -1]


def test_factor_no_duplicate_nan_level():
    # R: factor(c("NaN", "a", NaN)): levels a NaN
    assert list(mf.Factor(["NaN", "a", NAN]).levels) == ["a", "NaN"]
    assert list(mf.RFactor(["NaN", "a", NAN]).levels) == ["a", "NaN"]


def test_rfactor_string_nan_sorts_as_string():
    # R: factor(c("z", NaN, "y")): levels NaN y z
    assert list(mf.RFactor(["z", NAN, "y"]).levels) == ["NaN", "y", "z"]
    assert list(mf.Factor(["z", NAN, "y"]).levels) == ["NaN", "y", "z"]


def test_missing_string_in_array_is_na():
    # a pandas/numpy object column with nan as a missing string is NA, as in R's NA_character_
    arr = np.array(["z", NAN, "y"], dtype=object)
    for C in (mf.Factor, mf.RFactor):
        f = C(arr)
        assert list(f.levels) == ["y", "z"] and [int(c) for c in f.codes] == [1, -1, 0]
