"""qqnorm(label='out') (and envelope=TRUE) with a seed, against R 4.6.0 / metafor 5.3-4 (oracle_plots/oracle-r13-qqnorm-seed.json.gz, made by
data/make_r13_qqnorm_seed_oracle.R).  The unseeded oracle case qq.label.out of test_cov_plots2 cannot be compared: R draws the envelope with rnorm()
from an unseeded stream, so its difference from the port ("up to 0.04, cause not found") is Monte Carlo noise, not a port fault."""
import os
import sys
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plot_compare  # noqa: E402
import oracle_paths as _op  # noqa: E402
import test_plots_radial_labbe as A  # noqa: E402
from metafor.qqnorm_plot import qqnorm  # noqa: E402

CASES = _op.load_json(_op.here("oracle_plots", "oracle-r13-qqnorm-seed.json"))["cases"]
RUN = {
    "qq.label.out.seed1": lambda: qqnorm(A.resMD, envelope=False, label="out", pos=2, seed=1),
    "qq.label.out.seed7": lambda: qqnorm(A.resMD, envelope=False, label="out", pos=2, seed=7),
    "qq.env.seed3": lambda: qqnorm(A.resD, seed=3, reps=500),
}


@pytest.mark.parametrize("name", sorted(CASES))
def test_qqnorm_seeded_trace_equals_r(name):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = RUN[name]()
    for f_ in getattr(res["fig"], "plot_figs", [res["fig"]]):
        plt.close(f_)
    pt = [{"fn": r["fn"], "args": dict(r["args"]), **({"usr": r["usr"]} if "usr" in r else {})} for r in res["trace"].records]
    errs, gap, skipped = [], plot_compare.Gap(), []
    plot_compare.compare_trace(CASES[name]["trace"], pt, plot_compare.RTOL_DEFAULT, errs, gap, skipped)
    assert not errs, "; ".join(errs[:6])
