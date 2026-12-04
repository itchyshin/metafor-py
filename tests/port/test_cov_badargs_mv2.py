# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_mv() argument validation, warnings and structure edge cases, part 2 (random formulas, R and dist matrices, struct and starting values) against what R 5.3-4 does with the same calls
(data/cov_badargs_mv2.txt, data/cov_badargs_mv2_R.json; see badargs_common.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badargs_common as B  # noqa: E402

CASES, NS, CODE = B.load("mv2")
KNOWN = {}
MSG_OK = {"mv2.dist.gcd"}   # cases where both raise but the wording differs


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_rma_mv_matches_r(name):
    B.check(name, CASES[name], CODE[name], NS, MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_rma_mv_known_divergence_from_r(name):
    B.check(name, CASES[name], CODE[name], NS)
