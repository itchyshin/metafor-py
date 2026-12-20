# SPDX-License-Identifier: GPL-2.0-or-later
"""Two inner variables in an '~ inner | outer' term of a plain structure: R's stop message (20 Dec 2026)."""
import numpy as np
import pytest

import metafor as mf
from behav20dec_live import r_run, same_stop

CASES = {"inner_plus_cs": ("two+one | grp", "CS"), "inner_plus_un": ("two+one | grp", "UN"),
         "inner_star": ("two*one | grp", "CS")}


@pytest.fixture(scope="module")
def rec():
    return r_run({k: 'rma.mv(yi, vi, random=~%s, struct="%s", data=dat)' % v for k, v in CASES.items()})


@pytest.mark.parametrize("name", sorted(CASES))
def test_two_inner(rec, name):
    f, st = CASES[name]
    data = {"grp": [i % 4 + 1 for i in range(13)], "two": ["x", "y"] * 6 + ["x"], "one": (["a", "b", "b"] * 5)[:13]}
    same_stop(lambda: mf.rma_mv(np.linspace(-1, 1, 13), np.linspace(.01, .2, 13), random="~ " + f, struct=st,
                                data=data), rec[name])
