# SPDX-License-Identifier: GPL-2.0-or-later
"""More regplot and funnel plots against real-R traces: regplot with xlim/ylim/predlim/olim/at, vector pch/col/psize,
psize = "seinv"/"vinv", label = number/"ciout", per-line lcol/lwd/lty, legend, fixed, transf/atransf, a second moderator,
xvals; funnel of trimfill() results, vector shade/level/pch, label = number/"piout", refline/lty/hlines, legend lists,
type = "rstudent"; and the errors R raises for bad arguments (the port must raise too).

Oracle: oracle_plots/oracle-cov-plots.json.gz, made by data/make_cov_plots_oracle.R with metafor 5.3-4 (R 4.6.0) recording
every graphics primitive; comparison as in test_cov_forest.py (rtol 1e-10).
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
import test_plots_forest_funnel as W  # noqa: E402  (fits on the BCG data)
from metafor.funnel_plot import funnel_rma  # noqa: E402
from metafor.regression_plot import regplot  # noqa: E402
from metafor.rma_uni import rma_uni as rma  # noqa: E402
from metafor import trimfill  # noqa: E402

_O = _op.load_json(_op.here("oracle_plots", "oracle-cov-plots.json"))
CASES = _O["cases"]
yi, vi, slab, ablat, year = W.yi, W.vi, W.slab, W.ablat, W.year
EXP = np.exp
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    resD, resF, resMD = W.resD, W.resF, W.resMD
    resM2 = rma(yi, vi, mods="~ ablat + year", data=dict(ablat=ablat, year=year), method="DL", slab=slab, measure="RR")
    tfF = trimfill(resF)
    tfD = trimfill(resD)


def R(x, **kw):
    return regplot(x, draw=False, **kw)


def G(x, **kw):
    return funnel_rma(x, draw=False, **kw)


RUN = {
    "reg.xlim": lambda: R(resMD, mod="ablat", xlim=(0, 70), ylim=(-2, 1), xlab="Latitude", ylab="Log RR"),
    "reg.predlim": lambda: R(resMD, mod="ablat", predlim=(15, 45), olim=(-1.5, 0.5)),
    "reg.at": lambda: R(resMD, mod="ablat", at=[-1.5, -1, -0.5, 0, 0.5], digits=1),
    "reg.pch.vec": lambda: R(resMD, mod="ablat", pch=np.resize([21, 22], 13), col=np.resize(["red", "blue"], 13).tolist(),
                             bg="gray80"),
    "reg.psize.seinv": lambda: R(resMD, mod="ablat", psize="seinv", plim=(0.5, 2)),
    "reg.psize.vinv": lambda: R(resMD, mod="ablat", psize="vinv"),
    "reg.psize.vec": lambda: R(resMD, mod="ablat", psize=np.linspace(0.5, 2, 13)),
    "reg.slab": lambda: R(resMD, mod="ablat", slab=["S %d" % i for i in range(1, 14)], label=3),
    "reg.label.num": lambda: R(resMD, mod="ablat", label=[2, 5], offset=(0.5, 0.5), labsize=0.8),
    "reg.label.out": lambda: R(resMD, mod="ablat", label="ciout"),
    "reg.grid": lambda: R(resMD, mod="ablat", grid=True, refline=-0.5, lcol=["red", "blue", "green", "orange"],
                          lwd=[2, 1, 1, 1], lty=["solid", "dashed", "dotted", "dotdash"]),
    "reg.legend.full": lambda: R(resMD, mod="ablat", pi=True, ci=True, legend=True, shade=["gray90", "gray80"]),
    "reg.shade.F": lambda: R(resMD, mod="ablat", pi=True, shade=False, level=99),
    "reg.transf": lambda: R(resMD, mod="ablat", transf=EXP),
    "reg.atransf.at": lambda: R(resMD, mod="ablat", atransf=EXP, at=np.log([0.25, 0.5, 1, 2])),
    "reg.fixed": lambda: R(resMD, mod="ablat", fixed=True),
    "reg.mod2": lambda: R(resM2, mod="year", pi=True),
    "reg.mod2.num": lambda: R(resM2, mod=3),
    "reg.xvals.pi": lambda: R(resMD, mod="ablat", xvals=(10, 30, 50), pi=True, shade=False),
    "reg.noci.pi": lambda: R(resMD, mod="ablat", ci=False, pi=True),
    "reg.err.mod": lambda: R(resMD, mod="oops"),
    "reg.err.nomod": lambda: R(resD),
    "reg.err.psize": lambda: R(resMD, mod="ablat", psize=[1, 2, 3]),
    "reg.err.pch": lambda: R(resMD, mod="ablat", pch=[1, 2, 3]),
    "reg.err.slab": lambda: R(resMD, mod="ablat", slab=[1, 2, 3]),
    "fun.tf.F": lambda: G(tfF),
    "fun.tf.D": lambda: G(tfD, yaxis="vi"),
    "fun.tf.label": lambda: G(tfF, label="all", legend=True),
    "fun.tf.shade": lambda: G(tfF, back="gray95", shade=["white", "gray85"], level=[90, 95], hlines=np.nan, pch=[19, 1],
                              col=["black", "gray50"], bg=["black", "white"]),
    "fun.tf.atransf": lambda: G(tfD, atransf=EXP, at=np.log([0.25, 0.5, 1, 2]), digits=(2.0, 1.0)),
    "fun.slab": lambda: G(resD, slab=["S %d" % i for i in range(1, 14)], label=2, offset=0.2),
    "fun.label.out": lambda: G(resD, label="piout", level=[80, 90, 95]),
    "fun.refline": lambda: G(resD, refline=-0.5, lty=["solid", "dashed"], hlines="gray"),
    "fun.levels3": lambda: G(resD, level=[90, 95, 99], shade=["white", "gray80", "gray95"], legend=True),
    "fun.addtau2.legend": lambda: G(resD, addtau2=True, level=[90, 95], legend=dict(show="cis")),
    "fun.yaxis.wi": lambda: G(resMD, yaxis="wi", type="rstudent"),
    "fun.xlim.ylim": lambda: G(resD, xlim=(-3, 2), ylim=(0.8, 0.05), steps=3, at=[-2, -1, 0, 1]),
    "fun.err.yaxis": lambda: G(resD, yaxis="oops"),
    "fun.err.pch": lambda: G(resD, pch=[1, 2, 3]),
    "fun.err.slab": lambda: G(resD, slab=[1, 2, 3]),
    "fun.err.type": lambda: G(resMD, type="oops"),
    "fun.err.legend": lambda: G(resD, legend="oops"),
}


# ablat + year (uncentred): the weighted model matrix is so ill-conditioned that R's own fitted values carry an error of
# about 4e-11 (see test_plots_forest_funnel.py), so these two compare at rtol 1e-8, atol 1e-9.
ILL_CONDITIONED = {"reg.mod2": (1e-8, 1e-9), "reg.mod2.num": (1e-8, 1e-9)}
# Differences from R found by this oracle (reported, not fixed: src is not touched here); strict xfail, so a fix turns it red.
KNOWN_BUG = {
    "reg.at": "regplot(at=, digits=1): R labels the axis '-1.0', '0.0' (digits applied), the port prints '-1', '0'",
    "fun.err.legend": "funnel(legend='oops'): R stops (invalid legend position), the port accepts it",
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
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {}),
           **({"ret": r["ret"]} if "ret" in r else {})} for r in res["trace"].records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    rtol, atol = ILL_CONDITIONED.get(name, (plot_compare.RTOL_DEFAULT, plot_compare.ATOL))
    plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped, atol=atol)
    assert not errs, "; ".join(errs[:6])


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN_BUG)))
def test_regplot_funnel_trace_equals_r(name):
    _check(name)


@pytest.mark.xfail(strict=True, reason="; ".join(KNOWN_BUG.values()))
@pytest.mark.parametrize("name", sorted(KNOWN_BUG))
def test_known_divergence_from_r(name):
    _check(name)


def test_every_oracle_case_has_a_port_call():
    assert set(CASES) == set(RUN)
