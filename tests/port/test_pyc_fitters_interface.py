# SPDX-License-Identifier: GPL-2.0-or-later
"""Fitter and interface fixes (planning/overnight/ROSE-GAPS.md) against R 5.3-4.

Oracle: oracle_pyc/fitters_interface.json, written by oracle_pyc/make_fitters_interface.R (simulated data only).
Every check goes through the user path: the R-named fitters, their warnings, what they write to the screen,
and the R-named generics (regtest, dfround).  Tolerances follow the existing suites: 1e-8 relative for rma.uni,
1e-6 for rma.mv and rma.ls (iterative optimisers), 1e-4 for rma.glmm.  Run: python tests/port/test_pyc_fitters_interface.py
"""
import contextlib
import io
import json
import os
import warnings

import numpy as np

import metafor as mf
from metafor import _warn

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_pyc", "fitters_interface.json")))
IN = O["inputs"]


def _cols(records):
    names = list(records[0])
    out = {}
    for n in names:
        v = [r[n] for r in records]
        out[n] = np.array(v, dtype=object if isinstance(v[0], str) else float)
    return out


DAT = _cols(IN["dat"])
TAB = _cols(IN["tab"])


def _esc(tab=TAB):
    return mf.escalc("RR", ai="ai", bi="bi", ci="ci", di="di", data=tab)


def _lst(x):
    return [] if x is None else ([x] if isinstance(x, str) else list(x))


def _close(got, want, rtol, atol=1e-12, what=""):
    got = np.atleast_1d(np.asarray(got, dtype=float))
    want = np.atleast_1d(np.asarray([np.nan if w is None else w for w in np.atleast_1d(want)], dtype=float))
    assert got.shape == want.shape, "%s: shape %s vs %s" % (what, got.shape, want.shape)
    assert np.allclose(got, want, rtol=rtol, atol=atol, equal_nan=True), "%s: got %s want %s" % (what, got, want)


def _run(fn):
    """Call fn; return (result, stdout lines, stderr lines, metafor warning messages) as R's capture.output would."""
    so, se = io.StringIO(), io.StringIO()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        with contextlib.redirect_stdout(so), contextlib.redirect_stderr(se):
            res = fn()

    def lines(t):
        t = t.getvalue()
        if t == "":
            return []
        t = t[:-1] if t.endswith("\n") else t
        return t.split("\n")
    return res, lines(so), lines(se), [str(x.message) for x in w if issubclass(x.category, UserWarning)]


# ---- EWM-01: verbose output of rma() ---------------------------------------------------------------------------------
_VCASES = {"reml1": dict(verbose=True), "reml2": dict(verbose=2), "ml_mods": dict(mods="~ x", method="ML", verbose=True),
           "pm": dict(method="PM", verbose=True), "sjit": dict(method="SJIT", verbose=True),
           "dlit": dict(method="DLIT", verbose=True), "dl": dict(method="DL", verbose=2)}


def test_verbose_output():
    for name, kw in _VCASES.items():
        _, so, se, _w = _run(lambda: mf.rma("yi", "vi", data=DAT, **kw))
        want = O["verbose"][name]
        assert so == _lst(want["stdout"]), "%s stdout:\n%r\nwant\n%r" % (name, so, want["stdout"])
        assert se == _lst(want["messages"]), "%s messages:\n%r\nwant\n%r" % (name, se, want["messages"])


def test_verbose_mh_peto():
    tabNA = dict(TAB)
    a = tabNA["ai"].copy()
    a[1] = np.nan
    tabNA["ai"] = a
    R = O["rates"]
    cases = {"mh": lambda: mf.rma_mh(ai="ai", bi="bi", ci="ci", di="di", data=TAB, verbose=True),
             "mh_na": lambda: mf.rma_mh(ai="ai", bi="bi", ci="ci", di="di", data=tabNA, verbose=True),
             "mh_irr": lambda: mf.rma_mh(x1i=R["x1i"], x2i=R["x2i"], t1i=R["t1i"], t2i=R["t2i"], measure="IRR", verbose=True),
             "peto": lambda: mf.rma_peto(ai="ai", bi="bi", ci="ci", di="di", data=TAB, verbose=True),
             "peto_na": lambda: mf.rma_peto(ai="ai", bi="bi", ci="ci", di="di", data=tabNA, verbose=True)}
    for name, fit in cases.items():
        _, so, se, _w = _run(fit)
        want = O["verbose"][name]
        assert so == _lst(want["stdout"]), (name, so, want["stdout"])
        assert se == _lst(want["messages"]), (name, se, want["messages"])


def test_verbose_off_is_silent():
    _, so, se, _w = _run(lambda: mf.rma("yi", "vi", data=DAT))
    assert so == [] and se == []


# ---- EWM-03: .chkviarg -------------------------------------------------------------------------------------------------
def test_chkviarg():
    for nm in ("sei", "stderr", "vse", "vi"):
        _warn._RUNVICHECK[0] = True
        res, _, _, w = _run(lambda: mf.rma("yi", nm, data=DAT))
        want = O["chkviarg"][nm]
        mine = [m for m in w if "'vi' argument" in m]
        assert mine == _lst(want["warnings"]), (nm, mine, want["warnings"])
        _close(res.beta, want["beta"], 1e-8, what=nm + " beta")
        _close(res.tau2, want["tau2"], 1e-8, what=nm + " tau2")
    _warn._RUNVICHECK[0] = True
    first = [m for m in _run(lambda: mf.rma("yi", "sei", data=DAT))[3] if "'vi' argument" in m]
    second = [m for m in _run(lambda: mf.rma("yi", "sei", data=DAT))[3] if "'vi' argument" in m]
    assert first == _lst(O["chkviarg"]["once"]["first"]) and second == _lst(O["chkviarg"]["once"]["second"])
    _warn._RUNVICHECK[0] = True


def test_metafor_warning_category_and_location():
    _warn._RUNVICHECK[0] = True
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.rma("yi", "sei", data=DAT)
    hit = [x for x in w if "'vi' argument" in str(x.message)]
    assert hit and issubclass(hit[0].category, _warn.MetaforWarning)
    assert os.path.abspath(hit[0].filename) == os.path.abspath(__file__)   # points at the user's line
    _warn._RUNVICHECK[0] = True


# ---- IF-10 (ni) and P21 (measure) ---------------------------------------------------------------------------------------
def test_ni_and_measure_from_escalc():
    W = O["ni"]
    esc = _esc()
    f_esc = mf.rma("yi", "vi", data=esc)
    _close(f_esc.ni, W["esc"], 0, what="ni")
    assert f_esc.measure == W["measure_esc"]
    f_meas = mf.rma(measure="RR", ai="ai", bi="bi", ci="ci", di="di", data=TAB)
    _close(f_meas.ni, W["meas"], 0, what="ni (measure)")
    assert f_meas.measure == W["measure_meas"]
    f_obj = mf.rma(esc)
    _close(f_obj.ni, W["esc"], 0, what="ni (escalc object)")
    escNA = _esc()
    escNA["yi"][IN["escNA_row"] - 1] = np.nan     # R: escNA$yi[3] <- NA (in place, so the column keeps its attributes)
    f_na = _run(lambda: mf.rma("yi", "vi", data=escNA))[0]
    _close(f_na.ni, W["na_ni"], 0, what="ni after NA")
    _close(f_na.ni_f, W["na_ni_f"], 0, what="ni.f")
    rt = mf.regtest(f_esc, predictor="ni")
    _close(rt.zval, W["regtest_ni"]["zval"], 1e-8, what="regtest ni zval")
    _close(rt.pval, W["regtest_ni"]["pval"], 1e-8, what="regtest ni pval")
    rt = mf.regtest(f_esc, predictor="ninv")
    _close(rt.zval, W["regtest_ninv"]["zval"], 1e-8, what="regtest ninv zval")
    _close(rt.est, W["regtest_ninv"]["est"], 1e-8, what="regtest ninv est")
    f_mv = mf.rma_mv("yi", "vi", random="~ 1 | alloc", data=esc)
    assert f_mv.measure == W["measure_mv"]
    _close(f_mv.ni, W["mv_ni"], 0, what="rma.mv ni")


# ---- IF-14: na_action ----------------------------------------------------------------------------------------------------
def _datNA():
    d = dict(DAT)
    yi = d["yi"].copy()
    yi[IN["datNA_row"] - 1] = np.nan
    d["yi"] = yi
    return d


def _with_na(act, fn):
    """R: options(na.action = act); fn(); the option is restored (an na_action argument is disregarded by the fitters)."""
    old = mf.set_na_action(act)
    try:
        return fn()
    finally:
        mf.set_na_action(old)


def test_na_action():
    W = O["na_action"]
    for fit, want in ((lambda: mf.rma("yi", "vi", data=_datNA()), W["fail_uni"]),
                      (lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=_datNA()), W["fail_mv"])):
        try:
            _with_na("na.fail", fit)
        except ValueError as e:
            assert str(e) == want
        else:
            raise AssertionError("na.fail did not stop")
    res, _, _, w = _with_na("na.exclude", lambda: _run(lambda: mf.rma("yi", "vi", data=_datNA())))
    _close(res.beta, W["exclude_uni"]["beta"], 1e-8, what="beta")
    _close(res.tau2, W["exclude_uni"]["tau2"], 1e-8, what="tau2")
    assert res.k == W["exclude_uni"]["k"] and w == _lst(W["exclude_uni"]["warnings"])
    res, _, _, w = _with_na("na.exclude", lambda: _run(lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=_datNA())))
    # sigma2 sits on a flat likelihood here (R's nlminb stops 2e-6 away; the log-likelihoods agree to 1e-11),
    # so the fit is compared through logLik and beta
    _close(res.beta, W["exclude_mv"]["beta"], 1e-6, 1e-8, what="mv beta")
    _close(mf.logLik(res), W["exclude_mv"]["logLik"], 1e-8, what="mv logLik")
    assert res.k == W["exclude_mv"]["k"] and w == _lst(W["exclude_mv"]["warnings"])


# ---- BOTH-rma.ls-alpha-bounds-ignored (Py) and EWM-13 ---------------------------------------------------------------------
def test_alpha_bounds():
    W = O["alpha_bounds"]
    res, _, _, w = _run(lambda: mf.rma("yi", "vi", scale="~ x", data=DAT,
                                        control={"alpha.min": [-10, -10], "alpha.max": [10, 10]}))
    _close(res.alpha, W["wide"]["alpha"], 1e-6, what="alpha (wide)")
    _close(res.se_alpha, W["wide"]["se"], 1e-6, what="se.alpha (wide)")
    assert w == _lst(W["wide"]["warnings"])
    res, _, _, w = _run(lambda: mf.rma("yi", "vi", scale="~ x", data=DAT,
                                        control={"alpha_min": [-10, -10], "alpha_max": [10, 0.5]}))
    _close(res.alpha, W["binding"]["alpha"], 1e-6, what="alpha (binding)")
    _close(res.se_alpha, W["binding"]["se"], 1e-6, what="se.alpha (binding)")
    _close(res.beta, W["binding"]["beta"], 1e-6, what="beta (binding)")
    _close(res.tau2, W["binding"]["tau2"], 1e-6, what="tau2 (binding)")
    assert w == _lst(W["binding"]["warnings"]), w
    assert np.all(np.asarray(res.alpha).ravel() <= np.array([10, 0.5]))
    try:
        mf.rma("yi", "vi", scale="~ x", data=DAT, control={"alpha.min": [-10, -np.inf], "alpha.max": [10, 0.5]})
    except ValueError as e:
        assert str(e) == W["onesided"]["error"]
    else:
        raise AssertionError("one-sided bound accepted")


# ---- PY-rma_mv-control-key-spelling, BOTH-rma_mv-optimizer-control-discarded (Py), PY-rma_mv-nearpd-ignored --------------------
def test_mv_control():
    W = O["mv_control"]
    res, _, _, w = _run(lambda: mf.rma_mv("yi", "vi", random="~ 1 | one", data=DAT))
    _close(res.sigma2, W["one"]["sigma2"], 1e-6, 1e-8, what="sigma2 (single level)")
    assert w == _lst(W["one"]["warnings"])
    for key in ("check.k.gtr.1", "check_k_gtr_1"):          # R's dotted name and the Python spelling
        res, _, _, w = _run(lambda: mf.rma_mv("yi", "vi", random="~ 1 | one", data=DAT, control={key: False}))
        _close(res.sigma2, W["one_free"]["sigma2"], 1e-6, 1e-8, what="sigma2 (%s)" % key)
        assert w == _lst(W["one_free"]["warnings"]), (key, w)
    res = mf.rma_mv("yi", "vi", random="~ 1 | study", data=DAT, control={"REMLf": False})
    _close(mf.logLik(res), W["remlf"]["logLik"], 1e-6, 1e-8, what="logLik (REMLf = FALSE)")
    res, _, _, w = _run(lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=DAT,
                                           control={"iter.max": 1000, "rel.tol": 1e-10}))
    _close(res.beta, W["opt"]["beta"], 1e-6, 1e-8, what="beta (optimizer control)")
    _close(mf.logLik(res), W["opt"]["logLik"], 1e-8, what="logLik (optimizer control)")
    # nlminb() is the translation of R's routine since 2026-11-30: 'iter.max' and 'rel.tol' are passed on to it as in R,
    # without a warning (before that a stand-in optimizer ignored them and said so)
    assert w == [], w
    # optim(method="BFGS" / "Nelder-Mead") is R's routine too since 2026-11-30 (tests/port/test_rma_mv_fit.py), so its
    # control arguments are used without a warning; the remaining optimizers are stand-ins and say so
    res2, _, _, w2 = _run(lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=DAT, control={"optimizer": "BFGS", "reltol": 1e-10}))
    assert w2 == [], w2
    _close(res2.beta, W["opt"]["beta"], 1e-6, 1e-8, what="beta (optim BFGS, reltol)")
    res3, _, _, w3 = _run(lambda: mf.rma_mv("yi", "vi", random="~ 1 | study", data=DAT, control={"optimizer": "CG", "reltol": 1e-10}))
    assert len(w3) == 1 and "'reltol'" in w3[0] and "ignored" in w3[0], w3
    # control nearpd = TRUE (Matrix::nearPD) is available since 2026-11-30 and compared with R in test_mv_options.py
    res4 = mf.rma_mv("yi", "vi", random="~ 1 | study", data=DAT, control={"nearpd": True})
    _close(res4.beta, W["opt"]["beta"], 1e-6, 1e-8, what="beta (nearpd)")


def test_uni_unknown_control_silent():
    res, _, _, w = _run(lambda: mf.rma("yi", "vi", data=DAT, control={"tau2_init": 0.1, "tua2.max": 5}))
    _close(res.tau2, O["uni_control"]["tau2_init"], 1e-8, what="tau2")   # 'tau2_init' matched R's tau2.init
    assert w == [], w   # R 5.3-4 ignores unused control arguments without a warning


# ---- PY-rma_glmm-control-subsets-ignored -------------------------------------------------------------------------------------
def test_glmm_control_subsets():
    W = O["glmm_control"]
    res, _, _, w = _run(lambda: mf.rma_glmm(measure="PLO", xi=IN["xi"], ni=IN["ni"],
                                             control={"glmerCtrl": {"calc.derivs": False}, "optCtrl": {"maxit": 500}}))
    _close(res.beta, W["beta_ctrl"], 1e-4, what="glmm beta")
    _close(res.tau2, W["tau2_ctrl"], 1e-4, 1e-8, what="glmm tau2")
    # R 5.3-4 (lme4 2.0.1) gives no warning for this call.  It hands glmerCtrl$calc.derivs to lme4::glmerControl(),
    # and the setting changes the standard error (default 0.135685797618933, calc.derivs = FALSE
    # 0.124538391766595; estimate and tau^2 are the same).  The code here honours calc.derivs since 2026-11-30, so
    # there is no "ignored" message for glmerCtrl any more (the test asked for two messages before that).  One
    # message is left, for optCtrl, which has no counterpart here; R does not use optCtrl for this model either,
    # but says nothing.
    _close(res.se, 0.124538391766595, 1e-5, what="glmm se (calc.derivs = FALSE)")
    res0 = mf.rma_glmm(measure="PLO", xi=IN["xi"], ni=IN["ni"])
    _close(res0.se, 0.135685797618933, 1e-5, what="glmm se (default)")
    assert not [m for m in w if "in 'glmerCtrl'" in m], w
    assert [m for m in w if "in 'optCtrl'" in m] == [
        "Control setting 'maxit' in 'optCtrl' ignored (not used by the fitting code here)."], w


# ---- EWM-16 ------------------------------------------------------------------------------------------------------------------
def test_zcor_warnings():
    W = O["zcor"]
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        d = mf.escalc("ZCOR", ri=IN["zcor_ri"], ni=IN["zcor_ni"])
    assert [str(x.message) for x in w] == _lst(W["warnings"]), [(x.category.__name__, str(x.message)) for x in w]
    _close(d["yi"], W["yi"], 1e-12, what="yi")
    _close(d["vi"], W["vi"], 1e-12, what="vi")


# ---- IF-16 -------------------------------------------------------------------------------------------------------------------
def test_escalc_as_data_frame():
    import pandas as pd
    W = O["escalc_frame"]
    esc = _esc()
    df = pd.DataFrame(esc)
    assert list(df.columns) == W["names"] and len(df) == W["nrow"]
    _close(df["yi"], W["yi"], 1e-12, what="yi")
    _close(df["vi"], W["vi"], 1e-12, what="vi")
    assert list(esc.alloc) == W["alloc"]
    pdf = esc.to_pandas()
    assert list(pdf.columns) == W["names"]
    _close(pdf["vi"], W["vi"], 1e-12, what="to_pandas vi")
    rd = mf.dfround(esc, 2)
    _close(rd["yi"], W["round_yi"], 0, what="dfround yi")
    _close(rd["vi"], W["round_vi"], 0, what="dfround vi")
    _close(rd["ai"], W["round_ai"], 0, what="dfround ai")


if __name__ == "__main__":
    ok = bad = 0
    for _n, _f in list(globals().items()):
        if _n.startswith("test_") and callable(_f):
            try:
                _f()
                ok += 1
            except Exception as _e:
                bad += 1
                print("FAIL", _n, "->", type(_e).__name__, str(_e)[:800])
    print("passed", ok, "failed", bad)
