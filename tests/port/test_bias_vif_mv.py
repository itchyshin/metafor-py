# SPDX-License-Identifier: GPL-2.0-or-later
"""vif() for rma.mv fits against R metafor 5.3-4: reestimate=TRUE and sim= with a known correlation matrix.

Oracle: tests/port/oracle_bias/oracle-vif-mv.json (made by make-vif-mv.R).  Tolerances are those of the
rma.mv optimiser (rtol 1e-6 for the (G)VIFs of refitted models).
"""
import json
import os
import sys
import warnings

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oracle_paths import oracle_path  # noqa: E402

from metafor import bias_tests as W  # noqa: E402
from metafor.rma_mv import rma_mv  # noqa: E402

with open(oracle_path("oracle_bias", "oracle-vif-mv.json")) as fh:
    _O = json.load(fh)
_D = _O["data"]
CASES = {c["id"]: c["out"] for c in _O["cases"]}
K = len(_D["yi"])
DAT = dict(yi=np.array(_D["yi"], float), vi=np.array(_D["vi"], float), ablat=np.array(_D["ablat"], float),
           year=np.array(_D["year"], float), alloc=np.array(_D["alloc"]), trial=np.arange(1, K + 1))
RM = 0.5 ** np.abs(np.subtract.outer(np.arange(K), np.arange(K)))
MODS = "~ ablat + year + alloc"


CTL = dict(optimizer="optim", optmethod="BFGS", reltol=1e-14)  # same as make-vif-mv.R: R's optim(), run to the optimum


def fit(method="REML", withR=True):
    kw = dict(R={"trial": (RM, [str(i) for i in range(1, K + 1)])}) if withR else {}
    mods = MODS if withR else "~ ablat + year"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_mv("yi", "vi", mods=mods, random="~ 1 | trial", data=DAT, method=method, control=CTL, **kw)


def vals(v):
    """R named lists arrive as JSON objects; take their values in order."""
    return list(v.values()) if isinstance(v, dict) else list(v)


def close(exp, got, rtol):
    e = np.array([np.nan if t is None else t for t in vals(exp)], float)
    g = np.array(got, float)
    assert e.shape == g.shape, (e, g)
    np.testing.assert_allclose(g, e, rtol=rtol, atol=1e-10, equal_nan=True)


def vifs_of(r):
    return [v["vif"] for v in r.vif]


@pytest.mark.parametrize("cid,kw,method,withR", [
    ("R-reest", dict(reestimate=True), "REML", True),
    ("R-reest-btt", dict(btt=[2, [3, 4]], reestimate=True), "REML", True),
    ("R-reest-ML", dict(reestimate=True), "ML", True),
    ("nR-reest", dict(reestimate=True), "REML", False),
])
def test_vif_mv_reestimate(cid, kw, method, withR):
    if "btt" in kw:
        kw = dict(kw, btt=[[2], [3, 4]])
    r = W.vif(fit(method, withR), **kw)
    close([o for o in CASES[cid]["vifs"]], r.vifs, 1e-6)
    close(CASES[cid]["sif"], [v["sif"] for v in r.vif], 1e-6)
    assert [str(c) for c in vals(CASES[cid]["coefs"])] == [v["coefs"] for v in r.vif]


@pytest.mark.parametrize("cid,nsim,seed,reest", [("R-sim", 25, 11, False), ("R-sim-reest", 15, 5, True)])
def test_vif_mv_sim_known_correlation(cid, nsim, seed, reest):
    r = W.vif(fit("REML", True), sim=nsim, seed=seed, reestimate=reest, progbar=False)
    o = CASES[cid]
    close(o["vifs"], r.vifs, 1e-6)
    sim_r = np.array([[np.nan if t is None else t for t in vals(row)] for row in o["sim"]], float)
    np.testing.assert_allclose(np.asarray(r.sim, float), sim_r, rtol=1e-6, atol=1e-8, equal_nan=True)
    close(o["prop"], r.prop, 1e-12)
