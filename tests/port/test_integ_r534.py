# SPDX-License-Identifier: GPL-2.0-or-later
"""Integrator pass (2026-11-28): behaviour changes checked through the user path against R 5.3-4.

Oracle: oracle_integ/integ_r534.json, made by oracle_integ/make_integ_r534.R (simulated data only).
Covers: R's subset= rule (1-based, negative drops, boolean masks) in escalc, rma, rma_mv, rma_mh, rma_peto and
rma_glmm; 1-based rma_mv ids and default labels; R's 'vi' name check in regtest, ranktest, fsn, tes, hettest and
conv_delta; selmodel labels after the ML refit; emmprep on rma_mv; regplot on rma_glmm with a moderator;
print(gosh(...)); print(fitstats(...)); bounded rma.ls warnings; the dataset and MetaforWarning exports.

Tolerances: closed-form fits 1e-8 relative; rma_mv 1e-5 (its variance components stop about 1e-6 from R's, the
known rma.mv optimizer gap, as in tests/crosslang/test_regress_predict_mv.py)."""

import json
import os
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _warn

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_integ", "integ_r534.json")))
D = {k: (np.asarray(v, dtype=float) if k not in ("slab",) else list(v)) for k, v in O["data"].items()}
SUBSETS = {"s3": [1, 2, 3], "s123": [1, 2, 3, 4, 5, 6], "sneg1": [-1], "sunsorted": [7, 2, 9, 4, 1, 6], "sneg24": [-2, -4]}


def close(a, b, rtol):
    np.testing.assert_allclose(np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(b, float)), rtol=rtol,
                               atol=1e-12)


def lines(obj):
    return str(obj).split("\n")


def rlines(r):
    """R's capture.output(print(...)) as a list of lines (jsonlite unboxes a one-line capture)."""
    return [r] if isinstance(r, str) else list(r)


def fit_check(f, R, rtol, labels=True):
    close(f.beta, R["beta"], rtol)
    close(f.se, R["se"], rtol)
    assert int(f.k) == R["k"]
    if R.get("tau2") is not None and getattr(f, "tau2", None) is not None:
        close(f.tau2, R["tau2"], max(rtol, 1e-6))
    if labels:
        assert [int(i) for i in np.atleast_1d(np.asarray(f.ids))] == list(np.atleast_1d(R["ids"]))
        assert [str(s) for s in np.asarray(f.slab)] == rlines(R["slab"])


def quiet(fn, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return fn(*a, **kw)


# ---- IF-01: subset= follows R in every fitter ------------------------------------------------------------------

@pytest.mark.parametrize("name", list(SUBSETS))
def test_subset_escalc(name):
    R = O["subset"][name]["escalc"]
    e = mf.escalc("OR", ai="ai", bi="bi", ci="ci", di="di", data=D, subset=SUBSETS[name])
    close(e["yi"], R["yi"], 1e-12)
    close(e["vi"], R["vi"], 1e-12)
    assert len(np.asarray(e["yi"])) == R["n"]


@pytest.mark.parametrize("name", list(SUBSETS))
def test_subset_rma(name):
    R = O["subset"][name]["rma"]
    f = mf.rma("yi", "vi", data=D, subset=SUBSETS[name])
    fit_check(f, R, 1e-8)
    assert lines(f) == rlines(R["print"])


@pytest.mark.parametrize("name", list(SUBSETS))
def test_subset_rma_mv(name):
    R = O["subset"][name]["rma_mv"]
    f = quiet(mf.rma_mv, "yi", "vi", random="~ 1 | cl/es", data=D, subset=SUBSETS[name])
    fit_check(f, R, 1e-5)
    np.testing.assert_allclose(f.sigma2, R["sigma2"], rtol=1e-4, atol=1e-8)   # both components sit at 0 here


@pytest.mark.parametrize("name", list(SUBSETS))
def test_subset_rma_mh(name):
    R = O["subset"][name]["rma_mh"]
    f = mf.rma_mh(ai="ai", bi="bi", ci="ci", di="di", data=D, subset=SUBSETS[name])
    fit_check(f, R, 1e-8)
    assert lines(f) == rlines(R["print"])


@pytest.mark.parametrize("name", list(SUBSETS))
def test_subset_rma_peto(name):
    R = O["subset"][name]["rma_peto"]
    f = mf.rma_peto(ai="ai", bi="bi", ci="ci", di="di", data=D, subset=SUBSETS[name])
    fit_check(f, R, 1e-8)


@pytest.mark.parametrize("name", list(SUBSETS))
def test_subset_rma_glmm(name):
    R = O["subset"][name]["rma_glmm"]
    f = mf.rma_glmm(measure="PLO", xi="ai", ni="n1i", data=D, subset=SUBSETS[name], method="EE")
    fit_check(f, R, 1e-6)


def test_subset_boolean_mask_and_order():
    """A boolean mask selects the same studies as the 1-based numbers; the order of the numbers does not matter."""
    m = np.zeros(10, dtype=bool)
    m[[0, 1, 3, 5, 6, 8]] = True
    a = mf.rma("yi", "vi", data=D, subset=m)
    b = mf.rma("yi", "vi", data=D, subset=[7, 2, 9, 4, 1, 6])
    close(a.beta, b.beta, 1e-14)
    assert list(a.ids) == list(b.ids) == [1, 2, 4, 6, 7, 9]


def test_subset_errors_like_r():
    with pytest.raises(ValueError, match="Cannot mix positive and negative values in 'subset' argument."):
        mf.rma("yi", "vi", data=D, subset=[1, -2])
    with pytest.raises(ValueError, match="includes values larger than k = 10"):
        mf.rma_mv("yi", "vi", data=D, subset=[11])
    with pytest.raises(ValueError, match="Stopped because k = 0 after subsetting."):
        mf.rma_mh(ai="ai", bi="bi", ci="ci", di="di", data=D, subset=np.zeros(10, dtype=bool))


# ---- rma_mv ids are 1-based, default labels keep the original numbers -------------------------------------------

def test_rma_mv_ids_one_based():
    R = O["mv_ids"]
    m0 = quiet(mf.rma_mv, "yi", "vi", random="~ 1 | cl/es", data=D)
    m1 = quiet(mf.rma_mv, "yi", "vi", random="~ 1 | cl/es", data=D, subset=[-1])
    assert list(m0.ids) == R["ids0"] and [int(s) for s in m0.slab] == R["slab0"]
    assert list(m1.ids) == R["ids1"] and [int(s) for s in m1.slab] == R["slab1"]
    assert m1.slab_null is R["slab_null1"]


def test_rma_mv_influence_after_one_based_ids():
    """cooks.distance / rstudent of rma.mv index the data by ids - 1 (they used the ids as 0-based positions)."""
    m1 = quiet(mf.rma_mv, "yi", "vi", random="~ 1 | cl/es", data=D, subset=[-1])
    m0 = quiet(mf.rma_mv, "yi", "vi", random="~ 1 | cl/es", data=D)
    cd1 = quiet(mf.cooks_distance, m1)
    cd0 = quiet(mf.cooks_distance, m0, cluster="cl")          # 'cluster' looked up in the model data, as in R
    cd0b = quiet(mf.cooks_distance, m0, cluster=D["cl"])
    assert str(cd1) and str(cd0) == str(cd0b)


# ---- EWM-03: R's 'vi' name check in the bias tests and conv.delta ---------------------------------------------------

def _vi_warnings(fn):
    _warn._RUNVICHECK[0] = True
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        fn()
    return [str(m.message) for m in w if issubclass(m.category, mf.MetaforWarning) and "'vi' argument" in str(m.message)]


@pytest.mark.parametrize("name, call", [
    ("regtest", lambda: mf.regtest("yi", "sei", data=D)),
    ("ranktest", lambda: mf.ranktest("yi", "sei", data=D)),
    ("fsn", lambda: mf.fsn("yi", "sei", data=D)),
    ("tes", lambda: mf.tes("yi", "sei", data=D)),
    ("hettest", lambda: mf.hettest("yi", "sei", data=D, boot=False)),
    ("conv_delta", lambda: mf.conv_delta("yi", "sei", data=D, transf=np.exp)),
    ("regtest_ok", lambda: mf.regtest("yi", "vi", data=D)),
])
def test_chkviarg(name, call):
    assert _vi_warnings(call) == rlines(O["vicheck"][name])


def test_regtest_data_columns_give_r_result():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert mf.regtest("yi", "sei", data=D).zval == pytest.approx(O["regtest_sei"], rel=1e-8)


# ---- PYD-1: selmodel keeps the labels (and slab_null) of the input model after the ML refit -------------------------

def test_selmodel_labels_after_refit():
    R = O["selmodel"]
    s1 = quiet(mf.selmodel, mf.rma("yi", "vi", data=D, slab="slab"), type="stepfun", steps=[0.5, 1])
    s2 = quiet(mf.selmodel, mf.rma("yi", "vi", data=D, subset=[-2], slab="slab"), type="stepfun", steps=[0.5, 1])
    s3 = quiet(mf.selmodel, mf.rma("yi", "vi", data=D), type="stepfun", steps=[0.5, 1])
    assert [str(s) for s in s1.slab] == R["slab1"] and bool(s1.slab_null) is R["null1"]
    assert [str(s) for s in s2.slab] == R["slab2"] and [int(i) for i in s2.ids] == R["ids2"]
    # unlabelled input: the same labels 1..k as R; slab_null stays True (R turns it to FALSE: PYD-1)
    assert [int(s) for s in s3.slab] == R["slab3"] and R["null3"] is False and bool(s3.slab_null) is True


# ---- M-G20: emmprep on rma.mv ---------------------------------------------------------------------------------------

def test_emmprep_rma_mv():
    R = O["emm"]
    d = dict(D)
    d["grp"] = np.where(D["cl"] > 2, "hi", "lo")
    mm = quiet(mf.rma_mv, "yi", "vi", mods="~ grp", random="~ 1 | cl/es", data=d)
    import io
    buf = io.StringIO()
    g = mf.emmprep(mm, verbose=True, file=buf)
    assert buf.getvalue().split("\n")[:-1] == list(R["verbose"])
    em = g.emmeans("grp")
    assert list(em["grp"]) == R["grp"]
    close(em["emmean"], R["emmean"], 1e-5)
    close(em["SE"], R["SE"], 1e-5)
    close(em["asymp.LCL"], R["lcl"], 1e-5)
    close(em["asymp.UCL"], R["ucl"], 1e-5)


# ---- M-G09: regplot on rma.glmm with a moderator ---------------------------------------------------------------------

def test_regplot_rma_glmm():
    R = O["regplot_glmm"]
    gm = mf.rma_glmm(measure="PLO", xi="ai", ni="n1i", mods="~ x", data=D, method="EE")
    close(gm.beta, R["beta"], 1e-6)
    rp = mf.regplot(gm, draw=False)
    close(rp["xi"], R["xi"], 1e-12)
    close(rp["yi"], R["yi"], 1e-12)


# ---- NEW-01, PS-22: print(gosh()), print(fitstats()) --------------------------------------------------------------

def test_print_gosh():
    r8 = mf.rma("yi", "vi", data=D, subset=list(range(1, 9)))
    assert lines(mf.gosh(r8, progbar=False)) == rlines(O["gosh_print"])


def test_print_fitstats():
    assert lines(mf.fitstats(mf.rma("yi", "vi", data=D, slab="slab"))) == rlines(O["fitstats_print"])
    two = mf.fitstats(mf.rma("yi", "vi", data=D, method="ML"), mf.rma("yi", "vi", mods="~ x", data=D, method="ML"))
    assert lines(two) == rlines(O["fitstats2_print"])
    assert two["obj1"]["logLik"] == mf.logLik(mf.rma("yi", "vi", data=D, method="ML"))


# ---- NEW-02: a bounded rma.ls fit gives R's warnings and no numpy RuntimeWarnings ----------------------------------

def test_bounded_rma_ls_warnings():
    R = O["ls_bounded"]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f = mf.rma("yi", "vi", mods="~ x", scale="~ x", data=D, control={"alpha.min": [-3, -3], "alpha.max": [3, 0]})
    assert [str(m.message) for m in w] == rlines(R["warnings"])
    assert all(issubclass(m.category, mf.MetaforWarning) for m in w)
    # R's nlminb stops inside the bounds (alpha = R["alpha"]), although R's own logLik is higher at (-3, 0)
    # (POSSIBLE-R-ISSUES.md, INTEG-1).  Since 2026-11-30 the optimizer here is the translation of R's nlminb(), so
    # the fit stops where R stops (before that a stand-in went on to the bound and the test checked the likelihood
    # there).
    close(f.alpha, R["alpha"], 1e-6)
    assert f.fit_stats["REML"]["ll"] == pytest.approx(R["ll"], rel=1e-8)
    assert f.fit_stats["REML"]["ll"] < R["ll_at_bound"]


# ---- exports -------------------------------------------------------------------------------------------------------

def test_exports():
    for nm in ("MetaforWarning", "load_dataset", "list_datasets", "dataset_info", "vcv_phylo"):
        assert hasattr(mf, nm) and nm in mf.__all__
    assert issubclass(mf.MetaforWarning, UserWarning)
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert mf.dataset_info("dat.metap") is None           # was KeyError: 'source'
    assert buf.getvalue().startswith("dat.metap: Example Data for the Meta-Analysis of Significance Values")
    assert "dat.bcg" in mf.list_datasets()
