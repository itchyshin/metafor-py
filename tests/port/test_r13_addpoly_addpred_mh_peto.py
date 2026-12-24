"""addpoly(<rma.mh or rma.peto fit or its predict()>, addpred=TRUE): R's predict() of these fits has no pi.lb / pi.ub, so R warns
"Could not extract prediction interval bounds." and draws the confidence interval only (R 4.6.0, metafor 5.3-4, checked on the BCG data).
The port stopped with KeyError 'pi_lb'."""
import warnings

import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf
from metafor import MetaforWarning

AI = np.array([4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27.]); BI = np.array([119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886.])
CI = np.array([11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29.]); DI = np.array([128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825.])


@pytest.mark.parametrize("which", ["mh", "peto"])
@pytest.mark.parametrize("via_predict", [False, True])
def test_addpoly_addpred_without_pi_bounds_warns_and_completes(which, via_predict):
    fit = (mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, measure="OR") if which == "mh" else mf.rma_peto(ai=AI, bi=BI, ci=CI, di=DI))
    fo = mf.forest(fit, draw=False)
    x = mf.predict(fit) if via_predict else fit
    with pytest.warns(MetaforWarning, match="Could not extract prediction interval bounds"):
        r = mf.addpoly(x, row=-1, addpred=True, trace=fo["trace"], draw=False)
    assert r is not None


@pytest.mark.parametrize("style", ["shade", "dist"])
def test_addpoly_fe_fit_predstyle_has_r_text(style):
    """R: predict() of a fixed-effects fit has no pi.lb / pi.ub, so predstyle = 'shade' / 'dist' stops in addpoly.default()."""
    u = mf.rma(yi=np.array([.1, .3, .2, .5, .4]), vi=np.array([.04, .05, .04, .06, .05]), method="FE")
    fo = mf.forest(u, draw=False)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(ValueError) as e:
            mf.addpoly(u, row=-1, predstyle=style, trace=fo["trace"], draw=False)
    assert str(e.value) == "Cannot add prediction interval if 'pi.lb' and 'pi.ub' are unspecified."
