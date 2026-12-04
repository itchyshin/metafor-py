# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel(type = "stepcon") and selmodel(optimizer = "solnp") against fresh R output (metafor 5.3-4, Rsolnp 2.0.1);
oracle oracle_pyfix17/pyfix17_stepcon.json, made by oracle_pyfix17/make_pyfix17_stepcon.R.

The optimiser is a line-by-line translation of Rsolnp::solnp (src/metafor/_solnp.py).  The likelihood and the
linear algebra differ from R in the last bits, and solnp's finite-difference gradient (delta = 1e-7) amplifies that,
so the iterates are not bitwise R's.  Measured agreement (builder's own run): log-likelihood 1e-8 relative or
better in every case; estimates 1e-5 or better (largest where deltas sit at the upper bound 1, where the likelihood
is flat); standard errors up to 1e-4 relative (bcg_ml/3, a delta at the bound).  Documented exceptions:
* hack/less (PYFIX17): the tau^2 = 0 refit for LRT.tau2 (solnp without constraints) stopped after 2 outer iterations
  in R at objective 10.6405 and ran to 10.5874 in Python, so LRT.tau2 was 1.18 in R and 1.07 in Python.  Since PYFIX18
  (R-exact step-function likelihood) Python's refit stops where R's does: LRT.tau2 1.181086 (R 1.181088 with vecLib,
  1.181086 with the reference BLAS).
* bcg_ml/3: in the same refit Python passes through a point where the likelihood is infinite, so solnp's
  "Inf detected" warning appears in Python (macOS) and not in R.
Platform-fragile quantities (PYFIX18): the tau^2 = 0 refit behind LRT.tau2 / LRTp.tau2 and solnp's "Inf detected"
warning depend on the last bits of the arithmetic.  R itself gives different values with vecLib and with the
reference BLAS on the same Mac (leh/3 LRT.tau2 50.65 vs 36.82, bang/3 7.63 vs 1.87; PYFIX18.md), and Python on
Linux lands elsewhere than Python on macOS (bang/3, raud/3).  So LRT.tau2 and LRTp.tau2 are compared with the
tolerances below only on macOS (where the oracle was made); elsewhere only their NA pattern and range are checked.
The "Inf detected" warning is ignored on both sides on every platform.
"""
import json
import os
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from metafor.rma_uni import rma_uni  # noqa: E402
from metafor._selmodel import selmodel  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix17", "pyfix17_stepcon.json")) as fh:
    O = json.load(fh)

# quantity -> relative tolerance (relative to max(|R|, 1))
TOL = {"ll": 1e-7, "LRT": 1e-6, "LRTp": 1e-6, "beta": 5e-5, "tau2": 5e-5, "delta": 1e-4, "se": 1e-4,
       "se.tau2": 1e-4, "se.delta": 5e-4, "LRT.tau2": 1e-5,
       # raud/3: LRT.tau2 is 5e-10 in R and 0 in Python, and pchisq() is steep at 0 (p 0.99998 vs 1)
       "LRTp.tau2": 5e-5}
SKIP = {# bang/3 and mol/3: since PYFIX18 (R-exact step-function likelihood) Python's tau^2 = 0 refit lands where R's
        # does with the reference BLAS; R with vecLib (this oracle) lands elsewhere.  bang/3: Python and R/reference BLAS
        # 1.865994, R/vecLib 7.626034 (pyfix18_refblas.json, checked in test_pyfix18.py); mol/3: Python 9.839525,
        # R/reference BLAS 9.839528, R/vecLib 8.373089 (PYFIX18.md)
        ("bang/3", "LRT.tau2"), ("bang/3", "LRTp.tau2"), ("mol/3", "LRT.tau2"), ("mol/3", "LRTp.tau2")}
# Oracle inputs: until PYFIX18 the JSON held yi/vi rounded to 15 significant digits (jsonlite digits=NA), which moved
# the start values by 1-2 ulps and, through solnp, bcg_ml/3's fit by 1e-7; the oracle now stores them exactly.
CASE_TOL = {}
# platform-fragile (see the module docstring): exact comparison only on macOS
FRAGILE = {"LRT.tau2", "LRTp.tau2"}
STRICT_FRAGILE = sys.platform == "darwin"
FRAGILE_WARN = "\nsolnp-->warning: Inf detected in function call...check your function\n"


def _a(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x is None else x for x in v], dtype=float)


def _model(name):
    m = O["models"][name]
    kw = dict(yi=np.array(m["yi"], float), vi=np.array(m["vi"], float), method=m["method"])
    if m["mods"] is not None:
        kw["mods"] = np.array(m["mods"], float)
    return rma_uni(**kw)


@pytest.mark.parametrize("case", O["cases"], ids=[c["id"] for c in O["cases"]])
def test_stepcon(case):
    x = _model(case["model"])
    a = dict(case["args"])
    if "delta" in a:
        a["delta"] = [np.nan if z is None else z for z in a["delta"]]
    rw = case["warnings"]
    rw = set(rw if isinstance(rw, list) else [rw])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if case.get("error"):
            with pytest.raises(Exception) as ei:
                selmodel(x, **a)
            assert str(ei.value) == case["error"]
            return
        r = selmodel(x, **a)
    pw = set(str(z.message) for z in w if not issubclass(z.category, (RuntimeWarning, DeprecationWarning)))
    assert pw - {FRAGILE_WARN} == rw - {FRAGILE_WARN}
    for q, tol in TOL.items():
        if (case["id"], q) in SKIP:
            continue
        tol = CASE_TOL.get(case["id"], {}).get(q, tol)
        e = _a(case.get(q))
        g = np.ravel(np.asarray(getattr(r, q.replace(".", "_")), float))
        assert g.shape == e.shape, q
        assert np.array_equal(np.isnan(g), np.isnan(e)), "%s: NA pattern %s vs %s" % (q, g, e)
        if q in FRAGILE and not STRICT_FRAGILE:
            m = ~np.isnan(g)
            assert np.all(g[m] >= 0) and (q != "LRTp.tau2" or np.all(g[m] <= 1)), "%s out of range: %s" % (q, g)
            continue
        m = ~np.isnan(e)
        if m.any():
            gap = np.max(np.abs(g[m] - e[m]) / np.maximum(np.abs(e[m]), 1.0))
            assert gap <= tol, "%s: %.2e > %.0e (py %s, R %s)" % (q, gap, tol, g, e)


def test_hack_less_refit_documented():
    c = [c for c in O["cases"] if c["id"] == "hack/less"][0]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = selmodel(_model("hack"), **c["args"])
    # PYFIX17: Python's refit ran past R's early stop (LRT.tau2 1.07 vs 1.18).  Since PYFIX18 it stops where R's does
    # (on macOS; the refit is platform-fragile, see the module docstring)
    if STRICT_FRAGILE:
        assert abs(r.LRT_tau2 - c["LRT.tau2"]) <= 1e-5 * c["LRT.tau2"]
    else:
        assert 1.0 < r.LRT_tau2 < 1.2
