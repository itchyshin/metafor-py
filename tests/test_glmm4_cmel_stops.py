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
