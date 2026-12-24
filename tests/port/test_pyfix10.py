# SPDX-License-Identifier: GPL-2.0-or-later
"""Findings of the final audit (FINALAUDIT-python.md, A1 to A8 and B1), each pinned by fresh R output (metafor 5.3-4);
oracle file oracle_pyfix10/pyfix10.json, made by oracle_pyfix10/make_pyfix10.R.

1. fsn(), hettest(), ranktest(), regtest() and tes() honour ``subset=`` with vector input (a column of ``data``,
   1-based positions, negative positions, a boolean mask), as R does; with a model object R's warning
   "Arguments 'vi', 'sei', and 'subset' ignored ..." is given (tes() ignores it silently, as R does).
   regtest(ni=) on a model fitted with ``subset=`` selects the same studies as R.
2. Unknown arguments give R's warning "Extra argument ('bogus') disregarded." (same text, same number of times)
   in the bias tests, confint() of every model class, vif(), anova(), predict() and rcalc().
3. confint() and profile() of rma_mv() fits that dropped rows (missing values or ``subset=``) equal R: default,
   UN and HCS structures, a known correlation matrix (``R=``) and a spatial structure; vif() of such a fit.
4. conv_delta() and conv_wald(): a missing value (NaN) in the inputs or already in the data is R's NA, so it does
   not wipe the other value of the pair, and a non-missing value is never overwritten.  escalc(measure="GEN")
   follows R's NaN rule for a NaN input (a NaN yi sets vi to NA, see COMPATIBILITY.md); R's NA is given as None,
   and then vi is kept, as in R.
5. to_long(): when the data already has a column with a name the function creates, both columns are kept (R keeps
   both); to_dict() gives the second one R's make.unique() name ("n.1").
6. metafor.summary() of a rma_glmm() fit prints the fit-statistics block, as fit.summary() and R do.
7. matreg() reads variable names from the labels of a pandas data frame and from the dimnames of an RArray.

Tolerances: closed-form results 1e-7; rma_mv fits, profile likelihoods and CI bounds 1e-4 (iterative); the
limit estimate of tes() 1e-4.  Runs under pytest.
"""
import json
import os
import re
import sys
import warnings

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import metafor as mf  # noqa: E402
from metafor.reshape import RArray, Factor  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix10", "pyfix10.json")) as fh:
    O = json.load(fh)


def _arr(v):
    if isinstance(v, np.ndarray):
        return v.astype(float).ravel()
    a = np.array([np.nan if x is None else x for x in (v if isinstance(v, list) else [v])], dtype=float)
    a[a >= 1e300] = np.inf
    a[a <= -1e300] = -np.inf
    return a


def _col(v):
    if any(isinstance(x, str) for x in v):
        return np.array(v, dtype=object)
    if all(isinstance(x, bool) for x in v):
        return np.array(v, dtype=bool)
    return _arr(v)


def _frame(d):
    return {k: _col(v) for k, v in d.items()}


def _list(w):
    return [] if w is None else ([w] if isinstance(w, str) else list(w))


def _same(got, ref, rtol, what, atol=None):
    got = np.asarray(got, dtype=float).ravel()
    ref = _arr(ref)
    assert got.shape == ref.shape, (what, got, ref)
    assert np.array_equal(np.isnan(got), np.isnan(ref)), (what, got, ref)
    np.testing.assert_allclose(got, ref, rtol=rtol, atol=rtol * 1e-2 if atol is None else atol, equal_nan=True,
                               err_msg=str(what))


def _run(f):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = f()
    return r, [str(x.message) for x in w]


def _quiet(f, *a, **kw):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return f(*a, **kw)


DU = _frame(O["du"])
DU["sel"] = np.array(O["du"]["sel"], dtype=bool)

# ---------------------------------------------------------------------------------------------------------------
# 1. subset= in the bias tests
# ---------------------------------------------------------------------------------------------------------------
SUBS = {"col": "sel", "pos": np.r_[1:10, 12:15], "neg": np.array([-2, -7]), "lgl": list(DU["sel"])}
_V = dict(data=DU)
BIAS = {
    "fsn_ros": (lambda s: mf.fsn("yi", "vi", subset=s, **_V), ("fsnum", "pval")),
    "fsn_orw": (lambda s: mf.fsn("yi", "vi", subset=s, type="Orwin", target=.1, **_V), ("fsnum", "meanes")),
    "fsn_rbg": (lambda s: mf.fsn("yi", "vi", subset=s, type="Rosenberg", **_V), ("fsnum", "pval")),
    "fsn_gen": (lambda s: mf.fsn("yi", "vi", subset=s, type="General", **_V), ("fsnum", "pval", "est")),
    "het_sc": (lambda s: mf.hettest("yi", "vi", subset=s, boot=False, **_V), ("statistic", "df", "pval")),
    "het_lrt": (lambda s: mf.hettest("yi", "vi", subset=s, test=["LRT", "Wald"], boot=False, method="ML", **_V),
                ("statistic", "df", "pval")),
    "rank": (lambda s: mf.ranktest("yi", "vi", subset=s, **_V), ("tau", "pval")),
    "reg_rma": (lambda s: mf.regtest("yi", "vi", subset=s, **_V), ("zval", "pval", "est")),
    "reg_lm": (lambda s: mf.regtest("yi", "vi", subset=s, model="lm", **_V), ("zval", "pval", "dfs")),
    "reg_ni": (lambda s: mf.regtest("yi", "vi", ni="ni", subset=s, predictor="ni", **_V), ("zval", "pval")),
    "tes": (lambda s: mf.tes("yi", "vi", subset=s, **_V), ("O", "E", "pval", "theta_lim")),
}
CASES1 = [(fn, sn) for fn in BIAS for sn in SUBS]


@pytest.mark.parametrize("fn,sn", CASES1, ids=["%s-%s" % c for c in CASES1])
def test_bias_subset(fn, sn):
    ref = O["b1"]["%s_%s" % (fn, sn)]
    f, fields = BIAS[fn]
    res, w = _run(lambda: f(SUBS[sn]))
    for fld in fields:
        tol = 1e-4 if fld == "theta_lim" else 1e-7
        _same(getattr(res, fld), ref["value"][fld], tol, (fn, sn, fld))
    # R's "k studies with NAs omitted" warning is given for the studies left after subsetting
    assert [m for m in w if "omitted" in m] == [m for m in _list(ref["warnings"]) if "omitted" in m], (fn, sn, w)


@pytest.mark.parametrize("tag", ["m_fsn", "m_het", "m_rank", "m_reg", "m_tes"])
def test_bias_model_object_subset(tag):
    u0 = _quiet(mf.rma, "yi", "vi", data=DU)
    s = np.arange(1, 6)
    call = {"m_fsn": lambda: mf.fsn(u0, subset=s).fsnum, "m_het": lambda: mf.hettest(u0, subset=s, boot=False).statistic,
            "m_rank": lambda: mf.ranktest(u0, subset=s).pval, "m_reg": lambda: mf.regtest(u0, subset=s).zval,
            "m_tes": lambda: mf.tes(u0, subset=s).pval}[tag]
    res, w = _run(call)
    ref = O["b1"][tag]
    _same(res, ref["value"], 1e-7, tag)
    assert [m for m in w if "ignored" in m] == _list(ref["warnings"]), (tag, w)


def test_regtest_ni_on_subset_fit():
    us = _quiet(mf.rma, "yi", "vi", data=DU, subset=np.r_[1:10, 12:15])
    r = _quiet(mf.regtest, us, ni=DU["ni"], predictor="ni")
    _same([r.zval, r.pval], [O["b1"]["reg_fit_ni"]["value"][k] for k in ("zval", "pval")], 1e-7, "reg_fit_ni")
    um = _quiet(mf.rma, "yi", "vi", mods="~ m", data=DU, subset=np.array([-3]))
    r = _quiet(mf.regtest, um, ni=DU["ni"], predictor="sqrtninv")
    _same([r.zval, r.pval], [O["b1"]["reg_fit_ni_mod"]["value"][k] for k in ("zval", "pval")], 1e-7, "reg_fit_ni_mod")


# ---------------------------------------------------------------------------------------------------------------
# 2. unknown arguments
# ---------------------------------------------------------------------------------------------------------------
_B = mf.load_dataset("dat.bcg")
_E = mf.escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_B)
_FITS = {}


def _fit(name):
    if name not in _FITS:
        mk = {
            "u0": lambda: mf.rma("yi", "vi", data=_E), "u": lambda: mf.rma("yi", "vi", mods="~ ablat", data=_E),
            "u2": lambda: mf.rma("yi", "vi", mods="~ ablat + year", data=_E),
            "mh": lambda: mf.rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_B),
            "pt": lambda: mf.rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_B),
            "mv": lambda: mf.rma_mv("yi", "vi", random="~ 1 | trial", data=_E),
            "ls": lambda: mf.rma("yi", "vi", scale="~ ablat", data=_E),
            "sm": lambda: mf.selmodel(_fit("u0"), type="beta")}[name]
        _FITS[name] = _quiet(mk)
    return _FITS[name]


DOTS = {
    "fsn_v": lambda: mf.fsn("yi", "vi", data=_E, bogus=1), "fsn_m": lambda: mf.fsn(_fit("u0"), bogus=1),
    "het_v": lambda: mf.hettest("yi", "vi", data=_E, boot=False, bogus=1),
    "het_m": lambda: mf.hettest(_fit("u0"), boot=False, bogus=1),
    "rank_v": lambda: mf.ranktest("yi", "vi", data=_E, bogus=1), "rank_m": lambda: mf.ranktest(_fit("u0"), bogus=1),
    "reg_v": lambda: mf.regtest("yi", "vi", data=_E, bogus=1), "reg_m": lambda: mf.regtest(_fit("u0"), bogus=1),
    "tes_v": lambda: mf.tes("yi", "vi", data=_E, bogus=1), "tes_m": lambda: mf.tes(_fit("u0"), bogus=1),
    "tes_2": lambda: mf.tes(_fit("u0"), bogus=1, other=2),
    "ci_uni": lambda: mf.confint(_fit("u0"), bogus=1), "ci_mh": lambda: mf.confint(_fit("mh"), bogus=1),
    "ci_peto": lambda: mf.confint(_fit("pt"), bogus=1), "ci_mv": lambda: mf.confint(_fit("mv"), bogus=1),
    "ci_ls": lambda: mf.confint(_fit("ls"), bogus=1), "ci_sel": lambda: mf.confint(_fit("sm"), bogus=1),
    "vif": lambda: mf.vif(_fit("u2"), bogus=1), "anova": lambda: mf.anova(_fit("u"), bogus=1),
    "predict": lambda: mf.predict(_fit("u"), bogus=1), "predict_ls": lambda: mf.predict(_fit("ls"), bogus=1),
    "rcalc": lambda: mf.rcalc("ri ~ var1 + var2 | study", ni="ni", data=mf.load_dataset("dat.craft2003"), bogus=1),
}


@pytest.mark.parametrize("tag", sorted(DOTS))
def test_extra_argument_warning(tag):
    _, w = _run(DOTS[tag])
    assert [m for m in w if "Extra argument" in m] == _list(O["dots"][tag]["warnings"]), (tag, w)


def test_extra_argument_does_not_change_result():
    r, _ = _run(DOTS["fsn_v"])
    _same(r.fsnum, O["dots"]["fsn_v_value"]["value"], 1e-12, "fsn with bogus")


# ---------------------------------------------------------------------------------------------------------------
# 3. confint() / profile() / vif() of rma_mv fits that dropped rows
# ---------------------------------------------------------------------------------------------------------------
DM = _frame(O["dm"])
_C = np.array(O["C"], dtype=float)
MVFITS = {
    "na_x": lambda: mf.rma_mv("yi", "vi", mods="~ x", random="~ 1 | study/es", data=DM),
    "sub": lambda: mf.rma_mv("yi", "vi", random="~ 1 | study/es", data=DM, subset=(DM["es"] != 7) & (DM["es"] != 8)),
    "sub_x": lambda: mf.rma_mv("yi", "vi", mods="~ x", random="~ 1 | study/es", data=DM, subset=DM["study"] != 2,
                               method="ML"),
    "un": lambda: mf.rma_mv("yi", "vi", random="~ g | study", struct="UN", data=DM),
    "hcs": lambda: mf.rma_mv("yi", "vi", mods="~ x", random="~ g | study", struct="HCS", data=DM, method="ML"),
    "known": lambda: mf.rma_mv("yi", "vi", random=["~ 1 | sp", "~ 1 | es"], R={"sp": (_C, O["Cnames"])}, data=DM),
    "spat": lambda: mf.rma_mv("yi", "vi", random="~ lat + lon | study", struct="SPEXP", data=DM, subset=DM["es"] != 2),
}
_MV = {}


def _mv(name):
    if name not in _MV:
        _MV[name] = _quiet(MVFITS[name])
    return _MV[name]


def _ci_flat(ci, part):
    out = []
    for p in (ci.parts if hasattr(ci, "parts") else [ci]):
        v = getattr(p, part, None)
        if v is not None:
            out.append(np.asarray(v, dtype=float).ravel())
    return np.concatenate(out) if out else np.zeros(0)


def _ref_flat(ref, part):
    parts = ref if isinstance(ref, list) else list(ref.values())
    vals = [_arr(p[part]) for p in parts if p.get(part) is not None]
    return np.concatenate(vals) if vals else np.zeros(0)


@pytest.mark.parametrize("name", sorted(MVFITS))
def test_mv_fit_is_r_fit(name):
    f, ref = _mv(name), O["mv"][name]["fit"]
    assert f.k == ref["k"]
    _same(f.beta, ref["beta"], 1e-4, (name, "beta"), atol=1e-6)
    _same(f.logLik(), ref["ll"], 1e-6, (name, "ll"))


@pytest.mark.parametrize("name", sorted(MVFITS))
def test_mv_confint_dropped_rows(name):
    ci = _quiet(mf.confint, _mv(name))
    ref = O["mv"][name]["ci"]["value"]
    _same(_ci_flat(ci, "random"), _ref_flat(ref, "random"), 1e-4, (name, "random"), atol=1e-5)
    cf = _quiet(mf.confint, _mv(name), fixed=True)
    _same(_ci_flat(cf, "fixed"), _ref_flat(O["mv"][name]["ci_fixed"]["value"], "fixed"), 1e-5, (name, "fixed"))


PROF = {"na_x": "sigma2", "sub": "sigma2", "un": "rho", "hcs": "tau2", "known": "sigma2"}
PROFPOS = {"na_x": 1, "sub": 2, "un": 1, "hcs": 2, "known": 1}


@pytest.mark.parametrize("name", sorted(PROF))
def test_mv_profile_dropped_rows(name):
    comp = PROF[name]
    p = _quiet(mf.profile, _mv(name), **{comp: PROFPOS[name]}, steps=5, progbar=False, plot=False)
    ref = O["mv"][name]["prof"]["value"]
    _same(p[comp], ref["x"], 1e-4, (name, "x"), atol=1e-6)
    _same(p["ll"], ref["ll"], 1e-4, (name, "ll"))


def test_mv_vif_dropped_rows():
    f = _quiet(mf.rma_mv, "yi", "vi", mods="~ x + lat", random="~ 1 | study/es", data=DM, subset=DM["es"] != 3)
    ref = O["mv"]["vif"]["value"]
    _same(mf.vif(f).vifs, ref["plain"], 1e-6, "vif")
    _same(_quiet(mf.vif, f, reestimate=True).vifs, ref["re"], 1e-4, "vif reestimate")


# ---------------------------------------------------------------------------------------------------------------
# 4. conv_delta / conv_wald / escalc(GEN) and missing values
# ---------------------------------------------------------------------------------------------------------------
D4, D4b, D5 = (_frame(O[k]) for k in ("d4", "d4b", "d5"))
# escalc(GEN) keeps R's NaN rule for NaN input, so R's NA is passed as None here
D6 = {k: list(v) for k, v in O["d6"].items()}
_SEI6 = [None if v is None else float(np.sqrt(v)) for v in O["d6"]["vi"]]
CONV = {
    "cd_ab": lambda: mf.conv_delta("yi", "vi", data=D4, transf=np.exp, var_names=("a", "b")),
    "cd_ifna": lambda: mf.conv_delta("yi", "vi", data=D4, transf=np.exp),
    "cd_all": lambda: mf.conv_delta("yi", "vi", data=D4, transf=np.exp, replace=True),
    "cd_comp": lambda: mf.conv_delta("yi", "vi", data=D4, transf=mf.transf_ztor, replace="complete"),
    "cd_old_ifna": lambda: mf.conv_delta("y", "v", data=D4b, transf=np.exp),
    "cd_old_all": lambda: mf.conv_delta("y", "v", data=D4b, transf=np.exp, replace=True),
    "cd_nodata": lambda: mf.conv_delta(np.array([.1, np.nan, .3]), np.array([.01, .02, np.nan]), transf=np.exp),
    "cw_log": lambda: mf.conv_wald(out="or", ci_lb="lo", ci_ub="hi", data=D5, transf=np.log),
    "cw_pval": lambda: mf.conv_wald(out="or", ci_lb="lo", ci_ub="hi", pval="pv", n="n", data=D5, transf=np.log),
    "cw_plain": lambda: mf.conv_wald(out="or", ci_lb="lo", ci_ub="hi", data=D5),
    "gen": lambda: mf.escalc("GEN", yi="yi", vi="vi", data=D6),
    "gen_sei": lambda: mf.escalc(yi="yi", sei=_SEI6, data=D6),
    "gen_sum": lambda: mf.summary_escalc(mf.escalc("GEN", yi="yi", vi="vi", data=D6)),
    "gen_sub": lambda: mf.escalc("GEN", yi="yi", vi="vi", data=D6)[[1, 2, 3]],
}


@pytest.mark.parametrize("tag", sorted(CONV))
def test_missing_values_in_conversions(tag):
    res = _quiet(CONV[tag])
    for nm, ref in O["cv"][tag]["value"].items():
        _same(np.asarray(res[nm], dtype=float), ref, 1e-7, (tag, nm))


def test_computed_nan_still_wipes_the_pair():
    # R: a NaN that the conversion produces (not a missing input) sets both yi and vi to NA in escalc()
    r = _quiet(mf.conv_delta, np.array([.5, -1.0]), np.array([.01, .02]), transf=np.log)
    assert np.isnan(r["yi"][1]) and np.isnan(r["vi"][1]) and not np.isnan(r["vi"][0])


# ---------------------------------------------------------------------------------------------------------------
# 5. to_long with a name clash
# ---------------------------------------------------------------------------------------------------------------
D7 = _frame(O["d7"])
LONG = {
    "smd": lambda: mf.to_long("SMD", m1i="m1", sd1i="sd1", n1i="n1", m2i="m2", sd2i="sd2", n2i="n2", data=D7),
    "cor": lambda: mf.to_long("COR", ri=[.2, .3, .4], ni=[10, 20, 30], data={"r": np.arange(1., 4), "n": np.arange(4., 7)}),
    "mprd": lambda: mf.to_long("MPRD", ai=[1, 2], bi=[3, 4], ci=[5, 6], di=[7, 8],
                               data={"study": np.array([1., 2]), "time": np.array([3., 4])}),
    "mprdv": lambda: mf.to_long("MPRD", ai=[1, 2], bi=[3, 4], ci=[5, 6], di=[7, 8],
                                data={"study": np.array([1., 2]), "freq": np.array([3., 4])}, vlong=True),
    "or": lambda: mf.to_long("OR", ai=[1, 2], bi=[3, 4], ci=[5, 6], di=[7, 8],
                             data={"group": np.array(["x", "y"], dtype=object), "out1": np.array([1., 2])}),
}


def _vals_of(c):
    if isinstance(c, Factor):
        return [None if v is None else str(v) for v in c.values]
    a = np.asarray(c)
    if a.dtype.kind in "OUS":
        return [str(v) for v in a]
    return a.astype(float)


@pytest.mark.parametrize("tag", sorted(LONG))
def test_to_long_name_clash(tag):
    r = _quiet(LONG[tag])
    ref = O["lng"][tag]["value"]
    assert r.names == ref["names"], (tag, r.names)
    d = r.to_dict()
    assert list(d) == ref["unique"], (tag, list(d))
    for nm, rv in ref["cols"].items():
        got = _vals_of(d[nm])
        if isinstance(got, list):
            assert got == [str(int(v)) if isinstance(v, float) and v == int(v) else str(v) for v in rv], (tag, nm, got)
        else:
            _same(got, rv, 1e-12, (tag, nm))


# ---------------------------------------------------------------------------------------------------------------
# 6. summary() of a rma_glmm fit
# ---------------------------------------------------------------------------------------------------------------
_NUM = re.compile(r"-?\d+\.\d+")


def _cmp_text(py, r_lines, what):
    p_lines = py.split("\n")
    assert [_NUM.sub("#", ln) for ln in p_lines] == [_NUM.sub("#", ln) for ln in r_lines], what
    for pl, rl in zip(p_lines, r_lines):
        a = [float(t) for t in _NUM.findall(pl)]
        b = [float(t) for t in _NUM.findall(rl)]
        # the GLMM engine differs from lme4 in the last printed digit of the fit statistics (rma_glmm known gaps):
        # one unit in the last printed place, plus a relative 2e-6, is allowed
        unit = [10.0 ** -len(t.split(".")[1]) for t in _NUM.findall(rl)]
        assert all(abs(x - y) <= 1.01 * u + 2e-6 * abs(y) for x, y, u in zip(a, b, unit)), "%s: %s / %s" % (what, pl, rl)


def test_glmm_summary_generic():
    g = _quiet(mf.rma_glmm, measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_B, model="UM.FS")
    s = str(mf.summary(g))
    assert s == str(g.summary())
    assert "logLik  deviance" in s
    _cmp_text(s, O["glmm"]["summary"], "summary")
    _cmp_text(str(mf.summary(g, digits=3)), O["glmm"]["summary3"], "summary digits=3")
    _cmp_text(str(g), O["glmm"]["print"], "print")


# ---------------------------------------------------------------------------------------------------------------
# 7. matreg with dimension names
# ---------------------------------------------------------------------------------------------------------------
_CM = np.array(O["Cm"], dtype=float)
_NM = ["y", "x1", "x2", "x3"]


def _ra(names_rows, names_cols):
    a = _CM.copy().view(RArray)
    a.dimnames = [names_rows, names_cols]
    return a


RS = {
    "pandas": lambda: pd.DataFrame(_CM, index=_NM, columns=_NM),
    "pandas_cols": lambda: pd.DataFrame(_CM, columns=_NM),
    "rarray": lambda: _ra(_NM, _NM),
    "rarray_cols": lambda: _ra(None, _NM),
    "tuple": lambda: (_CM, _NM),
}


@pytest.mark.parametrize("src", sorted(RS))
def test_matreg_names(src):
    for tag, call in (("named", lambda R: mf.matreg(y="y", x=["x1", "x3"], R=R, n=100)),
                      ("pos", lambda R: mf.matreg(1, [2, 3, 4], R=R, n=100))):
        m = call(RS[src]())
        ref = O["mr"][tag]["value"]
        assert list(m["rownames"]) == ref["names"], (src, tag, m["rownames"])
        _same(m["tab"]["beta"], ref["beta"], 1e-10, (src, tag, "beta"))
        _same(m["tab"]["se"], ref["se"], 1e-10, (src, tag, "se"))
    m = mf.matreg(y="x2", x=["y", "x1"], R=RS[src](), n=80)
    assert list(m["rownames"]) == O["mr"]["colonly"]["value"]["names"]
    _same(m["tab"]["beta"], O["mr"]["colonly"]["value"]["beta"], 1e-10, (src, "colonly"))


def test_matreg_without_names():
    m = mf.matreg(1, [2, 3], R=_CM, n=100)
    assert list(m["rownames"]) == O["mr"]["nonames"]["value"]["names"]
    _same(m["tab"]["beta"], O["mr"]["nonames"]["value"]["beta"], 1e-10, "nonames")
    with pytest.raises(ValueError) as ei:
        mf.matreg(y="y", x=[2], R=_CM, n=100)
    assert str(ei.value) == O["mr"]["nonames_y"]["error"]
