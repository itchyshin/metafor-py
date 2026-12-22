"""metafor._bobyqa.minqa_bobyqa against R's minqa::bobyqa (minqa 1.2.8): every evaluated point, in order.

Oracle: tests/r19_bobyqa_oracle.json, written by tests/r19_bobyqa_make_oracle.R (run with Rscript from the
tests folder: R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript r19_bobyqa_make_oracle.R).  R records every
call of fn, including minqa's check call at the start and its fval call at the end."""
import json
import math
import os
import platform
import sys

import numpy as np
import pytest

from metafor._bobyqa import minqa_bobyqa

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "r19_bobyqa_oracle.json")))
CASES = ORACLE["cases"]


# The test functions are written with R's arithmetic: x^2 is x*x in R (R_POW), other powers and sin / cos
# come from the C library (math.pow, math.sin, math.cos), and sum() adds from left to right.  numpy's
# float64 ** 2 calls pow() and can differ from x*x in the last bit, and np.sin / np.cos are numpy's own.
def _sq(v):
    return v * v


def rosen(x):
    x1, x2 = float(x[0]), float(x[1])
    return 100 * _sq(x2 - _sq(x1)) + _sq(1 - x1)


def fr3(x):
    c, w = (0.3, -1.2, 2.0), (1.0, 3.0, 0.5)
    s = 0.0
    for i in range(3):
        s += _sq(float(x[i]) - c[i]) * w[i]
    return s + 0.4 * float(x[0]) * float(x[1]) + 0.1 * math.sin(3 * float(x[2])) + 0.05 * math.pow(float(x[0]), 4)


def f1(x):
    v = float(x[0])
    return _sq(v - 0.37) + 0.2 * math.pow(v, 4) + 0.3 * math.cos(4 * v)


def fb(x):
    x1, x2 = float(x[0]), float(x[1])
    return _sq(x1 + 1.0) + _sq(x2 + 2.0) + x1 * x2


FUNS = {
    "one_d": f1,
    "one_d_bound": lambda x: _sq(float(x[0]) + 0.5),
    "rosen_free": rosen,
    "rosen_box": rosen,
    "three_d": fr3,
    "three_d_npt7": fr3,
    "three_d_npt10": fr3,
    "bound_active": fb,
    "maxfun_hit": rosen,
    "zero_start": f1,
}


def _arr(v):
    a = np.array(v, dtype=float)
    return a.reshape(-1) if a.ndim <= 1 else a


# In these two cases R's x^4 (R's pow) and Python's math.pow(x, 4) differ in the last bit at one evaluated
# point (zero_start point 15, three_d_npt10 point 25), so the objectives differ and the paths then part.
# The optimiser itself is checked bit for bit on all cases by test_points_bitwise_when_fed_r_values.
_POW_ULP = pytest.mark.xfail(strict=True, reason="objective differs from R by 1 ulp (pow); optimiser checked by replay")
# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_NO_FMA_SEQ = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R's minqa on arm64 macOS, where the compiled Fortran fuses multiply-adds; without that the "
    "trial points differ from R's in the last bit and the path then parts (x86-64: rosen_box 191 evaluations where R has 234, "
    "rosen_free 290 vs 412)"))
_NO_FMA_REPLAY = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R's minqa on arm64 macOS, where the compiled Fortran fuses multiply-adds; without that a trial "
    "point differs from R's in the last bit between the 6th and the 13th evaluation (x86-64: rosen_box point 8)"))
_SEQ_OFF_ARM64 = {"bound_active", "rosen_box", "rosen_free", "three_d", "three_d_npt7"}
_SEQ_CASES = [pytest.param(n, marks=_POW_ULP) if n in ("zero_start", "three_d_npt10")
              else pytest.param(n, marks=_NO_FMA_SEQ) if n in _SEQ_OFF_ARM64 else n for n in sorted(CASES)]


@pytest.mark.parametrize("name", _SEQ_CASES)
def test_evaluation_sequence_matches_minqa(name):
    c = CASES[name]
    seen = []

    def fn(x):
        v = float(FUNS[name](x))
        seen.append(np.concatenate([x, [v]]))
        return v

    ctrl = c["control"] if isinstance(c["control"], dict) else {}
    res = minqa_bobyqa(fn, _arr(c["par0"]), lower=_arr(c["lower"]), upper=_arr(c["upper"]),
                       npt=ctrl.get("npt"), maxfun=ctrl.get("maxfun", 10000))
    rx = np.array(c["x"], dtype=float).reshape(len(c["f"]), -1)
    rf = np.array(c["f"], dtype=float)
    E = np.array(seen)
    assert res["feval"] == c["feval"]
    assert res["ierr"] == c["ierr"]
    assert E.shape[0] == len(rf)
    np.testing.assert_allclose(E[:, :-1], rx, rtol=0, atol=1e-12)
    np.testing.assert_allclose(E[:, -1], rf, rtol=1e-12, atol=1e-12)
    np.testing.assert_allclose(res["par"], _arr(c["res_par"]), rtol=0, atol=1e-12)
    assert res["fval"] == pytest.approx(c["fval"], rel=1e-12, abs=1e-12)


@_NO_FMA_REPLAY
@pytest.mark.parametrize("name", sorted(CASES))
def test_points_bitwise_when_fed_r_values(name):
    """Replay: fn checks that the k-th point equals R's k-th point bit for bit and returns R's k-th f.
    This removes the objective's own last-bit differences (R's pow() and Python's math.pow() disagree
    in the last bit at a few of these points), so what is left is the optimiser alone."""
    c = CASES[name]
    rx = np.array(c["x"], dtype=float).reshape(len(c["f"]), -1)
    rf = np.array(c["f"], dtype=float)
    k = [0]

    def fn(x):
        i = k[0]
        assert i < len(rf), "more evaluations than R"
        assert np.array_equal(np.asarray(x, float), rx[i]), (i, list(x), list(rx[i]))
        k[0] += 1
        return float(rf[i])

    ctrl = c["control"] if isinstance(c["control"], dict) else {}
    res = minqa_bobyqa(fn, _arr(c["par0"]), lower=_arr(c["lower"]), upper=_arr(c["upper"]),
                       npt=ctrl.get("npt"), maxfun=ctrl.get("maxfun", 10000))
    assert k[0] == len(rf)
    assert res["feval"] == c["feval"] and res["ierr"] == c["ierr"]
    assert np.array_equal(res["par"], _arr(c["res_par"]))
