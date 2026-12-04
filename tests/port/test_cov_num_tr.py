# SPDX-License-Identifier: GPL-2.0-or-later
"""transfer modules against numbers and errors from R 5.3-4 on dat.bcg
(data/cov_num_tr.txt, data/cov_num_tr_R.json; see numcommon.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

CASES, ENV, CODE = N.load("tr")
KNOWN = {"lr.blup.lglbad": "list.rma[<logical shorter than the table>]: R recycles the index, the port raises IndexError", "mf.ll.z": "logLik() of a matreg fit without a sigma estimate (V given): R warns and returns NULL, the port raises", "mf.aic.z": "same for AIC()", "mf.bic.z": "same for BIC()", "mf.sigma.z": "same for sigma()", "dm.list": "deltamethod(fun returning a list): R stops (not an atomic vector), the port accepts a dict of numbers"}
# both raise, only the wording differs (3-d newmods)
MSG_OK = {"mr.pr.arr3", "dm.nocoef", "dm.vcov.3d"}
LOOSE = {"re.gen"}   # leave-one-cluster-out refits: optimiser noise of about 2e-4 relative



@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_tr_match_r(name):
    N.check(name, CASES[name], CODE[name], ENV, rtol=1e-3 if name in LOOSE else 1e-5, msg_ok=name in MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_tr_known_divergence_from_r(name):
    N.check(name, CASES[name], CODE[name], ENV)
