# SPDX-License-Identifier: GPL-2.0-or-later
"""PYFIX20: follow-up fixes to PYFIX19 (rma_glmm), checked against a fresh R oracle (oracle_pyfix20/make_pyfix20.R;
R 4.6.0, metafor 5.3-4, BiasedUrn 2.0.12, estmeansd, arm64 macOS).

1. CM.EL ML with optimizer="nlminb" no longer builds the fixed integration grid, which that path never uses (building it
   made glibc malloc page-fault on later allocations: 10-50x slower on Linux).  Results are bitwise unchanged
   (checked on 15 fits / errors on macOS and Linux, PYFIX20.md); here: the nlminb path runs without the grid, and the
   other optimizers still use it.
2. sd() of the moderator rescaling equals arm64 R's sd() bit for bit on 600 new columns (n from 2 to 3,000).  R's
   cov.c, as compiled on arm64 macOS, sums the first 8 * floor(n / 8) squared deviations with a plain multiply and the
   rest with a fused multiply-add (read from the machine code of stats.so); colMeans() and scale() are checked too.
3. CM.EL ML standard errors: R takes them from numDeriv::hessian(r = 16) on its integrate() objective, and R's own
   se.tau2 moves when only the last bits of the density change (dnchgprec 1e-8 / 1e-6, or the exact density routine
   "dnoncenhypergeom", with tau2 unchanged to 1e-8).  The port's se.tau2 must lie within three times that spread of R's
   default value: the port's gap is noise of the same kind, not a regression (PYFIX20.md, item 3).
4. The same sd() arithmetic in the estmeansd translation (conv_fivenum, methods "bc" and "mln": sd() of 1,000 or more
   simulated values): est_sd now equals estmeansd 1.0.1's bit for bit (8 inputs x 2 methods; before 21 of 26 on the
   PYFIX17 rows).
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor.glmm_cm as GC
from metafor.rma_glmm import _r_colmean, _r_scale, _r_sd, rma_glmm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "oracle_pyfix20", "oracle-pyfix20.json")) as _fh:
    OR = json.load(_fh)

BCG = {k: np.array(v, float) for k, v in OR["data"]["bcg"].items()}


def _fl(v):
    return np.array([float(x) for x in (v if isinstance(v, list) else [v])])


# ---- 1. no grid on the nlminb path ---------------------------------------------------------------------------------

def _bcg_fit(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_glmm(measure="OR", ai=BCG["tpos"], bi=BCG["tneg"], ci=BCG["cpos"], di=BCG["cneg"], model="CM.EL",
                        **kw)


def test_nlminb_ml_does_not_build_grid(monkeypatch):
    class _NoGrid:
        def __init__(self, *a, **k):
            raise AssertionError("_Grid built on the nlminb ML path")
    monkeypatch.setattr(GC, "_Grid", _NoGrid)
    res = _bcg_fit()
    r = [s for s in OR["spread"] if s["id"] == "bcg"][0]["fits"][0]
    assert abs(res.tau2 - float(r["tau2"])) < 1e-7 * float(r["tau2"])


def test_other_optimizer_still_uses_grid(monkeypatch):
    built = []
    orig = GC._Grid

    class _Spy(orig):
        def __init__(self, *a, **k):
            built.append(1)
            super().__init__(*a, **k)
    monkeypatch.setattr(GC, "_Grid", _Spy)
    _bcg_fit(control={"optimizer": "BFGS"})
    assert built == [1]


# ---- 2. sd(), colMeans(), scale() bit for bit ----------------------------------------------------------------------

def test_sd_bitwise_600_columns():
    bad_sd, bad_mean, bad_scale = [], [], []
    for i, e in enumerate(OR["sd"]):
        v = [float(x) for x in e["v"]]
        if _r_sd(v) != float(e["sd"]):
            bad_sd.append((i, len(v)))
        if _r_colmean(v) != float(e["mean"]):
            bad_mean.append(i)
        if [float(x) for x in e["scale"]] != list(_r_scale(v)):
            bad_scale.append(i)
    assert len(OR["sd"]) == 600
    assert not bad_sd, bad_sd
    assert not bad_mean, bad_mean
    assert not bad_scale, bad_scale


def test_sd_fma_fallback_equals_math_fma():
    """sd() uses metafor._fma.fma; its exact-rational fallback (Python < 3.13, e.g. the Linux test machine) gives the
    correctly rounded a * a + c, as math.fma does."""
    from fractions import Fraction
    import math
    from metafor._fma import _fma_exact
    rng = np.random.default_rng(20)
    pairs = [(float(rng.normal() * 10.0 ** rng.integers(-5, 5)), float(rng.normal() * 10.0 ** rng.integers(-5, 5)))
             for _ in range(2000)]
    want = [float(Fraction(a) * Fraction(a) + Fraction(c)) for a, c in pairs]
    assert [_fma_exact(a, a, c) for a, c in pairs] == want
    if hasattr(math, "fma"):
        assert [math.fma(a, a, c) for a, c in pairs] == want


# ---- 3. CM.EL ML standard errors within R's own spread -------------------------------------------------------------

@pytest.mark.parametrize("sid", [s["id"] for s in OR["spread"]])
def test_cm_el_se_within_r_spread(sid):
    s = [z for z in OR["spread"] if z["id"] == sid][0]
    fits = {f["cfg"]: f for f in s["fits"]}
    d = fits["default"]
    kw = {}
    if sid == "alloc":
        al = np.array(s["alloc"])
        kw["mods"] = np.column_stack([(al == "random").astype(float), (al == "systematic").astype(float)])
    res = _bcg_fit(**kw)
    # the estimates themselves are tight (nlminb on R's objective; measured on macOS: bcg 1e-10, alloc beta 7.3e-7)
    assert np.max(np.abs(np.ravel(res.beta) - _fl(d["beta"])) / np.abs(_fl(d["beta"]))) < 2e-6
    assert abs(res.tau2 - float(d["tau2"])) < 2e-6 * float(d["tau2"])
    # R's own spread of se.tau2 under settings that do not change the model
    t0 = float(d["se.tau2"])
    spread = max(abs(float(fits[g]["se.tau2"]) - t0) / t0 for g in ("prec1e8", "prec1e6", "exactdens"))
    assert spread > 1e-5          # R's value is not stable to more than this
    assert abs(res.se_tau2 - t0) / t0 < 3 * spread


# ---- 4. estmeansd bc / mln est_sd bit for bit ----------------------------------------------------------------------

@pytest.mark.parametrize("i", range(len(OR["estmeansd"])))
def test_estmeansd_sd_bitwise(i):
    import math
    from metafor import r_rng
    import metafor_estmeansd._estmeansd as em
    e = OR["estmeansd"][i]
    a = {k: float(e["args"].get(k, math.nan)) for k in ("mn", "q1", "md", "q3", "mx", "n")}
    for nm, fun in (("bc", em.bc_mean_sd), ("mln", em.mln_mean_sd)):
        r_rng.set_seed(7)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = fun(**a)
        assert r["est_mean"] == float(e[nm + ".mean"]), nm
        assert r["est_sd"] == float(e[nm + ".sd"]), nm
