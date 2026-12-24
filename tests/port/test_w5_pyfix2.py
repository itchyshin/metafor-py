"""W5 Phase 2 (Python fix lane 2): plot functions.  Every expected value is what R 5.3-4 (R 4.6.0, metafor's own plot
functions run through planning/w3/trace-lib.R) printed for the same input.  Each test fails on the code before the
fixes and passes after.

1. forest() / forest.cumul / cumul() / plot.cumul under na.exclude and na.pass keep the empty row (R drops it only
   under na.omit); forest of a moderator model under na.exclude / na.pass runs.
2. plot.rma(): the radial panel draws its z-axis label with par("cex") * cex.lab (0.83 in the 2 x 2 layout).
3. invalid options: unknown options("na.action"), radial(zlim=, xlim= of length 3), plot(qqplot="foo").
4. error text of forest("a") and funnel("a").
5. digits given as a number keeps the trailing zeros of the axis labels (R: a double); the default digits (2L) and a
   numpy integer (1L) drop them.
"""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor.rma_util import set_na_action

YI = np.array([.2, np.nan, .4, .1, .5, .3])
VI = np.array([.04, .05, .03, .02, .06, .02])
XM = np.array([1., 2, 3, 4, 5, 6])


class _na:
    """options(na.action=) for the length of a with-block."""
    def __init__(self, v):
        self.v = v

    def __enter__(self):
        self.old = set_na_action(self.v)

    def __exit__(self, *a):
        set_na_action(self.old)


def _fit(mods=False):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma(YI, VI, mods="~x" if mods else None, data=dict(x=XM) if mods else None, method="DL")


def _err(f, *a, **k):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            f(*a, **k)
        except Exception as e:  # noqa: BLE001
            return str(e)
    return "no error"


def _records(res, fn):
    return [r for r in res["trace"].records if r["fn"] == fn]


def _axis_labels(res, side=1):
    for r in res["trace"].records:
        if r["fn"] == "axis" and r["args"].get("labels") is not None and r["args"].get("side") == side:
            return [str(v) for v in r["args"]["labels"]]
    raise AssertionError("no axis")


# ---- 1. na.exclude / na.pass ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("act", ["na.exclude", "na.pass"])
def test_forest_keeps_na_row(act):
    with _na(act):
        res = _fit()
        out = mf.forest(res, draw=False)
    assert list(np.asarray(out["rows"], float)) == [1, 2, 3, 4, 5, 6]
    assert list(out["ylim"]) == [-2, 9]
    np.testing.assert_allclose(out["xlim"], [-0.78, 1.57])
    np.testing.assert_allclose(out["usr"], [-0.78, 1.57, -2, 9])


def test_forest_default_na_omit_unchanged():
    out = mf.forest(_fit(), draw=False)
    assert list(np.asarray(out["rows"], float)) == [1, 2, 3, 4, 5]
    assert list(out["ylim"]) == [-2, 8]


@pytest.mark.parametrize("act", ["na.exclude", "na.pass"])
def test_forest_moderator_model_with_na(act):
    with _na(act):
        res = _fit(mods=True)
        out = mf.forest(res, draw=False)
    assert list(np.asarray(out["rows"], float)) == [1, 2, 3, 4, 5, 6]
    assert list(out["ylim"]) == [0, 9]


@pytest.mark.parametrize("act", ["na.exclude", "na.pass"])
def test_cumul_and_its_plots_keep_na_row(act):
    with _na(act):
        res = _fit()
        cu = mf.cumul(res)
        est = np.asarray(cu["estimate"], float)
        fo = mf.forest(cu, draw=False)
        pc = mf.plot(cu, draw=False)
    np.testing.assert_allclose(est, [0.2, np.nan, 0.314285714285714, 0.215384615384615, 0.253333333333333,
                                     0.266666666666667], rtol=1e-12)
    assert list(np.asarray(fo["rows"], float)) == [1, 2, 3, 4, 5, 6]
    assert list(fo["ylim"]) == [0, 9]
    np.testing.assert_allclose(fo["xlim"], [-0.58, 0.98])
    assert len(pc["estim"]) == 6 and np.isnan(pc["estim"][1]) and np.isnan(pc["yval"][1])
    np.testing.assert_allclose(pc["usr"], [0.195428571428572, 0.318857142857143, -1.08, 1.08], rtol=1e-12)


def test_cumul_na_omit_drops_the_study():
    cu = mf.cumul(_fit())
    assert len(cu["estimate"]) == 5


# ---- 2. plot.rma radial panel ----------------------------------------------------------------------------------------
def test_plot_rma_radial_label_cex():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        p = mf.plot(_fit(), draw=False)
        lab = [r for r in _records(p, "mtext") if r["args"].get("side") == 2 and "frac" in str(r["args"].get("text"))]
        r1 = mf.radial(_fit(), draw=False)
        r2 = mf.radial(_fit(), cex_lab=1.5, draw=False)
    assert len(lab) == 1
    np.testing.assert_allclose(np.ravel(lab[0]["args"]["cex"]), [0.83])
    # standalone radial(): par("cex") is 1
    np.testing.assert_allclose(np.ravel(_records(r1, "mtext")[0]["args"]["cex"]), [1.0])
    np.testing.assert_allclose(np.ravel(_records(r2, "mtext")[0]["args"]["cex"]), [1.5])


# ---- 3. invalid options ---------------------------------------------------------------------------------------------
UNKNOWN = "Unknown 'na.action' specified under options()."


def test_unknown_na_action_is_an_error():
    res, rm = _fit(), _fit(mods=True)
    cu = mf.cumul(res)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        lab = mf.rma(ai=[5, 6, 7, 8], bi=[50, 40, 30, 20], ci=[8, 9, 10, 11], di=[45, 35, 25, 15], measure="RR")
    calls = [lambda: mf.forest(res, draw=False), lambda: mf.forest(np.array([.1, .2]), vi=np.array([.1, .1]), draw=False),
             lambda: mf.forest(cu, draw=False), lambda: mf.plot(cu, draw=False),
             lambda: mf.plot(res, draw=False), lambda: mf.baujat(res, draw=False),
             lambda: mf.regplot(rm, draw=False), lambda: mf.labbe(lab, draw=False),
             lambda: mf.funnel(np.array([.1, .2]), vi=np.array([.1, .1]), draw=False)]
    with _na("foo"):
        msgs = [_err(f) for f in calls]
    assert msgs == [UNKNOWN] * len(calls)


def test_funnel_rma_has_no_na_action_check():
    # R: funnel.rma() does not look at options("na.action") (only funnel.default() does)
    res = _fit()
    with _na("foo"):
        assert _err(lambda: mf.funnel(res, draw=False)) == "no error"


def test_na_fail_stops_when_the_plot_has_missing_values():
    res = _fit()
    with _na("na.fail"):
        assert _err(lambda: mf.forest(res, draw=False)) == "Missing values in results."


def test_radial_axis_limits_of_length_three():
    res = _fit()
    assert _err(lambda: mf.radial(res, zlim=(1, 2, 3), draw=False)) == "invalid 'ylim' value"
    assert _err(lambda: mf.radial(res, xlim=(1, 2, 3), draw=False)) == "invalid 'xlim' value"


def test_plot_rma_qqplot_must_be_logical():
    res = _fit()
    assert _err(lambda: mf.plot(res, qqplot="foo", draw=False)) == "argument is not interpretable as logical"
    assert _err(lambda: mf.plot(res, qqplot="TRUE", envelope=False, draw=False)) == "no error"   # R accepts it
    assert _err(lambda: mf.plot(res, qqplot=0, draw=False)) == "no error"


# ---- 4. error text for a string ------------------------------------------------------------------------------------
def test_forest_funnel_string_input():
    assert _err(mf.forest, "a") == "Must specify either 'vi', 'sei', or ('ci.lb','ci.ub')."
    assert _err(mf.funnel, "a") == "Must specify the 'vi' or 'sei' argument."


# ---- 5. digits: a number is an R double (trailing zeros kept), the default 2L is an integer ------------------------
def test_digits_trailing_zeros_forest_funnel_cumul():
    res = _fit()
    cu = mf.cumul(res)
    d = np.int32(1)     # R's 1L
    assert _axis_labels(mf.forest(res, draw=False)) == ["-0.5", "0", "0.5", "1"]
    assert _axis_labels(mf.forest(res, digits=1, draw=False)) == ["-0.5", "0.0", "0.5", "1.0"]
    assert _axis_labels(mf.forest(res, digits=1.0, draw=False)) == ["-0.5", "0.0", "0.5", "1.0"]
    assert _axis_labels(mf.forest(res, digits=d, draw=False)) == ["-0.5", "0", "0.5", "1"]
    assert _axis_labels(mf.forest(res, digits=2, draw=False)) == ["-0.50", "0.00", "0.50", "1.00"]
    assert _axis_labels(mf.forest(res, digits=(2, 1), draw=False)) == ["-0.5", "0.0", "0.5", "1.0"]
    assert _axis_labels(mf.forest(np.array([.2, .4, .1]), vi=np.array([.04, .03, .02]), digits=1, draw=False)) == \
        ["-0.2", "0.0", "0.2", "0.4", "0.6", "0.8"]
    assert _axis_labels(mf.funnel(res, draw=False)) == ["-0.2", "0", "0.2", "0.4", "0.6", "0.8"]
    assert _axis_labels(mf.funnel(res, digits=1, draw=False)) == ["-0.2", "0.0", "0.2", "0.4", "0.6", "0.8"]
    assert _axis_labels(mf.funnel(res, digits=d, draw=False)) == ["-0.2", "0", "0.2", "0.4", "0.6", "0.8"]
    assert _axis_labels(mf.forest(cu, draw=False)) == ["-0.2", "0", "0.2", "0.4", "0.6"]
    assert _axis_labels(mf.forest(cu, digits=1, draw=False)) == ["-0.2", "0.0", "0.2", "0.4", "0.6"]
    assert _axis_labels(mf.plot(cu, draw=False)) == ["0.2", "0.22", "0.24", "0.26", "0.28", "0.3"]
    assert _axis_labels(mf.plot(cu, digits=1, draw=False)) == ["0.2", "0.2", "0.2", "0.3", "0.3", "0.3"]
