"""Rendered multi-panel figures must not have overlapping text.

Regression test for the profile plot of an rma.mv fit with several components: each panel's x label ran into the
title of the panel below it.  The check draws the figure with matplotlib's Agg renderer and compares the bounding
boxes of every title, axis label and tick label.
"""
import numpy as np
import pytest

matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import metafor as mf  # noqa: E402


def _text_boxes(fig, ticks=True):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    out = []
    for ax in fig.axes:
        items = [ax.title, ax.xaxis.label, ax.yaxis.label]
        if ticks:
            items += [t for t in ax.get_xticklabels() + ax.get_yticklabels() if t.get_visible()]
        for t in items:
            if t.get_visible() and t.get_text():
                out.append((t.get_text(), t.get_window_extent(r)))
    return out


def _overlaps(fig, ticks=True):
    boxes = _text_boxes(fig, ticks)
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i][1], boxes[j][1]
            if a.overlaps(b) and a.intersection(a, b).width > 1 and a.intersection(a, b).height > 1:
                bad.append((boxes[i][0], boxes[j][0]))
    return bad


@pytest.fixture(scope="module")
def berkey_profile():
    datb = mf.load_dataset("dat.berkey1998")
    blocks = [np.array(datb.loc[datb["trial"] == t, ["v1i", "v2i"]]) for t in datb["trial"].unique()]
    resb = mf.rma_mv(datb["yi"], mf.bldiag(*blocks), mods="~ 0 + outcome", random="~ outcome | trial",
                     struct="UN", data=datb, method="ML")
    return mf.profile(resb, steps=6, progbar=False, plot=False)


@pytest.mark.parametrize("size", [(6.4, 6.4), (9, 7), (9, 10)])
def test_profile_panels_text_does_not_overlap(berkey_profile, size):
    p = mf.plot_profile(berkey_profile, cline=True)
    fig = p["fig"]
    fig.set_size_inches(*size)        # resizing after drawing, as the docs pages do
    try:
        assert len(fig.axes) == 3
        assert _overlaps(fig) == []
    finally:
        plt.close(fig)


def test_profile_short_canvas_titles_clear_of_axis_labels(berkey_profile):
    # the reported case: three stacked panels on a short 12 x 4.5 in canvas; every x label ran into the next title
    p = mf.plot_profile(berkey_profile, cline=True)
    fig = p["fig"]
    fig.set_size_inches(12, 4.5)
    try:
        assert _overlaps(fig, ticks=False) == []
    finally:
        plt.close(fig)


def test_profile_panel_labels_are_typeset(berkey_profile):
    p = mf.plot_profile(berkey_profile)
    try:
        titles = [ax.get_title() for ax in p["fig"].axes]
        assert titles[0] == "Profile Plot for $\\tau_{1}^2$"
        assert titles[2] == "Profile Plot for $\\rho$"
        assert all(ax.title.get_fontweight() in ("normal", 400) for ax in p["fig"].axes)
    finally:
        plt.close(p["fig"])


def test_plot_rma_four_panels_text_does_not_overlap():
    d = mf.load_dataset("dat.bcg")
    dat = mf.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
    res = mf.rma(dat["yi"], dat["vi"])
    p = mf.plot_rma(res)
    fig = p["fig"]
    try:
        assert _overlaps(fig) == []
    finally:
        plt.close(fig)
