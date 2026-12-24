# SPDX-License-Identifier: GPL-2.0-or-later
"""control hesspack = "calculus" (R package calculus 1.1.0) for rma.uni(scale = ) and rma.mv(cvvc = TRUE), against fresh R
output (metafor 5.3-4, R 4.6.0, default BLAS).  Six seeded data sets (k = 28 to 48, ML and REML).  The coefficients
and standard errors agree to about 1e-9; the loosest (the scale coefficients) are limited by the optimiser's stopping
rule, not by the Hessian."""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "data", "pygap4_calculus_lsmv.json")))


def _num(v):
    return np.array([np.nan if x == "NA" else x for x in np.atleast_1d(v)], float)


def _same(a, b, tol, what):
    a = np.ravel(np.asarray(a, float))
    b = _num(b)
    assert a.shape == b.shape, what
    assert np.array_equal(np.isnan(a), np.isnan(b)), what
    ok = ~np.isnan(b)
    assert np.all(np.abs(a[ok] - b[ok]) <= tol * np.maximum(1.0, np.abs(b[ok]))), (what, a, b)


def _data(c):
    return dict(yi=np.array(c["yi"], float), vi=np.array(c["vi"], float), x1=np.array(c["x1"], float),
                x2=np.array(c["x2"], float), id=np.repeat(np.arange(c["k"] // 2), 2))


@pytest.mark.parametrize("i", range(len(R)))
def test_rma_ls_calculus(i):
    c = R[i]
    d = _data(c)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_uni(d["yi"], d["vi"], data=d, mods="~ x1", scale="~ x2", method=c["meth"],
                       control={"hesspack": "calculus"})
        g = mf.rma_uni(d["yi"], d["vi"], data=d, mods="~ x1", scale="~ x2", method=c["meth"])
    _same(float(mf.logLik(f)), c["ls"]["ll"], 1e-12, "ll")
    _same(f.beta, c["ls"]["beta"], 1e-8, "beta")
    _same(f.se, c["ls"]["se"], 1e-8, "se")
    _same(f.alpha, c["ls"]["alpha"], 1e-7, "alpha")
    _same(f.se_alpha, c["ls"]["se.alpha"], 1e-7, "se.alpha")
    assert not np.allclose(f.se_alpha, g.se_alpha, rtol=1e-10, atol=0)      # the option is used (numDeriv differs)


@pytest.mark.parametrize("i", range(len(R)))
def test_rma_mv_calculus(i):
    c = R[i]
    d = _data(c)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_mv(yi="yi", V=d["vi"], mods="~ x1", random="~ 1 | id", data=d, method=c["meth"], cvvc=True,
                      control={"hesspack": "calculus"})
    mv = c["mv"]
    _same(float(mf.logLik(f)), mv["ll"], 1e-12, "ll")
    _same(f.beta, mv["beta"], 1e-8, "beta")
    _same(f.se, mv["se"], 1e-8, "se")
    _same(f.sigma2, mv["sigma2"], 1e-8, "sigma2")
    _same(f.vvc, mv["vvc"], 1e-8, "vvc")
