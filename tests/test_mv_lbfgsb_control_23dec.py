"""rma_mv with optim's L-BFGS-B uses the control argument maxit, as R does, so it must not say that it is ignored.

R 5.3-4, dat.bcg (RR), rma.mv(yi, vi, random = ~ 1 | s, control = list(optimizer = "L-BFGS-B")): sigma^2 0.3132432760; with
maxit = 3: "Optimizer (optim) did not achieve convergence (convergence = 1)."; no warning about control arguments in either call.
"""
import warnings

import numpy as np
import pytest

import metafor as mf

YI = np.array([-0.88931133, -1.58538866, -1.34807315, -1.44155119, -0.21754732, -0.78611559, -1.62089822, 0.01195233,
               -0.46941765, -1.37134480, -0.33935883, 0.44591340, -0.01731395])
VI = np.array([0.325584765, 0.194581121, 0.415367965, 0.020010032, 0.051210172, 0.006905618, 0.223017248, 0.003961579,
               0.056434210, 0.073024794, 0.012412214, 0.532505845, 0.071404660])


@pytest.mark.parametrize("control", [{"optimizer": "L-BFGS-B"}, {"optimizer": "optim", "optmethod": "L-BFGS-B"}])
def test_lbfgsb_honours_maxit_without_a_warning(control):
    def fit(**extra):
        return mf.rma_mv(YI, VI, random="~ 1 | s", data={"s": np.arange(13)}, control={**control, **extra})
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert float(np.ravel(fit(maxit=1000).sigma2)[0]) == pytest.approx(0.3132432760, abs=1e-7)
        with pytest.raises(Exception, match="did not achieve convergence"):
            fit(maxit=3)


def test_a_substitute_optimizer_still_says_that_maxit_is_ignored():
    with pytest.warns(UserWarning, match="not used: the optimizer here is a stand-in"):
        mf.rma_mv(YI, VI, random="~ 1 | s", data={"s": np.arange(13)}, control={"optimizer": "CG", "maxit": 3})
