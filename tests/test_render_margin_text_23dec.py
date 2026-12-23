"""The text below the axis stays inside the picture, and a forest plot with few rows gets the same width as others."""
import numpy as np
import pytest

mpl = pytest.importorskip("matplotlib")
mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import metafor as mf  # noqa: E402
from metafor.plot_render import render  # noqa: E402

LAB = "Subgroup mean effect (95% CI)"


def _inside(fig, ax, text):
    fig.canvas.draw()
    hit = [t for t in ax.texts if t.get_text() == text]
    assert len(hit) == 1
    box = hit[0].get_window_extent()
    assert box.y0 >= 0 and box.x0 >= 0 and box.x1 <= fig.bbox.width


@pytest.mark.parametrize("k", [1, 2, 4, 5, 6, 13])
@pytest.mark.parametrize("figsize", [None, (7, 3.5), (6, 2.5)])
def test_forest_xlab_inside(k, figsize):
    trace = mf.forest(np.linspace(0.1, 0.4, k), sei=np.full(k, 0.1), xlab=LAB, header=True, draw=False)["trace"]
    fig, ax = render(trace) if figsize is None else render(trace, figsize=figsize)
    _inside(fig, ax, LAB)
    if figsize is None:
        assert tuple(fig.get_size_inches()) == (9.0, 6.4)
    plt.close(fig)


def test_large_label_and_two_lines():
    trace = mf.forest([0.1, 0.2], sei=[0.1, 0.1], xlab="A\nB", cex_lab=2, draw=False)["trace"]
    fig, ax = render(trace, figsize=(7, 3.5))
    _inside(fig, ax, "A\nB")
    plt.close(fig)
