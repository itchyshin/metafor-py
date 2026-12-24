"""rma_glmm(model="CM.EL"): where R stops, the port stops (fuzz cases c03712 ...).

Expected messages are from live R, metafor 5.3-4; the script is tests/make_glmm4_cmel_stops_oracle.R.
"""
import numpy as np
import pytest

import metafor as M


def test_c03712_cmel_ml_nonfinite_integrand_stops():
    # R: "Cannot fit ML model (set 'verbose=TRUE' to obtain further details)."
    with pytest.raises(ValueError, match=r"^Cannot fit ML model \(set 'verbose=TRUE' to obtain further details\)\.$"):
        M.rma_glmm(ai=[1, 9], bi=[4, 41], ci=[1, 0], di=[4, 5], measure="OR", model="CM.EL", method="ML",
                   mods=np.array([[0.0], [1.0]]), intercept=False, add=0.1, to="none")


def test_c01851_all_yi_na_stops():
    # R: "0 (non-NA) cases" (from lm(yi ~ 0 + X.yi))
    with pytest.raises(ValueError, match=r"^0 \(non-NA\) cases$"):
        M.rma_glmm(x1i=np.zeros(11), x2i=[4, 23, 5, 106, 116, 2, 0, 7, 2, 4, 1], t1i=[1, 50, 50, 200, 5, 10, 10, 50, 10, 50, 5],
                   t2i=[10, 50, 5, 200, 200, 5, 5, 10, 10, 10, 1], measure="IRR", model="CM.EL", method="FE",
                   mods=np.ones((11, 2)), intercept=True, add=0, to="all")
