# SPDX-License-Identifier: GPL-2.0-or-later
"""Two findings of PYFIX12-VERIFY, pinned by fresh R output (metafor 5.3-4); oracle oracle_pyfix13/pyfix13.json, made
by oracle_pyfix13/make_pyfix13.R.

1. conv_delta() and conv_wald() writing into var_names that are not yet in the data: with replace="all" R's
   ``x[[nm]][!is.na(new)] <- new[...]`` on a NULL column gives a column of length k (NA elsewhere), or no column at all
   when nothing is non-missing (then escalc() stops, or setting the ni attribute stops).  Transforms get numpy floats,
   so ``lambda x: 1/x`` at 0 gives Inf (then NA for yi and vi with R's warning) instead of a Python error.
2. Bundled escalc data sets keep R's attr(yi, "ni") (dat.assink2016, dat.bangertdrowns2004, dat.berkey1998,
   dat.raudenbush1985) in DataFrame.attrs, matched to rows by their labels: rma(), rma_mv(), selmodel(prec="ninv" /
   "sqrtninv"), regtest() and conv_delta() use it when yi is given as a column name with data=.
"""
import json
import os
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix13", "pyfix13.json")) as fh:
    O = json.load(fh)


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


def _rerr(msg):
    """R's error text without the call prefix ("escalc(...):\\n")."""
    return msg.split("\n")[-1]


def _check_frame(res, w, ref, cols):
    assert list(res.names) == ref["names"]
    assert w == _w(ref)
    for nm in cols:
        got, exp = np.asarray(res[nm], dtype=float), _a(ref[nm])
        assert np.array_equal(np.isnan(got), np.isnan(exp)), (nm, got, exp)
        np.testing.assert_allclose(got, exp, rtol=1e-7, equal_nan=True)
        ni = res.col_attrs.get(nm, {}).get("ni")
        if ref.get(nm + "_ni") is None:
            assert ni is None, (nm, ni)
        else:
            np.testing.assert_array_equal(np.asarray(ni, float), _a(ref[nm + "_ni"]))


TF = {"exp": np.exp, "inv": lambda x: 1 / x, "log": np.log, "tanh": np.tanh, "ztor": mf.transf_ztor}
VN = {"new": ["y2", "v2"], "own": ["yi", "vi"], "mix": ["yi", "v2"]}
CD = sorted(O["cd"])


@pytest.mark.parametrize("case", CD)
def test_conv_delta_var_names(case):
    dn, tn, rp, vn = case.split("_")
    ref = O["cd"][case]
    data = {k: _a(v) for k, v in O["cdd"][dn].items()}
    kw = {"ni": "ni"} if dn in ("F", "G") else {}
    f = lambda: mf.conv_delta("yi", "vi", data=data, transf=TF[tn], replace=rp, var_names=VN[vn], **kw)  # noqa: E731
    if "error" in ref:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with pytest.raises(ValueError) as e:
                f()
        assert str(e.value) == _rerr(ref["error"])
        return
    res, w = _run(f)
    _check_frame(res, w, ref, [c for c in ref if c not in ("names", "warnings") and not c.endswith("_ni")])


@pytest.mark.parametrize("tn", sorted(O["cdn"]))
def test_conv_delta_no_data_inf(tn):
    ref = O["cdn"][tn]
    res, w = _run(lambda: mf.conv_delta(np.array([0, .5, -.2, np.nan]), np.array([.1, .2, .3, .4]), transf=TF[tn]))
    _check_frame(res, w, ref, ["yi", "vi"])


TW = {"none": False, "log": np.log, "inv": lambda x: 1 / x}
CW = sorted(O["cw"])


@pytest.mark.parametrize("case", CW)
def test_conv_wald_var_names(case):
    dn, tn, rp, vn = case.split("_")
    ref = O["cw"][case]
    data = {k: _a(v) for k, v in O["cwd"][dn].items()}
    k = len(data["out"])
    data = {c: (np.repeat(v, k) if len(v) == 1 else v) for c, v in data.items()}
    if vn != "new":
        data["yi"] = _a([.1, None, .3, None][:k])
        data["vi"] = _a([None, .02, .03, None][:k])
    f = lambda: mf.conv_wald(out="out", ci_lb="lb", ci_ub="ub", pval="p", n="n", data=data, transf=TW[tn],  # noqa: E731
                             replace=rp, var_names=VN[vn])
    if "error" in ref:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            with pytest.raises(ValueError) as e:
                f()
        assert str(e.value) == _rerr(ref["error"])
        return
    res, w = _run(f)
    _check_frame(res, w, ref, [c for c in ref if c not in ("names", "warnings") and not c.endswith("_ni")])


def test_verifier_examples():
    """The two examples of PYFIX12-VERIFY Finding 1."""
    d = {"yi": np.array([.2, .4, .6, .8]), "vi": np.array([np.nan, .02, np.nan, np.nan])}
    v2 = np.asarray(mf.conv_delta("yi", "vi", data=d, transf=np.exp, replace="all", var_names=["y2", "v2"])["v2"])
    assert np.array_equal(np.isnan(v2), [True, False, True, True])
    d = {"yi": np.array([.2, .4, .6, np.nan]), "vi": np.array([.01, .02, .03, .04])}
    y2 = np.asarray(mf.conv_delta("yi", "vi", data=d, transf=np.exp, replace="all", var_names=["y2", "v2"])["y2"])
    np.testing.assert_allclose(y2, [1.2214027581601699, 1.4918246976412703, 1.8221188003905089, np.nan], rtol=1e-12)


# ---- 2. attr(yi, "ni") of the bundled escalc data sets ----
pd = pytest.importorskip("pandas")


def _ld(name):
    return mf.load_dataset(name)


@pytest.mark.parametrize("name", sorted(O["dni"]))
def test_dataset_ni_attribute(name):
    d = _ld(name)
    np.testing.assert_array_equal(mf._rhelp.pandas_ni(d, "yi"), _a(O["dni"][name]))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma("yi", "vi", data=d)
    np.testing.assert_array_equal(np.asarray(fit.ni, float), _a(O["dni"][name]))


def _q(f):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f()


_BD = _ld("dat.bangertdrowns2004")
NIFIT = {
    "bd_rma": lambda: mf.rma("yi", "vi", data=_BD),
    "bd_rma_sub": lambda: mf.rma("yi", "vi", data=_BD, subset=list(range(1, 11)) + list(range(13, 31))),
    "bd_rma_vec": lambda: mf.rma(_BD["yi"], _BD["vi"]),
    "bd_rma_sorted": lambda: mf.rma("yi", "vi", data=_BD.sort_values("yi", kind="stable")),
    "bd_rma_rows": lambda: mf.rma("yi", "vi", data=_BD.iloc[[4, 1, 8, 29, 40, 0, 16, 22]]),
    "rb_rma": lambda: mf.rma("yi", "vi", data=_ld("dat.raudenbush1985")),
    "as_mv": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study/esid", data=_ld("dat.assink2016")),
    "bk_rma": lambda: mf.rma("yi", "vi", data=_ld("dat.berkey1998")),
}


@pytest.mark.parametrize("key", [pytest.param(k, marks=pytest.mark.xfail(
    int(pd.__version__.split(".")[0]) >= 3,
    strict=True, reason="known gap: pandas 3 does not reliably copy DataFrame.attrs to a column taken with df['yi'], so "
                        "a bare column has no ni (R's dat$yi keeps it); use the column name with data=")) if k == "bd_rma_vec"
    else k for k in NIFIT])
def test_fit_ni(key):
    fit = _q(NIFIT[key])
    np.testing.assert_array_equal(np.asarray(fit.ni, float), _a(O["ni_fit"][key]))


def test_ni_dropped_when_rows_relabelled_or_changed():
    """A frame whose rows were relabelled (reset_index after a reorder) or whose yi changed has no ni (no guessing)."""
    d = _BD.sort_values("yi").reset_index(drop=True)
    assert mf._rhelp.pandas_ni(d, "yi") is None
    d2 = _BD.copy()
    d2.loc[0, "yi"] = 9.0
    assert mf._rhelp.pandas_ni(d2, "yi") is None
    assert mf._rhelp.pandas_ni(_BD, "vi") is None
    assert mf._rhelp.pandas_ni(_ld("dat.bcg"), "yi") is None


@pytest.mark.parametrize("key", sorted(O["sel"]))
def test_selmodel_prec_dataset_ni(key):
    ref = O["sel"][key]
    if key.startswith("rb_"):
        fit, ty, pr = _q(lambda: mf.rma("yi", "vi", data=_ld("dat.raudenbush1985"))), "power", "sqrtninv"
    else:
        pr, ty = key.split("_")
        fit = _q(lambda: mf.rma("yi", "vi", data=_BD))
    s = _q(lambda: mf.selmodel(fit, type=ty, prec=pr))
    np.testing.assert_allclose(np.ravel(s.beta), _a(ref["beta"]), rtol=1e-4)
    np.testing.assert_allclose(np.ravel(s.delta), _a(ref["delta"]), rtol=1e-3)
    np.testing.assert_allclose(float(s.tau2), ref["tau2"], rtol=1e-3, atol=1e-6)
    np.testing.assert_allclose(float(s.ll), ref["ll"], rtol=1e-6)


@pytest.mark.parametrize("key", sorted(O["rg"]))
def test_regtest_dataset_ni(key):
    ref = O["rg"][key]
    src, pr, md = key.split("_")
    if src == "bdvec":
        # R: regtest(dat$yi, dat$vi); here the column names with data= (R gives the same for regtest(yi, vi, data=dat))
        res, w = _run(lambda: mf.regtest("yi", "vi", data=_BD, predictor=pr, model=md))
    else:
        fit = _q(lambda: mf.rma("yi", "vi", data=_BD if src == "bd" else _ld("dat.raudenbush1985")))
        res, w = _run(lambda: mf.regtest(fit, predictor=pr, model=md))
    np.testing.assert_allclose([res.zval, res.pval], [ref["zval"], ref["pval"]], rtol=1e-7)


def test_conv_delta_keeps_dataset_ni():
    out = _q(lambda: mf.conv_delta("yi", "vi", data=_ld("dat.raudenbush1985"), transf=np.exp, var_names=["y2", "v2"]))
    np.testing.assert_array_equal(np.asarray(out.col_attrs["y2"]["ni"], float), _a(O["cdds"]))
