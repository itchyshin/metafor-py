# SPDX-License-Identifier: GPL-2.0-or-later
"""S4: funnel() / forest() plot data and figures against the R oracle (BCG, metafor 5.3-4).

The oracle holds the numbers R's funnel() / forest() return (no pixels).  Parity target: those
numbers at rtol 1e-8.  The figure tests only check that matplotlib artists are produced.
"""
import json
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from metafor import rma
from metafor._plot_utils import r_pretty
from metafor._forest import forest
from metafor._funnel import funnel

import oracle_paths as _op  # noqa: E402
ORACLE = _op.here("oracle_stage", "oracle-s4s7.json")
with open(ORACLE) as fh:
    _O = json.load(fh)

RTOL, ATOL = 1e-8, 1e-12
_CTL = dict(threshold=1e-12, maxiter=1000)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    RES = rma(_O["yi"], _O["vi"], method="REML", control=_CTL, measure="RR")
    RESM = rma(_O["yi"], _O["vi"], mods=_O["ablat"], method="REML", control=_CTL, measure="RR")
TRIAL = _O["trial"]


def _close(a, b, rtol=RTOL, atol=ATOL, what=""):
    a = np.ravel(np.asarray(a, float))
    b = np.ravel(np.asarray(b, float))
    assert a.shape == b.shape, "%s: shape %s vs %s" % (what, a.shape, b.shape)
    err = np.abs(a - b) - (atol + rtol * np.abs(b))
    assert np.all(err <= 0), "%s: max abs diff %.3g, max rel diff %.3g" % (
        what, np.max(np.abs(a - b)), np.max(np.abs(a - b) / np.maximum(np.abs(b), 1e-300)))


def test_ci_bounds_match_oracle():
    _close(RES.ci_lb, _O["ci"]["ci_lb"], what="ci.lb")
    _close(RES.ci_ub, _O["ci"]["ci_ub"], what="ci.ub")


def _check_funnel(yaxis, key):
    o = _O["plotdata"][key]
    f = funnel(RES, yaxis=yaxis, draw=False)
    _close(f["x"], o["x"], what=key + " x")
    _close(f["y"], o["y"], what=key + " y")
    assert list(f["slab"]) == list(o["slab"])


def test_funnel_sei_data():
    _check_funnel("sei", "funnel.sei")


def test_funnel_vi_data():
    _check_funnel("vi", "funnel.vi")


def test_funnel_seinv_data():
    _check_funnel("seinv", "funnel.seinv")


def test_funnel_reference_bound():
    # the oracle's "funnel.args" is beta - 1.96*se of the first study, i.e. R's qnorm(.975) arithmetic
    lb = float(np.ravel(RES.beta)[0]) - 1.96 * np.sqrt(RES.vi[0])
    _close(lb, _O["plotdata"]["funnel.args"]["ci.lb"], what="funnel ref bound")


def test_funnel_draws_figure():
    f = funnel(RES, yaxis="sei", label="out", slab=TRIAL)
    assert f.fig is not None and f.ax is f["ax"]
    # one marker per study (the renderer draws each point as its own marker line)
    assert sum(1 for ln in f.ax.lines if ln.get_marker() not in (None, "None", "")) == 13
    assert f.ax.get_ylim()[0] > f.ax.get_ylim()[1], "sei axis must be inverted (0 at the top)"
    assert f.ax.get_ylabel() == "Standard Error" and f.ax.get_xlabel() == "Log Risk Ratio"
    plt.close(f.fig)
    # a few more options must run without error
    for kw in (dict(yaxis="vi"), dict(yaxis="seinv", level=[90, 95, 99]), dict(yaxis="wi"), dict(addtau2=True),
               dict(refline2=0.0), dict(xlim=[-3, 2], at=[-2, -1, 0, 1], atransf=np.exp)):
        g = funnel(RES, **kw)
        plt.close(g.fig)


def test_funnel_meta_regression_uses_residuals():
    from metafor.uni_methods import rstandard
    rs = rstandard(RESM)
    f = funnel(RESM, draw=False)
    _close(f["x"], rs["resid"], what="resid")
    _close(f["y"], rs["se"], what="se of resid")
    assert funnel(RESM, draw=False, type="rstudent")["x"].shape == (13,)


def _check_forest(res, key, **kw):
    o = _O["plotdata"][key]
    f = forest(res, slab=TRIAL, draw=False, **kw)
    for name in ("xlim", "alim", "at", "ylim", "rows", "cex", "cex.lab", "cex.axis", "textpos", "areas"):
        _close(f[name], o[name], what="%s %s" % (key, name))
    assert o["ilab.xpos"] == [] and f["ilab.xpos"] is None
    assert o["ilab.pos"] == [] and f["ilab.pos"] is None


def test_forest_plot_data():
    _check_forest(RES, "forest")


def test_forest_plot_data_order_obs():
    _check_forest(RES, "forest.obs", order="obs")


def test_forest_plot_data_meta_regression():
    _check_forest(RESM, "forest.mods")


def test_forest_order_obs_sorts_studies():
    f = forest(RES, slab=TRIAL, order="obs")
    # R: sort.vec = order(yi) is assigned to rows k:1, so the smallest yi is drawn at the TOP
    order = np.argsort(RES.yi, kind="stable")
    # the study labels are R's text(textpos[1], rows, slab, pos=4) call
    rec = [r for r in f["trace"] if r["fn"] == "text" and r["args"].get("pos") == 4
           and np.size(r["args"].get("labels")) == len(TRIAL)][0]
    y_of = {str(s): float(y) for s, y in zip(rec["args"]["labels"], np.ravel(rec["args"]["y"]))}
    ys = [y_of[str(TRIAL[i])] for i in order]
    assert ys == sorted(ys, reverse=True), "studies must appear in increasing yi order from the top"
    plt.close(f.fig)


def test_forest_draws_expected_text():
    f = forest(RES, slab=TRIAL, atransf=np.exp, showweights=True, addpred=True)
    txt = [t.get_text() for t in f.ax.texts]
    assert "Random-Effects Model" in txt and "Study" in txt
    b = float(np.ravel(RES.beta)[0])
    expect = "%.2f [%.2f, %.2f]" % (np.exp(b), np.exp(_O["ci"]["ci_lb"]), np.exp(_O["ci"]["ci_ub"]))
    assert any(expect in t for t in txt), (expect, txt[-5:])
    assert any(t.strip().startswith("100%") for t in txt), "summary weight 100%"
    assert [t.get_text() for t in f.ax.get_xticklabels()][3] == "1"           # exp(0) on the log axis
    plt.close(f.fig)


def test_forest_default_slab_and_options_run():
    r2 = rma(_O["yi"][:6], _O["vi"][:6], method="REML", control=_CTL, measure="RR")
    f = forest(r2, shade="zebra", header=["Trial", "RR"], xlab="Effect", ilab=np.arange(6), ilab_lab=["n"],
               predstyle="polygon")
    assert any(t.get_text() == "Study 1" for t in f.ax.texts)
    plt.close(f.fig)
    f = forest(RESM, addfit=True, annotate=False, xlim=[-9, 6], alim=[-3, 2], olim=[-2.5, 1.5])
    assert f["alim"] == [-3, 2] and f["xlim"] == [-9, 6]
    plt.close(f.fig)
    f = forest(RES, slab=TRIAL, rows=np.arange(20, 7, -1), ylim=-3, draw=False)
    assert f["ylim"][0] == -3 and f["rows"].max() == 20


def test_r_pretty_known_values():
    assert np.allclose(r_pretty(0, 10, 5), [0, 2, 4, 6, 8, 10])
    assert np.allclose(r_pretty(0, 1, 5), [0, 0.2, 0.4, 0.6, 0.8, 1])
    assert np.allclose(r_pretty(0, 100, 4), [0, 20, 40, 60, 80, 100])
