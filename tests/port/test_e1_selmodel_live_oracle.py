# SPDX-License-Identifier: GPL-2.0-or-later
"""E1: selmodel() fits against a NEW live-R oracle with 17-digit data (oracle_uni/oracle-e1-selmodel-live.json, made by oracle_e1/make_selmodel_live.R).

Copies of cases that fail against the old oracles once rma_uni runs in R's arithmetic by default on macOS arm64:
  test_selmodel_methods.py [hack/negexp/less, hack/negexp1/less, hack/halfnorm2/two.sided] and test_s7_oracle.py::test_selmodel_fits_match_oracle.
Cause (measured, E1 NOTES): these fits are extremely sensitive to the data in the last digits (live R: ci.lb of negexp/less moves by 0.046 under a 1e-12
relative jitter of yi and vi), and the old oracles hold the data at 15 significant digits, so the old tests feed the port data that differ from R's.
With the 17-digit data the port equals live R. The original fit tests use paired R values on the verified R-order backend.
"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim as mvo
from metafor._selmodel import selmodel

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_uni", "oracle-e1-selmodel-live.json")) as fh:
    O = json.load(fh)
CTL = dict(threshold=1e-12, maxiter=1000)
# R's own values were taken on macOS arm64 (vecLib); the port reproduces them where its R-order path is on (the default there)
MAC = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="oracle taken on macOS arm64 with vecLib; the R-order path is the default there only")
QUANT = (("beta", "beta"), ("se", "se"), ("tau2", "tau2"), ("delta", "delta"), ("se.delta", "se_delta"), ("ci.lb", "ci_lb"), ("ci.ub", "ci_ub"),
         ("ci.lb.delta", "ci_lb_delta"), ("ci.ub.delta", "ci_ub_delta"), ("ll", "ll"), ("LRT", "LRT"), ("LRTp", "LRTp"))


@MAC
@pytest.mark.parametrize("case", O["cases"], ids=[c["id"] for c in O["cases"]])
def test_selmodel_matches_live_r(case):
    yi = np.array(case["data_yi"], float)
    vi = np.array(case["data_vi"], float)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma_uni(yi, vi, method="ML", control=CTL)
        s = selmodel(r, type=case["type"], alternative=case["alt"])
    for rname, pname in QUANT:
        want = np.ravel(np.array(case["result"][rname], float))
        got = np.ravel(np.asarray(getattr(s, pname), float))
        np.testing.assert_allclose(got, want, rtol=1e-6, atol=1e-9, err_msg="%s %s" % (case["id"], rname))
