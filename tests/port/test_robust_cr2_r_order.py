"""robust(clubSandwich=True) on the Hackshaw data, model yi ~ year, cluster = design, against live R 4.6.0 / metafor 5.3-4 / clubSandwich 0.6.0.

Two clusters and two coefficients (Satterthwaite df about 1.03), and a year column near 1990: X'WX is badly conditioned, so the CR2 adjustment
matrices amplify the last bits of every intermediate result.  The oracle (tests/oracle_robust_cr2_19dec, 17 significant digits) is matched only
when the clubSandwich computations are done in R's own call order (%*% left to right through the BLAS, chol()/chol2inv() of reference LAPACK,
eigen() through dsyevr, mean() and sum() as R accumulates them).  Before 19 December 2026 ci.lb[0] was off by 1.26e-10 relative.
Tolerance as in the comparison lane (kind A, unchanged): |port - R| <= 1e-12 + 1e-10 |R|.
The R-order arithmetic is on where the R-order switch of the package is on (macOS arm64 with Accelerate by default); elsewhere these tests skip.
"""
import csv
import json
import os

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as _mvo
from metafor import robust_methods as rm

_H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "oracle_robust_cr2_19dec")
_O = json.load(open(os.path.join(_H, "hack_design.json")))
_ROWS = list(csv.DictReader(open(os.path.join(_H, "hack.csv"))))
_ARGS = {"CR2": {}, "adjust-FALSE": {"adjust": False}, "wald-HTA": {"wald_test": "HTA"}, "wald-HTB": {"wald_test": "HTB"},
         "coef-saddlepoint": {"coef_test": "saddlepoint"}}
_KEYS = ("beta", "se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMdf", "QMp", "dfs", "ddf", "tau2")

r_order = pytest.mark.skipif(not _mvo._R_LINALG, reason="R-order arithmetic is off here (on by default on macOS arm64 with Accelerate only)")


def _num(v):
    return np.array([float("nan") if z == "NA" else float(z) for z in (v if isinstance(v, list) else [v])])


@pytest.fixture(scope="module")
def fit():
    yi = np.array([float(r["yi"]) for r in _ROWS])
    vi = np.array([float(r["vi"]) for r in _ROWS])
    year = np.array([float(r["year"]) for r in _ROWS])
    return mf.rma_uni(yi, vi, mods=year.reshape(-1, 1), method="REML")


def _cluster():
    return np.array([r["design"] for r in _ROWS], dtype=object)


def _bad(got, exp):
    got = np.asarray(got, dtype=float).ravel(order="F")
    assert got.shape == exp.shape
    return [(i, g, e) for i, (g, e) in enumerate(zip(got, exp))
            if not ((np.isnan(g) and np.isnan(e)) or abs(g - e) <= 1e-12 + 1e-10 * abs(e))]


@r_order
def test_fit_is_the_oracle_fit(fit):
    for k in ("tau2", "beta", "vb"):
        assert not _bad(getattr(fit, k), _num(_O["fit"][k])), k


@r_order
@pytest.mark.parametrize("case", sorted(_ARGS))
def test_clubsandwich_matches_live_r(fit, case):
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.robust(fit, _cluster(), clubSandwich=True, **_ARGS[case])
    bad = {}
    for k in _KEYS:
        b = _bad(r.robust_result[k] if k in r.robust_result else getattr(r, k), _num(_O["cases"][case][k]))
        if b:
            bad[k] = b
    assert not bad, bad


@r_order
def test_r_order_class_is_used_by_default(fit):
    assert rm._r_order()
    assert rm._cs_class() is rm._CSR


def test_switch_off_is_the_earlier_arithmetic(fit, monkeypatch):
    """With the R-order switch off the earlier class runs (the arithmetic of every platform without Accelerate), byte for byte."""
    monkeypatch.setattr(_mvo, "_R_LINALG", False)
    assert not rm._r_order()
    assert rm._cs_class() is rm._CS
    F = rm.fit_from_rma(fit)
    cl = list(_cluster())
    a = rm._CS(F, cl, "CR2")
    r = mf.robust(fit, _cluster(), clubSandwich=True)
    assert np.array_equal(np.asarray(r.vb), a.vcov)
    assert np.array_equal(np.asarray(r.dfs), rm._satterthwaite(rm._P_array(*a.GH())))


def test_r_order_inside_the_scope(fit, monkeypatch):
    """The R call-order scope of the influence functions (rma_uni._r_linalg_scope) turns the R-order class on where the switch is off."""
    from metafor.rma_uni import _r_linalg_scope
    monkeypatch.setattr(_mvo, "_R_LINALG", False)
    with _r_linalg_scope():
        assert rm._r_order() and rm._cs_class() is rm._CSR
    assert not rm._r_order()
