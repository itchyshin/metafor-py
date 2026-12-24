"""Print layout of numeric NA vs NaN and of character matrices (R print.default / printMatrix).

Oracle: tests/oracle_r19/rcontainers.json ("prints"), written by tests/r19_rcontainers_make_oracle.R."""
import numpy as np
import pytest

import metafor as mf
from r19_rcontainers_common import ORACLE

R = ORACLE["prints"]
NA, NaN = mf.NA, float("nan")


def mk(values, dim, dimnames=None, dtype=float):
    a = np.asarray(values, dtype=dtype).reshape(dim, order="F").view(mf.RArray)
    a.dimnames = dimnames
    return a


CASES = {
    "nv_nan": lambda: mf.NamedVec([("a", 1.0), ("b", NaN), ("c", 3.0)]).format(),
    "nv_na": lambda: mf.NamedVec([("a", 1.0), ("b", NA), ("c", 3.0)]).format(),
    "nv_na_nan": lambda: mf.NamedVec([("a", 1.0), ("b", NA), ("c", np.nan)]).format(),
    "nv_nan_dec": lambda: mf.NamedVec([("x", 1.25), ("y", np.nan)]).format(),
    "m_na_nan": lambda: mk([1, NA, 3, NaN], (2, 2), [["r1", "r2"], ["a", "b"]]).format(),
    "m_nan_only": lambda: mk([NaN, 2.5, 1, 2], (2, 2)).format(),
    "m_chr": lambda: mk(["a", "bb", "ccc", "d"], (2, 2), [["r1", "r2"], ["x", "y"]], object).format(),
    "m_chr_nodn": lambda: mk(["a", "bb", "ccc", "d"], (2, 2), None, object).format(),
    "m_chr_longhead": lambda: mk(["a", "b"], (1, 2), [["r"], ["long_name", "z"]], object).format(),
    "m_chr_na": lambda: mk(["a", None, "ccc", "d"], (2, 2), [["r1", "r2"], ["x", "y"]], object).format(),
    "a1_nan": lambda: mk([1, NaN, NA], (3,), [["p", "q", "r"]]).format(),
    "list_vec_nan": lambda: mf.RList([np.array([1, NaN, NA])]).format(),
}


@pytest.mark.parametrize("case", sorted(CASES))
def test_print_matches_r(case):
    got = CASES[case]()
    # R's print of a list ends with a blank line, capture.output keeps it; compare without trailing blank lines
    assert got.rstrip("\n") == R[case].rstrip("\n"), "\n" + got + "\n---\n" + R[case]
