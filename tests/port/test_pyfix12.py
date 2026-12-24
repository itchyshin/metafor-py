# SPDX-License-Identifier: GPL-2.0-or-later
"""Findings of the defect sweep (SWEEP-FINAL.md, Python items), pinned by fresh R output (metafor 5.3-4); oracle
oracle_pyfix12/pyfix12.json, made by oracle_pyfix12/make_pyfix12.R.

1. PY-1: predict(newmods=) with names (pandas DataFrame or RArray = R's matrix with column names, pandas Series =
   R's named vector) is matched to the model terms by name, for rma_uni, rma_mv and location-scale fits; it was
   used by position (wrong predictions, no warning).  Names are ignored for a single moderator, as in R.  Also
   rma_mv with a dict (was a TypeError) and matreg with a named DataFrame / Series.
2. PY-2: escalc() from raw data reads a NaN input (and a pandas missing value) as R's NA, so the value of the pair
   that can still be computed is kept (MC with a missing ri: yi kept, vi NA); it was wiped as for R's NaN.
3. PY-3, PY-9, PY-10: robust() has no method for rma_mh / rma_peto / rma_glmm; regtest / trimfill / fsn and
   residuals(type="rstandard"/"rstudent") refuse robust fits; residuals(type="rstandard"/"rstudent"),
   vcov(type="resid") and the bias tests refuse selection-model fits with R's texts; ranktest() of an rma_glmm
   fit works; trimfill / hc of an rma_glmm fit give R's "no applicable method".
4. PY-4, PY-5: selmodel() of a non-ML input (refitted with ML) keeps the coefficient names (was c1, c2) and the
   sample sizes (prec="ninv" / "sqrtninv" failed).
5. PY-6: selmodel(subset=) takes study numbers, a logical of length k.all (ML input) or k (refitted input), or a
   variable name of the data, with R's errors.
"""
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402
from metafor.reshape import _wrap  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix12", "pyfix12.json")) as fh:
    O = json.load(fh)


def _a(v):
    return np.array([np.nan if x is None else x for x in np.atleast_1d(v)], dtype=float)


_B = mf.load_dataset("dat.bcg")
_E = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_B)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    FITS = {"uni": mf.rma("yi", "vi", mods="~ ablat + year", data=_E),
            "mv": mf.rma_mv("yi", "vi", mods="~ ablat + year", random="~ 1 | trial", data=_E),
            "ls": mf.rma("yi", "vi", mods="~ ablat + year", scale="~ ablat", data=_E)}


def _df(cols, vals):
    return pd.DataFrame(dict(zip(cols, vals)), columns=cols)


def _ra(cols, vals):
    return _wrap(np.column_stack(vals).astype(float), [None, cols])


Y, A = [1948, 1977], [44, 13]
NEWMODS = {   # R input name -> Python inputs that carry the same names
    "mat_rev": [_df(["year", "ablat"], [Y, A]), _ra(["year", "ablat"], [Y, A])],
    "mat_ord": [_df(["ablat", "year"], [A, Y]), _ra(["ablat", "year"], [A, Y])],
    "mat_abbr": [_df(["yea", "abl"], [Y, A]), _ra(["yea", "abl"], [Y, A])],
    "mat_none": [np.column_stack([Y, A]), pd.DataFrame(np.column_stack([Y, A]))],
    "mat_bad": [_df(["year", "foo"], [Y, A]), _ra(["year", "foo"], [Y, A])],
    "mat_one": [_df(["year"], [Y]), _ra(["year"], [Y])],
    "mat_int": [_df(["intrcpt", "year", "ablat"], [[1, 1], Y, A])],
    "row_rev": [_df(["year", "ablat"], [[1948], [44]])],
    "vec_rev": [pd.Series({"year": 1948, "ablat": 44}), _wrap(np.array([1948.0, 44.0]), [["year", "ablat"]])],
    "vec_none": [np.array([1948, 44]), pd.Series([1948, 44])],
}
PC = [(f, n, i, ni) for f in FITS for n in NEWMODS for i in range(len(NEWMODS[n])) for ni in ("", "_noint")]


@pytest.mark.parametrize("f,n,i,ni", PC, ids=["%s-%s-%d%s" % c for c in PC])
def test_predict_named_newmods(f, n, i, ni):
    ref = O["pred"]["%s_%s%s" % (f, n, ni)]
    kw = dict(intercept=False) if ni else {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if "error" in ref:
            with pytest.raises(ValueError) as e:
                mf.predict(FITS[f], newmods=NEWMODS[n][i], **kw)
            assert str(e.value) == ref["error"]
            return
        res = mf.predict(FITS[f], newmods=NEWMODS[n][i], **kw)
    # rma_mv and rma.ls fits with the uncentred 'year' agree with R to about 2e-5 relative in the coefficients (optimizer
    # end points); an absolute 1e-3 still tells a name match (-1.06) from a positional one (-58.03)
    tol = dict(rtol=1e-7) if f == "uni" else dict(rtol=0, atol=1e-3)
    for key in ("pred", "se", "ci_lb", "ci_ub"):
        np.testing.assert_allclose(_a(getattr(res, key)), _a(ref[key]), err_msg=key, **tol)


@pytest.mark.parametrize("n", ["single_vec", "single_mat"])
def test_predict_names_ignored_single_moderator(n):
    fit = mf.rma("yi", "vi", mods="~ ablat", data=_E)
    new = pd.Series({"a": 10, "b": 50}) if n == "single_vec" else _df(["foo"], [[10, 50]])
    np.testing.assert_allclose(mf.predict(fit, newmods=new).pred, O["pred"][n]["pred"], rtol=1e-7)


def test_predict_mv_dict():
    res = mf.predict(FITS["mv"], newmods={"year": Y, "ablat": A})
    np.testing.assert_allclose(res.pred, O["pred"]["mv_mat_rev"]["pred"], rtol=1e-5)


# 2. PY-2: escalc() from raw data reads a NaN input (and a pandas missing value) as R's NA
ESC = [k for k in O["esc"]]


def _esc_call(key, frame):
    g, m, a = key.split("_", 2)
    rows = O["esc_data"][g]   # R data frame as JSON records
    d0 = {c: [r[c] for r in rows] for c in rows[0]}
    args = list(d0) if m not in ("PCOR", "ZPCOR") else ["ti", "ni", "mi"]
    cols = {c: _a(d0[c]) for c in args}
    if a != "none":
        cols[a][1] = np.nan
    data = pd.DataFrame(cols) if frame else cols
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.escalc(m, data=data, **{c: c for c in args})


@pytest.mark.parametrize("frame", [False, True], ids=["dict", "pandas"])
@pytest.mark.parametrize("key", ESC)
def test_escalc_nan_input_is_na(key, frame):
    ref = O["esc"][key]
    res = _esc_call(key, frame)
    for nm in ("yi", "vi"):
        got, exp = np.asarray(res[nm], dtype=float), _a(ref[nm])
        assert np.array_equal(np.isnan(got), np.isnan(exp)), (nm, got, exp)
        np.testing.assert_allclose(got, exp, rtol=1e-10, equal_nan=True)


# 3. PY-3, PY-9, PY-10: class guards as in R (robust on rma_mh / rma_peto / rma_glmm; bias tests and residual
#    diagnostics on robust and selection-model fits) and ranktest() of an rma_glmm fit
def _guard_objects():
    kw = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_B)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        o = dict(mh=mf.rma_mh(measure="OR", **kw), pe=mf.rma_peto(**kw), gl=mf.rma_glmm(measure="OR", **kw))
        r0 = mf.rma("yi", "vi", data=_E)
        o["rb"] = mf.robust(r0, cluster=_E["trial"])
        o["rbm"] = mf.robust(mf.rma_mv("yi", "vi", random="~ 1 | trial", data=_E), cluster=_E["trial"])
        o["sm"] = mf.selmodel(mf.rma("yi", "vi", data=_E, method="ML"), type="stepfun", steps=0.05)
    return o


GO = _guard_objects()
_C13 = np.arange(1, 14)
GCALLS = {
    "robust_mh": lambda o: mf.robust(o["mh"], cluster=_C13),
    "robust_pe": lambda o: mf.robust(o["pe"], cluster=_C13),
    "robust_gl": lambda o: mf.robust(o["gl"], cluster=_C13),
    "rb_regtest": lambda o: mf.regtest(o["rb"]).zval,
    "rb_trimfill": lambda o: mf.trimfill(o["rb"]).k0,
    "rb_fsn": lambda o: mf.fsn(o["rb"]).fsnum,
    "rb_ranktest": lambda o: [mf.ranktest(o["rb"]).tau, mf.ranktest(o["rb"]).pval],
    "rb_res_rstandard": lambda o: mf.residuals(o["rb"], type="rstandard"),
    "rb_res_rstudent": lambda o: mf.residuals(o["rb"], type="rstudent"),
    "rb_res_pearson": lambda o: mf.residuals(o["rb"], type="pearson"),
    "rb_vcov_resid": lambda o: mf.vcov(o["rb"], type="resid"),
    "rbm_res_rstandard": lambda o: mf.residuals(o["rbm"], type="rstandard"),
    "rbm_res_rstudent": lambda o: mf.residuals(o["rbm"], type="rstudent"),
    "rbm_vcov_resid": lambda o: mf.vcov(o["rbm"], type="resid"),
    "sm_res_rstandard": lambda o: mf.residuals(o["sm"], type="rstandard"),
    "sm_res_rstudent": lambda o: mf.residuals(o["sm"], type="rstudent"),
    "sm_vcov_resid": lambda o: mf.vcov(o["sm"], type="resid"),
    "sm_res_pearson": lambda o: mf.residuals(o["sm"], type="pearson"),
    "sm_regtest": lambda o: mf.regtest(o["sm"]).zval,
    "sm_trimfill": lambda o: mf.trimfill(o["sm"]).k0,
    "sm_fsn": lambda o: mf.fsn(o["sm"]).fsnum,
    "gl_ranktest": lambda o: [mf.ranktest(o["gl"]).tau, mf.ranktest(o["gl"]).pval],
    "gl_regtest": lambda o: mf.regtest(o["gl"]).zval,
    "gl_trimfill": lambda o: mf.trimfill(o["gl"]).k0,
    "gl_fsn": lambda o: mf.fsn(o["gl"]).fsnum,
    "gl_hc": lambda o: mf.hc(o["gl"]).beta,
}


@pytest.mark.parametrize("key", list(GCALLS))
def test_class_guards(key):
    ref = O["guard"][key]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if "error" in ref:
            with pytest.raises((ValueError, TypeError)) as e:
                GCALLS[key](GO)
            assert str(e.value) == ref["error"]
            return
        got = np.ravel(np.asarray(GCALLS[key](GO), dtype=float))
    np.testing.assert_allclose(got, _a(ref["value"]), rtol=1e-6)


# 4. PY-4, PY-5: selmodel() of a non-ML input keeps the coefficient names and the sample sizes of the input model
def _sel(fit, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.selmodel(fit, **kw)


def test_selmodel_refit_names_bcg():
    ref = O["sel"]["names_bcg"]
    s = _sel(mf.rma("yi", "vi", mods="~ ablat + year", data=_E), type="stepfun", steps=0.05)
    assert list(s.X_names) == ref["names"]
    assert "ablat " in str(s) and "c1 " not in str(s)
    np.testing.assert_allclose(np.ravel(s.beta), ref["beta"], rtol=1e-4)


def test_selmodel_refit_names_bd():
    ref = O["sel"]["names_bd"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma("yi", "vi", mods="~ length", data=mf.load_dataset("dat.bangertdrowns2004"))
    s = _sel(fit, type="power")
    assert list(s.X_names) == ref["names"]
    np.testing.assert_allclose(np.ravel(s.beta), ref["beta"], rtol=1e-4)
    np.testing.assert_allclose(np.ravel(s.delta), _a(ref["delta"]), rtol=1e-4)


SP = [(t, p) for t in ("power", "halfnorm", "negexp", "logistic", "beta") for p in ("ninv", "sqrtninv")]


@pytest.mark.parametrize("t,p", SP, ids=["%s-%s" % c for c in SP])
def test_selmodel_prec_ni_after_refit(t, p):
    ref = O["sel"]["prec_%s_%s" % (t, p)]
    s = _sel(mf.rma("yi", "vi", data=_E), type=t, prec=p)   # REML input, refitted with ML
    np.testing.assert_allclose(np.ravel(s.delta), _a(ref["delta"]), rtol=1e-3, atol=1e-6)
    np.testing.assert_allclose(np.ravel(s.beta), _a(ref["beta"]), rtol=1e-5)


# 5. PY-6: selmodel(subset=) as in R: study numbers, a logical of length k.all (ML input) or k (non-ML input,
#    refitted without data), or the name of a variable of the data (ML input only)
_BD = mf.load_dataset("dat.bangertdrowns2004").copy()
_BD["hi"] = _BD["grade"] > 2
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    _R1 = mf.rma("yi", "vi", mods="~ length", data=_BD)
    _R2 = mf.rma("yi", "vi", mods="~ length", data=_BD, method="ML")
_HI = np.asarray(_BD["hi"], dtype=bool)
SUB = {"ml_mask": (_R2, _HI), "ml_idx": (_R2, np.arange(1, 31)), "ml_neg": (_R2, -np.arange(1, 9)),
       "ml_name": (_R2, "hi"), "ml_maskk": (_R2, _HI[np.asarray(_R2.not_na, bool)]),
       "reml_mask": (_R1, _HI), "reml_maskk": (_R1, _HI[np.asarray(_R1.not_na, bool)]),
       "reml_idx": (_R1, np.arange(1, 31)), "reml_name": (_R1, "hi"), "reml_big": (_R1, [1, 47])}


@pytest.mark.parametrize("key", list(SUB))
def test_selmodel_subset(key):
    ref = O["selsub"][key]
    fit, sub = SUB[key]
    if "error" in ref:
        with pytest.raises(ValueError) as e:
            _sel(fit, type="power", subset=sub)
        assert str(e.value) == ref["error"]
        return
    s = _sel(fit, type="power", subset=sub)
    assert (s.k0, s.k1) == (ref["k0"], ref["k1"])
    np.testing.assert_allclose(s.ll, ref["ll"], rtol=1e-6)
    np.testing.assert_allclose(np.ravel(s.beta), ref["beta"], rtol=1e-4, atol=1e-6)
    np.testing.assert_allclose(np.ravel(s.delta), _a(ref["delta"]), rtol=1e-4)


@pytest.mark.parametrize("key", ["matreg_rev", "matreg_vec_rev"])
def test_predict_matreg_named(key):
    mt = mf.matreg(y=1, x=[2, 3], R=np.array([[1, .4, .3], [.4, 1, .2], [.3, .2, 1]]), n=200)
    new = _df(["x3", "x2"], [[2.0], [1.0]]) if key == "matreg_rev" else pd.Series({"x3": 2.0, "x2": 1.0})
    np.testing.assert_allclose(mf.predict(mt, newmods=new).pred, O["pred"][key]["pred"], rtol=1e-10)
