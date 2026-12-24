"""Attribute behaviour of escalc vectors and one error path, checked against R metafor 5.3-4."""
import warnings

import numpy as np
import pytest

import metafor as mf


def _dat():
    return mf.escalc("MD", m1i=[1, 2, 3], sd1i=[1, 1, 1], n1i=[10] * 3, m2i=[0] * 3, sd2i=[1] * 3, n2i=[10] * 3,
                     slab=["a", "b", "c"])


KEPT = {"ni", "slab", "measure"}


@pytest.mark.parametrize("op", [
    lambda v: v + 1, lambda v: -v, abs, np.exp, np.floor, lambda v: np.round(v, 2), lambda v: v.round(2),
    lambda v: v - v.mean(),
])
def test_arithmetic_and_rounding_keep_attributes(op):
    # R: arithmetic, math functions and round() keep ni / slab / measure
    out = op(_dat()["yi"])
    assert set(out.attrs) == KEPT


@pytest.mark.parametrize("op", [
    lambda v: v > 0, lambda v: v == v, np.isnan, lambda v: v.sum(), lambda v: v.mean(), lambda v: v.max(),
    lambda v: v.var(), np.sum, np.mean, np.median, np.sort, np.cumsum, np.diff, lambda v: v[:2],
])
def test_comparisons_summaries_and_reordering_drop_attributes(op):
    # R: v > 0, sum(v), mean(v), sort(v), cumsum(v), v[1:2] carry none of ni / slab / measure
    out = op(_dat()["yi"])
    assert not getattr(out, "attrs", {})


def test_summaries_and_sort_values():
    v = _dat()["yi"]
    assert float(v.sum()) == 6.0 and float(v.mean()) == 2.0
    assert np.sort(v).tolist() == [1.0, 2.0, 3.0]
    assert set(v.attrs) == KEPT          # the input itself is untouched


def test_column_selection_with_all_rows_keeps_attributes():
    # R: dat[, "yi"] keeps the attributes, dat[1:2, "yi"] does not
    dat = _dat()
    assert set(dat[:, "yi"].attrs) == KEPT
    assert not dat[[0, 1], "yi"].attrs


def test_head_is_not_one_of_the_registered_escalc_methods():
    # R has no head.escalc: head() comes from data.frame and works without metafor's escalc methods
    dat = _dat()
    mf.unregister_escalc_methods()
    try:
        assert "head" in mf.Escalc.__dict__
        assert mf.Escalc.__dict__["head"].__module__ == "metafor.escalc"
    finally:
        mf.register_escalc_methods()
    assert mf.Escalc.__dict__["head"].__module__ == "metafor.escalc"
    assert len(dat.head(2)) == 2 and len(dat.head(-1)) == 2
    assert set(dat.head(2)["yi"].attrs) == KEPT


TIE = dict(yi=[0.1, 0.1, 0.3, 0.3, 0.5, 0.5], vi=[0.04, 0.04, 0.09, 0.09, 0.04, 0.04], x1=[1, 1, 2, 2, 3, 3])


def test_location_scale_fit_on_tied_data_stops_with_r_message():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(ValueError, match="No missing values allowed in 'alpha.init'."):
            mf.rma("yi", "vi", scale="~ x1", data=TIE)


def test_infinite_estimates_with_zero_weight_do_not_stop_the_fit():
    # R: rma(c(1,1,-Inf,-Inf,2,2), c(1,1,Inf,Inf,1,1), mods=~x, method="FE") returns NaN coefficients and R2
    y, x = [1, 1, -np.inf, -np.inf, 2, 2], {"x": [1, 1, 2, 2, 3, 3]}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = mf.rma(y, [1, 1, np.inf, np.inf, 1, 1], mods=x, method="FE")
        assert np.all(np.isnan(res.beta)) and np.isnan(res.R2)
        # with finite variances R stops in the pseudo-R^2 step; that message stays
        with pytest.raises(ValueError, match="NA/NaN/Inf in 'y'"):
            mf.rma(y, [1] * 6, mods=x, method="FE")


@pytest.mark.parametrize("test", ["knha", "adhoc"])
def test_knha_with_infinite_value_stops_as_r_does(test):
    inf = float("inf")
    with pytest.raises(ValueError, match="TRUE/FALSE"):
        mf.rma([.1, .2, inf, .4, .5, .7], [.1, .1, inf, .1, .2, .1], mods=list(range(1, 7)), method="FE", test=test)
