# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_util helpers against R 4.6.0: p.adjust for all eight methods (NAs, ties, n = 1 to 40) and make.names(unique = TRUE).
data/cov_rma_util_R.json is made by data/make_cov_rma_util_oracle.R."""
import json
import os

import numpy as np
import pytest

from metafor import rma_util as U

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cov_rma_util_R.json")) as fh:
    CASES = json.load(fh)


def _a(v):
    return np.array([np.nan if x in ("NA", "NaN", None) else float(x) for x in np.atleast_1d(v)], float)


PA = [c for c in CASES if c["type"] == "pa"]
MN_ALL = [c for c in CASES if c["type"] == "mn"]
# make.names keeps non-ASCII letters in a UTF-8 locale ("é" stays "é"); r_make_names turns them into "." (ASCII only)
MN = [c for c in MN_ALL if not any("é" in x for x in c["x"])]
MN_NONASCII = [c for c in MN_ALL if any("é" in x for x in c["x"])]
MN2 = [c for c in CASES if c["type"] == "mn2"]


@pytest.mark.parametrize("i", range(len(PA)))
def test_p_adjust_equals_r(i):
    c = PA[i]
    got = U.p_adjust(_a(c["p"]), c["method"])
    exp = _a(c["res"])
    assert np.allclose(got, exp, rtol=1e-12, atol=0, equal_nan=True), (c["method"], got, exp)


def test_p_adjust_rejects_unknown_method():
    with pytest.raises(ValueError):
        U.p_adjust([0.1, 0.2], "zzz")


@pytest.mark.parametrize("i", range(len(MN)))
def test_make_names_unique_equals_r(i):
    c = MN[i]
    assert U.r_make_names(c["x"]) == c["res"]


@pytest.mark.parametrize("i", range(len(MN2)))
def test_make_names_not_unique_equals_r(i):
    c = MN2[i]
    assert U.r_make_names(c["x"], unique=False) == c["res"]


@pytest.mark.xfail(strict=True, reason="r_make_names replaces non-ASCII letters, R keeps them in a UTF-8 locale")
def test_make_names_non_ascii_known_divergence():
    c = MN_NONASCII[0]
    assert U.r_make_names(c["x"]) == c["res"]
