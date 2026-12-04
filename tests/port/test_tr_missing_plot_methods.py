# SPDX-License-Identifier: GPL-2.0-or-later
"""Translation group "Missing plot methods and plot-family exports" against real R metafor 5.3-4
(oracle_tr/Missing_plot_methods_and_plot_family_exports.json, built by oracle_tr/make_...R).

plot.permutest.rma.uni / plot.vif.rma / points.regplot: the port is run on R's own permutest / vif / regplot
objects (stored in the oracle; permutation and VIF simulations use R's RNG) and its trace must match R's
(planning/w3/TRACE-SPEC.md rule, rtol 1e-10; nested histogram/density objects compared field by field).  An end-
to-end check also runs the port's own exact permutest() for the DL fits.  Stubs and gosh(): R's errors / values.
"""
import json
import math
import os
import sys
import warnings

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_compare  # noqa: E402

from metafor.tr_missing_plot_methods import (plot_permutest, plot_rma_glmm, plot_rma_mv, plot_vif,  # noqa: E402
                                             points_regplot, qqnorm_rma_glmm, qqnorm_rma_mv)

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_tr", "Missing_plot_methods_and_plot_family_exports.json")) as fh:
    O = json.load(fh)
C, D = O["cases"], O["data"]
RTOL = 1e-10
NESTED = ("breaks", "counts", "density", "mids", "x", "y", "bw")


def _cmp_trace(ref, port):
    errs, gap, skipped = [], plot_compare.Gap(), []
    rfn = [t["fn"] for t in ref]
    pfn = [t["fn"] for t in port]
    if rfn != pfn:
        return ["fn sequence differs: R %s vs port %s" % (rfn, pfn)]
    flat_r, flat_p = [], []
    for rt, pt in zip(ref, port):
        ra, pa = dict(rt["args"]), dict(pt["args"])
        for k in ("x",):
            if isinstance(ra.get(k), dict):
                rd, pd = ra.pop(k), pa.pop(k, None)
                if not isinstance(pd, dict):
                    errs.append("%s: nested %s missing in port" % (rt["fn"], k))
                    continue
                for sk in NESTED:
                    if sk in rd and rd[sk] is not None:
                        if sk not in pd:
                            errs.append("%s: missing %s.%s" % (rt["fn"], k, sk))
                        else:
                            plot_compare.cmp_vals(rd[sk], pd[sk], RTOL, gap, "%s.%s.%s" % (rt["fn"], k, sk), errs)
        r2, p2 = dict(rt), dict(pt)
        r2["args"], p2["args"] = ra, pa
        flat_r.append(r2)
        flat_p.append(p2)
    plot_compare.compare_trace(flat_r, flat_p, RTOL, errs, gap, skipped, check_ret=True)
    return errs


def _port_trace(res):
    return json.loads(json.dumps(res["trace"].to_json()))


def _call(case, fn, obj, kw):
    ref = C[case]
    if "error" in ref:
        with pytest.raises(Exception) as ei:
            fn(obj, **kw)
        assert str(ei.value) == ref["error"], (str(ei.value), ref["error"])
        return
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = fn(obj, draw=True, **kw) if fn is not points_regplot else fn(obj, **kw)
    errs = _cmp_trace(ref["trace"], _port_trace(res))
    assert not errs, "\n".join(errs[:12])
    if fn is not points_regplot:
        import matplotlib.pyplot as plt
        plt.close("all")


def _perm(name):
    return dict(O["permutest"][name])


NA = math.nan
PERM_CASES = {
    "perm.int.default": ("pI", {}),
    "perm.int.dens": ("pI", dict(lwd=[2, 1, 1, 4], legend=True)),
    "perm.int.lwd1": ("pI", dict(lwd=1)),
    "perm.int.lwd2": ("pI", dict(lwd=[3, 2], legend="topleft")),
    "perm.int.lwd3": ("pI", dict(lwd=[1, 0, 2], legend=dict(x="bottomright", cex=0.8, inset=0.05))),
    "perm.int.freq": ("pI", dict(freq=True, lwd=[2, 1, 1, 4])),
    "perm.int.trim": ("pI", dict(trim=0.1, lwd=[2, 1, 1, 0])),
    "perm.int.breaks": ("pI", dict(breaks=8, col="gray", border="white", col_out="orange", col_ref="black",
                                   col_density="green", adjust=0.5, lwd=[2, 1, 1, 4])),
    "perm.int.greater": ("pI", dict(alternative="greater")),
    "perm.int.less": ("pI", dict(alternative="less")),
    "perm.int.px2": ("pI", dict(p2defn="px2")),
    "perm.int.coef": ("pI", dict(stat="coef", lwd=[2, 1, 1, 4])),
    "perm.int.err.trim": ("pI", dict(trim=0.5)),
    "perm.int.err.legend": ("pI", dict(legend=3, lwd=[2, 1, 1, 4])),
    "perm.int.err.none": ("pI", dict(beta=NA)),
    "perm.mods.default": ("pM", {}),
    "perm.mods.QM": ("pM", dict(QM=True, lwd=[2, 1, 1, 4], legend=True)),
    "perm.mods.QM.only": ("pM", dict(QM=True, beta=NA, lwd=[2, 1, 1, 4])),
    "perm.mods.QM.trim": ("pM", dict(QM=True, beta=2, trim=0.2)),
    "perm.mods.beta1": ("pM", dict(beta=1)),
    "perm.mods.beta.str": ("pM", dict(beta="x2", stat="coef")),
    "perm.mods.beta.neg": ("pM", dict(beta=-1, p2defn="px2", lwd=[2, 1, 1, 4])),
    "perm.mods.err.btt": ("pM", dict(beta=7)),
    "perm.knha.QM": ("pMk", dict(QM=True, lwd=[2, 1, 1, 4])),
    "perm.knha.coef": ("pMk", dict(beta=[2, 3], stat="coef", alternative="less")),
    "perm.ls.default": ("pLS", {}),
    "perm.ls.QMQS": ("pLS", dict(QM=True, QS=True, lwd=[2, 1, 1, 4])),
    "perm.ls.alpha12": ("pLS", dict(alpha=[1, 2], beta=NA, alternative="greater", lwd=[2, 1, 1, 4])),
    "perm.ls.alpha.px2": ("pLS", dict(alpha=2, beta=NA, p2defn="px2", trim=0.1)),
    "perm.ls.alpha.NA": ("pLS", dict(alpha=NA, beta=2, stat="coef")),
    "perm.ls.alpha.str": ("pLS", dict(alpha="z1")),
}


@pytest.mark.parametrize("case", sorted(PERM_CASES))
def test_plot_permutest(case):
    name, kw = PERM_CASES[case]
    _call(case, plot_permutest, _perm(name), kw)


def test_plot_permutest_class_error():
    with pytest.raises(ValueError) as ei:
        plot_permutest({"class": ["rma.uni", "rma"]})
    assert str(ei.value) == C["perm.err.class"]["error"]


def test_plot_permutest_end_to_end_int_only():
    """The port's own exact permutest() (2^6 sign flips; DL is closed form) feeds the same plot as R's object."""
    from metafor._permutest import permutest
    from metafor.rma_uni import rma_uni
    res = rma_uni(np.array(D["yi"]), np.array(D["vi"]), method="DL")
    pp = permutest(res, exact=True)
    pp.perm_names = ["intrcpt"]
    for case in ("perm.int.dens", "perm.int.px2", "perm.int.trim"):
        out = plot_permutest(pp, draw=False, **PERM_CASES[case][1])
        errs = _cmp_trace(C[case]["trace"], _port_trace(out))
        assert not errs, case + "\n" + "\n".join(errs[:8])


def _vif(name):
    v = O["vif"][name]
    if "beta" in v and "class" not in v:
        v = dict(v, **{"class": ["vif.rma"]})
    return v


VIF_CASES = {
    "vif.default": ("vM", {}), "vif.dens": ("vM", dict(lwd=[2, 1])), "vif.lwd1": ("vM", dict(lwd=3)),
    "vif.freq": ("vM", dict(freq=True, lwd=[2, 1])),
    "vif.trim": ("vM", dict(trim=0.2, lwd=[2, 1], breaks=10, col="gray", border="white", col_out="orange",
                            col_density="green", adjust=2)),
    "vif.nolines": ("vM", dict(lwd=0)), "vif.btt": ("vMb", dict(lwd=[2, 1])), "vif.ls": ("vL", dict(lwd=[2, 1])),
    "vif.err.nosim": ("vM0", {}), "vif.err.trim": ("vM", dict(trim=0.5)),
}


@pytest.mark.parametrize("case", sorted(VIF_CASES))
def test_plot_vif(case):
    name, kw = VIF_CASES[case]
    _call(case, plot_vif, _vif(name), kw)


def test_plot_vif_class_error():
    with pytest.raises(ValueError) as ei:
        plot_vif({"class": ["rma.uni", "rma"]})
    assert str(ei.value) == C["vif.err.class"]["error"]


PTS_CASES = {"pts.default": ("rp1", {}), "pts.label": ("rp2", {}), "pts.label.all": ("rp3", {}),
             "pts.dots": ("rp2", dict(col="red"))}


@pytest.mark.parametrize("case", sorted(PTS_CASES))
def test_points_regplot(case):
    name, kw = PTS_CASES[case]
    obj = dict(O["regplot"][name], **{"class": "regplot"})
    _call(case, points_regplot, obj, kw)


def test_points_regplot_class_error():
    with pytest.raises(ValueError) as ei:
        points_regplot({"class": ["rma.uni", "rma"]})
    assert str(ei.value) == C["pts.err.class"]["error"]


def test_points_regplot_from_port_regplot():
    """The port's own regplot() result is accepted (points in R's order, labels placed as R does)."""
    from metafor.rma_uni import rma_uni
    from metafor.regression_plot import regplot
    res = rma_uni(np.array(D["yi"]), np.array(D["vi"]), mods=np.array(D["x1"]), method="DL")
    rp = regplot(res, draw=False)
    out = points_regplot(rp)
    errs = _cmp_trace(C["pts.default"]["trace"], _port_trace(out))
    assert not errs, "\n".join(errs[:8])


def test_stubs_raise_r_messages():
    from metafor.rma_mv import rma_mv
    from metafor.rma_uni import rma_uni
    yi, vi = np.array(D["yi"]), np.array(D["vi"])
    uni = rma_uni(yi, vi, method="DL")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mv = rma_mv(yi, vi, random="~ 1 | id", data={"id": np.arange(1, 7)})
    for case, f, obj in (("stub.plot.rma.mv", plot_rma_mv, mv), ("stub.qqnorm.rma.mv", qqnorm_rma_mv, mv),
                         ("stub.plot.rma.mv.wrong", plot_rma_mv, uni),
                         ("stub.qqnorm.rma.glmm.wrong", qqnorm_rma_glmm, uni)):
        with pytest.raises(ValueError) as ei:
            f(obj)
        assert str(ei.value) == C[case]["error"], case
    with pytest.raises(ValueError) as ei:
        plot_rma_mv(mv, qqplot=True)
    assert str(ei.value) == C["stub.plot.rma.mv.qq"]["error"]
    glmm = {"class": ["rma.glmm", "rma"]}
    for case, f in (("stub.plot.rma.glmm", plot_rma_glmm), ("stub.qqnorm.rma.glmm", qqnorm_rma_glmm)):
        with pytest.raises(ValueError) as ei:
            f(glmm)
        assert str(ei.value) == C[case]["error"], case


def _gosh_cmp(name, g):
    ref = O["gosh"][name]
    errs, gap = [], plot_compare.Gap()
    reml = name == "gosh.REML"
    t2r = np.array([np.nan if isinstance(v, str) else v for v in ref["res"]["tau2"]], float)
    edge = reml & (t2r < 1e-10)      # REML at the tau2 = 0 boundary: R stops at threshold 1e-12 (iterative)
    pcols = list(g["res"])
    for j, (col, rv) in enumerate(ref["res"].items()):
        # coefficient columns by position: gosh_plot names them X1, X2, ... where R uses colnames(X) (known gap)
        pv = np.asarray(g["res"][col if col in g["res"] else pcols[j]], float)
        if reml and col in ("tau2", "tau"):
            rv = [v for v, e in zip(rv, edge) if not e]
            if col == "tau2":
                assert np.all(np.abs(pv[edge] - t2r[edge]) <= 1e-12), "REML boundary tau2 beyond threshold"
            pv = pv[~edge]
        plot_compare.cmp_vals(rv, pv, 1e-8 if reml else RTOL, gap, "res." + col, errs)
    plot_compare.cmp_vals(ref["incl"]["data"], np.asarray(g["incl"], float), 0, gap, "incl", errs)
    plot_compare.cmp_vals(ref["fit"], np.asarray(g["fit"], bool), 0, gap, "fit", errs)
    return errs


def test_gosh_python_matches_r():
    """The existing Python gosh() (gosh_plot) on the oracle's fits: uni DL/FE/REML/mods and the R error cases."""
    from metafor.rma_uni import rma_uni
    from metafor.gosh_plot import gosh
    yi, vi, x1 = np.array(D["yi"]), np.array(D["vi"]), np.array(D["x1"])
    CT = dict(threshold=1e-12, maxiter=1000)
    fits = {"gosh.DL": rma_uni(yi, vi, method="DL"), "gosh.FE": rma_uni(yi, vi, method="FE"),
            "gosh.REML": rma_uni(yi, vi, method="REML", control=CT),
            "gosh.mods": rma_uni(yi, vi, mods=x1, method="DL")}
    for name, fit in fits.items():
        errs = _gosh_cmp(name, gosh(fit))
        assert not errs, name + "\n" + "\n".join(errs[:8])
    with pytest.raises(ValueError) as ei:
        gosh(fits["gosh.DL"], subsets=1)
    assert str(ei.value) == O["gosh"]["gosh.err.subsets"]["error"]
