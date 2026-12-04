# SPDX-License-Identifier: GPL-2.0-or-later
"""Two findings of PYFIX10-VERIFY, pinned by fresh R output (metafor 5.3-4); oracle oracle_pyfix11/pyfix11.json, made
by oracle_pyfix11/make_pyfix11.R.

1. conv_delta() with the default replace: a missing yi stays missing and does not wipe a non-missing vi, also for
   transforms that return a plain NaN for a missing value (transf_ztor, np.tanh); a NaN produced by the
   transformation itself still sets both values to NA.
2. regtest(<model>, ni=) with a missing value in ni omits the study with R's warning
   "1 study with NAs omitted from model fitting.", with and without subset=.
"""
import json
import os
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix11", "pyfix11.json")) as fh:
    O = json.load(fh)


def _a(v):
    return np.array([np.nan if x is None else x for x in v], dtype=float)


def _run(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = f()
    return r, [str(x.message) for x in w]


TF = {"ztor": mf.transf_ztor, "tanh": np.tanh, "exp": np.exp, "sq": lambda x: x ** 2, "sqrt": np.sqrt, "log": np.log}
CD = [(d, t, r) for d in ("d4", "d5") for t in TF for r in ("ifna", "all", "complete")]


@pytest.mark.parametrize("d,t,r", CD, ids=["%s-%s-%s" % c for c in CD])
def test_conv_delta_missing(d, t, r):
    ref = O["cd"]["%s_%s_%s" % (d, t, r)]
    data = {k: _a(v) for k, v in O[d].items()}
    res, w = _run(lambda: mf.conv_delta("yi", "vi", data=data, transf=TF[t], replace=r))
    for nm in ("yi", "vi"):
        got, exp = np.asarray(res[nm], dtype=float), _a(ref[nm])
        assert np.array_equal(np.isnan(got), np.isnan(exp)), (nm, got, exp)
        np.testing.assert_allclose(got, exp, rtol=1e-7, equal_nan=True)


FITS = {"plain": dict(), "sub": dict(subset=np.array([-2, -9])), "mod": dict(mods="~ m")}
RG = [(f, p, m) for f in FITS for p in ("ni", "sqrtni", "ninv", "sqrtninv", "sei") for m in ("rma", "lm")]


@pytest.mark.parametrize("f,p,m", RG, ids=["%s-%s-%s" % c for c in RG])
def test_regtest_ni_missing(f, p, m):
    ref = O["rg"]["%s_%s_%s" % (f, p, m)]
    dd = {k: _a(v) for k, v in O["dd"].items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma("yi", "vi", data=dd, **FITS[f])
    res, w = _run(lambda: mf.regtest(fit, ni=dd["ni"], predictor=p, model=m))
    np.testing.assert_allclose([res.zval, res.pval], [ref["zval"], ref["pval"]], rtol=1e-7)
    exp = ref["warnings"] if isinstance(ref["warnings"], list) else [ref["warnings"]]
    assert [x for x in w if "omitted" in x] == exp
