# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel(steps=<empty>): a clear error, not a bare IndexError.

R 5.3-4 also stops (run of 21 December 2026, fit of the 13 BCG log risk ratios with method "ML"):
  types stepfun, negexppow, truncest, halfnorm, stepcon:  "missing value where TRUE/FALSE needed"
  type beta:   "The 'steps' argument for this type of selection model should be of length 2."
  type trunc:  "Can only specify a single value for the 'steps' argument for this type of selection model."
The two messages R words itself are R's here; where R stops by accident inside an if(), this package says what is wrong.
Before, those types raised "IndexError: index 0 is out of bounds for axis 0 with size 0".

Run:  python3 -m pytest tests/port/test_selmodel_empty_steps.py"""
import warnings

import numpy as np
import pytest

import metafor as mf

YI = np.array([-0.8893, -1.5854, -1.3481, -1.4416, -0.2175, -0.7861, -1.6209, 0.0120, -0.4694, -1.3713, -0.3394, 0.4459, -0.0173])
VI = np.array([0.3256, 0.1946, 0.4154, 0.0200, 0.0512, 0.0069, 0.2230, 0.0040, 0.0564, 0.0730, 0.0124, 0.5325, 0.0714])
EMPTY = "The 'steps' argument has length 0; it must hold at least one value."
R_OWN = {"beta": "The 'steps' argument for this type of selection model should be of length 2.",
         "trunc": "Can only specify a single value for the 'steps' argument for this type of selection model."}


def _fit():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma(YI, VI, method="ML")


@pytest.mark.parametrize("type_", ["stepfun", "negexppow", "truncest", "halfnorm", "stepcon", "beta", "trunc"])
@pytest.mark.parametrize("steps", [[], (), np.array([])], ids=["list", "tuple", "array"])
def test_empty_steps_is_a_clear_error(type_, steps):
    with pytest.raises(ValueError) as e:
        mf.selmodel(_fit(), type=type_, steps=steps)
    assert str(e.value) == R_OWN.get(type_, EMPTY)


def test_steps_with_values_still_fit():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.selmodel(_fit(), type="stepfun", steps=[0.025, 0.5])
    assert list(res.steps) == [0.025, 0.5, 1.0]
