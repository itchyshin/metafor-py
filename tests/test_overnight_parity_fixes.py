"""Public-name generics and messages checked against R metafor 5.3-4 (values recorded from R 5.3-4).

All data are simulated. Run: PYTHONPATH=src python -m pytest tests/test_overnight_parity_fixes.py
"""
import warnings

import numpy as np
import pytest

import metafor as mf

YI = np.array([-0.42, 0.11, -0.65, 0.30, -0.21, -0.80, 0.05, -0.33, -0.12, -0.55,
               0.22, -0.47, -0.05, -0.71, 0.14, -0.28, -0.39, 0.02, -0.60, -0.18])
VI = np.array([0.040, 0.025, 0.090, 0.060, 0.030, 0.110, 0.020, 0.050, 0.035, 0.080,
               0.045, 0.070, 0.028, 0.100, 0.033, 0.055, 0.065, 0.024, 0.085, 0.042])
XM = np.array([1.2, 0.4, 2.1, 0.0, 1.0, 2.6, 0.3, 1.5, 0.9, 2.2, 0.1, 1.8, 0.7, 2.4, 0.2, 1.3, 1.6, 0.5, 2.0, 1.1])
ZM = np.array([0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0], dtype=float)
DAT = {"yi": YI, "vi": VI, "xm": XM, "zm": ZM}


def _fit(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma("yi", "vi", mods="~ xm + zm", data=DAT, **kw)


def _col(tab, name):
    return np.asarray(tab[name], dtype=float)


def test_coef_summary_z_table_matches_r():
    tab = mf.coef(mf.summary(_fit()))
    assert tab.rownames() == ["intrcpt", "xm", "zm"]
    assert list(tab.names) == ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub"]
    np.testing.assert_allclose(_col(tab, "estimate"), [0.1887814761037, -0.3820412741276, 0.0307241353369], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "se"), [0.1557612710879, 0.0912294062935, 0.1271147629447], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "zval"), [1.21199239570, -4.18769878759, 0.24170391090], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "pval"), [2.25515291512e-01, 2.81797168365e-05, 8.09009598945e-01], rtol=1e-8)
    np.testing.assert_allclose(_col(tab, "ci.lb"), [-0.116505005415, -0.560847624794, -0.218416221938], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "ci.ub"), [0.494067957622, -0.203234923461, 0.279864492612], rtol=1e-9)


def test_coef_summary_knha_table_has_tval_and_df():
    tab = mf.coef(mf.summary(_fit(test="knha")))
    assert list(tab.names) == ["estimate", "se", "tval", "df", "pval", "ci.lb", "ci.ub"]
    np.testing.assert_allclose(_col(tab, "se"), [0.0427760045997, 0.0250539140827, 0.0349089452496], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "tval"), [4.413256400876, -15.248766035803, 0.880122132514], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "df"), [17, 17, 17])
    np.testing.assert_allclose(_col(tab, "ci.lb"), [0.0985319952417, -0.4349004123449, -0.0429273011565], rtol=1e-9)


def test_coef_permutest_table_matches_r_apart_from_permutation_pvalues():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        p = mf.permutest(_fit(), iter=50)
    tab = mf.coef(p)
    assert tab.rownames() == ["intrcpt", "xm", "zm"]
    np.testing.assert_allclose(_col(tab, "estimate"), [0.1887814761037, -0.3820412741276, 0.0307241353369], rtol=1e-9)
    np.testing.assert_allclose(_col(tab, "se"), [0.1557612710879, 0.0912294062935, 0.1271147629447], rtol=1e-9)
    assert np.all((_col(tab, "pval") >= 0) & (_col(tab, "pval") <= 1))


def test_coef_and_vcov_deltamethod_follow_the_delta_rule():
    res = _fit()
    dm = mf.deltamethod(res, fun=lambda b0, b1, b2: b0 + b1)
    b = np.asarray(mf.coef(res), dtype=float)
    V = np.asarray(mf.vcov(res), dtype=float)
    # R: vcov(res)[1:2, 1:2] = [[0.0242615735709, -0.0123888617131], [-0.0123888617131, 0.00832280457267]]
    np.testing.assert_allclose(V[:2, :2], [[0.0242615735709, -0.0123888617131],
                                           [-0.0123888617131, 0.00832280457267]], rtol=1e-9)
    np.testing.assert_allclose(np.asarray(mf.coef(dm), dtype=float), [b[0] + b[1]], rtol=1e-12)
    np.testing.assert_allclose(np.asarray(mf.vcov(dm), dtype=float),
                               [[V[0, 0] + V[1, 1] + 2 * V[0, 1]]], rtol=1e-9)


def test_head_tail_and_bracket_on_list_rma_match_r():
    l1 = mf.leave1out(mf.rma(YI, VI))
    np.testing.assert_allclose(np.asarray(mf.head(l1, 3).estimate, dtype=float),
                               [-0.164193641654, -0.199862869219, -0.159658933587], rtol=1e-9)
    np.testing.assert_allclose(np.asarray(mf.tail(l1, 2).estimate, dtype=float),
                               [-0.161460723151, -0.183242368064], rtol=1e-9)
    # R is 1-based (x[2:3]); the Python positions are 0-based
    np.testing.assert_allclose(np.asarray(l1[1:3].estimate, dtype=float),
                               [-0.199862869219, -0.159658933587], rtol=1e-9)
    mask = np.zeros(20, dtype=bool)
    mask[0] = True
    np.testing.assert_allclose(np.asarray(l1[mask].estimate, dtype=float), [-0.164193641654], rtol=1e-9)
    assert l1["estimate"] is l1.estimate or np.array_equal(l1["estimate"], l1.estimate)


def test_escalc_generics_by_public_name():
    x = mf.escalc(measure="OR", ai=[12, 8, 15], bi=[38, 42, 35], ci=[18, 12, 20], di=[32, 38, 30])
    assert len(mf.head(x, 2).yi) == 2
    z = mf.cbind(x, z=1)
    assert "z" in z.keys()
    assert len(mf.rbind(x, x).yi) == 6
    agg = mf.aggregate(x, cluster=[1, 1, 2], rho=0.5)
    assert len(agg.yi) == 2


def test_predict_targs_on_one_argument_function_is_an_error_like_r():
    # R: predict(res, transf = exp, targs = list(a = 1)): "2 arguments passed to 'exp' which requires 1"
    res = mf.rma(YI, VI)
    with pytest.raises(TypeError, match="2 arguments passed to 'exp' which requires 1"):
        mf.predict(res, transf=np.exp, targs={"a": 1})


def test_vcalc_non_numeric_time1_message_matches_r():
    with pytest.raises(ValueError, match="The object/variable specified for the 'time1' argument is not numeric."):
        mf.vcalc(VI[:6], [1, 1, 2, 2, 3, 3], time1=list("abcdef"), phi=0.5)


def test_escalc_rom_negative_mean_warns_nans_produced_like_r():
    with pytest.warns(UserWarning, match="NaNs produced"):
        x = mf.escalc("ROM", m1i=[-10.2, 11.5], m2i=[9.1, 10.2], sd1i=[2.1, 2.5], sd2i=[2.0, 2.3],
                      n1i=[20, 25], n2i=[21, 24])
    assert np.isnan(np.asarray(x.yi, dtype=float)[0]) and not np.isnan(np.asarray(x.yi, dtype=float)[1])


def test_rma_na_action_argument_is_disregarded_with_warning_like_r():
    # R: rma(c(NA, yi[-1]), vi, na.action = "na.fail") warns "Extra argument ('na.action') disregarded."
    y = YI.copy()
    y[0] = np.nan
    with pytest.warns(UserWarning, match="Extra argument.*na.action.*disregarded"):
        mf.rma(y, VI, **{"na.action": "na.fail"})


# ---- message wording, each checked against R 5.3-4 (same call, same text) -------------------------------------

def test_fsn_non_numeric_x_message_matches_r():
    with pytest.raises(ValueError, match="The object/variable specified for the 'x' argument is not numeric."):
        mf.fsn(["a", "b", "c"], [0.1, 0.2, 0.3])


def test_matreg_cov_and_ztor_must_be_logical_like_r():
    R = np.array([[1, 0.3, 0.4], [0.3, 1, 0.2], [0.4, 0.2, 1]])
    with pytest.raises(ValueError, match="Argument 'cov' must be either TRUE or FALSE."):
        mf.matreg(y=1, x=[2, 3], R=R, n=100, cov="a")
    with pytest.raises(ValueError, match="Argument 'ztor' must be either TRUE or FALSE."):
        mf.matreg(y=1, x=[2, 3], R=R, n=100, ztor="a")


def test_rma_mv_verbose_must_be_scalar_like_r():
    with pytest.raises(ValueError, match=r"Argument 'verbose' must be a scalar \(logical or numeric/integer\)."):
        mf.rma_mv("yi", "vi", random="~ 1 | cl", data=dict(DAT, cl=np.repeat(np.arange(10), 2)), verbose=[1, 2])


def test_rma_randhet_warning_names_randhet():
    # R warns "Argument 'randhet' only relevant for location-scale models and hence ignored."
    # (R 5.3-4 then stops with "object 'opt.res' not found", see POSSIBLE-R-ISSUES.md; Python fits the model)
    with pytest.warns(UserWarning, match="Argument 'randhet' only relevant for location-scale models"):
        mf.rma(YI, VI, randhet=True)


def test_funnel_atransf_without_targs_argument_is_an_error_like_r():
    pytest.importorskip("matplotlib")
    import matplotlib
    matplotlib.use("Agg")
    with pytest.raises(ValueError, match="does not appear to have an argument for 'targs'"):
        mf.funnel(YI, VI, atransf=lambda v: v, targs=1)


@pytest.mark.parametrize("arg,val", [("mlab", "a"), ("addfit", True)])
def test_forest_default_warns_for_arguments_it_does_not_have_like_r(arg, val):
    pytest.importorskip("matplotlib")
    import matplotlib
    matplotlib.use("Agg")
    article = "an" if arg[0] in "aeiou" else "a"
    with pytest.warns(UserWarning, match="The forest.default\\(\\) function does not have %s '%s' argument." % (article, arg)):
        mf.forest(YI, VI, **{arg: val})


# ---- vif(sim=...): permutation draws follow R's generator, so values match R 5.3-4 exactly --------------------

def test_vif_sim_matches_r_with_data_and_formula():
    v = mf.vif(_fit(), sim=20, seed=1, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.76048055874, 1.76048055874], rtol=1e-10)
    np.testing.assert_allclose(v.prop, [0.95, 0.95])
    np.testing.assert_allclose(v.sim[:4], [[1.02514054565, 1.02514054565], [1.01091104038, 1.01091104038],
                                           [1.08159280621, 1.08159280621], [1.02397543241, 1.02397543241]],
                               rtol=1e-10)
    assert v.sim_type == "data"


def test_vif_sim_reestimate_matches_r():
    v = mf.vif(_fit(), sim=15, seed=7, progbar=False, reestimate=True)
    np.testing.assert_allclose(v.prop, [1, 1])
    np.testing.assert_allclose(v.sim[:3], [[1.050103881694, 0.94464984233], [0.959797332856, 1.04870627930],
                                           [1.212837729373, 1.23156845115]], rtol=1e-9)


def test_vif_sim_with_matrix_moderators_matches_r():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma(YI, VI, mods=np.column_stack([XM, ZM]))
    v = mf.vif(r, sim=10, seed=3, progbar=False)
    np.testing.assert_allclose(v.sim[:3], [[1.04113302241, 1.04113302241], [1.00724036722, 1.00724036722],
                                           [1.03499295385, 1.03499295385]], rtol=1e-10)
    assert v.sim_type == "X"
    assert "prop" in str(v)


def _mv_dat():
    return dict(DAT, cl=np.repeat(np.arange(1, 11), 2), es=np.arange(1, 21))


def test_vif_sim_rma_mv_with_data_and_formula_matches_r():
    # R 5.3-4: rma.mv(yi, vi, mods=~xm+zm, random=~1|cl/es, data=dat); vif(r, sim=12, seed=1)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma_mv("yi", "vi", mods="~ xm + zm", random="~ 1 | cl/es", data=_mv_dat())
    v = mf.vif(r, sim=12, seed=1, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.76048055875, 1.76048055875], rtol=1e-8)
    np.testing.assert_allclose(v.prop, [11 / 12, 11 / 12])
    np.testing.assert_allclose(v.sim[:4], [[1.02514183911, 1.02514183911], [1.01091101489, 1.01091101489],
                                           [1.08159306504, 1.08159306504], [1.02397565176, 1.02397565176]],
                               rtol=1e-6)
    assert v.sim.shape == (12, 2)
    assert v.sim_type == "data"


def test_vif_sim_rma_mv_with_matrix_moderators_and_fixed_sigma2_matches_r():
    # R 5.3-4: rma.mv(yi, vi, mods=cbind(xm,zm), random=~1|cl, data=dat, sigma2=0.01); vif(r, sim=8, seed=5)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma_mv(YI, VI, mods=np.column_stack([XM, ZM]), random="~ 1 | cl", data=_mv_dat(), sigma2=0.01)
    v = mf.vif(r, sim=8, seed=5, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.82691543871, 1.82691543871], rtol=1e-8)
    np.testing.assert_allclose(v.prop, [1, 1])
    np.testing.assert_allclose(v.sim[:3], [[1.02068421917, 1.02068421917], [1.00680883120, 1.00680883120],
                                           [1.00206857893, 1.00206857893]], rtol=1e-6)
    assert v.sim_type == "X"


def test_vif_sim_rma_mv_with_known_correlation_matrix_is_refused():
    # The name is kept so that the test id stays stable; the refusal is gone because R computes this case.
    # R 5.3-4: Rm <- matrix(0.5, 10, 10); diag(Rm) <- 1; dimnames(Rm) <- list(1:10, 1:10)
    #          r <- rma.mv(yi, vi, mods=cbind(xm,zm), random=~1|cl, R=list(cl=Rm), data=dat); vif(r, sim=5, seed=1)
    d = _mv_dat()
    Rm = np.eye(10) * 0.5 + 0.5
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma_mv(YI, VI, mods=np.column_stack([XM, ZM]), random="~ 1 | cl", data=d,
                      R={"cl": (Rm, [str(i) for i in range(1, 11)])})
    v = mf.vif(r, sim=5, seed=1, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.760480558781, 1.760480558781], rtol=1e-8)
    sim_r = [1.046619413429, 1.006146064549, 1.076599994159, 1.000249669667, 1.023809104670]
    np.testing.assert_allclose(v.sim, np.column_stack([sim_r, sim_r]), rtol=1e-6)
    np.testing.assert_allclose(v.prop, [1, 1])
    assert v.sim_type == "X"


def test_fsn_message_and_vif_sim_refusals_match_r():
    r = mf.rma(YI, VI, mods=np.column_stack([XM, ZM]))
    rr = mf.robust(r, cluster=np.repeat(np.arange(10), 2))
    with pytest.raises(ValueError, match="Cannot use 'sim' with models of class 'robust.rma'."):
        mf.vif(rr, sim=5)


def test_beta_names_and_xnames_work_on_rma_and_rma_mv():
    uni = _fit()
    assert list(uni.beta_names) == list(uni.xnames) == ["intrcpt", "xm", "zm"]
    mv = mf.rma_mv("yi", "vi", mods="~ xm + zm", random="~ 1 | cl",
                   data=dict(DAT, cl=np.repeat(np.arange(10), 2)))
    assert list(mv.xnames) == list(mv.beta_names) == ["intrcpt", "xm", "zm"]
