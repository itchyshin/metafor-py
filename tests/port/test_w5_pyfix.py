"""W5 Phase 2 (Python fix lane): regression tests with values from R 5.3-4 (R 4.6.0, written out by /tmp/exp.R in the
lane; the numbers below are what R printed).  Each test fails on the code before the fixes and passes after.

1. sigma() for rma.uni and rma.ls          2. hettest() with k = 2              3. matreg() level / F / error text
4. na.action argument disregarded (R)     5. vcov(type = "obs"/"fitted"/"resid") under na.exclude
7. rma.mh print, all studies double-zero  8. different-length data vectors     9. ranef()/blup() on rma.mh / rma.peto
10. rma.mv with an unnamed distance matrix as 'dist'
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


def _raw():
    import types
    return types.SimpleNamespace(**_columns("dat.bcg"))


def _bcg():
    b = _raw()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return b, mf.escalc("RR", ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg)


def _err(f, *a, **k):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f(*a, **k)
        except Exception as e:  # noqa: BLE001
            return str(e)
    return "no error"


# ---- 1. sigma() ------------------------------------------------------------------------------------------------------
def test_sigma_uni_and_ls():
    b, d = _bcg()
    yi, vi, ablat = np.asarray(d.yi, float), np.asarray(d.vi, float), np.asarray(b.ablat, float)
    X = np.column_stack([np.ones(13), ablat])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        np.testing.assert_allclose(mf.sigma(mf.rma(yi, vi)), 1.42608855589299, rtol=1e-8)
        np.testing.assert_allclose(mf.sigma(mf.rma(yi, vi, method="FE")), 3.56175294017769, rtol=1e-8)
        np.testing.assert_allclose(mf.sigma(mf.rma(yi, vi, mods=X[:, 1:], method="ML")), 1.57125310051796, rtol=1e-6)
        np.testing.assert_allclose(mf.sigma(mf.rma(yi, vi, mods=X[:, 1:], scale=X)), 1.21260635336666, rtol=1e-6)


# ---- 2. hettest, k = 2 -----------------------------------------------------------------------------------------------
def test_hettest_k2_score():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.hettest([0.2, 0.5], vi=[0.04, 0.09], test="score", boot=False, progbar=False)
    np.testing.assert_allclose(np.ravel(r.statistic)[0], 0.0508505917159768, rtol=1e-10)


# ---- 3. matreg -------------------------------------------------------------------------------------------------------
RC = np.array([[1, .3, .2], [.3, 1, .4], [.2, .4, 1.]])
NM = ["y", "x1", "x2"]


def test_matreg_level_checked():
    assert _err(mf.matreg, y="y", x="x1", R=(RC[:2, :2], NM[:2]), n=100, level=190) == \
        "Argument 'level' must be between 0 and 100."


def test_matreg_F_is_named_triple():
    m = mf.matreg(y="y", x=["x1", "x2"], R=(RC, NM), n=100)
    F = m["F"]
    assert list(F.keys()) == ["value", "df1", "df2"]
    np.testing.assert_allclose(np.asarray(F), [5.30079155672823, 2, 98], rtol=1e-10)


def test_matreg_missing_y_text():
    assert _err(mf.matreg, x="x1", R=(RC[:2, :2], NM[:2]), n=100) == 'argument "y" is missing, with no default'


# ---- 4. na.action as an argument is disregarded ---------------------------------------------------------------------
def test_na_action_argument_disregarded_with_warning():
    b, d = _bcg()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.rma(np.asarray(d.yi, float), np.asarray(d.vi, float), na_action="na.omit")
    assert "Extra argument ('na.action') disregarded." in [str(x.message) for x in w]


# ---- 5. vcov under na.exclude -----------------------------------------------------------------------------------------
@pytest.mark.parametrize("typ", ["obs", "fitted", "resid"])
def test_vcov_pads_under_na_exclude(typ):
    b, d = _bcg()
    yi, vi = np.asarray(d.yi, float), np.asarray(d.vi, float)
    yi[[2, 6]] = np.nan
    old = mf.set_na_action("na.exclude")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            f = mf.rma(yi, vi)
            M = np.asarray(mf.vcov(f, type=typ), float)
    finally:
        mf.set_na_action(old)
    assert M.shape == (13, 13) and int(np.isnan(M).sum()) == 48
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert np.asarray(mf.vcov(mf.rma(yi, vi), type=typ)).shape == (11, 11)


# ---- 7. rma.mh print, every study double-zero -------------------------------------------------------------------------
def test_mh_print_all_double_zero():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        x = mf.rma_mh(ai=[0, 0, 0], bi=[5, 6, 7], ci=[0, 0, 0], di=[5, 5, 5], measure="OR", drop00=False, to="none")
    txt = str(x) if not hasattr(x, "format") else x.format()
    assert "Cochran-Mantel-Haenszel Test:    CMH = NA, df = 1, p-val = NA" in txt
    assert "Tarone's Test for Heterogeneity: X^2 = NA, df = -1, p-val = NA" in txt


# ---- 8. different-length vectors --------------------------------------------------------------------------------------
@pytest.mark.parametrize("fn", ["rma_mh", "rma_peto"])
def test_different_length_text(fn):
    assert _err(getattr(mf, fn), ai=[1, 2, 3], bi=[5, 6], ci=[1, 2, 3], di=[5, 5, 5]) == \
        "Supplied data vectors are not all of the same length."


# ---- 9. ranef / blup on rma.mh and rma.peto ----------------------------------------------------------------------------
def test_ranef_blup_mh_peto_text():
    b = _raw()
    x = mf.rma_mh(ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg)
    y = mf.rma_peto(ai=b.tpos, bi=b.tneg, ci=b.cpos, di=b.cneg)
    assert _err(mf.ranef, x) == "no applicable method for 'ranef' applied to an object of class \"c('rma.mh', 'rma')\""
    assert _err(mf.blup, y) == "no applicable method for 'blup' applied to an object of class \"c('rma.peto', 'rma')\""


# ---- 10. rma.mv, unnamed distance matrix --------------------------------------------------------------------------------
def test_mv_unnamed_dist_matrix():
    rng = np.random.default_rng(1)
    n = 12
    px, py = rng.uniform(0, 10, n), rng.uniform(0, 10, n)
    D = np.sqrt((px[:, None] - px[None, :]) ** 2 + (py[:, None] - py[None, :]) ** 2)
    dat = dict(yi=0.4 + rng.normal(0, .2, n), vi=rng.uniform(.02, .08, n), grp=np.ones(n, int), pid=np.arange(1, n + 1))
    assert _err(mf.rma_mv, dat["yi"], dat["vi"], random="~ pid | grp", struct="SPEXP", dist=[D], data=dat) == \
        "There are levels in 'pid' for which there are no matching rows/columns in the corresponding 'dist' matrix."


# ---- names (fitted / residuals of rma.uni are named by the study labels, as in R) ----------------------------------------
def test_fitted_residuals_named_by_slab():
    b, d = _bcg()
    f = mf.rma(np.asarray(d.yi, float), np.asarray(d.vi, float), slab=["s%d" % i for i in range(1, 14)])
    for v in (mf.fitted(f), mf.residuals(f)):
        assert list(v.keys()) == ["s%d" % i for i in range(1, 14)]
        assert np.asarray(v).shape == (13,)
        np.testing.assert_allclose(v[0], v["s1"])
