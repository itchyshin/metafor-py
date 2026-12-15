"""rma_mv() with R's call order and R's LAPACK (the internal switch _mv_optim.r_order_linalg / METAFOR_MV_RLINALG=1).

Oracle: tests/mv_b2_r_trace.json, R 4.6.0 (vecLib BLAS, R's own libRlapack 3.12.1) and metafor 5.3-4 on Mac arm64:
every evaluation of metafor:::.ll.rma.mv under nlminb for five fits (m-konst-mods: konstantopoulos2011, mods = ~ year,
random = ~ 1 | district/school; berkey1998 ~ outcome + year with struct CS, DIAG, UN and HCS), and R's estimates.
With the switch on, nlminb's own ddot/dnrm2 (DD7TPR/DV2NRM) are vecLib's on macOS (UN and HCS need that to follow R).

On Mac arm64 the port then reproduces R to the last bit: the starting values, the objective at every point R evaluated,
nlminb's path and the estimates.  Those tests are skipped elsewhere: there rma_mv keeps the NumPy path by default, whose
known gap to R on these fits (up to about 3e-5 relative) is outside kind B.  The default/override logic and the kernel
swap are tested on every platform.
"""
import ctypes
import json
import math
import os
import platform
import warnings

import numpy as np
import pytest

import metafor as mf
import metafor._mv_optim as mvo
from metafor import _mvlinalg as ml

BITWISE = platform.machine().lower() in ("arm64", "aarch64") and platform.system() == "Darwin"
ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "mv_b2_r_trace.json")))
RLAPACK = "/Library/Frameworks/R.framework/Resources/lib/libRlapack.dylib"
MAC_R_PATH = pytest.mark.skipif(not (BITWISE and ml._lib is not None),
                                reason="tests the macOS arm64 R-order path (Accelerate); elsewhere rma_mv uses the NumPy path, whose "
                                       "known gap to R (up to about 3e-5 relative on these fits) is outside kind B")


def _h(v):
    return np.array([float.fromhex(z) for z in v])


def _fit(cid):
    if cid == "m-konst-mods":
        d = {k: _h(v) for k, v in ORACLE["data"]["konst"].items()}
        return mf.rma_mv(d["yi"], d["vi"], mods="~ year", random="~ 1 | district/school", data=d)
    b = ORACLE["data"]["berkey"]
    d = dict(yi=_h(b["yi"]), year=_h(b["year"]), trial=np.array(b["trial"], dtype=float),
             outcome=np.array(b["outcome"], dtype=object))
    V = _h(b["V"]).reshape(10, 10, order="F")
    return mf.rma_mv(d["yi"], V, mods="~ outcome + year", random="~ outcome | trial", struct=cid.split("/")[2], data=d)


def _fit_capture(cid):
    """The fit with the switch on, recording the objective nlminb sees and the points it asks for."""
    cap = {"x": []}
    orig = mvo.nlminb

    def spy(start, objective, control=None, fun="rma", check=True):
        cap["objective"] = objective
        cap["start"] = np.array(start, dtype=float)

        def obj(z):
            cap["x"].append(np.array(z, dtype=float))
            return objective(z)
        return orig(start, obj, control=control, fun=fun, check=check)

    mvo.nlminb = spy
    try:
        with warnings.catch_warnings(), mvo.r_order_linalg(True):
            warnings.simplefilter("ignore")
            m = _fit(cid)
            cap["f_at_R"] = [cap["objective"](_h(p)) for _, p in ORACLE["cases"][cid]["trace"]]
    finally:
        mvo.nlminb = orig
    return m, cap


def test_switch_default_and_scope():
    """Default (owner ruling R-b3): on for macOS arm64 with Accelerate, off elsewhere; METAFOR_MV_RLINALG=0/1 override."""
    env = os.environ.get("METAFOR_MV_RLINALG", "").strip()
    expect = {"1": True, "0": False}.get(env, BITWISE and ml._lib is not None)
    assert mvo._R_LINALG is expect
    assert mvo._DEFAULT_R_LINALG is (BITWISE and ml._lib is not None)
    before = mvo._R_LINALG
    with mvo.r_order_linalg(not before):
        assert mvo._R_LINALG is (not before)
    assert mvo._R_LINALG is before


@MAC_R_PATH
@pytest.mark.parametrize("cid", sorted(ORACLE["cases"]))
def test_default_fit(cid):
    """rma_mv() as a user calls it (no switch touched): R's estimates to the last bit (Mac arm64, default on)."""
    if os.environ.get("METAFOR_MV_RLINALG", "").strip() in ("0", "1"):
        pytest.skip("METAFOR_MV_RLINALG set: not the default configuration")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = _fit(cid)
    fit = {k: _h(v) for k, v in ORACLE["cases"][cid]["fit"].items()}
    for k in ("beta", "se", "sigma2", "tau2", "rho"):
        assert np.array_equal(np.ravel(np.atleast_1d(getattr(m, k))), fit[k]), k


def test_lapack_translation_matches_rlapack():
    """chol(), chol2inv(), DGETRF and solve() against R's own libRlapack (needs R installed; unblocked and blocked)."""
    if not (BITWISE and ml._lib is not None and os.path.exists(RLAPACK)):
        pytest.skip("needs Mac arm64 with Accelerate and R's libRlapack")
    L = ctypes.CDLL(RLAPACK)
    I = ctypes.c_int
    one = ctypes.c_size_t(1)

    def call(name, *a):
        getattr(L, name)(*a)

    rng = np.random.default_rng(15)
    for n in (1, 2, 3, 7, 10, 33, 56, 64, 65, 100, 130):
        Z = rng.normal(size=(n, n + 2))
        A = Z @ Z.T / (n + 2) + np.diag(rng.uniform(0.01, 1, n))
        a = np.array(np.triu(A), order="F")
        info = I(0)
        call("dpotrf_", b"U", ctypes.byref(I(n)), a.ctypes.data_as(ctypes.c_void_p), ctypes.byref(I(n)), ctypes.byref(info), one)
        assert np.array_equal(np.triu(a), ml.chol(A))
        w = np.array(np.triu(a), order="F")
        call("dpotri_", b"U", ctypes.byref(I(n)), w.ctypes.data_as(ctypes.c_void_p), ctypes.byref(I(n)), ctypes.byref(info), one)
        w = np.triu(w)
        assert np.array_equal(w + np.triu(w, 1).T, ml.chol2inv(np.triu(a)))
        G = rng.normal(size=(n, n))
        B = rng.normal(size=(n, 2))
        g, b = np.array(G, order="F"), np.array(B, order="F")
        ip = (I * n)()
        call("dgesv_", ctypes.byref(I(n)), ctypes.byref(I(2)), g.ctypes.data_as(ctypes.c_void_p), ctypes.byref(I(n)), ip,
             b.ctypes.data_as(ctypes.c_void_p), ctypes.byref(I(n)), ctypes.byref(info))
        assert np.array_equal(b, ml.solve(G, B))
        s = 0.0                                                     # R's det_ge_real on the LU factors of DGESV
        for i in range(n):
            s += math.log(abs(g[i, i]))
        assert ml.det_modulus(G) == s


@MAC_R_PATH
@pytest.mark.parametrize("cid", sorted(ORACLE["cases"]))
def test_objective_start_path_and_estimates(cid):
    case = ORACLE["cases"][cid]
    m, cap = _fit_capture(cid)
    fit = {k: _h(v) for k, v in case["fit"].items()}
    assert np.array_equal(cap["start"], _h(case["trace"][0][1]))                           # R's starting values
    assert [float.fromhex(f) for f, _ in case["trace"]] == cap["f_at_R"]                   # objective at R's points
    assert len(cap["x"]) == len(case["trace"])                                              # nlminb's path is R's
    assert all(np.array_equal(x, _h(p)) for x, (_, p) in zip(cap["x"], case["trace"]))
    assert np.array_equal(np.ravel(m.beta), fit["beta"]) and np.array_equal(np.ravel(m.se), fit["se"])
    for k in ("sigma2", "tau2", "rho"):
        assert np.array_equal(np.atleast_1d(getattr(m, k)), fit[k])


def test_nlminb_kernels_swapped_only_inside_switched_fit():
    from metafor import _nlminb as nb
    orig = (nb.dd7tpr, nb.dv2nrm)
    seen = []
    real_opt = mvo.nlminb

    def spy(*a, **k):
        seen.append((nb.dd7tpr, nb.dv2nrm))
        return real_opt(*a, **k)
    mvo.nlminb = spy
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with mvo.r_order_linalg(True):
                _fit("m-konst-mods")
            with mvo.r_order_linalg(False):
                _fit("m-konst-mods")
    finally:
        mvo.nlminb = real_opt
    assert (nb.dd7tpr, nb.dv2nrm) == orig
    if ml._lib is not None:
        assert seen[0] == (ml.nlminb_ddot, ml.nlminb_dnrm2)
    assert seen[-1] == orig
