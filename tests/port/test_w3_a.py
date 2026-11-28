# SPDX-License-Identifier: GPL-2.0-or-later
"""W3 group A: radial, labbe, baujat, llplot, qqnorm, regplot against real-R traces (planning/w3/oracle-w3-a.json).

Every case of the oracle is one test: the port's trace (fn order, compared argument keys, usr) and its return
value are compared with R's using planning/w3/TRACE-SPEC.md (rtol 1e-10; REML-based cases rtol 1e-8; R-error
cases must raise).  Port traces are dumped to the scratchpad w3-out/py-<case>.json.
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
import w3_cmp  # noqa: E402

from metafor.rma_uni import rma_uni as rma  # noqa: E402
from metafor.rma_mh_peto import rma_mh, rma_peto  # noqa: E402
from metafor.rma_uni import NotImplementedInPort  # noqa: E402
from metafor.w3_baujat import baujat  # noqa: E402
from metafor.w3_labbe import labbe  # noqa: E402
from metafor.w3_llplot import llplot  # noqa: E402
from metafor.w3_qqnorm import qqnorm  # noqa: E402
from metafor.w3_radial import radial  # noqa: E402
from metafor.w3_regplot import regplot  # noqa: E402

ORACLE = "/Users/z3437171/Dropbox/Github Local/metafor-py/planning/w3/oracle-w3-a.json"
with open(ORACLE) as fh:
    _O = json.load(fh)
D = _O["data"]
CASES = _O["cases"]

yi, vi = np.array(D["yi"]), np.array(D["vi"])
slab = list(D["slab"])
ai, bi, ci, di = (np.array(D[k]) for k in ("ai", "bi", "ci", "di"))
DAT = dict(ablat=np.array(D["ablat"]), alloc=np.array(D["alloc"]))
CT = dict(threshold=1e-12, maxiter=1000)
OUTDAT = dict(ai=ai, bi=bi, ci=ci, di=di)

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    resD = rma(yi, vi, method="DL", slab=slab, measure="RR")
    resR = rma(yi, vi, method="REML", slab=slab, measure="RR", control=CT)
    resF = rma(yi, vi, method="FE", slab=slab, measure="RR")
    resMD = rma(yi, vi, mods="~ ablat", data=DAT, method="DL", slab=slab, measure="RR")
    resMR = rma(yi, vi, mods="~ ablat + alloc", data=DAT, method="REML", slab=slab, measure="RR", control=CT)
    resRR = rma(ai=ai, bi=bi, ci=ci, di=di, measure="RR", method="DL", slab=slab)
    resOR = rma(ai=ai, bi=bi, ci=ci, di=di, measure="OR", method="DL", slab=slab)
    mhOR = rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", slab=slab)
    peto = rma_peto(ai=ai, bi=bi, ci=ci, di=di, slab=slab)
# The port's rma()/rma_mh()/rma_peto() do not store x$outdat.f (and rma_mh/rma_peto ignore slab=); attach them
# (see PROVENANCE-W3-A.md, "objects").
for _r in (resRR, resOR, mhOR, peto):
    _r.outdat_f = dict(OUTDAT)
for _r in (mhOR, peto):
    _r.slab = np.array(slab)

# R's call behind each case name (planning/w3/make-w3-a.R)
RUN = {
    "radial.DL": lambda: radial(resD),
    "radial.REML": lambda: radial(resR),
    "radial.FE": lambda: radial(resF),
    "radial.DL.center": lambda: radial(resD, center=True),
    "radial.DL.back": lambda: radial(resD, back="darkgray", level=90, digits=3),
    "radial.DL.atransf": lambda: radial(resD, transf=np.exp, xlim=(-1, 20)),
    "radial.mods": lambda: radial(resMD),
    "radial.mh": lambda: radial(mhOR),
    "radial.peto": lambda: radial(peto),
    "labbe.RR": lambda: labbe(resRR),
    "labbe.OR": lambda: labbe(resOR),
    "labbe.RR.noci": lambda: labbe(resRR, ci=False, grid=False, legend=True),
    "labbe.RR.pi": lambda: labbe(resRR, pi=True),
    "labbe.RR.flip": lambda: labbe(resRR, flip=True, lim=(0, 0.1)),
    "labbe.RR.transf": lambda: labbe(resRR, transf=lambda x: x * 100),
    "labbe.mh": lambda: labbe(mhOR),
    "baujat.DL": lambda: baujat(resD),
    "baujat.REML": lambda: baujat(resR),
    "baujat.FE": lambda: baujat(resF),
    "baujat.mods": lambda: baujat(resMD),
    "baujat.mh": lambda: baujat(mhOR),
    "baujat.peto": lambda: baujat(peto),
    "baujat.symbol": lambda: baujat(resD, symbol="slab", cex=0.8, grid=False),
    "baujat.symbolid": lambda: baujat(resD, symbol="ids"),
    "llplot.OR": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di),
    "llplot.PETO": lambda: llplot(measure="PETO", ai=ai, bi=bi, ci=ci, di=di),
    "llplot.RR": lambda: llplot(measure="RR", ai=ai, bi=bi, ci=ci, di=di),
    "llplot.RD": lambda: llplot(measure="RD", ai=ai, bi=bi, ci=ci, di=di),
    "llplot.GEN": lambda: llplot(measure="GEN", yi=yi, vi=vi),
    "llplot.GEN.scale": lambda: llplot(measure="GEN", yi=yi, vi=vi, scale=False, level=90, refline=0.2,
                                       xlim=(-3, 1)),
    "llplot.OR.scale": lambda: llplot(measure="OR", ai=ai, bi=bi, ci=ci, di=di, scale=False, xvals=100),
    "qqnorm.DL": lambda: qqnorm(resD, envelope=False),
    "qqnorm.REML": lambda: qqnorm(resR, envelope=False, grid=False),
    "qqnorm.FE": lambda: qqnorm(resF, envelope=False),
    "qqnorm.mods": lambda: qqnorm(resMR, envelope=False),
    "qqnorm.stand": lambda: qqnorm(resD, type="rstandard", envelope=False),
    "qqnorm.label": lambda: qqnorm(resD, envelope=False, label="all"),
    "qqnorm.mh": lambda: qqnorm(mhOR),
    "qqnorm.peto": lambda: qqnorm(peto),
    "regplot.basic": lambda: regplot(resMD, mod="ablat"),
    "regplot.REML": lambda: regplot(resMR, mod="ablat"),
    "regplot.pi": lambda: regplot(resMD, mod="ablat", pi=True, shade=False),
    "regplot.noci": lambda: regplot(resMD, mod="ablat", ci=False, pred=False, grid=True),
    "regplot.label": lambda: regplot(resMD, mod="ablat", label="all", offset=(1, 1)),
    "regplot.xvals": lambda: regplot(resMD, mod="ablat", xvals=(10, 30, 50), level=90),
    "regplot.transf": lambda: regplot(resMD, mod="ablat", atransf=np.exp, transf=None),
    "regplot.legend": lambda: regplot(resMD, mod="ablat", pi=True, legend=True, psize=1.2),
}
REML_CASES = {"radial.REML", "baujat.REML", "qqnorm.REML", "qqnorm.mods", "regplot.REML"}   # rtol 1e-8
SKIPPED = []     # (case, label) pairs of R expression labels the port did not reproduce textually
SUMMARY = {"gap": {}}


def _check(name):
    ref = CASES[name]
    rtol = 1e-8 if name in REML_CASES else w3_cmp.RTOL_DEFAULT
    if "error" in ref:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        except NotImplementedInPort as e:
            raise AssertionError("raised NotImplementedInPort instead of R's error: %s" % e)
        except Exception as e:
            ok = ref["error"].strip().rstrip(".").lower() in str(e).strip().lower() or \
                str(e).strip().lower() in ref["error"].strip().lower()
            print("PASS %-20s R error raised (%s message match)" % (name, "same" if ok else "DIFFERENT"))
            return
        raise AssertionError("R stops (%s) but the port did not raise" % ref["error"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    assert res["fig"] is not None and res["ax"] is not None, "no matplotlib figure"
    plt.close(res["fig"])
    w3_cmp.dump("py", name, res)
    errs, gap, skipped = [], w3_cmp.Gap(), []
    pt = [{"fn": r["fn"], "args": {k: v for k, v in r["args"].items()}, **({"usr": r["usr"]} if "usr" in r else {})}
          for r in res["trace"].records]
    w3_cmp.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped)
    w3_cmp.compare_ret(ref["ret"], res, rtol, errs, gap)
    if ref.get("usr") is not None:
        w3_cmp.cmp_vals(ref["usr"], res["usr"], rtol, gap, "final usr", errs)
    SKIPPED.extend((name, s) for s in skipped)
    SUMMARY["gap"][name] = gap.max
    msg = "%-20s rtol=%g maxgap=%.3g ncmp=%d skippedlabels=%d" % (name, rtol, gap.max, gap.n, len(skipped))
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


def test_zz_summary():
    ncase = len(CASES)
    nerr = sum(1 for c in CASES.values() if "error" in c)
    print("oracle cases: %d (%d are R errors); skipped (expression) labels: %d" % (ncase, nerr, len(SKIPPED)))
    assert set(RUN) == set(CASES), "RUN table and oracle differ: %s" % (set(RUN) ^ set(CASES))


def test_qqnorm_envelope_not_ported():
    try:
        qqnorm(resD)
    except NotImplementedInPort:
        return
    raise AssertionError("qqnorm(envelope=TRUE) must raise NotImplementedInPort")
