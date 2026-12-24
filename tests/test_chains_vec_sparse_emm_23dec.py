"""Chained calls, sparse V, selmodel ddf and emmeans weights (23 December 2026).

Expected values from live R 4.6.0 with metafor 5.3-4 and emmeans 2.0.3 (arm64 macOS).
"""
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf

_PANDAS_CACHE = hasattr(pd.Series(dtype=float), "_cacher") or int(pd.__version__.split(".")[0]) < 3


# ---- attr(yi, "ni") of a column passed as a vector ------------------------------------------------------------------

@pytest.mark.skipif(not _PANDAS_CACHE, reason="pandas 3: a column taken from a frame does not know the frame")
def test_vector_columns_keep_measure_and_ni():
    d = mf.load_dataset("dat.bangertdrowns2004")
    m = mf.rma(d["yi"], d["vi"])                      # R: rma(d$yi, d$vi)
    assert m.measure == "SMD" and len(m.ni) == 48 and np.sum(m.ni) == 5576
    assert list(m.ni[:5]) == [60, 34, 95, 209, 182]
    e = d.iloc[[5, 2, 9, 0]]
    assert list(mf.rma(e["yi"], e["vi"]).ni) == [462, 95, 77, 60]
    e = d.sort_values("yi", kind="stable").head(5)
    assert list(mf.rma(e["yi"], e["vi"]).ni) == [34, 20, 67, 95, 24]
    f = mf.funnel(mf.rma(d["yi"], d["vi"]), yaxis="ni", draw=False)
    y = np.asarray(f["y"] if isinstance(f, dict) else f.y, float)
    assert (y.min(), y.max()) == (16, 542)
    r = mf.regtest(d["yi"], d["vi"], predictor="ni")
    np.testing.assert_allclose([r.zval, r.pval], [-2.11757316466181, 0.0342112328722551], rtol=1e-6)


def test_column_that_no_longer_matches_the_frame_has_no_ni():
    """R keeps ni through these; here it is dropped rather than guessed (tied yi values with different ni)."""
    d = mf.load_dataset("dat.bangertdrowns2004")
    for col in (d["yi"].copy(), d["yi"].sort_values(), d["yi"] * 2):
        assert mf.rma(col, d["vi"].loc[col.index]).ni is None
    held = d["yi"]
    d["yi"] = d["vi"]                                 # the column is replaced: the new one has neither attribute
    assert mf.rma(d["yi"], d["vi"]).ni is None
    assert mf.rma(held, d["vi"]).ni is None


# ---- selmodel() ------------------------------------------------------------------------------------------------------

def test_selmodel_ddf_is_na():
    d = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
    s = mf.selmodel(mf.rma("yi", "vi", data=d), type="beta")
    assert np.isnan(s.ddf) and np.isnan(s.dfs)        # R: NA_integer_


# ---- sparse V --------------------------------------------------------------------------------------------------------

def _bcg():
    return mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))


def test_sparse_v():
    sp = pytest.importorskip("scipy.sparse")
    d = _bcg()
    V = mf.vcalc("vi", cluster="alloc", obs="trial", data=d, rho=0.6, sparse=True)
    assert sp.issparse(V)
    m = mf.rma_mv("yi", V, mods="~ ablat", random="~ 1 | trial", data=d)
    np.testing.assert_allclose(np.ravel(m.beta), [0.139094858309074, -0.0250264046231584], rtol=1e-6)
    np.testing.assert_allclose(m.se, [0.311263951251404, 0.00885095000254293], rtol=1e-6)
    r = mf.robust(m, cluster=d["alloc"])
    np.testing.assert_allclose(r.se, [0.131070884186122, 0.00386590250770014], rtol=1e-6)
    a = mf.aggregate_escalc(d, cluster=d["alloc"], V=V)
    np.testing.assert_allclose(np.asarray(a["yi"]), [0.0240758867907916, -0.856128711729192, -0.393359145884226])
    np.testing.assert_allclose(np.asarray(a["vi"]), [0.00226299509894471, 0.00636657112297456, 0.00944918219350751])

    v = np.asarray(d["vi"], float)
    m = mf.rma_mv("yi", [sp.diags(v[:6]), sp.diags(v[6:])], data=d)
    np.testing.assert_allclose([np.ravel(m.beta)[0], m.se[0]], [-0.430285163654091, 0.0404987517108638])
    m = mf.rma_mv("yi", V, W=sp.diags(1 / (v + 1)), data=d)
    np.testing.assert_allclose([np.ravel(m.beta)[0], m.se[0]], [-0.735297467877636, 0.169567402159932])


def test_sparse_v_matreg():
    sp = pytest.importorskip("scipy.sparse")
    R = pd.DataFrame([[1, .5, .4], [.5, 1, .3], [.4, .3, 1]], index=["y", "x1", "x2"], columns=["y", "x1", "x2"])
    o = mf.matreg(1, [2, 3], R=R, V=sp.csc_matrix(np.diag([.01, .02, .015])))
    tab = o["tab"] if isinstance(o, dict) else o.tab
    np.testing.assert_allclose(tab["beta"], [0.417582417582418, 0.274725274725275])
    np.testing.assert_allclose(tab["se"], [0.121053979427496, 0.165146343641686])


# ---- emmeans() weights ----------------------------------------------------------------------------------------------

def _grid():
    d = _bcg()
    d["g"] = pd.Categorical(np.resize(list("abc"), 13))
    d["h"] = pd.Categorical(np.resize(list("uv"), 13))
    return mf.emmprep(mf.rma("yi", "vi", mods="~ g*h", data=d))


@pytest.mark.parametrize("spec, weights, warning, mean, se", [
    ("g", [[1, 2, 3, 4], [5, 6, 7, 8]], "STATS is longer",
     [-0.488342987843906, -0.176362932619651, -0.0917200299818701],
     [0.186804109747977, 0.21659874432257, 0.212439553112173]),
    ("g", [[1, 2, 3]], "STATS is longer",
     [-0.594786397288081, -0.229023477114177, -0.111339580238834],
     [0.167589394311303, 0.287055808655, 0.32816174500864]),
    ("g", [[2, 1, 1], [1, 5, 2]], "STATS is longer",
     [-0.727840659093299, -0.758768033514579, -0.488359410619276],
     [0.243197557790237, 0.265514787378716, 0.212899649118482]),
    ("h", [[1, 2]], "does not recycle exactly",
     [-0.854106388316649, -1.06530112806698], [0.367388253326506, 0.559967609104034]),
    ("h", [[1, 2, 3, 4, 5]], "STATS is longer",
     [-0.151066072581709, -0.215345657841833], [0.221714022764512, 0.20665695924351]),
])
def test_emmeans_matrix_of_another_width_is_recycled(spec, weights, warning, mean, se):
    e = _grid()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = e.emmeans(spec, weights=np.array(weights))
    assert [warning in str(x.message) for x in w] == [True] * len(mean)
    np.testing.assert_allclose(r["emmean"], mean, rtol=1e-8)
    np.testing.assert_allclose(r["SE"], se, rtol=1e-8)


def test_emmeans_show_levels(capsys):
    e = _grid()
    assert e.emmeans("g", weights="show.levels") == {"h": ["u", "v"]}
    assert "obtained by averaging over these factor combinations" in capsys.readouterr().out
    assert e.emmeans("1", weights="show") == {"g": list("abcabc"), "h": list("uuuvvv")}
