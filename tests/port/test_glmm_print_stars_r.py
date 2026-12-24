# SPDX-License-Identifier: GPL-2.0-or-later
"""print of an rma_glmm fit with moderators: the column of significance stars as R prints it.

R right-aligns the stars in their column ('-0.1829   * ' above '  ** '); this package left-aligned them
('-0.1829  *  ') until 22 December 2026.  Eight patterns of p-values, lines from live R (R 4.6.0, metafor 5.3-4):
tests/port/data/glmm_print_stars_r534.json, made by tests/port/make_glmm_print_stars_oracle.R.

Run:  python3 -m pytest tests/port/test_glmm_print_stars_r.py"""
import json
import os

import numpy as np
import pytest

from metafor.glmm_methods import render_rma_glmm
from metafor.rma_glmm import rma_glmm

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "glmm_print_stars_r534.json")) as _fh:
    CASES = json.load(_fh)["cases"]


@pytest.fixture(scope="module")
def fit():
    return rma_glmm(measure="OR", ai=[19, 21, 10, 8, 8, 16], bi=[32, 45, 46, 13, 12, 9], ci=[34, 12, 22, 6, 34, 19],
                    di=[44, 28, 33, 14, 46, 33], model="UM.FS",
                    mods=np.array([[1, 4, 2, 8, 5, 7.0], [1, 0, 1, 1, 0, 0]]).T)


@pytest.mark.parametrize("i", range(len(CASES)))
def test_star_column_equals_r(fit, i):
    keep = fit.pval
    try:
        fit.pval = np.array(CASES[i]["pval"], float)
        text = render_rma_glmm(fit)
    finally:
        fit.pval = keep
    lines = text[text.index("Model Results"):].split("\n")[2:6]
    # without the row labels (the moderators are named in R's call and unnamed here); all else in full
    assert [l[7:] for l in lines] == [l[7:] for l in CASES[i]["lines"]]
