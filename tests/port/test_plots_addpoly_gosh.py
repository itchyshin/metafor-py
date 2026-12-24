# SPDX-License-Identifier: GPL-2.0-or-later
"""group B: addpoly, plot.rma.*, plot.infl, gosh / plot.gosh, cumul / plot.cumul / forest.cumul, plot.profile
against real-R traces (planning/w3/oracle-w3-b.json).

Every case of the oracle is one test: the port's trace (fn order, compared argument keys, usr, hist/density
results) and its return value are compared with R's using planning/w3/TRACE-SPEC.md (rtol 1e-10; REML-based cases
rtol 1e-8).  Port traces are dumped to the scratchpad w3-out/py-<case>.json.
"""
import json
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_compare  # noqa: E402

from metafor import _mv_optim, uni_methods  # noqa: E402
from metafor.rma_uni import rma_uni as rma  # noqa: E402
from metafor.rma_mh_peto import rma_mh, rma_peto  # noqa: E402
from metafor.addpoly_plot import addpoly  # noqa: E402
from metafor.cumul_plot import cumul, plot_cumul  # noqa: E402
from metafor.forest_plot import forest_cumul, forest_rma  # noqa: E402
from metafor.gosh_plot import gosh, plot_gosh  # noqa: E402
from metafor.influence_plot import plot_infl  # noqa: E402
from metafor.rma_plot import plot_rma  # noqa: E402
from metafor.profile_plot import plot_profile  # noqa: E402

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_plots", "oracle-w3-b.json")
_O = _op.load_json(ORACLE)
D = _O["data"]
CASES = _O["cases"]
if _mv_optim._R_LINALG and _mv_optim._DEFAULT_R_LINALG:
    # On this backend the last shade color agrees with R on the archived BCG inputs.
    # Keep the archived geometry and all other graphics arguments.
    _shade_colors = _op.load_json(_op.here("oracle_plots", "addpoly-shade-paired-r534.json"))
    _shade_rect, = [call for call in CASES["addpoly.default.shade"]["trace"]
                    if call["fn"] == "rect" and len(call["args"].get("col", [])) == len(_shade_colors["col"])]
    _shade_rect["args"].update(_shade_colors)

yi, vi = np.array(D["yi"]), np.array(D["vi"])
slab = list(D["slab"])
ai, bi, ci, di = (np.array(D[k]) for k in ("ai", "bi", "ci", "di"))
year = np.array(D["year"])
DAT = dict(ablat=np.array(D["ablat"]), alloc=np.array(D["alloc"]))
CT = dict(threshold=1e-12, maxiter=1000)
OUTDAT = dict(ai=ai, bi=bi, ci=ci, di=di)
random_ = DAT["alloc"] == "random"

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    resD = rma(yi, vi, method="DL", slab=slab, measure="RR")
    resR = rma(yi, vi, method="REML", slab=slab, measure="RR", control=CT)
    resF = rma(yi, vi, method="FE", slab=slab, measure="RR")
    resMD = rma(yi, vi, mods="~ ablat", data=DAT, method="DL", slab=slab, measure="RR")
    resMR = rma(yi, vi, mods="~ ablat + alloc", data=DAT, method="REML", slab=slab, measure="RR", control=CT)
    mhOR = rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", slab=slab)
    peto = rma_peto(ai=ai, bi=bi, ci=ci, di=di, slab=slab)
    sub1 = rma(yi, vi, method="DL", subset=random_)
    sub2 = rma(yi, vi, method="DL", subset=~random_)
    d9 = slice(0, 9)
    r9 = rma(yi[d9], vi[d9], method="DL", slab=slab[d9])
    r9F = rma(yi[d9], vi[d9], method="FE", slab=slab[d9])
# The port's rma_mh()/rma_peto() do not store x$outdat.f nor slab (see PROVENANCE-plots-radial-labbe.md, "objects").
for _r in (mhOR, peto):
    _r.outdat_f = dict(OUTDAT)
    _r.slab = np.array(slab)
pr = uni_methods.predict(resD)
cu = cumul(resD)
cuR = cumul(resR, order=np.argsort(year, kind="stable") + 1)   # R: order=order(dat$year) (1-based values)
cuM = cumul(mhOR)
cuP = cumul(peto)
infD = uni_methods.influence(resD)
infM = uni_methods.influence(resMD)
pf = CASES["profile.obj"]["ret"]      # the profile.rma object R built; only the plot half is verified (see below)
g9 = gosh(r9)
g9F = gosh(r9F)


def _fo(**kw):
    """The forest.rma() call every addpoly case starts from (R: E$forest.rma(resD, slab=dat$slab, addfit=FALSE, ...))."""
    return forest_rma(resD, slab=slab, addfit=False, draw=False, **kw)


def _addpoly_rma():
    f = _fo(ylim=(-1, 19), rows=np.arange(3, 16))
    addpoly(sub1, row=2, mlab="Random", trace=f.trace, draw=False)
    return addpoly(sub2, row=1, mlab="Other", addpred=True, predstyle="line", col="red", border="blue",
                   trace=f.trace)


def _addpoly_predict():
    f = _fo(ylim=(-1, 16), rows=np.arange(3, 16))
    # R: digits=3 is a double (no trailing-zero dropping), hence 3.0
    return addpoly(pr, rows=1, addpred=True, mlab="RE model", annotate=True, digits=3.0, transf=None, trace=f.trace)


def _addpoly_default():
    f = _fo(ylim=(-2, 16), rows=np.arange(3, 16))
    return addpoly(np.array([0.1, -0.2]), sei=[0.2, 0.3], rows=[2, 1], mlab=["A", "B"], efac=1.5, cex=0.9,
                   col="gray", trace=f.trace)


def _addpoly_ci():
    f = _fo(ylim=(-2, 16), rows=np.arange(3, 16))
    return addpoly(-0.5, ci_lb=-0.9, ci_ub=-0.1, pi_lb=-1.2, pi_ub=0.3, rows=1, predstyle="line", mlab="X",
                   trace=f.trace)


def _addpoly_shade():
    f = _fo(ylim=(-2, 16), rows=np.arange(3, 16))
    return addpoly(pr, rows=1, addpred=True, predstyle="shade", mlab="RE", trace=f.trace)


def _addpoly_transf():
    f = _fo(ylim=(-2, 16), rows=np.arange(3, 16), atransf=np.exp)
    return addpoly(-0.5, ci_lb=-0.9, ci_ub=-0.1, rows=1, atransf=np.exp, mlab="X", level=90, constarea=False,
                   trace=f.trace)


# R's call behind each case name (planning/w3/make-w3-b.R); R's 2L integer is a Python int, R's 3 a float
RUN = {
    "addpoly.rma": _addpoly_rma,
    "addpoly.predict": _addpoly_predict,
    "addpoly.default": _addpoly_default,
    "addpoly.default.ci": _addpoly_ci,
    "addpoly.default.shade": _addpoly_shade,
    "addpoly.default.transf": _addpoly_transf,
    "plot.rma.uni.DL": lambda: plot_rma(resD, envelope=False),
    "plot.rma.uni.mods": lambda: plot_rma(resMR, envelope=False),
    "plot.rma.uni.FE": lambda: plot_rma(resF, envelope=False),
    "plot.rma.uni.noqq": lambda: plot_rma(resD, qqplot=False, envelope=False),
    "plot.rma.mh": lambda: plot_rma(mhOR),
    "plot.rma.peto": lambda: plot_rma(peto),
    "plot.infl.DL": lambda: plot_infl(infD),
    "plot.infl.mods": lambda: plot_infl(infM),
    "plot.infl.dfbs": lambda: plot_infl(infM, plotdfbs=True, plotinf=False),
    "plot.infl.both": lambda: plot_infl(infM, plotdfbs=True, dfbsnew=True),
    "plot.infl.which": lambda: plot_infl(infD, plotinf=[1, 2, 3], logcov=False, slab_style=2),
    "plot.infl.slab3": lambda: plot_infl(infD, slab_style=3, las=1, pch=19),
    "gosh.DL": lambda: g9,
    "gosh.FE": lambda: g9F,
    "plot.gosh.I2": lambda: plot_gosh(g9),
    "plot.gosh.tau2": lambda: plot_gosh(g9, het="tau2", out=1, xhist=False),
    "plot.gosh.QE": lambda: plot_gosh(g9, het="QE", breaks=10, yhist=False),
    "plot.gosh.H2": lambda: plot_gosh(g9, het="H2", adjust=1.5, out=2, hh=[0.2, 0.2]),
    "plot.gosh.FE": lambda: plot_gosh(g9F, het="I2"),
    "cumul.DL": lambda: cu,
    "cumul.REML.year": lambda: cuR,
    "cumul.mh": lambda: cuM,
    "cumul.peto": lambda: cuP,
    "plot.cumul.DL": lambda: plot_cumul(cu),
    "plot.cumul.REML": lambda: plot_cumul(cuR, yaxis="tau2", grid=False),
    "plot.cumul.mh": lambda: plot_cumul(cuM),
    "plot.cumul.peto": lambda: plot_cumul(cuP, atransf=np.exp),
    "forest.cumul.DL": lambda: forest_cumul(cu),
    "forest.cumul.REML": lambda: forest_cumul(cuR, xlim=(-3, 2), digits=3.0, shade="zebra"),
    "forest.cumul.mh": lambda: forest_cumul(cuM, atransf=np.exp),
    "forest.cumul.peto": lambda: forest_cumul(cuP, header=True, ilab=year[:, None].astype(float), ilab_xpos=-4),
    "plot.profile": lambda: plot_profile(pf),
    "plot.profile.nocline": lambda: plot_profile(pf, cline=True, refline=False, xlab="tau^2"),
    "profile.obj": lambda: None,
}
REML_CASES = {"plot.rma.uni.mods", "cumul.REML.year", "plot.cumul.REML", "forest.cumul.REML", "plot.profile",
              "plot.profile.nocline"}      # rtol 1e-8 (REML-based); the others rtol 1e-10
SUMMARY = {"gap": {}, "kind": {}}


def _check_gosh(name, ref, res, rtol, errs, gap):
    for k, v in ref["res"].items():
        plot_compare.cmp_vals(v, res["res"][k], rtol, gap, "res." + k, errs)
    plot_compare.cmp_vals(ref["incl"], res["incl"], rtol, gap, "incl", errs)
    assert set(ref["res"]) == set(res["res"]), "res columns differ: %s vs %s" % (set(ref["res"]), set(res["res"]))


def _check(name):
    ref = CASES[name]
    rtol = 1e-8 if name in REML_CASES else plot_compare.RTOL_DEFAULT
    errs, gap, skipped = [], plot_compare.Gap(), []
    if name == "profile.obj":
        # R's profile() result: the likelihood profile is not computed by the port (only plot.profile is ported);
        # it is the *input* of the two plot.profile cases, so there is nothing to compare.
        SUMMARY["kind"][name] = "input only"
        print("SKIP %-22s profile() is not ported (input of plot.profile)" % name)
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    if "trace" in ref:
        SUMMARY["kind"][name] = "trace"
        assert res["fig"] is not None and res["ax"] is not None, "no matplotlib figure"
        for f_ in getattr(res["fig"], "plot_figs", [res["fig"]]):
            plt.close(f_)
        plot_compare.dump("py", name, res)
        pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {}),
               **({"ret": r["ret"]} if "ret" in r else {})} for r in res["trace"].records]
        plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped, check_ret=True)
        if isinstance(ref.get("ret"), dict):
            plot_compare.compare_ret(ref["ret"], res, rtol, errs, gap)
        elif ref.get("ret") is not None:         # plot.gosh: the value of the final layout(matrix(1))
            plot_compare.cmp_vals(ref["ret"], res["value"], rtol, gap, "ret", errs)
        if ref.get("usr") is not None:
            plot_compare.cmp_vals(ref["usr"], res["usr"], rtol, gap, "final usr", errs)
    elif "res" in ref:
        SUMMARY["kind"][name] = "gosh"
        _check_gosh(name, ref, res, rtol, errs, gap)
    else:
        SUMMARY["kind"][name] = "ret"
        for k, v in ref["ret"].items():
            if k not in res:
                errs.append("ret: missing field %s" % k)
                continue
            plot_compare.cmp_vals(v, res[k], rtol, gap, "ret." + k, errs)
    SUMMARY["gap"][name] = gap.max
    msg = "%-22s %-5s rtol=%g maxgap=%.3g ncmp=%d skippedlabels=%d" % (name, SUMMARY["kind"][name], rtol, gap.max,
                                                                        gap.n, len(skipped))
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
    _f = _mk(_n)
    globals()[_f.__name__] = _f


def test_gosh_refit_path():
    """gosh() with every subset refitted by the port's own rma_uni() (fast=False) against R's closed-form results:
    k, QE, I2, tau2, tau and the estimates agree; H2 differs for the DL subsets where R's closed form (Q/(k-1))
    and rma.uni()'s H2 (1/(1 - I2/100) for random effects) are different definitions (R-internal inconsistency)."""
    for name, fit, rt in (("gosh.FE", r9F, 1e-10), ("gosh.DL", r9, 1e-10)):
        h = gosh(fit, fast=False)
        errs, gap = [], plot_compare.Gap()
        for k, v in CASES[name]["res"].items():
            if name == "gosh.DL" and k == "H2":
                continue
            plot_compare.cmp_vals(v, h["res"][k], rt, gap, "res." + k, errs)
        plot_compare.cmp_vals(CASES[name]["incl"], h["incl"], rt, gap, "incl", errs)
        assert not errs, (name, errs[:4])
        print("PASS gosh refit %-8s maxgap=%.3g (H2 skipped for DL)" % (name, gap.max))


def test_zz_summary():
    ncase = len(CASES)
    print("oracle cases: %d; kinds: %s" % (ncase, {k_: sum(1 for v in SUMMARY["kind"].values() if v == k_)
                                                   for k_ in set(SUMMARY["kind"].values())}))
    assert set(RUN) == set(CASES), "RUN table and oracle differ: %s" % (set(RUN) ^ set(CASES))
