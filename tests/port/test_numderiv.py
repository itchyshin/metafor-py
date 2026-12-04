# SPDX-License-Identifier: GPL-2.0-or-later
"""numDeriv::hessian() (src/metafor/_numderiv.py) against R, and the control argument hessianCtrl in
rma_uni(scale=), rma_mv(cvvc=True) and selmodel().

Reference: data/numderiv_r_reference.json, made by data/numderiv_r_reference.R (R 4.6.0, numDeriv 2016.8-1.1 by
Paul Gilbert and Ravi Varadhan, metafor 5.3-4, R's default BLAS on the machine that made it).

Three kinds of checks:
  1. Plain functions (+, -, *, / and sqrt only): Hessian and genD() derivative vector are the same bits as in R,
     on every platform.
  2. Replay: R recorded every point and every function value that numDeriv::hessian() used inside
     rma.uni(scale=).  The Python code asks for the same points in the same order (same bits) and, fed with R's
     function values, returns the same bits as R's Hessian.  So the algorithm is not a source of difference.
  3. Fits: what remains between the Python fit and R is the rounding of the likelihood itself (it agrees with
     R's to about 1e-15 relative, not bit for bit), which Richardson extrapolation with r = 8 amplifies.  These
     are tolerance comparisons; the tolerances come from measured gaps, see _LS_TOL.
"""
import json
import math
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _numderiv as ND
from metafor._optim import numderiv_hessian

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "numderiv_r_reference.json")) as _fh:
    REF = json.load(_fh)
fh = float.fromhex


def _bits(a):
    return [float(v).hex() for v in np.ravel(a)]


def _hexes(v):
    """A JSON entry of hexadecimal doubles (a single value is stored without brackets) as normalised hex strings."""
    return [fh(z).hex() for z in (v if isinstance(v, list) else [v])]


def _args(a):
    """R's method.args (an empty R list is stored as [])."""
    return dict(a) if isinstance(a, dict) else {}


# ---- 1. plain functions: same operations in the same order as in data/numderiv_r_reference.R ------------------------
def quad(x):
    return x[0] * x[0] * x[1] + 3 * x[0] / x[1] + math.sqrt(x[0] * x[0] + x[1] * x[1] + 1)


def rosen(x):
    return 100 * (x[1] - x[0] * x[0]) * (x[1] - x[0] * x[0]) + (1 - x[0]) * (1 - x[0])


def one(x):
    return x[0] * x[0] * x[0] - 2 * x[0] + 1 / (1 + x[0] * x[0])


def three(x):
    return (x[0] * x[1] * x[2] + math.sqrt(1 + x[0] * x[0] + 2 * x[1] * x[1] + 3 * x[2] * x[2])
            - x[1] / (2 + x[2] * x[2]))


def four(x):
    return ((x[0] - x[1]) * (x[0] - x[1]) * x[2] + x[3] * x[3] * x[3] / (1 + x[0] * x[0]) + x[1] * x[2] * x[3]
            + math.sqrt(2 + x[2] * x[2]))


FUNS = dict(quad=quad, rosen=rosen, one=one, three=three, four=four)
PLAIN = REF["plain"]
_PLAIN_IDS = ["%s-%d" % (p["f"], i) for i, p in enumerate(PLAIN)]


def _plain_fun(p):
    f = FUNS[p["f"]]
    return lambda x: f([float(v) for v in x])


@pytest.mark.parametrize("p", PLAIN, ids=_PLAIN_IDS)
def test_hessian_same_bits_as_R(p):
    x = [fh(v) for v in _hexes(p["xhex"])]
    H = ND.hessian(_plain_fun(p), x, method_args=_args(p["args"]))
    assert _bits(H) == _hexes(p["H"])
    assert _bits(H) == _bits(H.T)


@pytest.mark.parametrize("p", PLAIN, ids=_PLAIN_IDS)
def test_genD_same_bits_as_R(p):
    x = [fh(v) for v in _hexes(p["xhex"])]
    g = ND.genD(_plain_fun(p), x, method_args=dict(_args(p["args"]), d=_args(p["args"]).get("d", 0.1)))
    assert _bits(g["D"]) == _hexes(p["D"])
    assert float(g["f0"]).hex() == fh(p["f0"]).hex()
    assert g["p"] == len(x)


def test_defaults_and_argument_names():
    p = PLAIN[0]
    x = [fh(v) for v in _hexes(p["xhex"])]
    f = _plain_fun(p)
    want = _hexes(p["H"])                                   # R defaults: d=0.1, eps=1e-4, r=4, v=2
    assert _bits(ND.hessian(f, x)) == want
    assert _bits(ND.hessian(f, x, method_args={"r": 4, "d": 0.1, "eps": 1e-4, "v": 2, "zero_tol": ND.ZERO_TOL})) == want
    assert _bits(ND.hessian(f, x, method_args={"zero.tol": ND.ZERO_TOL, "show.details": False})) == want
    assert _bits(numderiv_hessian(f, x)) == want                           # the old name in _optim
    assert ND.ZERO_TOL == math.sqrt(2.220446049250313e-16 / 7e-7)
    p3 = PLAIN[10]                                                         # zero.tol and eps do change the result
    H3 = ND.hessian(_plain_fun(p3), [fh(v) for v in _hexes(p3["xhex"])], method_args={"r": 6, "zero_tol": 1, "eps": 1e-2})
    assert _bits(H3) == _hexes(p3["H"])


def test_number_and_order_of_function_calls():
    """R calls the function 1 + 1 + 2*r*n + r*n*(n-1) times (length check, f0, diagonal, off-diagonal)."""
    for n, r in ((1, 4), (2, 8), (3, 6), (4, 4)):
        calls = []

        def f(x):
            calls.append(_bits(x))
            return float(sum(v * v for v in x))
        x0 = [0.5 + i for i in range(n)]
        ND.hessian(f, x0, method_args={"r": r})
        assert len(calls) == 2 + 2 * r * n + r * n * (n - 1)
        assert calls[0] == calls[1] == _bits(x0)


def test_errors_as_in_R():
    f = _plain_fun(PLAIN[0])
    with pytest.raises(ValueError, match="The current code assumes v is 2"):
        ND.hessian(f, [1.3, -0.7], method_args={"v": 3})
    with pytest.raises(ValueError, match="method not implemented."):
        ND.hessian(f, [1.3, -0.7], method="simple")
    with pytest.raises(ValueError, match="Richardson method for hessian assumes a scalar valued function."):
        ND.hessian(lambda x: np.array([1.0, 2.0]), [1.3, -0.7])
    with pytest.raises(IndexError, match="subscript out of bounds"):      # R fails the same way for r = 1
        ND.hessian(f, [1.3, -0.7], method_args={"r": 1})


def test_infinite_function_values_do_not_raise():
    """A likelihood that returns Inf away from the estimate gives non-finite entries, as in R (no exception)."""
    H = ND.hessian(lambda x: math.inf if x[0] > 1.0 else float(x[0] * x[0] + x[1] * x[1]), [1.0, 2.0])
    assert not np.all(np.isfinite(H))


# ---- 2. replay of R's traces inside rma.uni(scale=) -------------------------------------------------------------------
LS = REF["ls"]


@pytest.mark.parametrize("cid", list(LS))
def test_replay_of_R_trace_gives_R_hessian_bit_for_bit(cid):
    t = LS[cid]["trace"]
    px = [_hexes(p) for p in t["px"]]
    pf = [fh(v) for v in t["pf"]]
    it = iter(zip(px, pf))
    seen = []

    def replay(par):
        want_x, val = next(it)
        seen.append(_bits(par) == want_x)
        return val

    x = [fh(v) for v in _hexes(t["x"])]
    H = ND.hessian(replay, x, method_args=_args(t["method.args"]))
    assert all(seen) and len(seen) == len(pf) and next(it, None) is None    # same points, same order, same count
    assert _bits(H) == _hexes(t["H"])


# ---- 3. fits --------------------------------------------------------------------------------------------------------
def _data(name):
    return {k: (np.array(v, dtype=float) if k not in ("alloc", "grp") else np.array(v, dtype=object))
            for k, v in REF["data"][name].items()}


def _fit_ls(cid, spy=None):
    sp = LS[cid]["spec"]
    kw = {k: (np.array(v, dtype=float) if k == "alpha" else v) for k, v in sp["args"].items()}
    if "alpha" in kw:
        kw["alpha"] = np.array([np.nan if v is None else v for v in sp["args"]["alpha"]], dtype=float)
    orig = ND.hessian
    if spy is not None:
        ND.hessian = lambda func, x, method="Richardson", method_args=None: spy(orig, func, x, method_args)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return mf.rma_uni("yi", "vi", data=_data(sp["data"]), **kw)
    finally:
        ND.hessian = orig


@pytest.mark.parametrize("cid", list(LS))
def test_rma_uni_calls_hessian_as_R_does(cid):
    """All q scale coefficients are passed (a fixed one too), with R's method.args (r = 8 unless hessianCtrl sets
    it, other hessianCtrl entries passed on), and the likelihood at R's points agrees with R's to 1e-14 relative
    (measured: at most 2.8e-15 on arm64 macOS and on x86-64 Linux)."""
    t = LS[cid]["trace"]
    got = {}

    def spy(orig, func, x, method_args):
        got["n"], got["args"] = len(x), dict(method_args)
        pts = [np.array([fh(v) for v in _hexes(p)]) for p in t["px"]]
        got["f"] = np.array([float(func(p)) for p in pts])
        return orig(func, x, method_args=method_args)

    _fit_ls(cid, spy)
    assert got["n"] == t["n"]
    assert got["args"] == t["method.args"]
    np.testing.assert_allclose(got["f"], [fh(v) for v in t["pf"]], rtol=1e-14, atol=0)


# Relative tolerances for the Hessian-derived fields against the stored R values: the smallest of 1e-7, 1e-6, 1e-5,
# 1e-4, 1e-3, 1e-2 that is at least 3 x the larger gap measured on arm64 macOS and on x86-64 Linux.  Measured (va, the
# largest of the three fields; macOS, Linux): REML 9.7e-5, 5.5e-5; scale-only 8.7e-4, 1.3e-3; scale-2-ML 1.1e-6,
# 1.1e-7; alloc 6.8e-8, 8.7e-8; alpha-fixed 5.9e-9, 6.6e-9; r4 7.8e-7, 9.5e-7; r6-d-eps 1.1e-3, 5.8e-4.
# R against itself (default BLAS of the reference machine against the reference BLAS): REML 2.1e-4, scale-only 2.5e-3.
# The case "norm" (a flat likelihood, se of the second coefficient about 45,000) is not compared: R itself gives 45,096
# with its default BLAS and 44,288 with the reference BLAS.
_LS_TOL = {"REML": 1e-3, "scale-only": 1e-2, "scale-2-ML": 1e-5, "alloc": 1e-6, "alpha-fixed": 1e-7, "r4": 1e-5,
           "r6-d-eps": 1e-2}


@pytest.mark.parametrize("cid", list(_LS_TOL))
def test_rma_uni_hessian_fields_against_R(cid):
    want, f = LS[cid], _fit_ls(cid)
    np.testing.assert_allclose(np.ravel(f.alpha), want["alpha"], rtol=1e-6, atol=0)
    rt = _LS_TOL[cid]
    for nm, got in (("se.alpha", f.se_alpha), ("va", f.va), ("QS", f.QS)):
        w = np.array([np.nan if v is None else v for v in np.ravel(want[nm])], dtype=float)
        g = np.ravel(np.asarray(got, dtype=float), order="F")
        assert (np.isnan(g) == np.isnan(w)).all(), (cid, nm)
        ok = ~np.isnan(w)
        np.testing.assert_allclose(g[ok], w[ok], rtol=rt, atol=0, err_msg="%s/%s" % (cid, nm))


def test_hessianCtrl_changes_the_location_scale_standard_errors():
    """r = 4 against the default r = 8: R's se.alpha differ by 1.7e-5 relative, and so do the Python ones."""
    a, b = _fit_ls("REML"), _fit_ls("r4")
    assert _bits(a.alpha) == _bits(b.alpha)
    assert not np.allclose(a.se_alpha, b.se_alpha, rtol=1e-7, atol=0)
    np.testing.assert_allclose(b.se_alpha, LS["r4"]["se.alpha"], rtol=_LS_TOL["r4"], atol=0)


_HCS = list(REF["hessianCtrl"])
# same rule as _LS_TOL; measured gaps (macOS, Linux): rma_mv hessian and vvc 2.8e-9, 1.1e-9; selmodel se.delta, se and
# se.tau2 3.0e-9, 1.1e-8
_MV_TOL = {"default": 1e-7, "r=4": 1e-7, "r=5,d=0.02,eps=1e-3": 1e-7}
_SEL_TOL = {"default": 1e-7, "r=4": 1e-7, "r=5,d=0.02,eps=1e-3": 1e-7}


@pytest.mark.parametrize("name", _HCS)
def test_rma_mv_hessianCtrl_against_R(name):
    want, hc = REF["mv"][name], REF["hessianCtrl"][name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=_data("bcg"), cvvc=True, control={"hessianCtrl": hc})
    np.testing.assert_allclose(np.ravel(f.sigma2), np.ravel(want["sigma2"]), rtol=1e-6, atol=0)
    np.testing.assert_allclose(np.ravel(f.hessian), np.ravel(want["hessian"]), rtol=_MV_TOL[name], atol=0)
    np.testing.assert_allclose(np.ravel(f.vvc), np.ravel(want["vvc"]), rtol=_MV_TOL[name], atol=0)


@pytest.mark.parametrize("name", _HCS)
def test_selmodel_hessianCtrl_against_R(name):
    want, hc = REF["sel"][name], REF["hessianCtrl"][name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        base = mf.rma_uni("yi", "vi", data=_data("hack"), method="ML")
        f = mf.selmodel(base, type="halfnorm", control={"optimizer": "nlminb", "hessianCtrl": hc})
    np.testing.assert_allclose(np.ravel(f.delta), np.ravel(want["delta"]), rtol=1e-6, atol=0)
    for nm, got in (("se.delta", f.se_delta), ("se", f.se), ("se.tau2", f.se_tau2)):
        np.testing.assert_allclose(np.ravel(got), np.ravel(want[nm]), rtol=_SEL_TOL[name], atol=0,
                                   err_msg="%s/%s" % (name, nm))


def test_selmodel_and_rma_mv_pass_hessianCtrl_on():
    """The whole hessianCtrl list reaches numDeriv (before, rma_mv ignored it and selmodel dropped zero.tol)."""
    seen = []
    orig = ND.hessian

    def spy(func, x, method="Richardson", method_args=None):
        seen.append(dict(method_args))
        return orig(func, x, method=method, method_args=method_args)

    ND.hessian = spy
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mf.rma_mv("yi", "vi", random="~ 1 | trial", data=_data("bcg"), cvvc=True)
            mf.rma_mv("yi", "vi", random="~ 1 | trial", data=_data("bcg"), cvvc=True,
                      control={"hessianCtrl": {"d": 0.02, "zero.tol": 1e-3}})
            base = mf.rma_uni("yi", "vi", data=_data("hack"), method="ML")
            mf.selmodel(base, type="halfnorm", control={"optimizer": "nlminb"})
            mf.selmodel(base, type="halfnorm", control={"optimizer": "nlminb", "hessianCtrl": {"r": 4, "zero.tol": 1e-3}})
    finally:
        ND.hessian = orig
    assert seen == [{"r": 8}, {"d": 0.02, "zero.tol": 1e-3, "r": 8}, {"r": 6}, {"r": 4, "zero.tol": 1e-3}]
