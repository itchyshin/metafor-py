# SPDX-License-Identifier: GPL-2.0-or-later
"""Review findings, checked against real R (metafor 5.3-4); oracle file oracle_pyfix7/pyfix7.json, made by
oracle_pyfix7/make_pyfix7.R.

1. The "Extra argument" message of rma() writes the name in quotes, as R does: "Extra argument ('kn') disregarded."
2. rma_mh(), rma_peto() and rma_glmm() fitted under ``options(na.action)``.  R's diagnostics read the option when
   they are called, so the oracle values (option set for both) are checked with it in force at the call.  A value
   given in the call of a diagnostic still wins, with the option never set the result is that of "na.omit", and
   "na.fail" stops a fit with missing studies with R's message.
3. Found while writing 2: leave1out(), cumul() and rstudent() of a rma_mh() fit with measure IRR or IRD gave NaN
   for every study (the refit asked for 2x2 cells).  The IRR case of 2 pins R's values.
   leave1out() and cumul() of a rma_mh() / rma_peto() fit made with ``subset`` stopped with an IndexError (the
   subset of the fit was not read).  The RD case of 2 (``subset=[-1]``) pins R's values.

Tolerances: closed-form results (rma_mh, rma_peto) rtol 1e-9; rma_glmm (iterative) rtol 1e-5.
Runs under pytest.
"""
import contextlib
import json
import os
import sys
import warnings

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as _mf  # noqa: E402


class _FitOptions:
    """Namespace of metafor in which a fitter given ``na_action=`` runs with options(na.action) set to it (R's rma.uni,
    rma.mh, rma.peto, rma.mv and rma.glmm have no na.action argument; they read the option)."""

    _FIT = ("rma", "rma_uni", "rma_mh", "rma_peto", "rma_mv", "rma_glmm")

    def __getattr__(self, name):
        f = getattr(_mf, name)
        if name not in self._FIT:
            return f

        def run(*a, **kw):
            na = kw.pop("na_action", None)
            if na is None:
                return f(*a, **kw)
            old = _mf.set_na_action(na)
            try:
                return f(*a, **kw)
            finally:
                _mf.set_na_action(old)
        return run


mf = _FitOptions()


@contextlib.contextmanager
def _option(na):
    """options(na.action=na) around a method call: R reads the option when the method is called, not at the fit."""
    old = _mf.set_na_action(na)
    try:
        yield
    finally:
        _mf.set_na_action(old)

with open(os.path.join(HERE, "oracle_pyfix7", "pyfix7.json")) as fh:
    O = json.load(fh)


def _arr(v):
    return np.array([np.nan if x is None else x for x in (v if isinstance(v, list) else [v])], dtype=float)


TAB = {k: _arr(v) for k, v in O["tab"].items()}
RAT = {k: _arr(v) for k, v in O["rat"].items()}
YV = {k: _arr(v) for k, v in O["yv"].items()}
NAS = ("na.omit", "na.exclude", "na.pass")


def _quiet(f, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **kw)


def _caught(f):
    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        res = f()
    return res, [str(r.message) for r in rec]


# ---------------------------------------------------------------------------------------------------------------
# 1. extra arguments of rma()
# ---------------------------------------------------------------------------------------------------------------
EXTRA = {
    "one": lambda: mf.rma("yi", "vi", data=YV, method="DL", kn=True),
    "two": lambda: mf.rma("yi", "vi", data=YV, method="DL", zz=1, qq=2),
    "update": lambda: mf.update(_quiet(mf.rma, "yi", "vi", data=YV, method="DL", level=90), lev=80),
}


@pytest.mark.parametrize("name", sorted(EXTRA))
def test_extra_argument_message(name):
    ref = O["extra"][name]
    res, w = _caught(EXTRA[name])
    assert w == ref["warnings"], (w, ref["warnings"])
    np.testing.assert_allclose(float(np.ravel(res.beta)[0]), ref["beta"], rtol=1e-9)
    np.testing.assert_allclose(float(np.ravel(res.se)[0]), ref["se"], rtol=1e-9)


def test_extra_argument_texts_of_r():
    assert O["extra"]["one"]["warnings"] == ["Extra argument ('kn') disregarded."]
    assert O["extra"]["two"]["warnings"] == ["Extra arguments ('zz', 'qq') disregarded."]
    assert O["extra"]["update"]["warnings"] == ["Extra argument ('lev') disregarded."]


# ---------------------------------------------------------------------------------------------------------------
# 2. options(na.action) in force when the diagnostics are called (rma_mh, rma_peto, rma_glmm)
# ---------------------------------------------------------------------------------------------------------------
FITS = {
    "mh_or": lambda **kw: mf.rma_mh(ai="a", bi="b", ci="c", di="d", data=TAB, **kw),
    "mh_rd": lambda **kw: mf.rma_mh(measure="RD", ai="a", bi="b", ci="c", di="d", data=TAB, subset=[-1], **kw),
    "mh_irr": lambda **kw: mf.rma_mh(measure="IRR", x1i="x1", x2i="x2", t1i="t1", t2i="t2", data=RAT, **kw),
    "peto": lambda **kw: mf.rma_peto(ai="a", bi="b", ci="c", di="d", data=TAB, **kw),
    "glmm": lambda **kw: mf.rma_glmm(measure="OR", ai="a", bi="b", ci="c", di="d", data=TAB, model="UM.FS", **kw),
    "glmm_x": lambda **kw: mf.rma_glmm(measure="OR", ai="a", bi="b", ci="c", di="d", mods="~ x", data=TAB,
                                       model="UM.FS", **kw),
}
MHQ = {
    "resid": lambda r, kw: mf.residuals(r, **kw),
    "resid_rstandard": lambda r, kw: mf.residuals(r, type="rstandard", **kw),
    "resid_rstudent": lambda r, kw: mf.residuals(r, type="rstudent", **kw),
    "fitted": lambda r, kw: mf.fitted(r, **kw),
    "weights": lambda r, kw: mf.weights(r, **kw),
    "rstandard_resid": lambda r, kw: mf.rstandard(r, **kw)["resid"],
    "rstandard_se": lambda r, kw: mf.rstandard(r, **kw)["se"],
    "rstandard_z": lambda r, kw: mf.rstandard(r, **kw)["z"],
    "rstudent_resid": lambda r, kw: mf.rstudent(r, **kw)["resid"],
    "rstudent_se": lambda r, kw: mf.rstudent(r, **kw)["se"],
    "rstudent_z": lambda r, kw: mf.rstudent(r, **kw)["z"],
    "l1_estimate": lambda r, kw: mf.leave1out(r, **kw)["estimate"],
    "l1_Q": lambda r, kw: mf.leave1out(r, **kw)["Q"],
    "cumul_estimate": lambda r, kw: mf.cumul(r, **kw)["estimate"],
    "cumul_se": lambda r, kw: mf.cumul(r, **kw)["se"],
}
GLQ = {"resid": MHQ["resid"], "fitted": MHQ["fitted"]}
CASES = [(f, q) for f in sorted(FITS) for q in sorted(GLQ if f.startswith("glmm") else MHQ)]
PAIRS = sorted(O["cross"]["mh_or"])
_CACHE = {}


def _fit(name, na):
    if (name, na) not in _CACHE:
        _CACHE[name, na] = _quiet(FITS[name], **({} if na is None else dict(na_action=na)))
    return _CACHE[name, na]


def _vals(v):
    vals = getattr(v, "values", None)
    return np.asarray(v if vals is None else (list(vals()) if callable(vals) else vals), dtype=float).ravel()


def _check(fit, quant, ref, kw, r):
    ref = _arr(ref[quant])
    got = _vals(_quiet((GLQ if fit.startswith("glmm") else MHQ)[quant], r, kw))
    assert got.shape == ref.shape, (fit, quant, got.shape, ref.shape)
    assert np.array_equal(np.isnan(got), np.isnan(ref)), (fit, quant)
    rtol = 1e-5 if fit.startswith("glmm") else 1e-9
    np.testing.assert_allclose(got, ref, rtol=rtol, atol=rtol * 1e-2, equal_nan=True)


def test_oracle_shape():
    assert set(O["same"]) == set(O["cross"]) == set(FITS)
    for f, q in CASES:   # the setting changes the length: k values under na.omit, k.f under na.exclude / na.pass
        o = O["same"][f]
        assert len(o["na.omit"][q]) == o["na.omit"]["k"] < o["na.omit"]["k_f"]
        assert len(o["na.exclude"][q]) == len(o["na.pass"][q]) == o["na.omit"]["k_f"]
    assert PAIRS == sorted(a + ">" + b for a in NAS for b in NAS if a != b)


@pytest.mark.parametrize("na", NAS)
@pytest.mark.parametrize("fit,quant", CASES)
def test_fit_time_na_action_is_the_default(fit, quant, na):
    r = _fit(fit, na)
    with _option(na):
        _check(fit, quant, O["same"][fit][na], {}, r)


@pytest.mark.parametrize("fit,quant", CASES)
def test_default_fit_is_unchanged(fit, quant):
    _check(fit, quant, O["same"][fit]["na.omit"], {}, _fit(fit, None))


@pytest.mark.parametrize("pair", PAIRS)
@pytest.mark.parametrize("fit,quant", CASES)
def test_call_time_na_action_wins(fit, quant, pair):
    # R: fitted under A, options(na.action=B) set before the diagnostic
    a, b = pair.split(">")
    _check(fit, quant, O["cross"][fit][pair], dict(na_action=b), _fit(fit, a))


@pytest.mark.parametrize("na", [None] + list(NAS))
@pytest.mark.parametrize("fit", sorted(FITS))
def test_fit_values_do_not_depend_on_na_action(fit, na):
    r = _fit(fit, na)
    ref = O["same"][fit]["na.omit" if na is None else na]
    rtol = 1e-5 if fit.startswith("glmm") else 1e-9
    np.testing.assert_allclose(np.ravel(r.beta), _arr(ref["beta"]), rtol=rtol)
    np.testing.assert_allclose(np.ravel(r.se), _arr(ref["se"]), rtol=rtol)
    assert (r.k, r.k_f) == (ref["k"], ref["k_f"])
    assert r.na_action == ("na.omit" if na is None else na)


@pytest.mark.parametrize("fit", sorted(FITS))
def test_missing_studies_message_is_r(fit):
    # the message about the omitted studies is the same under the three settings (R gives it for each)
    for na in NAS:
        _, w = _caught(lambda: FITS[fit](na_action=na))
        assert "2 studies with NAs omitted from model fitting." in w, (fit, na, w)


@pytest.mark.parametrize("fit", sorted(FITS))
def test_na_fail_at_fit_time(fit):
    with pytest.raises(ValueError) as err:
        _quiet(FITS[fit], na_action="na.fail")
    assert str(err.value) == O["fail"][fit]["error"]


def test_na_fail_without_missing_values_fits():
    full = {k: np.delete(v, [1, 5]) for k, v in TAB.items()}
    for name, fn in (("mh", mf.rma_mh), ("peto", mf.rma_peto)):
        r, w = _caught(lambda: fn(ai="a", bi="b", ci="c", di="d", data=full, na_action="na.fail"))
        ref = O["okfail"][name]
        assert w == ref["warnings"] == []
        np.testing.assert_allclose(float(np.ravel(r.beta)[0]), ref["beta"], rtol=1e-9)
        np.testing.assert_allclose(float(r.se), ref["se"], rtol=1e-9)
        assert (r.k, r.k_f) == (ref["k"], ref["k_f"])
        if name == "mh":   # nothing is missing, so the diagnostics run under the stored "na.fail"
            np.testing.assert_allclose(_vals(mf.residuals(r)), _arr(O["okfail"]["mh_resid"]), rtol=1e-9)


DIFAIL = {
    "mh_resid": ("mh_or", mf.residuals), "mh_fitted": ("mh_or", mf.fitted), "mh_weights": ("mh_or", mf.weights),
    "mh_rstandard": ("mh_or", mf.rstandard), "mh_rstudent": ("mh_or", mf.rstudent),
    "mh_leave1out": ("mh_or", mf.leave1out), "mh_cumul": ("mh_or", mf.cumul),
    "peto_resid": ("peto", mf.residuals), "peto_weights": ("peto", mf.weights),
    "peto_rstandard": ("peto", mf.rstandard), "peto_leave1out": ("peto", mf.leave1out),
    "peto_cumul": ("peto", mf.cumul),
}


@pytest.mark.parametrize("name", sorted(DIFAIL))
def test_na_fail_at_call_time(name):
    assert set(DIFAIL) == set(O["difail"])
    fit, f = DIFAIL[name]
    r = _fit(fit, "na.omit")
    ref = O["difail"][name]
    if ref is None:   # R gives a result (leave1out() does not look at na.fail)
        _quiet(f, r, na_action="na.fail")
        return
    with pytest.raises(ValueError) as err:
        _quiet(f, r, na_action="na.fail")
    assert str(err.value) == ref


@pytest.mark.parametrize("name", ["mh", "peto", "glmm"])
def test_unknown_na_action(name):
    fn = {"mh": mf.rma_mh, "peto": mf.rma_peto, "glmm": mf.rma_glmm}[name]
    kw = dict(measure="OR") if name == "glmm" else {}
    with pytest.raises(ValueError) as err:
        _quiet(fn, ai="a", bi="b", ci="c", di="d", data=TAB, na_action="na.foo", **kw)
    assert str(err.value) == O["bad"][name]["error"]


@pytest.mark.parametrize("fit", ["mh_or", "peto", "glmm"])
def test_update_keeps_na_action(fit):
    # R: update() refits under the option in force at that time
    old = _mf.set_na_action("na.exclude")   # update() re-evaluates the call, so it reads the option in force then
    try:
        r = _quiet(mf.update, _fit(fit, "na.exclude"), level=90)
    finally:
        _mf.set_na_action(old)
    assert r.na_action == "na.exclude" and r.level != _fit(fit, "na.exclude").level
    with _option("na.exclude"):                        # residuals() reads the option again, at its own call
        res = _quiet(mf.residuals, r)
    np.testing.assert_allclose(_vals(res), _arr(O["same"][fit]["na.exclude"]["resid"]),
                               rtol=1e-5 if fit == "glmm" else 1e-9, equal_nan=True)
