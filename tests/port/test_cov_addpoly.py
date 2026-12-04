# SPDX-License-Identifier: GPL-2.0-or-later
"""addpoly.default / addpoly.rma / addpoly.predict.rma argument branches after a forest plot (alim and olim, every predstyle
with and without arrows, efac forms, rowadj, annosym, textpos, lcol, lty, fonts, width, digits, NA rows, transformations) and the
errors R raises, against real-R traces: oracle_plots/oracle-cov-addpoly.json.gz, made by data/make_cov_addpoly_oracle.R with
metafor 5.3-4 (R 4.6.0).  Comparison as in test_cov_forest.py (rtol 1e-10)."""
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
import test_plots_addpoly_gosh as G  # noqa: E402  (BCG fits, slab, predict)
from metafor import uni_methods  # noqa: E402
from metafor.addpoly_plot import addpoly  # noqa: E402
from metafor.forest_plot import forest_rma  # noqa: E402

CASES = _op.load_json(_op.here("oracle_plots", "oracle-cov-addpoly.json"))["cases"]
resD, resMD, slab = G.resD, G.resMD, G.slab
pr = uni_methods.predict(resD)
prs = uni_methods.predict(resMD, newmods=[20, 40])
exp = np.exp


def FA(**kw):
    kw.setdefault("ylim", (-3.5, 16))
    return forest_rma(resD, slab=slab, addfit=False, rows=np.arange(3, 16), draw=False, **kw)


def AD(f, *a, **kw):
    addpoly(*a, trace=f.trace, draw=False, **kw)
    return f.trace


def AP(fkw, *a, **kw):
    f = FA(**fkw)
    return AD(f, *a, **kw)


CI = dict(ci_lb=-0.9, ci_ub=-0.1)
CIP = dict(CI, pi_lb=-1.4, pi_ub=0.5)
S2 = dict(sei=[0.1, 0.2], rows=[2, 1])
X = np.array([-0.5, 0.1])


def _d(fkw, x, **kw):
    return lambda: AP(fkw, x, **kw)


RUN = {
    "ad.alim": _d(dict(alim=(-1, 1)), -0.5, rows=1, **CI),
    "ad.alim.arrow": _d(dict(alim=(-0.8, 0.4)), -0.5, rows=1, pi_lb=-1.4, pi_ub=0.9, predstyle="line", **CI),
    "ad.alim.err": _d({}, -0.5, rows=1, alim=[1, 2, 3], **CI),
    "ad.alim.na": _d({}, -0.5, rows=1, alim=[np.nan, 2], **CI),
    "ad.olim": _d({}, -0.5, rows=1, pi_lb=-1.4, pi_ub=0.9, olim=(-1, 0.6), **CI),
    "ad.olim.err": _d({}, -0.5, rows=1, olim=[1], **CI),
    "ad.cr": _d({}, -0.5, rows=1, cr_lb=-1.4, cr_ub=0.5, **CI),
    "ad.ps.err": _d({}, -0.5, rows=1, predstyle="zzz", **CIP),
    "ad.efac2": _d({}, -0.5, rows=1, efac=[1.5, 0.5], **CIP),
    "ad.efac3": _d({}, -0.5, rows=1, efac=[1.5, 0.5, 0.3], **CIP),
    "ad.efac2.poly": _d({}, -0.5, rows=1, predstyle="polygon", efac=[1.5, 0.5], **CIP),
    "ad.efac3.poly": _d({}, -0.5, rows=1, predstyle="bar", efac=[1.5, 0.5, 0.3], **CIP),
    "ad.efac0": _d({}, -0.5, rows=1, efac=0, **CI),
    "ad.rowadj": _d({}, -0.5, rows=1, rowadj=[0.1, -0.1, 0.2], **CI),
    "ad.rowadj1": _d({}, -0.5, rows=1, rowadj=0.2, **CI),
    "ad.annosym3": _d({}, -0.5, rows=1, annosym=[" (", "; ", ")"], **CI),
    "ad.annosym4": _d({}, -0.5, rows=1, annosym=[" <", " to ", ">", "~"], **CI),
    "ad.annosym.err": _d({}, -0.5, rows=1, annosym=["a", "b"], **CI),
    "ad.textpos": _d({}, -0.5, rows=1, textpos=[-3, 2.5], **CI),
    "ad.textpos.na": _d({}, -0.5, rows=1, textpos=[np.nan, 2.5], **CI),
    "ad.textpos.err": _d({}, -0.5, rows=1, textpos=[1], **CI),
    "ad.lcol.lty": _d({}, -0.5, rows=1, lcol="red", lty=["dashed", "dotted"], **CIP),
    "ad.lty1": _d({}, -0.5, rows=1, lty="dashed", **CIP),
    "ad.fonts": _d({}, -0.5, rows=1, fonts=["serif", "mono"], **CI),
    "ad.width": _d({}, -0.5, rows=1, width=[6, 5, 5], **CI),
    "ad.width1": _d({}, -0.5, rows=1, width=7, **CI),
    "ad.digits": _d({}, -0.5, rows=1, digits=3, **CI),
    "ad.digits.v": _d({}, -0.5, rows=1, digits=[1, 2, 3], **CI),
    "ad.annotate": _d({}, -0.5, rows=1, annotate=False, **CI),
    "ad.level": _d({}, -0.5, vi=0.04, rows=1, level=90),
    "ad.sei": _d({}, X, mlab=["A", "B"], **S2),
    "ad.mlab1": _d({}, X, mlab="Sub", **S2),
    "ad.mlab.err": _d({}, X, mlab=["a", "b", "c"], **S2),
    "ad.k2.col": _d({}, X, col=["red", "blue"], border=["green", "black"], **S2),
    "ad.k2.col1": _d({}, X, col="gray", border="blue", **S2),
    "ad.k1.col2": _d({}, -0.5, rows=1, col=["red", "blue"], border="green", **CIP),
    "ad.k1.col3": _d({}, -0.5, rows=1, col=["red", "blue", "pink"], border=["black", "green"], **CIP),
    "ad.na": _d({}, np.array([-0.5, np.nan, 0.1]), sei=[0.1, 0.1, 0.2], rows=[3, 2, 1], mlab=["A", "B", "C"]),
    "ad.allna": _d({}, np.array([np.nan, np.nan]), sei=[0.1, 0.1], rows=[2, 1]),
    "ad.rows.null": _d({}, X, sei=[0.1, 0.2]),
    "ad.rows.1": _d({}, X, sei=[0.1, 0.2], rows=2),
    "ad.nobounds": _d({}, -0.5, rows=1),
    "ad.len.ci": _d({}, -0.5, rows=1, ci_lb=[-0.9, -1], ci_ub=-0.1),
    "ad.len.ci2": _d({}, -0.5, rows=1, ci_lb=[-0.9, -1], ci_ub=[-0.1, 0]),
    "ad.len.pi": _d({}, -0.5, rows=1, pi_lb=[-1, -2], pi_ub=-0.1, **CI),
    "ad.len.pi2": _d({}, -0.5, rows=1, pi_lb=[-1, -2], pi_ub=[1, 2], **CI),
    "ad.pi.nonline": _d({}, -0.5, rows=1, predstyle="bar", **CI),
    "ad.len.vi": _d({}, X, vi=[0.1, 0.2, 0.3], rows=[2, 1]),
    "ad.transf.both": _d({}, -0.5, rows=1, transf=exp, atransf=exp, **CI),
    "ad.unknown": _d({}, -0.5, rows=1, zzz=1, **CI),
    "ad.transf.exp": _d(dict(atransf=exp), -0.5, rows=1, transf=exp, **CI),
    "ad.atransf.targs": _d({}, -0.5, rows=1, atransf=lambda x, d: np.round(np.exp(x), d), targs=dict(d=2), **CI),
    "ad.cex": _d({}, -0.5, rows=1, cex=0.7, **CI),
    "ad.constarea": _d({}, X, constarea=True, **S2),
    "ad.sub.forest.cex": _d(dict(cex=0.9, textpos=(-3, 2), annosym=[" [", ", ", "]"], fonts=["mono", "sans"]), -0.5, rows=1, **CI),
    "ar.mod.err": lambda: AP({}, resMD, row=1),
    "ar.pred": lambda: AP({}, resD, row=1, addpred=True, predstyle="bar"),
    "ar.level": lambda: AP({}, resD, row=1, level=90, mlab="x", annotate=False),
    "ar.addcred": lambda: AP({}, resD, row=1, addcred=True),
    "ap.k2": lambda: AP({}, prs, rows=[2, 1], mlab=["a", "b"]),
    "ap.k2.pred": lambda: AP({}, prs, rows=[2, 1], mlab=["a", "b"], addpred=True, predstyle="polygon"),
    "ap.transf": lambda: AP(dict(atransf=exp), pr, rows=1, transf=exp),
}
for _ps in ("line2", "polygon", "diamond", "bar"):
    RUN["ad.ps." + _ps] = _d({}, -0.5, rows=1, predstyle=_ps, **CIP)
for _ps in ("line", "bar", "diamond", "polygon"):
    RUN["ad.ps.arrow." + _ps] = _d(dict(alim=(-0.8, 0.4)), -0.5, rows=1, pi_lb=-1.4, pi_ub=0.9, predstyle=_ps, **CI)

# differences from R found by this oracle (reported, not fixed: src is not touched here); strict xfail
KNOWN_BUG = {"ad.unknown": "addpoly(zzz=1): R ignores an unknown argument (it falls into ...), the port raises TypeError"}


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
        tr = RUN[name]()
    plt.close("all")
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})} for r in tr.records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    plot_compare.compare_trace(ref["trace"], pt, plot_compare.RTOL_DEFAULT, errs, gap, skipped)
    assert not errs, "; ".join(errs[:6])


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN_BUG)))
def test_addpoly_trace_equals_r(name):
    _check(name)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN_BUG")
@pytest.mark.parametrize("name", sorted(KNOWN_BUG))
def test_known_divergence_from_r(name):
    _check(name)


def test_every_oracle_case_has_a_port_call():
    assert set(CASES) == set(RUN), sorted(set(CASES) ^ set(RUN))
