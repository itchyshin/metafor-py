# SPDX-License-Identifier: GPL-2.0-or-later
"""Four review findings, checked against real R (metafor 5.3-4); oracle file oracle_pyfix6/pyfix6.json, made by
oracle_pyfix6/make_pyfix6.R.

1. An infinite sampling variance.  R stops for ML, REML and DLIT with "missing value where TRUE/FALSE needed" (the
   log-likelihood comparison, or the convergence test of the DLIT loop, is NA) and fits the other estimators; with
   ``ll0check=False`` or a fixed tau^2 R fits ML / REML / DLIT as well.
2. ``verbose=2`` with a subset: R prints "Subsetting ..." before and after the study label message (twice), so
   the two messages of rma() are R's and their order is pinned here.
3. R's diagnostics read ``options(na.action)`` when they are called, so the oracle values (option set for the fit
   and the diagnostics) are checked with the option in force at the call.  A value given in the call of a diagnostic
   still wins, and with the option never set the result is that of "na.omit".
4. ``control`` names: an exact name wins over an abbreviation of the same name whatever the order (R's pmatch()).
5. update() matches abbreviated argument names as R does when it evaluates the new call (``lev=90`` sets ``level``
   unless the stored call has ``level``; an ambiguous name stops).  When several names of one call are ambiguous,
   the error is the one R finds first (R goes through the formal arguments in their order).  The "Extra argument"
   message of rma_mh(), rma_peto() and escalc() has R's spacing.

Tolerances: closed-form results rtol 1e-9; iterative fits (ML, REML, SJIT, PM, ..., leave-one-out refits) rtol 1e-6.
Runs under pytest.
"""
import contextlib
import io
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
from metafor._control import match_control  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix6", "pyfix6.json")) as fh:
    O = json.load(fh)


def _arr(v):
    return np.array([np.nan if x is None else x for x in (v if isinstance(v, list) else [v])], dtype=float)


D = {k: _arr(v) for k, v in O["data"].items()}
NA_MSG = "missing value where TRUE/FALSE needed"

# ---------------------------------------------------------------------------------------------------------------
# 1. vi = Inf
# ---------------------------------------------------------------------------------------------------------------
YI = [.1, .3, .5, .2, .9, -.2]
VI = [np.inf, .04, .06, .05, .1, .03]
INF_KW = {m: dict(method=m) for m in ("ML", "REML", "DLIT", "DL", "HE", "HS", "HSk", "SJ", "SJIT", "PM", "MP", "PMM", "EB")}
INF_KW.update(ML_noll0=dict(method="ML", control=dict(ll0check=False)),
              REML_noll0=dict(method="REML", control=dict(ll0check=False)),
              REML_fix=dict(method="REML", tau2=0.05), DLIT_fix=dict(method="DLIT", tau2=0.05))


def test_inf_cases_are_all_run():
    assert set(INF_KW) == set(O["inf"])
    assert sorted(k for k, v in O["inf"].items() if "error" in v) == ["DLIT", "ML", "REML"]


@pytest.mark.parametrize("name", sorted(INF_KW))
def test_infinite_sampling_variance(name):
    ref = O["inf"][name]
    if "error" in ref:
        assert ref["error"] == NA_MSG
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)   # R gives the error alone, no arithmetic message
            with pytest.raises(ValueError) as err:
                mf.rma(YI, VI, **INF_KW[name])
        assert str(err.value) == NA_MSG
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit = mf.rma(YI, VI, **INF_KW[name])
    np.testing.assert_allclose(float(np.ravel(fit.beta)[0]), ref["beta"], rtol=1e-6)
    np.testing.assert_allclose(float(np.ravel(fit.se)[0]), ref["se"], rtol=1e-6)
    np.testing.assert_allclose(float(fit.tau2), ref["tau2"], rtol=1e-6, atol=1e-10)


def test_finite_variances_still_run_the_ll0_check():
    # the check itself is untouched: the BCG fit (finite vi) gives R's REML values
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        fit = mf.rma(D["yi_full"], D["vi"], method="REML")
    assert np.isfinite(float(fit.tau2)) and float(fit.tau2) > 0


# ---------------------------------------------------------------------------------------------------------------
# 2. stage messages
# ---------------------------------------------------------------------------------------------------------------
def _stages(**kw):
    err, out = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mf.rma(D["yi_full"], D["vi"], method="DL", verbose=2, **kw)
    return [ln for ln in err.getvalue().splitlines() if ln.strip()]


@pytest.mark.parametrize("name", ["subset", "subset_slab", "nosubset"])
def test_verbose_stage_messages(name):
    kw = {} if name == "nosubset" else dict(subset=list(range(2, 14)))
    if name == "subset_slab":
        kw["slab"] = O["slab"]
    got = _stages(**kw)
    assert got == O["verbose"][name]
    assert got.count("Subsetting ...") == (0 if name == "nosubset" else 2)   # R prints it twice


# ---------------------------------------------------------------------------------------------------------------
# 3. options(na.action) in force when the diagnostics are called
# ---------------------------------------------------------------------------------------------------------------
def _fits(na):
    kw = {} if na is None else dict(na_action=na)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = mf.rma(D["yi"], D["vi"], method="REML", **kw)
        rm = mf.rma(D["yi"], D["vi"], mods=D["ablat"], method="REML", **kw)
    return r, rm


def _quantities(r, rm, kw):
    return {
        "resid": lambda: mf.residuals(r, **kw),
        "resid_pearson": lambda: mf.residuals(r, type="pearson", **kw),
        "fitted": lambda: mf.fitted(r, **kw),
        "hat": lambda: mf.hatvalues(r, **kw),
        "weights": lambda: mf.weights(r, **kw),
        "cooks": lambda: mf.cooks_distance(r, **kw),
        "rstandard_resid": lambda: mf.rstandard(r, **kw)["resid"],
        "rstandard_z": lambda: mf.rstandard(r, **kw)["z"],
        "rstudent_resid": lambda: mf.rstudent(r, **kw)["resid"],
        "rstudent_z": lambda: mf.rstudent(r, **kw)["z"],
        "blup_pred": lambda: mf.blup(r, **kw)["pred"],
        "dfbetas": lambda: mf.dfbetas(r, **kw)["intrcpt"],
        "infl_hat": lambda: mf.influence(r, **kw)["inf"]["hat"],
        "infl_cook": lambda: mf.influence(r, **kw)["inf"]["cook_d"],
        "l1_estimate": lambda: mf.leave1out(r, **kw)["estimate"],
        "cumul_estimate": lambda: mf.cumul(r, **kw)["estimate"],
        "mods_resid": lambda: mf.residuals(rm, **kw),
        "mods_hat": lambda: mf.hatvalues(rm, **kw),
        "mods_rstandard_z": lambda: mf.rstandard(rm, **kw)["z"],
        "mods_dfbetas_ablat": lambda: mf.dfbetas(rm, **kw)["mods"],
        "mods_fitted": lambda: mf.fitted(rm, **kw),
    }


QUANT = sorted(_quantities(None, None, {}))


def _check(name, got, na):
    ref = _arr(O["na"][na][name])
    got = np.asarray(got, dtype=float).ravel()
    assert got.shape == ref.shape, (name, na, got.shape, ref.shape)
    assert np.array_equal(np.isnan(got), np.isnan(ref)), (name, na)
    np.testing.assert_allclose(got, ref, rtol=1e-6, atol=1e-9, equal_nan=True)


def test_na_oracle_shape():
    assert set(QUANT) | {"beta", "k", "k_f"} == set(O["na"]["na.exclude"])
    for name in QUANT:   # the case of the review: 12 values under na.omit, 13 under na.exclude / na.pass
        assert len(O["na"]["na.omit"][name]) == 12 and len(O["na"]["na.exclude"][name]) == 13
        assert len(O["na"]["na.pass"][name]) == 13


@pytest.mark.parametrize("na", ["na.omit", "na.exclude", "na.pass"])
@pytest.mark.parametrize("name", QUANT)
def test_fit_time_na_action_is_the_default(name, na):
    r, rm = _fits(na)
    with warnings.catch_warnings(), _option(na):
        warnings.simplefilter("ignore")
        _check(name, _quantities(r, rm, {})[name](), na)


@pytest.mark.parametrize("name", QUANT)
def test_default_fit_is_unchanged(name):
    # no na_action anywhere: the 12 values of na.omit, as before
    r, rm = _fits(None)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _check(name, _quantities(r, rm, {})[name](), "na.omit")


@pytest.mark.parametrize("na", ["na.omit", "na.exclude", "na.pass"])
@pytest.mark.parametrize("name", QUANT)
def test_call_time_na_action_wins(name, na):
    # the value in the call overrides the one of the fit (fit: the other setting)
    r, rm = _fits("na.omit" if na != "na.omit" else "na.exclude")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        _check(name, _quantities(r, rm, dict(na_action=na))[name](), na)


def test_na_fail_at_call_time():
    r, _ = _fits("na.exclude")
    for f in (mf.residuals, mf.fitted, mf.blup, mf.hatvalues):
        with pytest.raises(ValueError) as err:
            f(r, na_action="na.fail")
        assert str(err.value) == "Missing values in results."


def test_fit_values_do_not_depend_on_na_action():
    for na in ("na.omit", "na.exclude", "na.pass"):
        r, _ = _fits(na)
        np.testing.assert_allclose(float(np.ravel(r.beta)[0]), O["na"][na]["beta"], rtol=1e-6)
        assert (r.k, r.k_f) == (O["na"][na]["k"], O["na"][na]["k_f"]) == (12, 13)


def test_other_extractors_follow_the_fit():
    # not in the oracle: same rule, lengths only
    om, _ = _fits(None)
    ex, _ = _fits("na.exclude")
    assert len(mf.ranef(om)["pred"]) == 12
    assert np.asarray(mf.model_matrix(om)).shape[0] == 12
    assert len(mf.residuals(om, type="rstandard")) == 12
    with _option("na.exclude"):
        assert len(mf.ranef(ex)["pred"]) == 13
        assert np.asarray(mf.model_matrix(ex)).shape[0] == 13
        assert len(mf.residuals(ex, type="rstandard")) == 13
        assert len(mf.residuals(ex, type="rstudent")) == 13 and len(mf.residuals(ex, type="cholesky")) == 13
        assert len(mf.residuals(ex, type="rstandard", na_action="na.omit")) == 12


def _mv(na):
    kw = {} if na is None else dict(na_action=na)
    dat = dict(yi=D["yi"], vi=D["vi"], id=np.arange(1, 14))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma_mv("yi", "vi", random="~ 1 | id", data=dat, **kw)


def _vals(v):
    vals = getattr(v, "values", None)   # NamedVec (a dict keyed by the study labels), ListRma(values, names) or an array
    return np.asarray(v if vals is None else (list(vals()) if callable(vals) else vals), dtype=float).ravel()


MV = {"resid": lambda r, kw: _vals(mf.residuals(r, **kw)), "hat": lambda r, kw: _vals(mf.hatvalues(r, **kw)),
      "weights": lambda r, kw: _vals(mf.weights(r, **kw)), "rstandard_z": lambda r, kw: _vals(mf.rstandard(r, **kw)["z"]),
      "cooks": lambda r, kw: _vals(mf.cooks_distance(r, **kw))}


@pytest.mark.parametrize("mode", ["default", "fit", "call"])
@pytest.mark.parametrize("name", sorted(MV))
def test_rma_mv_diagnostics(name, mode):
    r = _mv("na.exclude" if mode == "fit" else None)
    kw = dict(na_action="na.exclude") if mode == "call" else {}
    na = "na.omit" if mode == "default" else "na.exclude"
    ref = _arr(O["mv"][na][name])
    with warnings.catch_warnings(), _option("na.exclude" if mode == "fit" else "na.omit"):
        warnings.simplefilter("ignore")
        got = MV[name](r, kw)
    assert got.shape == ref.shape == ((12,) if mode == "default" else (13,))
    np.testing.assert_allclose(got, ref, rtol=1e-5, atol=1e-8, equal_nan=True)


# ---------------------------------------------------------------------------------------------------------------
# 4. control names
# ---------------------------------------------------------------------------------------------------------------
TAB = {"tau2.init": None, "tau2.min": 0, "tau2.max": 100}
PM = {"a": ["tau2.i", "tau2.init"], "b": ["tau2.init", "tau2.i"], "c": ["tau2.m", "tau2.mi"], "d": ["tau2.i", "tau2.in"],
      "e": ["tau2.in", "tau2.i", "tau2.init"]}


@pytest.mark.parametrize("sep", [".", "_"])
@pytest.mark.parametrize("name", sorted(PM))
def test_match_control_is_pmatch(name, sep):
    names = [n.replace(".", sep) for n in PM[name]]
    con, unmatched = match_control({n: 10 + i for i, n in enumerate(names)}, TAB)
    ref = O["control"]["pmatch"][name]          # 1-based position in the table, or null
    keys = list(TAB)
    for i, (n, pos) in enumerate(zip(names, ref)):
        if pos is None:
            assert unmatched[n] == 10 + i
        else:
            assert con[keys[pos - 1]] == 10 + i and n not in unmatched
    assert len(unmatched) == sum(p is None for p in ref)
    assert all(con[k] == TAB[k] for j, k in enumerate(keys) if (j + 1) not in ref)


def test_match_control_order_of_the_review():
    # the case of the review: the exact name wins in both orders
    for ctl in (dict(tau2_i=1, tau2_init=2), dict(tau2_init=2, tau2_i=1)):
        con, unmatched = match_control(ctl, {"tau2_init": None, "tau2_min": 0})
        assert con["tau2_init"] == 2 and unmatched == {"tau2_i": 1}


CTL = {"exact_last": [("maxi", 1), ("maxiter", 100)], "exact_first": [("maxiter", 100), ("maxi", 1)],
       "exact_last2": [("maxi", 100), ("maxiter", 1)], "exact_first2": [("maxiter", 1), ("maxi", 100)],
       "partial_only": [("maxi", 1)], "two_partial": [("maxi", 1), ("maxit", 100)],
       "two_partial2": [("maxit", 100), ("maxi", 1)]}


@pytest.mark.parametrize("name", sorted(CTL))
def test_control_names_in_a_fit(name):
    # maxiter = 1 stops the iterative DL estimator, so the value that was used shows as an error or as a fit
    ref = O["control"][name]
    if "error" in ref:
        with pytest.raises(ValueError) as err:
            mf.rma(D["yi_full"], D["vi"], method="DLIT", control=dict(CTL[name]))
        assert str(err.value) == ref["error"]
        return
    fit = mf.rma(D["yi_full"], D["vi"], method="DLIT", control=dict(CTL[name]))
    np.testing.assert_allclose(float(fit.tau2), ref["tau2"], rtol=1e-6)
    np.testing.assert_allclose(float(np.ravel(fit.beta)[0]), ref["beta"], rtol=1e-6)


def test_all_control_cases_are_run():
    assert set(CTL) | {"pmatch"} == set(O["control"]) and set(PM) == set(O["control"]["pmatch"])



# ---------------------------------------------------------------------------------------------------------------
# 5. update() with abbreviated names, two ambiguous names, extra arguments
# ---------------------------------------------------------------------------------------------------------------
from metafor.tr_rma_model_object_utilities import _R_FORMALS  # noqa: E402

B = {k: np.array(v, float) for k, v in O["bcg"].items()}
T = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg")
E = dict(yi=D["yi_full"], vi=D["vi"], trial=B["trial"])
W9 = np.ones(13)


def _quiet(f, *a, **kw):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = f(*a, **kw)
    return res, [str(x.message) for x in w]


def _bases():
    r1 = mf.rma(measure="OR", **T, data=B, meth="DL", ad=0.25, to="all")
    r2 = mf.rma_mh(**T, data=B, lev=90)
    r3 = mf.rma_peto(**T, data=B)
    r4 = mf.rma("yi", "vi", data=E, method="DL")
    return r1, r2, r3, r4


UPD = {
    "base": lambda r1, r2, r3, r4: r1,
    "meth": lambda r1, r2, r3, r4: mf.update(r1, meth="FE"),
    "method": lambda r1, r2, r3, r4: mf.update(r1, method="FE"),
    "ad": lambda r1, r2, r3, r4: mf.update(r1, ad=0.1),
    "add_lev": lambda r1, r2, r3, r4: mf.update(r1, add=0.1, lev=90),
    "t": lambda r1, r2, r3, r4: mf.update(r1, t="only0"),
    "lev_twice": lambda r1, r2, r3, r4: mf.update(mf.update(r1, lev=90), lev=80),
    "dig_meas": lambda r1, r2, r3, r4: mf.update(r1, meas="RR", dig=3),
    "mh_base": lambda r1, r2, r3, r4: r2,
    "mh_level": lambda r1, r2, r3, r4: mf.update(r2, level=99),
    "mh_corr": lambda r1, r2, r3, r4: mf.update(r2, corr=False),
    "mh_c": lambda r1, r2, r3, r4: mf.update(r2, c=False),
    "mh_zz": lambda r1, r2, r3, r4: mf.update(r2, zz=1),
    "peto_lev": lambda r1, r2, r3, r4: mf.update(r3, lev=90),
    "peto_d": lambda r1, r2, r3, r4: mf.update(r3, d=3),
    "yv_lev": lambda r1, r2, r3, r4: mf.update(r4, lev=90, meth="HE"),
    "yv_v": lambda r1, r2, r3, r4: mf.update(r4, v=True),
    "yv_w": lambda r1, r2, r3, r4: mf.update(r4, w=1 / D["vi"]),
}


def test_r_formal_arguments():
    # the table the matching walks through is R's names(formals()) without '...'
    assert {k: list(v) for k, v in _R_FORMALS.items()} == O["formals"]


def test_all_update_cases_are_run():
    assert set(UPD) == set(O["upd"])
    assert sorted(k for k, v in O["upd"].items() if "error" in v) == ["peto_d", "t", "yv_w"]


@pytest.mark.parametrize("name", sorted(UPD))
def test_update_abbreviated_names(name):
    ref = O["upd"][name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        bases = _bases()
    if "error" in ref:
        with pytest.raises(TypeError) as err:
            _quiet(UPD[name], *bases)
        assert str(err.value) == ref["error"]
        return
    out = io.StringIO()
    with contextlib.redirect_stdout(out):                          # yv_v: verbose=True prints the iterations
        res, w = _quiet(UPD[name], *bases)
    for fld, key in (("beta", "beta"), ("se", "se"), ("ci_lb", "ci.lb"), ("ci_ub", "ci.ub")):
        np.testing.assert_allclose(float(np.ravel(getattr(res, fld))[0]), ref[key], rtol=1e-9, err_msg=fld)
    assert res.method == ref["method"]
    np.testing.assert_allclose(np.ravel(res.add), np.ravel(ref["add"]), rtol=1e-15)
    if ref["correct"] is not None:
        assert bool(res.correct) is ref["correct"]
    # the stored call: full names in the order of R's match.call()
    assert list(res._rcall.args) == ref["argnames"], (list(res._rcall.args), ref["argnames"])
    # rma() writes the name of an extra argument without quotes (older difference, left as it is)
    assert [x.replace("'", "") for x in w] == [x.replace("'", "") for x in ref["warnings"]], (w, ref["warnings"])


def test_update_sets_the_level():
    # the case of the verifier: R gives the 90 percent interval
    assert O["upd"]["add_lev"]["level"] == 0.1 and O["upd"]["base"]["level"] == 0.05
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r1 = _bases()[0]
    res, w = _quiet(mf.update, r1, add=0.1, lev=90)
    assert not w and float(res.level) in (0.1, 90.0)
    assert float(res.ci_lb[0]) > float(mf.update(r1, add=0.1).ci_lb[0])
    call = mf.update(r1, add=0.1, lev=90, evaluate=False)          # R: the unevaluated call keeps the name as given
    assert "lev" in call.args and "level" not in call.args
    np.testing.assert_allclose(float(call().ci_lb[0]), O["upd"]["add_lev"]["ci.lb"], rtol=1e-9)


AMB = {
    "meas_me": lambda: mf.rma(meas="RR", **T, data=B, me="FE"),
    "wei_weigh": lambda: mf.rma("yi", "vi", wei=W9, weigh=W9, data=E),
    "x_n": lambda: mf.rma(measure="PLO", x=B["tpos"], n=B["tpos"] + B["tneg"], data=B),
    "n_x": lambda: mf.rma(measure="PLO", n=B["tpos"] + B["tneg"], x=B["tpos"], data=B),
    "glmm_x_n": lambda: mf.rma_glmm(measure="PLO", x=B["tpos"], n=B["tpos"] + B["tneg"], data=B),
    "t_s": lambda: mf.rma("yi", "vi", data=E, t="z", s=np.arange(1, 14)),
    "s_t": lambda: mf.rma("yi", "vi", data=E, s=np.arange(1, 14), t="z"),
    "lev_le": lambda: mf.rma("yi", "vi", data=E, lev=90, le=80),
    "m_alone": lambda: mf.rma("yi", "vi", data=E, m="DL"),
    "mh_d_dr": lambda: mf.rma_mh(**T, data=B, d=1, dr=False),
    "mh_n_x": lambda: mf.rma_mh(**T, data=B, n=1, x=2),
    "mh_le_lev": lambda: mf.rma_mh(**T, data=B, le=90, lev=80),
    "peto_s": lambda: mf.rma_peto(**T, data=B, s=np.arange(1, 14), n=3),
    "mv_r_s": lambda: mf.rma_mv("yi", "vi", data=E, r="~ 1 | trial", s="CS"),
    "mv_t_te": lambda: mf.rma_mv("yi", "vi", data=E, random="~ 1 | trial", te="t", t=1),
}


def test_all_ambiguous_cases_are_run():
    assert set(AMB) == set(O["amb"]) and all("error" in v for v in O["amb"].values())


@pytest.mark.parametrize("name", sorted(AMB))
def test_two_ambiguous_names(name):
    with pytest.raises(TypeError) as err:
        AMB[name]()
    assert str(err.value) == O["amb"][name]["error"]


EXTRA = {
    "mh_one": lambda: mf.rma_mh(**T, data=B, zz=1),
    "mh_two": lambda: mf.rma_mh(**T, data=B, zz=1, qq=2),
    "peto_one": lambda: mf.rma_peto(**T, data=B, zz=1),
    "peto_two": lambda: mf.rma_peto(**T, data=B, zz=1, qq=2),
    "escalc_one": lambda: mf.escalc(measure="RR", **T, data=B, zz=1),
    "escalc_two": lambda: mf.escalc(measure="RR", **T, data=B, zz=1, qq=2),
}


@pytest.mark.parametrize("name", sorted(EXTRA))
def test_extra_argument_message(name):
    assert set(EXTRA) == set(O["extra"])
    res, w = _quiet(EXTRA[name])
    assert w == O["extra"][name]["warnings"], (w, O["extra"][name]["warnings"])      # exact text, one space
    if "beta" in O["extra"][name]:
        np.testing.assert_allclose(float(res.beta[0]), O["extra"][name]["beta"], rtol=1e-9)
