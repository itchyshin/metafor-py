# SPDX-License-Identifier: GPL-2.0-or-later
"""The attributes 'measure', 'ni' and 'slab' of the yi column, and the class escalc, along chains of calls.

All expected values come from live R 4.6 with metafor 5.3-4 (and emmeans 2.0.3), run on 2026-12-23; the R call stands
next to each check.  ``es`` is escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg, slab=author)."""
import warnings

import numpy as np
import pytest

import metafor as mf

ABCD = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg")
SLAB = ["Aronson", "Ferguson & Simes", "Rosenthal et al.1"]
NI = [262, 609, 451]


def _bcg():
    return mf.load_dataset("dat.bcg")


@pytest.fixture
def es():
    return mf.escalc("RR", data=_bcg(), slab="author", **ABCD)


@pytest.fixture
def pr():
    return mf.escalc("PR", xi="xi", ni="ni", data=mf.load_dataset("dat.pritz1997"), slab="authors")


@pytest.fixture
def ors():
    x = mf.escalc("OR", data=_bcg(), slab="author", **ABCD)
    s = mf.summary_escalc(x)
    x["or"] = np.exp(x["yi"])
    x["lb"], x["ub"] = np.exp(np.asarray(s["ci.lb"])), np.exp(np.asarray(s["ci.ub"]))
    x["n"] = np.asarray(x["tpos"] + x["tneg"] + x["cpos"] + x["cneg"], dtype=float)
    return x


def _fit3(r):
    return [str(v) for v in r.slab[:3]], r.measure, None if r.ni is None else [int(v) for v in r.ni[:3]]


def _at(x, col):
    """(measure, first ni, first slab) of a column."""
    a = x.col_attrs.get(col, {})
    return a.get("measure"), None if a.get("ni") is None else int(a["ni"][0]), \
        None if a.get("slab") is None else str(a["slab"][0])


# ---- fits: slab, measure and ni are found on the column ------------------------------------------------------------

def test_fits_find_the_attributes_on_the_column(es):
    full = (SLAB, "RR", NI)
    assert _fit3(mf.rma("yi", "vi", data=es)) == full
    assert _fit3(mf.rma(es["yi"], es["vi"])) == full                                     # rma(es$yi, es$vi)
    assert _fit3(mf.rma("yi ~ ablat", "vi", data=es)) == full                            # rma(yi ~ ablat, vi, data=es)
    assert _fit3(mf.rma("yi", "vi", data=mf.summary_escalc(es))) == full
    mv = dict(random="~ 1 | trial", data=es)
    assert _fit3(mf.rma_mv("yi", "vi", **mv)) == full
    assert _fit3(mf.rma_mv(es["yi"], es["vi"], **mv)) == full
    assert _fit3(mf.rma_mv("yi ~ ablat", "vi", **mv)) == full


def test_a_plain_vector_drops_the_attributes(es):
    es["yi"] = np.array(es["yi"].tolist())                                               # es$yi <- as.vector(es$yi)
    assert es.slab is None and es.ni is None and es.measure is None
    assert _fit3(mf.rma("yi", "vi", data=es)) == (["1", "2", "3"], "GEN", None)
    assert es.attrs["yi.names"] == ["yi"]


def test_arithmetic_keeps_the_attributes(es):
    es["yi"] = es["yi"] * 2                                                              # es$yi <- es$yi * 2
    assert _fit3(mf.rma("yi", "vi", data=es)) == (SLAB, "RR", NI)


def test_copy_is_an_independent_escalc_object(es):
    x = es.copy()
    x["yi"] = np.zeros(13)
    assert type(x) is type(es)
    assert _at(es, "yi") == ("RR", 262, "Aronson") and es["yi"][0] != 0


# ---- a second escalc() call ----------------------------------------------------------------------------------------

def test_second_escalc_keeps_the_first_column(es):
    e2 = mf.escalc("OR", data=es, var_names=("y2", "v2"), **ABCD)
    assert _at(e2, "yi") == ("RR", 262, "Aronson")
    assert _at(e2, "y2") == ("OR", 262, None)
    assert e2.attrs["yi.names"] == ["y2", "yi"] and e2.attrs["vi.names"] == ["v2", "vi"]
    assert _fit3(mf.rma("yi", "vi", data=e2)) == (SLAB, "RR", NI)
    assert _fit3(mf.rma("y2", "v2", data=e2)) == (["1", "2", "3"], "OR", NI)


def test_second_escalc_on_a_bundled_escalc_data_set():
    bg = mf.load_dataset("dat.bangertdrowns2004")
    z = mf.escalc("GEN", yi="yi", vi="vi", data=bg, var_names=("a", "b"))
    assert z.attrs["yi.names"] == ["a", "yi"]
    assert _at(z, "yi")[0] == "SMD" and _at(z, "a")[0] == "GEN"


# ---- conv_delta(), conv_wald(), conv_2x2(), conv_fivenum() ---------------------------------------------------------

@pytest.mark.parametrize("replace, slab", [("ifna", "Giannotta et al."), ("all", "Giannotta et al."), ("complete", None)])
def test_conv_delta_in_place(pr, replace, slab):
    before = np.array(pr["yi"])
    cd = mf.conv_delta("yi", "vi", data=pr, transf=mf.transf_logit, replace=replace)
    assert _at(cd, "yi") == ("GEN", 17, slab)
    assert _at(pr, "yi") == ("PR", 17, "Giannotta et al.") and np.array_equal(before, np.asarray(pr["yi"]))


def test_conv_delta_new_columns_and_summary(pr):
    cd = mf.conv_delta("yi", "vi", data=pr, transf=mf.transf_logit, var_names=("yi.t", "vi.t"))
    assert _at(cd, "yi.t") == ("GEN", 17, None) and _at(cd, "yi") == ("PR", 17, "Giannotta et al.")
    assert cd.attrs["yi.names"] == ["yi.t", "yi"]
    s = mf.summary_escalc(cd)                                                            # summary(cd)
    np.testing.assert_allclose(np.asarray(s["sei"][:3], float), [1.03077640641, 0.774596669242, 0.707106781182], rtol=1e-10)
    np.testing.assert_allclose(np.asarray(s["ci.lb"][:3], float), [0.752304089569, 0.0912563381753, -1.38590382434],
                               rtol=1e-10)
    assert "yi.t" in str(cd)
    np.testing.assert_allclose(mf.rma("yi.t", "vi.t", data=cd).beta[0], 1.13890913698, rtol=1e-6)


def test_conv_delta_of_vectors_carries_ni(pr):
    assert _at(mf.conv_delta(pr["yi"], pr["vi"], transf=mf.transf_logit), "yi") == ("GEN", 17, None)


def test_conv_delta_on_a_bundled_escalc_data_set():
    cd = mf.conv_delta("yi", "vi", data=mf.load_dataset("dat.bangertdrowns2004"), transf=mf.transf_dtou1)
    assert _at(cd, "yi") == ("GEN", 60, None)


@pytest.mark.parametrize("replace, want", [("ifna", ("OR", 262, "Aronson")), ("all", ("OR", 262, "Aronson")),
                                           ("complete", ("GEN", 262, None))])
def test_conv_wald_in_place(ors, replace, want):
    cw = mf.conv_wald(out="or", ci_lb="lb", ci_ub="ub", n="n", data=ors, transf=np.log, replace=replace)
    assert _at(cw, "yi") == want


def test_conv_wald_complete_without_transf_takes_the_attributes_of_out(ors):
    cw = mf.conv_wald(out="or", ci_lb="lb", ci_ub="ub", data=ors, replace="complete", check=False)
    assert _at(cw, "yi") == ("OR", 262, "Aronson")


def test_conv_wald_result_goes_into_summary_and_rma():
    d = {"or": [.5, .8, 1.2], "lb": [.3, .5, .7], "ub": [.83, 1.28, 2.06], "n": [100, 200, 300]}
    cw = mf.conv_wald(out="or", ci_lb="lb", ci_ub="ub", n="n", data=d, transf=np.log)
    np.testing.assert_allclose(np.round(np.asarray(mf.summary_escalc(cw)["sei"], float), 4), [0.2596, 0.2398, 0.2754])
    assert _fit3(mf.rma("yi", "vi", data=cw)) == (["1", "2", "3"], "GEN", [100, 200, 300])


def test_conv_2x2_and_conv_fivenum_keep_an_escalc_object(ors):
    ors["n1"], ors["n2"] = np.asarray(ors["tpos"] + ors["tneg"]), np.asarray(ors["tpos"] + ors["cpos"])
    a = dict(ori="or", ni="n", n1i="n1", n2i="n2", data=ors)
    c2 = mf.conv_2x2(**a)
    assert type(c2) is type(ors) and _at(c2, "yi") == ("OR", 262, "Aronson") and list(c2.keys())[-4:] == ["ai", "bi", "ci", "di"]
    assert type(mf.conv_2x2(append=False, **a)) is not type(ors)
    ors["mn"], ors["md"], ors["mx"] = np.full(13, 1.0), np.full(13, 5.0), np.full(13, 9.0)
    f5 = mf.conv_fivenum(min="mn", median="md", max="mx", n="n", data=ors)
    assert type(f5) is type(ors) and _at(f5, "yi") == ("OR", 262, "Aronson")
    np.testing.assert_allclose(f5.col_attrs["mean"]["crit"][:3], [0.188009593106237, 0.159704335305788, 0.168630477557936],
                               rtol=1e-12)


def test_conv_2x2_with_missing_values_is_silent():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        x = mf.conv_2x2(ori=[2, np.nan, 3], ni=[100, np.nan, 50], n1i=[50, 20, np.nan], n2i=[40, 20, 20])
    assert [float(x[c][0]) for c in ("ai", "bi", "ci", "di")] == [24, 26, 16, 34]
    assert all(np.isnan(np.asarray(x[c], float)[1:]).all() for c in ("ai", "bi", "ci", "di"))


# ---- reshaping -----------------------------------------------------------------------------------------------------

def test_to_long_result_with_repeated_names_goes_into_escalc():
    L = mf.to_long("MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                   data=mf.load_dataset("dat.normand1999"))
    x = mf.escalc("MN", mi="mean", sdi="sd", ni="n", data=L)
    assert list(x.keys()) == ["study", "source", "n1i", "m1i", "sd1i", "n2i", "m2i", "sd2i", "study.1", "group", "mean",
                              "sd", "n", "yi", "vi"]
    assert [int(v) for v in x["study"][:4]] == [1, 1, 2, 2]


def test_to_long_of_an_escalc_object(es):
    x = mf.to_long("RR", data=es, append=["trial", "yi", "vi"], **ABCD)
    assert _at(x, "yi") == ("RR", 262, "Aronson") and x.col_attrs["yi"]["ni"][:3].tolist() == [262, 262, 609]
    assert _fit3(mf.rma("yi", "vi", data=x)) == (["Aronson.1", "Aronson.2", "Ferguson & Simes.1"], "RR", [262, 262, 609])


def test_to_wide_escalc_contrmat():
    d = mf.load_dataset("dat.senn2013")[["study", "treatment", "ni", "mi", "sdi"]]
    w = mf.to_wide(d, study="study", grp="treatment", ref="placebo", grpvars=[3, 4, 5])
    w = mf.escalc("MD", m1i="mi.1", sd1i="sdi.1", n1i="ni.1", m2i="mi.2", sd2i="sdi.2", n2i="ni.2", data=w)
    x = mf.contrmat(w, grp1="treatment.1", grp2="treatment.2")
    assert list(x.keys())[14:] == ["acarbose", "benfluorex", "metformin", "miglitol", "pioglitazone", "rosiglitazone",
                                   "sitagliptin", "sulfonylurea", "vildagliptin", "placebo"]
    assert len(x.row_names) == 27 and _at(x, "yi") == ("MD", 591, None)
    assert [float(x[c][0]) for c in ("metformin", "sulfonylurea", "placebo")] == [1, -1, 0]


def test_dfround_and_replmiss_keep_the_attributes(es):
    assert _at(mf.dfround(es, 3), "yi") == ("RR", 262, "Aronson")
    assert mf.replmiss(es["yi"], 0).attrs["slab"][0] == "Aronson"


# ---- functions that take the vector --------------------------------------------------------------------------------

def test_regtest_funnel_and_forest_of_the_column(es):
    r = mf.regtest(es["yi"], es["vi"], predictor="ni")
    np.testing.assert_allclose(r.zval, 2.04875356586, rtol=1e-7)
    assert r.fit.measure == "RR" and [str(v) for v in r.fit.slab[:3]] == SLAB
    assert [str(v) for v in mf.funnel(es["yi"], es["vi"], draw=False)["slab"][:3]] == SLAB
    mf.forest(es["yi"], es["vi"], draw=False)


def test_refit_of_regtest_gives_the_smd_warning():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        n = mf.escalc("SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                      data=mf.load_dataset("dat.normand1999"))
        from metafor import escalc as _  # noqa: F401
        import sys
        sys.modules["metafor.escalc"]._YICHECKS.clear()        # R warns once per vector and session
        r = mf.rma("yi", "vi", data=n, subset=[1, 1, 2, 3, 4, 4])
    with pytest.warns(UserWarning, match="One or more SMD values are unusually large"):
        z = mf.regtest(r, predictor="ni")
    np.testing.assert_allclose(z.zval, 0.57065254886, rtol=1e-6)


# ---- as.data.frame() and emmeans() ---------------------------------------------------------------------------------

def test_as_data_frame_of_predict_has_valid_names(es):
    r = mf.rma("yi", "vi", mods="~ I(year-1990)", data=es)
    x = mf.as_data_frame(mf.predict(r, addx=True))
    assert list(x.names) == ["pred", "se", "ci.lb", "ci.ub", "pi.lb", "pi.ub", "X.intrcpt", "X.I.year...1990."]


def _grid(es):
    es["g"] = np.array(list("aabbabaabbaba"), dtype=object)
    return mf.emmprep(mf.rma("yi", "vi", mods="~ alloc + g + year", data=es))


@pytest.mark.parametrize("weights, one, byg", [
    ("equal", [-0.662940828531, 0.184621603512], [-0.528626107352, -0.79725554971, 0.248595337358, 0.263841456751]),
    ("proportional", [-0.769280682673, 0.173653203286], [-0.645297863124, -0.913927305481, 0.240480219691, 0.256854066986]),
    ("outer", [-0.769280682673, 0.173653203286], [-0.645297863124, -0.913927305481, 0.240480219691, 0.256854066986]),
    ("cells", [-0.769280682673, 0.173653203286], [-0.661119777809, -0.895468405015, 0.2414343165, 0.256772548401]),
    ("flat", [-0.662940828531, 0.184621603512], [-0.528626107352, -0.79725554971, 0.248595337358, 0.263841456751]),
])
def test_emmeans_weights(es, weights, one, byg):
    g = _grid(es)
    e = g.emmeans("1", weights=weights)
    np.testing.assert_allclose([e["emmean"][0], e["SE"][0]], one, rtol=1e-6)
    e = g.emmeans("g", weights=weights)
    np.testing.assert_allclose(list(e["emmean"]) + list(e["SE"]), byg, rtol=1e-6)


def test_emmeans_weights_elsewhere(es):
    g = _grid(es)
    e = g.emmeans("g", weights=[1, 2, 3])
    np.testing.assert_allclose(list(e["emmean"]) + list(e["SE"]),
                               [-0.555962537284, -0.824591979642, 0.250221759542, 0.268884046414], rtol=1e-6)
    with pytest.raises(ValueError, match="Nonconforming number of weights -- need 3"):
        g.emmeans("g", weights=[1, 2])
    with pytest.raises(ValueError, match="Invalid 'weights' option: 'zz'"):
        g.emmeans("g", weights="zz")
    np.testing.assert_allclose(g.test("g", weights="prop")["z.ratio"], [-2.68337189625, -3.55815781391], atol=6e-4)
    p = g.pairs("alloc", adjust="none", weights="prop")
    np.testing.assert_allclose(p["estimate"], [0.589277131834, 0.164018579593, -0.425258552242], rtol=1e-6)
    e = g.regrid("alloc", weights="prop").emmeans("1", weights="prop")
    np.testing.assert_allclose([e["emmean"][0], e["SE"][0]], [0.477680348761, 0.0834429294198], rtol=1e-6)
    e = g.regrid("alloc * g").emmeans("g", weights="cells")
    np.testing.assert_allclose(list(e["emmean"]) + list(e["SE"]), [0.532129584051, 0.421022491274, 0.127726036893,
                                                                   0.109335423613], rtol=1e-6)
