# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv(): the inner factor of a '~ inner | outer' term keeps the level order of a factor (R: factor(<factor>)).

R metafor 5.3-4 reference: dat.berkey1998, V built as in _berkey() below (row i of a trial block = (v1i, v2i)[i],
then symmetrised), rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct="UN", data=dat):
    outcome factor(levels=c("PD","AL")): beta 0.353428169950464 -0.339215179201163
                                          tau2 0.0117330250730117 0.0326513321978081  rho 0.608798661534699
    outcome character (levels AL, PD):    beta -0.339215180362153 0.35342816996253
                                          tau2 0.0326513204957968 0.0117330230408938  rho 0.608798575579503
Before the fix the port sorted the levels alphabetically (AL, PD) even for a factor, so tau2 came out reversed."""
import csv
import os
import warnings

import numpy as np

from metafor import rma_mv
from metafor.reshape import Factor

HERE = os.path.dirname(os.path.abspath(__file__))


def _berkey():
    with open(os.path.join(HERE, "data", "dat.berkey1998.csv"), newline="") as fh:
        rows = list(csv.DictReader(fh))
    d = {k: [r[k] for r in rows] for k in rows[0]}
    num = {k: np.array(d[k], dtype=float) for k in ("trial", "yi", "v1i", "v2i")}
    k = len(rows)
    V = np.zeros((k, k))
    for t in np.unique(num["trial"]):
        ix = np.flatnonzero(num["trial"] == t)
        for a, i in enumerate(ix):     # R: vcalc(..., rvars=c(v1i, v2i)): row i holds its row of the trial block
            for b, j in enumerate(ix):
                V[i, j] = (num["v1i"], num["v2i"])[b][i]
    V = (V + V.T) / 2
    return dict(trial=num["trial"], yi=num["yi"], outcome=d["outcome"]), V


def test_inner_factor_keeps_level_order():
    dat, V = _berkey()
    dat["outcome"] = Factor(dat["outcome"], levels=["PD", "AL"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_mv("yi", V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat)
    np.testing.assert_allclose(np.ravel(res.beta), [0.353428169950464, -0.339215179201163], rtol=1e-6)
    np.testing.assert_allclose(np.ravel(res.tau2), [0.0117330250730117, 0.0326513321978081], rtol=1e-5)
    np.testing.assert_allclose(np.ravel(res.rho), [0.608798661534699], rtol=1e-5)
    assert list(res.g_levels_f[0]) == ["PD", "AL"]


def test_character_inner_variable_stays_sorted():
    dat, V = _berkey()   # plain strings: R's factor() sorts them, AL before PD
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_mv("yi", V, mods="~ 0 + outcome", random="~ outcome | trial", struct="UN", data=dat)
    assert list(res.g_levels_f[0]) == ["AL", "PD"]
    np.testing.assert_allclose(np.ravel(res.tau2), [0.0326513204957968, 0.0117330230408938], rtol=1e-5)
