# SPDX-License-Identifier: GPL-2.0-or-later
"""The glmer() fitting sequence used by rma_glmm() (metafor._glmm_lme4) against R.

Oracle: tests/port/data/glmm_lme4_r534.json, written by tests/port/data/make_glmm_lme4_oracle.R with R 4.6.0,
metafor 5.3-4 and lme4 2.0-1.  Checked:

* nelder_mead() against lme4::Nelder_Mead(): same number of function evaluations and the same end point on
  plain test functions (unbounded, with step sizes, with active bounds);
* deriv12() against lme4:::deriv12();
* Deviance (the function glmer() minimises in its second stage) against R's own deviance function at fixed
  points, for the Laplace approximation (nAGQ = 1) and adaptive Gauss-Hermite quadrature (nAGQ = 7);
* glmer(): number of evaluations, estimates and covariance matrix of the conditional model with approximate
  likelihood on the BCG data.  The first-stage function is reproduced, R's bobyqa is not followed step by step,
  so the start of the second stage agrees to about 1e-7 and the end point to about 1e-6, not to rounding.

Run:  python3 tests/port/test_glmm_lme4.py   (or with pytest)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_glmm_cmp as C  # noqa: E402
from metafor import _glmm, _glmm_lme4 as L  # noqa: E402

with open(os.path.join(HERE, "data", "glmm_lme4_r534.json")) as _fh:
    R = json.load(_fh)


def _rosen(x):
    return 100 * (x[1] - x[0] ** 2) ** 2 + (1 - x[0]) ** 2


def _quad4(x):
    return float(np.sum((x - np.array([0.3, -1.2, 2, 0.01])) ** 2 * np.array([1, 10, 0.5, 3])) + 0.1 * x[0] * x[1])


_FN = {"rosen": _rosen, "rosen_xst": _rosen, "rosen_bound": _rosen, "quad4": _quad4, "quad4_lower": _quad4}


def test_nelder_mead_matches_lme4():
    n = 0
    for name, fn in _FN.items():
        o = R["nm"][name]
        ctl = o["control"] if isinstance(o["control"], dict) else {}
        r = L.nelder_mead(fn, o["par0"], [float(v) for v in o["lower"]], [float(v) for v in o["upper"]],
                          xst=ctl.get("xst"), xt=ctl.get("xt"))
        assert r["feval"] == o["feval"], (name, r["feval"], o["feval"])
        assert np.allclose(r["par"], o["par"], rtol=1e-12, atol=1e-14), (name, r["par"], o["par"])
        assert abs(r["fval"] - o["fval"]) <= 1e-12 * max(1.0, abs(o["fval"])), name
        assert r["status"] == "xcvg"
        n += 1
    assert n == 5


def test_nelder_mead_stops_at_maxfun():
    r = L.nelder_mead(_rosen, [-1.2, 1.0], [-np.inf] * 2, [np.inf] * 2, maxfun=30)
    assert r["status"] == "evals" and r["feval"] == 31


def test_deriv12_matches_lme4():
    o = R["deriv12"]
    g, H = L.deriv12(_quad4, o["x"])
    assert np.allclose(g, o["gradient"], rtol=1e-10, atol=1e-12)
    assert np.allclose(H.ravel(), o["hessian"], rtol=1e-6, atol=1e-7)   # second differences: rounding noise 1e-8


def _bcg_cm_al():
    d = C.to_data(C.load_oracle()["meta"]["data"]["bcg"])
    a, b, c, dd = (np.array(d[x], float) for x in ("tpos", "tneg", "cpos", "cneg"))
    k = len(a)
    cl = _glmm.Clusters(a[:, None], (a + c)[:, None], np.log((a + b) / (c + dd))[:, None], "binomial")
    return cl, np.ones((k, 1)), k


def _zl(th):
    return np.array([[th[0]]])


def test_deviance_function_matches_glmer():
    cl, X, k = _bcg_cm_al()
    for nq in (1, 7):
        o = R["glmer"]["nAGQ%d" % nq]
        dev = L.Deviance(cl, X.reshape(k, 1, 1), _zl, 1, nq, np.array(o["lp0"])[:, None])
        mine = np.array([dev(np.array(p, float)) for p in R["glmer"]["pts"]])
        assert np.max(np.abs(mine - np.array(o["vals"]))) < 1e-10, (nq, mine - np.array(o["vals"]))


def test_glmer_matches_r_fit():
    cl, X, k = _bcg_cm_al()
    for nq in (1, 7):
        o = R["glmer"]["nAGQ%d" % nq]
        f = L.glmer(cl, X, _zl, [1.0], [0.0], nagq=nq)
        assert f["feval"] == o["feval"] and f["status"] == "xcvg" and f["hessian"]
        assert np.allclose(f["stage1"]["theta"], o["stage1_theta"], rtol=5e-6)
        assert np.allclose(f["stage1"]["beta"], o["stage1_beta"], rtol=1e-6)
        assert np.allclose(f["stage1"]["betaSD"], o["stage1_betaSD"], rtol=1e-5)
        assert np.allclose(f["par"], o["par"], rtol=5e-6), (f["par"], o["par"])
        assert np.allclose(f["vcov"].ravel(), o["vcov"], rtol=1e-5), (f["vcov"], o["vcov"])
        assert abs(f["dev_cond"] - o["deviance"]) < 1e-5
        sat = _glmm.cell_saturated_ll(cl) if nq > 1 else 0.0
        assert abs((f["ll"] - sat) - o["logLik"]) < 1e-6       # logLik() of lme4 omits the saturated term for nAGQ > 1


def test_glmer_covariance_without_hessian_is_rx():
    """calc.derivs = FALSE: vcov() falls back to the weighted least-squares factor (R: vcov(use.hessian = FALSE))."""
    cl, X, k = _bcg_cm_al()
    o = R["glmer"]["nAGQ7"]
    f = L.glmer(cl, X, _zl, [1.0], [0.0], nagq=7, calc_derivs=False)
    assert not f["hessian"]
    assert np.allclose(f["vcov"].ravel(), o["vcov_rx"], rtol=1e-5)


if __name__ == "__main__":
    n = 0
    for nm_, fn_ in sorted(globals().items()):
        if nm_.startswith("test_") and callable(fn_):
            fn_()
            n += 1
            print("ok", nm_)
    print("%d tests passed" % n)
