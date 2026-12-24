# SPDX-License-Identifier: GPL-2.0-or-later
"""regplot, labbe, llplot and funnel.default argument branches (moderator selection by name/position/grep, shade/lcol/lty/lwd forms,
label forms, NA rows, a custom predict object, plim/llim/olim/xlim/ylim/legend forms, to/add/flip, count and length checks, level
and measure errors) and the errors R raises, against real-R traces: oracle_plots/oracle-cov-plots3.json.gz, made by
data/make_cov_plots3_oracle.R with metafor 5.3-4 (R 4.6.0).  Comparison as in test_cov_forest.py (rtol 1e-10; llplot OR 1e-9)."""
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_compare  # noqa: E402
import oracle_paths as _op  # noqa: E402
import test_plots_radial_labbe as A  # noqa: E402  (fits on the BCG data)
import test_plots_forest_funnel as W  # noqa: E402
from metafor import uni_methods  # noqa: E402
from metafor.funnel_plot import funnel_default  # noqa: E402
from metafor.labbe_plot import labbe  # noqa: E402
from metafor.likelihood_plot import llplot  # noqa: E402
from metafor.regression_plot import regplot  # noqa: E402
from metafor.rma_uni import rma_uni as rma  # noqa: E402

CASES = _op.load_json(_op.here("oracle_plots", "oracle-cov-plots3.json"))["cases"]
yi, vi, slab, ablat = W.yi, W.vi, W.slab, W.ablat
ai, bi, ci, di = A.ai, A.bi, A.ci, A.di
resMD, resRR, resOR, mhOR, peto = W.resMD, A.resRR, A.resOR, A.mhOR, A.peto
EXP = np.exp
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    yi2 = yi.copy()
    yi2[2] = np.nan
    resNA = rma(yi2, vi, mods="~ ablat", data=dict(ablat=ablat), method="DL", slab=slab, measure="RR")
    resRRmod = rma(ai=ai, bi=bi, ci=ci, di=di, measure="RR", mods="~ ablat", data=dict(ablat=ablat), method="DL", slab=slab)


def R(x, **kw):
    return regplot(x, draw=False, **kw)


_labbe = labbe


def labbe(*a, **kw):          # noqa: F811  (draw=False for every call)
    return _labbe(*a, draw=False, **kw)


_llplot = llplot


def llplot(*a, **kw):         # noqa: F811
    return _llplot(*a, draw=False, **kw)


RUN = {
    "reg.mod.idx": lambda: R(resMD, mod=2),
    "reg.mod.grep": lambda: R(resMD, mod="abl", grep=True),
    "reg.mod.vec": lambda: R(resMD, mod=["ablat", "year"]),
    "reg.mod.9": lambda: R(resMD, mod=9),
    "reg.mod0": lambda: R(resMD, mod=0),
    "reg.mod.nogrep": lambda: R(resMD, mod="abl"),
    "reg.grid.chr": lambda: R(resMD, mod="ablat", grid="gray90"),
    "reg.shade.1": lambda: R(resMD, mod="ablat", pi=True, shade="gray80"),
    "reg.shade.2": lambda: R(resMD, mod="ablat", pi=True, shade=["gray80", "gray90"]),
    "reg.lcol2": lambda: R(resMD, mod="ablat", pi=True, lcol=["red", "blue"], lty=["solid", "dashed"], lwd=[2, 1]),
    "reg.lcol3": lambda: R(resMD, mod="ablat", pi=True, lcol=["red", "blue", "green"], lty=["solid", "dashed", "dotted"], lwd=[2, 1, 3]),
    "reg.psize.err": lambda: R(resMD, mod="ablat", psize="oops"),
    "reg.label.all": lambda: R(resMD, mod="ablat", label="all"),
    "reg.label.piout": lambda: R(resMD, mod="ablat", label="piout", pi=True),
    "reg.label.err": lambda: R(resMD, mod="ablat", label="oops"),
    "reg.label.lgl": lambda: R(resMD, mod="ablat", label=np.resize([True, False], 13)),
    "reg.label.lgllen": lambda: R(resMD, mod="ablat", label=[True, False]),
    "reg.na": lambda: R(resNA, mod="ablat"),
    "reg.na.label": lambda: R(resNA, mod="ablat", label="all"),
    "reg.pred.obj": lambda: R(resMD, mod="ablat", pred=uni_methods.predict(resMD, newmods=np.linspace(10, 50, 20))),
    "reg.predlim3": lambda: R(resMD, mod="ablat", predlim=(1, 2, 3)),
    "reg.olim1": lambda: R(resMD, mod="ablat", olim=[1]),
    "reg.xlim1": lambda: R(resMD, mod="ablat", xlim=[1]),
    "reg.ylim1": lambda: R(resMD, mod="ablat", ylim=[1]),
    "reg.plim1": lambda: R(resMD, mod="ablat", psize="seinv", plim=[1]),
    "reg.plim3": lambda: R(resMD, mod="ablat", psize="seinv", plim=(0.5, 2, 4)),
    "reg.plimNA": lambda: R(resMD, mod="ablat", psize="seinv", plim=(np.nan, 2)),
    "reg.plimNA2": lambda: R(resMD, mod="ablat", psize="seinv", plim=(0.5, np.nan)),
    "reg.xlab.empty": lambda: R(resMD, mod="ablat", xlab=""),
    "reg.legend.chr": lambda: R(resMD, mod="ablat", pi=True, legend="topleft"),
    "reg.legend.list": lambda: R(resMD, mod="ablat", pi=True, legend={"x": "topleft", "cex": 0.8}),
    "reg.legend.num": lambda: R(resMD, mod="ablat", pi=True, legend=1),
    "reg.offset1": lambda: R(resMD, mod="ablat", label=3, offset=[0.3]),
    "reg.transf.both": lambda: R(resMD, mod="ablat", transf=EXP, atransf=EXP),
    "lab.to.none": lambda: labbe(resRR, to="none"),
    "lab.to.if0": lambda: labbe(resRR, to="if0all", add=0.25),
    "lab.to.bad": lambda: labbe(resRR, to="oops"),
    "lab.lty1": lambda: labbe(resRR, lty="dashed"),
    "lab.pi.chr": lambda: labbe(resRR, pi="red"),
    "lab.pi": lambda: labbe(resRR, pi=True),
    "lab.grid.chr": lambda: labbe(resRR, grid="gray85"),
    "lab.col.len": lambda: labbe(resRR, col=["red", "blue"]),
    "lab.bg.len": lambda: labbe(resRR, bg=["red", "blue"]),
    "lab.col.vec": lambda: labbe(resRR, col=np.resize(["red", "blue"], 13).tolist(), bg=np.resize(["yellow", "gray"], 13).tolist(), pch=21),
    "lab.flip": lambda: labbe(resRR, flip=True),
    "lab.plim1": lambda: labbe(resRR, plim=[1]),
    "lab.plim3": lambda: labbe(resRR, plim=(0.5, 2, 4), psize=np.linspace(1, 3, 13)),
    "lab.plimNA": lambda: labbe(resRR, plim=(np.nan, 2)),
    "lab.plimNA2": lambda: labbe(resRR, plim=(0.5, np.nan)),
    "lab.llim3": lambda: labbe(resRR, llim=(1, 2, 3)),
    "lab.legend.chr": lambda: labbe(resRR, ci=True, legend="topleft"),
    "lab.legend.list": lambda: labbe(resRR, ci=True, legend={"x": "topleft", "cex": 0.8}),
    "lab.legend.num": lambda: labbe(resRR, ci=True, legend=1),
    "lab.FE.mods": lambda: labbe(resRRmod),
    "lab.peto": lambda: labbe(peto),
    "lab.mh": lambda: labbe(mhOR),
    "ll.measure.null": lambda: llplot(yi=yi, vi=vi),
    "ll.subset": lambda: llplot(measure="GEN", yi=yi, vi=vi, subset=[1, 2, 3, 4, 5, 6]),
    "ll.len": lambda: llplot(measure="GEN", yi=yi, vi=vi[:5]),
    "ll.n1i.err": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, n1i=ai + bi + 1),
    "ll.n2i.err": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, n2i=ci + di + 1),
    "ll.OR.missing": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci),
    "ll.OR.aigt": lambda: llplot(measure="OR", ai=ai, n1i=bi, ci=ci, n2i=di),
    "ll.OR.neg": lambda: llplot(measure="OR", ai=np.r_[-1, ai[1:]], bi=bi, ci=ci, di=di),
    "ll.OR.sub": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, subset=[1, 2, 3, 4, 5, 6], xvals=40),
    "ll.GEN.na": lambda: llplot(measure="GEN", yi=np.r_[yi[:2], np.nan, yi[3:]], vi=vi),
    "ll.GEN.level": lambda: llplot(measure="GEN", yi=yi, vi=vi, level=95, refline=-0.5, lty=["solid", "dashed"], lwd=[1, 2], col=["red", "blue"], scale=False),
    "ll.GEN.noyi": lambda: llplot(measure="GEN", yi=yi, vi=vi, addyi=False, addvi=False),
    "ll.OR.onlyo1": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, onlyo1=True, xvals=60),
    "ll.k0": lambda: llplot(measure="GEN", yi=np.array([]), vi=np.array([])),
    "fd.yaxis.bad": lambda: funnel_default(yi, vi, yaxis="oops", measure="RR", draw=False),
    "fd.levelNA": lambda: funnel_default(yi, vi, level=np.nan, measure="RR", draw=False),
    "fd.refline.NA": lambda: funnel_default(yi, vi, refline=np.nan, measure="RR", draw=False),
    "fd.ni": lambda: funnel_default(yi, vi, ni=ai + bi + ci + di, yaxis="ni", measure="RR", draw=False),
    "fd.ni.len": lambda: funnel_default(yi, vi, ni=[1, 2, 3, 4, 5], yaxis="ni", measure="RR", draw=False),
    "fd.vi.len": lambda: funnel_default(yi, vi[:5], measure="RR", draw=False),
    "fd.slab.len": lambda: funnel_default(yi, vi, slab=[1, 2, 3, 4, 5], label=True, measure="RR", draw=False),
    "fd.sub.num": lambda: funnel_default(yi, vi, subset=[1, 3, 5, 7, 9, 11], measure="RR", draw=False),
    "fd.na": lambda: funnel_default(np.r_[yi[:2], np.nan, yi[3:]], vi, label="all", draw=False),
    "fd.few": lambda: funnel_default(yi[:1], vi[:1], measure="RR", draw=False),
    "fd.wi": lambda: funnel_default(yi, vi, yaxis="wi", measure="RR", draw=False),
    "fd.wi.vi0": lambda: funnel_default(yi, np.r_[0, vi[1:]], yaxis="wi", measure="RR", draw=False),
    "fd.sei": lambda: funnel_default(yi, sei=np.sqrt(vi), yaxis="seinv", measure="RR", draw=False),
}

# differences from R found by this oracle (reported, not fixed: src is not touched here); strict xfail
KNOWN_BUG = {
    "ll.subset": "llplot(measure='GEN', subset=): R 5.3-4 stops with \"object 'id0' not found\" (a bug in R); the port draws the plot",
    "ll.OR.sub": "llplot(measure='OR', subset=1:6): the plot limits differ from R's (xlim upper 1.386 in R, 1.175 in the port)",
}


def _check(name):
    ref = CASES[name]
    if "error" in ref:
        with pytest.raises(Exception):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    plt.close("all")
    trace = res["trace"] if isinstance(res, dict) else res.trace
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})} for r in trace.records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    rtol = 1e-9 if name.startswith("ll.") else plot_compare.RTOL_DEFAULT
    plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped)
    assert not errs, "; ".join(errs[:6])


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN_BUG)))
def test_plot_trace_equals_r(name):
    _check(name)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN_BUG")
@pytest.mark.parametrize("name", sorted(KNOWN_BUG))
def test_known_divergence_from_r(name):
    _check(name)


def test_every_oracle_case_has_a_port_call():
    assert set(CASES) == set(RUN), sorted(set(CASES) ^ set(RUN))
