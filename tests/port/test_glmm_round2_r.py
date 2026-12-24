# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm() on degenerate tables: where R stops, this package stops with R's message; where R returns a fit with
missing heterogeneity statistics, so does this package.

Until 22 December 2026:

* When glmer() stops in R ("Response is constant", "pwrssUpdate did not converge", no feasible simplex), rma.glmm()
  stops with "Cannot fit ML model" or "Cannot fit FE model".  For measures OR, IRR, PLO and IRLN this package
  returned the exact maximum of the likelihood instead, with a warning (identical studies, no events in one arm of
  every study, no events at all), or ended in ZeroDivisionError, LinAlgError or OverflowError.
* model="UM.RS" with no events in one arm of every study: R's saturated fit fails ("Cannot fit saturated model"),
  so QE.Wld and QE.LRT are missing; this package returned numbers for them.
* A study without any observation in a cell (n = 0) made the log likelihood of the translation of glmer() NaN; the
  translation was then discarded and the exact maximum returned (standard error 0.1 percent from R on table
  8071-OR-UM.FS-rand17-dz-drop00F).

Oracle: tests/port/data/glmm_round2_r534.json, made by make_glmm_round2_oracle.R from glmm_round2_cases.json
(R 4.6.0, metafor 5.3-4, lme4 2.0-1, macOS arm64).  The counts are integers and R's results are hexadecimal doubles.

The values of the fits are compared on the exact glmer path (default on macOS arm64) only.  That lme4 stops when
the response is constant does not depend on the arithmetic, so those cases are tested on every platform.

Run:  python3 -m pytest tests/port/test_glmm_round2_r.py"""
import json
import math
import os
import warnings

import numpy as np
import pytest

from metafor import _glmm_lme4 as L
from metafor.rma_glmm import rma_glmm

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "glmm_round2_r534.json")) as _fh:
    O = json.load(_fh)
with open(os.path.join(HERE, "data", "glmm_round2_cases.json")) as _fh:
    C = {c["id"]: c for c in json.load(_fh)}
STOPS = [k for k in C if "error" in O[k]]
FITS = [k for k in C if "error" not in O[k]]
# glmer() stops before any arithmetic: every cell has the same proportion (or count)
CONSTANT = ["0773-PLO-equal-ML", "0774-IRLN-equal-ML", "0749-PLO-all0-ML", "0753-PLO-alln-ML", "0750-IRLN-all0-ML",
            "0055-OR-CM.AL-ai_all0", "0059-OR-CM.AL-ci_all0", "0232-OR-UM.FS-dz_all-drop00F",
            "0703-IRR-UM.FS-dz_all-drop00F", "0233-OR-UM.RS-dz_all-drop00F", "0704-IRR-UM.RS-dz_all-drop00F",
            "W2B1-IRR-x2zero-CMAL", "0647-IRR-CM.EL-x1_all0", "0770-IRLN-k2_all0-ML", "sib-rr-all0", "sib-pr-equal",
            "sib-pln-equal"]
exact = pytest.mark.skipif(not L._EXACT, reason="R's values are matched on the exact glmer path (default on macOS arm64) only")


def _h(z):
    return {"NA": math.nan, "Inf": math.inf, "-Inf": -math.inf}.get(z) if z in ("NA", "Inf", "-Inf") else float.fromhex(z)


def _run(nm):
    c = C[nm]
    kw = dict(c["d"])
    kw.update(c["a"])
    if c.get("mods") is not None:
        kw["mods"] = np.array(c["mods"], dtype=float).reshape(-1, 1)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = rma_glmm(**kw)
    return res, [str(x.message) for x in w]


def test_the_oracle_covers_stops_and_fits():
    assert len(STOPS) == 45 and len(FITS) == 13
    assert set(CONSTANT) <= set(STOPS)


def _stops_as_r(nm):
    with pytest.raises(Exception) as e:
        _run(nm)
    assert str(e.value).strip() == O[nm]["error"][0].strip()


@pytest.mark.parametrize("nm", CONSTANT)
def test_a_constant_response_stops_with_r_s_message(nm):
    _stops_as_r(nm)


@exact
@pytest.mark.parametrize("nm", [k for k in STOPS if k not in CONSTANT])
def test_stops_where_r_stops_with_r_s_message(nm):
    _stops_as_r(nm)


@exact
@pytest.mark.parametrize("nm", FITS)
def test_fit_equals_r(nm):
    res, msgs = _run(nm)
    r = O[nm]["r"]
    got = dict(beta=res.beta, se=res.se, tau2=res.tau2, sigma2=res.sigma2, I2=res.I2, H2=res.H2,
               ll=res.fit_stats["ML"]["ll"], dev=res.fit_stats["ML"]["dev"])
    got.update({"QE.Wld": res.QE_Wld, "QEp.Wld": res.QEp_Wld, "QE.LRT": res.QE_LRT, "QEp.LRT": res.QEp_LRT})
    for key, val in r.items():
        want = np.array([_h(z) for z in val])
        have = np.ravel(np.asarray(got[key], dtype=float))
        assert np.array_equal(np.isnan(have), np.isnan(want)), key
        ok = ~np.isnan(want)
        rtol = 1e-5 if key in ("QE.Wld", "QEp.Wld") else 1e-8
        atol = 1e-10 if key in ("tau2", "sigma2", "I2", "QE.LRT", "dev", "ll") else 0     # values that can be zero
        np.testing.assert_allclose(have[ok], want[ok], rtol=rtol, atol=atol, err_msg=key)
    sat = "Cannot fit saturated model (set 'verbose=TRUE' to obtain further details)."
    assert (sat in msgs) == (sat in O[nm]["warnings"])
    assert not [m for m in msgs if "maximum of the likelihood" in m]
