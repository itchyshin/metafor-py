# SPDX-License-Identifier: GPL-2.0-only
"""regtest(model="lm")$fit$effects follows R's LINPACK dqrdc2/dqrsl: with k equal to p no Householder step is applied
to the last column, so the last element has the sign R gives it.  R values: the _make.R script beside this file."""
import numpy as np
import metafor as mf

H = float.fromhex


def _eff(yi, vi, pred):
    return np.ravel(mf.regtest(np.array(yi), vi=np.array(vi), model="lm", predictor=pred).fit["effects"])


def test_k2_sign_of_last_element():
    e = _eff([-.90625, -1.125], [3.0517578125e-05, 4.57763671875e-05], "sei")
    np.testing.assert_allclose(e, [H("0x1.d077fe9bb9b5ep+7"), H("-0x1.90b410d07f024p+4")], rtol=1e-12)
    assert e[1] < 0


def test_k6_effects():
    yi = [0.5, -0.25, 1.125, 0.75, -0.625, 0.0625]
    vi = [0.125, 0.25, 0.0625, 0.5, 0.1875, 0.375]
    np.testing.assert_allclose(_eff(yi, vi, "sei"), [H(z) for z in (
        "-0x1.9171a647d9aaep+1", "0x1.3da271fd3cd9dp+1", "0x1.91650892547acp-1", "0x1.0a893a6058c69p+1",
        "-0x1.07ebdff9123adp+1", "0x1.721b960a6ce7dp-1")], rtol=1e-12)
    np.testing.assert_allclose(_eff(yi, vi, "vi"), [H(z) for z in (
        "-0x1.9171a647d9aaep+1", "0x1.0093902d7bf57p+1", "0x1.36e3e9509c8ffp+0", "0x1.18c17261d946bp+1",
        "-0x1.22899c6b612efp+1", "0x1.4e626bed0b0adp-1")], rtol=1e-12)
