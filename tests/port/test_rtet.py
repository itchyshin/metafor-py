# SPDX-License-Identifier: GPL-2.0-or-later
"""Bit-level checks of the RTET building blocks against values produced by R 4.6 / metafor 5.3-4 / mvtnorm 1.4-1."""
import math
import platform
import sys

import pytest

from metafor._rtet import _cell_probs, rtet
from metafor._rtet_pnorm import pnorm, qnorm


def test_pnorm_qnorm_exact():
    assert pnorm(-1.0) == 0.15865525393145705
    assert pnorm(0.3) == 0.61791142218895267
    assert pnorm(-7.5) == 3.1908916729108963e-14
    assert qnorm(123 / 262) == -0.076613149754795593
    assert qnorm(15 / 262) == -1.5782690334906646


# Strict xfail on x86-64 Linux: the constants are R's on arm64 macOS.  mvtnorm 1.4-2 under R 4.6.1 on x86-64 Linux (Totoro, 21 Dec 2026)
# gives 0.14272867109146639 for the last one (oracle 0.14272867109146642), and the port, which fuses multiply-adds as R does on arm64, gives
# 0.3048990785580608 for the second (R on both platforms 0.30489907855806075); without the fusion the port equals R on Linux in all 8 cells.
_LINUX_X86_64 = sys.platform.startswith("linux") and platform.machine() == "x86_64"


@pytest.mark.xfail(_LINUX_X86_64, strict=True, reason=(
    "constants recorded from R on arm64 macOS; on x86-64 Linux R itself gives 0.14272867109146639 for the last cell and the port differs "
    "from R by one unit in the last place in another"))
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
