# SPDX-License-Identifier: GPL-2.0-or-later
"""_plot_utils.r_pretty (R's pretty() for a range) against R 5.3-4 (R 4.6.0) pretty(): data/cov_pretty_R.json holds
pretty(c(lo, hi), n, min.n, high.u.bias, u5.bias, shrink.sml) for 15 ranges (degenerate, negative, tiny, huge) and the
argument grid used by forest()/funnel()/regplot() axes."""
import json
import os

import numpy as np
import pytest

from metafor._plot_utils import coladj_light, r_pretty

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cov_pretty_R.json")) as fh:
    CASES = json.load(fh)


@pytest.mark.parametrize("i", range(len(CASES)))
def test_r_pretty_equals_r(i):
    c = CASES[i]
    kw = {"n": c["n"]}
    if "min_n" in c:
        kw["min_n"] = c["min_n"]
    if "high_u" in c:
        kw["high_u_bias"] = c["high_u"]
    if "u5" in c:
        kw["u5_bias"] = c["u5"]
    if "shrink" in c:
        kw["shrink_sml"] = c["shrink"]
    got = r_pretty(c["lo"], c["hi"], **kw)
    exp = np.atleast_1d(np.array(c["res"], float))
    assert got.shape == exp.shape, (c, got)
    assert np.allclose(got, exp, rtol=1e-12, atol=1e-15), (c, got)


def test_coladj_light_is_grey_ramp():
    # R .coladj(): white background, value in [-1, 0] gives grey level 255 + round(255 * value)
    assert coladj_light(0) == "#FFFFFF"
    assert coladj_light(-1) == "#000000"
    assert coladj_light(-0.2) == "#CCCCCC"
    assert coladj_light(-2) == "#000000" and coladj_light(1) == "#FFFFFF"
