# SPDX-License-Identifier: GPL-2.0-or-later
"""Plot features checked against real R (metafor 5.3-4) traces in oracle_plots_pygap3/plots_pygap3.json.gz
(generator: oracle_plots_pygap3/make_plots_pygap3.R):

* ``fonts`` in forest() (rma, default, cumul) and addpoly(): the font family and face of every text call, as
  R's par(family=, font=) has them at the time of the call;
* the automatic ``cex`` of forest plots with many rows, which R derives from strheight() of the font in use
  (compared through the ``cex`` of the text calls and the sizes that follow from it);
* arguments passed through ``...`` in baujat(), labbe(), regplot(), qqnorm(), plot(gosh) and plot(profile);
* R's class checks (robust, rma.mv, rma.glmm, selmodel, trimfill objects) with R's error messages;
* gosh() results, serial and with parallel processing.

Every case is one test: the sequence of graphics calls, the compared arguments (plot_compare.KEYS, the labels,
``cex`` and the arguments named in EXTRA) and the font of the text calls are compared with R at rtol 1e-9
(atol 1e-10: several polygons cross zero, where only the absolute gap is meaningful); vectors longer than 400
elements through the summary stored in the oracle.  Cases where R stops must raise the same message.
Runs under pytest or as a script.
"""
import gzip
import json
import math
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plot_compare  # noqa: E402

import metafor as mf  # noqa: E402
from metafor.addpoly_plot import addpoly_default, addpoly_predict_rma, addpoly_rma  # noqa: E402
from metafor.forest_plot import forest_cumul, forest_default, forest_rma  # noqa: E402
from metafor import uni_methods  # noqa: E402

with gzip.open(os.path.join(HERE, "oracle_plots_pygap3", "plots_pygap3.json.gz"), "rt") as fh:
    _O = json.load(fh)
CASES, GOSH, STRHEIGHT = _O["cases"], _O["gosh"], _O["strheight"]

b = mf.load_dataset("dat.bcg")
slab = ["%s %s" % (a, y) for a, y in zip(b["author"], b["year"])]
T = dict(ai=np.asarray(b["tpos"], float), bi=np.asarray(b["tneg"], float), ci=np.asarray(b["cpos"], float),
         di=np.asarray(b["cneg"], float))
ablat, alloc, trial = np.asarray(b["ablat"], float), np.asarray(b["alloc"]), np.asarray(b["trial"])
big = mf.load_dataset("dat.bangertdrowns2004")
byi, bvi = np.asarray(big["yi"], float), np.asarray(big["vi"], float)
ilab = np.c_[b["tpos"], b["tneg"]]

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    dat = mf.escalc(measure="RR", **T)
    yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)
    DAT = dict(ablat=ablat, trial=trial)
    res = mf.rma(yi, vi, method="DL", slab=slab, measure="RR")
    resM = mf.rma(yi, vi, mods="~ ablat", data=DAT, method="DL", slab=slab, measure="RR")
    resC = mf.rma(measure="RR", **T, method="DL")
    resB = mf.rma(byi, bvi, method="DL", measure="SMD")
    mh = mf.rma_mh(measure="OR", **T)
    peto = mf.rma_peto(**T)
    glmm = mf.rma_glmm(measure="OR", **T, model="UM.FS")
    mv = mf.rma_mv(yi, vi, random="~ 1 | trial", data=DAT, sigma2=0.3)
    mvM = mf.rma_mv(yi, vi, mods="~ ablat", random="~ 1 | trial", data=DAT, sigma2=0.1)
    rob = mf.robust(res, cluster=trial)
    robM = mf.robust(resM, cluster=alloc)
    robMv = mf.robust(mvM, cluster=alloc)
    sel = mf.selmodel(mf.rma(yi, vi, method="ML", measure="RR"), type="beta")
    tf = mf.trimfill(res)
    resRE = mf.rma(yi, vi, measure="RR")


def F(r, **kw):
    return forest_rma(r, draw=False, **kw)


def after_forest(fkw, add):
    """A forest plot followed by addpoly calls on the same plot (R: the open device)."""
    f = F(res, **fkw)
    out = None
    for a in add:
        out = a(f["trace"])
    return out


def _arm64_prob(p, k):
    """R's dbinom(p:k, k, 0.5) on arm64, the machine type of the R oracle, when dbinom() of this machine differs
    from it (R on x86-64 then draws other subsets, see test_random_subsets_of_this_machine_type); else None."""
    from metafor.r_sample import dbinom
    with gzip.open(os.path.join(HERE, "oracle_plots_pygap3", "platform_draws_arm64.json.gz"), "rt") as fh:
        tab = next(t for t in json.load(fh)["dbinom"] if t["k"] == k and t["p"] == 0.5)
    rd = [float.fromhex(h) for h in tab["d"][p:]]
    return None if [dbinom(x, k, 0.5) for x in range(p, k + 1)] == rd else rd


def _gosh300():
    return mf.gosh(res, subsets=300, progbar=False, seed=1, _prob=_arm64_prob(1, 13))


RUN = {
    # ---- fonts
    "f.fonts.mono": lambda: F(res, fonts="mono"),
    "f.fonts.two": lambda: F(res, fonts=["serif", "mono"], ilab=ilab, ilab_xpos=[-6, -5]),
    "f.fonts.three": lambda: F(res, fonts=["serif", "mono", "sans"], ilab=ilab, ilab_xpos=[-6, -5],
                               ilab_lab=["a", "b"]),
    "f.fonts.named": lambda: F(res, fonts=dict(sans=2, mono=1, serif=3), ilab=ilab, ilab_xpos=[-6, -5],
                               ilab_lab=["a", "b"]),
    "f.fonts.noanno": lambda: F(res, fonts=dict(serif=4), annotate=False, addfit=False),
    "f.fonts.pred": lambda: F(res, fonts=["mono", "serif"], addpred=True, predstyle="bar", showweights=True),
    "f.fonts.xlab3": lambda: F(res, fonts=dict(serif=2), xlab=["left", "mid", "right"]),
    "f.xlab3": lambda: F(res, xlab=["left", "mid", "right"]),
    "f.xlab3.font": lambda: F(res, xlab=["left", "mid", "right"], xlabfont=[3, 2]),
    "fd.fonts": lambda: forest_default(yi, vi, slab=slab, fonts=[("mono", 2), ("serif", 1)], ilab=ilab,
                                       ilab_xpos=[-6, -5], ilab_lab=["a", "b"], measure="RR", draw=False),
    "fc.fonts": lambda: forest_cumul(mf.cumul(res), fonts=["serif", "mono"], draw=False),
    "f.fonts.addpoly": lambda: after_forest(dict(fonts=["mono", "serif"], ylim=[-3, 16]),
                                            [lambda tr: addpoly_rma(rob, row=-2, trace=tr, draw=False)]),
    "f.fonts.addpoly2": lambda: after_forest(
        dict(fonts=["mono", "serif"], ylim=[-3, 16]),
        [lambda tr: addpoly_default([0.1, 0.2], sei=[0.1, 0.2], rows=[-1.5, -2.5], fonts="sans", trace=tr,
                                    draw=False)]),
    "f.fonts.addpred": lambda: after_forest(
        dict(fonts=dict(serif=3, mono=1), ylim=[-3, 16]),
        [lambda tr: addpoly_predict_rma(uni_methods.predict(res), rows=-2, addpred=True, predstyle="bar", trace=tr,
                                        draw=False)]),
    "a.fonts.named": lambda: after_forest(
        dict(ylim=[-3, 16]),
        [lambda tr: addpoly_default([0.1, 0.2], sei=[0.1, 0.2], rows=[-1.5, -2.5], fonts=dict(serif=3, mono=2),
                                    trace=tr, draw=False)]),
    "a.fonts.keep": lambda: after_forest(
        dict(ylim=[-4, 16]),
        [lambda tr: addpoly_default(0.1, sei=0.1, rows=-1.5, fonts="mono", trace=tr, draw=False),
         lambda tr: addpoly_default(0.2, sei=0.1, rows=-2.5, trace=tr, draw=False)]),
    # ---- automatic cex with many rows
    "f.big": lambda: F(resB),
    "f.big.serif": lambda: F(resB, fonts="serif"),
    "f.big.serifbold": lambda: F(resB, fonts=dict(serif=2)),
    "f.big.serifital": lambda: F(resB, fonts=dict(serif=3, mono=1)),
    "f.big.mono": lambda: F(resB, fonts="mono", cex_lab=1),
    "f.big.palatino": lambda: F(resB, fonts=dict(Palatino=2)),
    "fd.big": lambda: forest_default(byi, bvi, measure="SMD", draw=False),
    "fd.big.mono": lambda: forest_default(byi, bvi, fonts="mono", measure="SMD", draw=False),
    "fc.big": lambda: forest_cumul(mf.cumul(resB), draw=False),
    "fc.big.serif": lambda: forest_cumul(mf.cumul(resB), fonts=dict(serif=4), draw=False),
    # ---- arguments passed through '...'
    "baujat.dots": lambda: mf.baujat(res, main="Hello", symbol="slab", grid="gray", cex=0.7, col="red",
                                     xlim=[0, 80], ylim=[0, 3], draw=False),
    "baujat.sym": lambda: mf.baujat(resM, symbol=19, bg="blue", las=1, cex_main=2, draw=False),
    "labbe.dots": lambda: mf.labbe(mh, main="T", flip=True, grid=True, legend=True, transf=np.exp, las=1, psize=2,
                                   col="red", bg="blue", lty=["dashed", "dotted"], draw=False),
    "labbe.dots.ci": lambda: mf.labbe(resC, ci=True, pi=True, grid=True, lwd=2, main="ci", draw=False),
    "regplot.dots": lambda: mf.regplot(
        resM, main="T", las=1, pi=True, label="piout", legend=True, grid=True, refline=0,
        shade=["gray80", "gray90"], lcol=["red", "blue", "green", "black"], lwd=[2, 1, 1, 2],
        lty=["solid", "dashed", "dotted", "solid"], offset=[1, 2], labsize=0.6, at=[-2, -1, 0], atransf=np.exp,
        plim=[0.5, 2, 0.2], psize="seinv", draw=False),
    "regplot.boxlty": lambda: mf.regplot(resM, legend=True, box_lty="dashed", cex_axis=0.8, draw=False),
    "qqnorm.dots": lambda: mf.qqnorm(res, main="T", xlab="X", las=1, label="all", offset=0.5, pos=2,
                                     envelope=False, grid=True, col="red", bg="blue", pch=22, draw=False),
    "qqnorm.mh.dots": lambda: mf.qqnorm(mh, main="T", label=3, grid=True, draw=False),
    "qqnorm.peto.dots": lambda: mf.qqnorm(peto, main="P", label="all", pos=24, cex=0.8, draw=False),
    "plotgosh.main": lambda: mf.plot_gosh(_gosh300(), het="QE", yhist=False, main="x", las=1, draw=False),
    "profile.dots": lambda: mf.plot_profile(
        mf.profile(resRE, plot=False, progbar=False, steps=10), main="T", cline=True, xlim=[0, 1], ylim=[-10, -5],
        pch=1, xlab="a", ylab="b", refline=False, las=1, cex=0.5, draw=False),
    # ---- classes R accepts
    "regplot.robust": lambda: mf.regplot(robM, pi=True, draw=False),
    "regplot.robust.mv": lambda: mf.regplot(robMv, draw=False),
    "forest.robust": lambda: F(rob, addpred=True, showweights=True),
    "labbe.robust": lambda: mf.labbe(mf.robust(resC, cluster=alloc), ci=True, draw=False),
    "baujat.tf": lambda: mf.baujat(tf, draw=False),
    "radial.tf": lambda: mf.radial(tf, draw=False),
    "qqnorm.tf": lambda: mf.qqnorm(tf, envelope=False, draw=False),
    # ---- classes and arguments R refuses
    "err.qqnorm.robust": lambda: mf.qqnorm(rob, draw=False),
    "err.qqnorm.mv": lambda: mf.qqnorm(mv, draw=False),
    "err.qqnorm.glmm": lambda: mf.qqnorm(glmm, draw=False),
    "err.qqnorm.sel": lambda: mf.qqnorm(sel, draw=False),
    "err.baujat.robust": lambda: mf.baujat(rob, draw=False),
    "err.baujat.glmm": lambda: mf.baujat(glmm, draw=False),
    "err.baujat.mv": lambda: mf.baujat(mv, draw=False),
    "err.baujat.sel": lambda: mf.baujat(sel, draw=False),
    "err.gosh.robust": lambda: mf.gosh(rob, progbar=False),
    "err.gosh.glmm": lambda: mf.gosh(glmm, progbar=False),
    "err.gosh.mv": lambda: mf.gosh(mv, progbar=False),
    "err.gosh.sel": lambda: mf.gosh(sel, progbar=False),
    "err.gosh.ncpus": lambda: mf.gosh(res, parallel="multicore", ncpus=0, progbar=False),
    "err.labbe.mv": lambda: mf.labbe(mv, draw=False),
    "err.labbe.sel": lambda: mf.labbe(sel, draw=False),
    "err.labbe.tf": lambda: mf.labbe(tf, draw=False),
    "err.labbe.noarm": lambda: mf.labbe(res, draw=False),
    "err.regplot.mh": lambda: mf.regplot(mh, draw=False),
    "err.regplot.peto": lambda: mf.regplot(peto, draw=False),
    "err.radial.robust": lambda: mf.radial(rob, draw=False),
    "err.radial.mv": lambda: mf.radial(mv, draw=False),
    "err.radial.sel": lambda: mf.radial(sel, draw=False),
    "err.plot.robust": lambda: mf.plot_rma(rob, draw=False),
    "err.plot.mv": lambda: mf.plot_rma(mv, draw=False),
    "err.plot.glmm": lambda: mf.plot_rma(glmm, draw=False),
}

# arguments that reach the graphics calls only through '...': they must be on the same calls as in R
EXTRA = ("main", "las", "lwd", "cex.main", "cex.axis", "box.lty", "xlab", "offset", "type", "bty")
KEYS = plot_compare.KEYS + plot_compare.LABKEYS + ("cex",) + EXTRA
RTOL, ATOL = 1e-9, 1e-10
LONG = 400
SUMMARY = {"gap": {}}


def _thin(v):
    toks = plot_compare.toks_port(v)
    n = len(toks)
    nums = [t[1] if t[0] == "n" else np.nan for t in toks]
    fin = [x for x in nums if math.isfinite(x)]
    raw = [t[1] if len(t) > 1 else "NA" for t in toks]
    return dict(n=n, head=raw[:5], tail=raw[n - 5:], samp=raw[::37], sum=float(np.sum(fin)),
                sumsq=float(np.sum(np.square(fin))), nna=n - len(fin), str=any(t[0] == "s" for t in toks))


def _cmp(rv, pv, where, gap, errs):
    if isinstance(rv, dict) and rv.get("__long__"):
        p = _thin(pv)
        if rv["n"] != p["n"]:
            errs.append("%s: length %d (R) vs %d (Python)" % (where, rv["n"], p["n"]))
            return
        for key in ("head", "tail", "samp"):
            plot_compare.cmp_vals(rv[key], p[key], RTOL, gap, where + "." + key, errs, ATOL)
        if not rv.get("str"):
            plot_compare.cmp_vals([rv["sum"], rv["sumsq"]], [p["sum"], p["sumsq"]], RTOL, gap, where + ".sum", errs,
                                  max(ATOL, 1e-12 * rv["n"]))
    elif rv is None and len(plot_compare.toks_port(pv)) == 0:
        pass          # R's empty vector, written as null by the harness
    else:
        plot_compare.cmp_vals(rv, pv, RTOL, gap, where, errs, ATOL)


def compare(ref_trace, records, errs, gap):
    skip = ("density", "hist")       # recorded computations, not graphics calls
    rt_ = [t for t in ref_trace if t["fn"] not in skip]
    pt_ = [r for r in records if r["fn"] not in skip]
    rfn, pfn = [t["fn"] for t in rt_], [r["fn"] for r in pt_]
    if rfn != pfn:
        errs.append("fn sequence differs: R %s vs Python %s" % (rfn, pfn))
        return
    for i, (rt, pt) in enumerate(zip(rt_, pt_)):
        where = "%d:%s" % (i, rt["fn"])
        for key in KEYS:
            if key not in rt["args"]:
                if key in EXTRA and key in pt["args"] and key not in ("xlab", "offset", "type", "bty", "lwd"):
                    errs.append("%s: Python passes %s, R does not" % (where, key))
                continue
            rv = rt["args"][key]
            if isinstance(rv, str) and rv.startswith("expression("):
                continue
            if key not in pt["args"]:
                errs.append("%s: missing argument %s (R: %r)" % (where, key, rv if not isinstance(rv, dict) else "..."))
                continue
            _cmp(rv, pt["args"][key], where + "." + key, gap, errs)
        if "usr" in rt and "usr" in pt:
            plot_compare.cmp_vals(rt["usr"], pt["usr"], RTOL, gap, where + ".usr", errs, ATOL)
        if "par" in rt:        # font family and face of the text call
            pp = pt.get("par") or {"family": "", "font": 1}
            if (rt["par"]["family"], int(rt["par"]["font"])) != (pp["family"], int(pp["font"])):
                errs.append("%s: font R %r vs Python %r" % (where, rt["par"], pp))


def _records(out):
    tr = out["trace"] if isinstance(out, dict) else out.trace
    return tr.records


def _check(name):
    ref = CASES[name]
    if "error" in ref:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        except Exception as e:      # noqa: BLE001
            assert str(e).strip() == ref["error"].strip(), "error text: R %r vs Python %r" % (ref["error"], str(e))
            return
        raise AssertionError("R raised an error (%s) but Python did not" % ref["error"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        out = RUN[name]()
    errs, gap = [], plot_compare.Gap()
    compare(ref["trace"], _records(out), errs, gap)
    SUMMARY["gap"][name] = gap.max
    if errs:
        raise AssertionError("; ".join(errs[:6]))


def _mk(name):
    def t():
        _check(name)
    t.__name__ = "test_" + name.replace(".", "_")
    return t


for _n in CASES:
    _f = _mk(_n)
    globals()[_f.__name__] = _f


def test_table_complete():
    assert set(RUN) == set(CASES), "RUN table and oracle differ: %s" % sorted(set(RUN) ^ set(CASES))


def test_strheight_of_r_pdf_fonts():
    """R's strheight("O") on the pdf device for every family and face it offers (48 values)."""
    from metafor._forest import strheight_em
    assert len(STRHEIGHT) == 48
    for key, val in STRHEIGHT.items():
        fam, face = key.split("|")
        assert abs(strheight_em(fam, int(face)) - val) < 1e-12, (key, val)
    assert strheight_em("no such family", 1) == strheight_em("", 1)


def test_process_fonts_forms():
    from metafor._forest import process_fonts
    assert process_fonts(None, 3, "serif") == [("serif", 1)] * 3
    assert process_fonts("mono", 3) == [("mono", 1)] * 3
    assert process_fonts(["a", "b"], 3) == [("a", 1), ("b", 1), ("a", 1)]
    assert process_fonts(["a", "b"], 2) == [("a", 1), ("b", 1)]
    assert process_fonts({"a": 2}, 2) == [("a", 2)] * 2
    assert process_fonts([("a", 2), ("a", 3), ("b", 1)], 3) == [("a", 2), ("a", 3), ("b", 1)]


def test_fonts_are_drawn():
    """The renderer applies the recorded family and face (and the font= argument of the header)."""
    out = mf.forest(res, fonts={"serif": 3, "mono": 1}, draw=True)
    try:
        ax = out["ax"]
        seen = {t.get_text(): t for t in ax.texts}
        lab = seen[slab[0]]
        assert lab.get_fontstyle() == "italic" and lab.get_family() == ["serif"]
        head = seen["Study"]
        assert head.get_fontweight() == "bold" and head.get_family() == ["serif"]
        anno = [t for t in ax.texts if t.get_text().endswith("]") and "[" in t.get_text() and "CI" not in t.get_text()]
        assert anno and all(t.get_family() == ["monospace"] and t.get_fontstyle() == "normal" for t in anno)
    finally:
        import matplotlib.pyplot as plt
        plt.close(out["fig"])
    from metafor.plot_render import _fontkw
    rec = {"args": {"font": float("nan")}, "par": {"family": "mono", "font": 4}}
    assert _fontkw(rec) == {"family": "monospace", "fontweight": "bold", "fontstyle": "italic"}
    assert _fontkw({"args": {}}) == {}


def test_fonts_leave_default_records_unchanged():
    """Without ``fonts`` no record carries a font entry (the default family and face)."""
    out = F(res)
    assert all("par" not in r for r in out["trace"].records)


# ---- gosh(): results against R, serial and parallel

def _gosh_fit(which):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if which == "uni":
            return mf.rma(yi[:9], vi[:9], method="REML", measure="RR")
        if which == "mods":
            return mf.rma(yi[:8], vi[:8], mods="~ ablat", data=dict(ablat=ablat[:8]), method="DL", measure="RR")
        if which == "mh":
            return mf.rma_mh(measure="OR", **{k_: v[:8] for k_, v in T.items()})
        return mf.trimfill(mf.rma(yi[:8], vi[:8], method="DL", measure="RR"))


def _gosh_cmp(g, ref, rtol):
    cols = list(g["res"].values())
    assert len(cols) == len(ref)
    for got, (name, want) in zip(cols, ref.items()):
        want = np.array([np.nan if v in ("NA", "NaN") else v for v in want], float)
        np.testing.assert_allclose(np.asarray(got, float), want, rtol=rtol, atol=1e-9, err_msg=name)


def test_gosh_uni_reml():
    _gosh_cmp(mf.gosh(_gosh_fit("uni"), progbar=False), GOSH["uni"], 1e-6)


def test_gosh_mods():
    _gosh_cmp(mf.gosh(_gosh_fit("mods"), progbar=False), GOSH["mods"], 1e-8)


def test_gosh_mh():
    _gosh_cmp(mf.gosh(_gosh_fit("mh"), progbar=False), GOSH["mh"], 1e-9)


def test_gosh_trimfill():
    _gosh_cmp(mf.gosh(_gosh_fit("tf"), progbar=False), GOSH["tf"], 1e-9)


# ---- random subsets: R on the same machine type (base-R oracle per machine, make_platform_draws.R)

def _platform_draws():
    import platform
    path = os.path.join(HERE, "oracle_plots_pygap3", "platform_draws_%s.json.gz" % platform.machine())
    if not os.path.exists(path):
        return None                      # no R oracle for this machine type
    with gzip.open(path, "rt") as fh:
        return json.load(fh)


def test_dbinom_bits_of_this_machine_type():
    """dbinom() equals R's on this machine type in every bit (4219 values; R differs between arm64 and x86-64)."""
    from metafor.r_sample import dbinom
    P = _platform_draws()
    if P is None:
        return
    bad = [(t["k"], x) for t in P["dbinom"] for x, h in enumerate(t["d"])
           if dbinom(x, t["k"], t["p"]) != float.fromhex(h)]
    assert not bad, "%d values differ from %s, first %s" % (len(bad), P["R"], bad[:5])


def test_random_subsets_of_this_machine_type():
    """The subsets gosh() draws (default path, own dbinom) are those of R's three lines on this machine type, and
    the generator ends at the same place."""
    from metafor import r_rng
    from metafor.gosh_plot import random_subsets
    P = _platform_draws()
    if P is None:
        return
    for c in P["subsets"]:
        incl = random_subsets(c["k"], c["p"], c["n"], seed=c["seed"])
        got = ["".join("1" if v else "0" for v in row) for row in incl]
        assert got == list(c["incl"]), "subsets differ from R for %s" % {k_: c[k_] for k_ in ("p", "k", "n", "seed")}
        assert r_rng.unif_rand() == float.fromhex(c["u"])


def test_dbinom_arithmetic_follows_the_machine():
    """FUSED is on for arm64 and off for x86-64; either arithmetic stays within 1e-11 (relative; observed 1.2e-13)
    of both R tables, which is how far the two R builds are apart."""
    import platform
    from metafor import r_sample
    assert r_sample.FUSED == (platform.machine().lower() in ("arm64", "aarch64"))
    keep = r_sample.FUSED
    try:
        for name in ("arm64", "x86_64"):
            with gzip.open(os.path.join(HERE, "oracle_plots_pygap3", "platform_draws_%s.json.gz" % name), "rt") as fh:
                P = json.load(fh)
            for fused in (True, False):
                r_sample.FUSED = fused
                for t in P["dbinom"]:
                    want = np.array([float.fromhex(h) for h in t["d"]])
                    got = np.array([r_sample.dbinom(x, t["k"], t["p"]) for x in range(t["k"] + 1)])
                    np.testing.assert_allclose(got, want, rtol=1e-11, atol=0)
    finally:
        r_sample.FUSED = keep


def _same(g1, g2):
    for a, c in zip(g1["res"].values(), g2["res"].values()):
        np.testing.assert_array_equal(np.asarray(a), np.asarray(c))
    np.testing.assert_array_equal(g1["incl"], g2["incl"])


def test_gosh_parallel_multicore():
    """parallel="multicore": the same result as the serial run, and R's values."""
    import multiprocessing
    if "fork" not in multiprocessing.get_all_start_methods():
        return
    x = _gosh_fit("mods")
    par = mf.gosh(x, progbar=False, parallel="multicore", ncpus=2)
    _same(par, mf.gosh(x, progbar=False))
    _gosh_cmp(par, GOSH["mods"], 1e-8)


def test_gosh_parallel_snow():
    """ncpus > 1 selects "snow" (new worker processes), as in R; same result as the serial run."""
    x = _gosh_fit("mh")
    par = mf.gosh(x, progbar=False, ncpus=2)
    _same(par, mf.gosh(x, progbar=False))
    _gosh_cmp(par, GOSH["mh"], 1e-9)


def test_gosh_parallel_executor():
    """cl=: an executor takes the place of R's cluster object."""
    from concurrent.futures import ThreadPoolExecutor
    x = _gosh_fit("uni")
    with ThreadPoolExecutor(max_workers=2) as ex:
        par = mf.gosh(x, progbar=False, cl=ex)
    _same(par, mf.gosh(x, progbar=False))


def test_gosh_snow_with_one_process_is_serial():
    x = _gosh_fit("mh")
    with warnings.catch_warnings():
        warnings.simplefilter("error")          # no warning: parallel requests are honoured or reduce to serial
        _same(mf.gosh(x, progbar=False, parallel="snow", ncpus=1), mf.gosh(x, progbar=False))


if __name__ == "__main__":
    tests = [(n_, f_) for n_, f_ in sorted(globals().items()) if n_.startswith("test_") and callable(f_)]
    npass = nfail = 0
    for n_, f_ in tests:
        try:
            f_()
            npass += 1
        except Exception as e:      # noqa: BLE001
            nfail += 1
            print("FAIL %s: %s" % (n_, str(e)[:600]))
    print("max relative gap over the R cases: %.3g" % max(SUMMARY["gap"].values(), default=0.0))
    print("SUMMARY test_plots_pygap3.py: pass=%d fail=%d" % (npass, nfail))
    sys.exit(1 if nfail else 0)
