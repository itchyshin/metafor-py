# SPDX-License-Identifier: GPL-2.0-or-later
"""radial, labbe, baujat, qqnorm, llplot, plot_cumul and plot_infl with argument combinations the earlier oracles do not
reach (axis limits, vector pch/psize/col, level/digits, add/to, flip, llim, symbol, label, yaxis options, plotinf/plotdfbs
subsets, slab style) and the errors R raises, against real-R traces: oracle_plots/oracle-cov-plots2.json.gz, made by
data/make_cov_plots2_oracle.R with metafor 5.3-4 (R 4.6.0).  Comparison as in test_cov_forest.py (rtol 1e-10)."""
import os
import platform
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
from metafor import uni_methods  # noqa: E402
from metafor.baujat_plot import baujat  # noqa: E402
from metafor.cumul_plot import cumul, plot_cumul  # noqa: E402
from metafor.influence_plot import plot_infl  # noqa: E402
from metafor.labbe_plot import labbe  # noqa: E402
from metafor.likelihood_plot import llplot  # noqa: E402
from metafor.qqnorm_plot import qqnorm  # noqa: E402
from metafor.radial_plot import radial  # noqa: E402

_O = _op.load_json(_op.here("oracle_plots", "oracle-cov-plots2.json"))
CASES = _O["cases"]
resD, resF, resMD, resRR, resOR, mhOR, peto = A.resD, A.resF, A.resMD, A.resRR, A.resOR, A.mhOR, A.peto
yi, vi, ai, bi, ci, di = A.yi, A.vi, A.ai, A.bi, A.ci, A.di
EXP = np.exp
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    cu, cuM = cumul(resD), cumul(mhOR)
    infD, infM = uni_methods.influence(resD), uni_methods.influence(resMD)

RUN = {
    "rad.zlim": lambda: radial(resD, xlim=(0, 30), zlim=(-4, 4), xlab="Precision", zlab="Std effect"),
    "rad.atz": lambda: radial(resD, atz=[-2, 0, 2], aty=[-1, -0.5, 0], steps=4),
    "rad.pch.vec": lambda: radial(resD, pch=np.resize([21, 22], 13), cex=0.8, cex_lab=1.1, cex_axis=0.9, lcol="red"),
    "rad.level": lambda: radial(resD, level=99, digits=2, arc_res=50),
    "rad.center.atransf": lambda: radial(resD, center=True, transf=EXP),
    "rad.FE.back": lambda: radial(resF, back="lightgray", level=90),
    "rad.mods.center": lambda: radial(resMD, center=True),
    "rad.err.pch": lambda: radial(resD, pch=[1, 2, 3]),
    "lab.xlim": lambda: labbe(resRR, xlim=(0, 0.2), ylim=(0, 0.2), xlab="Control", ylab="Treatment"),
    "lab.add": lambda: labbe(resRR, add=0.5, to="all"),
    "lab.add.only": lambda: labbe(resRR, add=(0.5, 0), to="only0"),
    "lab.pi.legend": lambda: labbe(resRR, pi=True, ci=True, legend=True, lty=["solid", "dashed", "dotted"]),
    "lab.psize": lambda: labbe(resRR, psize=np.linspace(0.5, 3, 13), pch=22, col="red", bg="yellow"),
    "lab.plim": lambda: labbe(resRR, plim=(0.8, 2.5), grid=True),
    "lab.llim": lambda: labbe(resRR, llim=(0, 0.8), lim=(0, 0.1)),
    "lab.addyi.F": lambda: labbe(resRR, addyi=False, addvi=False),
    "lab.OR.flip.transf": lambda: labbe(resOR, flip=True, transf=lambda x: x * 10),
    "lab.err.psize": lambda: labbe(resRR, psize=[1, 2, 3]),
    "lab.err.pch": lambda: labbe(resRR, pch=[1, 2, 3]),
    "lab.err.d": lambda: labbe(resD),
    "bau.xlim": lambda: baujat(resD, xlim=(0, 10), ylim=(0, 5), xlab="Q", ylab="Infl"),
    "bau.cex.symbol": lambda: baujat(resD, symbol=19, cex=1.2),
    "bau.symbol.slab": lambda: baujat(resMD, symbol="slab"),
    "bau.peto.grid": lambda: baujat(peto, grid=False),
    "bau.err.sym": lambda: baujat(resD, symbol="oops"),
    "qq.stud": lambda: qqnorm(resD, type="rstudent", envelope=False),
    "qq.pch.vec": lambda: qqnorm(resD, envelope=False, pch=np.resize([21, 22], 13), col="red", bg="yellow", grid=True),
    "qq.label.num": lambda: qqnorm(resD, envelope=False, label=3, offset=0.5),
    "qq.label.out": lambda: qqnorm(resMD, envelope=False, label="out", pos=2),
    "qq.lty": lambda: qqnorm(resD, envelope=False, lty=["dashed", "dotted"], xlim=(-2, 2), ylim=(-3, 3)),
    "ll.OR.xvals": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, xvals=50, lwd=2, col="blue"),
    "ll.GEN.sei": lambda: llplot(measure="GEN", yi=yi, sei=np.sqrt(vi), drop00=False),
    "ll.OR.ylim": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, xlim=(-3, 1), ylim=(0, 1), xlab="log OR",
                                 ylab="Lik"),
    "ll.OR.n1i": lambda: llplot(measure="OR", ai=ai, n1i=ai + bi, ci=ci, n2i=ci + di, scale=False),
    "ll.err.measure": lambda: llplot(measure="OOPS", yi=yi, vi=vi),
    "ll.err.vi": lambda: llplot(measure="GEN", yi=yi),
    "cum.tau2": lambda: plot_cumul(cu, yaxis="tau2"),
    "cum.I2.xlim": lambda: plot_cumul(cu, yaxis="I2", xlim=(0, 10), ylim=(0, 100)),
    "cum.H2": lambda: plot_cumul(cu, yaxis="H2", grid=False, lwd=2),
    "cum.tau": lambda: plot_cumul(cu, yaxis="tau", cex=1.1, pch=19, cols=["red", "blue"]),
    "cum.transf": lambda: plot_cumul(cu, transf=EXP, at=np.log([0.5, 0.7, 1]), digits=2),
    "cum.atransf": lambda: plot_cumul(cu, atransf=EXP, xlab="Trials", ylab="Cumulative RR"),
    "cum.mh.plain": lambda: plot_cumul(cuM),
    "cum.mh.transf": lambda: plot_cumul(cuM, atransf=EXP, grid=False),
    "cum.err.yaxis": lambda: plot_cumul(cu, yaxis="oops"),
    "inf.which": lambda: plot_infl(infM, plotinf=[1, 3, 5], layout=(2, 2)),
    "inf.dfbs.which": lambda: plot_infl(infM, plotinf=False, plotdfbs=[1, 2]),
    "inf.bg": lambda: plot_infl(infD, bg="gray", bg_infl="red", col_na="blue", pch=22),
    "inf.slab2.las": lambda: plot_infl(infM, slab_style=2, las=2, logcov=False),
    "inf.err.style": lambda: plot_infl(infD, slab_style=7),
}


# Differences from R found by this oracle (reported, not fixed: src is not touched here); strict xfail, so a fix turns it red.
KNOWN_BUG = {
    "lab.pi.legend": "labbe(pi=True, ci=True, legend=True): R's legend has 5 entries, the port's 4",
    "qq.label.out": "qqnorm(mods fit, label='out', pos=2): the plotted residuals differ from R's by up to 0.04 (cause not found)",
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
    for f_ in getattr(res["fig"], "plot_figs", [res["fig"]]):
        plt.close(f_)
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})}
          for r in res["trace"].records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    rtol = 1e-9 if name.startswith("ll.OR") else plot_compare.RTOL_DEFAULT   # BiasedUrn's own 1e-10 precision
    plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped)
    assert not errs, "; ".join(errs[:6])


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_COLORRAMP = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R on arm64 macOS, where colorRamp()'s interpolation (approx1) is one fused multiply-add; "
    "elsewhere a colour channel that sits on a rounding boundary differs by 1 (x86-64: segments.col R '#D70026' vs port '#D70027')"))


@pytest.mark.parametrize("name", [pytest.param(n, marks=_COLORRAMP) if n == "cum.tau" else n
                                  for n in sorted(set(CASES) - set(KNOWN_BUG))])
def test_plot_trace_equals_r(name):
    _check(name)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN_BUG")
@pytest.mark.parametrize("name", sorted(KNOWN_BUG))
def test_known_divergence_from_r(name):
    _check(name)


def test_every_oracle_case_has_a_port_call():
    assert set(CASES) == set(RUN)
