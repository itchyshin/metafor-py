# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_uni in R's arithmetic by default on macOS arm64 (E1 integration, user ruling of 17 Dec 2026).

Every rma_uni fit (not only rma.ls) runs in R's call order (_rlinalg: LINPACK .invcalc, BLAS call order) where the one R-order switch of rma_mv is on:
macOS arm64 with Accelerate by default; METAFOR_MV_RLINALG=0 opts out, =1 opts in elsewhere.  Non-Mac and opt-out: byte-identical to the plain function.
The scoped _R_ORDER of the influence functions (_r_linalg_scope) is kept.
"""
import contextlib
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo

ru = sys.modules["metafor.rma_uni"]
YI = np.array([-0.889, -1.585, -1.348, -1.441, -0.218, -0.786, -1.621, 0.012, -0.469, -1.372, -0.339, 0.446, -0.017])
VI = np.array([0.326, 0.195, 0.415, 0.020, 0.051, 0.007, 0.223, 0.004, 0.056, 0.073, 0.012, 0.533, 0.071])
AB = np.array([44, 55, 42, 52, 13, 44, 19, 13, 27, 42, 18, 33, 33.0])
MAC = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="the R-order path is the default on macOS arm64 with Accelerate only")


@contextlib.contextmanager
def _count_invcalc():
    calls = []
    orig = ru._rl.invcalc
    ru._rl.invcalc = lambda *a, **k: (calls.append(1), orig(*a, **k))[1]
    try:
        yield calls
    finally:
        ru._rl.invcalc = orig


def _fit(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_uni(YI, VI, **kw)


@MAC
@pytest.mark.parametrize("kw", [dict(method="REML"), dict(method="ML", mods=AB), dict(method="DL"), dict(method="FE", mods=AB), dict(method="PM")])
def test_default_fit_uses_r_order_call_sequence(kw):
    with _count_invcalc() as c:
        _fit(**kw)
    assert len(c) > 0


@MAC
def test_scope_restored_after_fit_and_influence_scope_kept():
    _fit(method="REML")
    assert ru._R_ORDER[0] is False and ru._LS_R[0] is False
    with ru._r_linalg_scope():
        assert ru._R_ORDER[0] is True
        _fit(method="REML")
        assert ru._R_ORDER[0] is True
    assert ru._R_ORDER[0] is False


@pytest.mark.parametrize("kw", [dict(method="REML"), dict(method="ML", mods=AB), dict(method="DL"), dict(method="FE", mods=AB),
                                dict(method="REML", scale=AB), dict(method="REML", scale=AB, control=dict(optimizer="optim"))])
def test_switch_off_is_byte_identical_to_the_plain_function(kw):
    """opt-out / non-Mac: the wrapper calls the plain function with no R-order scope (no call of the R-order routines, same bits)."""
    with mvo.r_order_linalg(False), _count_invcalc() as c:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            a = mf.rma_uni(YI, VI, **kw)
            b = ru._rma_uni_plain(YI, VI, **kw)
    assert len(c) == 0
    for nm in ("beta", "se", "tau2", "QE", "ci_lb", "ci_ub", "vb"):
        assert np.array_equal(np.asarray(getattr(a, nm)), np.asarray(getattr(b, nm)), equal_nan=True), nm


def test_opt_out_is_the_rma_mv_switch(monkeypatch):
    monkeypatch.setattr(mvo, "_R_LINALG", False)
    with _count_invcalc() as c:
        _fit(method="REML")
    assert len(c) == 0
    monkeypatch.setattr(mvo, "_R_LINALG", True)
    with _count_invcalc() as c:
        _fit(method="REML")
    assert len(c) > 0   # opt-in elsewhere: the same call order


@MAC
def test_rma_ls_nlminb_keeps_the_full_scope_and_other_optimisers_use_r_order_only():
    seen = []
    orig = ru._ls_r_scope

    @contextlib.contextmanager
    def spy():
        seen.append(1)
        with orig():
            yield
    ru._ls_r_scope = spy
    try:
        _fit(method="REML", scale=AB)
        n_nlminb = len(seen)
        _fit(method="REML", scale=AB, control=dict(optimizer="optim"))
        n_optim = len(seen) - n_nlminb
    finally:
        ru._ls_r_scope = orig
    assert n_nlminb >= 1 and n_optim == 0


@MAC
def test_rma_ls_randhet_stays_on_the_earlier_arithmetic_as_in_the_rmals_ref():
    """rma.ls with randhet (the case ls-randhet of tests/port/test_rma_uni.py: bcg, scale = ~ablat; its integrated likelihood is noisy and the
    fit matches R only on the earlier arithmetic) gives the same bits with the switch on as with it off, and no R-order routine runs,
    not even in the nested start fit."""
    import os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "port"))
    import oracle_common as C
    O = C.load("rma")
    case = [c for c in O["cases"] if c["id"] == "ls-randhet"][0]
    dd, kw = C.build_args(case["spec"], O["meta"]["data"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with _count_invcalc() as c:
            on = mf.rma_uni(data=dd, **kw)
        with mvo.r_order_linalg(False):
            off = mf.rma_uni(data=dd, **kw)
    assert len(c) == 0
    for q in ("beta", "alpha", "omega2", "tau2"):
        assert [float(v).hex() for v in np.ravel(getattr(on, q))] == [float(v).hex() for v in np.ravel(getattr(off, q))], q
