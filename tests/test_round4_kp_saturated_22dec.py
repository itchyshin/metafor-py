# SPDX-License-Identifier: GPL-2.0-only
"""rma_mv() with as many coefficients as studies: R sets every estimated variance component to 0 after the optimisation.
R values: test_round4_kp_saturated_22dec_make.R."""
import warnings
from pathlib import Path

import numpy as np
import pytest

import metafor

LINES = [ln.split("|") for ln in Path(__file__).with_suffix(".txt").read_text().splitlines()]
DATA = dict(yi=[-0.390625, -0.4375, 0.25, 0.8125], vi=[0.5, 0.375, 0.25, 0.125], x1=[-0.125, 1.75, 0.5, -1.0],
            study=["s2", "s1", "s1", "s2"], arm=["a", "b", "a", "b"], id=[1, 2, 3, 4])
RANDOM = dict(one="~ 1 | study", two=["~ 1 | study", "~ 1 | id"], CS="~ arm | study", HCS="~ arm | study", UN="~ arm | study")


@pytest.mark.parametrize("row", LINES, ids=["-".join(r[:2]) for r in LINES])
def test_components_are_zero_as_in_r(row):
    name, method = row[:2]
    want = [[float.fromhex(x) for x in part.split()] for part in row[2:]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = metafor.rma_mv("yi", "vi", mods="~ x1 * arm", random=RANDOM[name], data=DATA, method=method,
                           struct=name if name in ("CS", "HCS", "UN") else "CS")
    np.testing.assert_allclose(f.beta, want[0], rtol=1e-12)
    np.testing.assert_allclose(f.se, want[1], rtol=1e-12)
    for got, w in ((f.sigma2, want[2]), (f.tau2, want[3]), (f.rho, want[4])):
        np.testing.assert_array_equal(np.atleast_1d(got), w)
    np.testing.assert_allclose(f.fit_stats[method]["ll"], want[5][0], rtol=1e-12, atol=1e-13)
