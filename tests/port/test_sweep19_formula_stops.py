"""Formula terms at which live R metafor 5.3-4 stops in model.matrix() / poly()."""
import numpy as np
import pytest

import metafor as mf

D = {"yi": [.1, .5, .3, .9, .2], "vi": [.1] * 5, "x": [1.0, np.nan, 3, 4, 7], "g": ["a", "a", None, "a", "a"],
     "h": [2.0, 2, 2, 2, 2]}


@pytest.mark.parametrize("mods", ["~g", "~g-1", "~factor(h)", "~x:g"])
def test_factor_with_one_level_stops(mods):
    with pytest.raises(ValueError, match="contrasts can be applied only to factors with 2 or more levels"):
        mf.rma_uni("yi", "vi", mods=mods, data=D)


def test_poly_with_missing_values_stops():
    with pytest.raises(ValueError, match="missing values are not allowed in 'poly'"):
        mf.rma_uni("yi", "vi", mods="~poly(x,2)", data=D)
