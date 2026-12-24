# SPDX-License-Identifier: GPL-2.0-or-later
"""Public constrained selection fits against metafor 5.3-4 and nloptr 2.2.1."""

import platform
import sys

import numpy as np
import pytest

from metafor import rma, selmodel


@pytest.mark.skipif(
    sys.platform != "darwin" or platform.machine() != "arm64",
    reason="R 4.6.0 arm64 macOS stopping-point reference",
)
def test_stepcon_cobyla_matches_arm64_r_stopping_point():
    fit = rma([0.1, 0.3, -0.2, 0.6, 0.8, -0.7], [0.2] * 6, method="FE")
    selected = selmodel(
        fit,
        type="stepcon",
        steps=[0.2],
        control={"optimizer": "nloptr", "maxeval": 3000, "xtol_rel": 1e-6},
    )

    np.testing.assert_allclose(selected.delta, [1.0, 0.74083084710044123], rtol=1e-6, atol=0.0)
    assert selected.ll == pytest.approx(-4.3984838923194909, abs=1e-8, rel=0)


def test_stepcon_cobyla_converges():
    fit = rma([0.1, 0.3, -0.2, 0.6, 0.8, -0.7], [0.2] * 6, method="FE")
    # The objective is flat near its minimum. This Linux R 4.6.1 fixture
    # disables the objective-change stop so the fitted delta is comparable.
    selected = selmodel(
        fit,
        type="stepcon",
        steps=[0.2],
        control={"optimizer": "nloptr", "maxeval": 3000, "xtol_rel": 1e-8, "ftol_rel": 0},
    )

    np.testing.assert_allclose(selected.delta, [1.0, 0.74076094969800321], rtol=1e-6, atol=0.0)
    assert selected.ll == pytest.approx(-4.3984838897835346, abs=1e-8, rel=0)


def test_cobyla_active_constraint_and_evaluation_budget():
    from metafor._nlopt_cobyla import nloptr_cobyla

    def objective(x):
        return float(np.sum((x - [1.0, 2.0]) ** 2))

    def inequality(x):
        return np.array([np.sum(x) - 1.0])

    kwargs = {"lb": [0.0, 0.0], "ub": [3.0, 3.0]}
    result = nloptr_cobyla([0.25, 0.25], objective, inequality, **kwargs,
                         opts={"xtol_rel": 1e-8, "maxeval": 500})
    assert (result["status"], result["iterations"], result["objective"]) == (4, 50, 2.0)
    np.testing.assert_array_equal(result["solution"], [1.3258252800649190e-9, 0.99999999867417477])

    limited = nloptr_cobyla([0.25, 0.25], objective, inequality, **kwargs,
                          opts={"xtol_rel": 1e-8, "maxeval": 5})
    assert (limited["status"], limited["iterations"]) == (5, 5)


    scalar = nloptr_cobyla([0.25, 0.25], objective, inequality, **kwargs, opts={"xtol_abs": 0.1})
    vector = nloptr_cobyla([0.25, 0.25], objective, inequality, **kwargs, opts={"xtol_abs": [0.1]})
    assert (scalar["status"], scalar["iterations"]) == (vector["status"], vector["iterations"])
    np.testing.assert_array_equal(scalar["solution"], vector["solution"])
