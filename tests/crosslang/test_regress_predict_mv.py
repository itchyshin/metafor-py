"""Regression test (CROSSLANG.md bug 1): the exported generic `metafor.predict()` must accept rma.mv fits, as R's
predict.rma() does. Reference values: R metafor 5.3-4 (tests/crosslang/make_regress_r534.R -> regress_r534.json).

Tolerance 1e-5 relative: on this small data set the rma.mv variance components stop about 1e-6 (relative) from R's
(the optimizer stopping-point gap in CROSSLANG.md; pi.lb is 1.3e-6 off), which is not what this test is about. The
dispatch itself is checked exactly: the generic must return the same numbers as the method.

Run: PYTHONPATH=src python -m pytest tests/crosslang/test_regress_predict_mv.py   (or run the file directly)
"""
import json
import os

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
REF = json.load(open(os.path.join(HERE, "regress_r534.json")))
D = {k: np.asarray(v) for k, v in REF["data"].items()}
KEYS = ("pred", "se", "ci_lb", "ci_ub", "pi_lb", "pi_ub")


def _check(p, ref):
    for k in KEYS:
        np.testing.assert_allclose(np.ravel(getattr(p, k)), ref[k.replace("_", ".")], rtol=1e-5, atol=1e-10,
                                   err_msg=k)


def test_predict_generic_rma_mv_intercept_only():
    fit = mf.rma_mv("yi", "vi", random="~ 1 | study/es", data=D)
    _check(mf.predict(fit), REF["p0"])


def test_predict_generic_rma_mv_newmods_matches_method():
    fit = mf.rma_mv("yi", "vi", mods="~ x1", random="~ 1 | study/es", data=D)
    p = mf.predict(fit, newmods=[-1, 0, 1])
    _check(p, REF["p1"])
    q = fit.predict(newmods=[-1, 0, 1])   # the generic and the method must agree exactly
    for k in KEYS:
        np.testing.assert_array_equal(np.ravel(getattr(p, k)), np.ravel(getattr(q, k)))


if __name__ == "__main__":
    test_predict_generic_rma_mv_intercept_only()
    test_predict_generic_rma_mv_newmods_matches_method()
    print("ok")
