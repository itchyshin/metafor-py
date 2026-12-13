"""conv.fivenum(method = "qe"): estmeansd's qe.fit follows R's optimiser path (qgamma port + vecLib dot products).

Oracle: tests/oracle_r21_fivenum/qe_oracle.json (make_qe_oracle.R; estmeansd 1.0.1 on R 4.6.0 linked to Apple's
vecLib BLAS), the 12 study inputs of the qe cases of the escalc-r14 and pf-r2 comparison records.  Before this
change 4 of the 12 selected fits (S3skew studies 1 and 3, S2 study 1, S1 study 3) differed from R by 7e-8 to
3e-4; the cause was (1) scipy's gammaincinv standing in for R's qgamma and (2) the reference-BLAS dot products in
L-BFGS-B where R calls vecLib, whose summation order depends on 16-byte alignment.

The bitwise checks need macOS on arm64 with vecLib (the R build compared with); elsewhere they are skipped.
"""
import ctypes
import json
import math
import os
import platform
import random

import numpy as np
import pytest

from metafor import _lbfgsb as L

try:
    from metafor_estmeansd import _estmeansd as E
except ImportError:          # the add-on is not installed: run from the source tree
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "addons", "estmeansd", "src"))
    from metafor_estmeansd import _estmeansd as E

HERE = os.path.dirname(__file__)
ORACLE = json.load(open(os.path.join(HERE, "oracle_r21_fivenum", "qe_oracle.json")))
CASES = [k for k in ORACLE if k != "meta"]
MAC_ARM = platform.system() == "Darwin" and platform.machine().lower() in ("arm64", "aarch64")
needs_veclib = pytest.mark.skipif(not (MAC_ARM and L.veclib_available()), reason="needs vecLib on arm64 macOS")
KEYMAP = {"min": "mn", "q1": "q1", "med": "md", "q3": "q3", "max": "mx", "n": "n"}


def fx(s):
    if s in ("NaN", "NA"):
        return math.nan
    return float.fromhex(s)


def _inputs(case):
    return {KEYMAP[k]: float(v) for k, v in ORACLE[case]["inputs"].items()}


@needs_veclib
@pytest.mark.parametrize("case", CASES)
def test_qe_fit_families_bitwise(case):
    """normal, log-normal and gamma fits equal R's to the last bit (par and objective value)."""
    assert E.LBFGSB_BLAS == "veclib"
    fits, _ = E.qe_fit(**_inputs(case))
    o = ORACLE[case]
    for fam in ("normal", "log-normal", "gamma"):
        par, val = fits[fam]
        assert [fx(v) for v in o["par"][fam]] == par, (case, fam)
        assert fx(o["values"][fam]) == val, (case, fam)


@needs_veclib
@pytest.mark.parametrize("case", CASES)
def test_qe_mean_sd(case):
    """Selected distribution as in R; mean and sd bitwise unless the Weibull fit is selected (its start value
    still uses stand-ins: unbounded nlminb and Python's gamma function), then to 1e-12."""
    r = E.qe_mean_sd(**_inputs(case))
    o = ORACLE[case]
    assert r["selected_dist"] == o["selected"]
    m, s = fx(o["mean"]), fx(o["sd"])
    if o["selected"] == "weibull":
        assert abs(r["est_mean"] - m) <= 1e-12 * abs(m) and abs(r["est_sd"] - s) <= 1e-12 * abs(s)
    else:
        assert (r["est_mean"], r["est_sd"]) == (m, s), case


@needs_veclib
def test_reference_blas_does_not_follow_r_here():
    """With the reference BLAS (the previous behaviour) the S3skew study-1 log-normal fit ends elsewhere than R's
    (relative 4e-7): the dot-product rounding of vecLib is needed, not only the qgamma port."""
    saved = E.LBFGSB_BLAS
    try:
        E.LBFGSB_BLAS = "reference"
        fits, _ = E.qe_fit(**_inputs("S3skew_1"))
    finally:
        E.LBFGSB_BLAS = saved
    r = [fx(v) for v in ORACLE["S3skew_1"]["par"]["log-normal"]]
    assert fits["log-normal"][0] != r
    assert max(abs(a - b) / abs(b) for a, b in zip(fits["log-normal"][0], r)) > 1e-8


@needs_veclib
def test_alignment_parity_matters_s1_study1():
    """Why S1 study 1 regressed in an earlier attempt: vecLib's ddot sums in a different order when the second
    vector is not 16-byte aligned.  Placing R's work block at the wrong parity moves the S1 study-1 gamma fit off
    R's path (relative 3e-7); the right parity (block on a 16-byte boundary, as R's large vectors are) gives R's."""
    orig = L._veclib_ddot

    def shifted(n, x, ix, y, iy):          # pretend every work array starts one double later
        class S(list):
            pass
        xs, ys = S(x), S(y)
        xs.roff = getattr(x, "roff", 0) + 1
        ys.roff = getattr(y, "roff", 0) + 1
        return orig(n, xs, ix, ys, iy)

    r = [fx(v) for v in ORACLE["S1_1"]["par"]["gamma"]]
    L._veclib_ddot = shifted
    try:
        wrong = E.qe_fit(**_inputs("S1_1"))[0]["gamma"][0]
    finally:
        L._veclib_ddot = orig
    right = E.qe_fit(**_inputs("S1_1"))[0]["gamma"][0]
    assert right == r
    assert max(abs(a - b) / abs(b) for a, b in zip(wrong, r)) > 1e-8


@needs_veclib
def test_veclib_ddot_placement():
    """_veclib_ddot places the vectors at the parity of their offset in R's block: it equals a direct vecLib call on
    a 16-byte-aligned buffer at that offset, and for n >= 5 the two parities can give different sums."""
    lib = ctypes.CDLL(L._VECLIB_PATH)
    lib.ddot_.restype = ctypes.c_double
    dp = ctypes.POINTER(ctypes.c_double)
    rng = random.Random(7)
    differs = 0
    for n in (2, 4, 5, 8, 10):
        for _ in range(50):
            x = [rng.uniform(-1, 1) * 10 ** rng.uniform(-3, 3) for _ in range(n)]
            y = [rng.uniform(-1, 1) * 10 ** rng.uniform(-3, 3) for _ in range(n)]
            vals = []
            for par in (0, 1):
                xa = L._RArr([0.0] + x)
                ya = L._RArr([0.0] + y)
                xa.roff = 0
                ya.roff = par
                got = L._veclib_ddot(n, xa, 1, ya, 1)
                raw = np.zeros(n + 8)
                k = ((raw.ctypes.data // 8) % 2 + par) % 2          # element k has the wanted parity
                raw[k:k + n] = y
                bx = np.zeros(n + 8)
                kx = (bx.ctypes.data // 8) % 2
                bx[kx:kx + n] = x
                nn, one = ctypes.c_int(n), ctypes.c_int(1)
                ref = lib.ddot_(ctypes.byref(nn), ctypes.cast(bx.ctypes.data + 8 * kx, dp), ctypes.byref(one),
                                ctypes.cast(raw.ctypes.data + 8 * k, dp), ctypes.byref(one))
                assert got == ref
                vals.append(got)
            differs += vals[0] != vals[1]
    assert differs > 0


def test_reference_default_unchanged():
    """optim_lbfgsb's default is still the reference BLAS (other callers are not affected)."""
    import inspect
    assert inspect.signature(L.optim_lbfgsb).parameters["blas"].default == "reference"
    assert L._BLAS_MODE[0] == "reference"
    res = L.optim_lbfgsb(lambda p: (p[0] - 1) ** 2 + (p[1] + 2) ** 2 + p[0] * p[1], [0.5, 0.5],
                         lower=[-5, -5], upper=[5, 5])
    assert L._BLAS_MODE[0] == "reference"
    assert res["convergence"] == 0


def test_bad_blas_name():
    with pytest.raises(ValueError):
        L.optim_lbfgsb(lambda p: float(p[0] ** 2), [1.0], lower=[-1], upper=[2], blas="openblas")
