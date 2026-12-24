# SPDX-License-Identifier: GPL-2.0-or-later
"""matreg(), predict.matreg() and vcalc() argument validation, errors and warnings against what R 5.3-4 does with the same calls
(data/cov_badargs_mat.txt, data/cov_badargs_mat_R.json; see badargs_common.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badargs_common as B  # noqa: E402

CASES, NS, CODE = B.load("mat")
KNOWN = {}
MSG_OK = {"vc.rvars.range"}   # both raise; R counts the 6 columns of the ablat:year range, the port fails earlier with a different message   # cases where both raise but the wording differs


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_mat_matches_r(name):
    B.check(name, CASES[name], CODE[name], NS, MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_mat_known_divergence_from_r(name):
    B.check(name, CASES[name], CODE[name], NS)
