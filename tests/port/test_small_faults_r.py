"""Small user-facing differences from metafor 5.3-4 (expected texts and values taken from R)."""
import pickle
import warnings

import numpy as np
import pytest

import metafor as mf

BCG = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg")


@pytest.fixture(scope="module")
def dat():
    return mf.load_dataset("dat.bcg")


@pytest.fixture(scope="module")
def es(dat):
    return mf.escalc("RR", data=dat, **BCG)


def test_cumul_refuses_location_scale_fit(es, dat):
    fit = mf.rma(es["yi"], es["vi"], scale=np.column_stack([np.ones(13), dat["ablat"]]))
    with pytest.raises(ValueError, match='Method not available for objects of class "rma.ls".'):
        mf.cumul(fit)


@pytest.mark.parametrize("fitter, ymin, ymax", [("rma_mh", -6.897088, 7.668677), ("rma_peto", -6.969037, 7.685187)])
def test_qqnorm_label_out_mh_peto_draws_without_labels(dat, fitter, ymin, ymax):
    kw = dict(measure="OR") if fitter == "rma_mh" else {}
    fit = getattr(mf, fitter)(data=dat, **BCG, **kw)
    out = mf.qqnorm(fit, label="out", draw=False)
    np.testing.assert_allclose([min(out["y"]), max(out["y"])], [ymin, ymax], atol=1e-6)
    assert "text" not in out["trace"].fns()


def test_plot_cumul_passes_graphics_arguments_on(es):
    res = mf.cumul(mf.rma(es["yi"], es["vi"]), order=es["year"])
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        tr = mf.plot_cumul(res, main="T", las=1, bty="l", cex_lab=1.2, xaxt="s", draw=False)["trace"]
    for r in tr.records:
        if r["fn"] in ("plot", "axis", "segments", "points", "box"):
            assert r["args"]["main"] == "T" and r["args"]["cex.lab"] == 1.2 and r["args"]["las"] == 1
        if r["fn"] == "abline":
            assert "main" not in r["args"]
    assert tr.records[0]["args"]["xaxt"] == "n"          # R: the first of two 'xaxt' values counts
    # R: 'col' is a partial match of the argument 'cols'
    assert set(mf.plot_cumul(res, col="red", draw=False)["col"]) == {"#FF0000"}
    with pytest.warns(UserWarning, match='"foo" is not a graphical parameter'):
        mf.plot_cumul(res, foo=1, draw=False)


def _row_labels(text):
    return [ln.split()[0] for ln in text.split("\n") if ln.strip() and not ln.startswith(" ")]


def test_cumul_collapse_row_labels_as_r(es):
    fit = mf.rma(es["yi"], es["vi"])
    cl = np.repeat([1.0, 2.0, 3.0], [4, 4, 5])
    assert _row_labels(str(mf.cumul(fit, order=cl, collapse=True)))[:3] == ["1", "2", "3"]
    assert _row_labels(str(mf.cumul(fit, order=es["year"] > 1960, collapse=True)))[:2] == ["FALSE", "TRUE"]
    big = _row_labels(str(mf.cumul(fit, order=es["year"] * 100000.0, collapse=True)))
    assert big[:4] == ["194800000", "194900000", "195300000", "1.96e+08"]


def test_pickled_escalc_column_keeps_attributes(es):
    y = es["yi"]
    z = pickle.loads(pickle.dumps(y))
    assert type(z) is type(y) and z.kind == y.kind
    assert z.attrs["measure"] == y.attrs["measure"]
    np.testing.assert_array_equal(z.attrs["ni"], y.attrs["ni"])
    np.testing.assert_array_equal(z, y)
    assert mf.rma(z, es["vi"]).measure == "RR"
