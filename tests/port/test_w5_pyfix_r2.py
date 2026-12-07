"""W5 Python fixes from the two R-comparison r2 lanes (py-printers-selperm-r2, py-plot-returns-dispatch-r2).  Expected texts and
values are R 4.6.0 + metafor 5.3-4 (out-r.json of the lanes; the format() values were also checked against R's format() on
400 random vectors).

A class-check texts   B format_real   C plot_permutest beta name / missing QM.perm   D match.arg quotes   E cbind(escalc, data.frame)
"""
import copy
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor.reshape import RFrame
from metafor.tr_missing_plot_methods import plot_permutest, plot_vif

warnings.simplefilter("ignore")

D6 = {"yi": np.array([-0.88931133, -1.58538866, -1.34807315, -1.44155119, -0.21754732, -0.78611559]),
      "vi": np.array([0.32558, 0.19458, 0.41537, 0.02001, 0.05121, 0.00691]), "ablat": np.array([44.0, 55, 42, 52, 13, 44])}


def _err(f, *a, **k):
    try:
        f(*a, **k)
    except Exception as e:  # noqa: BLE001
        return str(e)
    return "no error"


def _pt():
    return mf.permutest(mf.rma_uni("yi", "vi", mods="~ablat", data=D6), exact=True)


# ---- A
@pytest.mark.parametrize("f, arg, cls", [
    (mf.render_permutest, 1, "permutest.rma.uni"), (mf.render_profile, 1, "profile.rma"),
    (mf.render_selmodel, 1, "rma.uni"), (mf.confint_selmodel, 1, "rma.uni.selmodel")])
def test_class_check_text(f, arg, cls):
    nm = "object" if f is mf.confint_selmodel else "x"
    assert _err(f, arg) == "Argument '%s' must be an object of class \"%s\"." % (nm, cls)


def test_plot_selmodel_class_check_text():
    fit = mf.rma_uni(yi=[0.1, 0.3, 0.2, 0.5], vi=[0.01, 0.02, 0.015, 0.03])
    want = "Argument 'x' must be an object of class \"rma.uni.selmodel\"."
    assert _err(mf.plot_selmodel, fit, draw=False) == want
    assert _err(mf.plot_selmodel, RFrame(["a"], [np.array([1, 2, 3])]), draw=False) == want


# ---- B
@pytest.mark.parametrize("v, d, want", [
    ([-0.0], 7, ["0"]), ([-0.0, 1.0], 7, ["0", "1"]), ([0.95], 1, ["1"]), ([99.5, 0.5], 2, [" 99.5", "  0.5"]),
    ([98765.0], 1, ["98765"]), ([99999.5, -27.7], 3, [" 99999.5", "   -27.7"]), ([-0.0, 1e22], 7, ["0e+00", "1e+22"]),
    ([9996.0], 3, ["9996"]), ([99.5, 0.5], 7, ["99.5", " 0.5"])])
def test_format_real_matches_R(v, d, want):
    assert mf.format_real(v, digits=d) == want


# ---- C
def test_plot_permutest_beta_by_name():
    plot_permutest(_pt(), beta="ablat", draw=False)


def test_plot_permutest_QM_without_QM_perm():
    p2 = copy.copy(_pt())
    p2.QM_perm = None
    plot_permutest(p2, QM=True, draw=False)


# ---- D
def test_match_arg_curly_quotes():
    assert _err(plot_permutest, _pt(), alternative="foo", draw=False) == "'arg' should be one of “two.sided”, “less”, “greater”"
    fit = mf.rma_uni("yi", "vi", mods="~ablat", data=D6)
    assert _err(plot_vif, mf.vif(fit), tail="foo", draw=False) == "'arg' should be one of “lower”, “upper”"


# ---- E
def test_cbind_escalc_data_frame():
    es = mf.escalc("GEN", yi=[0.1, 0.2, 0.3], vi=[0.01, 0.02, 0.03])
    r = mf.cbind(es, RFrame(["z", "w"], [np.array([1, 2, 3]), np.array([4, 5, 6])]))
    assert r._meta.names == ["yi", "vi", "z", "w"]
    r1 = mf.cbind(es, RFrame(["z"], [np.array([1, 2, 3])]))
    assert r1._meta.names == ["yi", "vi", "z"] and list(np.ravel(r1._meta.cols[-1])) == [1, 2, 3]
