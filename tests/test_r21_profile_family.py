"""profile() and confint() of the profile family: R's own normal quantiles at the places where R calls qnorm().

Lane py-profile-family-13dec (13 December 2026).  Oracle: tests/oracle_r21_profile_family/oracle.json, written by
make_oracle.R in that folder with R 4.6.0 and metafor 5.3.4 (hex values, so the bits are exact).

R sets the default profile grid with qnorm(0.995) (profile.rma.uni.selmodel, profile.rma.ls, the fallback of
profile.rma.uni) and the Wald interval of confint.rma.uni.selmodel(fixed=TRUE) with qnorm(level/2, lower.tail=FALSE).
scipy's norm.ppf / norm.isf differ from R's qnorm in the last bit for these probabilities, and the last grid point
(R's seq() keeps the end point exactly) then differs from R's; the refit there takes another optimiser path.
The tests compare the port's grid ends and interval bounds with the formula evaluated with R's quantile, on the
port's own estimate and standard error, so they do not depend on whether the port's fit itself matches R's bits."""
import json
import os

import numpy as np
import pytest

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
OR = json.load(open(os.path.join(HERE, "oracle_r21_profile_family", "oracle.json")))
Z995 = float.fromhex(OR["qnorm_0995"])
ZUP = {a: float.fromhex(OR["qnorm_upper"][k]) for a, k in ((0.025, "a0025"), (0.05, "a005"), (0.005, "a0005"))}   # qnorm(a, lower.tail=FALSE)


def _bcg():
    d = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
    return d


def _g(obj, *names):
    for n in names:
        if isinstance(obj, dict) and n in obj:
            return obj[n]
        if hasattr(obj, n):
            return getattr(obj, n)
    raise KeyError(names)


@pytest.fixture(scope="module")
def sel_beta():
    d = _bcg()
    res = mf.rma(yi="yi", vi="vi", data=d, method="REML")
    return mf.selmodel(res, type="beta")


def test_r_quantiles_in_oracle():
    # guards the oracle itself: the R values are the ones the port must use
    assert Z995 == float.fromhex("0x1.49b4c64d6915fp+1")
    assert ZUP[0.025] == float.fromhex("0x1.f5c0331eeff83p+0")


def test_profile_selmodel_tau2_grid_uses_r_qnorm(sel_beta):
    pr = mf.profile(sel_beta, tau2=1, steps=6, progbar=False, plot=False)
    grid = np.asarray(_g(pr, "tau2"), dtype=float)
    vc, se = float(sel_beta.tau2), float(sel_beta.se_tau2)
    lb = max(0.0, vc - Z995 * se)
    ub = min(max(0.1, vc + Z995 * se), float(sel_beta.tau2_max))
    assert grid[0] == lb
    assert grid[-1] == ub          # R: seq() keeps the end point; scipy's ppf(0.995) gives a different last bit


def test_profile_selmodel_grid_matches_r_when_fit_matches(sel_beta):
    # where the port's selection-model fit reproduces R's estimate and standard error bit for bit, the whole grid
    # is R's grid
    o = OR["sel_beta"]
    if float(sel_beta.tau2) != float.fromhex(o["tau2"]) or float(sel_beta.se_tau2) != float.fromhex(o["se_tau2"]):
        pytest.skip("the port's selmodel fit differs from R's in the last bits (upstream of profile)")
    pr = mf.profile(sel_beta, tau2=1, steps=6, progbar=False, plot=False)
    grid = np.asarray(_g(pr, "tau2"), dtype=float)
    assert [float(v).hex() for v in grid] == [float(float.fromhex(v)).hex() for v in o["grid"]]


@pytest.mark.parametrize("alpha", [1, 2])
def test_profile_rma_ls_alpha_grid_uses_r_qnorm(alpha):
    d = _bcg()
    d_ablat = np.asarray(d["ablat"], dtype=float)
    res = mf.rma(yi="yi", vi="vi", scale="~ ablatc", data=dict(yi=np.asarray(d["yi"], float), vi=np.asarray(d["vi"], float),
                                                                ablatc=d_ablat - d_ablat.mean()))
    pr = mf.profile(res, alpha=alpha, steps=6, progbar=False, plot=False)
    grid = np.asarray(_g(pr, "alpha"), dtype=float)
    vc = float(np.ravel(res.alpha)[alpha - 1])
    se = float(np.ravel(res.se_alpha)[alpha - 1])
    assert grid[0] == vc - Z995 * se
    assert grid[-1] == vc + Z995 * se


@pytest.mark.parametrize("level", [95, 90, 99])
def test_confint_selmodel_fixed_uses_r_qnorm(sel_beta, level):
    ci = mf.confint(sel_beta, fixed=True, level=level)
    fx = np.asarray(_g(ci, "fixed"), dtype=float).reshape(-1, 3)
    z = ZUP[round((1 - level / 100) / 2, 10)]     # R: qnorm(level/2, lower.tail=FALSE) with level = 1 - level/100
    b = np.ravel(np.asarray(sel_beta.beta, float))
    se = np.ravel(np.asarray(sel_beta.se, float))
    # comparison-lane kind A (closed form): abs(py - R) <= 1e-12 + 1e-10 * abs(R)
    # (planning/w5/py-profile-family-13dec/profmat/TOLERANCE.md line 9); bit-equality holds only where R's qnorm is fused (arm64)
    lo, hi = b - z * se, b + z * se
    assert np.all(np.abs(fx[:, 1] - lo) <= 1e-12 + 1e-10 * np.abs(lo))
    assert np.all(np.abs(fx[:, 2] - hi) <= 1e-12 + 1e-10 * np.abs(hi))
