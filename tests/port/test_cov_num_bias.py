# SPDX-License-Identifier: GPL-2.0-or-later
"""bias_tests.py (regtest, ranktest, fsn, tes, hc, hettest, trimfill, vif) against numbers and errors from R 5.3-4 on dat.bcg
(data/cov_num_bias.txt, data/cov_num_bias_R.json; see numcommon.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

CASES, ENV, CODE = N.load("bias")
KNOWN = {      # case name -> reason (the port differs from R; reported, not fixed)
    "fs.alpha.bad": "fsn(alpha = c(0.1, 0.2)): R uses the first value, the port raises TypeError",
    "ht.init.len": "hettest(control = list(tau2i.init = <wrong length>)) with the score test: R ignores it, the port validates it and raises",
    "ht.init.na": "hettest(control = list(tau2i.init = NA...)) with the score test: R ignores it, the port raises",
    "ht.init.neg": "hettest(control = list(tau2i.init = negative)) with the score test: R ignores it, the port raises",
    "ht.method.ml": "hettest(<model>, method = 'ML'): R warns that 'method' is ignored for a model object, the port stays silent",
    "rt.noni": "regtest(<model without ni>, predictor = 'ni'): R runs (returns a result), the port raises 'No sample size information available'",
    "te.nonpos.vi": "tes() with a zero sampling variance: R stops with 'missing value where TRUE/FALSE needed', the port returns NaN",
}
# both raise, only the wording differs
MSG_OK = {"fs.x.bad", "ht.x.bad", "rk.x.bad", "rt.x.bad", "te.x.bad", "rt.data.badvar", "rt.subset.bad", "vf.nonrma"}



@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_bias_tests_match_r(name):
    N.check(name, CASES[name], CODE[name], ENV, rtol=1e-4 if name.startswith("vm.reestimate") else 1e-5, msg_ok=name in MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_bias_tests_known_divergence_from_r(name):
    N.check(name, CASES[name], CODE[name], ENV)
