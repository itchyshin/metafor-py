"""robust(clubSandwich=True) on the Hackshaw data, model yi ~ year, cluster = design, against live R 4.6.0 / metafor 5.3-4 / clubSandwich 0.6.0.

Two clusters (33 and 4 studies) and two coefficients (Satterthwaite df about 1.03), and a year column near 1990: X'WX is badly conditioned and
the CR2 adjustment matrices amplify the last bits of every intermediate result by about 1e5.  The oracle (tests/oracle_robust_cr2_19dec, 17
significant digits, written by make_oracle.R) holds R's final values and R's intermediate results.

What the R call order gives (robust_methods._CSR: %*% left to right through the BLAS R loads, chol() / chol2inv() of reference LAPACK, eigen()
through dsyevr, mean() and sum() as R accumulates them): every intermediate result up to and including the matrices G_j whose inverse square
root is the CR2 adjustment is equal to R's to the last bit, and so are the bread, the residuals and the adjustment matrix of the small cluster.
What it does not give: eigen() of the 33 x 33 matrix G_1.  R runs dsyevr of its own reference LAPACK 3.12.1, the port the dsyevr of the LAPACK
SciPy links (Accelerate); the tridiagonal form is equal to the last bit, the eigenvectors (dstemr) differ by a few 1e-15, and the final values
by 1e-10 to 2.2e-10 relative (tolerance of the comparison lane, unchanged: |port - R| <= 1e-12 + 1e-10 |R|).  R's own values for this case move
by up to 3e-9 relative when yi and vi are changed by 1e-12 relative (20 seeds, r_jitter_20seeds.R / .out in the oracle folder).
The final-value checks of the affected quantities are therefore expected failures (not strict: the size of the gap is rounding noise).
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


_NOISE = ("se", "zval", "pval", "ci.lb", "ci.ub", "vb", "QM", "QMp")   # quantities that carry the eigenvector rounding of G_1 (see the module text)


def _params():
    out = []
    for case in sorted(_ARGS):
        for k in _KEYS:
            marks = [pytest.mark.xfail(strict=False, reason="eigen() of the 33 x 33 CR2 matrix: R's reference LAPACK dstemr against "
                                       "Accelerate's; R itself moves 3e-9 under 1e-12 jitter")] if k in _NOISE else []
            out.append(pytest.param(case, k, marks=marks, id="%s/%s" % (case, k)))
    return out


@pytest.fixture(scope="module")
def results(fit):
    import warnings
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for case, kw in _ARGS.items():
            out[case] = mf.robust(fit, _cluster(), clubSandwich=True, **kw)
    return out


@r_order
@pytest.mark.parametrize("case,k", _params())
def test_clubsandwich_final_values_against_live_r(results, case, k):
    r = results[case]
    bad = _bad(r.robust_result[k] if k in r.robust_result else getattr(r, k), _num(_O["cases"][case][k]))
    assert not bad, bad


def _mat(o):
    return np.array([float(z) for z in o["v"]]).reshape(tuple(o["dim"]), order="F")


@r_order
def test_intermediate_results_equal_r_to_the_last_bit(fit):
    """Everything before eigen() of the large cluster's G matrix is R's value, bit for bit."""
    S = _O["stages"]
    cs = rm._cs_class()(rm.fit_from_rma(fit), list(_cluster()), "CR2")
    assert [str(lv) for lv in cs.levels] == S["levels"]
    assert cs.w_scale == float(S["w_scale"])
    assert np.array_equal(cs.UWU, _mat(S["UWU"]))
    assert np.array_equal(cs.M_U, _mat(S["M_U"]))
    for j in range(2):
        assert np.array_equal(cs.XW_list[j], _mat(S["XW"][j])), j
        assert np.array_equal(cs.Theta_list[j], _mat(S["Theta"][j])), j
        assert np.array_equal(cs.G_list[j], _mat(S["G"][j])), j
    assert np.array_equal(cs.adjustments[1], _mat(S["adjustment_small_cluster"]))
    assert np.array_equal(np.concatenate(cs.res_list)[np.argsort(np.concatenate([np.flatnonzero(s) for s in cs.idx]))], _num(S["residuals"]))
    assert np.array_equal(cs.bread, _mat(S["bread"]))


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
