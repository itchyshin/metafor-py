# SPDX-License-Identifier: GPL-2.0-or-later
"""A missing value in 'cluster' stops leave1out() and the rma.mv diagnostics, as in R (20 Dec 2026)."""
import numpy as np
import pytest

import metafor as mf
from behav20dec_live import r_run, same_stop

YI = np.linspace(-1, 1, 13)
VI = np.linspace(.01, .2, 13)
NUM = [float(i) for i in range(1, 14)]
STR = list("abcdefghijklm")


def _hole(v, z):
    v = list(v)
    v[2] = z
    return v


CLUSTERS = {"nan": _hole(NUM, float("nan")), "none_int": _hole(range(1, 14), None), "none_str": _hole(STR, None),
            "nan_str": _hole(STR, float("nan")), "all_none": [None] * 13, "nan_array": np.array(_hole(NUM, float("nan")))}
FUNS = ("leave1out", "rstandard", "rstudent", "cooks_distance", "dfbetas")


@pytest.fixture(scope="module")
def rec():
    body = "z <- 1:13; z[3] <- NA; "
    mv = "m <- rma.mv(yi, vi, random=~1|trial, data=dat); "
    return r_run({"leave1out": body + "leave1out(rma(yi, vi, data=dat), cluster=z)",
                  "rstandard": body + mv + "rstandard(m, cluster=z)", "rstudent": body + mv + "rstudent(m, cluster=z)",
                  "cooks_distance": body + mv + "cooks.distance(m, cluster=z)",
                  "dfbetas": body + mv + "dfbetas(m, cluster=z)"})


@pytest.mark.parametrize("cl", sorted(CLUSTERS))
@pytest.mark.parametrize("fun", FUNS)
def test_missing_cluster(rec, fun, cl):
    if fun == "leave1out":
        m = mf.rma(YI, VI)
    else:
        m = mf.rma_mv(YI, VI, random="~ 1 | trial", data={"trial": list(range(1, 14))})
    same_stop(lambda: getattr(mf, fun)(m, cluster=CLUSTERS[cl]), rec[fun])
