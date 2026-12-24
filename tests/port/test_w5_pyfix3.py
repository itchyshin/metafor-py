"""W5 Phase 2 (Python fix lane 3, fits): regression tests with values from R 5.3-4 (R 4.6.0).  Each test fails on the code
before the fixes and passes after.

1 selmodel ptable is NA without steps   2 rma.glmm QMdf/dfs/ddf are numbers   3 btt given as an array of names
4 I2 / H2 for identical yi (FE)         5 rma.mv: V recycled, negative W stops, interaction() in 'random'
6 rma.ls: k = 1, identical yi, H for fixed alpha   7 permutest(rma.ls): coefficient names, exact.iter a double
8 predict(): study numbers as slab      9 regtest() error text quotes   10 selmodel() on other classes
"""
import warnings

import numpy as np
import pytest

import metafor as mf


def _columns(name):
    """Columns of a metadat dataset as arrays: the metadat package if it is installed, else the copy bundled with
    metafor (src/metafor/data, metadat 1.6-0: same values and column types as R's dataset, compared exactly)."""
    try:
        import metadat
    except ImportError:
        return {k: np.asarray(v) for k, v in mf.load_dataset(name).items()}
    return {k: np.asarray(v) for k, v in getattr(metadat, name.replace(".", "_")).items()}


def _bcg():
    import types
    b = types.SimpleNamespace(**_columns("dat.bcg"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d = mf.escalc("RR", ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg)
    return b, np.asarray(d.yi, float), np.asarray(d.vi, float), np.asarray(b.ablat, float) - 33


def _err(f, *a, **k):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f(*a, **k)
        except Exception as e:  # noqa: BLE001
            return str(e)
    return "no error"


def _quiet(f, *a, **k):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **k)


def test_selmodel_ptable_is_na_without_steps():
    b, yi, vi, _ = _bcg()
    s = _quiet(mf.selmodel, _quiet(mf.rma, yi, vi, method="ML"), type="beta")
    assert np.isscalar(s.ptable) and np.isnan(s.ptable)          # R: NA
    s2 = _quiet(mf.selmodel, _quiet(mf.rma, yi, vi, method="ML"), type="stepfun", steps=[0.05, 0.5, 1])
    assert list(s2.ptable.values()) == [0, 2, 11]               # R: data.frame with k = 0 2 11


def test_glmm_qmdf_numbers_and_na_dfs():
    b = _bcg()[0]
    g = _quiet(mf.rma_glmm, ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg, measure="OR", model="CM.AL")
    q = np.asarray(g.QMdf)
    assert q.dtype.kind == "f" and q[0] == 1 and np.isnan(q[1])  # R: c(1, NA)
    assert np.isnan(g.dfs) and np.isnan(g.ddf)
    gt = _quiet(mf.rma_glmm, ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg, measure="OR", model="CM.AL", test="t")
    assert list(np.asarray(gt.QMdf, float)) == [1, 12] and gt.dfs == 12


def test_btt_by_name_array():
    b, yi, vi, ac = _bcg()
    dat = dict(yi=yi, vi=vi, ablatc=ac, alloc=b.alloc)
    r = _quiet(mf.rma, yi="yi", vi="vi", mods="~ablatc+alloc", data=dat, btt=np.array(["alloc"], dtype=object))
    assert list(r.btt) == [3, 4]
    np.testing.assert_allclose(r.QM, 1.28501687444112, rtol=1e-9)
    np.testing.assert_allclose(r.QMp, 0.525971401644021, rtol=1e-9)


def test_I2_identical_yi_fe_is_zero():
    r = _quiet(mf.rma, [0.3] * 4, [0.04] * 4, method="FE")
    assert r.I2 == 0 and r.H2 == 0


def test_mv_V_recycled_and_negative_W():
    b, yi, vi, ac = _bcg()
    dat = dict(yi=yi, vi=vi, trial=np.asarray(b.trial))
    r = _quiet(mf.rma_mv, yi="yi", V=np.array([0.01, 0.02]), random="~ 1 | trial", data=dat)
    np.testing.assert_allclose(np.ravel(r.beta)[0], -0.740196564595466, rtol=1e-5)
    np.testing.assert_allclose(np.ravel(r.sigma2)[0], 0.463684217400535, rtol=1e-4)
    msg = _err(mf.rma_mv, yi="yi", V="vi", W=np.full(13, -1.0), random="~ 1 | trial", data=dat)
    assert msg == ("error in evaluating the argument 'x' in selecting a method for function 'chol2inv': "
                   "the leading minor of order 1 is not positive")


def test_mv_interaction_in_random():
    b, yi, vi, ac = _bcg()
    g1 = np.tile(np.arange(1, 5), 4)[:13]
    g2 = np.repeat(np.arange(1, 4), 5)[:13]
    dat = dict(yi=yi, vi=vi, g1=g1, g2=g2)
    r = _quiet(mf.rma_mv, yi="yi", V="vi", random=["~ 1 | g1", "~ 1 | g2", "~ 1 | interaction(g1, g2)"], data=dat)
    assert list(np.ravel(r.s_nlevels)) == [4, 3, 11]            # R: s.nlevels 4 3 11
    np.testing.assert_allclose(np.ravel(r.beta)[0], -0.633606907561054, rtol=1e-4)


def test_ls_k1_identical_yi_and_fixed_alpha():
    b, yi, vi, ac = _bcg()
    r = _quiet(mf.rma, np.array([0.3]), np.array([0.04]), scale="~1")      # R fits (warning: invert the Hessian)
    np.testing.assert_allclose(np.ravel(r.alpha)[0], -10000.0)
    assert r.tau2 == 0 and np.isclose(np.ravel(r.beta)[0], 0.3)
    msg = _err(mf.rma, yi=np.full(4, 0.3), vi=np.full(4, 0.04), scale="~x", data=dict(x=np.arange(1., 5)))
    assert msg == "singular matrix 'a' in solve"
    f = _quiet(mf.rma, yi="yi", vi="vi", scale="~ablatc", alpha=[-1.0, 0.03], data=dict(yi=yi, vi=vi, ablatc=ac))
    assert np.isscalar(f.H) and np.isnan(f.H)                    # R: NA


def test_permutest_ls_names_and_exact_iter_double():
    b, yi, vi, ac = _bcg()
    dat = dict(yi=yi, vi=vi, ablatc=ac)
    fit = _quiet(mf.rma, yi="yi", vi="vi", mods="~ablatc", scale="~ablatc", data=dat)
    pt = _quiet(mf.permutest, fit, iter=30, seed=21)
    txt = mf.render_permutest(pt)
    assert "intrcpt" in txt and "ablatc" in txt and "X1 " not in txt
    big = _quiet(mf.rma, yi=np.arange(30, dtype=float) / 30, vi=np.full(30, 0.04), mods=np.arange(30.).reshape(-1, 1))
    assert isinstance(_quiet(mf.permutest, big, iter=10, seed=1).exact_iter, float)


def test_predict_slab_is_numeric_without_slab():
    b, yi, vi, ac = _bcg()
    r = _quiet(mf.rma, yi, vi, mods=ac.reshape(-1, 1))
    p = _quiet(mf.predict, r)
    assert np.asarray(p.slab).dtype.kind in "iuf"
    assert list(np.asarray(p.slab, float)) == list(range(1, 14))


def test_regtest_and_selmodel_error_texts():
    b, yi, vi, ac = _bcg()
    r = _quiet(mf.rma, yi, vi, mods=ac.reshape(-1, 1))
    assert _err(mf.regtest, r, model="zz") == "'arg' should be one of “lm”, “rma”"
    mv = _quiet(mf.rma_mv, yi="yi", V="vi", random="~ 1 | trial", data=dict(yi=yi, vi=vi, trial=np.asarray(b.trial)))
    assert _err(mf.selmodel, mv, type="beta") == (
        "no applicable method for 'selmodel' applied to an object of class \"c('rma.mv', 'rma')\"")
    ls = _quiet(mf.rma, yi, vi, scale=ac.reshape(-1, 1))
    assert _err(mf.selmodel, ls, type="beta") == 'Method not available for objects of class "rma.ls".'
