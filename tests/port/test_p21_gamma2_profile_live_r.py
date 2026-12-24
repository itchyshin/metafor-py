# SPDX-License-Identifier: GPL-2.0-or-later
"""profile(<rma.mv>, gamma2 = 1, steps = 4), the case pf.mv.gamma2 of test_cov_num_prof.py, against a live R run of
21 Dec 2026 (owner ruling 3 of that day: check live against R first, remove the known-divergence marker only if the
match holds).

Reference: data/p21_gamma2_profile_live_R.json, written by data/make_p21_gamma2_profile_live.R with R 4.6.0 and
metafor 5.3-4 on arm64 macOS (the R session is in the file).  It repeats the original oracle: R's refit fails at the
last grid point and R returns NA there.

What the live check found:
- with R-order arithmetic on (the default on arm64 macOS) the port returns R's values and NA at the last point; the
  largest difference from R was 3.1e-15.  On that path test_cov_num_prof.py carries no xfail for this case.
- with R-order arithmetic off (the NumPy path, the default everywhere else) the port still returns a number at the
  last grid point where R returns NA.  So the conditional strict xfail of test_cov_num_prof.py is left in place for
  that path; removing it would make the case fail off arm64 macOS.

Tolerance: the one recorded for the case in numcommon.check (rtol 1e-5, atol 1e-7, NaN equal NaN)."""
import json
import os
import sys
import warnings

import numpy as np
import pytest

from metafor import _mv_optim as mvo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = "pf.mv.gamma2"
CASES, ENV, CODE = N.load("prof")
FIT = next(ln[3:] for ln in open(os.path.join(HERE, "data", "cov_num_prof.txt")) if ln.startswith("@P mH = ")).strip()
with open(os.path.join(HERE, "data", "p21_gamma2_profile_live_R.json")) as fh:
    LIVE = json.load(fh)
REF = N._num(LIVE["gamma2"] + LIVE["ll"])
ON = bool(mvo._DEFAULT_R_LINALG and mvo._R_LINALG)


def _port(r_order):
    """Fit and profile with R-order arithmetic on or off; the fit is made again so that both steps use the same path."""
    env = dict(ENV)
    with mvo.r_order_linalg(r_order), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        exec(FIT, env)
        return np.ravel(np.asarray(eval(CODE[NAME], env), dtype=float))


def test_live_r_repeats_the_original_oracle():
    assert LIVE["case"] == NAME and LIVE["warns"] == [] and LIVE["ll"][-1] == "NA"
    assert any("metafor_5.3-4" in ln for ln in LIVE["session"])
    old = CASES[NAME]
    assert old["err"] is None and old["warns"] == []
    np.testing.assert_array_equal(N._num(old["val"]), REF)      # same doubles, NA in the same place


@pytest.mark.skipif(not ON, reason="R-order arithmetic is off here (it is the default on arm64 macOS only)")
def test_port_matches_live_r_with_r_order_on():
    val = _port(True)
    assert val.shape == REF.shape
    assert np.isnan(val[-1]) and np.isnan(REF[-1])              # R: the refit fails at the last grid point
    assert np.all(np.isfinite(val[:-1]))
    np.testing.assert_allclose(val, REF, rtol=1e-5, atol=1e-7, equal_nan=True)


def test_port_still_differs_from_r_at_the_last_point_with_r_order_off():
    val = _port(False)
    assert val.shape == REF.shape
    np.testing.assert_allclose(val[:-1], REF[:-1], rtol=1e-5, atol=1e-7)
    assert np.isnan(REF[-1]) and np.isfinite(val[-1])           # the remaining difference: a number where R has NA
