# SPDX-License-Identifier: GPL-2.0-or-later
"""Work package 7 of planning/w5/PARITY-PLAN.md: differences from R that were faults of the port, now fixed in src.

The R results written into this file were read from metafor 5.3-4 (R 4.6.0, arm64 macOS) on 2026-12-04 with the calls
given in the comments.

1. fitstats() of one model: R returns a numeric matrix with 5 rows and 1 column (dimnames logLik, deviance, AIC, BIC,
   AICc and "REML" or "ML"); the port returned a mapping of mappings, which is not a numeric array.
2. profile() and confint() of an rma.mv fit: a refit that R's nlminb() does not bring to convergence is an error in R
   ("Optimizer (nlminb) did not achieve convergence (convergence = 1)."), so profile() has NA at that grid point and
   confint() moves its search bound inwards.  The port's nlminb stops at the same points, but rma_mv() then used its
   fallback optimizer (a documented difference for a direct call) and the refit returned a value.
3. gosh(): H2 of the subsets of a DL fit (an old record listed a difference; there is none, this test keeps it so)."""
import warnings

import numpy as np
import pytest

import metafor as mf

YI = [-0.89, -1.59, -1.35, -1.44, -0.22, -0.79]
VI = [0.33, 0.19, 0.42, 0.02, 0.05, 0.01]
FS_ROWS = ["logLik", "deviance", "AIC", "BIC", "AICc"]


def _fit(**kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_uni(yi=YI, vi=VI, **kw)


# ---- 1. fitstats() of one model is a 5 x 1 numeric matrix ----------------------------------------------------------
# R: f <- rma(yi, vi); fs <- fitstats(f); dim(fs) -> 5 1; is.matrix(fs) -> TRUE; dimnames as below
#    c(fs) -> -4.2299549892518522  8.4599099785037044 12.4599099785037044 11.6787858033719054 18.4599099785037026
R_FS_REML = [-4.2299549892518522, 8.4599099785037044, 12.4599099785037044, 11.6787858033719054, 18.4599099785037026]
# R: c(fitstats(rma(yi, vi, method="ML")))
R_FS_ML = [-4.5579303532069346, 13.2384181719760079, 13.1158607064138693, 12.6993796448699783, 17.1158607064138693]


def test_fitstats_one_model_is_numeric_matrix():
    fs = mf.fitstats(_fit())
    assert isinstance(fs, np.ndarray)
    assert fs.shape == (5, 1) and fs.dtype == float
    assert fs.dimnames == [FS_ROWS, ["REML"]]
    np.testing.assert_allclose(np.asarray(fs)[:, 0], R_FS_REML, rtol=1e-10, atol=0)


def test_fitstats_one_model_ml_column_name():
    fs = mf.fitstats(_fit(method="ML"))
    assert fs.shape == (5, 1) and fs.dimnames == [FS_ROWS, ["ML"]]
    np.testing.assert_allclose(np.asarray(fs)[:, 0], R_FS_ML, rtol=1e-10, atol=0)
    # R: dimnames(fitstats(rma(yi, vi), REML=FALSE))[[2]] -> "ML"
    assert mf.fitstats(_fit(), REML=False).dimnames[1] == ["ML"]


# R: fs[3, 1] and fs["AIC", "REML"] -> 12.459909978503704
def test_fitstats_matrix_indexing_by_position_and_name():
    fs = mf.fitstats(_fit())
    assert fs[2, 0] == pytest.approx(12.459909978503704, rel=1e-10)
    assert fs["AIC", "REML"] == pytest.approx(12.459909978503704, rel=1e-10)


# the access the port offered before (column, then statistic) still works
def test_fitstats_one_model_keeps_column_access():
    fs = mf.fitstats(_fit())
    assert list(fs.keys()) == ["REML"]
    assert list(fs["REML"].keys()) == FS_ROWS
    assert fs["REML"]["BIC"] == pytest.approx(11.6787858033719054, rel=1e-10)
    assert [list(c.values()) for c in fs.values()] == [list(np.asarray(fs)[:, 0])]


# R: print(fitstats(f))
R_FS_PRINT = """              REML
logLik   -4.229955
deviance  8.459910
AIC      12.459910
BIC      11.678786
AICc     18.459910"""


def test_fitstats_one_model_prints_as_r():
    assert str(mf.fitstats(_fit())).rstrip("\n") == R_FS_PRINT


# R: fitstats(f1, f2) is a data frame (one column per model); the port keeps its table of named columns for it
def test_fitstats_two_models_is_still_a_table():
    two = mf.fitstats(_fit(method="ML"), _fit(method="ML", mods=np.arange(6.0)))
    assert list(two.keys()) == ["obj1", "obj2"]
    assert two["obj1"]["logLik"] == pytest.approx(R_FS_ML[0], rel=1e-10)


# ---- 2. profile() / confint() of rma.mv: a refit that nlminb does not bring to convergence is NA, as in R ----------
# R: dat <- dat.berkey1998; V <- vcalc(vi=1, cluster=author, rvars=c(v1i, v2i), data=dat)
#    m <- rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct="UN", data=dat)
def _berkey_un():
    yi = [0.47, -0.32, 0.20, -0.60, 0.40, -0.12, 0.26, -0.31, 0.56, -0.39]
    v1 = [0.0075, 0.0030, 0.0057, 0.0009, 0.0021, 0.0007, 0.0029, 0.0009, 0.0148, 0.0072]
    v2 = [0.0030, 0.0077, 0.0009, 0.0008, 0.0007, 0.0014, 0.0009, 0.0015, 0.0072, 0.0304]
    V = np.zeros((10, 10))
    for t in range(5):
        V[2 * t:2 * t + 2, 2 * t:2 * t + 2] = [[v1[2 * t], v2[2 * t]], [v1[2 * t + 1], v2[2 * t + 1]]]
    dat = dict(yi=np.array(yi), trial=np.repeat(np.arange(1, 6), 2), outcome=np.array(["PD", "AL"] * 5, dtype=object))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_mv(yi="yi", V=V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=dat)


def _quiet(fn, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*a, **kw)


# R: profile(m, tau2=2, steps=6, progbar=FALSE, plot=FALSE)$ll
R_PROF_LL = [3.1773360192334392, np.nan, 3.0485793401568797, 2.6162214578569483, 2.2497925184581113,
             1.9361477122658943]


def test_profile_mv_grid_point_where_r_does_not_converge_is_na():
    pr = _quiet(mf.profile, _berkey_un(), tau2=2, steps=6, progbar=False, plot=False)
    ll = np.asarray(pr["ll"], dtype=float)
    assert np.isnan(ll).tolist() == [False, True, False, False, False, False]
    np.testing.assert_allclose(ll[~np.isnan(ll)], [v for v in R_PROF_LL if v == v], rtol=1e-6, atol=1e-8)


# R: profile(m, tau2=2, xlim=c(9,10), steps=5, progbar=FALSE, plot=FALSE)$ll -> -6.5332387981860611 NA NA NA NA
def test_profile_mv_far_grid_is_na_as_in_r():
    pr = _quiet(mf.profile, _berkey_un(), tau2=2, xlim=[9, 10], steps=5, progbar=False, plot=False)
    ll = np.asarray(pr["ll"], dtype=float)
    assert np.isnan(ll).tolist() == [False, True, True, True, True]
    assert ll[0] == pytest.approx(-6.5332387981860611, rel=1e-6)


# R: confint(m, tau2=2)$random  (row tau^2.2: estimate, ci.lb, ci.ub) and confint(m, rho=1)$random
#    tau^2.2 0.011733023040893754 9.5973095670066918e-05 0.11144201794677035
#    rho     0.6087985755795029  -0.59961861497333024    1
def test_confint_mv_un_bounds_follow_r_search_interval():
    m = _berkey_un()
    ci = np.asarray(_quiet(mf.confint, m, tau2=2)["random"], dtype=float)
    np.testing.assert_allclose(ci[0], [0.011733023040893754, 9.5973095670066918e-05, 0.11144201794677035],
                               rtol=1e-6, atol=1e-8)
    ci = np.asarray(_quiet(mf.confint, m, rho=1)["random"], dtype=float)
    np.testing.assert_allclose(ci[0], [0.6087985755795029, -0.59961861497333024, 1.0], rtol=1e-6, atol=1e-8)


# a direct rma_mv() call keeps the documented fallback (COMPATIBILITY.md): R stops here with
# "Optimizer (nlminb) did not achieve convergence (convergence = 1)."
def test_direct_rma_mv_call_keeps_the_documented_fallback():
    yi = [0.47, -0.32, 0.20, -0.60, 0.40, -0.12, 0.26, -0.31, 0.56, -0.39]
    m = _berkey_un()
    dat = dict(yi=np.array(yi), trial=np.repeat(np.arange(1, 6), 2), outcome=np.array(["PD", "AL"] * 5, dtype=object))
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f = mf.rma_mv(yi="yi", V=m.V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=dat,
                      tau2=[np.nan, 10])
    assert np.isfinite(float(f.logLik()))
    assert any("nlminb returned convergence code" in str(x.message) for x in w)


# ---- 3. gosh(): heterogeneity statistics of all subsets -------------------------------------------------------------
# R: yi, vi as below; g <- gosh(rma(yi, vi, method="DL"), progbar=FALSE)
#    sum(g$res$H2) -> 2597.98845104377; sum(g$res$I2) -> 35197.91545792227; sum(g$res$estimate) -> -439.84606030795624
#    the same with method="REML": sum(g$res$H2) -> 2708.689048071064
G_YI = [-0.89, -1.59, -1.35, -1.44, -0.22, -0.79, -1.62, 0.01, -0.47]
G_VI = [0.33, 0.19, 0.42, 0.02, 0.05, 0.01, 0.22, 0.07, 0.06]


@pytest.mark.parametrize("method,h2", [("DL", 2597.98845104377), ("REML", 2708.689048071064)])
def test_gosh_h2_of_all_subsets(method, h2):
    g = _quiet(mf.gosh, _quiet(mf.rma_uni, yi=G_YI, vi=G_VI, method=method), progbar=False)
    assert len(g.res["H2"]) == 511
    assert float(np.sum(g.res["H2"])) == pytest.approx(h2, rel=1e-9)
    if method == "DL":
        assert float(np.sum(g.res["I2"])) == pytest.approx(35197.91545792227, rel=1e-9)
        assert float(np.sum(g.res["estimate"])) == pytest.approx(-439.84606030795624, rel=1e-9)
