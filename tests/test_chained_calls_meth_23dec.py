"""Chained calls (a result of one function given to the next) against live R metafor 5.3-4.

Expected values: test_chained_calls_meth_23dec.txt, written by test_chained_calls_meth_23dec_make.R.  Each group below
returns a dict: key of the R file -> values.  Numbers are compared to 1e-6 relative, text exactly, prints word by word."""
import os
import warnings

import numpy as np
import pytest

import metafor as mf

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "test_chained_calls_meth_23dec.txt"), encoding="utf-8") as _f:
    R = {ln.split("\t")[0]: ln.rstrip("\n").split("\t")[1:] for ln in _f}
A = dict(ai="tpos", bi="tneg", ci="cpos", di="cneg")
GRP = [1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 6]
G5 = [i % 5 + 1 for i in range(13)]
DS = "~ 1 | district/school"


def L(name):
    return mf.load_dataset("dat." + name)


def bcg(**k):
    return mf.escalc("RR", data=L("bcg"), slab="author", **A, **k)


def run(f):
    """R's run() of the oracle: the value, or "ERROR: ..."; and the warning texts."""
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            v = f()
        except Exception as e:
            v = "ERROR: " + str(e)
    return v, [str(i.message) for i in w]


def flat(*vals):
    out = []
    for v in vals:
        if isinstance(v, (list, tuple, dict, np.ndarray)) or hasattr(v, "tolist"):
            v = list(v) if isinstance(v, dict) else np.asarray(v, dtype=object).ravel().tolist()
            out += [None if x is None else x for x in v]
        else:
            out.append(v)
    return out


def words(x):
    return ("\n".join(x) if isinstance(x, list) else str(x)).split()


def same(key, got):
    exp = R[key]
    if key.endswith("print") or key.endswith("summary") and key.startswith("z."):
        assert words(got) == words(exp)
        return
    got = flat(*got) if isinstance(got, tuple) else flat(got)
    assert len(got) == len(exp), (key, got, exp)
    for g, e in zip(got, exp):
        if e == "NA":
            assert g is None or g != g, (key, got, exp)
        elif isinstance(g, (bool, np.bool_)):
            assert str(bool(g)).upper() == e.upper(), (key, got, exp)
        elif isinstance(g, str):
            assert g == e, (key, got, exp)
        else:
            rel = 1e-5 if key.startswith("fm.") else 1e-6       # fm.: a flat likelihood, see the confint test
            assert float(g) == pytest.approx(float(e), rel=rel, abs=1e-12), (key, got, exp)


def attrs(v):
    return sorted(v.attrs)


# ---- attributes of yi after chained data steps
def g_slab():
    es, rma = bcg(), mf.rma
    o = {"slab.summary": rma("yi", "vi", data=mf.summary(es)).slab, "slab.rows": rma("yi", "vi", data=es[2:8, :]).slab,
         "slab.rbind": rma("yi", "vi", data=mf.rbind_escalc(es[0:3, :], es[3:6, :])).slab,
         "slab.vector": rma(es["yi"], es["vi"]).slab,
         "slab.subset": rma("yi", "vi", data=mf.summary(es), subset=[2, 3, 4, 5]).slab}
    s = mf.summary(es)
    o["slab.vector.summary"] = rma(s["yi"], s["vi"]).slab
    r = rma("yi ~ ablat", "vi", data=es)
    o.update({"slab.formula": r.slab, "measure.formula": r.measure, "ni.formula": len(r.ni)})
    r = mf.rma_mv("yi ~ ablat", "vi", data=es, random="~ 1 | trial")
    o["mv.formula"] = (r.measure, r.slab[0], len(r.ni))
    o["mv.slab.summary"] = mf.rma_mv("yi", "vi", data=mf.summary(es), random="~ 1 | trial").slab
    r = mf.rma_mv(es["yi"], es["vi"], random="~ 1 | trial", data=es)
    o["mv.vector"] = (r.measure, r.slab[:2], r.ni[:3])
    e2 = bcg()
    mf.dollar_assign_escalc(e2, "yi", np.array(e2["yi"].tolist()))
    o["slab.plain"] = [str(i) for i in rma("yi", "vi", data=e2).slab]
    o["mv.slab.plain"] = [str(i) for i in mf.rma_mv("yi", "vi", data=e2, random="~ 1 | trial").slab]
    return o


def g_two():
    e = bcg(var_names=["y1", "v1"])
    e = mf.escalc("OR", data=e, var_names=["y2", "v2"], slab=["s %d" % i for i in range(1, 14)], **A)
    f = lambda r: (r.measure, r.slab[:2], r.ni[:2])
    g = mf.escalc("GEN", yi="yi", vi="vi", data=bcg(), var_names=["ya", "va"])
    return {"two.y1": f(mf.rma("y1", "v1", data=e)), "two.y2": f(mf.rma("y2", "v2", data=e)),
            "two.mv.y1": f(mf.rma_mv("y1", "v1", data=e, random="~ 1 | trial")),
            "two.attrs": (attrs(e["y1"]), e["y1"].attrs["measure"]), "two.print": e[0:2, ["trial", "y1", "v1", "y2", "v2"]],
            "gen.attrs": (attrs(g["ya"]), g["ya"].attrs["measure"], attrs(g["yi"]), g["yi"].attrs["measure"])}


def g_conv():
    pd = pytest.importorskip("pandas")
    d = pd.DataFrame({"or": [.5, .8, 1.2], "lb": [.3, .5, .7], "ub": [.83, 1.28, 2.06], "n": [100, 200, 300]})
    k = dict(out="or", ci_lb="lb", ci_ub="ub", n="n", data=d, transf=np.log)
    cw = mf.conv_wald(**k)
    s = mf.summary(cw)
    o = {"cw.names": s.names, "cw.sei": s["sei"], "cw.zi": s["zi"], "cw.pval": s["pval"], "cw.print": cw}
    r = mf.rma("yi", "vi", data=cw[1:3, :])
    o["cw.rows"] = (r.measure, r.ni, r.beta)
    s = mf.summary(mf.conv_wald(append=False, **k))
    o.update({"cw.noappend": s.names, "cw.noappend.sei": s["sei"]})
    s = mf.summary(mf.conv_wald(out=[.1, .2], ci_lb=[0, .1], ci_ub=[.2, .3]))
    o.update({"cw.nodata": s.names, "cw.nodata.sei": s["sei"]})
    pr = mf.escalc("PR", xi="xi", ni="ni", data=L("pritz1997"), slab="authors")
    k = dict(yi="yi", vi="vi", data=pr, transf=mf.transf_logit)
    cd = mf.conv_delta(**k)
    r = mf.rma("yi", "vi", data=cd)
    o.update({"cd.attrs": (attrs(cd["yi"]), cd["yi"].attrs["measure"]), "cd.ni": cd["yi"].attrs["ni"],
              "cd.regtest": mf.regtest(r, predictor="ni").zval, "cd.slab": r.slab,
              "cd.slab.vector": mf.rma(cd["yi"], cd["vi"]).slab, "cd.input": (attrs(pr["yi"]), pr["yi"].attrs["measure"])})
    c2 = mf.conv_delta(var_names=["yi.t", "vi.t"], **k)
    s = mf.summary(c2)
    o.update({"cd2.sei": s["sei"], "cd2.zi": s["zi"], "cd2.names": s.names, "cd2.yinames": c2.attrs["yi.names"]})
    r = mf.rma("yi", "vi", data=c2)
    o["cd2.old"] = (r.slab[:2], r.measure, r.ni[:3])
    r = mf.rma("yi.t", "vi.t", data=c2)
    o["cd2.slab"] = ([str(i) for i in r.slab[:2]], r.measure)
    return o


def g_reshape():
    s = mf.to_wide(L("senn2013"), study="study", grp="treatment", ref="placebo", grpvars=["ni", "mi", "sdi"])
    w = mf.escalc("MD", m1i="mi.1", sd1i="sdi.1", n1i="ni.1", m2i="mi.2", sd2i="sdi.2", n2i="ni.2", data=s)
    c = mf.contrmat(w, grp1="treatment.1", grp2="treatment.2")
    V = mf.vcalc("vi", cluster="study", grp1="treatment.1", grp2="treatment.2", w1="ni.1", w2="ni.2", data=w)
    r = mf.rma_mv(w["yi"], V, random="~ comp | study", rho=0.5, data=w)
    g = mf.to_long("MD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=L("normand1999"))
    x = mf.escalc("MN", mi="mean", sdi="sd", ni="n", data=g)
    return {"net.mv": (r.measure, r.ni[:4]), "net.beta": r.beta, "dup.names": x.names,
            "cm.last": (c[c.names[-1]], c["metformin"])}


def g_addx():
    ko, es = L("konstantopoulos2011"), bcg()
    f = lambda r, **k: mf.as_data_frame(mf.predict(r, addx=True, **k)).names
    return {"addx.names": f(mf.rma_mv("yi", "vi", mods="~ I(year - 1990)", random=DS, data=ko)),
            "addx.uni": f(mf.rma("yi", "vi", mods="~ I(year - 1990) + factor(district)", data=ko))[6:9],
            "addx.one": f(mf.rma("yi", "vi", data=es)), "addx.year": f(mf.rma("yi", "vi", mods="~ 0 + year", data=es)),
            "addx.one.mv": f(mf.rma_mv("yi", "vi", random="~ 1 | trial", data=es)),
            "addx.ls": f(mf.rma("yi", "vi", scale="~ 1", data=es), addz=True)}


# ---- emmeans weights
def g_emm():
    es = bcg()
    es["half"] = ["a" if t <= 5 else "b" for t in es["trial"]]
    es["cc"] = list("abbaabbaaaabb")
    g1, g2, g3, ga = (mf.emmprep(mf.rma("yi", "vi", mods=m, data=es))
                      for m in ("~ alloc", "~ alloc + half", "~ alloc + half + cc", "~ alloc + ablat"))
    f = lambda t: tuple(t[c] for c in t if c in ("emmean", "response", "SE") or "CL" in c)
    o = {}
    for w in ("equal", "proportional", "outer", "cells", "flat"):
        for k, g, s in (("1", g1, "1"), ("2", g2, "1"), ("2h", g2, "half"), ("3h", g3, "half"), ("3c", g3, "cc"),
                        ("3hc", g3, "half*cc")):
            o["emm.%s.%s" % (k, w)] = f(g.emmeans(s, weights=w))
    x = g1.emmeans("1", weights=[1, 2, 3])
    es2 = lambda t: (t["estimate"], t["SE"])
    t = g2.test("half", weights="outer")
    o.update({"emm.a": f(ga.emmeans("1", weights="proportional")), "emm.vec": (x["emmean"], x["SE"]),
              "emm.resp": f(g1.emmeans("1", weights="proportional", type="response")),
              "emm.bad": run(lambda: g1.emmeans("1", weights="foo"))[0], "emm.print": g2.emmeans("half", weights="proportional"),
              "emm.pairs": es2(g2.pairs("half", weights="proportional")),
              "emm.contrast": es2(g3.contrast("cc", "eff", weights="cells")), "emm.test": (t["emmean"], t["SE"])})
    return o


# ---- trimfill() results
def g_trimfill():
    es = bcg()
    yi, vi = (np.array(es[c].tolist()) for c in ("yi", "vi"))
    D = dict(draw=False)
    tf = mf.trimfill(mf.rma("yi", "vi", data=es, subset=[-4, -9]))
    f = mf.funnel(tf, **D)
    o = {"tf.k0": tf.k0, "tf.x": f["x"], "tf.y": f["y"], "tf.fslab": f["slab"], "tf.fill": f["fill"]}
    ts = mf.trimfill(mf.rma(yi, vi, subset=[-4, -9]))
    l1, lc = mf.leave1out(ts), mf.leave1out(ts, cluster=list(range(1, 8)) * 2)
    nas = lambda v: int(np.isnan(np.asarray(v, dtype=float)).sum())
    o.update({"ts.fslab": mf.funnel(ts, **D)["slab"], "ts.cumul": run(lambda: mf.cumul(ts))[0],
              "ts.l1o": (len(l1.estimate), nas(l1.estimate), len(l1.slab)), "ts.weights": list(mf.weights(ts).values()),
              "ts.rstud": mf.rstudent(ts).z, "ts.qq": mf.qqnorm(ts, **D)["x"],
              "ts.funnel.slab": run(lambda: mf.funnel(ts, slab=list(range(1, 15)), **D))[0],
              "ts.robust": run(lambda: mf.robust(ts, cluster=list(range(1, 15))))[0],
              "ts.l1o.cluster": (len(lc.estimate), nas(lc.estimate))})
    yn = yi.copy()
    yn[2] = np.nan
    tn = mf.trimfill(mf.rma(yn, vi))
    f = mf.funnel(tn, **D)
    o.update({"tn.fill": f["fill"], "tn.n": len(f["x"]), "tn.x": f["x"], "tn.slab": [str(i).replace("Study ", "") for i in f["slab"]]})
    ta = mf.trimfill(mf.rma("yi", "vi", data=es))
    u, v, w, x = (mf.update(ta, method="ML"), mf.update(ta, test="knha"), mf.update(tn, method="DL"), mf.update(ta))
    o.update({"up.ml": (u.k, u.tau2, u.beta, u.se), "up.slab": [str(i) for i in u.slab], "up.knha": (v.k, v.tau2, v.se),
              "up.k00": (w.k, w.tau2), "up.same": (x.k, x.tau2)})
    return o


# ---- funnel()
def g_funnel():
    D = dict(draw=False)
    ko, es = L("konstantopoulos2011"), bcg()
    k = ko.iloc[:24].copy()
    k["yearNA"] = [np.nan if i == 9 else y for i, y in enumerate(k["year"])]
    kw = dict(mods="~ yearNA", random=DS, data=k)
    m = mf.rma_mv("yi", "vi", **kw)
    f, s = mf.funnel(m, **D), mf.funnel(mf.rma_mv("yi", "vi", subset=[-1], **kw), **D)
    t = lambda v: [str(i).replace("Study ", "") for i in v]
    o = {"fm.x.na.omit": f["x"], "fm.y.na.omit": f["y"], "fm.slab.na.omit": t(f["slab"]), "fm.sub.x": s["x"], "fm.sub.slab": t(s["slab"]),
         "fm.userslab": mf.funnel(m, slab=["L%d" % i for i in range(1, 25)], **D)["slab"]}
    u, mk = mf.rma("yi", "vi", data=es), mf.rma_mv("yi", "vi", random=DS, data=ko)
    r = mf.robust(u, cluster=GRP)
    f, c, g = mf.funnel(r, **D), mf.funnel(mf.robust(u, cluster=GRP, clubSandwich=True), **D), mf.funnel(mf.robust(mk, cluster="district"), **D)
    o.update({"fr.x": f["x"], "fr.y": f["y"], "fr.slab": f["slab"], "frc.x": c["x"], "frm.x": g["x"], "frm.y": g["y"],
              "fr.wi": mf.funnel(r, addtau2=True, yaxis="wi", **D)["y"],
              "fr.mods": run(lambda: mf.funnel(mf.robust(mf.rma("yi", "vi", mods="~ ablat", data=es), cluster=GRP), **D))[0],
              "frm.mods": run(lambda: mf.funnel(mf.robust(mf.rma_mv("yi", "vi", mods="~ year", random=DS, data=ko), cluster="district"), **D))[0],
              "va.funnel": mf.funnel(es["yi"], es["vi"], **D)["slab"], "va.funnel.ni": mf.funnel(es["yi"], es["vi"], yaxis="ni", **D)["y"],
              "va.regtest": mf.regtest(es["yi"], es["vi"], predictor="ni").zval})
    return o


def g_k1():
    r = mf.rma("yi", "vi", data=bcg(), subset=[6])
    x, w = run(lambda: mf.rstandard(r))
    return {"rs.k1": (x.resid, x.se, x.z), "rs.warn": len(w), "rt.k1": run(lambda: mf.rstudent(r))[0]}


# ---- clubSandwich
def fit(r):
    df = [np.nan] if np.all(np.isnan(r.QMdf)) else r.QMdf      # R stores one NA
    return r.beta, r.se, r.ddf, r.QM, df, r.QMp


def g_cs():
    ko, es = L("konstantopoulos2011"), bcg()
    ko["big"] = [1 if z < 100 else z for z in ko["district"]]
    C = dict(clubSandwich=True)
    mk = mf.rma_mv("yi", "vi", random=DS, data=ko)
    my = mf.rma_mv("yi", "vi", mods="~ year", random=DS, data=ko, test="t")
    two = lambda m, cl, **k: mf.robust(mf.robust(m, cluster=cl, **k), cluster=cl, **C)
    y = two(my, "district")
    a, p = mf.anova(y, X=[0, 1]), mf.predict(y, newmods=1990)
    ml = mf.rma_mv("yi", "vi", mods="~ deltype + year", random="~ 1 | study/esid", data=L("assink2016"), method="ML")
    mw = mf.rma_mv("yi", "vi", W=1 / np.asarray(ko["vi"], dtype=float), random=DS, data=ko)
    return {"cs.fresh": fit(mf.robust(mk, cluster="district", **C)), "cs.after": fit(two(mk, "district")),
            "cs.aftercs": fit(two(mk, "district", **C)), "cs.y": fit(y), "cs.ycs": fit(two(my, "district", **C)),
            "cs.ml": fit(two(ml, "study")), "cs.W": fit(two(mw, "district")), "cs.big": fit(two(mk, "big")),
            "cs.uni": fit(two(mf.rma("yi", "vi", data=es), GRP)), "cs.anova": (a.Xb, a.se, a.zval, a.pval),
            "cs.predict": (p.pred, p.se, p.ci_lb, p.ci_ub)}


def g_cs_inf():
    ko, es = L("konstantopoulos2011"), bcg()
    u, rw = mf.rma("yi", "vi", data=es), mf.rma("yi", "vi", mods="~ weeks", data=L("raudenbush1985"))
    C = dict(clubSandwich=True)
    r = mf.robust(u, cluster=G5, **C)
    a, w = run(lambda: mf.anova(r, X=1, rhs=-0.5))
    o = {"c02": (a.Xb, a.zval, a.pval, a.QM), "c02.warn": w,
         "c03": run(lambda: mf.selmodel(mf.robust(u, cluster=G5), type="beta"))[0],
         "c04": run(lambda: mf.predict(mf.robust(u, cluster=G5, coef_test="saddlepoint", **C)))[0]}
    x, o["c05.warn"] = run(lambda: mf.robust(rw, cluster="tester", vcov="CR1p", **C))
    o["c05"] = fit(x)
    Z = dict(coef_test="z", wald_test="chi-sq", **C)
    z = mf.robust(u, cluster=G5, **Z)
    a, b = mf.anova(z), mf.anova(z, X=1)
    o.update({"z.fit": fit(z), "z.print": z, "z.summary": mf.summary(z), "z.anova": (a.QM, a.QMdf, a.QMp), "z.anova.print": a,
              "z.X": (b.Xb, b.se, b.zval, b.pval, b.QM, b.QMdf, b.QMp), "z.X.print": b})
    z = mf.robust(mf.rma_mv("yi", "vi", random=DS, data=ko), cluster="district", **Z)
    a = mf.anova(z)
    o.update({"zm.print": z, "zm.anova": (a.QM, a.QMdf, a.QMp), "zm.anova.print": a})
    z = mf.robust(mf.rma_mv("yi", "vi", mods="~ year", random=DS, data=ko, test="t"), cluster="district", wald_test="EDT", **C)
    o.update({"edt.fit": fit(z), "edt.print": z})
    x, o["c20.warn"] = run(lambda: mf.robust(rw, cluster="tester", coef_test="naive-tp", wald_test="Naive-Fp", **C))
    o.update({"c20": fit(x), "c20.anova.warn": run(lambda: mf.anova(x))[1], "c20.predict.warn": run(lambda: mf.predict(x))[1]})
    return o


# ---- selmodel() labels, texts of the refusals
def g_sel():
    es, b = bcg(), L("bangertdrowns2004")
    t = lambda v: [str(i).replace("Study ", "") for i in v]
    s = mf.selmodel(mf.rma("yi", "vi", mods="~ feedback", data=b), type="beta")
    o = {"sl.resid": t(mf.residuals(s).names), "sl.k": (s.k, s.k_f, s.k_all), "sl.slab": t(s.slab)}
    es["abNA"] = [np.nan if i == 2 else x for i, x in enumerate(es["ablat"])]
    s = mf.selmodel(mf.rma("yi", "vi", mods="~ abNA", data=es), type="halfnorm")
    o.update({"sl.named": t(mf.residuals(s).names), "sl.named.k": s.k_f})
    return o


def g_words():
    es = bcg()
    u, mk = mf.rma("yi", "vi", data=es), mf.rma_mv("yi", "vi", random=DS, data=L("konstantopoulos2011"))
    ob = {"ls": mf.rma("yi", "vi", scale="~ ablat", data=es), "rob": mf.robust(u, cluster=GRP), "sel": mf.selmodel(u, type="beta"),
          "robmv": mf.robust(mk, cluster="district")}
    o = {}
    for key, exp in R.items():
        p = key.split(".")
        if p[0] != "w" or p[-1] in ("dffits", "resid", "resid2"):
            continue
        x = ob[p[1]]
        if p[2] == "resid":
            f = lambda: mf.residuals(x, type=p[3])
        else:
            f = lambda: getattr(mf, "_".join(p[2:]))(x)
        v = run(f)[0]
        o[key] = v if isinstance(v, str) and v.startswith("ERROR") else "returns"
    return o


GROUPS = [g_slab, g_two, g_conv, g_reshape, g_addx, g_emm, g_trimfill, g_funnel, g_k1, g_cs, g_cs_inf, g_sel, g_words]


@pytest.mark.parametrize("group", GROUPS, ids=lambda g: g.__name__[2:])
def test_chained_call_equals_r(group):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        got = group()
    bad = []
    for key, v in got.items():
        try:
            same(key, v)
        except (AssertionError, TypeError, ValueError) as e:
            bad.append("%s: %s" % (key, str(e)[:300]))
    assert not bad, "\n".join(bad)


@pytest.mark.parametrize("rlinalg", [None, True, False])
def test_confint_mv_flat_likelihood(rlinalg):
    """The likelihood is flat in sigma^2: at one point R's nlminb() stops with code 1 on arm64 macOS (upper bound NA there)
    and not on x86-64 Linux.  Without R's arithmetic both bounds are found."""
    from metafor import _mv_optim
    k = L("konstantopoulos2011").iloc[:24].copy()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with _mv_optim.r_order_linalg(_mv_optim._R_LINALG if rlinalg is None else rlinalg):
            ci = np.asarray(mf.confint(mf.rma_mv("yi", "vi", mods="~ year", random=DS, data=k), sigma2=1)["random"][0], dtype=float)
    assert ci[:2] == pytest.approx([0.061641, 0.01247506], rel=1e-4)
    assert np.isnan(ci[2]) or ci[2] == pytest.approx(0.42482422, rel=1e-4)
    if rlinalg is False:
        assert not np.isnan(ci[2])
