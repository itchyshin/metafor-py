# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_uni.py (tau2 estimators with their fallbacks and failure messages, fixed tau2, location-scale starting values) against numbers and errors from R 5.3-4 on dat.bcg
(data/cov_num_est.txt, data/cov_num_est_R.json; see numcommon.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

CASES, ENV, CODE = N.load("est")
KNOWN = {}
MSG_OK = set()



@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_rma_uni_est_match_r(name):
    N.check(name, CASES[name], CODE[name], ENV, rtol=6e-3 if (".ls." in name or "ls" in name.split(".")) else 1e-5, msg_ok=name in MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_rma_uni_est_known_divergence_from_r(name):
    N.check(name, CASES[name], CODE[name], ENV)
