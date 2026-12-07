# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv.py (predict_rma_mv and the extractor methods of rma.mv fits) against numbers and errors from R 5.3-4 on dat.bcg
(data/cov_num_mv.txt, data/cov_num_mv_R.json; see numcommon.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

CASES, ENV, CODE = N.load("mv")
# cooks_distance() returns a NamedVec (a dict subclass), where .values is the dict method
for _k in ("mv.cooks", "mv.cooks.cluster"):
    CODE[_k] = CODE[_k].replace(".values, float)", ".to_numpy(), float)")
KNOWN = {      # case name -> reason (the port differs from R; reported, not fixed)
    "pm.D.gamma.err": "predict(<model without gamma2>, gamma2.levels = 1): R warns that 'tau2.levels' and 'gamma2.levels' are ignored, the port stays silent",
}
# both raise, only the wording differs: R names tau^2 where the port writes 'tau2.levels'; R's hetvar message prints a wrong length (1)
MSG_OK = {"pm.D.levels.bad", "pm.hetvar.len"}
LOOSE = {"mv.dfbetas"}   # leave-one-cluster-out refits: optimiser noise of about 2e-4 relative



@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_rma_mv_match_r(name):
    N.check(name, CASES[name], CODE[name], ENV, rtol=1e-3 if name in LOOSE else 1e-5, msg_ok=name in MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_rma_mv_known_divergence_from_r(name):
    N.check(name, CASES[name], CODE[name], ENV)
