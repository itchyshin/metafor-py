# SPDX-License-Identifier: GPL-2.0-or-later
"""Six behaviours checked against real R (metafor 5.3-4); oracle oracle_pyfix3/pyfix3.json, made by
oracle_pyfix3/make_pyfix3.R.

1. permutest(): permutations whose refit fails are dropped before the p-values are computed, as R's
   mean(..., na.rm=TRUE) does (they used to stay in the denominator).
2. labbe() for rma() fits given as ai, n1i, ci, n2i: rma() derives bi = n1i - ai and di = n2i - ci, as R does.
3. plot(profile(<rma.mv fit>)): the title and the x-axis label name the profiled component (sigma^2,
   sigma[1]^2, tau[2]^2, rho, ...), and R's error for ``type=`` / ``bty=``.
4. forest(): ``ilab_lab`` given as one plain string.
5. qqnorm() for rma.mh / rma.peto fits: R stops when ``lty`` is given.
6. influence(): an unknown argument is disregarded with R's warning.

Plot cases compare the sequence of graphics calls and their arguments (positions, colours, labels, titles) with
R at rtol 1e-9 / atol 1e-10 (vectors longer than 400 elements through the summary stored in the oracle: first
and last five values, every 37th value, sum and sum of squares).  The profile cases of rma.mv fits use rtol 1e-6 for the numbers, because every
plotted value comes from an iterative model fit (largest gap measured: 2.5e-8); their titles and labels are compared
exactly.  Runs under pytest or as a script.
"""
import json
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
from metafor import _permutest  # noqa: E402
from metafor.forest_plot import forest_cumul, forest_default, forest_rma  # noqa: E402

with open(os.path.join(HERE, "oracle_pyfix3", "pyfix3.json")) as fh:
    O = json.load(fh)
CASES = O["cases"]
RTOL, ATOL = 1e-9, 1e-10
MV_RTOL = 1e-6           # profile of an rma.mv fit: every value is an iterative fit
KEYS = plot_compare.KEYS + plot_compare.LABKEYS + ("cex", "main", "xlab", "ylab", "las", "type", "bty")


def A(d, k):
    return np.asarray(d[k], float)


H = mf.load_dataset("dat.hackshaw1998")
N = mf.load_dataset("dat.nielweise2007")
L = mf.load_dataset("dat.lee2004")
K = mf.load_dataset("dat.konstantopoulos2011")
B = mf.load_dataset("dat.berkey1998")
R19 = mf.load_dataset("dat.raudenbush1985")
NT = dict(ai=A(N, "ai"), n1i=A(N, "n1i"), ci=A(N, "ci"), n2i=A(N, "n2i"))
LT = dict(ai=A(L, "ai"), n1i=A(L, "n1i"), ci=A(L, "ci"), n2i=A(L, "n2i"))
hsl = ["%s %s" % (a, y) for a, y in zip(H["author"], H["year"])]
cases_col = A(H, "cases")

_cache = {}


def fit(name):
    """The model fits, made once on first use."""
    if name in _cache:
        return _cache[name]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if name == "rNd":
            v = mf.rma(measure="OR", **NT, method="DL")
        elif name == "rNrr":
            v = mf.rma(measure="RR", **NT, method="DL", subset=np.arange(3, 17))
        elif name == "rL":
            v = mf.rma(measure="RD", **LT, method="DL")
        elif name == "rLas":
            v = mf.rma(measure="AS", **LT, method="HS")
        elif name == "rMix":
            v = mf.rma(measure="OR", ai=NT["ai"], bi=NT["n1i"] - NT["ai"], ci=NT["ci"], n2i=NT["n2i"], method="DL")
        elif name == "robN":
            v = mf.robust(fit("rNd"), cluster=np.tile(np.arange(1, 7), 3))
        elif name == "petoN":
            v = mf.rma_peto(**NT)
        elif name == "mhN":
            v = mf.rma_mh(measure="RR", **NT)
        elif name == "rhD":
            v = mf.rma(A(H, "yi"), A(H, "vi"), method="DL", slab=hsl, measure="OR")
        elif name == "rr":
            v = mf.rma(A(R19, "yi"), A(R19, "vi"), measure="SMD")
        elif name in ("mv2", "mv1"):
            KD = dict(district=np.asarray(K["district"])[:24], school=np.asarray(K["school"])[:24])
            v = mf.rma_mv(A(K, "yi")[:24], A(K, "vi")[:24], data=KD,
                          random="~ 1 | district/school" if name == "mv2" else "~ 1 | district")
        elif name in ("mvU", "mvC"):
            BD = dict(outcome=np.asarray(B["outcome"]), trial=np.asarray(B["trial"]))
            v = mf.rma_mv(A(B, "yi"), A(B, "vi"), mods="~ outcome - 1", random="~ outcome | trial",
                          struct="UN" if name == "mvU" else "CS", data=BD)
        elif name == "p2":
            v = mf.profile(fit("mv2"), plot=False, progbar=False, steps=4)
        elif name == "p1":
            v = mf.profile(fit("mv1"), plot=False, progbar=False, steps=4)
        elif name == "p2b":
            v = mf.profile(fit("mv2"), sigma2=2, plot=False, progbar=False, steps=3)
        elif name == "pU":
            v = mf.profile(fit("mvU"), plot=False, progbar=False, steps=3)
        elif name == "pC":
            v = mf.profile(fit("mvC"), plot=False, progbar=False, steps=3)
        elif name == "pu":
            v = mf.profile(mf.rma(A(R19, "yi"), A(R19, "vi"), method="ML", measure="SMD"), plot=False,
                           progbar=False, steps=5)
        else:
            raise KeyError(name)
    _cache[name] = v
    return v


RUN = {
    "labbe.or": lambda: mf.labbe(fit("rNd"), main="L1", las=1, draw=False),
    "labbe.rr.sub": lambda: mf.labbe(fit("rNrr"), transf=np.exp, grid=True, draw=False),
    "labbe.rd": lambda: mf.labbe(fit("rL"), ci=True, pi=True, main="RD", draw=False),
    "labbe.as": lambda: mf.labbe(fit("rLas"), psize=1.5, flip=True, draw=False),
    "labbe.mix": lambda: mf.labbe(fit("rMix"), legend=True, draw=False),
    "labbe.robust": lambda: mf.labbe(fit("robN"), ci=True, draw=False),
    "profile.mv2": lambda: mf.plot_profile(fit("p2"), las=1, draw=False),
    "profile.mv1": lambda: mf.plot_profile(fit("p1"), cline=True, draw=False),
    "profile.mv2.one": lambda: mf.plot_profile(fit("p2b"), draw=False),
    "profile.mv2.labs": lambda: mf.plot_profile(fit("p2"), xlab=["a", "b"], main="M", draw=False),
    "profile.err.type": lambda: mf.plot_profile(fit("pu"), type="l", draw=False),
    "profile.dots.bty": lambda: mf.plot_profile(fit("pu"), bty="n", draw=False),
    "profile.err.type.mv": lambda: mf.plot_profile(fit("p2"), type="l", draw=False),
    "forest.ilab1": lambda: forest_rma(fit("rhD"), ilab=cases_col, ilab_xpos=-4, ilab_lab="Cases", header=True,
                                       draw=False),
    "forest.ilab1.d": lambda: forest_default(A(H, "yi"), A(H, "vi"), ilab=cases_col, ilab_xpos=-4,
                                             ilab_lab="Cases", ilab_pos=2, measure="OR", draw=False),
    "forest.ilab1.c": lambda: forest_cumul(mf.cumul(fit("rhD")), ilab=cases_col, ilab_xpos=-3, ilab_lab="Cases",
                                           draw=False),
    "forest.ilab.err": lambda: forest_rma(fit("rhD"), ilab=cases_col, ilab_xpos=-4, ilab_lab=["a", "b"],
                                          draw=False),
    "qqnorm.peto.lty": lambda: mf.qqnorm(fit("petoN"), grid=True, bg="orange", col="red", lty="dashed",
                                         draw=False),
    "qqnorm.peto.lty2": lambda: mf.qqnorm(fit("petoN"), lty=["solid", "dotted"], draw=False),
    "qqnorm.mh.lty": lambda: mf.qqnorm(fit("mhN"), lty="dashed", draw=False),
    "qqnorm.peto.ok": lambda: mf.qqnorm(fit("petoN"), grid=True, bg="orange", col="red", draw=False),
    "qqnorm.uni.lty": lambda: mf.qqnorm(fit("rNd"), lty="dashed", envelope=False, draw=False),
}
GAPS = {}


def _cmp(rv, pv, rtol, gap, where, errs):
    """Compare one argument; a vector longer than 400 elements through the summary stored in the oracle."""
    if not (isinstance(rv, dict) and rv.get("__long__")):
        plot_compare.cmp_vals(rv, pv, rtol, gap, where, errs, ATOL)
        return
    v = np.asarray([t[1] if t[0] == "n" else np.nan for t in plot_compare.toks_port(pv)], float)
    if len(v) != rv["n"]:
        errs.append("%s: length %d (R) vs %d (Python)" % (where, rv["n"], len(v)))
        return
    assert int(np.isnan(v).sum()) == rv["nna"] == 0, where
    plot_compare.cmp_vals(rv["head"] + rv["tail"] + rv["samp"], list(v[:5]) + list(v[-5:]) + list(v[::37]), rtol, gap,
                          where + ".sample", errs, ATOL)
    plot_compare.cmp_vals([rv["sum"], rv["sumsq"]], [float(v.sum()), float(np.square(v).sum())], rtol, gap,
                          where + ".sum", errs, max(ATOL, 1e-12 * rv["n"]))


def compare(ref_trace, records, rtol, errs, gap):
    rfn, pfn = [t["fn"] for t in ref_trace], [r["fn"] for r in records]
    if rfn != pfn:
        errs.append("fn sequence differs: R %s vs Python %s" % (rfn, pfn))
        return
    for i, (rt, pt) in enumerate(zip(ref_trace, records)):
        where = "%d:%s" % (i, rt["fn"])
        for key in KEYS:
            if key not in rt["args"]:
                continue
            # an argument that R receives twice (once from the function, once through '...') is stored a second
            # time as "<name>.1"; the graphics device uses the later one
            rv = rt["args"].get(key + ".1", rt["args"][key])
            if key not in pt["args"]:
                errs.append("%s: missing argument %s (R: %r)" % (where, key, rv))
                continue
            _cmp(rv, pt["args"][key], rtol, gap, where + "." + key, errs)
        if "usr" in rt and "usr" in pt:
            plot_compare.cmp_vals(rt["usr"], pt["usr"], rtol, gap, where + ".usr", errs, ATOL)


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
    tr = out["trace"] if isinstance(out, dict) else out.trace
    errs, gap = [], plot_compare.Gap()
    compare(ref["trace"], tr.records, MV_RTOL if name.startswith("profile.mv") else RTOL, errs, gap)
    GAPS[name] = gap.max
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


# ---------------------------------------------------------------- 1. permutest

_refits = {}


def _h8_fit():
    idx = np.array([2, 5, 9, 14, 21, 28, 33, 36]) - 1
    return mf.rma(A(H, "yi")[idx], A(H, "vi")[idx], mods="~ year", data=dict(year=A(H, "year")[idx]))


def _permutest_h8(**control):
    """The exact test (20160 permutations, 9 of them with a failed refit in R).  The refits do not depend on the
    control settings, so they are kept between the calls of this file; permutest() itself runs in full."""
    orig = _permutest._refit

    def cached(x, yi, mods, intercept, btt):
        key = (np.asarray(yi, float).tobytes(), None if mods is None else np.asarray(mods, float).tobytes(),
               bool(intercept), tuple(btt) if btt is not None else None)
        if key not in _refits:
            try:
                _refits[key] = orig(x, yi, mods, intercept, btt)
            except Exception as e:      # noqa: BLE001
                _refits[key] = e
        if isinstance(_refits[key], Exception):
            raise _refits[key]
        return _refits[key]
    _permutest._refit = cached
    try:
        return mf.permutest(_h8_fit(), exact=True, control=control or None)
    finally:
        _permutest._refit = orig


def _check_perm(name, **control):
    ref = O["perm"][name]
    pt = _permutest_h8(**control)
    assert pt.exact_iter == ref["iter"] == 20160
    nfail = int(np.isnan(pt.QM_perm).sum())
    assert nfail == ref["nfail"] and nfail > 0, (nfail, ref["nfail"])
    assert list(np.isnan(pt.zval_perm).sum(axis=0)) == ref["nfail_z"]
    np.testing.assert_allclose(np.ravel(pt.pval), ref["pval"], rtol=1e-12, atol=0)
    np.testing.assert_allclose(pt.QMp, ref["QMp"], rtol=1e-12, atol=0)
    return pt


def test_permutest_failed_refits_are_dropped():
    """R: 13651 / 20151 = 0.677435 for the intercept (the old code gave 13651 / 20160 = 0.677133)."""
    pt = _check_perm("default")
    assert abs(np.ravel(pt.pval)[0] - 13651 / 20151) < 1e-15


def test_permutest_failed_refits_px2():
    _check_perm("px2", p2defn="px2")


def test_permutest_failed_refits_coef():
    _check_perm("coef", stat="coef")


def test_permutest_failed_refits_less():
    _check_perm("less", alternative="less")


def test_permutest_failed_refits_greater_coef():
    _check_perm("greater", alternative="greater", stat="coef")


# ---------------------------------------------------------------- 2. labbe: arm counts

def test_rma_derives_bi_and_di():
    """R: x$outdat.f of rma(ai=, n1i=, ci=, n2i=) holds bi = n1i - ai and di = n2i - ci (after subsetting)."""
    for name, ref in O["labbe_outdat"].items():
        od = fit(name).outdat_f
        for cell in ("ai", "bi", "ci", "di"):
            assert od[cell] is not None, (name, cell)
            np.testing.assert_array_equal(np.asarray(od[cell], float), np.asarray(ref[cell], float), (name, cell))


def test_rma_from_yi_vi_keeps_no_counts():
    assert all(np.isnan(v) for v in fit("rhD").outdat_f.values())   # R: every element is NA


# ---------------------------------------------------------------- 3. profile: stored title and label

def test_profile_mv_stores_title_and_xlab():
    for name, ref in O["profile_labs"].items():
        p = fit(name)
        parts = [p] if int(p["comps"]) == 1 else list(p["parts"])
        assert len(parts) == len(ref), name
        for part, r in zip(parts, ref):
            assert next(iter(part)) == r["name"], (name, r)
            assert part["xlab"] == r["xlab"], (name, part["xlab"], r["xlab"])
            assert part["title"] == r["title"], (name, part["title"], r["title"])


def test_profile_mv_titles_are_drawn():
    """The drawn figure shows the component (sigma with its index), not tau^2."""
    out = mf.plot_profile(fit("p2"), draw=True)
    axes = out.fig.axes if hasattr(out, "fig") else out["fig"].axes
    titles = [ax.get_title() for ax in axes]
    xlabs = [ax.get_xlabel() for ax in axes]
    assert titles == ["Profile Plot for $\\sigma_{1}^2$", "Profile Plot for $\\sigma_{2}^2$"], titles
    assert xlabs == ["$\\sigma_{1}^2$ Value", "$\\sigma_{2}^2$ Value"], xlabs
    import matplotlib.pyplot as plt
    plt.close("all")


# ---------------------------------------------------------------- 6. influence: unknown argument

def test_influence_unknown_argument_warns_as_r():
    x = fit("rr")
    ref = O["infl"]
    base = mf.influence(x)
    for kw, exp in ((dict(infonly=True), ref["warn1"]), (dict(infonly=True, foo=1, measure="all"), ref["warn2"])):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            got = mf.influence(x, **kw)
        exp = [exp] if isinstance(exp, str) else exp
        assert [str(m.message) for m in w] == exp, ([str(m.message) for m in w], exp)
        np.testing.assert_array_equal(np.asarray(got.is_infl, float), np.asarray(base.is_infl, float))
        np.testing.assert_array_equal(np.asarray(got.inf.cook_d, float), np.asarray(base.inf.cook_d, float))
    np.testing.assert_array_equal(np.asarray(base.is_infl, float), np.asarray(ref["is_infl"], float))
    np.testing.assert_allclose(np.asarray(base.inf.cook_d, float), ref["cook_d"], rtol=1e-8, atol=1e-12)
    np.testing.assert_allclose(np.asarray(base.inf.rstudent, float), ref["rstudent"], rtol=1e-8, atol=1e-12)


if __name__ == "__main__":
    _fails = 0
    _tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    for _name, _fn in _tests:
        try:
            _fn()
            print("PASS", _name)
        except Exception as _e:     # noqa: BLE001
            _fails += 1
            print("FAIL", _name, "::", str(_e)[:300])
    print("%d passed, %d failed" % (len(_tests) - _fails, _fails))
    print("largest gap per plot case:", {k_: float("%.2g" % v) for k_, v in GAPS.items()})
    sys.exit(1 if _fails else 0)
