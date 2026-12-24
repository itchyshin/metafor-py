# SPDX-License-Identifier: GPL-2.0-or-later
"""Fused multiply-add that also works on Python < 3.13.

The R builds this version follows are compiled with fused multiply-add contraction, so several
routines call ``fma`` to reproduce R's arithmetic to the last bit. ``math.fma`` exists only
from Python 3.13; on older versions ``fma`` is an exact fallback with identical results.
"""

import math
from fractions import Fraction


def _fma_exact(x, y, z):
    """Correctly rounded x*y + z for Python < 3.13, which has no math.fma.

    Computed exactly with Fraction and rounded once, so it agrees bit for bit with
    math.fma, including CPython's rules for signed zeros, NaN, infinities and errors.
    """
    x, y, z = float(x), float(y), float(z)
    if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(z)):
        if x != x or y != y or z != z:
            return math.nan
        p = z if math.isfinite(x) and math.isfinite(y) else x * y + z
        if p != p:
            raise ValueError("invalid operation in fma")
        return p
    r = Fraction(x) * Fraction(y) + Fraction(z)
    if r == 0:  # IEEE round-to-nearest: -0 only when x*y and z are both negative zero
        neg = (x == 0 or y == 0) and math.copysign(1, x) * math.copysign(1, y) < 0 and z == 0 and math.copysign(1, z) < 0
        return -0.0 if neg else 0.0
    return float(r)  # raises OverflowError on overflow, as math.fma does


fma = getattr(math, "fma", _fma_exact)


# R's C code is contracted into fused multiply-adds by the compiler on arm64 macOS builds only; x86-64 builds
# (Linux, Windows, Intel macOS) do not fuse, so there plain arithmetic reproduces R.
import platform as _platform
import sys as _sys

R_FUSES = _sys.platform == "darwin" and _platform.machine() == "arm64"


def rfma(a, b, c):
    """a*b + c, fused only where R's C compiler fuses it."""
    return fma(a, b, c) if R_FUSES else a * b + c
