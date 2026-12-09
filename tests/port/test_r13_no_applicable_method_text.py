"""R's S3 dispatch failure text for permutest / cumul / robust / leave1out on classes or plain vectors without a method
(frozen R 4.6.0, metafor 5.3-4 results of planning/w5/py-w2-bias-tests-allclasses out-r.json, ids mh_OR/permutest, pt/permutest,
mv_nest_REML/cumul, V10/robust, V10/leave1out, V10/permutest, V10/cumul)."""
import warnings

import numpy as np
import pytest

import metafor as mf

AI = np.array([4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27.]); BI = np.array([119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886.])
CI = np.array([11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29.]); DI = np.array([128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825.])
YI = np.array([.1, .3, .2, .5, .4, .6]); VI = np.array([.04, .05, .04, .06, .05, .07])

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    MH = mf.rma_mh(ai=AI, bi=BI, ci=CI, di=DI, measure="OR")
    PT = mf.rma_peto(ai=AI, bi=BI, ci=CI, di=DI)
    MV = mf.rma_mv(yi=YI, V=VI, random="~ 1 | g", data=dict(g=np.array([1, 1, 2, 2, 3, 3.])))

CASES = [
    (mf.permutest, MH, "permutest", "c('rma.mh', 'rma')"),
    (mf.permutest, PT, "permutest", "c('rma.peto', 'rma')"),
    (mf.permutest, YI, "permutest", "c('double', 'numeric')"),
    (mf.cumul, MV, "cumul", "c('rma.mv', 'rma')"),
    (mf.cumul, YI, "cumul", "c('double', 'numeric')"),
    (mf.robust, YI, "robust", "c('double', 'numeric')"),
    (mf.leave1out, YI, "leave1out", "c('double', 'numeric')"),
]


@pytest.mark.parametrize("fn,x,name,cls", CASES, ids=[c[2] + ":" + c[3] for c in CASES])
def test_dispatch_failure_text_matches_r(fn, x, name, cls):
    with pytest.raises(Exception) as e:
        fn(x)
    assert str(e.value) == "no applicable method for '%s' applied to an object of class \"%s\"" % (name, cls)
