# SPDX-License-Identifier: GPL-2.0-only
"""Plots of rma_mh fits without a usable estimate: stop where R metafor 5.3-4 stops, with R's message.

R stops inside base graphics (plot.window(), seq(), qqnorm()) when the pooled estimate is missing.  The calls and
R's outcome ("OK" or the message) are in ``oracle_round2_post/post12_r.out`` (script ``post12.R``).  The three
regplot() lines of that file are not tested: R stops there because a moderator matrix without column names in a
model without intercept leaves ``colnames(X)`` empty, while the fit here names such columns "1", "2", ...
"""
import os
import warnings

import pytest

matplotlib = pytest.importorskip("matplotlib")
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import metafor as mf  # noqa: E402

DATA = dict(A0=dict(ai=[0, 0, 0, 0, 0], bi=[128, 153, 151, 68, 58], ci=[46, 44, 50, 35, 49], di=[76, 99, 146, 87, 104]),
            BIG=dict(ai=[2600000, 4200000, 2800000, 1900000, 1200000], bi=[12800000, 15300000, 15100000, 6800000, 5800000],
                     ci=[4600000, 4400000, 5000000, 3500000, 4900000], di=[7600000, 9900000, 14600000, 8700000, 10400000]),
            K1=dict(ai=[0], bi=[25], ci=[3], di=[30]), T3=dict(ai=[8], bi=[0], ci=[0], di=[5]),
            T21=dict(ai=[5, 1, 2], bi=[0, 7, 0], ci=[7, 5, 6], di=[0, 0, 0]))
RV = [ln.rstrip("\n").split("\t") for ln in
      open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "oracle_round2_post", "post12_r.out"))]
RV = [(t, r) for t, r in RV if not t.startswith("regplot")]


def test_number_of_calls():
    assert len(RV) == 90


@pytest.mark.parametrize("tag,ref", RV, ids=[t for t, _ in RV])
def test_plot_stops_as_in_r(tag, ref):
    dn, m, op = tag.split(".")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_mh(measure=m, **DATA[dn])
        if ref == "OK":
            getattr(mf, op)(f)
        else:
            with pytest.raises(Exception) as e:
                getattr(mf, op)(f)
            assert ref in str(e.value)
    plt.close("all")
