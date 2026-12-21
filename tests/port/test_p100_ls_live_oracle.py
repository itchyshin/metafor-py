# SPDX-License-Identifier: GPL-2.0-or-later
"""Copies of two rma.ls cases of tests/port/test_rma_uni.py against LIVE-R oracles with the data and values at 17 significant digits
(lane P0 of PLAN-PARITY-100, 20 Dec 2026), in the manner of test_e1_ls_scale_int_live_oracle.py for "ls-scale-int".

  test_rma_uni.py::test_rma_case[ls-norm]          -> oracle_uni/oracle-e1-ls-norm-live.json (oracle_e1/make_ls_norm.R; the full runcase record)
  test_rma_uni.py::test_rma_case[ls-intercept-F]   -> oracle_uni/oracle-p100-ls-intercept-F-live.json (oracle_e1/make_p100_ls_intercept_F.R)

The cases have flat scale coefficients. Rounding the fit inputs to 15 significant digits moves beta
by 1.8e-6 in ls-norm and pval.alpha by 1.4e-8 in ls-intercept-F. The original tests also select these
live references on macOS arm64 with R-order arithmetic. Both paths use the same checker and tolerances.
"""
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
