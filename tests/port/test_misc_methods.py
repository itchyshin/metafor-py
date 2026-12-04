# SPDX-License-Identifier: GPL-2.0-or-later
"""weights() of rma.mh / rma.peto fits (all measures, a missing study, every na.action), coef() of summary() and
permutest() results, [ on influence() results, and influence(progbar=) against oracle_misc/misc_methods.json
(R metafor 5.3-4, make_misc_methods.R; simulated data only).  Values at rtol 1e-10 (atol 1e-12); the exact
permutation tests are deterministic, so their p-values are held to the same tolerance.
Run: python tests/port/test_misc_methods.py   (also collected by pytest)."""
import io
import json
import os
import contextlib

import numpy as np

import sys

import metafor as mf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(os.path.join(HERE, "oracle_misc", "misc_methods.json")))
RT, AT = 1e-10, 1e-12
T = {k: (np.array([np.nan if a is None else a for a in v]) if k != "slab" else v) for k, v in O["tab"].items()}
DD = {k: np.array(v, dtype=float) for k, v in O["data"].items()}


def num(v):
    return np.array([np.nan if a is None else a for a in (v if isinstance(v, list) else [v])], dtype=float)


def close(g, e):
    g, e = np.asarray(g, dtype=float).ravel(), num(e)
    return g.shape == e.shape and bool(np.allclose(g, e, rtol=RT, atol=AT, equal_nan=True))


def _fits():
    kw = dict(ai=T["ai"], bi=T["bi"], ci=T["ci"], di=T["di"], slab=T["slab"])
    ir = dict(x1i=T["x1"], x2i=T["x2"], t1i=T["t1"], t2i=T["t2"], slab=T["slab"])
    return {"mh_OR": mf.rma_mh(measure="OR", **kw), "mh_RR": mf.rma_mh(measure="RR", **kw),
            "mh_RD": mf.rma_mh(measure="RD", **kw), "mh_IRR": mf.rma_mh(measure="IRR", **ir),
            "mh_IRD": mf.rma_mh(measure="IRD", **ir), "peto": mf.rma_peto(**kw)}


def test_weights_mh_peto():
    for nm, f in _fits().items():
        e = O["weights"][nm]
        assert close(mf.weights(f), e["omit"]["v"]), (nm, "omit")
        m = mf.weights(f, type="matrix")
        assert m.shape == tuple(e["matrix"]["dim"]) and close(m, e["matrix"]["v"]), (nm, "matrix")
        assert close(mf.weights(f, na_action="na.exclude"), e["exclude"]["v"]), (nm, "exclude")
        assert close(mf.weights(f, na_action="na.pass"), e["exclude"]["v"]), (nm, "pass")
        me = mf.weights(f, type="matrix", na_action="na.exclude")
        assert me.shape == tuple(e["exclude_matrix"]["dim"]) and close(me, e["exclude_matrix"]["v"]), (nm, "xmat")
        if isinstance(e["fail"], dict):   # IRR / IRD fits have no missing study: na.fail returns the weights
            assert close(mf.weights(f, na_action="na.fail"), e["fail"]["v"]), (nm, "fail")
            continue
        try:
            mf.weights(f, na_action="na.fail")
            raise AssertionError("na.fail did not raise")
        except ValueError as err:
            assert str(err) == e["fail"], (nm, str(err))


def _table(df_like, e):
    """Compare a coef() table (RDataFrame) with R's data frame: row names and every column."""
    rn = e["rn"] if isinstance(e["rn"], list) else [e["rn"]]
    assert list(df_like.row_names) == rn, (list(df_like.row_names), rn)
    assert list(df_like.names) == list(e["cols"].keys()), (df_like.names, list(e["cols"]))
    for c, v in e["cols"].items():
        assert close(df_like[c], v), c


def _summary_fits():
    yi, vi, xm = DD["yi"], DD["vi"], DD["xm"]
    d = {"yi": yi, "vi": vi, "xm": xm}
    return {"dl_z": mf.rma_uni("yi", "vi", data=d, method="DL"),
            "reml_knha": mf.rma_uni("yi", "vi", data=d, method="REML", test="knha"),
            "mods_z": mf.rma_uni("yi", "vi", mods="~xm", data=d, method="ML"),
            "mods_t": mf.rma_uni("yi", "vi", mods="~xm", data=d, method="REML", test="t"),
            "fe": mf.rma_uni("yi", "vi", data=d, method="FE")}


def test_coef_summary():
    for nm, f in _summary_fits().items():
        e = O["coef_summary"][nm]
        s = mf.summary(f)
        _table(mf.coef(s), e["coef"])
        _table(mf.coef(s, type="beta"), e["type_beta"])


def test_coef_permutest():
    d = {k: v[:7] for k, v in DD.items()}
    fits = {"mods_exact": mf.rma_uni("yi", "vi", mods="~xm", data=d, method="REML"),
            "int_exact": mf.rma_uni("yi", "vi", data=d, method="DL"),
            "knha_exact": mf.rma_uni("yi", "vi", mods="~xm", data=d, method="REML", test="knha")}
    for nm, f in fits.items():
        pr = mf.permutest(f, exact=True)
        _table(mf.coef(pr), O["coef_permutest"][nm]["coef"])


def test_deltamethod_public_generics():
    """coef() and vcov() accept deltamethod objects (R: coef.deltamethod, vcov.deltamethod), values from the
    existing deltamethod oracle (oracle_tr/deltamethod_and_se_generics.json)."""
    import warnings
    import test_tr_deltamethod_and_se_generics as TD
    ids = ("v_lin2_o1", "v_vec3_o1", "v_named_coef", "m_uni_mods_o1", "m_mh")
    cases = {c["id"]: c for c in TD.IN["cases"]} if "cases" in TD.IN else {c["id"]: c for c in TD.IN["deltamethod"]}
    for cid in ids:
        exp = TD.OUT["deltamethod"][cid]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res, _ = TD.run_case(cases[cid])
        cf = mf.coef(res)
        assert list(cf.keys()) == list(np.atleast_1d(exp["coef_names"])), cid
        assert TD._close(list(cf.values()), exp["coef"]), cid
        assert TD._close(mf.vcov(res), exp["vcov"]), cid
        assert list(cf.keys()) == list(mf.coef(res).keys())


def test_anova_ls_refit():
    """anova(full, reduced, refit=TRUE) for location-scale models (REML fits with different fixed effects),
    oracle_misc/anova_ls_refit.json (make_anova_ls_refit.R).  The ML fits agree with R to about 1e-15; held to 1e-8."""
    import warnings
    L = json.load(open(os.path.join(HERE, "oracle_misc", "anova_ls_refit.json")))
    d = {k: np.array(v, dtype=float) for k, v in L["data"].items()}
    f = mf.rma("yi", "vi", mods="~x", scale="~z", data=d, method="REML")
    r = mf.rma("yi", "vi", mods="~1", scale="~z", data=d, method="REML")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        a = mf.anova(f, r, refit=True)
    e = L["refit"]
    assert a.method == e["method"] and a.parms_f == e["parms_f"] and a.parms_r == e["parms_r"]
    assert np.isclose(a.LRT, e["LRT"], rtol=1e-8) and np.isclose(a.pval, e["pval"], rtol=1e-8)
    assert np.allclose(list(a.fit_stats_f.values()), e["fit_f"], rtol=1e-8)
    assert np.allclose(list(a.fit_stats_r.values()), e["fit_r"], rtol=1e-8)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        a0 = mf.anova(f, r)
    assert np.isclose(a0.LRT, L["norefit"]["LRT"], rtol=1e-8)
    assert [str(z.message) for z in w] == [L["norefit"]["warn"]]


def test_anova_print_text():
    """print() of anova() results of every Wald type for location-scale and plain fits, compared as text with R
    (oracle_misc/anova_print.json, make_anova_print.R); the blank lines R writes around the output are ignored."""
    import warnings
    A = json.load(open(os.path.join(HERE, "oracle_misc", "anova_print.json")))
    d = {k: np.array(v, dtype=float) for k, v in A["data"].items()}
    kw = dict(data=d, method="REML")
    fz = mf.rma("yi", "vi", mods="~x", scale="~z", **kw)
    ft = mf.rma("yi", "vi", mods="~x", scale="~z", test="t", **kw)
    fu = mf.rma("yi", "vi", mods="~x", **kw)
    fk = mf.rma("yi", "vi", mods="~x", test="knha", **kw)
    X2, Z2 = [[1, 0], [1, 1]], [[1, 0], [1, 1]]
    calls = {"ls_btt_z": lambda: mf.anova(fz, btt=2), "ls_btt_t": lambda: mf.anova(ft, btt=2),
             "ls_att_z": lambda: mf.anova(fz, att=2), "ls_att_t": lambda: mf.anova(ft, att=2),
             "ls_Xb_z": lambda: mf.anova(fz, X=[1, .5]), "ls_Xb2_t": lambda: mf.anova(ft, X=X2),
             "ls_Za_z": lambda: mf.anova(fz, Z=[1, .5]), "ls_Za2_z": lambda: mf.anova(fz, Z=Z2),
             "ls_Za_t": lambda: mf.anova(ft, Z=[1, .5]), "ls_Za2_t": lambda: mf.anova(ft, Z=Z2),
             "ls_Za_rhs": lambda: mf.anova(fz, Z=[[1, 0], [0, 1]], rhs=[-2, 0]),
             "uni_btt_z": lambda: mf.anova(fu, btt=2), "uni_btt_k": lambda: mf.anova(fk, btt=2),
             "uni_Xb_k": lambda: mf.anova(fk, X=X2)}
    assert set(calls) == set(A["cases"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for cid, fn in calls.items():
            assert fn().format().strip("\n") == A["cases"][cid].strip("\n"), cid


def test_subset_influence_object():
    f = mf.rma_uni(DD["yi"], DD["vi"])
    inf = mf.influence(f)
    assert list(inf[0:2]) == ["inf", "dfbs"]
    assert list(inf[[0, 2]]) == ["inf", "ids"]
    mask = np.array([True, False] * 5 + [True])
    assert list(inf[mask]) == ["inf", "ids", "is_infl", "QE", "p", "digits"]


def test_influence_progbar_and_time():
    f = mf.rma_uni(DD["yi"], DD["vi"])
    ref = mf.influence(f)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        got = mf.influence(f, progbar=True, time=True)
    txt = buf.getvalue()
    assert "100%" in txt and "Processing time:" in txt
    assert np.array_equal(np.asarray(got.inf.cook_d), np.asarray(ref.inf.cook_d))
    with contextlib.redirect_stdout(io.StringIO()):
        cd = mf.cooks_distance(f, progbar=True)
    assert np.array_equal(np.asarray(cd), np.asarray(ref.inf.cook_d))


if __name__ == "__main__":
    n = 0
    for f in [test_weights_mh_peto, test_coef_summary, test_coef_permutest, test_deltamethod_public_generics, test_anova_ls_refit, test_anova_print_text, test_subset_influence_object,
              test_influence_progbar_and_time]:
        f()
        n += 1
        print("ok", f.__name__)
    print("%d tests passed" % n)
