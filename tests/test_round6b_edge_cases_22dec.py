# SPDX-License-Identifier: GPL-2.0-only
"""Second round of edge cases checked against R 5.3-4: plot_infl() dfbs panels at k = p stop, rstandard_uni of the plot
code is the old arithmetic (k = 1 equals R), vif(sim=<empty logical array>), permutest(permci=NaN),
rma_mv(cvvc=<vector>), and the CM.EL FE table without information."""
import warnings
import numpy as np
import pytest
import matplotlib
matplotlib.use("Agg")
import metafor as mf
from metafor import plot_common as pc


def quiet(fn, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*a, **kw)


def _kp_infl():
    fit = quiet(mf.rma, [.3, .5, .7], [.04, .05, .06], mods=np.column_stack([[1, 2, 3], [1, 0, 1]]), method="FE")
    return quiet(mf.influence, fit)


def test_plot_infl_k_equals_p_default_draws():
    assert quiet(mf.plot_infl, _kp_infl(), draw=False) is not None


@pytest.mark.parametrize("kw", [dict(plotdfbs=True), dict(plotinf=False, plotdfbs=True),
                                dict(plotdfbs=True, dfbsnew=True)])
def test_plot_infl_k_equals_p_dfbs_stops(kw):
    # R: plot.window(): need finite 'ylim' values (the dfbs panels have no all-NA branch)
    with pytest.raises(ValueError, match="need finite 'ylim' values"):
        quiet(mf.plot_infl, _kp_infl(), draw=False, **kw)


def test_plot_infl_plotinf_false_dfbsnew_only_stops():
    with pytest.raises(ValueError, match="At least one of the arguments 'plotinf' or 'plotdfbs'"):
        quiet(mf.plot_infl, _kp_infl(), draw=False, plotinf=False, dfbsnew=True)


def test_plot_infl_dfbs_k_gt_p_still_draws():
    inf = quiet(mf.influence, quiet(mf.rma, [.3, .5], [.04, .05], method="FE"))
    assert quiet(mf.plot_infl, inf, plotdfbs=True, draw=False) is not None


def test_rstandard_uni_k1_equals_r():
    # R 5.3-4: rstandard(rma(0.3, 0.04, method="FE")): resid 0, se 0x1.999999999999ap-55, z 0
    for m in ("FE", "REML"):
        r = pc.rstandard_uni(quiet(mf.rma, [0.3], [0.04], method=m))
        assert r["resid"][0] == 0.0 and r["z"][0] == 0.0
        assert r["se"][0] == float.fromhex("0x1.999999999999ap-55")


def test_rstandard_uni_k_gt_1_is_the_plain_arithmetic():
    fit = quiet(mf.rma, [.3, .5, .1, .8], [.04, .05, .06, .03], method="REML")
    r = pc.rstandard_uni(fit)
    H = pc.hat_matrix_uni(fit)
    ImH = np.eye(4) - H
    se = np.sqrt(np.diag(ImH @ np.asarray(fit.M, float) @ ImH.T))
    assert np.array_equal(r["se"], se)


def test_vif_sim_empty_logical_array_runs_without_simulation():
    fit = quiet(mf.rma, [.3, .5, .1, .8, .2], [.04, .05, .06, .03, .05],
                mods=np.column_stack([[1, 2, 3, 4, 6], [1, 0, 1, 1, 0]]), method="FE")
    a = quiet(mf.vif, fit, sim=np.array([], dtype=bool))
    b = quiet(mf.vif, fit, sim=False)
    assert np.allclose(np.ravel(np.asarray(a["vifs"], float)), np.ravel(np.asarray(b["vifs"], float)))


def test_permutest_permci_nan_stops():
    fit = quiet(mf.rma, [.3, .5, .1, .8, .2, .4], [.04, .05, .06, .03, .05, .04],
                mods=np.array([1., 2, 3, 4, 6, 5]), method="REML")
    with pytest.raises(ValueError, match="missing value where TRUE/FALSE needed"):
        quiet(mf.permutest, fit, permci=float("nan"), iter=50, seed=1)


@pytest.mark.parametrize("method", ["REML", "FE"])
def test_rma_mv_cvvc_vector_stops(method):
    with pytest.raises(ValueError, match=r"'length = 2' in coercion to 'logical\(1\)'"):
        quiet(mf.rma_mv, [.5, .25, -.1, .4, 0., .3], [.0625, .125, .1, .08, .2, .09], random="~1|cl",
              data=dict(cl=[1, 1, 2, 2, 3, 3]), cvvc=[True, False], method=method)


def test_glmm_cmel_fe_no_information_gives_na_se():
    # R 5.3-4 returns se 117972.2 here (where nlminb stopped); not reproducible, see COMPATIBILITY.md
    ai = [5, 6, 7, 8]
    fit = quiet(mf.rma_glmm, ai=ai, bi=[0] * 4, ci=[0] * 4, di=ai, measure="OR", model="CM.EL", method="FE")
    assert np.all(np.isnan(np.ravel(fit.se)))


def test_permci_logical_of_length_one_is_true_or_false():
    # R has no scalars: permci = c(TRUE) is TRUE and gives the permutation-based interval
    import numpy as np
    import metafor as mf
    fit = mf.rma([0.1, 0.5, -0.2, 0.4, 0.3], [0.04, 0.05, 0.06, 0.03, 0.05])
    want = mf.permutest(fit, exact=True, permci=True)
    for v in ([True], np.array([True])):
        got = mf.permutest(fit, exact=True, permci=v)
        assert np.array_equal(got.ci_lb, want.ci_lb, equal_nan=True) and np.array_equal(got.ci_ub, want.ci_ub, equal_nan=True)
    assert np.array_equal(mf.permutest(fit, exact=True, permci=[False]).ci_lb, mf.permutest(fit, exact=True).ci_lb, equal_nan=True)
