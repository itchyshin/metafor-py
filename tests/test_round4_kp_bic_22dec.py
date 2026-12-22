# SPDX-License-Identifier: GPL-2.0-only
"""rma_mv with k equal to p: R's REML BIC is log(0) times parms = -Inf and the fit is returned (it used to stop with
'math domain error').  R 5.3-4 values: tests/test_round4_uni_22dec_make.R (hexadecimal doubles)."""
import math
import numpy as np
import metafor as mf


def _h(s):
    return float(s) if s.endswith("Inf") else float.fromhex(s)


def test_k_equals_p_gen_reml_bic_minus_inf():
    d = dict(yi=np.array([0.484375, 0.125]), vi=np.array([0.1171875, 0.10546875]), study=np.array(["s01", "s01"]),
             obs=np.array(["o001", "o002"]), grp=np.array(["g1", "g3"]), z1=np.array([-0.875, 1.5]), z2=np.array([-0.125, 1.25]))
    f = mf.rma_mv("yi", "vi", data=d, random=["~ z1 + z2 | study", "~ 1 | obs"], struct="GEN", method="ML", test="t",
                  dfs="contain", mods="~ grp - 1")
    ml, reml = f.fit_stats["ML"], f.fit_stats["REML"]
    assert reml["BIC"] == -math.inf
    assert math.isclose(reml["AIC"], _h("0x1.2p+4"), rel_tol=1e-12)
    assert math.isclose(reml["AICc"], _h("0x1.8cp+7"), rel_tol=1e-12)
    assert math.isclose(ml["BIC"], _h("-0x0p+0") + _h("0x1.615419d9f1a3dp+2"), rel_tol=1e-6)
    assert math.isclose(ml["ll"], _h("0x1.6f64e09d3378p-2"), rel_tol=1e-6)


def test_k_equals_p_two_variance_components():
    d = dict(yi=np.array([1.359375, -2.484375, -0.390625, -0.09375]), vi=np.array([10.75, 7, 14.5, 27.75]),
             study=np.array(["s01", "s02", "s02", "s03"]), obs=np.array(["o001", "o002", "o003", "o004"]),
             grp=np.array(["g1", "g2", "g4", "g3"]), x=np.array([0, 0.4375, 0.1875, -0.9375]))
    f = mf.rma_mv("yi", "vi", data=d, random=["~ 1 | study", "~ 1 | obs"], method="REML", test="z", dfs="residual",
                  mods="~ x + grp")
    reml = f.fit_stats["REML"]
    assert reml["BIC"] == -math.inf
    assert math.isclose(reml["AIC"], _h("0x1.7fffffffffffdp+3"), rel_tol=1e-9)
    assert math.isclose(reml["AICc"], _h("0x1.8p+6"), rel_tol=1e-9)
