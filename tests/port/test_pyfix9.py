# SPDX-License-Identifier: GPL-2.0-or-later
"""Findings of the check of the eighth fix round, each pinned by fresh R output (metafor 5.3-4); oracle file
oracle_pyfix9/pyfix9.json, made by oracle_pyfix9/make_pyfix9.R.

1. predict() uses ``options(na.action)`` as it is at the call, or ``na_action`` of the call, for location-scale fits (rma() with ``scale``) and
   for rma_mv() fits: k.f rows with NA under "na.exclude" / "na.pass", an error under "na.fail" when studies are
   missing.  With ``newscale`` under "na.exclude" R recycles the values to k.f (and stops with ``vcov=True``);
   the same here.
2. poly() in a formula: a term of one column has no suffix in the coefficient name ("poly(x, 1)"); ``x=`` by
   name; ``simple=``; several variables (R's polym(), names such as "poly(a, b, degree = 2)1.1"); the forms
   where R stops.  A division inside I() is written as R writes it ("I(a/10)", not "I(a / 10)").
3. residuals(type=) of a rma_glmm() fit: an unknown or ambiguous type stops with R's match.arg() text, a
   unique abbreviation is accepted.

Tolerances: rma_mv 1e-6, location-scale fits 1e-5 (both iterative), poly() fits 1e-7.  Runs under pytest.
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

with open(os.path.join(HERE, "oracle_pyfix9", "pyfix9.json")) as fh:
    O = json.load(fh)


def _arr(v):
    a = np.array([np.nan if x is None else x for x in (v if isinstance(v, list) else [v])], dtype=float)
    a[a >= 1e300] = np.inf      # the oracle writes infinite values as +-1e300
    a[a <= -1e300] = -np.inf
    return a


def _col(k, v):
    return np.array(v, dtype=object) if k in ("arm", "alloc") else _arr(v)


DD = {k: _col(k, v) for k, v in O["dd"].items()}
BCG = {k: _col(k, v) for k, v in O["bcg"].items()}
TAB = {k: _arr(v) for k, v in O["tab"].items()}
NAS = ("na.omit", "na.exclude", "na.pass")
PAIRS = sorted(O["pcross"])


def _quiet(f, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **kw)


def _vals(v):
    vals = getattr(v, "values", None)
    return np.asarray(v if vals is None else (list(vals()) if callable(vals) else vals), dtype=float).ravel()


def _same(got, ref, rtol, what, atol=None):
    got, ref = _vals(got), _arr(ref)
    assert got.shape == ref.shape, (what, got.shape, ref.shape)
    assert np.array_equal(np.isnan(got), np.isnan(ref)), (what, got, ref)
    np.testing.assert_allclose(got, ref, rtol=rtol, atol=rtol * 1e-2 if atol is None else atol, equal_nan=True,
                               err_msg=str(what))


# ---------------------------------------------------------------------------------------------------------------
# 1. predict() and na_action: location-scale fits and rma_mv
# ---------------------------------------------------------------------------------------------------------------
_Y = dict(data=DD)
PFITS = {
    "ls_x": lambda **kw: mf.rma("yi", "vi", mods="~ x", scale="~ x", **_Y, **kw),
    "ls_xz": lambda **kw: mf.rma("yi", "vi", mods="~ x", scale="~ z", method="ML", **_Y, **kw),
    "ls_i": lambda **kw: mf.rma("yi", "vi", scale="~ x", **_Y, **kw),
    "ls_xt": lambda **kw: mf.rma("yi", "vi", mods="~ x + z", scale="~ x", test="t", **_Y, **kw),
    "mv": lambda **kw: mf.rma_mv("yi", "vi", random="~ 1 | id", **_Y, **kw),
    "mv_x": lambda **kw: mf.rma_mv("yi", "vi", mods="~ x", random="~ 1 | id", **_Y, **kw),
    "mv_xg": lambda **kw: mf.rma_mv("yi", "vi", mods="~ x + z", random="~ 1 | g/id", test="t", **_Y, **kw),
    "mv_hcs": lambda **kw: mf.rma_mv("yi", "vi", mods="~ x", random="~ arm | g", struct="HCS", method="ML", **_Y, **kw),
}


def _nm(r):
    return [0.5, 2] if r.p == 2 else np.array([[0.5, 0.0], [2.0, 0.3]])


PCALLS = {
    "plain": lambda r, kw: mf.predict(r, **kw),
    "transf": lambda r, kw: mf.predict(r, transf=np.exp, **kw),
    "level": lambda r, kw: mf.predict(r, level=90, addx=True, **kw),
    "newm": lambda r, kw: mf.predict(r, newmods=_nm(r), **kw),
    "vcov": lambda r, kw: mf.predict(r, vcov=True, **kw),
    "addz": lambda r, kw: mf.predict(r, addx=True, addz=True, **kw),
    "news": lambda r, kw: mf.predict(r, newscale=[0.5, 2], **kw),
    "newsv": lambda r, kw: mf.predict(r, newscale=[0.5, 2], vcov=True, **kw),
    "newms": lambda r, kw: mf.predict(r, newmods=_nm(r), newscale=[1, 3], addx=True, addz=True, **kw),
}
PCASES = sorted(O["psame"]["na.omit"])
_CACHE = {}


def _fit(name, na):
    key = (name, na)
    if key not in _CACHE:
        _CACHE[key] = _quiet(PFITS[name], **({} if na is None else dict(na_action=na)))
    return _CACHE[key]


def _pcheck(case, ref, r, kw):
    fit, call = case.split(":")
    if "error" in ref:
        with pytest.raises(ValueError) as err:
            _quiet(PCALLS[call], r, kw)
        assert str(err.value) == ref["error"]
        return
    p = _quiet(PCALLS[call], r, kw)
    rtol = 1e-5 if fit.startswith("ls") else 1e-6
    vc = None
    if "vcov" in ref:
        p, vc = p["pred"], p["vcov"]
    for q in ("pred", "se", "ci_lb", "ci_ub", "pi_lb", "pi_ub"):
        if q in ref:
            _same(p[q], ref[q], rtol, (case, q), atol=rtol)
        else:
            assert q not in p, (case, q)
    slab = ref["slab"] if isinstance(ref["slab"], list) else [ref["slab"]]
    assert [str(s) for s in np.ravel(p["slab"])] == slab, case
    for q in ("X", "Z"):
        if q in ref:
            _same(np.asarray(p[q], dtype=float), ref[q], 1e-12, (case, q))
        else:
            assert q not in p, (case, q)
    if vc is not None:
        _same(np.asarray(vc, dtype=float), ref["vcov"], rtol * 10, (case, "vcov"), atol=rtol)


def test_predict_oracle_shape():
    assert len(PCASES) == 53 and {c.split(":")[0] for c in PCASES} == set(PFITS)
    assert PAIRS == sorted(a + ">" + b for a in NAS for b in NAS if a != b)
    for c in ("ls_x:plain", "ls_xz:plain", "ls_i:plain", "ls_xt:plain", "mv_x:plain", "mv_xg:plain", "mv_hcs:plain"):
        k, kf = len(O["psame"]["na.omit"][c]["pred"]), len(O["psame"]["na.exclude"][c]["pred"])
        assert k < kf == 12 == len(O["psame"]["na.pass"][c]["pred"])   # k values, then k.f values with NA
        assert sum(v is None for v in O["psame"]["na.exclude"][c]["pred"]) == kf - k
    # na.pass: the study with yi missing but the moderator known has a prediction
    assert O["psame"]["na.pass"]["mv_x:plain"]["pred"][2] is not None
    assert O["psame"]["na.exclude"]["mv_x:plain"]["pred"][2] is None
    # 'newscale' under na.exclude: R recycles the 2 values to k.f, and stops when the covariance matrix is asked for
    assert len(O["psame"]["na.exclude"]["ls_x:news"]["pred"]) == 12 and len(O["psame"]["na.omit"]["ls_x:news"]["pred"]) == 2
    assert O["psame"]["na.exclude"]["ls_x:newsv"] == {"error": "(subscript) logical subscript too long"}


@pytest.mark.parametrize("na", NAS)
@pytest.mark.parametrize("case", PCASES)
def test_predict_fit_time_na_action(case, na):
    r = _fit(case.split(":")[0], na)
    with _option(na):
        _pcheck(case, O["psame"][na][case], r, {})


@pytest.mark.parametrize("case", PCASES)
def test_predict_default_fit(case):
    _pcheck(case, O["psame"]["na.omit"][case], _fit(case.split(":")[0], None), {})


@pytest.mark.parametrize("pair", PAIRS)
@pytest.mark.parametrize("case", PCASES)
def test_predict_call_time_na_action(case, pair):
    a, b = pair.split(">")
    _pcheck(case, O["pcross"][pair][case], _fit(case.split(":")[0], a), dict(na_action=b))


@pytest.mark.parametrize("nafit", ["na.omit", "na.exclude"])
@pytest.mark.parametrize("case", PCASES)
def test_predict_na_fail_with_missing_studies(case, nafit):
    ref = O["pfail"][nafit][case]
    assert ref == {"error": "Missing values in results."}
    _pcheck(case, ref, _fit(case.split(":")[0], nafit), dict(na_action="na.fail"))


def test_predict_na_fail_without_missing_studies():
    ddc = {k: np.delete(v, [2, 5, 9]) for k, v in DD.items()}
    rls = _quiet(mf.rma, "yi", "vi", mods="~ x", scale="~ x", data=ddc)
    rmv = _quiet(mf.rma_mv, "yi", "vi", mods="~ x", random="~ 1 | id", data=ddc, na_action="na.fail")
    got = {"ls_x": _quiet(mf.predict, rls, na_action="na.fail"),
           "ls_x_news": _quiet(mf.predict, rls, newscale=[0.5, 2], na_action="na.fail"),
           "mv_x": _quiet(mf.predict, rmv)}
    assert set(got) | {"ls_fit"} == set(O["pok"])
    for name, p in got.items():
        for q in ("pred", "se", "ci_lb", "ci_ub"):
            _same(p[q], O["pok"][name][q], 1e-5, (name, q), atol=1e-5)
    # R itself cannot fit the location-scale model under na.fail (a defect of R, see
    # planning/overnight/POSSIBLE-R-ISSUES.md); here the fit runs and gives the values of the na.omit fit
    assert O["pok"]["ls_fit"] == {"error": "object 'out' not found"}
    rls2 = _quiet(mf.rma, "yi", "vi", mods="~ x", scale="~ x", data=ddc, na_action="na.fail")
    _same(_quiet(mf.predict, rls2)["pred"], O["pok"]["ls_x"]["pred"], 1e-5, "ls fit under na.fail")


@pytest.mark.parametrize("name", ["ls_x", "mv_x"])
def test_predict_unknown_na_action(name):
    with pytest.raises(ValueError) as err:
        mf.predict(_fit(name, None), na_action="na.foo")
    assert str(err.value) == "Unknown 'na.action' specified under options()."


# ---------------------------------------------------------------------------------------------------------------
# 2. poly() in a formula
# ---------------------------------------------------------------------------------------------------------------
POLY = O["poly"]["formulas"]


def _bcg():
    d = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)
    return d


def test_poly_oracle_shape():
    res = O["poly"]["res"]
    assert len(POLY) == 29 and set(POLY) == set(res)
    assert res["Idiv"]["names"] == ["intrcpt", "I(ablat/10)"]   # R writes a division without spaces
    assert res["Idiv2"]["names"][1:] == ["I((year - 1900)/10 * 2)", "I(ablat^2/100)"]
    assert res["pos1"]["names"] == ["intrcpt", "poly(ablat, 1)"]
    assert res["deg1raw"]["names"] == ["intrcpt", "poly(ablat, degree = 1, raw = TRUE)"]
    assert res["two"]["names"][1:] == ["poly(ablat, year, degree = 2)" + s for s in ("1.0", "2.0", "0.1", "1.1", "0.2")]
    assert res["twosame"]["names"][1:] == ["poly(ablat, ablat, degree = 2)1.0", "poly(ablat, ablat, degree = 2)2.0"]
    assert sorted(k for k, v in res.items() if "error" in v) == ["twopos", "tworaw"]


@pytest.mark.parametrize("name", sorted(POLY))
def test_poly_forms(name):
    ref = O["poly"]["res"][name]
    if "error" in ref:
        with pytest.raises(ValueError) as err:
            _quiet(mf.rma, "yi", "vi", mods=POLY[name], data=_bcg())
        assert str(err.value) == ref["error"]
        return
    r = _quiet(mf.rma, "yi", "vi", mods=POLY[name], data=_bcg())
    assert list(r.beta_names) == ref["names"]
    _same(np.ravel(r.beta), ref["beta"], 1e-7, name)
    _same(np.ravel(r.se), ref["se"], 1e-6, name)
    _same(r.QM, ref["QM"], 1e-6, name)
    _same(r.tau2, ref["tau2"], 1e-6, name, atol=1e-9)


def test_poly_in_location_scale_and_mv_fits():
    ref = O["poly"]["ls"]
    r = _quiet(mf.rma, "yi", "vi", mods="~ poly(ablat, 1)", scale="~ poly(year, degree=1, raw=TRUE)", data=_bcg())
    assert list(r.beta_names) == ref["names"] and list(r.Z_names) == ref["anames"]
    _same(np.ravel(r.beta), ref["beta"], 1e-4, "ls beta")
    _same(np.ravel(r.alpha), ref["alpha"], 1e-3, "ls alpha")
    ref = O["poly"]["mv"]
    r = _quiet(mf.rma_mv, "yi", "vi", mods="~ poly(ablat, year, degree=1) + poly(x=ablat, 1)", random="~ 1 | trial",
               data=_bcg())
    assert list(r.xnames) == ref["names"]
    _same(np.ravel(r.beta), ref["beta"], 1e-5, "mv beta")
    _same(np.ravel(r.se), ref["se"], 1e-5, "mv se")


# ---------------------------------------------------------------------------------------------------------------
# 3. residuals(type=) of rma_glmm() fits
# ---------------------------------------------------------------------------------------------------------------
_T = dict(ai="a", bi="b", ci="c", di="d", data=TAB)
GFITS = {
    "or": lambda: mf.rma_glmm(measure="OR", model="UM.FS", **_T),
    "or_x": lambda: mf.rma_glmm(measure="OR", model="UM.FS", mods="~ x", **_T),
    "plo": lambda: mf.rma_glmm(measure="PLO", xi="a", ni=TAB["a"] + TAB["b"], data=TAB),
}
_GC = {}


def test_glmm_residual_types_oracle_shape():
    assert set(O["gres"]) == set(GFITS) and len(O["gtypes"]) == 15
    for f in GFITS:
        ref = O["gres"][f]
        for ty in ("foo", "r", "rs", "", "Response"):
            assert ref["t_" + ty]["error"].startswith("'arg' should be one of"), (f, ty)
        assert "value" in ref["t_resp"] and "value" in ref["t_response"]


@pytest.mark.parametrize("ty", O["gtypes"])
@pytest.mark.parametrize("name", sorted(GFITS))
def test_glmm_residual_types(name, ty):
    if name not in _GC:
        _GC[name] = _quiet(GFITS[name])
    ref = O["gres"][name]["t_" + ty]
    if "error" in ref:
        with pytest.raises((ValueError, TypeError)) as err:
            _quiet(mf.residuals, _GC[name], type=ty)
        assert str(err.value) == ref["error"]
    else:
        _same(_quiet(mf.residuals, _GC[name], type=ty), ref["value"], 1e-5, (name, ty), atol=1e-6)
