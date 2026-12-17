# SPDX-License-Identifier: GPL-2.0-or-later
"""E1: copy of tests/port/test_nlminb.py::test_ls_norm_alpha_within_1e6_of_R against a NEW live-R oracle (oracle_uni/oracle-e1-ls-norm-live.json,
made by oracle_e1/make_ls_norm.R) with the data and the values at 17 significant digits.  The old oracle holds 15 digits and the likelihood is flat in the
scale intercept (alpha[2] = -24.16), so the old test feeds the port data that differ from R's and fails by 1.9e-6 against 1e-6 once rma_uni runs in R's
arithmetic by default.  With the 17-digit data the port is bit-identical to live R.  The old test and oracle are untouched and still fail on macOS arm64."""
import json
import os
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oracle_common as C  # noqa: E402


@pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="oracle taken on macOS arm64 with vecLib")
def test_ls_norm_alpha_within_1e6_of_live_r():
    with open(os.path.join(HERE, "oracle_uni", "oracle-e1-ls-norm-live.json")) as fh:
        O = C._walk(json.load(fh))
    case = O["cases"][0]
    dd, kw = C.build_args(case["spec"], O["meta"]["data"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_uni(data=dd, **kw)
    np.testing.assert_allclose(f.alpha, case["alpha"], rtol=1e-6, atol=0)
    np.testing.assert_allclose(f.beta, case["beta"], rtol=1e-6, atol=0)
    np.testing.assert_allclose(f.logLik(), case["ll"], rtol=1e-8, atol=0)
