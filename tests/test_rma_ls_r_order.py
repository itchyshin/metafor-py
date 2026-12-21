"""rma.ls (location-scale model) in R's arithmetic on arm64 macOS (D-287 stage S1), against live-R output (tests/oracle_rmals_s1/oracle.json,
written by make_oracle.R with R 4.6.0 / metafor 5.3-4 on macOS arm64, every number as a hex float).

On macOS arm64 with Accelerate's legacy Fortran BLAS symbols, rma_uni(scale=...) computes .ll.rma.ls, its starting values (rstandard of the HE fit,
log(), scale(), colMeans(), sd()), the scale() step, the full numDeriv Hessian and nlminb's ddot/dnrm2 in R's call order, so the objective at 240
points, every point of nlminb's path, alpha, beta, tau2, va and the Hessian equal R's bit for bit.  METAFOR_MV_RLINALG=0 opts out (the switch of
rma_mv); elsewhere nothing changes.
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo
from metafor import _mvlinalg as ml
import sys

ru = sys.modules["metafor.rma_uni"]

_H = os.path.dirname(os.path.abspath(__file__))
_O = {c["id"]: c for c in json.load(open(os.path.join(_H, "oracle_rmals_s1", "oracle.json")))}
_ARGS = {   # id -> (mods, scale, method) as given to R
    "bcg_ablatc_REML": (None, "~ ablatc", "REML"),
    "bcg_mods_ablatc_REML": ("~ ablatc", "~ ablatc", "REML"),
    "bcg_ablatc_alloc_ML": (None, "~ ablatc + alloc", "ML"),
    "d16_x1_x2_REML": (None, "~ x1 + x2", "REML"),
}
_DATA = {}

MAC = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="R's arithmetic for rma.ls needs macOS arm64 with Accelerate (default there)")


def _h(v):
    return np.array([float.fromhex(x) for x in v], dtype=float)


def _csv(name):
    if name not in _DATA:
        a = np.genfromtxt(os.path.join(_H, "oracle_rmals_s1", name), delimiter=",", names=True, skip_header=0)
        _DATA[name] = {k: np.asarray(a[k], dtype=float) for k in a.dtype.names}
    return _DATA[name]


def _fit(cid):
    mods, scale, method = _ARGS[cid]
    d = _csv("d16.csv" if cid.startswith("d16") else "bcg.csv")
    return mf.rma_uni(yi=d["yi"], vi=d["vi"], mods=mods, scale=scale, data=d, method=method)


def _mat(c, key, ncol):
    return _h(c[key]).reshape(-1, ncol, order="F")


def test_switch_is_the_rma_mv_switch():
    """The rma.ls path follows the one R-order switch of rma_mv: default on for macOS arm64 with Accelerate, METAFOR_MV_RLINALG=0 opts out."""
    env = os.environ.get("METAFOR_MV_RLINALG", "").strip()
    assert mvo._R_LINALG is {"1": True, "0": False}.get(env, mvo._DEFAULT_R_LINALG)


@MAC
@pytest.mark.parametrize("cid", sorted(_O))
def test_objective_bit_exact(cid):
    """.ll.rma.ls at 80 points (REML and ML, 40 each) equals R's to the last bit."""
    c = _O[cid]
    q = c["ncolZ"][0]
    X = _mat(c, "X", c["ncolX"][0])
    Z = _mat(c, "Z", q)
    yi, vi = _h(c["yi"]), _h(c["vi"])
    bad = []
    with ru._ls_r_scope():
        for pt in c["pts"]:
            v = ru._ll_ls(_h(pt["par"]), yi, vi, X, Z, bool(pt["reml"]), True, "log")
            if v != _h(pt["val"])[0]:
                bad.append((pt["par"], v, _h(pt["val"])[0]))
    assert not bad, f"{len(bad)} of {len(c['pts'])} points differ, first {bad[0]}"


@MAC
@pytest.mark.parametrize("cid", sorted(_O))
def test_scale_step(cid):
    """colMeans(), sd() and scale() of the scale columns (non-dummy ones) as R computes them."""
    c = _O[cid]
    q = c["ncolZ"][0]
    Z = _mat(c, "Z", q)
    cols = Z[:, 1:]
    is_d = np.array([ru._is_dummy(Z[:, j]) for j in range(1, q)])
    with ru._ls_r_scope():
        meanZ, sdZ, Zs = ru._ls_scale_cols_r(cols, is_d)
    assert np.array_equal(meanZ, _h(c["meanZ"]))
    assert np.array_equal(sdZ, _h(c["sdZ"]))
    Rs = _h(c["scaled"]).reshape(Z.shape[0], q - 1, order="F")
    assert np.array_equal(Zs, Rs)


@MAC
@pytest.mark.parametrize("cid", sorted(_O))
def test_path_and_estimates_bit_exact(cid):
    """Start values (the first evaluation), every evaluation of nlminb and of the numDeriv Hessian, and the final estimates equal R's bit for bit."""
    c = _O[cid]
    seen = []
    orig = ru._ll_ls

    def spy(par, *a, **k):
        seen.append(np.array(par, dtype=float))
        return orig(par, *a, **k)

    ru._ll_ls = spy
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            m = _fit(cid)
    finally:
        ru._ll_ls = orig
    Rtr = [_h(s.split(",")) for s in c["trace"]]
    assert np.array_equal(seen[0], Rtr[0]), "start values differ"
    n = min(len(seen), len(Rtr))
    first = next((i for i in range(n) if not np.array_equal(seen[i], Rtr[i])), None)
    assert first is None, f"evaluation {first} differs (port {len(seen)} evaluations, R {len(Rtr)})"
    assert len(seen) == len(Rtr)
    assert np.array_equal(np.ravel(m.alpha), _h(c["alpha"]))
    assert np.array_equal(np.ravel(m.beta), _h(c["beta"]))
    assert np.array_equal(np.ravel([m.tau2]) if np.ndim(m.tau2) == 0 else np.ravel(m.tau2), _h(c["tau2"]))
    qq = c["ncolZ"][0]
    assert np.array_equal(np.asarray(m.H, dtype=float), _h(c["H"]).reshape(qq, qq, order="F"))
    assert np.array_equal(np.asarray(m.va, dtype=float), _h(c["va"]).reshape(qq, qq, order="F"))


@pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="Mac arm64 only")
def test_opt_out_is_the_earlier_path():
    """With the switch off (METAFOR_MV_RLINALG=0 or r_order_linalg(False)) rma_uni(scale=) is the unscoped function: the earlier NumPy path."""
    cid = "bcg_ablatc_REML"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = _csv("bcg.csv")
        with mvo.r_order_linalg(False):
            a = _fit(cid)
            b = ru._rma_uni_plain(yi=d["yi"], vi=d["vi"], scale="~ ablatc", data=d, method="REML")
    assert np.array_equal(np.ravel(a.alpha), np.ravel(b.alpha))


def test_signature_unchanged():
    import inspect
    p = list(inspect.signature(mf.rma_uni).parameters)
    assert p[:6] == ["yi", "vi", "sei", "weights", "mods", "scale"]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# S2: the memory alignment of R's work arrays in qr() / qr.coef() (vecLib's ddot and dnrm2 depend on it)
# ---------------------------------------------------------------------------------------------------------------------------------------------

_Q = json.load(open(os.path.join(_H, "oracle_rmals_s1", "oracle_qr.json")))


def test_alignment_off_by_default():
    """Outside the rma.ls scope invcalc() is the earlier one (NumPy's copies): the influence functions' scoped path does not change."""
    from metafor import _rlinalg as rl
    assert rl._R_ALIGN[0] is False


def test_alignment_of_work_arrays():
    from metafor import _rlinalg as rl
    with rl.r_alloc_alignment(True):
        small = rl._ralloc(np.arange(16.0).reshape(8, 2))
        large = rl._ralloc(np.arange(18.0).reshape(9, 2))
        assert small.ctypes.data % 16 == 8 and large.ctypes.data % 16 == 0
        assert np.array_equal(small, np.arange(16.0).reshape(8, 2)) and small.flags.f_contiguous
    assert not rl._R_ALIGN[0]


@MAC
def test_qr_p2_bit_exact():
    """invcalc on the 8 x 2 problem where the aligned ddot of SciPy differs from R's by one ulp: with R's alignment the QR, st and the objective are R's."""
    from metafor import _rlinalg as rl
    k = 8
    sWX = _h(_Q["sWX"]).reshape(k, 2, order="F")
    d = _csv("pcA.csv")
    X = np.column_stack([np.ones(k), d["x1m"]])
    Z = np.column_stack([np.ones(k), _h(_Q["Zcol"])])
    a = _h(_Q["a"])
    with ru._ls_r_scope():
        qr = rl._ralloc(sWX)
        qraux, jpvt, rank = rl.dqrdc2(qr, 1e-7)
        assert np.array_equal(qr.ravel(order="F"), _h(_Q["qr"]))
        assert np.array_equal(qraux, _h(_Q["qraux"]))
        tau2 = ru._ls_tau2(a, Z, "log")
        W = np.diag(1 / (d["vi"] + tau2))
        assert np.array_equal(rl.invcalc(X, W, k).ravel(order="F"), _h(_Q["st"]))
        assert ru._ll_ls(a, d["yi"], d["vi"], X, Z, True, True, "log") == _h(_Q["ll"])[0]


def test_influence_scope_leaves_the_ls_path_alone():
    """The scoped R-order path of the influence functions (_r_linalg_scope, on every system) does not switch on the R-order rma.ls objective or
    start chain: inside it _ll_ls is the earlier function (so nothing changes off macOS arm64, or with METAFOR_MV_RLINALG=0)."""
    c = _O["bcg_ablatc_REML"]
    X = _mat(c, "X", c["ncolX"][0])
    Z = _mat(c, "Z", c["ncolZ"][0])
    yi, vi = _h(c["yi"]), _h(c["vi"])
    called = []
    orig = ru._ll_ls_r
    ru._ll_ls_r = lambda *a, **k: called.append(1) or orig(*a, **k)
    try:
        with ru._r_linalg_scope():
            ru._ll_ls(_h(c["pts"][0]["par"]), yi, vi, X, Z, True, True, "log")
            assert not ru._LS_R[0]
        with ru._ls_r_scope():
            ru._ll_ls(_h(c["pts"][0]["par"]), yi, vi, X, Z, True, True, "log")
    finally:
        ru._ll_ls_r = orig
    assert called == [1]


@MAC
@pytest.mark.parametrize("extra", [dict(control=dict(optimizer="optim", optmethod="BFGS")), dict(randhet=True)])
def test_other_optimizers_and_randhet_keep_the_earlier_path(extra):
    """Only nlminb fits without randhet are emulated bit for bit; optim (and the other optimizers) and randhet are the earlier arithmetic."""
    d = _csv("bcg.csv")
    seen = []
    orig = ru._ll_ls
    ru._ll_ls = lambda *a, **k: seen.append(ru._LS_R[0]) or orig(*a, **k)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mf.rma_uni(yi=d["yi"], vi=d["vi"], scale="~ ablatc", data=d, method="REML", **extra)
    finally:
        ru._ll_ls = orig
    assert not any(seen)
