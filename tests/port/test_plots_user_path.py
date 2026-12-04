# SPDX-License-Identifier: GPL-2.0-or-later
"""Plots through the user-facing names (forest, funnel, addpoly, regplot, plot_cumul, plot_infl) against real R.

The oracle (plots_user_path_oracle.json.gz, made by plots_user_path_oracle.R on simulated data) holds, per case,
every graphics call R's metafor 5.3-4 makes (function, arguments, usr), R's return value, R's warnings and, for
calls R refuses, R's error message.  Each case below calls the exported function the way a user does and compares:

* the recorded calls (planning/w3/TRACE-SPEC.md rule: rtol 1e-10; fits that come from an iterative optimizer
  (REML, rma.mv, rma.ls) are given R's variance estimates, so the same rtol applies),
* the return value, field by field,
* the warning messages (same messages, same order),
* the error message when R stops.
"""
import gzip
import json
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plot_compare  # noqa: E402

import metafor as mf  # noqa: E402

with gzip.open(os.path.join(HERE, "plots_user_path_oracle.json.gz"), "rt") as fh:
    _O = json.load(fh)
D, CASES = _O["data"], _O["cases"]
A = lambda k: np.array(D[k], float)  # noqa: E731
yi, vi, x1, cl, es = A("yi"), A("vi"), A("x1"), A("cl"), A("es")
slab = list(D["slab"])
k = len(yi)
DAT = dict(yi=yi, vi=vi, x1=x1, cl=cl, es=es)
DAT6 = {key: v[:6] for key, v in DAT.items()}
CT = dict(threshold=1e-12, maxiter=1000)

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = mf.rma(yi, vi, method="DL", slab=slab)
    resR = mf.rma(yi, vi, method="REML", slab=slab, control=CT)
    resM = mf.rma(yi, vi, mods="~ x1", data=DAT, method="DL", slab=slab)
    resM6 = mf.rma(DAT6["yi"], DAT6["vi"], mods="~ x1", data=DAT6, method="DL", slab=slab[:6])
    # rma.mv: R's nlminb stops a little short of the optimum; give the fit R's sigma2 so the plots compare at 1e-10
    mv = mf.rma_mv(yi, vi, random="~ 1 | cl/es", data=DAT, slab=slab, sigma2=A("mv_sigma2"))
    mvM = mf.rma_mv(yi, vi, mods="~ x1", random="~ 1 | cl/es", data=DAT, slab=slab, sigma2=A("mvM_sigma2"))
    mvM6 = mf.rma_mv(DAT6["yi"], DAT6["vi"], mods="~ x1", random="~ 1 | cl/es", data=DAT6, slab=slab[:6],
                     sigma2=A("mvM6_sigma2"))
    ls = mf.rma(yi, vi, mods="~ x1", scale="~ x1", data=DAT, slab=slab, alpha=A("ls_alpha"))
    tab = dict(ai=A("ai"), n1i=A("n1i"), ci=A("ci"), n2i=A("n2i"))
    mh = mf.rma_mh(measure="OR", **tab)
    peto = mf.rma_peto(**tab)
    rt = mf.rma(A("yit"), A("vit"), method="FE")
    tf = mf.trimfill(rt)
    sub1 = mf.rma(yi, vi, subset=x1 < 0, method="DL")
    sub2 = mf.rma(yi, vi, subset=x1 >= 0, method="DL")
    glmm = mf.rma_glmm(measure="OR", **tab)
    # rma.glmm: R's fit stops a little short of the optimum (beta 5e-9, se 4e-8 relative); give the fit R's beta and
    # vcov so the plot itself is compared at 1e-10
    glmm.beta = glmm.b = np.atleast_1d(np.array(D["glmm_beta"], float))
    glmm.vb = np.array(D["glmm_vb"], float).reshape(1, 1)
    glmm.se = np.sqrt(np.diag(glmm.vb))
    sel = mf.selmodel(resR, type="stepfun", steps=[0.05, 1])
    # R's selmodel() keeps the study labels (its ML refit reads them from attr(yi, "slab")); the Python refit
    # currently drops them (reported to the owner of _selmodel.py), so the labels are restored here
    sel.slab, sel.slab_null = resR.slab, resR.slab_null
    # the selection-model optimizer agrees with R's to about 5e-10 (relative); give the fit R's estimates so the
    # plot itself is compared at 1e-10
    sel.beta = sel.b = np.atleast_1d(np.array(D["sel_beta"], float))
    sel.vb = np.array(D["sel_vb"], float).reshape(1, 1)
    sel.se = np.sqrt(np.diag(sel.vb))
    sel.tau2 = sel.tau2_f = float(D["sel_tau2"])
    cu = mf.cumul(res)
    inf = mf.influence(res)


def _addpoly_sub():
    mf.forest(res, addfit=False, ylim=(-2, k + 3), rows=np.arange(k + 2, 2, -1))
    mf.addpoly(sub1, row=2, mlab="x1 < 0")
    return mf.addpoly(sub2, row=1, mlab="x1 >= 0")


def _addpoly_mv():
    mf.forest(res, addfit=False, ylim=(-1, k + 3), rows=np.arange(k + 1, 1, -1), draw=False)
    return mf.addpoly(mv, row=1, draw=False)


ND = dict(draw=False)
RUN = {
    "forest.mv": lambda: mf.forest(mv, **ND),
    "forest.mv.w": lambda: mf.forest(mv, showweights=True, **ND),
    "forest.mv.rowsum": lambda: mf.forest(mv, showweights="rowsum", **ND),
    "forest.mv.pred": lambda: mf.forest(mv, addpred=True, **ND),
    "forest.mvM6": lambda: mf.forest(mvM6, **ND),
    "forest.mh": lambda: mf.forest(mh, **ND),
    "forest.peto": lambda: mf.forest(peto, atransf=np.exp, **ND),
    "forest.ls": lambda: mf.forest(ls, **ND),
    "forest.yivi": lambda: mf.forest(yi, vi, slab=slab, **ND),
    "forest.yisei": lambda: mf.forest(yi, sei=np.sqrt(vi), **ND),
    "forest.cumul": lambda: mf.forest(cu, **ND),
    "forest.mods.dist": lambda: mf.forest(resM6, predstyle="dist", **ND),
    "forest.annosym": lambda: mf.forest(res, annosym=[" (", " to ", ")"], **ND),
    "forest.xlim1": lambda: mf.forest(res, xlim=1, **ND),
    "forest.header1": lambda: mf.forest(res, header=1, **ND),
    "forest.escalc": lambda: mf.forest(mf.escalc("OR", **tab), **ND),
    "funnel.escalc": lambda: mf.funnel(mf.escalc("OR", **tab), **ND),
    "forest.glmm": lambda: mf.forest(glmm, **ND),
    "forest.glmm.w": lambda: mf.forest(glmm, showweights=True, **ND),
    "forest.sel": lambda: mf.forest(sel, **ND),
    "forest.sel.w": lambda: mf.forest(sel, showweights=True, **ND),
    "forest.tabfig1": lambda: mf.forest(res, tabfig=1, **ND),
    "forest.predlim": lambda: mf.forest(resR, predstyle="dist", predlim=(-1, 1.5), fonts="sans", **ND),
    "forest.yivi.tabfig3": lambda: mf.forest(yi, vi, tabfig=3, **ND),
    "addpoly.sub": _addpoly_sub,          # drawn: addpoly() redraws the open forest plot with the new polygons
    "addpoly.mv": _addpoly_mv,
    "funnel.tf": lambda: mf.funnel(tf, **ND),
    "funnel.tf.legend": lambda: mf.funnel(tf, legend=True, **ND),
    "funnel.tf.opts": lambda: mf.funnel(tf, pch_fill=1, col="blue", bg="gray75", **ND),
    "funnel.yivi": lambda: mf.funnel(yi, vi, **ND),
    "funnel.mv": lambda: mf.funnel(mv, addtau2=True, **ND),
    "funnel.mods.tau2": lambda: mf.funnel(resM, addtau2=True, **ND),
    "funnel.ls": lambda: mf.funnel(ls, **ND),
    "funnel.colours": lambda: mf.funnel(resR, shade="gray75", back="gray95", hlines="gray55"),   # drawn
    "regplot.mvM": lambda: mf.regplot(mvM, **ND),
    "regplot.mvM.pi": lambda: mf.regplot(mvM, pi=True, **ND),
    "regplot.ls": lambda: mf.regplot(ls, **ND),
    "regplot.ls.pi": lambda: mf.regplot(ls, pi=True, **ND),
    "qqnorm.ls": lambda: mf.qqnorm(ls, envelope=False, **ND),
    "qqnorm.sel": lambda: mf.qqnorm(sel, **ND),
    "plot.cumul": lambda: mf.plot_cumul(cu, **ND),
    "plot.infl": lambda: mf.plot_infl(inf, **ND),
}
RTOL = plot_compare.RTOL_DEFAULT
# per-case rtol overrides for fit-dependent quantities (TRACE-SPEC allows 1e-8); none are needed at present
RTOL_FIT = {}
# cases whose R result is random (simulated envelope) or a lookup table: checked by the tests further below
SPECIAL = {"qqnorm.env", "qqnorm.env.big", "qqnorm.env.bonf", "gosh.exact", "supsmu"}


def _check(name):
    ref = CASES[name]
    rtol = RTOL_FIT.get(name, RTOL)
    if "error" in ref:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        except Exception as e:      # noqa: BLE001
            assert str(e) == ref["error"], "error message: R %r vs Python %r" % (ref["error"], str(e))
            print("PASS %-18s raised %r" % (name, str(e)))
            return
        raise AssertionError("R raised an error but Python did not")
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        out = RUN[name]()
    got_w = [str(w.message) for w in wl if issubclass(w.category, UserWarning)]
    if out.get("fig") is not None:
        for f_ in getattr(out["fig"], "plot_figs", [out["fig"]]):
            plt.close(f_)
    errs, gap, skipped = [], plot_compare.Gap(), []
    want_w = ref.get("warnings") or []
    want_w = [want_w] if isinstance(want_w, str) else list(want_w)
    if got_w != want_w:
        errs.append("warnings: R %r vs Python %r" % (ref.get("warnings"), got_w))
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})}
          for r in out["trace"].records]
    plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped)
    if isinstance(ref.get("ret"), dict):
        plot_compare.compare_ret(ref["ret"], out, rtol, errs, gap)
    msg = "%-18s maxgap=%.3g ncmp=%d skippedlabels=%d" % (name, gap.max, gap.n, len(skipped))
    if errs:
        print("FAIL " + msg)
        raise AssertionError("; ".join(errs[:6]))
    print("PASS " + msg)


def _mk(name):
    def t():
        _check(name)
    t.__name__ = "test_" + name.replace(".", "_")
    return t


for _n in CASES:
    if _n in SPECIAL:
        continue
    _f = _mk(_n)
    globals()[_f.__name__] = _f


# ---------------------------------------------------------------------------------------------------------------
# qqnorm(): R draws the envelope from its own random numbers, Python from NumPy's.  Everything that does not depend
# on the draws must match R exactly (rtol 1e-10); the envelope must match in distribution.
# With reps = 20000 and smooth = FALSE each envelope point is a sample quantile whose Monte Carlo SD is below 0.02
# (residual SD <= 1); two independent runs differ by more than ENV_TOL = 0.12 with negligible probability.
# ---------------------------------------------------------------------------------------------------------------
ENV_TOL = 0.12


def _qq_check(name, out, mc_check):
    ref = CASES[name]
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})}
          for r in out["trace"].records]
    rfn = [r["fn"] for r in ref["trace"]]
    want = ["qqnorm", "qqnorm", "qqnorm", "polygon", "lines", "lines", "abline", "points"]
    assert [r["fn"] for r in pt] == rfn == want, ([r["fn"] for r in pt], rfn)
    errs, gap, skipped = [], plot_compare.Gap(), []
    # the plot, the reference line and the points: exact
    plot_compare.compare_trace([ref["trace"][i] for i in (0, 6, 7)], [pt[i] for i in (0, 6, 7)], RTOL, errs, gap, skipped)
    for i in (1, 2):           # qqnorm(lb / ub, plot.it = FALSE)
        if pt[i]["args"].get("plot.it") is not False:
            errs.append("%d: plot.it must be FALSE" % i)
    for i in (3, 4, 5):        # colours, border and line types of the envelope: exact
        for key in ("col", "border", "lty"):
            if key in ref["trace"][i]["args"]:
                plot_compare.cmp_vals(ref["trace"][i]["args"][key], pt[i]["args"][key], RTOL, gap, "%d.%s" % (i, key), errs)
    if mc_check:
        for i in (4, 5):
            rx, ry = np.array(ref["trace"][i]["args"]["x"], float), np.array(ref["trace"][i]["args"]["y"], float)
            px, py = np.asarray(pt[i]["args"]["x"], float), np.asarray(pt[i]["args"]["y"], float)
            plot_compare.cmp_vals(list(rx), px, RTOL, gap, "%d.x" % i, errs)
            dmax = float(np.max(np.abs(py - ry)))
            if dmax > ENV_TOL:
                errs.append("%d.y: envelope differs from R's by %.3f (> %.2f)" % (i, dmax, ENV_TOL))
    else:                       # smoothed envelope with 1000 draws: same support, same ordering of the two bounds
        lo, hi = np.asarray(pt[4]["args"]["y"], float), np.asarray(pt[5]["args"]["y"], float)
        if not (len(lo) == len(ref["trace"][4]["args"]["y"]) and np.all(lo < hi)):
            errs.append("smoothed envelope: wrong length or bounds not ordered")
    assert not errs, "; ".join(errs[:6])


def test_supsmu_matches_r():
    """R's supsmu() smooths the envelope; the smoother itself is deterministic, so it is compared at 1e-10."""
    from metafor.r_graphics_funs import supsmu
    errs, gap = [], plot_compare.Gap()
    for i, c in enumerate(CASES["supsmu"]):
        out = supsmu(np.atleast_1d(c["x"]), np.atleast_1d(c["y"]), span=c["span"], bass=c["bass"])
        plot_compare.cmp_vals(list(np.atleast_1d(c["sx"])), out["x"], RTOL, gap, "supsmu%d.x" % i, errs)
        plot_compare.cmp_vals(list(np.atleast_1d(c["sy"])), out["y"], RTOL, gap, "supsmu%d.y" % i, errs)
    assert not errs, "; ".join(errs[:6])


def test_qqnorm_envelope_default():
    _qq_check("qqnorm.env", mf.qqnorm(res, seed=1, **ND), mc_check=False)


def test_qqnorm_envelope_distribution():
    _qq_check("qqnorm.env.big", mf.qqnorm(resR, reps=20000, smooth=False, seed=11, **ND), mc_check=True)


def test_qqnorm_envelope_bonferroni_colour():
    _qq_check("qqnorm.env.bonf", mf.qqnorm(resR, reps=20000, smooth=False, bonferroni=True, envelope="pink",
                                           seed=12, **ND), mc_check=True)


def test_qqnorm_envelope_seed_reproducible():
    a = mf.qqnorm(res, seed=5, **ND)["trace"].records[4]["args"]["y"]
    b = mf.qqnorm(res, seed=5, **ND)["trace"].records[4]["args"]["y"]
    assert np.array_equal(a, b)


# ---------------------------------------------------------------------------------------------------------------
# gosh() with random subsets: each fitted subset must equal R's fit of that subset (R's exact enumeration of all
# 2^14 - 1 subsets is the lookup table), and the subset sizes must follow R's dbinom(p:k, k, 0.5) draw.
# ---------------------------------------------------------------------------------------------------------------
def test_gosh_random_subsets():
    from scipy.stats import binom, chisquare
    ref = CASES["gosh.exact"]
    rinc = np.array(ref["incl"], float).reshape(len(ref["res"]["k"]), -1, order="F") \
        if np.ndim(ref["incl"]) == 1 else np.array(ref["incl"], float)
    key = {tuple(r.astype(bool)): i for i, r in enumerate(rinc)}
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        g = mf.gosh(res, subsets=3000, seed=3, progbar=False, parallel="snow", ncpus=2)
    assert not any("arallel" in str(w.message) for w in wl)      # two worker processes do the fits
    assert g["incl"].shape == (3000, k)
    errs, gap = [], plot_compare.Gap()
    for col in ("k", "QE", "I2", "H2", "tau2", "tau", "estimate"):
        rv = np.array(ref["res"][col], float)
        idx = [key[tuple(r)] for r in g["incl"]]
        plot_compare.cmp_vals(list(rv[idx]), np.asarray(g["res"][col], float), RTOL, gap, "gosh." + col, errs)
    assert not errs, "; ".join(errs[:6])
    sizes = np.arange(1, k + 1)
    obs = np.array([np.sum(g["res"]["k"] == m) for m in sizes])
    p = binom.pmf(sizes, k, 0.5)
    p = p / p.sum()
    keep = p * 3000 >= 5                        # pool the sparse tails for the chi-square test
    exp_ = np.r_[p[keep] * 3000, (p[~keep] * 3000).sum()]
    ob = np.r_[obs[keep], obs[~keep].sum()]
    assert chisquare(ob, exp_).pvalue > 1e-4
    assert np.all(np.diff(g["res"]["k"]) >= 0), "R sorts the subsets by k"


def test_zz_cases_match_oracle():
    assert set(RUN) | SPECIAL == set(CASES), "RUN table and oracle differ: %s" % ((set(RUN) | SPECIAL) ^ set(CASES))
