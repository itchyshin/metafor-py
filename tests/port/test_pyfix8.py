# SPDX-License-Identifier: GPL-2.0-or-later
"""Review findings, checked against real R (metafor 5.3-4); oracle file oracle_pyfix8/pyfix8.json, made by
oracle_pyfix8/make_pyfix8.R.

1. residuals(type="rstandard") and residuals(type="rstudent") of a rma_mh() / rma_peto() fit gave a NumPy error
   under "na.exclude" and "na.pass" when a study of the model has no yi (no events in either arm).  R gives k.f
   values with NA.
2. rstandard(fit)["se"] of a rma_mh() fit with measure IRR: when only a person-time is missing R still gives the
   standard error of that study (its variance needs the two counts only).
3. cumul(order=) of a rma_mh() fit with measure RD or IRD whose first study has no events: R gives estimate 0 and
   standard error 0 for the first step.  rma_mh(measure="RD") on that single study stopped with "float division
   by zero"; R fits it (0, 0).
4. predict() uses ``options(na.action)`` as it is at the call, or ``na_action`` of the call, for rma(), rma_mh(), rma_peto() and rma_glmm():
   k.f rows under "na.exclude" / "na.pass" for a model with a moderator, an error under "na.fail" when studies are
   missing.
5. Texts of cumul() and residuals(type="rstudent") for a rma_glmm() fit are those of R.
6. Under "na.fail" with no missing study R's rstandard() / rstudent() for rma.mh / rma.peto stop with "object
   'out' not found" (a defect of R, see planning/overnight/POSSIBLE-R-ISSUES.md).  Here they give the values.

Tolerances: closed-form results rtol 1e-9; rma_glmm (iterative) rtol 1e-5.  Runs under pytest.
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

with open(os.path.join(HERE, "oracle_pyfix8", "pyfix8.json")) as fh:
    O = json.load(fh)


def _arr(v):
    a = np.array([np.nan if x is None else x for x in (v if isinstance(v, list) else [v])], dtype=float)
    a[a >= 1e300] = np.inf      # the oracle writes infinite values as +-1e300
    a[a <= -1e300] = -np.inf
    return a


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


def _vals(v):
    vals = getattr(v, "values", None)
    return np.asarray(v if vals is None else (list(vals()) if callable(vals) else vals), dtype=float).ravel()


def _same(got, ref, rtol, what):
    got, ref = _vals(got), _arr(ref)
    assert got.shape == ref.shape, (what, got.shape, ref.shape)
    assert np.array_equal(np.isnan(got), np.isnan(ref)), (what, got, ref)
    np.testing.assert_allclose(got, ref, rtol=rtol, atol=rtol * 1e-2, equal_nan=True, err_msg=str(what))


# ---------------------------------------------------------------------------------------------------------------
# 1, 2. diagnostics of fits with a study without yi and a study with a missing cell / person-time
# ---------------------------------------------------------------------------------------------------------------
_T = dict(ai="a", bi="b", ci="c", di="d", data=TAB)
_R = dict(x1i="x1", x2i="x2", t1i="t1", t2i="t2", data=RAT)
FITS = {
    "mh_or": lambda **kw: mf.rma_mh(**_T, **kw),
    "mh_or_s": lambda **kw: mf.rma_mh(subset=[-2], **_T, **kw),
    "mh_rr": lambda **kw: mf.rma_mh(measure="RR", **_T, **kw),
    "mh_rd": lambda **kw: mf.rma_mh(measure="RD", **_T, **kw),
    "mh_irr": lambda **kw: mf.rma_mh(measure="IRR", **_R, **kw),
    "mh_ird": lambda **kw: mf.rma_mh(measure="IRD", **_R, **kw),
    "mh_ird_s": lambda **kw: mf.rma_mh(measure="IRD", subset=[1, 2, 3, 4, 5, 6, 8], **_R, **kw),
    "peto": lambda **kw: mf.rma_peto(**_T, **kw),
    "peto_s": lambda **kw: mf.rma_peto(subset=[-9], **_T, **kw),
}
MHQ = {
    "resid": lambda r, kw: mf.residuals(r, **kw),
    "resid_rstandard": lambda r, kw: mf.residuals(r, type="rstandard", **kw),
    "resid_rstudent": lambda r, kw: mf.residuals(r, type="rstudent", **kw),
    "resid_pearson": lambda r, kw: mf.residuals(r, type="pearson", **kw),
    "fitted": lambda r, kw: mf.fitted(r, **kw),
    "weights": lambda r, kw: mf.weights(r, **kw),
    "rstandard_resid": lambda r, kw: mf.rstandard(r, **kw)["resid"],
    "rstandard_se": lambda r, kw: mf.rstandard(r, **kw)["se"],
    "rstandard_z": lambda r, kw: mf.rstandard(r, **kw)["z"],
    "rstudent_resid": lambda r, kw: mf.rstudent(r, **kw)["resid"],
    "rstudent_se": lambda r, kw: mf.rstudent(r, **kw)["se"],
    "rstudent_z": lambda r, kw: mf.rstudent(r, **kw)["z"],
    "l1_estimate": lambda r, kw: mf.leave1out(r, **kw)["estimate"],
    "l1_se": lambda r, kw: mf.leave1out(r, **kw)["se"],
    "l1_Q": lambda r, kw: mf.leave1out(r, **kw)["Q"],
    "cumul_estimate": lambda r, kw: mf.cumul(r, **kw)["estimate"],
    "cumul_se": lambda r, kw: mf.cumul(r, **kw)["se"],
}
CASES = [(f, q) for f in sorted(FITS) for q in sorted(MHQ)]
PAIRS = sorted(O["cross"]["mh_or"])
_CACHE = {}


def _fit(name, na, fits=FITS):
    key = (id(fits), name, na)
    if key not in _CACHE:
        _CACHE[key] = _quiet(fits[name], **({} if na is None else dict(na_action=na)))
    return _CACHE[key]


def test_oracle_shape():
    assert set(O["same"]) == set(O["cross"]) == set(FITS)
    assert PAIRS == sorted(a + ">" + b for a in NAS for b in NAS if a != b)
    for f in FITS:   # every fit holds a study without yi (k.yi < k) and a missing study (k < k.f)
        o = O["same"][f]["na.omit"]
        assert o["k_yi"] < o["k"] < o["k_f"]
        for q in ("resid_rstandard", "resid_rstudent"):
            assert len(O["same"][f]["na.omit"][q]) == o["k_yi"]
            assert len(O["same"][f]["na.exclude"][q]) == len(O["same"][f]["na.pass"][q]) == o["k_f"]


@pytest.mark.parametrize("na", NAS)
@pytest.mark.parametrize("fit,quant", CASES)
def test_fit_time_na_action(fit, quant, na):
    r = _fit(fit, na)
    with _option(na):
        got = _quiet(MHQ[quant], r, {})
    _same(got, O["same"][fit][na][quant], 1e-9, (fit, quant, na))


@pytest.mark.parametrize("fit,quant", CASES)
def test_default_fit(fit, quant):
    _same(_quiet(MHQ[quant], _fit(fit, None), {}), O["same"][fit]["na.omit"][quant], 1e-9, (fit, quant))


@pytest.mark.parametrize("pair", PAIRS)
@pytest.mark.parametrize("fit,quant", CASES)
def test_call_time_na_action(fit, quant, pair):
    a, b = pair.split(">")
    _same(_quiet(MHQ[quant], _fit(fit, a), dict(na_action=b)), O["cross"][fit][pair][quant], 1e-9, (fit, quant, pair))


@pytest.mark.parametrize("na", NAS)
@pytest.mark.parametrize("fit", sorted(FITS))
def test_fit_counts(fit, na):
    r, ref = _fit(fit, na), O["same"][fit][na]
    _same(np.ravel(r.beta), ref["beta"], 1e-9, fit)
    _same([r.se], ref["se"], 1e-9, fit)
    assert (r.k, r.k_f, r.k_yi) == (ref["k"], ref["k_f"], ref["k_yi"])


@pytest.mark.parametrize("type", ["rstandard", "rstudent"])
@pytest.mark.parametrize("fit", sorted(FITS))
def test_residuals_type_under_na_fail(fit, type):
    with pytest.raises(ValueError) as err:
        _quiet(mf.residuals, _fit(fit, "na.omit"), type=type, na_action="na.fail")
    assert str(err.value) == O["rfail"][fit][type] == "Missing values in results."


def test_irr_se_with_one_person_time_missing():
    # study 6 has no t1i: R gives its standard error (from the two counts), residual and z are NA
    ref = O["same"]["mh_irr"]["na.exclude"]
    assert ref["rstandard_se"][5] is not None and ref["rstandard_z"][5] is None
    r = _fit("mh_irr", "na.exclude")
    with _option("na.exclude"):
        got = _quiet(mf.rstandard, r)
    np.testing.assert_allclose(_vals(got["se"])[5], np.sqrt(1 / RAT["x1"][5] + 1 / RAT["x2"][5]), rtol=1e-12)
    assert np.isnan(_vals(got["z"])[5]) and np.isnan(_vals(got["resid"])[5])


# ---------------------------------------------------------------------------------------------------------------
# 3. a first study without events
# ---------------------------------------------------------------------------------------------------------------
CUQ = ("estimate", "se", "zval", "pval", "ci_lb", "ci_ub", "Q", "Qp")


@pytest.mark.parametrize("na", NAS)
@pytest.mark.parametrize("fit", sorted(FITS))
def test_cumul_order_first_study_without_events(fit, na):
    ref = O["cuord"][fit][na]
    order = O["ordr"] if fit in ("mh_irr", "mh_ird", "mh_ird_s") else O["ord"]
    r = _fit(fit, na)
    if "error" in ref:
        with pytest.raises(Exception) as err, _option(na):
            _quiet(mf.cumul, r, order=order)
        assert str(err.value) == ref["error"]
        return
    with _option(na):
        cu = _quiet(mf.cumul, r, order=order)
    for q in CUQ:
        _same(cu[q], ref[q], 1e-9, (fit, na, q))


def test_cumul_order_rd_first_step_is_zero():
    for fit in ("mh_rd", "mh_ird"):
        ref = O["cuord"][fit]["na.omit"]
        assert (ref["estimate"][0], ref["se"][0], ref["zval"][0]) == (0, 0, None)


_T1 = {k: v[[2]] for k, v in TAB.items()}
_R1 = {k: v[[1]] for k, v in RAT.items()}
_T2 = dict(a=np.array([0., 0.]), b=np.array([43., 30.]), c=np.array([0., 0.]), d=np.array([38., 35.]))
SINGLE = {
    "mh_or": lambda: mf.rma_mh(ai="a", bi="b", ci="c", di="d", data=_T1),
    "mh_rr": lambda: mf.rma_mh(measure="RR", ai="a", bi="b", ci="c", di="d", data=_T1),
    "mh_rd": lambda: mf.rma_mh(measure="RD", ai="a", bi="b", ci="c", di="d", data=_T1),
    "mh_rd2": lambda: mf.rma_mh(measure="RD", ai="a", bi="b", ci="c", di="d", data=_T2),
    "mh_irr": lambda: mf.rma_mh(measure="IRR", x1i="x1", x2i="x2", t1i="t1", t2i="t2", data=_R1),
    "mh_ird": lambda: mf.rma_mh(measure="IRD", x1i="x1", x2i="x2", t1i="t1", t2i="t2", data=_R1),
    "peto": lambda: mf.rma_peto(ai="a", bi="b", ci="c", di="d", data=_T1),
}


@pytest.mark.parametrize("name", sorted(SINGLE))
def test_fit_of_studies_without_events(name):
    assert set(SINGLE) == set(O["single"])
    ref = O["single"][name]
    if "error" in ref:
        with pytest.raises(ValueError) as err:
            _quiet(SINGLE[name])
        assert str(err.value) == ref["error"]
        return
    r, w = _caught(SINGLE[name])
    assert w == ref["warnings"], (w, ref["warnings"])
    for q in ("beta", "se", "zval", "pval", "ci_lb", "ci_ub", "QE", "QEp"):
        _same(np.ravel(getattr(r, q)), ref[q], 1e-9, (name, q))
    assert (r.k, r.k_f, r.k_yi) == (ref["k"], ref["k_f"], ref["k_yi"])


def test_rd_fit_of_one_study_without_events_is_zero():
    ref = O["single"]["mh_rd"]
    assert (ref["beta"], ref["se"], ref["zval"]) == (0, 0, None)


# ---------------------------------------------------------------------------------------------------------------
# 4. predict() and na_action
# ---------------------------------------------------------------------------------------------------------------
_Y = dict(yi="yi", vi="vi", data=YV)
PFITS = {
    "uni": lambda **kw: mf.rma(method="DL", **_Y, **kw),
    "uni_x": lambda **kw: mf.rma(mods="~ x", method="DL", **_Y, **kw),
    "uni_xk": lambda **kw: mf.rma(mods="~ x", method="REML", test="knha", **_Y, **kw),
    "mh": lambda **kw: mf.rma_mh(**_T, **kw),
    "peto": lambda **kw: mf.rma_peto(**_T, **kw),
    "glmm": lambda **kw: mf.rma_glmm(measure="OR", model="UM.FS", **_T, **kw),
    "glmm_x": lambda **kw: mf.rma_glmm(measure="OR", model="UM.FS", mods="~ x", **_T, **kw),
}
PCALLS = {
    "plain": lambda r, kw: mf.predict(r, **kw),
    "transf": lambda r, kw: mf.predict(r, transf=np.exp, **kw),
    "level": lambda r, kw: mf.predict(r, level=90, addx=True, **kw),
    "newm": lambda r, kw: mf.predict(r, newmods=[0.5, 2], **kw),
    "vcov": lambda r, kw: mf.predict(r, vcov=True, **kw),
}
PCASES = sorted(O["psame"]["na.omit"])


def _pcheck(case, ref, r, kw):
    fit, call = case.split(":")
    if "error" in ref:
        with pytest.raises(ValueError) as err:
            _quiet(PCALLS[call], r, kw)
        assert str(err.value) == ref["error"]
        return
    p = _quiet(PCALLS[call], r, kw)
    rtol = 1e-5 if fit.startswith("glmm") else 1e-9
    vc = None
    if "vcov" in ref:
        p, vc = p["pred"], p["vcov"]
    for q in ("pred", "se", "ci_lb", "ci_ub", "pi_lb", "pi_ub"):
        if q in ref:
            _same(p[q], ref[q], rtol, (case, q))
        else:
            assert q not in p, (case, q)
    slab = ref["slab"] if isinstance(ref["slab"], list) else [ref["slab"]]
    assert [str(s) for s in np.ravel(p["slab"])] == slab, case
    if "X" in ref:
        _same(np.asarray(p["X"], dtype=float), ref["X"], rtol, (case, "X"))
    if vc is not None:
        _same(np.asarray(vc, dtype=float), ref["vcov"], rtol * 10, (case, "vcov"))


def test_predict_oracle_shape():
    assert len(PCASES) == 31 and {c.split(":")[0] for c in PCASES} == set(PFITS)
    for c in ("uni_x:plain", "uni_xk:plain", "glmm_x:plain"):   # k values, then k.f values with NA
        k, kf = len(O["psame"]["na.omit"][c]["pred"]), len(O["psame"]["na.exclude"][c]["pred"])
        assert k < kf == len(O["psame"]["na.pass"][c]["pred"])
        assert sum(v is None for v in O["psame"]["na.exclude"][c]["pred"]) == kf - k
    # na.pass: the study with yi missing but the moderator known has a prediction
    assert O["psame"]["na.pass"]["uni_x:plain"]["pred"][2] is not None
    assert O["psame"]["na.exclude"]["uni_x:plain"]["pred"][2] is None


@pytest.mark.parametrize("na", NAS)
@pytest.mark.parametrize("case", PCASES)
def test_predict_fit_time_na_action(case, na):
    r = _fit(case.split(":")[0], na, PFITS)
    with _option(na):
        _pcheck(case, O["psame"][na][case], r, {})


@pytest.mark.parametrize("case", PCASES)
def test_predict_default_fit(case):
    _pcheck(case, O["psame"]["na.omit"][case], _fit(case.split(":")[0], None, PFITS), {})


@pytest.mark.parametrize("pair", PAIRS)
@pytest.mark.parametrize("case", PCASES)
def test_predict_call_time_na_action(case, pair):
    a, b = pair.split(">")
    _pcheck(case, O["pcross"][pair][case], _fit(case.split(":")[0], a, PFITS), dict(na_action=b))


@pytest.mark.parametrize("nafit", ["na.omit", "na.exclude"])
@pytest.mark.parametrize("case", PCASES)
def test_predict_na_fail_with_missing_studies(case, nafit):
    ref = O["pfail"][nafit][case]
    assert ref == {"error": "Missing values in results."}
    _pcheck(case, ref, _fit(case.split(":")[0], nafit, PFITS), dict(na_action="na.fail"))


def test_predict_na_fail_without_missing_studies():
    yvc = {k: np.delete(v, [2, 5]) for k, v in YV.items()}
    tabc = {k: np.delete(v, [2, 4]) for k, v in TAB.items()}
    fits = {
        "uni_x": lambda: mf.rma("yi", "vi", mods="~ x", data=yvc, method="DL"),
        "uni": lambda: mf.rma("yi", "vi", data=yvc, method="DL"),
        "mh": lambda: mf.rma_mh(ai="a", bi="b", ci="c", di="d", data=tabc),
        "peto": lambda: mf.rma_peto(ai="a", bi="b", ci="c", di="d", data=tabc),
    }
    assert set(fits) == set(O["pok"])
    for name, f in fits.items():
        old = mf.set_na_action("na.fail")   # R: options(na.action = "na.fail"); fitters disregard an na_action argument
        try:
            fit = _quiet(f)
        finally:
            mf.set_na_action(old)
        p = _quiet(mf.predict, fit)
        for q in ("pred", "se", "ci_lb", "ci_ub"):
            _same(p[q], O["pok"][name][q], 1e-9, (name, q))


def test_predict_unknown_na_action():
    with pytest.raises(ValueError) as err:
        mf.predict(_fit("uni_x", None, PFITS), na_action="na.foo")
    assert str(err.value) == "Unknown 'na.action' specified under options()."


# ---------------------------------------------------------------------------------------------------------------
# 5. texts for rma_glmm
# ---------------------------------------------------------------------------------------------------------------
GTEXT = {
    "cumul": lambda g: mf.cumul(g),
    "leave1out": lambda g: mf.leave1out(g),
    "resid_rstudent": lambda g: mf.residuals(g, type="rstudent"),
    "resid_rstandard": lambda g: mf.residuals(g, type="rstandard"),
    "resid_pearson": lambda g: mf.residuals(g, type="pearson"),
    "resid_cholesky": lambda g: mf.residuals(g, type="cholesky"),
}


@pytest.mark.parametrize("name", sorted(GTEXT))
def test_glmm_texts(name):
    assert set(GTEXT) == set(O["gtext"])
    g = _fit("glmm", None, PFITS)
    with pytest.raises((TypeError, ValueError)) as err:
        _quiet(GTEXT[name], g)
    assert str(err.value) == O["gtext"][name]


def test_glmm_texts_of_r():
    cls = "applied to an object of class \"c('rma.glmm', 'rma')\""
    assert O["gtext"]["cumul"] == "no applicable method for 'cumul' " + cls
    assert O["gtext"]["resid_rstudent"] == "no applicable method for 'rstudent' " + cls
    assert O["gtext"]["resid_rstandard"] == "no applicable method for 'rstandard' " + cls


# ---------------------------------------------------------------------------------------------------------------
# 6. na.fail with no missing study: R stops with "object 'out' not found" (a defect of R); values here
# ---------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("name", ["mh", "peto"])
@pytest.mark.parametrize("fn", ["rstandard", "rstudent"])
@pytest.mark.parametrize("fittime", [True, False])
def test_na_fail_without_missing_study_gives_values(name, fn, fittime):
    assert O["nf"]["r_text"]["%s_%s" % (name, fn)] == "object 'out' not found"
    tabn = {k: np.delete(v, [2, 4]) for k, v in TAB.items()}
    f = mf.rma_mh if name == "mh" else mf.rma_peto
    r = _quiet(f, ai="a", bi="b", ci="c", di="d", data=tabn, **(dict(na_action="na.fail") if fittime else {}))
    got = _quiet(getattr(mf, fn), r, na_action="na.fail")
    for q in ("resid", "se", "z"):   # R's values under na.omit (nothing is missing, so the setting changes nothing)
        _same(got[q], O["nf"][name]["%s_%s" % (fn, q)], 1e-9, (name, fn, q))


# ---------------------------------------------------------------------------------------------------------------
# 7. findings of the documentation audit (oracle section "audit", dat.bcg written into the oracle file)
# ---------------------------------------------------------------------------------------------------------------
A = O["audit"]
BCG = {k: (np.array(v, dtype=object) if k in ("author", "alloc") else np.array(v, dtype=float)) for k, v in A["bcg"].items()}
_B = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=BCG)


def _lines(text):
    return [ln.rstrip() for ln in str(text).strip("\n").split("\n")]


def _des():
    d = mf.escalc(measure="RR", slab=A["labs"], **_B)
    d["id"] = np.arange(1, 14)
    return d


def _rx(**kw):
    return _quiet(mf.rma, "yi", "vi", mods="~ ablat + alloc", data=_des(), **kw)


def test_escalc_labels_reach_the_fit():
    des, ref = _des(), A["slab"]
    ru = _quiet(mf.rma, "yi", "vi", data=des)
    assert [str(s) for s in ru.slab] == ref["uni"] == A["labs"] and ru.slab_null is ref["uni_null"] is False
    assert [str(s) for s in _quiet(mf.rma, des).slab] == ref["uni"]            # the escalc object itself as 'yi'
    assert [str(s) for s in _quiet(mf.rma, "yi", "vi", data=des, subset=[2, 3, 7]).slab] == ref["sub"]
    rv = _quiet(mf.rma_mv, "yi", "vi", random="~ 1 | id", data=des)
    assert [str(s) for s in rv.slab] == ref["mv"] and rv.slab_null is ref["mv_null"] is False
    given = _quiet(mf.rma, "yi", "vi", data=des, slab=["s%d" % i for i in range(1, 14)])
    assert [str(s) for s in given.slab] == ref["given"]                        # an explicit 'slab' still wins
    assert [str(s) for s in mf.cumul(ru).slab] == ref["cumul"]
    assert [str(s) for s in mf.leave1out(ru).slab] == ref["leave1out"]
    assert _lines(mf.cumul(ru).format()) == _lines(ref["cumul_print"])


def test_escalc_without_labels_gives_numbered_studies():
    des = mf.escalc(measure="RR", **_B)
    r = _quiet(mf.rma, "yi", "vi", data=des)
    assert [int(s) for s in r.slab] == list(range(1, 14)) and r.slab_null is True


DIGITS = {
    "mh3": lambda: mf.rma_mh(measure="RR", digits=3, **_B).format(),
    "mh2": lambda: mf.rma_mh(digits=2, **_B).format(),
    "peto2": lambda: mf.rma_peto(digits=2, **_B).format(),
    "mh3_cumul": lambda: mf.cumul(mf.rma_mh(measure="RR", digits=3, **_B)).format(),
    "mh3_leave1out": lambda: mf.leave1out(mf.rma_mh(measure="RR", digits=3, **_B)).format(),
    "peto2_cumul": lambda: mf.cumul(mf.rma_peto(digits=2, **_B)).format(),
    "mh3_call5": lambda: mf.rma_mh(measure="RR", digits=3, **_B).format(digits=5),
}


@pytest.mark.parametrize("name", sorted(DIGITS))
def test_digits_of_mh_and_peto(name):
    assert set(DIGITS) == set(A["digits"])
    assert _lines(_quiet(DIGITS[name])) == _lines(A["digits"][name])


def test_permutest_btt_keeps_the_coefficient_names():
    ref = A["permutest"]
    pt = _quiet(mf.permutest, _rx(), btt=[3, 4], iter=50, seed=1)
    assert list(pt.beta_names) == ref["names"] == ["intrcpt", "ablat", "allocrandom", "allocsystematic"]
    _same(pt.pval, ref["pval"], 1e-12, "pval")
    _same([pt.QMp], ref["QMp"], 1e-12, "QMp")
    assert _lines(mf.render_permutest(pt)) == _lines(ref["print"])


def test_getmfopt_of_a_fresh_session():
    import subprocess
    code = ("import json, metafor as mf; print(json.dumps([mf.getmfopt(), mf.getmfopt('space'), mf.getmfopt('check'), "
            "mf.getmfopt('silent'), mf.getmfopt('theme'), mf.getmfopt('no_such')]))")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(p for p in sys.path if p))
    got = json.loads(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env,
                                    check=True).stdout)
    ref = A["mfopt"]
    assert got == [ref["all"], ref["space"], ref["check"], ref["silent"], ref["theme"], None]
    assert ref["all"] == {"check": True, "silent": False, "space": True, "theme": "default"}


ABBREV = {
    "ok": {"sys": 0, "ran": 0, "abl": 30},
    "full": {"ablat": 30, "allocrandom": 0, "allocsystematic": 0},
    "order": {"abl": 30, "allocr": 1, "systematic": 0},
    "dup": {"a": 0, "ran": 0, "abl": 30},
    "none": {"zz": 0, "ran": 0, "abl": 30},
    "one": {"ablat": 30, "allocrandom": 0},
    "two": {"ablat": 30},
    "tie": {"al": 1, "ran": 0, "abl": 30},
    "mat": {"sys": [0, 1], "ran": [0, 0], "abl": [30, 40]},
}


@pytest.mark.parametrize("name", sorted(ABBREV))
def test_predict_newmods_with_abbreviated_names(name):
    assert set(ABBREV) == set(A["abbrev"])
    ref, r = A["abbrev"][name], _rx()
    if "error" in ref:
        with pytest.raises(ValueError) as err:
            mf.predict(r, newmods=ABBREV[name])
        assert str(err.value) == ref["error"]
        return
    p = mf.predict(r, newmods=ABBREV[name])
    for q in ("pred", "se", "ci_lb", "ci_ub", "pi_lb", "pi_ub"):
        _same(p[q], ref[q], 1e-9, (name, q))


POLY = {"named": "~ poly(ablat, degree=2, raw=TRUE)", "pos": "~ poly(ablat, 2, raw=TRUE)", "orth": "~ poly(ablat, degree=2)",
        "swapped": "~ poly(ablat, raw=TRUE, degree=3)", "posorth": "~ poly(ablat, 2)"}


@pytest.mark.parametrize("name", sorted(POLY))
def test_poly_with_named_arguments(name):
    assert set(POLY) == set(A["poly"])
    ref = A["poly"][name]
    r = _quiet(mf.rma, "yi", "vi", mods=POLY[name], data=_des())
    assert list(r.beta_names) == ref["names"]
    _same(np.ravel(r.beta), ref["beta"], 1e-7, name)
    _same(np.ravel(r.se), ref["se"], 1e-6, name)


@pytest.mark.parametrize("test", ["z", "t"])
def test_vif_table_has_the_columns_of_r(test):
    ref = A["vif"][test]
    v = _quiet(mf.vif, _rx(**({"test": "knha"} if test == "t" else {})), table=True)
    assert [n for n in ref["names"]] == (["estimate", "se", "tval", "df", "pval", "ci.lb", "ci.ub"] if test == "t" else
                                         ["estimate", "se", "zval", "pval", "ci.lb", "ci.ub"])
    for n in ref["names"]:
        _same(v.table[n.replace(".", "_")], ref[n], 1e-8, (test, n))
    assert list(v.table["rownames"]) == ref["rownames"]
    assert ("zval" in v.table) == (test == "z") and ("tval" in v.table) == (test == "t")
    assert _lines(mf.render_vif(v)) == _lines(ref["print"])


REGTEST = {
    "rma": lambda d, ru, rx, mh: mf.regtest(ru),
    "rma_mods": lambda d, ru, rx, mh: mf.regtest(rx),
    "rma_raw": lambda d, ru, rx, mh: mf.regtest(np.asarray(d["yi"], dtype=float), np.asarray(d["vi"], dtype=float)),
    "rma_ni": lambda d, ru, rx, mh: mf.regtest(ru, predictor="ni"),
    "rma_sqrtni": lambda d, ru, rx, mh: mf.regtest(ru, predictor="sqrtni"),
    "rma_sqrtninv": lambda d, ru, rx, mh: mf.regtest(ru, predictor="sqrtninv"),
    "rma_ninv": lambda d, ru, rx, mh: mf.regtest(ru, predictor="ninv"),
    "rma_vi": lambda d, ru, rx, mh: mf.regtest(ru, predictor="vi"),
    "lm": lambda d, ru, rx, mh: mf.regtest(ru, model="lm"),
    "lm_mods": lambda d, ru, rx, mh: mf.regtest(rx, model="lm"),
    "lm_raw": lambda d, ru, rx, mh: mf.regtest(np.asarray(d["yi"], dtype=float), np.asarray(d["vi"], dtype=float), model="lm"),
    "lm_sqrtni": lambda d, ru, rx, mh: mf.regtest(ru, model="lm", predictor="sqrtni"),
    "lm_mh": lambda d, ru, rx, mh: mf.regtest(mh, model="lm"),
    "lm_retfit": lambda d, ru, rx, mh: mf.regtest(ru, model="lm", ret_fit=True),
}


@pytest.mark.parametrize("name", sorted(REGTEST))
def test_regtest_keeps_the_fit(name):
    assert set(REGTEST) == set(A["regtest"])
    ref, des = A["regtest"][name], _des()
    ru = _quiet(mf.rma, "yi", "vi", data=des)
    rt = _quiet(REGTEST[name], des, ru, _rx(), _quiet(mf.rma_mh, measure="RR", **_B))
    assert "fit" in ref["names"] and rt.fit is not None and rt.ret_fit is ref["ret_fit"]
    _same([rt.zval], ref["zval"], 1e-6, name)
    _same([rt.pval], ref["pval"], 1e-6, name)
    if ref["class"] == "rma.uni":
        assert isinstance(rt.fit, mf.RmaUni)
        co = mf.coef(rt.fit)
        assert list(co) == ref["coef_names"]
        _same(list(co.values()), ref["coef"], 1e-6, name)
        return
    f = rt.fit
    assert list(f["coefficients"]) == ref["coef_names"]
    _same(list(f["coefficients"].values()), ref["coef"], 1e-8, name)
    for q in ("residuals", "fitted_values", "effects", "weights"):
        _same(f[q], ref[q], 1e-8, (name, q))
    assert (f["rank"], f["df_residual"]) == (ref["rank"], ref["df_residual"])


def test_funnel_takes_cex():
    # R passes 'cex' on to points() and text(); the size reaches the drawn points and the study labels
    import matplotlib
    matplotlib.use("Agg")
    ru = _quiet(mf.rma, "yi", "vi", data=_des())
    for kw in ({}, {"cex": 1.7}):
        res = _quiet(mf.funnel, ru, label=True, **kw)
        recs = [r for r in res["trace"].records if r["fn"] in ("points", "text")]
        assert len(recs) == 14 and all(r["args"].get("cex") == kw.get("cex") for r in recs), kw
    # R runs and warns for an unknown argument ('...'): "no_such_argument" is not a graphical parameter
    with pytest.warns(UserWarning, match="no_such_argument"):
        mf.funnel(ru, no_such_argument=1)


def test_glmm_pln_pr_fit_in_r_not_here():
    # R fits both (with a warning that the measure is experimental); the log / identity link GLMMs are not
    # implemented here, so this pins R's numbers for the day they are and the present behaviour (an error)
    assert abs(A["glmm"]["PLN"]["beta"] + 0.775169929216163) < 1e-12 and abs(A["glmm"]["PR"]["beta"] - 0.474115890029) < 1e-12
    assert A["glmm"]["PLN"]["warnings"][0] == "The use of this 'measure' is experimental - treat results with caution."
