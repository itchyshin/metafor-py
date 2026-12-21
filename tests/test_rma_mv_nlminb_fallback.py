# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv: when nlminb returns singular (7) or false (8) convergence, R stops with an error; this package reruns the fit
with the BFGS + Newton optimizer and must say so with a warning (deliberate difference from R, see COMPATIBILITY.md).

A variance component at zero is the usual cause.  Which data sets hit code 7 depends on the last bits of the objective,
so the first test scans 60 seeds (on arm64 macOS seeds 4, 39 and 60 of this data generator do) and requires at least one
warning, and that every warning has the documented text and a fit that used the fallback.  The other two tests force
the return code, so they do not depend on the machine."""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim

TEXT = "nlminb returned convergence code"


def degenerate_fit(seed, k=20, ng=5):
    rng = np.random.default_rng(seed)
    vi = 0.05 + 0.1 * rng.random(k)
    yi = 0.3 + np.sqrt(vi) * rng.standard_normal(k)   # no heterogeneity: both variance components go to zero
    dat = dict(yi=yi, vi=vi, cl=np.repeat(["c%d" % i for i in range(1, ng + 1)], k // ng),
               id=["i%d" % i for i in range(1, k + 1)])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = mf.rma_mv("yi", "vi", random="~ 1 | cl/id", data=dat)
    return res, [str(x.message) for x in w if TEXT in str(x.message)]


def test_nlminb_code_7_or_8_falls_back_with_a_warning():
    hits = 0
    for seed in range(1, 61):
        res, msgs = degenerate_fit(seed)       # the old code raised "Optimizer (nlminb) did not achieve convergence"
        if not msgs:
            assert "after nlminb code" not in res.optimizer
            continue
        hits += 1
        assert len(msgs) == 1
        assert "R may stop with an error in this situation" in msgs[0]
        assert "retried with the BFGS + Newton optimizer" in msgs[0]
        assert "after nlminb code" in res.optimizer
        assert res.opt_res["nlminb_code"] in (7, 8)
        assert np.all(np.asarray(res.sigma2) < 1e-6)   # the degenerate fit: variance components at zero
    assert hits >= 1


def _forced(code, monkeypatch):
    real = _mv_optim.nlminb

    def fake(start, objective, control=None, fun="rma", check=True):
        res = dict(real(start, objective, control=control, fun=fun, check=False))
        res.update(convergence=1, iv1=code)
        return res

    monkeypatch.setattr(_mv_optim, "nlminb", fake)
    rng = np.random.default_rng(1)
    vi = 0.05 + 0.1 * rng.random(16)
    yi = 0.3 + np.sqrt(vi + 0.2) * rng.standard_normal(16)   # heterogeneity: an ordinary interior optimum
    return dict(yi=yi, vi=vi, trial=np.arange(1, 17))


@pytest.mark.parametrize("code", [7, 8])
def test_forced_code_gives_the_fit_of_the_fallback_optimizer(code, monkeypatch):
    dat = _forced(code, monkeypatch)
    with pytest.warns(UserWarning, match="nlminb returned convergence code %d" % code):
        res = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)
    assert res.optimizer == "BFGS+Newton (fallback, after nlminb code %d)" % code
    monkeypatch.undo()
    ref = mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)      # nlminb converges on these data
    assert ref.optimizer == "nlminb"
    np.testing.assert_allclose(res.sigma2, ref.sigma2, rtol=1e-6)
    np.testing.assert_allclose(res.beta, ref.beta, rtol=1e-6)


@pytest.mark.parametrize("code", [9, 10])
def test_other_nlminb_failures_are_an_error_as_in_r(code, monkeypatch):
    dat = _forced(code, monkeypatch)
    with pytest.raises(ValueError, match=r"Optimizer \(nlminb\) did not achieve convergence"):
        mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)


@pytest.mark.parametrize("endpoint", ["feasible", "overflow", "nonfinite", "strict"])
def test_fallback_checks_the_unpenalized_objective(endpoint, monkeypatch):
    dat = _forced(7, monkeypatch)
    forced = _mv_optim.nlminb
    real_fallback = _mv_optim.minimize_newton
    starts = []

    def nlminb(*args, **kwargs):
        result = forced(*args, **kwargs)
        if endpoint == "overflow":
            result["par"][0] = 710.0
        elif endpoint == "nonfinite":
            result["par"][0] = np.nan
        return result

    def fallback(fun, x0, jac):
        starts.append(x0.copy())
        if len(starts) == 1:
            # The transformed variance overflows and its analytic gradient is zero.
            x = np.full_like(x0, 710.0)
            with np.errstate(all="ignore"):
                return x, fun(x)
        return real_fallback(fun, x0, jac)

    monkeypatch.setattr(_mv_optim, "nlminb", nlminb)
    monkeypatch.setattr(_mv_optim, "minimize_newton", fallback)

    def fit():
        return mf.rma_mv("yi", "vi", random="~ 1 | trial", data=dat)

    if endpoint == "feasible":
        with pytest.warns(UserWarning, match="from the final nlminb iterate"):
            res = fit()
        assert res.opt_res["nlminb_code"] == 7
        assert res.opt_res["convergence"] == 0
        assert len(starts) == 2
    elif endpoint == "strict":
        with _mv_optim.strict_nlminb(), warnings.catch_warnings(record=True) as seen:
            with pytest.raises(ValueError, match=r"Optimizer \(nlminb\) did not achieve convergence"):
                fit()
        assert not any(TEXT in str(w.message) for w in seen)
        assert not starts
    else:
        with pytest.warns(UserWarning, match="from the starting values"):
            with pytest.raises(ValueError, match=r"Optimizer \(nlminb\) did not achieve convergence"):
                fit()
        assert len(starts) == 1
