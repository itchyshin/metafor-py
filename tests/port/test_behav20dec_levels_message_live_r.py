# SPDX-License-Identifier: GPL-2.0-or-later
"""predict() of an rma.mv fit with non-existing tau2.levels: R's stop messages (20 Dec 2026)."""
import numpy as np
import pytest

import metafor as mf
from behav20dec_live import r_run, same_stop

CASES = {"name": ('"zz"', "zz"), "number": ("5", 5), "zero": ("0", 0), "one_bad_name": ('c("x","zz")', ["x", "zz"])}
FIT = 'm <- rma.mv(yi, vi, random=~two|grp, struct="HCS", data=dat); '


@pytest.fixture(scope="module")
def rec():
    return r_run({k: FIT + "predict(m, tau2.levels=%s)" % r for k, (r, _) in CASES.items()})


@pytest.mark.parametrize("name", sorted(CASES))
def test_tau2_levels_message(rec, name):
    data = {"grp": [i % 4 + 1 for i in range(13)], "two": ["x", "y"] * 6 + ["x"]}
    m = mf.rma_mv(np.linspace(-1, 1, 13), np.linspace(.01, .2, 13), random="~ two | grp", struct="HCS", data=data)
    same_stop(lambda: mf.predict(m, tau2_levels=CASES[name][1]), rec[name])
