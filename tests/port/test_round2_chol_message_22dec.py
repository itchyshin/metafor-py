# SPDX-License-Identifier: GPL-2.0-only
"""rstudent(), influence(), cooks_distance() and dfbetas() on a fit with a zero coefficient variance stop with R's text.

Six studies with equal effects and test="knha" give vb = 0.  R metafor 5.3-4 stops in chol2inv(chol(vb)) with
"error in evaluating the argument 'x' in selecting a method for function 'chol2inv': the leading minor of order 1
is not positive" (methods DL, EE and REML; with test="z" all four return a value, here too).  The text here was
numpy's "Matrix is not positive definite".
"""
import warnings

import numpy as np
import pytest

import metafor as mf

R_TEXT = ("error in evaluating the argument 'x' in selecting a method for function 'chol2inv': "
          "the leading minor of order 1 is not positive")
yi = np.full(6, 0.3)
vi = np.array([0.07, 0.04, 0.08, 0.09, 0.04, 0.02])


@pytest.mark.parametrize("method", ["DL", "EE", "REML"])
@pytest.mark.parametrize("op", ["rstudent", "influence", "cooks_distance", "dfbetas"])
def test_zero_vb_stops_with_r_text(method, op):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_uni(yi, vi, method=method, test="knha")
        with pytest.raises(ValueError) as e:
            getattr(mf, op)(f)
        getattr(mf, op)(mf.rma_uni(yi, vi, method=method, test="z"))     # R returns a value
    assert str(e.value) == R_TEXT
