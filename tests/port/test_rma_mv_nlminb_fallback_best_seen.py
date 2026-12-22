# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv: the second run of the fallback after nlminb code 7 or 8 is not returned when it is worse than a point
already seen.  (The first run is held to a looser bound, 1e-4 above the nlminb end point, since 22 December 2026:
test_rma_mv_nlminb_fallback_first_run.py and COMPATIBILITY.md.  The fallback as a whole can therefore return a point
up to 1e-4 worse than the nlminb end point.)

The fallback runs BFGS + Newton from the starting values and, when that end point fails the gradient test, a second
time from the final nlminb iterate.  The second run can stop at a stationary point whose objective is higher than the
end point of the first run.  Until 21 December 2026 that point was returned as a converged fit: oracle case sp-SPLIN
(R stops with "Optimizer (nlminb) did not achieve convergence") gave REML log-likelihood 0.448490699 although
0.449518740 had been reached by the first run.  Now the second run is accepted only when it passes the gradient test
and is at least as good as the first run and the nlminb end point; otherwise R's error is raised, as it was before the
second run was added.

Each fit below is watched: the objective at the nlminb end point and at the end of each fallback run.  Which fits hit
code 7 or 8 depends on the last bits of the objective, so the assertions are rules that hold on every machine; on
macOS arm64, sp-SPLIN and seed 37 broke the first rule before the change.

Run:  python3 -m pytest tests/port/test_rma_mv_nlminb_fallback_best_seen.py"""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim

import test_rma_mv_fit as T

ERR = "Optimizer (nlminb) did not achieve convergence"


def _watched(fit, monkeypatch):
    """Run fit(); return (result or None, error text or None, objective at the nlminb end point, [(f, gmax) per run])."""
    runs, ends = [], []
    real_newton, real_nlminb = _mv_optim.minimize_newton, _mv_optim.nlminb

    def newton(fun, x0, jac):
        x, f = real_newton(fun, x0, jac)
        with np.errstate(all="ignore"):
            ok = bool(np.isfinite(f)) and f < 1e299
            runs.append((float(f) if ok else np.inf, float(np.max(np.abs(jac(x)))) if ok else np.inf))
        return x, f

    def nlminb(*a, **k):
        r = real_nlminb(*a, **k)
        ends.append(float(r["objective"]))
        return r

    monkeypatch.setattr(_mv_optim, "minimize_newton", newton)
    monkeypatch.setattr(_mv_optim, "nlminb", nlminb)
    res = err = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            res = fit()
        except ValueError as e:
            err = str(e)
    monkeypatch.undo()
    return res, err, (ends[0] if ends else np.inf), runs


def _check(res, err, f_end, runs):
    if not runs:
        return
    if err is not None:
        assert err.startswith(ERR)
    best = min([f_end] + [f for f, _g in runs])
    if len(runs) == 2:
        (f1, _g1), (f2, g2) = runs
        good = g2 < 1e-5 and f2 <= min(f1, f_end) + 1e-11 * max(1.0, abs(min(f1, f_end)))
        if res is not None:
            # rule 1: a fit that comes from the second run is not worse than anything seen before it
            assert f2 <= best + 1e-11 * max(1.0, abs(best)), (f_end, runs)
            assert g2 < 1e-5
        # rule 2: a second run that passes the gradient test and is the best point seen is still returned
        assert (res is not None) == good, (f_end, runs, err)
    else:
        assert (res is not None) == (runs[0][1] < 1e-5)       # the first run alone: unchanged


def test_sp_splin_oracle_case_is_not_a_fit_at_a_worse_point(monkeypatch):
    spec = T.CASES["sp-SPLIN"]["spec"]
    res, err, f_end, runs = _watched(lambda: T.fit_spec(spec), monkeypatch)
    _check(res, err, f_end, runs)
    if len(runs) == 2 and runs[1][0] > runs[0][0] + 1e-6:      # macOS arm64: -0.448490699 after -0.449518740
        assert res is None and err == T.CASES["sp-SPLIN"]["error"]


def _random_fit(struct, seed):
    """Fit number `seed` of the scan of 21 December 2026 (240 random fits, 30 estimates each)."""
    rng = np.random.default_rng(1000 + seed)
    k = 30
    vi = 0.02 + 0.1 * rng.random(k)
    yi = 0.5 + np.sqrt(vi + 0.002 * (seed % 4)) * rng.standard_normal(k)
    d = dict(yi=yi, vi=vi, px=10 * rng.random(k), py=10 * rng.random(k), grp=np.ones(k, int))
    return lambda: mf.rma_mv("yi", "vi", random="~ px + py | grp", struct=struct, data=d)


# on macOS arm64: 37 second run worse than the first (was returned), 7 and 39 second run better (still returned),
# 5 and 34 no run passes the gradient test, 31 the first run passes
@pytest.mark.parametrize("seed", [5, 7, 31, 34, 37, 39])
def test_random_splin_fits_keep_the_best_point_seen(seed, monkeypatch):
    _check(*_watched(_random_fit("SPLIN", seed), monkeypatch))
