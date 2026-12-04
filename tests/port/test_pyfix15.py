# SPDX-License-Identifier: GPL-2.0-or-later
"""Findings of PYFIX14-VERIFY, pinned by fresh R output (metafor 5.3-4, calculus 1.1.0); oracle
oracle_pyfix15/pyfix15.json, made by oracle_pyfix15/make_pyfix15.R.

1. The ``ni`` of the bundled escalc data sets is kept in ``DataFrame.attrs`` as plain tuples (not pandas Series), so
   pandas can compare ``attrs`` in concat / merge: ``pd.concat`` of row subsets keeps R's ``rbind.escalc`` ``ni``.
2. conv_delta(): no numpy RuntimeWarning when the transform is infinite at a numDeriv step point.
3. rma() / rma_mv() / regtest() on the output of conv_delta() / conv_wald() (an RDataFrame) keep attr(yi, "ni").
4. rma.uni location-scale with randhet=TRUE and a fixed omega2 <= 0: R's fit and its "NaNs produced" warning.
5. dat.metap$cholest$p carries R's ``ni``.
6. deltamethod(): calculus's D.num weights, stencil order and fused multiply-add sums, so R's numbers to ~1e-14.
"""
import copy
import io
import json
import math
import os
import pickle
import sys
import warnings

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402
from metafor._rhelp import PANDAS_NI_KEY, pandas_ni  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix15", "pyfix15.json")) as fh:
    O = json.load(fh)

NI_SETS = ["dat.assink2016", "dat.bangertdrowns2004", "dat.berkey1998", "dat.raudenbush1985"]


def _a(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x is None else x for x in v], dtype=float)


def _w(ref):
    w = ref.get("warnings", [])
    return w if isinstance(w, list) else [w]


def _run(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = f()
    return r, [str(x.message) for x in w]


# ---- 1. attrs-safe ni ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", NI_SETS)
def test_ni_attrs_hold_no_pandas_objects(name):
    d = mf.load_dataset(name)
    ent = d.attrs[PANDAS_NI_KEY]["yi"]
    assert all(isinstance(v, tuple) for v in ent.values())
    assert (d.attrs == d.copy().attrs) is True          # one bool, as pandas needs


@pytest.mark.parametrize("name", NI_SETS)
def test_concat_of_row_subsets_is_rbind(name):
    """R: rbind(d[1:3,], d[4:6,]) keeps attr(yi, "ni") (rbind.escalc); rma() on it uses it."""
    d = mf.load_dataset(name)
    ref = O["rbind"][name]
    r = pd.concat([d.iloc[:3], d.iloc[3:6]])
    np.testing.assert_array_equal(pandas_ni(r, "yi"), _a(ref["ni"]))
    fit = mf.rma("yi", "vi", data=r)
    np.testing.assert_array_equal(np.asarray(fit.ni, float), _a(ref["fit_ni"]))
    np.testing.assert_allclose(np.ravel(fit.beta), _a(ref["beta"]), rtol=1e-8)
    np.testing.assert_allclose(fit.tau2, ref["tau2"], rtol=1e-6)


@pytest.mark.parametrize("name", NI_SETS)
def test_pandas_combine_operations_do_not_crash(name):
    """PYFIX14-VERIFY Finding 2: these raised 'The truth value of a Series is ambiguous'."""
    d = mf.load_dataset(name)
    key = d.columns[0]
    pd.concat([d.iloc[:3], d.iloc[3:6]])
    pd.concat([d, d])
    c = pd.concat([d, d.iloc[[0]]], ignore_index=True)
    assert pandas_ni(c, "yi") is None                    # a relabelled extra row: no guessing
    pd.concat([d, d.iloc[[0]]])
    m = d.merge(d[[key, "yi"]].drop_duplicates(key), on=key, suffixes=("", "_r"))
    ni = pandas_ni(m, "yi")
    if ni is not None:                                   # only when rows and yi values still match the stored ones
        full = pandas_ni(d, "yi")
        np.testing.assert_array_equal(ni, full[np.asarray(m.index)])
    d.groupby(key, observed=True).size()


@pytest.mark.parametrize("name", NI_SETS)
def test_copy_pickle_csv_round_trips(name):
    d = mf.load_dataset(name)
    ni = pandas_ni(d, "yi")
    assert ni is not None
    for e in (d.copy(), d.copy(deep=True), copy.deepcopy(d), pickle.loads(pickle.dumps(d))):
        np.testing.assert_array_equal(pandas_ni(e, "yi"), ni)
        pd.concat([e.iloc[:2], d.iloc[2:4]])
    buf = io.StringIO()
    d.to_csv(buf)
    buf.seek(0)
    back = pd.read_csv(buf, index_col=0)
    np.testing.assert_allclose(back["yi"].to_numpy(float), d["yi"].to_numpy(float), equal_nan=True)
    assert pandas_ni(back, "yi") is None                 # a CSV file holds no attributes (R: write.csv drops them too)


def test_pyfix13_subset_sort_behaviour_unchanged():
    d = mf.load_dataset("dat.bangertdrowns2004")
    full = pandas_ni(d, "yi")
    s = d.sort_values("yi", ascending=False)
    np.testing.assert_array_equal(pandas_ni(s, "yi"), full[np.asarray(s.index)])
    sub = d[d["yi"] > 0]
    np.testing.assert_array_equal(pandas_ni(sub, "yi"), full[np.asarray(sub.index)])
    assert pandas_ni(s.reset_index(drop=True), "yi") is None
    e = d.copy()
    e.loc[0, "yi"] = 9.0
    assert pandas_ni(e, "yi") is None


# ---- 2. conv_delta: no numpy warning ------------------------------------------------------------------------------

def test_conv_delta_inf_at_step_point_vector():
    ref = O["cdz"]["vec"]
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        res, w = _run(lambda: mf.conv_delta(np.array([-1, .5, .81, 1.2, np.nan]), np.array([.1, .2, .3, .4, .5]),
                                            transf=mf.transf_rtoz))
    assert w == _w(ref)
    np.testing.assert_allclose(np.asarray(res["yi"], float), _a(ref["yi"]), rtol=1e-7, equal_nan=True)
    np.testing.assert_allclose(np.asarray(res["vi"], float), _a(ref["vi"]), rtol=1e-7, equal_nan=True)


@pytest.mark.parametrize("as_pandas", [False, True])
def test_conv_delta_inf_at_step_point_frame(as_pandas):
    ref = O["cdz"]["frame"]
    dz = {"yi": [.2, -1, .99, 1, -.4], "vi": [.01, .02, .03, .04, np.nan], "n": [20, 30, 40, 50, 60]}
    dz = pd.DataFrame(dz) if as_pandas else dz
    res, w = _run(lambda: mf.conv_delta("yi", "vi", ni="n", data=dz, transf=mf.transf_rtoz, var_names=["z", "vz"]))
    assert w == _w(ref)                                  # R's warning only, no numpy RuntimeWarning
    np.testing.assert_allclose(np.asarray(res["z"], float), _a(ref["z"]), rtol=1e-7, equal_nan=True)
    np.testing.assert_allclose(np.asarray(res["vz"], float), _a(ref["vz"]), rtol=1e-7, equal_nan=True)
    np.testing.assert_array_equal(res.col_attrs["z"]["ni"], _a(ref["z_ni"]))


# ---- 3. refit of conv_delta / conv_wald output keeps ni -----------------------------------------------------------

def _bk_conv():
    return mf.conv_delta("yi", "vi", data=mf.load_dataset("dat.berkey1998"), transf=np.exp, var_names=["y2", "v2"])


def test_rma_on_conv_delta_output_keeps_ni():
    ref = O["refit"]["cd_rma"]
    f = mf.rma("y2", "v2", data=_bk_conv())
    np.testing.assert_array_equal(np.asarray(f.ni, float), _a(ref["ni"]))
    np.testing.assert_allclose(np.ravel(f.beta), _a(ref["beta"]), rtol=1e-8)
    np.testing.assert_allclose(f.tau2, ref["tau2"], rtol=1e-6)
    assert f.measure == ref["measure"]


def test_rma_mv_and_regtest_on_conv_delta_output():
    o = _bk_conv()
    ref = O["refit"]["cd_mv"]
    f = mf.rma_mv("y2", "v2", random="~ 1 | trial", data=o)
    np.testing.assert_array_equal(np.asarray(f.ni, float), _a(ref["ni"]))
    np.testing.assert_allclose(np.ravel(f.beta), _a(ref["beta"]), rtol=1e-6)
    np.testing.assert_allclose(f.sigma2, _a(ref["sigma2"]), rtol=1e-5)
    rg = mf.regtest("y2", "v2", data=o, predictor="ni")
    np.testing.assert_allclose(rg.zval, O["refit"]["cd_regtest"]["zval"], rtol=1e-6)
    np.testing.assert_allclose(rg.pval, O["refit"]["cd_regtest"]["pval"], rtol=1e-6)


def test_conv_delta_replace_all_on_escalc_then_selmodel():
    ref = O["refit"]["bcg_all"]
    bcg = mf.load_dataset("dat.bcg")
    e = mf.escalc("OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
    fr = mf._rhelp.as_frame(e)
    fr.col_attrs.setdefault("yi", {})["ni"] = (bcg["tpos"] + bcg["tneg"] + bcg["cpos"] + bcg["cneg"]).to_numpy(float)
    o = mf.conv_delta("yi", "vi", data=fr, transf=np.exp, replace="all")
    f = mf.rma("yi", "vi", data=o)
    np.testing.assert_array_equal(np.asarray(f.ni, float), _a(ref["ni"]))
    np.testing.assert_allclose(np.ravel(f.beta), _a(ref["beta"]), rtol=1e-8)
    assert f.measure == ref["measure"]
    s = O["refit"]["bcg_sel"]
    sm = mf.selmodel(f, type="power", prec="ninv")    # stopped before: prec="ninv" needs the ni
    np.testing.assert_allclose(np.ravel(sm.beta), _a(s["beta"]), rtol=1e-4)
    np.testing.assert_allclose(np.ravel(sm.delta), _a(s["delta"]), rtol=1e-3)
    np.testing.assert_allclose(float(sm.ll), s["ll"], rtol=1e-6)


def test_conv_delta_on_dataset_and_conv_wald_refit():
    ref = O["refit"]["rz"]
    o = mf.conv_delta("yi", "vi", data=mf.load_dataset("dat.raudenbush1985"), transf=mf.transf_rtoz,
                      var_names=["z", "vz"])
    f = mf.rma("z", "vz", data=o)
    np.testing.assert_array_equal(np.asarray(f.ni, float), _a(ref["ni"]))
    np.testing.assert_allclose(np.ravel(f.beta), _a(ref["beta"]), rtol=1e-6)
    ref = O["refit"]["cw"]
    wd = {"out": [.5, .8, 1.1, 1.2, .9], "lb": [.3, .5, .7, .9, .4], "ub": [.8, 1.3, 1.7, 1.6, 1.9],
          "n": [30, 40, 50, 60, 70]}
    cw = mf.conv_wald(out="out", ci_lb="lb", ci_ub="ub", n="n", data=wd, transf=np.log)
    f = mf.rma("yi", "vi", data=cw)
    np.testing.assert_array_equal(np.asarray(f.ni, float), _a(ref["ni"]))
    np.testing.assert_allclose(np.ravel(f.beta), _a(ref["beta"]), rtol=1e-8)
    np.testing.assert_allclose(f.tau2, ref["tau2"], rtol=1e-6)


# ---- 4. fixed omega2 <= 0 -----------------------------------------------------------------------------------------

def _ls_case(key):
    bcg = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=mf.load_dataset("dat.bcg"))
    cu = mf.escalc("ROM", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                   data=mf.load_dataset("dat.curtis1998"))
    calls = {
        "bcg_m1": lambda: mf.rma("yi", "vi", scale="~ ablat", randhet=True, omega2=-1, data=bcg),
        "bcg_m001": lambda: mf.rma("yi", "vi", scale="~ ablat", randhet=True, omega2=-0.01, data=bcg),
        "bcg_0": lambda: mf.rma("yi", "vi", scale="~ ablat", randhet=True, omega2=0, data=bcg),
        "bcg_m1_ml_mods": lambda: mf.rma("yi", "vi", mods="~ year", scale="~ ablat", randhet=True, omega2=-0.5,
                                         method="ML", data=bcg),
        "bcg_m1_optbeta": lambda: mf.rma("yi", "vi", scale="~ ablat", randhet=True, omega2=-2, optbeta=True, data=bcg),
        "curtis_m1": lambda: mf.rma("yi", "vi", scale="~ fungrp", randhet=True, omega2=-0.1, data=cu),
    }
    return calls[key]


@pytest.mark.parametrize("key", sorted(O["ls"]))
def test_fixed_nonpositive_omega2(key):
    ref = O["ls"][key]
    f, w = _run(_ls_case(key))
    assert w == _w(ref)
    np.testing.assert_allclose(np.ravel(f.beta), _a(ref["beta"]), rtol=1e-5)
    np.testing.assert_allclose(np.ravel(f.alpha), _a(ref["alpha"]), rtol=1e-5, atol=1e-8)
    np.testing.assert_allclose(np.ravel(f.tau2), _a(ref["tau2"]), rtol=1e-5)
    np.testing.assert_allclose(float(mf.logLik(f)), ref["ll"], rtol=1e-8)
    np.testing.assert_allclose(np.ravel(f.se), _a(ref["se"]), rtol=2e-3)          # Hessian-based (project rule)
    np.testing.assert_allclose(np.ravel(f.se_alpha), _a(ref["se_alpha"]), rtol=2e-3)
    assert f.omega2 == ref["omega2"]
    assert np.isnan(f.se_omega2) and ref["se_omega2"] is None


def test_fixed_negative_omega2_prints_like_r():
    f, _ = _run(_ls_case("bcg_m1"))
    assert "omega^2   -1.0000      NA      ---     ---       NA      NA" in str(f)


# ---- 5. dat.metap$cholest$p ---------------------------------------------------------------------------------------

def test_metap_cholest_p_has_r_ni():
    ref = _a(O["metap"]["ni"])
    for d in (mf.load_dataset("dat.metap", "cholest"), mf.load_dataset("dat.metap")["cholest"]):
        np.testing.assert_array_equal(pandas_ni(d, "p"), ref)
        np.testing.assert_array_equal(pandas_ni(d, "p"), (d["ntreat"] + d["ncontrol"]).to_numpy(float))
        assert pandas_ni(d.iloc[[3, 1]], "p").tolist() == [ref[3], ref[1]]


# ---- 6. deltamethod against R's calculus-based deltamethod() ------------------------------------------------------

_DMF = {"A": lambda a, b, c: [a / (1 + b), math.exp(c) * a], "Z": lambda a, b: a * b + math.sin(a),
        "L": lambda a, b: [a * b, math.log(a)], "S": lambda x: np.log(x), "T": lambda a, b: math.atan2(a, b),
        "C": lambda b0, b1, b2, b3: [b2 / b3, math.exp(b0 + b1)]}


def _fit_cu():
    cu = mf.escalc("ROM", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                   data=mf.load_dataset("dat.curtis1998"))
    return mf.rma("yi", "vi", mods="~ fungrp", data=cu)


def _close(got, exp, rtol):
    got, exp = np.ravel(np.asarray(got, float)), np.ravel(exp)
    scale = np.max(np.abs(exp))
    np.testing.assert_allclose(got, exp, rtol=rtol, atol=1e-10 * scale)   # atol only for entries that are 0 + noise


@pytest.mark.parametrize("key", sorted(O["dm"]))
def test_deltamethod_equals_calculus(key):
    """PYFIX14-VERIFY Finding 6: 8 of 29 cases differed by 2e-8 to 5e-7.  With calculus's weights (solve() output,
    including the 2.4e-16 centre weight), its stencil order, its per-point division in the cross terms and R's fused
    multiply-add sums the gap is about 1e-14 (on arm64 macOS).  Vector cases are checked to 1e-12; the model case to
    1e-9 (the fit itself agrees with R to about 1e-13)."""
    ref = O["dm"][key]
    nm, o = key.split("_o")
    if nm == "fit":
        d, rtol = mf.deltamethod(_fit_cu(), fun=lambda b0, b1, b2: [b1 / b2, math.exp(b0 + b1)], order=int(o)), 1e-9
    else:
        b = _a(ref["b"])
        V = _a(ref["V"]).reshape((len(b), len(b)), order="F")
        d, rtol = mf.deltamethod(b, V, fun=_DMF[nm], order=int(o)), 1e-12
    _close(d.tab["coef"], _a(ref["coef"]), rtol)
    _close(d.tab["se"], _a(ref["se"]), rtol)
    _close(d.tab["ci_lb"], _a(ref["ci_lb"]), rtol)
    _close(d.tab["ci_ub"], _a(ref["ci_ub"]), rtol)
    _close(np.asarray(d.vcov_, float).ravel(order="F"), _a(ref["vcov"]), rtol)
