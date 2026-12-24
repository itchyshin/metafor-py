# SPDX-License-Identifier: GPL-2.0-or-later
"""numDeriv::hessian() as rma.glmm(model="CM.EL", measure="OR") of metafor 5.3-4 uses it, against live-R references.

Reference: oracle_r20/numderiv_oracle.json, made by oracle_r20/numderiv_make_oracle.R (R 4.6.0, metafor 5.3-4,
numDeriv 2016.8-1.1 by Paul Gilbert and Ravi Varadhan, pracma 2.4.6, BiasedUrn 2.0.12).

1. Replay: R recorded every point and function value numDeriv::hessian() used for h.FE and h.ML of the dat.bcg
   CM.EL fits (method.args = list(r = 16)).  metafor._numderiv asks for the same points in the same order and, fed
   with R's values, returns R's Hessian bit for bit.  So the Hessian algorithm is not a source of difference there.
2. The ML Hessian of glmm_cm goes through metafor._numderiv.hessian_by_pack with R's hesspack and hessianCtrl
   (before 13 December 2026 glmm_cm had its own copy, which ignored hesspack = "pracma" and hessianCtrl zero.tol / v).
3. Fits: with hesspack = "pracma" and with hessianCtrl r = 8 the standard errors follow R closely.  With R's default
   r = 16 they do not (relative gaps 1.4e-5 in se, 1.4e-4 in se.tau2): at r = 16 the finest step is 2^-15 of the first
   and Richardson extrapolation amplifies the 1e-13 to 1e-11 relative difference between R's BiasedUrn density and the
   exact density used here; that case is not asserted.
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _numderiv as ND
from metafor import glmm_cm
from metafor.datasets import load_dataset

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_r20", "numderiv_oracle.json")) as _fh:
    ORACLE = json.load(_fh)


def _fh(v):
    return np.array([float.fromhex(z) for z in (v if isinstance(v, list) else [v])])


def _args(a):
    return dict(a) if isinstance(a, dict) else {}


def _fit(control):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_glmm(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"), measure="OR",
                           model="CM.EL", method="ML", control=control)


# ---- 1. replay of R's traces -----------------------------------------------------------------------------------------
@pytest.mark.parametrize("which", ["FE", "ML"])
def test_replay_of_R_trace_gives_R_hessian_bit_for_bit(which):
    t = ORACLE["traces"][which]
    pts = [_fh(p) for p in t["points"]]
    it = iter(pts)

    def replay(par):
        rec = next(it)
        assert [float(v).hex() for v in np.ravel(par)] == [float(v).hex() for v in rec[:-1]]
        return rec[-1]

    H = ND.hessian(replay, _fh(t["x"]), method_args=_args(t["method.args"]))
    want = _fh(t["hessian"]).reshape(t["dim"], order="F")
    assert next(it, None) is None                                   # same number of calls as in R
    assert [v.hex() for v in H.ravel()] == [v.hex() for v in want.ravel()]


# ---- 2. the caller ---------------------------------------------------------------------------------------------------
# 16 December 2026 (owner ruling, planning/w5/cmel-sheet-16dec/SHEET.md, option B): with NO hessianCtrl and NO hesspack the Hessian is no
# longer R's noisy default (r = 16) but r = 4 on an accurate objective (test_cmel_accurate_hessian.py); a Hessian the user asks for is
# still computed as R computes it (r = 16 where hessianCtrl gives none).
@pytest.mark.parametrize("control, pack, key, val, want_r", [
    ({}, "numDeriv", "r", 4, 4),
    ({"hessianCtrl": {"r": 8, "zero.tol": 1e-3}}, "numDeriv", "zero.tol", 1e-3, 16),
    ({"hesspack": "pracma"}, "pracma", "h", np.finfo(float).eps ** 0.25, 16),
    ({"hesspack": "pracma", "hessianCtrl": {"h": 1e-3}}, "pracma", "h", 1e-3, 16),
])
def test_cmel_ml_hessian_uses_numderiv_module_with_R_settings(monkeypatch, control, pack, key, val, want_r):
    calls = []
    real = ND.hessian_by_pack

    def spy(func, x, hesspack="numDeriv", ctrl=None, r=8, allow_calculus=False):
        calls.append((hesspack, dict(ctrl or {}), r))
        return real(func, x, hesspack, ctrl, r=r, allow_calculus=allow_calculus)

    monkeypatch.setattr(ND, "hessian_by_pack", spy)
    _fit(control)
    assert len(calls) == 1
    hesspack, ctrl, r = calls[0]
    assert hesspack == pack
    assert r == want_r                                              # R: hessianCtrl$r <- 16 unless given (default Hessian: r = 4, 16 Dec 2026)
    assert ctrl[key] == val


def test_glmm_cm_has_no_private_hessian_copy():
    assert not hasattr(glmm_cm, "numderiv_hessian")


# ---- 3. fits against R -----------------------------------------------------------------------------------------------
# measured relative gaps after the change (macOS arm64, 13 December 2026): pracma (h = eps^0.25) se 1.4e-8, se.tau2
# 1.8e-9; pracma h = 1e-3 se 1.4e-10, se.tau2 2.8e-9; r = 8 se 2.2e-10, se.tau2 1.8e-9.  Before the change pracma gave
# the r = 16 numDeriv value (gaps 2.0e-5 in se and 1.4e-4 in se.tau2).  Tolerance: about 7x the largest measured gap.
@pytest.mark.parametrize("name", ["pracma", "pracma_h", "r8"])
def test_cmel_ml_standard_errors_against_R(name):
    o = ORACLE["fits"][name]
    r = _fit(_args(o["control"]))
    np.testing.assert_allclose(np.ravel(r.se), _fh(o["se"]), rtol=1e-7)
    np.testing.assert_allclose(float(np.ravel([r.se_tau2])[0]), _fh(o["se.tau2"])[0], rtol=2e-8)
