# SPDX-License-Identifier: GPL-2.0-or-later
"""uni_methods.py (confint, predict, rstandard, leave1out, anova, vcov) against numbers and errors from R 5.3-4 on dat.bcg
(data/cov_num_uni.txt, data/cov_num_uni_R.json; see numcommon.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

CASES, ENV, CODE = N.load("uni")
KNOWN = {
    "ci.qp.negmin": "tau2.min = -0.02 (below -min(vi)) for the Q-profile CI: R warns that the iterative search failed and returns NA bounds, the port raises 'Some marginal variances are negative'",
}   # case name -> reason (the port differs from R; reported, not fixed)
MSG_OK = {"ci.genq.notgq", "pr.hetvar.len"}  # R prints a wrong length (1) in its hetvar message   # both raise, wording differs


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_uni_methods_match_r(name):
    N.check(name, CASES[name], CODE[name], ENV, rtol=6e-3 if (".ls." in name or "ls" in name.split(".")) else 1e-5, msg_ok=name in MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_uni_methods_known_divergence_from_r(name):
    N.check(name, CASES[name], CODE[name], ENV)
