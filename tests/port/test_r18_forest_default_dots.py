# SPDX-License-Identifier: GPL-2.0-or-later
"""forest.default(): '...' (zzz=1, na.action="na.fail") reaches every drawing call, as in R 5.3-4.  R has no na.action
argument on forest.default(); the value goes through the dots to plot(), abline(), ... and is recorded there (the option
getOption("na.action") is what R honours).  Oracle: oracle_plots/oracle-cov-forest2.json.gz (real R, make_cov_forest2_oracle.R).
The older xfail in test_cov_forest2.py passes measure="RR" while R's c(yi[1:2], NA, yi[4:13]) drops the measure attribute; here
the call is made without it, as R was."""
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
import test_plots_forest_funnel as W  # noqa: E402
from metafor.forest_plot import forest_default  # noqa: E402

CASES = _op.load_json(_op.here("oracle_plots", "oracle-cov-forest2.json"))["cases"]
YI_NA = np.r_[W.yi[:2], np.nan, W.yi[3:]]

RUN = {
    "unknown": lambda: forest_default(W.yi, W.vi, slab=W.slab, zzz=1, measure="RR", draw=False),
    "na.fail": lambda: forest_default(YI_NA, W.vi, slab=W.slab, na_action="na.fail", draw=False),
}


@pytest.mark.parametrize("name", sorted(RUN))
def test_dots_reach_drawing_calls_as_in_r(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    plt.close("all")
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})} for r in res.trace.records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    plot_compare.compare_trace(CASES[name]["trace"], pt, plot_compare.RTOL_DEFAULT, errs, gap, skipped)
    assert not errs, "; ".join(errs[:6])
    key = {"unknown": "zzz", "na.fail": "na.action"}[name]
    assert any(key in r["args"] for r in pt)
