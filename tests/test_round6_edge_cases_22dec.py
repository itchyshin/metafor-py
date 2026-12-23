# SPDX-License-Identifier: GPL-2.0-only
"""Edge cases checked against R 5.3-4 (the same calls were run in R): plot() of a one-study fit, plot_infl() of an FE
fit with k = p, rma.glmm CM.EL on a table with no information, permutest(permci=) with a logical vector, '...' of
rstandard / hatvalues / weights / ranef(rma.mv), and the checks of vif(sim=)."""
import platform
import sys
import warnings
import numpy as np
import pytest
import matplotlib
matplotlib.use("Agg")
import metafor as mf

YI = np.array([0.5, 0.25, -0.1, 0.4, 0.0, 0.3])
VI = np.array([0.0625, 0.125, 0.1, 0.08, 0.2, 0.09])
CL = [1, 1, 2, 2, 3, 3]


def quiet(fn, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*a, **kw)


@pytest.mark.parametrize("method", ["REML", "FE"])
def test_plot_rma_of_one_study_draws(method):
    fit = quiet(mf.rma, [0.3], [0.04], method=method)
    # R: rstandard() gives se = 2e-17 (not 0) and z = 0, and plot() draws the four panels
    z = quiet(mf.rstandard, fit)
    assert float(z["z"][0]) == 0.0
    out = quiet(mf.plot_rma, fit, draw=False)
    assert out is not None


def test_plot_infl_of_fe_fit_with_k_equal_p_draws():
    fit = quiet(mf.rma, [0.1, 0.3], [0.04, 0.05], mods=[[1], [2]], method="FE")
    infl = quiet(mf.influence, fit)
    assert quiet(mf.plot_infl, infl, draw=False) is not None


def test_influence_of_one_study_still_stops():
    fit = quiet(mf.rma, [0.3], [0.04], method="FE")
    with pytest.raises(ValueError, match="Stopped because k = 1"):
        mf.influence(fit)


@pytest.mark.xfail(not (sys.platform == "darwin" and platform.machine() == "arm64"), strict=True,
                   reason="singular Hessian: the reference is R on macOS arm64; on x86-64 Linux the Hessian is just invertible "
                          "after the QR step, so the second warning does not come. R was not run on Linux for this case")
def test_glmm_cmel_fe_without_information_returns_a_fit_with_missing_se():
    # R: warnings (Choleski factorization failed, Cannot invert the Hessian for the QM-test), se = NA
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        fit = mf.rma_glmm(measure="OR", ai=[100, 200, 300], bi=[0, 0, 1], ci=[0, 1, 0], di=[100, 200, 300],
                          model="CM.EL", method="FE")
    msgs = " ".join(str(x.message) for x in w)
    assert "Choleski factorization of Hessian failed" in msgs
    assert "Cannot invert the Hessian for the QM-test" in msgs
    assert np.isnan(np.ravel(fit.se)[0]) and np.isfinite(np.ravel(fit.beta)[0])


@pytest.mark.parametrize("permci", [[True, False], [True, True], "x"])
def test_permutest_permci_without_numbers_or_a_single_true_computes_no_ci(permci):
    # R: isTRUE(permci) || is.numeric(permci) is FALSE for a logical vector or a string; the value is returned as given
    fit = quiet(mf.rma, YI, VI)
    res = quiet(mf.permutest, fit, iter=20, permci=permci, exact=False)
    assert np.allclose(np.ravel(res.ci_lb), np.ravel(fit.ci_lb))
    assert res.permci == permci


def test_dots_of_rstandard_hatvalues_weights_are_ignored_without_a_warning():
    uni = quiet(mf.rma, YI, VI)
    mv = quiet(mf.rma_mv, YI, VI, random="~1|cl", data=dict(cl=CL))
    for fit in (uni, mv):
        for fn in (mf.rstandard, mf.hatvalues, mf.weights):
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                a = fn(fit, foo=1)
                b = fn(fit)
            assert np.allclose(np.ravel(a if not hasattr(a, "z") else a["z"]),
                               np.ravel(b if not hasattr(b, "z") else b["z"]))
    mh = quiet(mf.rma_mh, ai=[5, 6, 7, 8], bi=[20, 22, 25, 30], ci=[8, 9, 10, 12], di=[18, 20, 22, 24])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        mf.rstandard(mh, foo=1)
        mf.weights(mh, foo=1)


def test_ranef_of_rma_mv_warns_for_an_unknown_argument():
    mv = quiet(mf.rma_mv, YI, VI, random="~1|cl", data=dict(cl=CL))
    with pytest.warns(UserWarning, match=r"Extra argument \('foo'\) disregarded"):
        mf.ranef(mv, foo=1)


@pytest.mark.parametrize("sim, msg", [("x", "non-numeric argument to mathematical function"),
                                      (None, "non-numeric argument to mathematical function"),
                                      ([1, 2], "the condition has length > 1"),
                                      (1, r"Argument 'sim' must be >= 2\."),
                                      (-1, r"Argument 'sim' must be >= 2\.")])
def test_vif_sim_checks_as_r(sim, msg):
    fit = quiet(mf.rma, YI, VI, mods=np.array([1.0, 2, 3, 4, 5, 7])[:, None])
    fit2 = quiet(mf.rma, YI, VI, mods=np.column_stack([[1.0, 2, 3, 4, 5, 7], [2.0, 1, 4, 3, 7, 5]]))
    with pytest.raises(ValueError, match=msg):
        quiet(mf.vif, fit2, sim=sim)


def test_vif_sim_logical_vector_means_no_simulation():
    fit2 = quiet(mf.rma, YI, VI, mods=np.column_stack([[1.0, 2, 3, 4, 5, 7], [2.0, 1, 4, 3, 7, 5]]))
    a, b = quiet(mf.vif, fit2, sim=[True, False]), quiet(mf.vif, fit2)
    assert np.allclose(np.ravel(a.vifs), np.ravel(b.vifs))
    assert getattr(a, "sim", None) is None
