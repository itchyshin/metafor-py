# SPDX-License-Identifier: GPL-2.0-or-later
"""Bit-level checks of the RTET building blocks against values produced by R 4.6 / metafor 5.3-4 / mvtnorm 1.4-1."""
import math

from metafor._rtet import _cell_probs, rtet
from metafor._rtet_pnorm import pnorm, qnorm


def test_pnorm_qnorm_exact():
    assert pnorm(-1.0) == 0.15865525393145705
    assert pnorm(0.3) == 0.61791142218895267
    assert pnorm(-7.5) == 3.1908916729108963e-14
    assert qnorm(123 / 262) == -0.076613149754795593
    assert qnorm(15 / 262) == -1.5782690334906646


def test_cell_probs_exact():
    # pmvnorm(upper=c(0.2, -0.3), corr=rho 0.3) etc. (R values, printed with 17 digits)
    p = _cell_probs(0.3, -0.3, 0.2)  # rho on the NG boundary (single-precision 0.3 in the Fortran source)
    assert p[0] == 0.26624736580821112
    assert p[3] == 0.30489907855806075
    p = _cell_probs(-0.7, -0.3, 0.2)
    assert p[0] == 0.10407695834161676
    assert p[3] == 0.14272867109146642


def test_rtet_matches_r():
    y, v = rtet(4, 119, 11, 128)
    assert y == -0.26314321437151533
    assert math.isclose(v, 0.023565619437742009, rel_tol=1e-13)
    y, v = rtet(2, 0, 5, 15)  # near-singular Hessian
    assert y == 1.0
    assert math.isclose(v, 43303842.571549855, rel_tol=1e-9)
