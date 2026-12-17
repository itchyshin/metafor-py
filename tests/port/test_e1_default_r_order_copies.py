# SPDX-License-Identifier: GPL-2.0-or-later
"""E1: new copies of old tests whose premise the rma_uni R-order default (macOS arm64) changes.  The old tests and oracles are untouched; on macOS arm64
they fail (strict XPASS or a changed last bit) and are listed in NOTES.md of the E1 delivery with their cause.

* test_r14_small.py::test_cumul_decimal_tie_print_matches_r (strict xfail, "last-bit difference of the weighted mean ... decimal tie of tau2"): with R's
  arithmetic the tie falls as in R; XPASS(strict) counts as a failure.  Same comparison against live R, no marker.
* test_trimfill_equal_yi.py::test_invcalc_default_is_not_linpack (asserts the earlier LAPACK last bit 0.30000000000000004 of a default fit): live R gives
  0.29999999999999993 (0x1.3333333333332p-2); the default fit now returns it on macOS arm64, and the opt-out keeps the earlier bit.
* test_pyfix18.py::test_stepcon_refit_lands_on_reference_blas_r_value[leh/3, bang/3] (compares LRT.tau2 with R linked to the REFERENCE BLAS): R with its
  default vecLib on this Mac gives 50.6462 (leh/3) and 7.62603 (bang/3) (oracle_pyfix18/pyfix18.json, "stepcon"); the default fit now lands on those.
"""
import json
import os
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
import metafor._selmodel as SM
from metafor import _mv_optim as mvo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_r14_small as T  # noqa: E402

MAC = pytest.mark.skipif(not mvo._DEFAULT_R_LINALG, reason="R-order arithmetic is the default on macOS arm64 with Accelerate only")


@MAC
def test_cumul_decimal_tie_print_matches_r_default():
    want = T.r_text("cap(cumul(rma(yi, vi, method = 'DL')))")
    res = mf.rma(T.YI, T.VI, method="DL")
    assert T.lines(T.py_text(lambda: mf.cumul(res))) == T.lines(want)


@MAC
def test_default_fit_has_rs_last_bit_and_opt_out_the_earlier_one():
    vi = np.array([0.02, 0.05, 0.03, 0.09, 0.04, 0.06])
    assert float(mf.rma(np.full(6, 0.3), vi, method="FE").beta[0]) == 0.29999999999999993   # live R 4.6.0 / metafor 5.3-4
    with mvo.r_order_linalg(False):
        assert float(mf.rma(np.full(6, 0.3), vi, method="FE").beta[0]) == 0.30000000000000004


with open(os.path.join(HERE, "oracle_pyfix18", "pyfix18.json")) as _fh:
    _SC = json.load(_fh)["stepcon"]


@MAC
@pytest.mark.parametrize("cid", ["leh/3", "bang/3"])
def test_stepcon_refit_lands_on_vecLib_r_value(cid):
    m = _SC[cid]
    res = mf.rma_uni(yi=np.array(m["yi"], float), vi=np.array(m["vi"], float), method=m["method"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = SM.selmodel(res, **dict(m["args"]))
    assert abs(r.ll - m["ll"]) <= 1e-9 * abs(m["ll"])
    assert abs(r.LRT_tau2 - m["LRT.tau2"]) <= 1e-4 * m["LRT.tau2"]
