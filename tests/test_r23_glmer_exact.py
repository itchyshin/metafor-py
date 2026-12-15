"""glmer() on lme4's own arithmetic (metafor._lme4_exact) against R's evaluation-by-evaluation trace.

Five rma_glmm() fits that call glmer() (UM.FS: IRR g_irr, OR bcg, OR bcg with zero cells, PLO bcg with a
moderator; UM.RS: OR bcg with a moderator, three glmer() calls).  Oracle: tests/r23_glmer_exact_oracle.json,
extracted from the trace of planning/w5/prerun-15dec/lane-a/a1_trace.R (R 4.6.0, metafor 5.3-4, lme4 2.0-1,
minqa 1.2.8, arm64 macOS with vecLib): every stage-1 (bobyqa) point and value, the number and a SHA-256 digest of
all stage-2 (Nelder-Mead) points and values, the end points, and the coefficients, standard errors, tau^2 and
logLik of the fit.

Bit-equality depends on the platform's floating point (arm64 macOS: fused multiply-add in R's and lme4's
compiled code, Apple's libm).  The whole file runs only where the exact path is on and the platform is macOS arm64;
elsewhere (and with METAFOR_GLMM_EXACT=0) it is skipped."""
import hashlib
import json
import os
import platform
import struct
import sys

import numpy as np
import pytest

import metafor as mf
from metafor import _glmm_lme4, _lme4_exact

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "r23_glmer_exact_oracle.json")))
BITWISE = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
pytestmark = pytest.mark.skipif(not (_glmm_lme4._EXACT and BITWISE),
                                reason="lme4's exact arithmetic is the default glmer path on macOS arm64 only (the "
                                       "platform it reproduces; METAFOR_GLMM_EXACT); elsewhere the earlier path runs")

BCG = dict(ai=[4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27],
           bi=[119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886],
           ci=[11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29],
           di=[128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825],
           ablat=[44, 55, 42, 52, 13, 44, 19, 13, 27, 42, 18, 33, 33])
BZ = {k: list(v) for k, v in BCG.items()}
BZ["ai"][1] = 0
BZ["ci"][5] = 0
RG = dict(x1i=[10, 8, 15, 3, 12, 7, 9, 20.0], t1i=[100, 120, 150, 90, 110, 130, 95, 200.0],
          x2i=[5, 9, 6, 7, 4, 10, 8, 12.0], t2i=[105, 115, 140, 100, 120, 125, 100, 190.0])


def _call(case):
    A = lambda v: np.array(v, float)
    if case == "g_irr":
        return mf.rma_glmm(measure="IRR", model="UM.FS", method="ML", **{k: A(v) for k, v in RG.items()})
    d = BZ if case == "glZ" else BCG
    if case in ("bcg_umfs", "glZ"):
        return mf.rma_glmm(ai=A(d["ai"]), bi=A(d["bi"]), ci=A(d["ci"]), di=A(d["di"]), measure="OR", model="UM.FS",
                           method="ML")
    if case == "bcg_umrs_mod":
        return mf.rma_glmm(ai=A(d["ai"]), bi=A(d["bi"]), ci=A(d["ci"]), di=A(d["di"]), mods=A(d["ablat"]) - 33,
                           measure="OR", model="UM.RS", method="ML")
    if case == "plo_umfs_mod":
        return mf.rma_glmm(xi=A(d["ai"]), mi=A(d["bi"]), mods=A(d["ablat"]) - 33, measure="PLO", model="UM.FS",
                           method="ML")
    raise KeyError(case)


def _digest(seq):
    m = hashlib.sha256()
    for x, f in seq:
        for v in x:
            m.update(struct.pack("<d", float(v)))
        m.update(struct.pack("<d", float(f)))
    return m.hexdigest()


def _hx(v):
    return float.fromhex(v)


@pytest.fixture(scope="module")
def runs():
    """Every evaluation of the two deviance functions, per glmer() call (one Lme4Glmm model per call)."""
    out = {}
    o0, on = _lme4_exact.Lme4Glmm.dev0, _lme4_exact.Lme4Glmm.devn

    def dev0(self, theta, *a, **k):
        v = o0(self, theta, *a, **k)
        if not hasattr(self, "_rec"):
            self._rec = dict(s1=[], s2=[])
            out[_cur[0]].append(self._rec)
        self._rec["s1"].append((np.array(theta, float).copy(), float(v)))
        return v

    def devn(self, pars, *a, **k):
        v = on(self, pars, *a, **k)
        self._rec["s2"].append((np.array(pars, float).copy(), float(v)))
        return v
    _cur = [None]
    _lme4_exact.Lme4Glmm.dev0, _lme4_exact.Lme4Glmm.devn = dev0, devn
    try:
        for case in ("g_irr", "bcg_umfs", "bcg_umrs_mod", "plo_umfs_mod", "glZ"):
            _cur[0] = case
            out[case] = []
            out[case + ":fit"] = _call(case)
    finally:
        _lme4_exact.Lme4Glmm.dev0, _lme4_exact.Lme4Glmm.devn = o0, on
    return out


CASES = ("g_irr", "bcg_umfs", "bcg_umrs_mod", "plo_umfs_mod", "glZ")


@pytest.mark.parametrize("case", CASES)
def test_fit_matches_r_kind_b(runs, case):
    fit, o = runs[case + ":fit"], ORACLE[case]
    np.testing.assert_allclose(np.ravel(fit.beta), [_hx(v) for v in o["beta"]], rtol=1e-6, atol=1e-8)
    np.testing.assert_allclose(np.ravel(fit.se), [_hx(v) for v in o["se"]], rtol=1e-6, atol=1e-8)
    assert abs(float(np.ravel(fit.tau2)[0]) - _hx(o["tau2"])) <= 1e-8 + 1e-6 * abs(_hx(o["tau2"]))
    assert abs(float(mf.logLik(fit)) - _hx(o["logLik"])) <= 1e-8 + 1e-6 * abs(_hx(o["logLik"]))


@pytest.mark.skipif(not BITWISE, reason="bit-equality with R holds on arm64 macOS only")
@pytest.mark.parametrize("case", CASES)
def test_evaluations_are_rs_bitwise(runs, case):
    rec, o = runs[case], ORACLE[case]
    assert len(rec) == len(o["glmer"])
    for g, r in zip(o["glmer"], rec):
        n1 = len(g["stage1_f"])
        assert len(r["s1"]) == n1 + 1                 # R's trace records the calls through bobyqa; optwrap adds fn(par)
        for (x, f), rx, rf in zip(r["s1"], g["stage1_x"], g["stage1_f"]):
            assert list(x) == [_hx(v) for v in rx] and f == _hx(rf)
        s2 = r["s2"][:g["stage2_n"]]
        assert [f for _, f in s2[:20]] == [_hx(v) for v in g["stage2_head_f"]]
        assert _digest(s2) == g["stage2_digest"]


@pytest.mark.skipif(not BITWISE, reason="bit-equality with R holds on arm64 macOS only")
@pytest.mark.parametrize("case", CASES)
def test_estimates_are_rs_bitwise(runs, case):
    fit, o = runs[case + ":fit"], ORACLE[case]
    assert list(np.ravel(fit.beta)) == [_hx(v) for v in o["beta"]]
    assert list(np.ravel(fit.se)) == [_hx(v) for v in o["se"]]
    assert float(np.ravel(fit.tau2)[0]) == _hx(o["tau2"])
