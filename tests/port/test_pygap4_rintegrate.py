# SPDX-License-Identifier: GPL-2.0-or-later
"""R's integrate(): the translation of its QUADPACK code (_rintegrate.py) against R, bit for bit.

60 seeded integrands over finite, half-infinite and infinite ranges, run in R 4.6.0 on arm64 macOS (where the C code
is compiled with fused multiply-adds) and in R 4.6.1 on x86-64 Linux (where it is not).  The value, the error estimate
and the number of subdivisions must be identical on the matching platform; on another platform the values must agree
to 1e-12 (the same algorithm, so differences can only come from rounding)."""
import json
import math
import os
import platform
import sys

import pytest

from metafor._fma import R_FUSES
from metafor._rintegrate import r_integrate_full

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "data", "pygap4_rintegrate.json")))
if R_FUSES:
    CASES, EXACT = D["mac"], True
elif sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64"):
    CASES, EXACT = D["linux"], True
else:
    CASES, EXACT = D["linux"], False


def _f(c):
    a, s, b, sh, t = c["a"], c["s"], c["b"], c["sh"], c["type"]
    if t == 0:
        return lambda x: math.exp(-(x - a) * (x - a) / (2 * s * s)) * (1 + math.sin(b * x) ** 2)
    if t == 1:
        return lambda x: math.exp(-abs(x - a) * b) * (1 + 0.5 * math.cos(sh * x))
    if t == 2:
        return lambda x: 1 / (1 + ((x - a) / s) ** 2) ** 1.3
    return lambda x: math.exp(-(x * x) / 2) * abs(x - a) ** sh


@pytest.mark.parametrize("i", range(len(CASES)))
def test_integrate_matches_r(i):
    c = CASES[i]
    lo = -math.inf if c["lo"] == "-Inf" else c["lo"]
    hi = math.inf if c["hi"] == "Inf" else c["hi"]
    v, e, sub = r_integrate_full(_f(c), lo, hi)
    assert sub == c["sub"]
    if EXACT:
        assert v == c["val"] and e == c["err"], (v, c["val"], e, c["err"])
    else:
        assert abs(v - c["val"]) <= 1e-12 * max(1.0, abs(c["val"]))


@pytest.mark.parametrize("f,lo,hi,msg", [
    (lambda x: 1 / x, 0.0, 1.0, "maximum number of subdivisions reached"),
    (lambda x: abs(math.sin(50 * x)), 0.0, 10.0, "maximum number of subdivisions reached")])
def test_integrate_errors_like_r(f, lo, hi, msg):
    with pytest.raises(ValueError) as ei:          # R: integrate(function(x) 1/x, 0, 1) stops with this message
        r_integrate_full(f, lo, hi)
    assert str(ei.value) == msg


def test_integrate_nonfinite_like_r():
    with pytest.raises(ValueError) as ei:
        r_integrate_full(lambda x: math.nan, 0.0, 1.0)
    assert str(ei.value) == "non-finite function value"
