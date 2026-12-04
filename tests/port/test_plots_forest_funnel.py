# SPDX-License-Identifier: GPL-2.0-or-later
"""group C: forest.rma options, forest.default, funnel.rma / funnel.default options (incl. an rma.mv object)
against real-R traces (planning/w3/oracle-w3-c.json; call behind each case: planning/w3/make-w3-c.R).

Every case is one test: the port's trace (fn order, compared argument keys, usr) and its return value are compared
with R's using planning/w3/TRACE-SPEC.md (rtol 1e-10; REML-based cases rtol 1e-8).  Port traces are dumped to the
scratchpad w3-out/py-<case>.json.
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

from metafor.rma_uni import rma_uni as rma  # noqa: E402
from metafor.rma_mv import rma_mv  # noqa: E402
from metafor.rma_mh_peto import rma_mh, rma_peto  # noqa: E402
from metafor.forest_plot import forest_rma  # noqa: E402
from metafor.funnel_plot import funnel_rma  # noqa: E402
try:
    from metafor.forest_plot import forest_default
except ImportError:
    forest_default = None
try:
    from metafor.funnel_plot import funnel_default
except ImportError:
    funnel_default = None

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_plots", "oracle-w3-c.json")
_O = _op.load_json(ORACLE)
D = _O["data"]
CASES = _O["cases"]

yi, vi = np.array(D["yi"]), np.array(D["vi"])
slab = list(D["slab"])
ablat, year, trial = (np.array(D[k]) for k in ("ablat", "year", "trial"))
tpos, tneg, cpos, cneg = (np.array(D[k]) for k in ("ai", "bi", "ci", "di"))
DAT = dict(ablat=ablat, year=year)
CT = dict(threshold=1e-12, maxiter=1000)
OUTDAT = dict(ai=tpos, bi=tneg, ci=cpos, di=cneg)

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    resD = rma(yi, vi, method="DL", slab=slab, measure="RR")
    resR = rma(yi, vi, method="REML", slab=slab, measure="RR", control=CT)
    resF = rma(yi, vi, method="FE", slab=slab, measure="RR")
    resMD = rma(yi, vi, mods="~ ablat", data=DAT, method="DL", slab=slab, measure="RR")
    resMD2 = rma(yi, vi, mods="~ ablat + year", data=DAT, method="DL", slab=slab, measure="RR")
    resOR = rma(ai=tpos, bi=tneg, ci=cpos, di=cneg, measure="OR", method="DL", slab=slab)
    mhOR = rma_mh(ai=tpos, bi=tneg, ci=cpos, di=cneg, measure="OR", slab=slab)
    peto = rma_peto(ai=tpos, bi=tneg, ci=cpos, di=cneg, slab=slab)
    # R's rma.mv() stops at sigma2 = 0.31324353332939392 (nlminb, rel.tol 1e-10; the REML optimum, which the port
    # reaches, is 0.31324325813648585 = rma(method="REML")$tau2: a 9e-8 relative difference).  To compare the plot
    # with R's, the port's rma_mv object is built with R's sigma2 held fixed.
    mv = rma_mv(yi, vi, random="~ 1 | trial", data=dict(trial=trial, yi=yi), method="REML", slab=slab,
                sigma2=0.31324353332939392)
    # rma_uni(ai=, ..., measure="OR") does not store ni / ni_f (R: ni = n1i + n2i); attach them privately
    resOR.ni = resOR.ni_f = (tpos + tneg + cpos + cneg).astype(float)
    mv.measure = "RR"     # R: rma.mv(yi, ...) takes the measure from attr(yi, "measure") of the escalc() data
# The port's rma_mh()/rma_peto() do not store x$outdat.f nor slab (see PROVENANCE-plots-radial-labbe.md, "objects").
for _r in (mhOR, peto):
    _r.outdat_f = dict(OUTDAT)
    _r.slab = np.array(slab)
ord_year = np.argsort(year, kind="stable") + 1      # R: order(dat$year) (1-based values)
E=np.exp
sub50 = year > 1950
ni_all = tpos + tneg + cpos + cneg


def F(x, **kw):
    return forest_rma(x, draw=False, **kw)


def G(x, **kw):
    return funnel_rma(x, draw=False, **kw)


RUN = {
    "forest.DL": lambda: F(resD),
    "forest.R.nofit": lambda: F(resR, addfit=False),
    "forest.pred.line": lambda: F(resR, addpred=True),
    "forest.pred.shade": lambda: F(resR, addpred=True, predstyle="shade"),
    "forest.pred.bar": lambda: F(resR, addpred=True, predstyle="bar"),
    "forest.pred.dist": lambda: F(resR, addpred=True, predstyle="dist"),
    "forest.weights": lambda: F(resD, showweights=True),
    "forest.header": lambda: F(resD, header="Trial and year"),
    "forest.header.F": lambda: F(resD, header=False),
    "forest.atransf": lambda: F(resD, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-8, 6)),
    "forest.transf": lambda: F(resD, transf=np.exp),
    "forest.order.prec": lambda: F(resD, order="prec"),
    "forest.order.yi": lambda: F(resD, order="yi"),
    "forest.order.vec": lambda: F(resD, order=ord_year),
    "forest.rows": lambda: F(resD, rows=np.r_[20:15:-1, 14:9:-1, 8:5:-1], ylim=(-1, 22)),
    "forest.annotate.F": lambda: F(resD, annotate=False),
    "forest.digits": lambda: F(resD, digits=(3.0, 1.0), level=90, refline=-0.5),
    "forest.alim": lambda: F(resD, alim=(-3, 1), steps=3, xlim=(-6, 4), olim=(-2.5, 0.8)),
    "forest.col": lambda: F(resD, col=["red", "blue"], colci="darkgreen", border="purple", shade="zebra", cex=0.8,
                            pch=19, psize=1),
    "forest.shade": lambda: F(resD, shade=True, colshade="pink", lty=["solid", "dashed", "dotted"]),
    "forest.ilab": lambda: F(resD, ilab=np.c_[tpos, tneg].astype(float), ilab_lab=["TB+", "TB-"],
                             ilab_xpos=[-9.5, -8], xlim=(-12, 6)),
    "forest.mlab": lambda: F(resD, mlab="Pooled", slab=["Study %d" % i for i in range(1, 14)], efac=(1, 2),
                             plim=(0.8, 2)),
    "forest.mods": lambda: F(resMD),
    "forest.mods2": lambda: F(resMD2, addfit=True),
    "forest.OR": lambda: F(resOR, atransf=np.exp),
    "forest.mh": lambda: F(mhOR),
    "forest.peto": lambda: F(peto, atransf=np.exp),
    "forest.FE": lambda: F(resF),
    "forest.top": lambda: F(resD, top=3, rowadj=0.1, textpos=(-9, 5)),
    "forest.default": lambda: forest_default(yi, vi, slab=slab, measure="RR", draw=False),
    "forest.default.ci": lambda: forest_default(yi, ci_lb=yi - 1.96 * np.sqrt(vi), ci_ub=yi + 1.96 * np.sqrt(vi),
                                                slab=slab, showweights=True, order="obs", measure="RR", draw=False),
    "forest.default.sei": lambda: forest_default(yi, sei=np.sqrt(vi), slab=slab, header=True, shade="zebra",
                                                 atransf=np.exp, measure="RR", draw=False),
    "forest.default.subset": lambda: forest_default(yi, vi, slab=slab, subset=sub50, ilab=year[:, None].astype(float),
                                                    ilab_xpos=-4, xlim=(-8, 5), measure="RR", draw=False),
    "funnel.sei": lambda: G(resD, yaxis="sei"),
    "funnel.vi": lambda: G(resD, yaxis="vi"),
    "funnel.seinv": lambda: G(resD, yaxis="seinv"),
    "funnel.vinv": lambda: G(resD, yaxis="vinv"),
    "funnel.wi": lambda: G(resD, yaxis="wi"),
    "funnel.REML": lambda: G(resR),
    "funnel.FE": lambda: G(resF),
    "funnel.mods": lambda: G(resMD),
    "funnel.addtau2": lambda: G(resR, addtau2=True, level=[90, 95, 99], shade=["white", "gray55", "gray75"],
                                hlines="darkgray"),
    "funnel.back": lambda: G(resD, back="lightblue", shade="gray85", hlines=np.nan, refline=-0.5,
                             lty=["dashed", "dotted"], pch=21, col="blue", bg="orange"),
    "funnel.atransf": lambda: G(resD, atransf=np.exp, at=np.log([0.25, 0.5, 1, 2]), digits=(1.0, 2.0), steps=4),
    "funnel.limits": lambda: G(resD, xlim=(-3, 2), ylim=(0.6, 0), xlab="Effect", ylab="SE"),
    "funnel.label": lambda: G(resD, label="all", offset=0.5),
    "funnel.labelout": lambda: G(resD, label=3),
    "funnel.legend": lambda: G(resD, legend=True),
    "funnel.legend.tau2": lambda: G(resR, addtau2=True, legend=dict(show="cis", pos="topright")),
    "funnel.type.rstandard": lambda: G(resMD, type="rstandard"),
    "funnel.type.rstudent": lambda: G(resMD, type="rstudent"),
    "funnel.OR.ni": lambda: G(resOR, yaxis="sqrtni"),
    "funnel.mh": lambda: G(mhOR),
    "funnel.peto": lambda: G(peto),
    "funnel.mv": lambda: G(mv),
    "funnel.default": lambda: funnel_default(yi, vi, measure="RR", draw=False),
    "funnel.default.ni": lambda: funnel_default(yi, vi, ni=ni_all, yaxis="lni", measure="RR", draw=False),
    "funnel.default.sei": lambda: funnel_default(yi, sei=np.sqrt(vi), yaxis="seinv", level=[95, 99], measure="RR", draw=False),
    "funnel.default.subset": lambda: funnel_default(yi, vi, subset=sub50, draw=False),
}
REML_CASES = {"forest.R.nofit", "forest.pred.line", "forest.pred.shade", "forest.pred.bar", "forest.pred.dist",
              "funnel.REML", "funnel.addtau2", "funnel.legend.tau2", "funnel.mv"}
# forest.mods2 is the DL fit with the moderators ablat and year (uncentred, year near 1950): the weighted model
# matrix has condition number 4.7e5, so R's own tau2 and fitted values carry an absolute error of about 4e-11
# (R -1.04141731900282, exact -1.04141731896754 for the first fitted value, see
# test_forest_mods2_fit_against_exact_values).  The comparison with R therefore uses rtol 1e-8 and atol 1e-9.
ILL_CONDITIONED = {"forest.mods2": (1e-8, 1e-9)}
SUMMARY = {"gap": {}}


def _check(name):
    ref = CASES[name]
    rtol = 1e-8 if name in REML_CASES else plot_compare.RTOL_DEFAULT
    atol = plot_compare.ATOL
    if name in ILL_CONDITIONED:
        rtol, atol = ILL_CONDITIONED[name]
    errs, gap, skipped = [], plot_compare.Gap(), []
    if "error" in ref:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                RUN[name]()
        except Exception as e:      # noqa: BLE001
            print("PASS %-22s raised %s (R: %s)" % (name, type(e).__name__, ref["error"][:60]))
            return
        raise AssertionError("R raised an error but the port did not")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    for f_ in getattr(res["fig"], "plot_figs", [res["fig"]]):
        plt.close(f_)
    plot_compare.dump("py", name, res)
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {}),
           **({"ret": r["ret"]} if "ret" in r else {})} for r in res["trace"].records]
    plot_compare.compare_trace(ref["trace"], pt, rtol, errs, gap, skipped, atol=atol)
    if isinstance(ref.get("ret"), dict):
        plot_compare.compare_ret(ref["ret"], res, rtol, errs, gap, atol=atol)
    SUMMARY["gap"][name] = gap.max
    msg = "%-22s rtol=%g maxgap=%.3g ncmp=%d skippedlabels=%d" % (name, rtol, gap.max, gap.n, len(skipped))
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


def test_forest_mods2_fit_against_exact_values():
    """The fit behind forest.mods2 against values computed with 50-digit arithmetic from the DL formulas (same yi,
    vi, ablat, year): this package is within 1e-10 of them (8e-12 on arm64); R 5.3-4 gives tau2 0.079038957810021571
    and first fitted value -1.0414173190028204, 5e-12 and 4e-11 away.  This is why forest.mods2 has its own
    tolerance."""
    exact_tau2 = 0.079038957815254479
    exact_beta = [-1.2797914388272645, -0.028764483989566274, 0.00077207978203318471]
    exact_pred = [-1.0414173189675368, -1.3570545630707326, -0.97462339360400602]
    X = np.c_[np.ones(len(yi)), ablat, year]
    assert abs(float(resMD2.tau2) - exact_tau2) < 1e-10
    np.testing.assert_allclose(np.ravel(resMD2.beta), exact_beta, rtol=0, atol=5e-9)
    np.testing.assert_allclose((X @ np.ravel(resMD2.beta))[:3], exact_pred, rtol=0, atol=1e-10)
    assert abs(-1.0414173190028204 - exact_pred[0]) > 3e-11        # R's own gap to the exact value


def test_zz_summary():
    assert set(RUN) == set(CASES), "RUN table and oracle differ: %s" % (set(RUN) ^ set(CASES))
