# SPDX-License-Identifier: GPL-2.0-or-later
"""Class dispatch of the R-named generics against R 5.3-4: tests/port/oracle_tr/pyb_dispatch.json,
written by make_pyb_dispatch.R on simulated data.

Every call goes through the public name a user types (``metafor.confint``, ``metafor.predict``, ``metafor.coef``,
...), never through the class-specific implementation.

Tolerances (stated, not loosened from the existing tests of the same methods):
* RTOL = 1e-8 for closed-form results of a fitted model (matreg, coefficient extractors given the same fit).
* MV_RTOL = 1e-6 for rma.mv results: the variance components come from an iterative optimiser and agree with R to
  about 1e-7 (test_tr_confint_rma_mv.py uses 1e-7 for Wald and 1e-6 for profile bounds).
* CI_ATOL = 1e-4 for profile CI bounds of selection models (R's uniroot tolerance; test_tr_selmodel_confint_plot.py).
* GLMM_RTOL = 1e-5 for rma.glmm results (lme4-style Laplace/AGQ optimiser; test_glmm.py).
Printed text is compared exactly.
"""
import json
import os
import warnings

import numpy as np

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_tr", "pyb_dispatch.json")) as fh:
    O = json.load(fh)

RTOL = 1e-8
MV_RTOL = 1e-6
CI_ATOL = 1e-4
GLMM_RTOL = 1e-5

D = {k: np.array([r[k] for r in O["data"]], dtype=float) for k in O["data"][0]}
_FITS = {}


def num(v):
    return np.atleast_1d(np.array([np.nan if z is None else z for z in np.ravel(np.array(v, dtype=object))],
                                  dtype=float)).reshape(np.shape(v) if np.ndim(v) else (1,))


def close(got, want, rtol, atol=1e-12):
    np.testing.assert_allclose(np.asarray(got, dtype=float).reshape(np.shape(num(want))), num(want), rtol=rtol,
                               atol=atol)


def fits():
    if not _FITS:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _FITS["uni"] = mf.rma("yi", "vi", mods="~ x1", data=D)
            _FITS["mv"] = mf.rma_mv("yi", "vi", mods="~ x1", random="~ 1 | study/es", data=D)
            _FITS["rmv"] = mf.robust(_FITS["mv"], cluster=D["study"])
            _FITS["sel"] = mf.selmodel(mf.rma("yi", "vi", data=D), type="stepfun", steps=0.05)
            _FITS["glmm"] = mf.rma_glmm(measure="PLO", xi="xi", ni="ni", data=D)
    return _FITS


def raises(fn, msg):
    try:
        fn()
    except (TypeError, ValueError) as e:
        assert str(e) == msg, (str(e), msg)
        return
    raise AssertionError("no error; R: %s" % msg)


# ---------------------------------------------------------------- P0: confint() on a selection model

def test_confint_selmodel():
    """confint(sel) gives the profile CIs of tau^2 and delta (it used to print the unadjusted model's CI)."""
    ci = mf.confint(fits()["sel"])
    r = O["confint_sel"]
    tau2 = np.ravel(ci.parts[0].random)[:3]
    delta = np.ravel(ci.parts[1].random)[:3]
    np.testing.assert_allclose(tau2, num(r["tau2"]), atol=CI_ATOL, rtol=0)
    np.testing.assert_allclose(delta, num(r["delta"]), atol=CI_ATOL, rtol=0)
    assert str(ci) == r["text"], (str(ci), r["text"])


def test_coef_vcov_selmodel():
    s = fits()["sel"]
    c = mf.coef(s)
    close(list(c["beta"].values()), O["coef_sel"]["beta"], 1e-6)
    close(list(c["delta"].values()), O["coef_sel"]["delta"], 1e-6)
    assert list(c["delta"]) == O["coef_sel"]["delta_names"]
    close(mf.vcov(s, type="delta"), O["vcov_sel_delta"], 1e-4)


# ---------------------------------------------------------------- P0: predict() on rma.mv forwards transf etc.

def test_predict_mv_transf_exp():
    p = mf.predict(fits()["mv"], transf=np.exp)
    r = O["pred_mv_exp"]
    for k in ("pred", "ci.lb", "ci.ub", "pi.lb", "pi.ub"):
        close(p[k], r[k], MV_RTOL)
    assert np.all(np.isnan(p.se)) and all(v is None for v in r["se"])
    assert str(p) == r["text"], (str(p), r["text"])


def test_predict_mv_newmods_digits():
    p = mf.predict(fits()["mv"], newmods=[-1, 0, 1], transf=np.exp, digits=3)
    r = O["pred_mv_new"]
    for k in ("pred", "ci.lb", "ci.ub", "pi.lb", "pi.ub"):
        close(p[k], r[k], MV_RTOL)
    assert str(p) == r["text"], (str(p), r["text"])


def test_predict_mv_vcov():
    p = mf.predict(fits()["mv"], newmods=[-1, 1], vcov=True)
    close(p.pred.pred, O["pred_mv_vcov"]["pred"], MV_RTOL)
    close(p.vcov, O["pred_mv_vcov"]["vcov"], MV_RTOL)


def test_predict_mv_int_transf():
    mv = fits()["mv"]
    # R sets no default targs for rma.mv fits, so the integral transformation needs tau2 given
    raises(lambda: mf.predict(mv, newmods=0, transf=mf.transf_exp_int), O["pred_mv_int_err"])
    p = mf.predict(mv, newmods=0, transf=mf.transf_exp_int, targs={"tau2": float(np.sum(mv.sigma2))})
    close(p.pred, O["pred_mv_int"]["pred"], MV_RTOL)
    # R drops the prediction interval for the integral transformations
    names = [k.replace("_", ".") for k in p.keys()]
    assert "pi.lb" not in names and "pi.lb" not in O["pred_mv_int"]["names"]


# ---------------------------------------------------------------- generics on rma.mv and robust rma.mv

def test_mv_extractors():
    mv, r = fits()["mv"], O["mv"]
    c = mf.coef(mv)
    close(list(c.values()), r["coef"], MV_RTOL)
    assert list(c) == r["coef_names"]
    close(mf.vcov(mv), r["vcov"], MV_RTOL)
    close(mf.vcov(mv, type="fitted"), r["vcov_fitted"], MV_RTOL)
    close(mf.vcov(mv, type="resid"), r["vcov_resid"], MV_RTOL, atol=1e-10)
    close(list(mf.residuals(mv).values()), r["resid"], MV_RTOL)
    close(list(mf.residuals(mv, type="pearson").values()), r["resid_pearson"], MV_RTOL)
    close(list(mf.weights(mv).values()), r["weights"], MV_RTOL)
    close(mf.ranef(mv)["study"]["intrcpt"], r["ranef_study"], MV_RTOL, atol=1e-9)
    a = mf.anova(mv, btt=2)
    close(a.QM, r["anova_QM"], MV_RTOL)
    close(a.QMp, r["anova_QMp"], MV_RTOL)
    close(mf.logLik(mv), r["logLik"], MV_RTOL)
    close(mf.AIC(mv), r["AIC"], MV_RTOL)
    assert mf.nobs(mv) == r["nobs"]
    close(mf.model_matrix(mv), r["model_matrix"], RTOL)


def test_mv_confint_sigma2():
    ci = mf.confint(fits()["mv"], sigma2=1)
    np.testing.assert_allclose(np.ravel(ci.random)[:3], num(O["mv"]["confint_sigma2_1"]), rtol=1e-6, atol=1e-7)


def test_robust_mv():
    rmv, r = fits()["rmv"], O["rmv"]
    close(list(mf.coef(rmv).values()), r["coef"], MV_RTOL)
    close(mf.vcov(rmv), r["vcov"], MV_RTOL)
    a = mf.anova(rmv, btt=2)
    close(a.QM, r["anova_QM"], MV_RTOL)
    close(a.QMp, r["anova_QMp"], MV_RTOL)
    close(list(mf.weights(rmv).values()), r["weights"], MV_RTOL)
    raises(lambda: mf.vcov(rmv, type="resid"), r["vcov_resid_err"])
    raises(lambda: mf.rstudent(rmv), r["rstudent_err"])
    raises(lambda: mf.blup(rmv), r["blup_err"].replace("\"c('robust.rma', 'rma', 'rma.mv')\"",
                                                         "\"c('robust.rma', 'rma', 'rma.mv')\""))


# ---------------------------------------------------------------- generics on rma.glmm

def test_glmm_generics():
    g, r = fits()["glmm"], O["glmm"]
    close(list(mf.coef(g).values()), r["coef"], GLMM_RTOL)
    close(mf.vcov(g), r["vcov"], GLMM_RTOL)
    close(mf.fitted(g), r["fitted"], GLMM_RTOL)
    close(mf.residuals(g), r["resid"], GLMM_RTOL)
    p = mf.predict(g, transf=mf.transf_ilogit)
    close(p.pred, r["pred"], GLMM_RTOL)
    close(p.ci_lb, r["pred_ci.lb"], GLMM_RTOL)
    close(p.pi_ub, r["pred_pi.ub"], GLMM_RTOL)
    for nm, fn in (("logLik", mf.logLik), ("deviance", mf.deviance), ("AIC", mf.AIC), ("BIC", mf.BIC)):
        close(fn(g), r[nm], GLMM_RTOL)
    assert mf.nobs(g) == r["nobs"] and mf.df_residual(g) == r["df.residual"]
    fs = mf.fitstats(g)
    close(list(fs["ML"].values()), r["fitstats"], GLMM_RTOL)
    raises(lambda: mf.weights(g), r["weights_err"])
    raises(lambda: mf.confint(g), r["confint_err"])
    raises(lambda: mf.ranef(g), r["ranef_err"])


def test_selmodel_refusals():
    s = fits()["sel"]
    raises(lambda: mf.weights(s), O["sel_err"]["weights"])
    raises(lambda: mf.ranef(s), O["sel_err"]["ranef"])
    raises(lambda: mf.rstudent(s), O["sel_err"]["rstudent"])


# ---------------------------------------------------------------- matreg generics

def test_matreg_generics():
    r = O["matreg"]
    R = (num(r["R"]), ["y", "a", "b"])
    mt = mf.matreg(y=1, x=[2, 3], R=R, n=200)
    c = mf.coef(mt)
    close(list(c.values()), r["coef"], RTOL)
    assert list(c) == r["coef_names"]
    close(mf.vcov(mt), r["vcov"], RTOL)
    close(mf.confint(mt).tab, r["confint"], RTOL)
    p = mf.predict(mt, newmods=[0.5, -0.5])
    close(p.pred, r["pred"], RTOL)
    close(p.ci_lb, r["pred_ci.lb"], RTOL)
    close(mf.logLik(mt), r["logLik"], RTOL)
    close(mf.logLik(mt, REML=True), r["logLik_reml"], RTOL)
    close(mf.AIC(mt), r["AIC"], RTOL)
    close(mf.BIC(mt), r["BIC"], RTOL)
    close(mf.sigma(mt), r["sigma"], RTOL)
    close(mf.sigma(mt, REML=False), r["sigma_ml"], RTOL)
    mz = mf.matreg(y=1, x=[2, 3], R=R, V=num(r["V"]))
    close(list(mf.coef(mz).values()), r["z_coef"], RTOL)
    close(mf.confint(mz).tab, r["z_confint"], RTOL)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        assert mf.logLik(mz) is None
    assert "Cannot compute log-likelihood for this type of model object." in str(w[-1].message)


# ---------------------------------------------------------------- update() / formula() on a plain fit

def test_update_and_formula():
    u = fits()["uni"]
    r = O["update"]
    u2 = mf.update(u, mods="~ 1")
    close(list(mf.coef(u2).values()), r["beta_u2"], 1e-6)
    close(u2.tau2, r["tau2_u2"], 1e-6)
    u3 = mf.update(u, "~ . - x1")
    close(list(mf.coef(u3).values()), r["beta_u3"], 1e-6)
    assert mf.formula(u) == r["formula"]
    close(list(mf.coef(mf.update(u, method="ML")).values()), r["method_ml"], 1e-6)


# ---------------------------------------------------------------- profile() on selmodel, permutest() on rma.ls

def test_profile_selmodel():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ps = mf.profile(fits()["sel"], delta=2, steps=5, plot=False, progbar=False)
    close(ps["delta"], O["profile_sel"]["delta"], 1e-6)
    close(ps["ll"], O["profile_sel"]["ll"], 1e-6)


def test_permutest_ls():
    idx = slice(18, 24)
    d6 = {k: v[idx] for k, v in D.items()}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ls6 = mf.rma("yi", "vi", scale="~ x1", data=d6)
        p = mf.permutest(ls6, exact=True)
    close(p.pval, O["permutest_ls"]["pval"], 1e-10)
    close(p.pval_alpha, O["permutest_ls"]["pval_alpha"], 1e-10)


if __name__ == "__main__":
    import sys
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try:
                f()
                print("ok  ", n)
            except Exception as e:  # noqa
                fails += 1
                print("FAIL", n, "->", str(e)[:800])
    sys.exit(1 if fails else 0)
