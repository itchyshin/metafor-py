"""cumul(order=<column name>), forest() of a collapsed cumul, plot_cumul(side=) -- checked against R metafor 5.3-4
(BCG, RR, REML; R: cumul(res, order=alloc); forest(cumul(res, order=1:3 codes, collapse=TRUE)); plot(cumul, side=3))."""
import os

import numpy as np
import pandas as pd
import pytest

import metafor as mf

D = pd.read_csv(os.path.join(os.path.dirname(__file__), "..", "reference", "v1", "bcg.csv"))
E = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=D)
R_EST_ALLOC = [-0.217547322211296, -0.540792961849346]      # first two cumulative estimates of R's cumul(res, order=alloc)


def _fit():
    return mf.rma(yi="yi", vi="vi", data=E)


def test_cumul_order_column_name():
    r = _fit()
    byname = mf.cumul(r, order="alloc")
    byvec = mf.cumul(r, order=D["alloc"].to_numpy())
    np.testing.assert_allclose(byname["estimate"], byvec["estimate"], rtol=1e-12)
    np.testing.assert_allclose(byname["estimate"][-1], -0.714532348365101, rtol=1e-10)
    np.testing.assert_allclose(byname["estimate"][:2], R_EST_ALLOC, rtol=1e-10)
    assert list(byname["slab"][:3]) == list(byvec["slab"][:3])


def test_cumul_order_unknown_string_still_errors():
    with pytest.raises(ValueError, match="Length of the 'order' argument"):
        mf.cumul(_fit(), order="nope")


def test_forest_collapsed_numeric_labels_like_r():
    r = _fit()
    o = np.array([1., 2, 3, 1, 2, 3, 1, 2, 3, 1, 2, 3, 1])
    res = mf.forest(mf.cumul(r, order=o, collapse=True), draw=False)
    labs = [rec["args"]["labels"] for rec in res["trace"].records
            if rec["fn"] == "text" and np.ndim(rec["args"].get("y")) == 1][0]
    assert list(labs) == ["+ 3", "+ 2", "1"]          # R: paste("+", 3), paste(1)


def test_plot_cumul_side_errors_like_r():
    c = mf.cumul(_fit())
    with pytest.raises(TypeError, match='formal argument "side" matched by multiple actual arguments'):
        mf.plot_cumul(c, side=3, draw=False)
