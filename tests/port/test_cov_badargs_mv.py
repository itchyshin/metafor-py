# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv() argument validation, warnings and structure edge cases against what R 5.3-4 does with the same calls
(data/cov_badargs_mv.txt, data/cov_badargs_mv_R.json; see badargs_common.py).  Differences from R are in KNOWN (strict xfail)."""
from importlib import import_module
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badargs_common as B  # noqa: E402

CASES, NS, CODE = B.load("mv")
KNOWN = {      # case name -> reason (the port differs from R; reported, not fixed)
    "mv.V.chr": "R accepts a character V vector (as.matrix coercion); the port raises 'not numeric'",
    "mv.W.chr": "R accepts a character W vector; the port raises 'not numeric'",
    "mv.control.gamma2init.bad": "gamma2.init = -1 makes R warn 'NaNs produced'; the port is silent",
    "mv.tau2.zero": "fixing one tau2 at 0 makes R warn about diag(V) non-positive entries; the port is silent",
}
MSG_OK = set()   # cases where both raise but the wording differs


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_rma_mv_matches_r(name, monkeypatch):
    if name == "mv.test.knha":
        # This oracle was generated in a fresh R session.
        monkeypatch.setattr(import_module("metafor.rma_mv"), "_KNHA_MV_WARN", True)
    B.check(name, CASES[name], CODE[name], NS, MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_rma_mv_known_divergence_from_r(name):
    B.check(name, CASES[name], CODE[name], NS)
