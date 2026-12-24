"""rma.uni with no residual degrees of freedom; reference values from live R metafor 5.3-4."""
import warnings

import numpy as np
import pytest

import metafor as mf

X = np.array([[0.98, 1], [0.73, 0], [-0.2, 0]])
YI, VI = [1.5, 1.0, 3.2], [1.8, 0.4, 1.5]


def _fit(method, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_uni(YI, VI, mods=X, method=method, tau2=1, **kw)


@pytest.mark.parametrize("method,expect", [
    ("SJIT", np.inf), ("DLIT", np.inf), ("PM", np.inf), ("MP", np.inf), ("PMM", np.inf), ("SJ", np.inf),
    ("DL", np.nan), ("HE", np.nan), ("HS", np.nan), ("HSk", np.nan),
])
def test_fixed_tau2_k_equals_p_se_tau2(method, expect):
    res = _fit(method)
    assert res.tau2 == 1
    np.testing.assert_equal(float(res.se_tau2), expect)


@pytest.mark.parametrize("method", ["FE", "CE"])
def test_fe_r2_with_one_study_left_is_zero(method):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.rma_uni([0.3086, np.nan], [0.313, 0.3669], mods=np.array([[-0.12, -0.24], [-1.6, -3.2]]),
                         intercept=False, weights=[3, 2], method=method)
    assert (res.k, res.p, res.R2) == (1, 1, 0.0)
