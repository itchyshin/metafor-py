# SPDX-License-Identifier: GPL-2.0-or-later
"""glmer()'s second-stage deviance and its finite-difference Hessian where the deviance is flat in one coefficient.

Oracle: tests/port/data/glmm_flat_hessian_r534.json (make_glmm_flat_hessian_oracle.R; R 4.6.0, metafor 5.3-4,
lme4 2.0-1): the saturated model that rma.glmm(model = "UM.RS") fits on dat.egger2001.  Study 8 has no events in the
first group, so its coefficient runs to minus infinity (-17.2 at the end of the search) and the deviance is flat in it:
R's second difference with step 1e-4 is -2.8e-14 (one unit in the last place of the deviance), its Hessian entry
-1.9e-6, the Hessian is "not positive definite" and vcov() falls back to the matrix from RX.

* The deviance function agrees with R's to 1e-12 at R's end point and at the two neighbouring points of that
  coefficient (R's first-stage linear predictor is supplied, so only the second-stage function is compared).  The
  form used before (log binomial coefficient + x * eta - n * log(1 + exp(eta))) was off by about 1e-11, differently at
  each point, because it subtracts numbers of about 8000 for the study with 2216 events in 29011.
* The second difference in the flat coefficient is not larger than the rounding of the deviance (before: 7e-12, a
  Hessian entry of +7e-4, so the Hessian passed as positive definite where R's does not).
* rma_glmm() returns R's QE.Wld and QEp.Wld (before: 2.4 percent and 32 percent away).

Run:  python3 -m pytest tests/port/test_glmm_flat_hessian.py"""
import json
import os
import warnings

import numpy as np

from metafor import _glmm, _glmm_lme4 as L
from metafor.rma_glmm import rma_glmm

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "glmm_flat_hessian_r534.json")) as _fh:
    O = json.load(_fh)
EPS = np.finfo(float).eps


def _devfun():
    """The second-stage function for R's data, design matrix and first-stage linear predictor."""
    n = np.array(O["n"], float).reshape(-1, 2)
    x = np.rint(np.array(O["y"], float).reshape(-1, 2) * n)
    cl = _glmm.Clusters(x, n)
    X = np.array(O["X"], float)
    k, m = x.shape
    return L.Deviance(cl, X.reshape(k, m, X.shape[1]), lambda th: np.full((m, 1), th[0]), 1, O["nAGQ"],
                      np.array(O["lp0"], float).reshape(k, m))


def _points():
    x = np.array(O["x"], float)
    j = O["j"] - 1
    xa, xs = x.copy(), x.copy()
    xa[j] += 1e-4
    xs[j] -= 1e-4
    return x, xa, xs


def test_second_stage_deviance_equals_r_at_three_points():
    f = _devfun()
    x, xa, xs = _points()
    for pt, want in ((x, O["value"]), (xa, O["value_add"]), (xs, O["value_sub"])):
        assert abs(f(pt) - want) <= 1e-12, (f(pt) - want)


def test_second_difference_in_the_flat_coefficient_is_at_rounding_level():
    f = _devfun()
    x, xa, xs = _points()
    f0 = f(x)
    assert abs(O["value_add"] - 2 * O["value"] + O["value_sub"]) <= 16 * EPS * abs(O["value"])     # R: -2.8e-14
    assert O["hessian_min_eigen"] < 0                                                             # R: -1.9e-6
    assert abs(f(xa) - 2 * f0 + f(xs)) <= 16 * EPS * abs(f0)
    np.testing.assert_allclose(f(xa) - f0, O["value_add"] - O["value"], rtol=0.02)                # +1.57e-11
    np.testing.assert_allclose(f(xs) - f0, O["value_sub"] - O["value"], rtol=0.02)                # -1.57e-11


def test_rma_glmm_takes_the_rx_matrix_as_r_does():
    assert any("falling back to var-cov estimated from RX" in w for w in O["warnings"])
    d = {k: np.array(v, float) for k, v in O["data"].items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_glmm(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=d, model="UM.RS")
    np.testing.assert_allclose(res.QE_Wld, O["QE.Wld"], rtol=1e-6)
    np.testing.assert_allclose(res.QEp_Wld, O["QEp.Wld"], rtol=1e-5)
