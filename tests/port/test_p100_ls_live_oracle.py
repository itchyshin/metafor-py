# SPDX-License-Identifier: GPL-2.0-or-later
"""Copies of two rma.ls cases of tests/port/test_rma_uni.py against LIVE-R oracles with the data and values at 17 significant digits
(lane P0 of PLAN-PARITY-100, 20 Dec 2026), in the manner of test_e1_ls_scale_int_live_oracle.py for "ls-scale-int".

  test_rma_uni.py::test_rma_case[ls-norm]          -> oracle_uni/oracle-e1-ls-norm-live.json (oracle_e1/make_ls_norm.R; the full runcase record)
  test_rma_uni.py::test_rma_case[ls-intercept-F]   -> oracle_uni/oracle-p100-ls-intercept-F-live.json (oracle_e1/make_p100_ls_intercept_F.R)

Why: the old oracle (oracle-w2-rma.json) holds the data at 15 significant digits, and the old test feeds the port those rounded data.  Both fits are
flat in a scale coefficient (ls-norm: alpha[2] = -24.16, se 4.5e4; ls-intercept-F: no scale intercept), so data rounded at 1e-15 move the result by
more than rtol 1e-8 once rma.ls runs in R's arithmetic (the macOS arm64 default since 17 Dec 2026): ls-norm beta 1.8e-6, ls-intercept-F pval.alpha
1.4e-8.  Both old tests fail identically at 2b16f328 (before py-int-19dec) and on py-int-19dec, so they are not py-int regressions.  Same checker
(test_rma_uni.check_case), same tolerances; only the oracle differs.  The old tests and the old oracle are untouched and still fail on macOS arm64."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oracle_common as C  # noqa: E402
import test_rma_uni as T  # noqa: E402
from metafor import _mv_optim as mvo  # noqa: E402

_U = os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_uni")
_FILES = {"ls-norm": "oracle-e1-ls-norm-live.json", "ls-intercept-F": "oracle-p100-ls-intercept-F-live.json"}

pytestmark = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="R's arithmetic for rma.ls is the default on macOS arm64 with Accelerate only")


@pytest.mark.parametrize("cid", sorted(_FILES))
def test_ls_case_live_r(cid, monkeypatch):
    O = C._walk(json.load(open(os.path.join(_U, _FILES[cid]))))
    case = O["cases"][0]
    assert case["id"] == cid
    ds = case["spec"]["data"]
    monkeypatch.setitem(T.DATA, ds, O["meta"]["data"][ds])   # the 17-digit data of the same oracle
    probs = T.check_case(case)
    assert not probs, "; ".join(probs)
