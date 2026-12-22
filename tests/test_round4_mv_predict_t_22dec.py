# SPDX-License-Identifier: GPL-2.0-only
"""predict() of an rma_mv fit with test="t" when a row of the model matrix has no non-zero entry: R takes
min(x$ddf[bn0]) over nothing, which is Inf (with a warning); the port stopped with 'zero-size array to reduction
operation minimum'.  R 5.3-4 values: tests/test_round4_uni_22dec_make.R."""
import warnings
import numpy as np
import metafor as mf


def test_predict_t_zero_row_matches_r():
    d = dict(yi=np.array([-1.46875, np.nan, -1.65625, -0.890625]), vi=np.array([0.02734375, 0.12890625, 0.15234375, 0.08203125]),
             study=np.array(["s01", "s01", "s02", "s03"]), grp=np.array(["g1", "g2", "g4", "g1"]))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_mv("yi", "vi", data=d, random="~ 1 | study", method="REML", test="t", dfs="residual", mods="~ grp - 1")
        p = mf.predict(f)
    R = {"pred": ["-0x1.3a1bacf895c95p+0", "-0x1.a8p+0", "-0x1.3a1bacf895c95p+0"],
         "se": ["0x1.2402c2ef5e4c6p-2", "0x1.077438195e07cp-1", "0x1.2402c2ef5e4c6p-2"],
         "ci_lb": ["-0x1.366c801c0f042p+2", "-0x1.063800e7f1d12p+3", "-0x1.366c801c0f042p+2"],
         "ci_ub": ["0x1.32bd533f883eep+1", "0x1.387001cfe3a23p+2", "0x1.32bd533f883eep+1"],
         "pi_lb": ["-0x1.b4782cad2d0cfp+2", "-0x1.2eb7d82d621c8p+3", "-0x1.b4782cad2d0cfp+2"],
         "pi_ub": ["0x1.176a5630e2285p+2", "0x1.896fb05ac438fp+2", "0x1.176a5630e2285p+2"]}
    for k, v in R.items():
        np.testing.assert_allclose(np.asarray(getattr(p, k), dtype=float), [float.fromhex(z) for z in v], rtol=1e-9)
