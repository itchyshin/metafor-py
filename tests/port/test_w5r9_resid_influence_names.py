# SPDX-License-Identifier: GPL-2.0-or-later
"""Lane py-resid-influence-allclasses, fix round 9: names and digits of the residual / influence results.
R values read from metafor 5.3-4 (R 4.6.0) on 2026-12-06."""
import warnings

import numpy as np
import pytest

import metafor as mf

YI = np.array([.1, .2, .3, .5])
VI = np.array([.04, .03, .05, .02])


@pytest.fixture(scope="module")
def fit():
    return mf.rma(yi=YI, vi=VI)


@pytest.fixture(scope="module")
def fit3():
    return mf.rma(yi=YI, vi=VI, digits=3)


@pytest.fixture(scope="module")
def mh():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")      # R warns as well: 1 study with NAs omitted from model fitting
        return mf.rma_mh(ai=np.array([4, 6, np.nan, 3]), bi=np.array([96, 94, 90, 97.]), ci=np.array([8, 10, 7, 5.]),
                         di=np.array([92, 90, 93, 95.]), slab=["a", "b", "c", "d"])


def test_residuals_rstandard_rstudent_are_named(fit):
    # R: residuals(f, type="rstandard") is named by the study labels
    r = mf.residuals(fit, type="rstandard")
    assert list(r.keys()) == ["1", "2", "3", "4"]
    assert np.allclose(np.asarray(r), [-1.03489903, -0.61021846, -0.01325934, 1.45110630], atol=1e-8)
    r = mf.residuals(fit, type="rstudent")
    assert list(r.keys()) == ["1", "2", "3", "4"]
    assert np.allclose(np.asarray(r), [-1.10283231, -0.53035705, 0.01826378, 1.69259558], atol=1e-8)


def test_residuals_mh_named_by_the_rows_kept(mh):
    r = mf.residuals(mh, type="rstandard")
    assert list(r.keys()) == ["a", "b", "d"]
    assert np.allclose(np.asarray(r), [-0.2015964, 0.1014602, 0.1036231], atol=1e-7)
    r = mf.residuals(mh, type="rstudent")
    assert list(r.keys()) == ["a", "b", "d"]
    assert np.allclose(np.asarray(r), [-0.2471122, 0.1352063, 0.1179922], atol=1e-7)
    r = mf.residuals(mh, type="rstandard", na_action="na.exclude")
    assert list(r.keys()) == ["a", "b", "c", "d"] and np.isnan(r["c"])


def test_matrix_results_give_row_and_column_names(fit, mh):
    # R: dimnames(hatvalues(f, type="matrix")) and dimnames(weights(m, type="matrix"))
    H = mf.hatvalues(fit, type="matrix")
    assert H.rownames == ["1", "2", "3", "4"] and H.colnames == ["1", "2", "3", "4"]
    W = mf.weights(mh, type="matrix")
    assert W.rownames == ["a", "b", "d"] and W.colnames == ["a", "b", "d"]


def test_named_digits_keep_the_model_digits(fit, fit3):
    # R: unname(rstandard(f, digits=c(se=5))$digits) etc.
    assert list(mf.rstandard(fit, digits={"se": 5}).digits) == [4, 5, 4, 4, 4, 4, 4, 4, 4]
    assert list(mf.rstandard(fit3, digits={"est": 2, "se": 5}).digits) == [2, 5, 3, 3, 3, 3, 3, 3, 3]
    assert list(mf.blup(fit3, digits={"est": 2, "pval": 1}).digits) == [2, 3, 3, 2, 3, 3, 3, 3, 3]
    assert list(mf.leave1out(fit3, digits=[2, 5]).digits) == [2] * 9      # unnamed: the first element
    assert list(mf.rstandard(fit3).digits) == [3] * 9


def test_print_uses_each_stored_digit(fit, fit3):
    # R: print(rstandard(f, digits=c(est=2, se=5)))
    assert str(mf.rstandard(fit, digits={"est": 2, "se": 5})).split("\n") == [
        "",
        "  resid      se       z ",
        "1 -0.20 0.19608 -1.0349 ",
        "2 -0.10 0.16866 -0.6102 ",
        "3 -0.00 0.22010 -0.0133 ",
        "4  0.20 0.13581  1.4511 ",
        ""]
    assert str(mf.blup(fit, digits={"est": 2, "se": 5})).split("\n")[1:4] == [
        "  pred      se  pi.lb  pi.ub ",
        "1 0.27 0.11812 0.0355 0.4985 ",
        "2 0.28 0.11320 0.0581 0.5019 "]
    assert str(mf.rstandard(fit3, digits={"est": 2, "se": 5})).split("\n")[1:3] == [
        "  resid      se      z ",
        "1 -0.20 0.19608 -1.035 "]
    assert str(mf.leave1out(fit, digits={"est": 2, "se": 5})).split("\n")[1:3] == [
        "   estimate      se   zval   pval   ci.lb  ci.ub      Q     Qp   tau2      I2 ",
        "-1     0.36 0.10614 3.3912 0.0007  0.1519 0.5679 1.9032 0.3861 0.0043 12.1385 "]
