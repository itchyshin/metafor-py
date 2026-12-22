"""First stage of glmer() by R's route (_glmm_lme4._stage1_bobyqa: lme4 optwrap with adj = FALSE calling
minqa::bobyqa) against R for lane case g_irr.  glmer() uses _stage1_bobyqa on lme4's own arithmetic
(metafor._lme4_exact); these tests record its calls.

g_irr: rma.glmm(x1i, x2i, t1i, t2i, measure = "IRR", model = "UM.FS") on the data RG of lane
py-predict-confint-allclasses.  R (metafor 5.3-4, lme4 2.0-1, minqa 1.2.8): stage-1 theta
0.1591166358689905 after 22 bobyqa evaluations; the Nelder-Mead stage then takes 556 evaluations.
Oracle: tests/r19_bobyqa_oracle.json (g_irr), written by tests/r19_bobyqa_make_oracle.R.

What is exact and what is not:
* the optimiser: fed R's objective values, metafor._bobyqa reproduces R's 24 evaluated points bit for bit
  and stops after the same 22 evaluations (test_stage1_replay_is_bitwise);
* everything after stage 1: started from R's stage-1 theta, the port takes R's 556 Nelder-Mead evaluations
  and gives R's logLik to 1e-12 (test_stage2_from_r_theta_matches_r);
* the live run on the exact path (macOS arm64): the first-stage deviance is lme4's bit for bit, so bobyqa evaluates
  R's points and stops at R's theta, and the second stage takes R's 556 evaluations (the three *_live tests);
* on the earlier path (every other platform, or METAFOR_GLMM_EXACT=0) Deviance0 differs from lme4's by up to 49 ulps,
  the bobyqa path parts from R's at evaluation 17 and ends 5e-8 away: there the three *_live tests stay
  xfail(strict), as before 15 December 2026."""
import json
import os
import platform
import sys

import numpy as np
import pytest

import metafor as mf
from metafor import _glmm_lme4

EXACT = _glmm_lme4._EXACT
DEV0_GAP = ("earlier glmer path (not macOS arm64, or METAFOR_GLMM_EXACT=0): Deviance0 differs from lme4's nAGQ = 0 "
            "deviance by up to 49 ulps; the bobyqa path then parts from R's")
from metafor._bobyqa import minqa_bobyqa

ORACLE = json.load(open(os.path.join(os.path.dirname(__file__), "r19_bobyqa_oracle.json")))["g_irr"]
DATA = dict(x1i=np.array([10, 8, 15, 3, 12, 7, 9, 20.0]), t1i=np.array([100, 120, 150, 90, 110, 130, 95, 200.0]),
            x2i=np.array([5, 9, 6, 7, 4, 10, 8, 12.0]), t2i=np.array([105, 115, 140, 100, 120, 125, 100, 190.0]))


def _kind_b(py, r):
    """Lane tolerance kind B (py-predict-confint-allclasses TOLERANCE.md)."""
    return abs(py - r) <= 1e-8 + 1e-6 * abs(r)


def _fit(patch_bobyqa=None):
    rec = dict(calls=[], stage1=[], nm=[])
    name = "_stage1_bobyqa" if EXACT else "_stage1"          # the exact path calls _stage1_bobyqa itself
    orig_s1, orig_nm, orig_b = getattr(_glmm_lme4, name), _glmm_lme4.nelder_mead, _glmm_lme4.minqa_bobyqa
    s1b = _glmm_lme4._stage1_bobyqa

    def s1(f, theta0, lower, *a, **k):
        def g(th):
            v = f(th)
            rec["calls"].append((np.array(th, float).copy(), float(v)))
            return v
        out = s1b(g, theta0, lower, *a, **k)
        rec["stage1"].append(out)
        return out

    def nm(*a, **k):
        out = orig_nm(*a, **k)
        rec["nm"].append(out)
        return out

    setattr(_glmm_lme4, name, s1)
    _glmm_lme4.nelder_mead = nm
    if patch_bobyqa is not None:
        _glmm_lme4.minqa_bobyqa = patch_bobyqa
    try:
        fit = mf.rma_glmm(x1i=DATA["x1i"], x2i=DATA["x2i"], t1i=DATA["t1i"], t2i=DATA["t2i"], measure="IRR",
                          model="UM.FS")
    finally:
        setattr(_glmm_lme4, name, orig_s1)
        _glmm_lme4.nelder_mead, _glmm_lme4.minqa_bobyqa = orig_nm, orig_b
    return fit, rec


@pytest.fixture(scope="module")
def run():
    return _fit()


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
@pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from lme4's bobyqa (minqa) on arm64 macOS, where the compiled Fortran fuses multiply-adds; without "
    "that the replayed trial point 7 differs from R's in the last bits (x86-64: 0.10785294467703699)"))
def test_stage1_replay_is_bitwise():
    rx, rf = np.array(ORACLE["x"], float), np.array(ORACLE["f"], float)
    k = [0]

    def fn(x):
        i = k[0]
        assert i < len(rf) and x[0] == rx[i], (i, float(x[0]))
        k[0] += 1
        return float(rf[i])

    res = minqa_bobyqa(fn, np.array([float(ORACLE["par0"])]), np.array([0.0]), np.array([np.inf]))
    assert k[0] == len(rf) == ORACLE["feval"] + 2
    assert res["feval"] == ORACLE["feval"] == 22 and res["ierr"] == ORACLE["ierr"]
    assert res["par"][0] == ORACLE["theta"] and res["fval"] == ORACLE["fval"]


def test_stage1_call_pattern(run):
    # One stage-1 optimisation.  Calls of f: minqa's check call, the Fortran calls, minqa's fval call and
    # optwrap's final fn(opt$par).  The first seven points (start, PRELIM, first trust-region steps) are R's.
    _, rec = run
    assert len(rec["stage1"]) == 1
    xs = [c[0][0] for c in rec["calls"]]
    assert xs[:7] == list(ORACLE["x"][:7])
    assert xs[-1] == xs[-2] == rec["stage1"][0][0][0]


def test_stage2_from_r_theta_matches_r():
    def at_r_theta(f, par, lower, upper, **k):
        f(par)
        x = np.array([ORACLE["theta"]])
        return dict(par=x, fval=f(x), feval=ORACLE["feval"], ierr=0, msg="")

    fit, rec = _fit(at_r_theta)
    assert rec["nm"][0]["feval"] == ORACLE["nm_feval"] == 556
    assert float(mf.logLik(fit)) == pytest.approx(ORACLE["logLik"], rel=1e-12)
    assert float(np.ravel(fit.beta)[0]) == pytest.approx(ORACLE["beta"], rel=1e-10)
    assert float(fit.tau2) == pytest.approx(ORACLE["tau2"], rel=1e-10)


@pytest.mark.xfail(not EXACT, strict=True, reason=DEV0_GAP)
def test_stage1_theta_and_count_match_r_live(run):
    _, rec = run
    theta = np.asarray(rec["stage1"][0][0], float)
    assert len(rec["calls"]) == ORACLE["feval"] + 3
    assert abs(theta[0] - ORACLE["theta"]) <= 1e-12


@pytest.mark.xfail(not EXACT, strict=True, reason=DEV0_GAP)
def test_stage1_evaluations_match_r_live(run):
    _, rec = run
    rx = np.array(ORACLE["x"], float)
    pyx = np.array([c[0][0] for c in rec["calls"]])
    assert len(pyx) >= len(rx)
    np.testing.assert_allclose(pyx[:len(rx)], rx, rtol=0, atol=1e-12)


# The 540 evaluations were measured on arm64 macOS with METAFOR_GLMM_EXACT=0.  On x86-64 Linux (Totoro, 21 Dec 2026) the earlier path
# parts from R's bobyqa points at evaluation 13 (theta 6.08e-8 away) and stage 2 still takes R's 556 evaluations: logLik 5.7e-7, beta
# 3.9e-9 and tau2 1.93e-8 from R (kind B limit for tau2 3.53e-8), so the test passes there; strict only where the failure was measured.
@pytest.mark.xfail(not EXACT, strict=_ARM64_MAC, reason=DEV0_GAP + "; stage 2 then stops at another point (540 evaluations, arm64 macOS)")
def test_fit_matches_r_kind_b_live(run):
    fit, rec = run
    assert rec["nm"][0]["feval"] == ORACLE["nm_feval"]
    assert _kind_b(float(mf.logLik(fit)), ORACLE["logLik"])
    assert _kind_b(float(np.ravel(fit.beta)[0]), ORACLE["beta"])
    assert _kind_b(float(fit.tau2), ORACLE["tau2"])
