# SPDX-License-Identifier: GPL-2.0-or-later
"""emmprep() on rma.mh and rma.peto fits against live R 5.3-4 + emmeans 2.0.3 (oracle_r21_emmprep/make_oracle.R).

R does not refuse these classes.  It builds the grid from coef(x, type = "beta") and vcov(x, type = "beta"), neither of which
is defined for them, so the grid has bhat = NA and a 0 x 0 V, and emmeans() on it reports an estimate of 0 with SE 0.  The port
returns a working grid with the pooled log odds ratio.  Whether the port should copy R's NA grid is an OPEN OWNER DECISION
(planning/w5/py-emmprep-13dec/REPORT.md); the first group of tests pins what both sides agree on, the second states R's
behaviour and is expected to fail until the owner decides (xfail, not strict, so a decision to copy R turns it into a pass)."""
import json
from pathlib import Path

import numpy as np
import pytest

import metafor as mf

O = json.loads((Path(__file__).parent / "oracle_r21_emmprep" / "oracle.json").read_text())
DATA = {k: np.array(v) for k, v in O["data"].items()}


def _h(raw):
    return np.array([np.nan if s == "NA" else float(s) if s in ("Inf", "-Inf") else float.fromhex(s) for s in raw])


@pytest.fixture(scope="module", params=["mh", "peto"])
def pair(request):
    nm = request.param
    fit = (mf.rma_mh if nm == "mh" else mf.rma_peto)(ai="ai", bi="bi", ci="ci", di="di", data=DATA)
    return O[nm], mf.emmprep(fit), fit


def test_grid_levels_linfct_df_sigma_tran_match_r(pair):
    r, g, _ = pair
    assert list(g.levels) == r["levels_names"]
    assert np.array_equal(np.atleast_2d(g.linfct).ravel(), _h(r["linfct"]))
    assert list(g.names) == r["linfct_colnames"]
    assert g.df == float(r["df"][0]) and g.sigma == _h(r["sigma"])[0] and g.tran == r["tran"]


def test_port_grid_is_the_pooled_estimate(pair):
    # not a claim about R: what the port returns today (R: NA and a 0 x 0 V, see below)
    r, g, fit = pair
    assert np.isclose(g.bhat["(Intercept)"], _h(r["pooled_estimate"])[0], rtol=1e-12)
    assert np.atleast_2d(g.V).shape == (1, 1)


@pytest.mark.xfail(strict=False, reason="OWNER DECISION pending: R's emmprep() of rma.mh/rma.peto returns an NA grid (R fault, not copied so far)")
def test_slots_follow_r_na_grid(pair):
    r, g, _ = pair
    assert np.isnan(_h(r["bhat"])[0])
    assert np.isnan([g.bhat[n] for n in g.names]).all()
    assert np.atleast_2d(g.V).shape == tuple(r["V_dim"])


@pytest.mark.xfail(strict=False, reason="OWNER DECISION pending: R's emmeans() on that NA grid prints estimate 0 and SE 0")
def test_emmeans_on_the_na_grid_follows_r(pair):
    r, g, _ = pair
    s = g.emmeans("1")
    assert np.allclose(np.ravel(s["emmean"]), _h(r["emm_estimate"]), atol=1e-12)
    assert np.allclose(np.ravel(s["SE"]), _h(r["emm_se"]), atol=1e-12)
