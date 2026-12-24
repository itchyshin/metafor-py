"""forest(refline=<several values>) draws one line for each value, as R does (is.numeric(refline))."""
import numpy as np
import pytest

mpl = pytest.importorskip("matplotlib")
mpl.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import metafor as mf  # noqa: E402
from metafor.plot_render import render  # noqa: E402

YI, VI = np.array([-0.9, -1.6, -1.3, -1.4]), np.array([0.3, 0.2, 0.4, 0.02])


def _calls():
    fit = mf.rma(YI, VI)
    return {"rma": lambda **k: mf.forest(fit, **k), "default": lambda **k: mf.forest(YI, vi=VI, **k),
            "cumul": lambda **k: mf.forest(mf.cumul(fit), **k)}


def _vlines(ax, x):
    n = 0
    for ln in ax.lines:
        xd = np.asarray(ln.get_xdata(), float)
        n += len(xd) == 2 and xd[0] == xd[1] == x and ln.get_linestyle() != "-"
    for col in ax.collections:
        for s in getattr(col, "get_segments", lambda: [])():
            s = np.asarray(s, float)
            n += len(s) == 2 and s[0][0] == s[1][0] == x
    return n


@pytest.mark.parametrize("kind", ["rma", "default", "cumul"])
@pytest.mark.parametrize("ref, want", [([0, -1, -2], [0, -1, -2]), (np.array([0.0, np.nan, -1.0]), [0, -1]), (0, [0]),
                                       ([-1], [-1]), ([0, None], [0]), (np.nan, []), (None, [])])
def test_reflines(kind, ref, want):
    fig, ax = render(_calls()[kind](refline=ref, draw=False)["trace"])
    assert [v for v in (0, -1, -2) if _vlines(ax, v)] == want
    plt.close(fig)
