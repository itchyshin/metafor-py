"""rma_mv(control=dict(optimizer="hjk" / "nmk" / "mads")) against R's rma.mv(control = list(optimizer = ...)).

Oracle: tests/dfoptim_r_rma_mv.json.gz, written by tests/dfoptim_make_rma_mv.R (metafor 5.3-4, dfoptim 2023.1.0, live R):
the error text where R stops, otherwise the fit, the optimiser's return value and every call of .ll.rma.mv the
optimiser made (hjk() is seeded in R with set.seed() before the fit; mads() seeds itself).  The objective calls are
compared bit for bit where the BLAS is R's (see tests/test_dfoptim_r.py)."""
import gzip
import json
import os

import numpy as np
import pytest

import metafor as mf
from metafor import _dfoptim, _mv_optim, r_rng

from test_dfoptim_r import EXACT, hx, unhx

ORACLE = json.load(gzip.open(os.path.join(os.path.dirname(__file__), "dfoptim_r_rma_mv.json.gz"), "rt"))


def _canon(v):
    return [hx(unhx(z)) for z in v]


def _fit(name, **ctl):
    opt = name.split("_")[1] if name.startswith("kon") else name.split("_")[1]
    control = dict(optimizer=opt)
    control.update(ctl)
    if name.startswith("kon"):
        d = mf.load_dataset("dat.konstantopoulos2011")
        kw = dict(method="ML") if name.endswith("_ml") else {}
        return mf.rma_mv("yi", "vi", random="~ 1 | district/school", data=d, control=control, **kw)
    d = mf.load_dataset("dat.berkey1998")
    V = np.array(ORACLE["berkey_nmk"]["V"], dtype=float)
    return mf.rma_mv("yi", V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=d, control=control)


CTL = {
    "kon_hjk_tol": dict(tol=1e-4), "kon_hjk_maxfeval": dict(maxfeval=100), "kon_hjk_badname": dict(foo=1),
    "kon_nmk_nested": dict(optcontrol=dict(tol=1e-4)), "kon_nmk_tol": dict(tol=1e-9), "kon_nmk_maxfeval": dict(maxfeval=100),
    "kon_nmk_noreg": dict(regsimp=False), "kon_mads_ctl": dict(tol=1e-4, pollStyle="full"),
    "kon_mads_maxfeval": dict(maxfeval=100),
}
SEED = {n: c["seed"] for n, c in ORACLE.items() if c.get("seed") is not None}


@pytest.fixture
def calls(monkeypatch):
    log = []
    for nm in ("hjk", "nmk", "mads"):
        orig = getattr(_dfoptim, nm)

        def spy(par, fn, *a, _orig=orig, **k):
            def f(x):
                v = fn(x)
                log.append((tuple(hx(z) for z in x), hx(v)))
                return v
            return _orig(par, f, *a, **k)

        monkeypatch.setattr(_dfoptim, nm, spy)
    return log


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)   # R's arithmetic for rma.mv: the default on arm64 macOS with Accelerate only
_OFF_R_ORDER = pytest.mark.xfail(not _R_ORDER, strict=True, reason=(
    "reference recorded from R on arm64 macOS with Accelerate; off the R-order path (other platforms, or "
    "METAFOR_MV_RLINALG=0) the objective differs in the last bits and mads stops at a point that differs from R's by "
    "more than the 1e-10 tolerance (Linux x86-64, berkey_mads: 0.03265130102773 vs R 0.03265130103208, 4.9e-10 relative)"))


@pytest.mark.parametrize("name", [pytest.param(n, marks=_OFF_R_ORDER) if n == "berkey_mads" else n for n in sorted(ORACLE)])
def test_dfoptim_rma_mv_is_rs(name, calls):
    case = ORACLE[name]
    if name in SEED:
        r_rng.set_seed(SEED[name])
    r = [(tuple(_canon(x)), _canon([f])[0]) for x, f in zip(case["x"], case["f"])]
    if case.get("error"):
        with pytest.raises(ValueError) as e:
            _fit(name, **CTL.get(name, {}))
        assert str(e.value) == case["error"]
    else:
        res = _fit(name, **CTL.get(name, {}))
        for k in ("sigma2", "tau2", "rho", "beta", "se"):
            if case.get(k) is not None:
                np.testing.assert_allclose(np.ravel(getattr(res, k)), np.ravel(np.array(case[k], dtype=float)),
                                           rtol=1e-10, atol=1e-12)
        np.testing.assert_allclose(float(mf.logLik(res)), case["ll"], rtol=1e-10)
    if EXACT:
        # fits: every call of the objective, in order (the port's negll is R's at every point, 15 Dec lane)
        assert len(calls) == len(r)
        assert [c[0] for c in calls] == [c[0] for c in r]
        assert [c[1] for c in calls] == [c[1] for c in r]
