# SPDX-License-Identifier: GPL-2.0-or-later
"""vif() refits of rma.mv models with known correlation matrices (argument R), checked against R metafor 5.3-4.

The expected values were recorded from R 5.3-4 (library metafor 5.3-4) with the simulated data below. The R
models used control=list(optimizer="BFGS", reltol=1e-14); the R calls are given above each test. Refitted
(G)VIFs depend on the optimizer of the refits, so they are compared at rtol 1e-6 (the tolerance used for the
other rma.mv refits); values that do not involve a refit are compared at rtol 1e-8.

Run: PYTHONPATH=src python -m pytest tests/test_bias_vif_known_R.py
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
SE = np.array([.3, -.25, .15, -.4, .2, -.1, .35, -.05, .45, -.3, .1, -.2, .05, -.35, .25, -.15, .4, -.45, .0, .3])
CE = np.repeat([.3, -.2, .1, -.4, .25, -.15, .35, -.05, .0, -.3], 2)
ORD = np.array([7, 1, 15, 12, 4, 20, 9, 2, 17, 11, 5, 14, 19, 3, 8, 16, 10, 6, 13, 18])
SP = np.array(["t%02d" % i for i in ORD])   # grouping variable: the data are not in the order of its levels
DAT = dict(yi=YI, vi=VI, v8=VI / 8, y1=YI + SE, y3=YI + CE, xm=XM, zm=ZM, sp=SP,
           cl=np.repeat(np.arange(1, 11), 2), es=np.arange(1, 21))
BFGS = dict(optimizer="optim", optmethod="BFGS", reltol=1e-14)   # as in the R calls (optim() is R's routine here)


def _quiet(f, *a, **kw):
    """Call f with warnings suppressed (R: suppressWarnings())."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **kw)


def _fit_data_order(y="y1"):
    """R: lev <- sprintf("t%02d", 1:20); A <- outer(1:20, 1:20, function(i, j) 0.6^abs(i - j));
    dimnames(A) <- list(lev, lev); Rp <- A[dat$sp, dat$sp]
    rma.mv(y1, vi, mods = ~ xm + zm, random = ~ 1 | sp, R = list(sp = Rp), data = dat, control = bf)"""
    A = 0.6 ** np.abs(np.subtract.outer(np.arange(20), np.arange(20)))
    Rp = A[np.ix_(ORD - 1, ORD - 1)]   # rows/columns named in the order of the data
    return _quiet(mf.rma_mv, y, "vi", mods="~ xm + zm", random="~ 1 | sp", R={"sp": (Rp, list(SP))}, data=DAT,
                  control=BFGS)


def _fit_extra_rows():
    """R: cn <- as.character(12:1)
    L <- outer(1:12, 1:12, function(i, j) ifelse(j < i, ((3*i + 5*j) %% 7 + 1)/7, ifelse(i == j, 1 + i/10, 0)))
    B <- L %*% t(L); dimnames(B) <- list(cn, cn)
    rma.mv(y3, v8, mods = ~ xm + zm, random = list(~ 1 | cl, ~ 1 | es), R = list(cl = B), Rscale = "cor0",
           data = dat, control = bf)"""
    i, j = np.meshgrid(np.arange(1, 13), np.arange(1, 13), indexing="ij")
    L = np.where(j < i, ((3 * i + 5 * j) % 7 + 1) / 7, np.where(i == j, 1 + i / 10, 0.0))
    B = L @ L.T
    return _quiet(mf.rma_mv, "y3", "v8", mods="~ xm + zm", random=["~ 1 | cl", "~ 1 | es"],
                  R={"cl": (B, [str(n) for n in range(12, 0, -1)])}, Rscale="cor0", data=DAT, control=BFGS)


def test_vif_reestimate_known_R_named_in_data_order_matches_r():
    """R: vif(m1, reestimate = TRUE)"""
    r = _fit_data_order()
    np.testing.assert_allclose(r.sigma2, [0.04882468365324], rtol=1e-6)
    v = _quiet(mf.vif, r, reestimate=True)
    np.testing.assert_allclose(v.vifs, [1.7388307603303, 0.9520551616713], rtol=1e-6)


def test_vif_sim_known_R_named_in_data_order_matches_r():
    """R: vif(m1, sim = 6, seed = 2)"""
    v = _quiet(mf.vif, _fit_data_order(), sim=6, seed=2, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.733975000648, 1.733975000648], rtol=1e-8)
    sim_r = [1.022998248168, 1.107935282855, 1.002639781503, 1.066371395888, 2.912839267511, 1.049954244786]
    np.testing.assert_allclose(v.sim, np.column_stack([sim_r, sim_r]), rtol=1e-6)
    np.testing.assert_allclose(v.prop, [5 / 6, 5 / 6])
    assert v.sim_type == "data"


def test_vif_sim_reestimate_known_R_named_in_data_order_matches_r():
    """R: vif(m1, sim = 5, seed = 4, reestimate = TRUE)"""
    v = _quiet(mf.vif, _fit_data_order(), sim=5, seed=4, reestimate=True, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.7388307603303, 0.9520551616713], rtol=1e-6)
    np.testing.assert_allclose(v.sim, [[1.009143606797, 1.0629918553168], [1.135448066205, 1.0993596933547],
                                       [2.857521492022, 2.8837762790809], [1.064582945292, 0.9913041689628],
                                       [0.862965317593, 0.9792223561063]], rtol=1e-6)
    np.testing.assert_allclose(v.prop, [0.8, 0.0])


def test_vif_reestimate_known_covariance_matrix_with_unused_rows_and_cor0_matches_r():
    """R: vif(m3, reestimate = TRUE) and vif(m3, sim = 4, seed = 9, reestimate = TRUE); the matrix is a
    covariance matrix with names in decreasing order and two rows/columns without data, rescaled with
    Rscale = "cor0", and the model has a second random term without a known correlation matrix."""
    r = _fit_extra_rows()
    np.testing.assert_allclose(r.sigma2, [0.112600696230722, 0.001043098552337], rtol=1e-4)
    v = _quiet(mf.vif, r, reestimate=True)
    np.testing.assert_allclose(v.vifs, [1.9701263001515, 0.2208843516239], rtol=1e-6)
    v = _quiet(mf.vif, r, sim=4, seed=9, reestimate=True, progbar=False)
    np.testing.assert_allclose(v.sim, [[1.2021919100488, 1.050668782693], [1.1317078408048, 1.112129916467],
                                       [1.0705104610529, 1.089841695419], [0.9960009637379, 1.083207821115]],
                               rtol=1e-6)
    np.testing.assert_allclose(v.prop, [1.0, 0.0])


def test_vif_refit_with_known_R_and_a_variance_component_at_zero_matches_r():
    """R: m5 <- rma.mv(yi, vi, mods = ~ xm + zm, random = ~ 1 | sp, R = list(sp = Rp), data = dat, control = bf) has
    sigma2 = 5.3e-10; vif(m5, reestimate = TRUE), vif(m5, sim = 3, seed = 1) and
    vif(m5, sim = 3, seed = 1, reestimate = TRUE). With a variance component of (practically) zero the marginal
    variance-covariance matrix of the fit holds no trace of how the rows/columns of the matrix map to the levels;
    the refits use the row/column names stored with the fit (``R_names``). Before the names were stored these
    calls raised NotImplementedError."""
    r = _fit_data_order("yi")
    assert float(r.sigma2[0]) < 1e-8
    assert list(r.R_names[0]) == list(SP)
    np.testing.assert_allclose(_quiet(mf.vif, r).vifs, [1.760480553903, 1.760480553903], rtol=1e-6)
    np.testing.assert_allclose(_quiet(mf.vif, r, reestimate=True).vifs, [1.7604805541268, 1.7604805826791], rtol=1e-6)
    v = _quiet(mf.vif, r, sim=3, seed=1, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.7604805539035, 1.7604805539035], rtol=1e-6)
    np.testing.assert_allclose(v.sim, [[1.0054026373152, 1.0054026373152], [1.0191101331243, 1.0191101331243],
                                       [1.1100945162287, 1.1100945162287]], rtol=1e-6)
    np.testing.assert_allclose(v.prop, [1.0, 1.0])
    v = _quiet(mf.vif, r, sim=3, seed=1, reestimate=True, progbar=False)
    np.testing.assert_allclose(v.vifs, [1.7604805541268, 1.7604805826791], rtol=1e-6)
    np.testing.assert_allclose(v.sim, [[0.83215229116708, 0.78887610034377], [1.11128166400107, 0.99122554314500],
                                       [1.02218312409052, 1.19917298926539]], rtol=1e-6)
    np.testing.assert_allclose(v.prop, [1.0, 1.0])


def test_vif_refit_is_refused_when_the_order_of_known_R_cannot_be_identified():
    """A fitted model without stored row/column names and with a variance component at zero: the order of the
    rows/columns cannot be identified, so the refit is refused instead of being based on a guessed order."""
    r = _fit_data_order("yi")
    r.R_names = None
    with pytest.raises(NotImplementedError, match="order of the rows/columns of the known correlation matrix"):
        _quiet(mf.vif, r, reestimate=True)


def _fit_berkey():
    """R: db <- dat.berkey1998; Vb <- vcalc(vi = 1, cluster = trial, rvars = c(v1i, v2i), data = db)
    db$oc <- ifelse(db$outcome == "AL", 1, 0)
    rma.mv(yi, Vb, mods = ~ oc + year, random = ~ outcome | trial, struct = "UN", data = db, control = bf)"""
    yi = np.array([0.47, -0.32, 0.20, -0.60, 0.40, -0.12, 0.26, -0.31, 0.56, -0.39])
    V = np.zeros((10, 10))
    blocks = [(0.0075, 0.0030, 0.0077), (0.0057, 0.0009, 0.0008), (0.0021, 0.0007, 0.0014),
              (0.0029, 0.0009, 0.0015), (0.0148, 0.0072, 0.0304)]
    for t, (a, b, c) in enumerate(blocks):
        V[2 * t:2 * t + 2, 2 * t:2 * t + 2] = [[a, b], [b, c]]
    d = dict(yi=yi, oc=np.tile([0.0, 1.0], 5), year=np.repeat([1983.0, 1982, 1979, 1987, 1988], 2),
             outcome=np.tile(["PD", "AL"], 5), trial=np.repeat(np.arange(1, 6), 2))
    return _quiet(mf.rma_mv, "yi", V, mods="~ oc + year", random="~ outcome | trial", struct="UN", data=d,
                  control=BFGS)


def test_vif_reestimate_berkey_un_gives_a_value_as_in_r():
    """R: vif(mD, reestimate = TRUE) gives 1.0015763476503 and 0.9918196156664. The likelihood of the refits
    is flat: R's own results range over 1.00155 to 1.00158 and 0.99178 to 0.99186 across its optimizers
    (nlminb, BFGS, BFGS with reltol = 1e-14), hence rtol 1e-4. On arm64 macOS the BFGS refit without 'oc' ends with
    a line search that finds no further decrease at R's log-likelihood (-3.59065867); R's optim() returns
    convergence 0 there, and so does the optimizer here (before, the refit counted as failed and the value was NaN)."""
    v = _quiet(mf.vif, _fit_berkey(), reestimate=True)
    assert not np.any(np.isnan(v.vifs))
    np.testing.assert_allclose(v.vifs, [1.0015763476503, 0.9918196156664], rtol=1e-4)


def test_known_R_given_as_data_frame_uses_its_row_labels():
    """A pandas data frame given as known correlation matrix carries its names in the index, as an R matrix carries
    dimnames. Before, the index was dropped and the rows/columns were taken to be in the order of the levels."""
    pd = pytest.importorskip("pandas")
    A = 0.6 ** np.abs(np.subtract.outer(np.arange(20), np.arange(20)))
    Rp = A[np.ix_(ORD - 1, ORD - 1)]
    want = _fit_data_order()
    got = _quiet(mf.rma_mv, "y1", "vi", mods="~ xm + zm", random="~ 1 | sp",
                 R={"sp": pd.DataFrame(Rp, index=list(SP), columns=list(SP))}, data=DAT, control=BFGS)
    np.testing.assert_allclose(want.sigma2, [0.04882468365324], rtol=1e-6)   # R 5.3-4
    np.testing.assert_allclose(got.sigma2, want.sigma2, rtol=1e-12)
    np.testing.assert_allclose(got.beta, want.beta, rtol=1e-12)
    assert list(got.R_names[0]) == list(SP)
