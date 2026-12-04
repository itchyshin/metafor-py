# SPDX-License-Identifier: GPL-2.0-or-later
"""More forest plots against real-R traces: forest.rma, forest.default and forest.cumul.rma with argument
combinations the earlier oracles (test_plots_forest_funnel, test_plots_addpoly_gosh) do not reach: order= keys,
ilab/ilab.pos, vector psize/pch/width/header/digits/efac/lty, transf and atransf with at, predstyle with transf or
a moderator model, NA labels and effects, rows/ylim, top/textpos/rowadj, subset.

Oracle: oracle_plots/oracle-cov-forest.json.gz, made by data/make_cov_forest_oracle.R with metafor 5.3-4 (R 4.6.0),
which records every graphics primitive; each case compares the port's trace (function order, compared argument keys,
usr) and return value with R's (rtol 1e-10; REML-based cases 1e-8), as in test_plots_forest_funnel.py.
"""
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
import test_plots_forest_funnel as W  # noqa: E402  (its fits: resD, resR, resMD, data)
from metafor.cumul_plot import cumul  # noqa: E402
from metafor.forest_plot import forest_cumul, forest_default, forest_rma  # noqa: E402

_O = _op.load_json(_op.here("oracle_plots", "oracle-cov-forest.json"))
CASES = _O["cases"]
resD, resR, resMD = W.resD, W.resR, W.resMD
yi, vi, slab, year = W.yi, W.vi, W.slab, W.year
tpos, cpos = W.tpos, W.cpos
n = len(yi)
cu = cumul(resD)
cuR = cumul(resR, order=np.argsort(year, kind="stable") + 1)
ci1, ci2 = yi - 1.96 * np.sqrt(vi), yi + 1.96 * np.sqrt(vi)
EXP = np.exp


def F(x, **kw):
    return forest_rma(x, draw=False, **kw)


def FD(*a, **kw):
    return forest_default(*a, measure="RR", draw=False, **kw)


def FC(x, **kw):
    return forest_cumul(x, draw=False, **kw)


RUN = {
    "rma.mods.ilab.pos": lambda: F(resD, ilab=np.c_[tpos, cpos].astype(float), ilab_lab=["T", "C"], ilab_xpos=[-7, -5],
                                   ilab_pos=[2, 4], xlim=(-10, 5)),
    "rma.order.obs": lambda: F(resD, order="obs"),
    "rma.order.abs": lambda: F(resD, order="abs.resid"),
    "rma.order.resid": lambda: F(resD, order="resid"),
    "rma.order.fit": lambda: F(resD, order="fit"),
    "rma.order.rstd": lambda: F(resD, order="rstandard"),
    "rma.order.vi": lambda: F(resD, order="vi"),
    "rma.psize.vec": lambda: F(resD, psize=np.linspace(0.5, 2, 13), pch=np.resize([15, 16, 17], 13), cex=0.9),
    "rma.colout": lambda: F(resD, colout="red", col="gray40", colci="blue", colshade="yellow", shade="zebra2"),
    "rma.header.vec": lambda: F(resD, header=["Study", "RR [95% CI]"]),
    "rma.width": lambda: F(resD, width=[8, 6, 6], digits=(2.0, 3.0)),
    "rma.digits3": lambda: F(resD, digits=(1.0, 2.0, 3.0)),
    "rma.xlab": lambda: F(resD, xlab="Log risk ratio", cex_lab=1.2, cex_axis=0.8, fonts=["sans", "mono"]),
    "rma.refline.NA": lambda: F(resD, refline=np.nan, level=99),
    "rma.efac3": lambda: F(resD, efac=(1, 0.5, 1.5)),
    "rma.ylim": lambda: F(resD, ylim=(-2, 18), xlim=(-5, 4), at=[-3, -1.5, 0, 1.5], steps=4),
    "rma.top.annot": lambda: F(resD, annotate=False, top=2, ilab=year[:, None].astype(float), ilab_xpos=-4, xlim=(-8, 4)),
    "rma.transf.pred": lambda: F(resR, transf=EXP, addpred=True, predstyle="shade", predlim=(-2.5, 1.5)),
    "rma.pred.dist.atransf": lambda: F(resR, addpred=True, predstyle="dist", atransf=EXP, at=np.log([0.1, 0.5, 1, 2])),
    "rma.pred.bar.level": lambda: F(resR, addpred=True, predstyle="bar", level=90, mlab="RE"),
    "rma.showweights.d": lambda: F(resD, showweights=True, digits=(2.0, 1.0), annotate=True, header="Trial"),
    "rma.lty3": lambda: F(resD, lty=["solid", "dotted", "dashed"], shade=True, border="orange"),
    "rma.slab.NA": lambda: F(resD, slab=[np.nan] + ["S %d" % i for i in range(2, 14)]),
    "rma.addfit.F.mods": lambda: F(resMD, addfit=False),
    "rma.cexpar": lambda: F(resD, cex=0.7, cex_lab=1, cex_axis=0.9),
    "def.cilbub.transf": lambda: FD(yi, ci_lb=ci1, ci_ub=ci2, slab=slab, transf=EXP),
    "def.level90": lambda: FD(yi, vi, slab=slab, level=90, header=["Study", "Effect"]),
    "def.rows": lambda: FD(yi, vi, slab=slab, rows=[15, 14, 13, 12, 11, 9, 8, 7, 6, 5, 3, 2, 0], ylim=(-2, 17)),
    "def.psize.vec": lambda: FD(yi, vi, slab=slab, psize=np.linspace(0.5, 2, 13), pch=np.resize([15, 16], 13),
                                col="darkred", colci="blue"),
    "def.order.prec": lambda: FD(yi, vi, slab=slab, order="prec", showweights=True, digits=(2.0, 1.0)),
    "def.order.yi": lambda: FD(yi, vi, slab=slab, order="yi", annotate=False),
    "def.order.est": lambda: FD(yi, vi, slab=slab, order="est"),
    "def.order.vi": lambda: FD(yi, vi, slab=slab, order="vi"),
    "def.ilab.pos": lambda: FD(yi, vi, slab=slab, ilab=np.c_[tpos, cpos].astype(float), ilab_lab=["T", "C"],
                               ilab_xpos=[-6, -4], ilab_pos=[2, 4], xlim=(-9, 5)),
    "def.atransf.at": lambda: FD(yi, vi, slab=slab, atransf=EXP, at=np.log([0.1, 0.5, 1, 2]), xlim=(-6, 4), alim=(-3, 1)),
    "def.shade.T": lambda: FD(yi, vi, slab=slab, shade=True, colshade="lightblue", lty=["solid", "dashed", "dotted"]),
    "def.cex": lambda: FD(yi, vi, slab=slab, cex=0.7, cex_lab=0.9, cex_axis=0.8, fonts=["serif", "mono"], xlab="Effect",
                          width=[7, 5, 5]),
    "def.refline": lambda: FD(yi, vi, slab=slab, refline=-0.7, efac=(1, 2, 3), plim=(0.3, 2), steps=3),
    "def.NA.yi": lambda: FD(np.where(np.arange(n) == 2, np.nan, yi), vi, slab=slab),
    "def.noslab": lambda: FD(yi, vi),
    "def.sei.ci": lambda: FD(yi, sei=np.sqrt(vi), slab=slab, level=99, digits=3.0, olim=(-3, 1)),
    "def.subset.order": lambda: FD(yi, vi, slab=slab, subset=W.ablat > 20, order="yi"),
    "def.top": lambda: FD(yi, vi, slab=slab, top=2, rowadj=(0, 0.1, 0), textpos=(-9, 5), xlim=(-9, 5)),
    "cum.transf": lambda: FC(cu, transf=EXP),
    "cum.atransf.at": lambda: FC(cu, atransf=EXP, at=np.log([0.25, 0.5, 1]), xlim=(-3, 1.5)),
    "cum.ilab.pos": lambda: FC(cuR, ilab=year[:, None].astype(float), ilab_lab="Year", ilab_xpos=-3.5, ilab_pos=2,
                               xlim=(-5, 2)),
    "cum.rows": lambda: FC(cu, rows=[15, 14, 13, 12, 11, 9, 8, 7, 6, 5, 3, 2, 0], ylim=(-2, 17), annotate=False),
    "cum.psize": lambda: FC(cu, psize=1.5, pch=19, col="red", colci="gray30", cex=0.8, shade=True, colshade="gray90"),
    "cum.digits": lambda: FC(cuR, digits=(2.0, 3.0), steps=3, alim=(-2, 0), header=["Trial", "RR"], xlab="cumulative"),
    "cum.textpos": lambda: FC(cu, textpos=(-5, 3), efac=2, refline=-0.5, width=6, lty=["solid", "dotted"]),
}
yiNA = yi.copy()
yiNA[[1, 8]] = np.nan
mv = W.mv
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    resNA = W.rma(yiNA, vi, method="DL", slab=slab, measure="RR")


RUN.update({
    "rma2.annosym3": lambda: F(resD, annosym=[" (", " to ", ")"]),
    "rma2.annosym4": lambda: F(resD, annosym=["[", "; ", "]", "~"]),
    "rma2.annosym5": lambda: F(resD, annosym=["<", "|", ">", "~", "_"]),
    "rma2.tabfig1": lambda: F(resD, tabfig=1),
    "rma2.tabfig2": lambda: F(resD, tabfig=2),
    "rma2.tabfig3": lambda: F(resD, tabfig=3),
    "rma2.xlabadj": lambda: F(resD, xlab="Effect", xlabadj=[0.2, 0.8]),
    "rma2.xlabadj1": lambda: F(resD, xlab="Effect", xlabadj=0.3),
    "rma2.col1": lambda: F(resD, col="firebrick"),
    "rma2.col3": lambda: F(resD, col=["red", "blue", "green"]),
    "rma2.lty1": lambda: F(resD, lty="dashed"),
    "rma2.lty2": lambda: F(resD, lty=["solid", "dotted"]),
    "rma2.rowadj1": lambda: F(resD, rowadj=0.2),
    "rma2.rowadj2": lambda: F(resD, rowadj=[0.1, 0.3]),
    "rma2.mv.rowsum": lambda: F(mv, showweights="rowsum"),
    "rma2.mv.diag": lambda: F(mv, showweights=True, addpred=True),
    "rma2.na.omit": lambda: F(resNA),
    "rma2.na.pass": lambda: F(W.rma(yiNA, vi, method="DL", slab=slab, measure="RR")),
    "rma2.plim.NA1": lambda: F(resD, plim=(np.nan, 2)),
    "rma2.plim.NA0": lambda: F(resD, plim=(0.5, np.nan)),
    "rma2.plim3a": lambda: F(resD, plim=(np.nan, 2, 0.8)),
    "rma2.plim3b": lambda: F(resD, plim=(0.5, np.nan, 1.2)),
    "rma2.rows.scalar": lambda: F(resD, rows=20),
    "rma2.order.rev": lambda: F(resD, order="rev"),
    "rma2.order.est": lambda: F(resD, order="est"),
    "rma2.shade.num": lambda: F(resD, shade=[2, 5, 8], colshade="gray88"),
    "rma2.shade.lgl": lambda: F(resD, shade=np.resize([True, False], 13)),
    "rma2.shade.zebra1": lambda: F(resD, shade="zebra1"),
    "rma2.shade.all": lambda: F(resD, shade="all"),
    "rma2.pred.line2": lambda: F(resR, addpred=True, predstyle="line2"),
    "rma2.pred.poly": lambda: F(resR, addpred=True, predstyle="polygon"),
    "rma2.pred.diam": lambda: F(resR, addpred=True, predstyle="diamond"),
    "rma2.pred.dist.tail": lambda: F(resR, addpred=True, predstyle="dist", predtail="upper"),
    "rma2.pred.dist.tail.lo": lambda: F(resR, addpred=True, predstyle="dist", predtail="lower"),
    "rma2.pred.type": lambda: F(resR, addpred=True, predtype="Riley"),
    "rma2.clim": lambda: F(resD, clim=(-2, 1)),
    "rma2.err.olim": lambda: F(resD, olim=1),
    "rma2.err.shade": lambda: F(resD, shade="blah"),
    "rma2.err.slab": lambda: F(resD, slab=list(range(1, 6))),
    "rma2.err.ilab": lambda: F(resD, ilab=np.arange(1.0, 6)),
    "rma2.err.rows": lambda: F(resD, rows=list(range(1, 6))),
    "rma2.err.predstyle": lambda: F(resD, predstyle="oops"),
    "rma2.err.transf2": lambda: F(resD, transf=EXP, atransf=EXP),
    "rma2.err.at.NA": lambda: F(resD, at=[0, np.nan]),
    "rma2.err.at.Inf": lambda: F(resD, at=[0, np.inf]),
    "rma2.err.annosym": lambda: F(resD, annosym=["a", "b"]),
    "rma2.err.order": lambda: F(resD, order="oops"),
    "rma2.err.plim": lambda: F(resD, plim=(1,)),
    "def2.err.rows": lambda: FD(yi, vi, rows=[1, 2, 3]),
    "def2.err.slab": lambda: FD(yi, vi, slab=[1, 2, 3]),
    "def2.err.transf2": lambda: FD(yi, vi, transf=EXP, atransf=EXP),
    "def2.err.ilab": lambda: FD(yi, vi, ilab=np.arange(1.0, 4)),
    "def2.err.order": lambda: FD(yi, vi, order="oops"),
    "def2.err.vi": lambda: FD(yi, vi[:5]),
    "def2.annosym": lambda: FD(yi, vi, slab=slab, annosym=["[", " ; ", "]", "-", " "], tabfig=2),
    "def2.na.pass": lambda: FD(yiNA, vi, slab=slab),
    "def2.plim.NA": lambda: FD(yi, vi, slab=slab, plim=(np.nan, 2)),
    "def2.plim3": lambda: FD(yi, vi, slab=slab, plim=(0.4, np.nan, 1.3)),
    "def2.rows.scalar": lambda: FD(yi, vi, slab=slab, rows=20),
    "def2.col3": lambda: FD(yi, vi, slab=slab, col=["red", "blue", "green"]),
    "def2.lty1": lambda: FD(yi, vi, slab=slab, lty="dashed", shade="zebra2"),
    "def2.shade.num": lambda: FD(yi, vi, slab=slab, shade=[3, 6]),
    "def2.order.rev": lambda: FD(yi, vi, slab=slab, order="rev"),
    "cum2.err.transf2": lambda: FC(cu, transf=EXP, atransf=EXP),
    "cum2.err.rows": lambda: FC(cu, rows=[1, 2, 3]),
    "cum2.err.ilab": lambda: FC(cu, ilab=np.arange(1.0, 4)),
    "cum2.annosym": lambda: FC(cu, annosym=["(", ";", ")"]),
    "cum2.tabfig": lambda: FC(cu, tabfig=3),
    "cum2.col": lambda: FC(cu, col=["red", "blue"], shade=True),
    "cum2.rows.scalar": lambda: FC(cu, rows=20),
    "cum2.olim": lambda: FC(cu, olim=(-2, 0.5), at=[-1.5, -0.5]),
    "cum2.ilab.multi": lambda: FC(cu, ilab=np.c_[tpos, cpos].astype(float), ilab_xpos=[-4, -3], ilab_lab=["a", "b"],
                                  xlim=(-6, 2)),
})
REML = {"rma.transf.pred", "rma.pred.dist.atransf", "rma.pred.bar.level", "cum.ilab.pos", "cum.digits"}


def _check(name):
    ref = CASES[name]
    rtol = 1e-8 if name in REML else plot_compare.RTOL_DEFAULT
    if "error" in ref:
        with pytest.raises(Exception):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    for f_ in getattr(res["fig"], "plot_figs", [res["fig"]]):
        plt.close(f_)
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {}),
           **({"ret": r["ret"]} if "ret" in r else {})} for r in res["trace"].records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped, atol=plot_compare.ATOL)
    if isinstance(ref.get("ret"), dict):
        plot_compare.compare_ret(ref["ret"], res, rtol, errs, gap, atol=plot_compare.ATOL)
    assert not errs, "; ".join(errs[:6])


# Real divergence found by this oracle (not fixed here, src is not touched): R's forest.cumul.rma() honours tabfig
# (tabular-figure annotation symbols, as forest.rma does); the port's forest_cumul() discards it (forest_plot.py line ~1409).
KNOWN_BUG = {"cum2.tabfig"}


@pytest.mark.parametrize("name", sorted(set(CASES) - KNOWN_BUG))
def test_forest_trace_equals_r(name):
    _check(name)


@pytest.mark.xfail(strict=True, reason="forest_cumul() ignores tabfig, R's forest.cumul.rma() applies it")
def test_forest_cumul_tabfig_equals_r():
    _check("cum2.tabfig")


def test_every_oracle_case_has_a_port_call():
    assert set(CASES) == set(RUN)
