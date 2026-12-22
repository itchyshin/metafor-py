# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv: the first run of the fallback after nlminb code 7 or 8 is refused when it is materially worse than the point
nlminb had reached.

Until 22 December 2026 a first BFGS + Newton run (from the starting values) that passed the gradient test was returned
whatever its objective.  With several local optima it can stop far above the nlminb end point: on macOS arm64 fit
SPLIN-43 below returned REML log-likelihood -5.9521 where nlminb had reached -4.7984.  R 5.3-4 stops with "Optimizer
(nlminb) did not achieve convergence (convergence = 1)." on all six fits below (same doubles, passed as hexadecimal
text; 22 December 2026).  Now the first run is refused when its objective is more than _mv_optim._FALLBACK_WORSE (1e-4)
above the objective at the nlminb end point; the second run (from the nlminb end point) and then R's error follow.

Which fits hit code 7 or 8 depends on the last bits of the objective, so the rules of _check_first hold on every
machine, and the figures in CASES are asserted only where the fit takes the same path as on macOS arm64.

Run:  python3 -m pytest tests/port/test_rma_mv_nlminb_fallback_first_run.py"""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim

from test_rma_mv_nlminb_fallback_best_seen import ERR, _watched

BOUND = 1e-4

# macOS arm64, head before the change: objective of the first run minus objective at the nlminb end point
CASES = {("SPLIN", 43): 1.154, ("HCS", 81): 0.6086, ("SPLIN", 75): 0.3088,
         ("SPLIN", 133): 0.03843, ("SPLIN", 158): 0.01370, ("SPLIN", 178): 0.001718}


def _scan_fit(struct, seed):
    """Fit `struct`-`seed` of the scan of 22 December 2026 (960 random fits; 30 or 42 estimates)."""
    rng = np.random.default_rng(1000 + seed)
    k = 30 if seed % 3 else 42
    vi = 0.02 + 0.1 * rng.random(k)
    yi = 0.5 + np.sqrt(vi + 0.002 * (seed % 4)) * rng.standard_normal(k)
    d = dict(yi=yi, vi=vi, px=10 * rng.random(k), py=10 * rng.random(k), grp=np.ones(k, int),
             st=np.repeat(np.arange(1, k // 6 + 1), 6)[:k], tm=np.tile(np.arange(1, 7), k // 6)[:k])
    rnd = "~ px + py | grp" if struct.startswith("SP") else "~ tm | st"
    return lambda: mf.rma_mv("yi", "vi", random=rnd, struct=struct, data=d)


def _check_first(res, err, f_end, runs):
    if not runs:                                             # nlminb converged on this machine: nothing to check
        return
    if err is not None:
        assert err.startswith(ERR)
    f1, g1 = runs[0]
    refused = g1 < 1e-5 and f1 > f_end + BOUND
    if len(runs) == 1:
        # the first run alone decides: a fit when it passes the gradient test and is not materially worse
        assert (res is not None) == (g1 < 1e-5 and not refused), (f_end, runs, err)
    if res is not None:
        # whatever run it comes from, a returned fit is not materially worse than the nlminb end point
        assert -float(mf.logLik(res)) <= f_end + BOUND, (f_end, runs)


@pytest.mark.parametrize("struct,seed", sorted(CASES))
def test_named_fits_do_not_return_a_first_run_worse_than_the_nlminb_end(struct, seed, monkeypatch):
    res, err, f_end, runs = _watched(_scan_fit(struct, seed), monkeypatch)
    _check_first(res, err, f_end, runs)
    gap = CASES[(struct, seed)]
    if runs and runs[0][1] < 1e-5 and abs((runs[0][0] - f_end) - gap) < 1e-3 * gap:      # the path of macOS arm64
        # before the change: a fit at the first run's point, `gap` below the log-likelihood nlminb had reached
        assert res is None or (len(runs) == 2 and -float(mf.logLik(res)) <= f_end + BOUND)
        if res is None:
            assert err == ERR + " (convergence = 1)."        # R's message for these fits


def _forced_code_8(monkeypatch):
    """An ordinary interior optimum; nlminb converges, and the return code is replaced by 8 (false convergence)."""
    real = _mv_optim.nlminb

    def fake(start, objective, control=None, fun="rma", check=True):
        res = dict(real(start, objective, control=control, fun=fun, check=False))
        res.update(convergence=1, iv1=8)
        return res

    monkeypatch.setattr(_mv_optim, "nlminb", fake)
    rng = np.random.default_rng(1)
    vi = 0.05 + 0.1 * rng.random(16)
    yi = 0.3 + np.sqrt(vi + 0.2) * rng.standard_normal(16)
    return dict(yi=yi, vi=vi, trial=np.arange(1, 17))


def test_first_run_within_the_bound_is_returned(monkeypatch):
    dat = _forced_code_8(monkeypatch)
    with pytest.warns(UserWarning, match="retried with the BFGS \\+ Newton optimizer from the starting values"):
        res = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
    assert res.optimizer == "BFGS+Newton (fallback, after nlminb code 8)"


def test_refused_first_run_goes_on_to_the_second_run(monkeypatch):
    dat = _forced_code_8(monkeypatch)
    monkeypatch.setattr(_mv_optim, "_FALLBACK_WORSE", -1.0)   # every first run counts as materially worse
    calls = []
    real = _mv_optim.minimize_newton
    monkeypatch.setattr(_mv_optim, "minimize_newton", lambda f, x0, j: calls.append(1) or real(f, x0, j))
    with pytest.warns(UserWarning, match="retried with the BFGS \\+ Newton optimizer from the final nlminb iterate"):
        res = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
    assert len(calls) == 2
    monkeypatch.undo()
    ref = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
    np.testing.assert_allclose(res.sigma2, ref.sigma2, rtol=1e-6)


def test_refused_first_run_and_failed_second_run_is_the_error_of_r(monkeypatch):
    dat = _forced_code_8(monkeypatch)
    monkeypatch.setattr(_mv_optim, "_FALLBACK_WORSE", -1.0)
    calls = []
    real = _mv_optim.minimize_newton

    def newton(f, x0, j):
        calls.append(1)
        if len(calls) == 2:                                   # the second run ends above the best point seen
            return np.asarray(x0, dtype=float) + 0.5, f(np.asarray(x0, dtype=float) + 0.5)
        return real(f, x0, j)

    monkeypatch.setattr(_mv_optim, "minimize_newton", newton)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(ValueError, match=r"Optimizer \(nlminb\) did not achieve convergence \(convergence = 1\)\."):
            mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
    assert len(calls) == 2
