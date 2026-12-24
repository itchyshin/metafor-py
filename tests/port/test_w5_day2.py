# SPDX-License-Identifier: GPL-2.0-or-later
"""Two port faults that the reruns of 4 December 2026 found (planning/w5/DAY1-python.md, section 6a), now fixed in src.

The R results written into this file were read from metafor 5.3-4 (R 4.6.0, arm64 macOS) on 2026-12-04 with the calls
given in the comments.

1. sigma() where nobs equals the number of coefficients: R's stats::sigma.default() divides by zero as a double does
   (Inf for a positive deviance, NaN for a deviance of zero); the port raised ZeroDivisionError.
2. robust() with a cluster name that is not a variable: R stops in .getx() with
   "Cannot find the object/variable ('nosuchvar') specified for the 'cluster' argument."; the port had another text."""
import math
import warnings

import pytest

import metafor as mf

DAT = dict(yi=[-0.89, -1.59, -1.35, -1.44, -0.22, -0.79], vi=[0.33, 0.19, 0.42, 0.02, 0.05, 0.01],
           cl=[1, 1, 2, 2, 3, 3], id=[1, 2, 3, 4, 5, 6])
MISSING = "Cannot find the object/variable ('nosuchvar') specified for the 'cluster' argument."


def _k1(method):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_uni(yi=[0.3], vi=[0.04], method=method)


# R: f <- rma(yi=0.3, vi=0.04, method="REML"); sigma(f)  -> Inf   (deviance(f) is 7.70372e-32, nobs 1, one coefficient)
#    sigma(f, REML=TRUE) -> Inf; sigma(f, REML=FALSE) -> NaN (the ML deviance is exactly 0)
def test_sigma_one_study_reml_is_inf():
    f = _k1("REML")
    assert mf.sigma(f) == math.inf
    assert mf.sigma(f, REML=True) == math.inf
    assert math.isnan(mf.sigma(f, REML=False))


# R: for FE, EE, ML and DL the deviance of the one-study fit is exactly 0, so sigma() is 0/0 -> NaN
@pytest.mark.parametrize("method", ["FE", "EE", "ML", "DL"])
def test_sigma_one_study_zero_deviance_is_nan(method):
    assert math.isnan(mf.sigma(_k1(method)))


# R: sigma(rma(yi=c(0.3,0.5), vi=c(0.04,0.05), mods=~c(1,2), method="FE")) -> NaN (deviance 0, nobs 2, two coefficients)
def test_sigma_saturated_model_is_nan():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_uni(yi=[0.3, 0.5], vi=[0.04, 0.05], mods=[[1.0], [2.0]], method="FE")
    assert math.isnan(mf.sigma(f))


# the ordinary case is unchanged: sqrt(deviance / (nobs - p))
def test_sigma_ordinary_fit_unchanged():
    f = mf.rma_uni(yi=DAT["yi"], vi=DAT["vi"], method="REML")
    assert mf.sigma(f) == pytest.approx(math.sqrt(mf.deviance(f) / (mf.nobs(f) - 1)), rel=0, abs=0)


# R: fd <- rma(yi, vi, data=dat); robust(fd, cluster=nosuchvar)
def test_robust_missing_cluster_name_with_data():
    f = mf.rma_uni(yi="yi", vi="vi", data=DAT)
    with pytest.raises(ValueError) as e:
        mf.robust(f, cluster="nosuchvar")
    assert str(e.value) == MISSING


# R: fn <- rma(dat$yi, dat$vi); robust(fn, cluster=nosuchvar)   (no data in the fit: the same text)
def test_robust_missing_cluster_name_without_data():
    f = mf.rma_uni(yi=DAT["yi"], vi=DAT["vi"])
    with pytest.raises(ValueError) as e:
        mf.robust(f, cluster="nosuchvar")
    assert str(e.value) == MISSING


# R: fmv <- rma.mv(yi, vi, random=~1|id, data=dat); robust(fmv, cluster=nosuchvar)   (the same text for rma.mv)
def test_robust_missing_cluster_name_rma_mv():
    f = mf.rma_mv(yi="yi", V="vi", random="~ 1 | id", data=DAT)
    with pytest.raises(ValueError) as e:
        mf.robust(f, cluster="nosuchvar")
    assert str(e.value) == MISSING


# R: robust(fd) -> "Must specify the 'cluster' variable."  (unchanged)
def test_robust_no_cluster_text_unchanged():
    f = mf.rma_uni(yi="yi", vi="vi", data=DAT)
    with pytest.raises(ValueError) as e:
        mf.robust(f)
    assert str(e.value) == "Must specify the 'cluster' variable."


# a cluster name that exists still works
def test_robust_existing_cluster_name_still_works():
    f = mf.rma_uni(yi="yi", vi="vi", data=DAT)
    r = mf.robust(f, cluster="cl")
    assert r.n == 3
