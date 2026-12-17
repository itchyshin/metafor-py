# SPDX-License-Identifier: GPL-2.0-or-later
"""L8 (17 Dec 2026): rma.glmm(measure = "PR", method = "EE") on the li data (the glmmlink_PR case PR_li_EE).  R's saturated
glm(..., binomial(link = "identity")) survives its first IRLS step only because the fitted proportion of study 20 (0 of 75) comes out as
+5.2e-18 instead of <= 0: the sign of a rounding residue, decided by the BLAS that R uses (Apple vecLib on the oracle machine).  With the
reference-BLAS arithmetic the port got a value <= 0 and stopped ("no valid set of coefficients has been found"), so QE_Wld and QE_LRT were NA.
On macOS arm64 the port now takes the first-step least squares of the identity and log links through the same BLAS call order as R
(_rlinalg.dqrdc2 / dqrcf; METAFOR_GLM_VECLIB=0 opts out).  The literals are from live R 4.6.0 / metafor 5.3-4 (probes/pr_li_EE_saturated_identity_probe.out
and the 14 Dec glmm-links oracle); the test is skipped where that arithmetic is not the default.

Run:  PYTHONPATH=src python -m pytest tests/port/test_l8_glm_identity_veclib_17dec.py"""
import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _glmm

pytestmark = pytest.mark.skipif(not getattr(_glmm, "_VECLIB_GLM", False), reason="the vecLib-order glm arithmetic is on by default on macOS arm64 only")

AI = [1, 4, 2, 1, 1, 1, 6, 10, 2, 90, 5, 4, 4, 2216, 3, 1, 6, 475, 2, 0, 101, 1]
N1 = [40, 56, 92, 48, 25, 50, 81, 150, 21, 1150, 125, 130, 96, 29011, 40, 31, 169, 3113, 50, 75, 1691, 89]


def test_saturated_identity_glm_survives_first_step():
    k = len(AI)
    D = np.hstack([np.ones((k, 1)), np.eye(k)])
    r = _glmm.glm_fit_link(D, np.array(AI, float), np.array(N1, float), "identity", None)
    assert r["conv"]
    assert np.isclose(float(np.min(r["mu"])), 5.20417042793042e-18, rtol=1e-6)      # R: min(fitted(glm))


def test_pr_li_ee_has_qe_tests():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x = mf.rma_glmm(measure="PR", xi=AI, ni=N1, method="EE")
    assert np.isclose(float(x.QE_Wld), 3221.82097114434, rtol=1e-6)      # R: stored oracle, case PR_li_EE
    assert np.isclose(float(x.QE_LRT), 251.403041060537, rtol=1e-6)
