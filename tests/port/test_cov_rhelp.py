# SPDX-License-Identifier: GPL-2.0-or-later
"""_rhelp numeric and formatting helpers against R 4.6.0: dnorm() over a grid of x, mean and sd (non-finite, zero and negative
sd, the far tail), as.character(<double>) for 34 doubles (fixed vs scientific notation), formatC(format = "f") over flag, digits,
width and drop0trailing (including NA, NaN, Inf) and uniroot()$root on seven functions at two tolerances.
data/cov_rhelp_R.json holds R's results."""
import json
import math
import os
import struct
import warnings

import numpy as np
import pytest

from metafor._rhelp import dnorm, formatC_f, r_as_character_num, uniroot_root

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "cov_rhelp_R.json")) as fh:
    CASES = json.load(fh)


R_NA = struct.unpack("<d", struct.pack("<Q", 0x7FF00000000007A2))[0]      # R's NA_real_ (a NaN with payload 1954)


def _num(v):
    return {"NA": R_NA, "NaN": np.nan, "Inf": np.inf, "-Inf": -np.inf}.get(v, v) if isinstance(v, str) else float(v)


def _same(a, b, rel=1e-13):
    if math.isnan(b):
        return math.isnan(a)
    return a == b if math.isinf(b) else math.isclose(a, b, rel_tol=rel, abs_tol=0.0)


DN = [c for c in CASES if c["type"] == "dn"]
# .Machine$double.xmax does not survive the JSON round trip (it parses to Inf): left out
AC = [c for c in CASES if c["type"] == "ac" and not (isinstance(c["x"], float) and math.isinf(float(c["x"])))]
# as.character(<double>) differs from R for numbers that R prints with 17 digits or in scientific notation below 1e-5, and for
# NaN (the port prints NA); reported, not fixed (src is not touched here)
FC = [c for c in CASES if c["type"] == "fc" and c.get("digits") is not None]
# formatC(x, format = "f") with digits = NULL pads NA/NaN/Inf to the common width 4 in R, the port to 5 (width = digits + 1)
FC_DIGITS_NULL = [c for c in CASES if c["type"] == "fc" and c.get("digits") is None]
UR = [c for c in CASES if c["type"] == "ur"]


@pytest.mark.parametrize("i", range(len(DN)))
def test_dnorm_equals_r(i):
    c = DN[i]
    got = float(dnorm(_num(c["x"]), c["m"], _num(c["s"]))[()])
    assert _same(got, _num(c["res"]), 1e-14), c


def _is_known_ac(c):
    return isinstance(c["x"], str) and c["x"] == "NaN" or c["res"] in ("1e-300", "9.99999999999999e-301", "12345678901234568",
                                                                      "2.71828182845904e-10", "4.94065645841247e-324")


AC_OK = [c for c in AC if not _is_known_ac(c)]
AC_BAD = [c for c in AC if _is_known_ac(c)]


@pytest.mark.parametrize("i", range(len(AC_OK)))
def test_as_character_equals_r(i):
    c = AC_OK[i]
    assert r_as_character_num(_num(c["x"])) == ("NA" if c["res"] is None else c["res"])


@pytest.mark.xfail(strict=True, reason="as.character(<double>) edge cases differ from R, see KNOWN_AC")
@pytest.mark.parametrize("i", range(len(AC_BAD)))
def test_as_character_known_divergence(i):
    c = AC_BAD[i]
    assert r_as_character_num(_num(c["x"])) == c["res"]


@pytest.mark.parametrize("i", range(len(FC)))
def test_formatC_f_equals_r(i):
    c = FC[i]
    x = np.array([_num(v) for v in c["x"]], dtype=float)
    kw = {"flag": c["flag"], "drop0trailing": c["d0"]}
    if c.get("digits") is not None:
        kw["digits"] = c["digits"]
    if c.get("width") is not None:
        kw["width"] = c["width"]
    assert formatC_f(x, **kw) == c["res"], c


@pytest.mark.xfail(strict=True, reason="digits=NULL pads non-finite values to a different width than R")
def test_formatC_f_digits_null_known_divergence():
    c = FC_DIGITS_NULL[0]
    x = np.array([_num(v) for v in c["x"]], dtype=float)
    assert formatC_f(x, flag=c["flag"], drop0trailing=c["d0"]) == c["res"]


@pytest.mark.parametrize("i", range(len(UR)))
def test_uniroot_root_equals_r(i):
    c = UR[i]
    f = {"a": lambda x: x ** 3 - 2 * x - 5, "b": lambda x: math.cos(x) - x, "c": lambda x: math.exp(x) - 3,
         "d": lambda x: x - 0.5, "e": lambda x: math.log(x) + x - 2,
         "g": lambda x: -math.inf if x == 0 else math.log(x / (1 - x)),
         "h": lambda x: (1 if x > 0 else -1) * x ** 2 - 0.01}[c["fn"]]
    want = _num(c["res"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        got = uniroot_root(f, c["lo"], c["hi"], tol=c["tol"])
    assert _same(got, want, 1e-12), c
