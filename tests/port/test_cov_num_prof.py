# SPDX-License-Identifier: GPL-2.0-or-later
"""confint for location-scale and rma.mv fits, profile() and robust() against numbers and errors from R 5.3-4 on dat.bcg
(data/cov_num_prof.txt, data/cov_num_prof_R.json; see numcommon.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest
from metafor import _mv_optim as mvo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numcommon as N  # noqa: E402

CASES, ENV, CODE = N.load("prof")
KNOWN = {      # case name -> reason (the port differs from R; reported, not fixed)
    "cl.alpha.none": "confint(<model without scale part>, alpha = 1): R warns that 'alpha' is disregarded and returns the usual CI, the port raises TypeError",
    "cl.fixed": "confint(<ls model>, fixed = TRUE, random = FALSE): R warns \"Extra argument ('random') disregarded\", the port is silent",
    "cm.fixed": "confint(<rma.mv>, fixed = TRUE, random = FALSE): R warns \"Extra argument ('random') disregarded\", the port is silent",
    "pf.mv.gamma2": "profile(<rma.mv>, gamma2 = 1, steps = 4): R's refit fails at the last grid point (NA), the port returns a value there",
}
# both raise, only the wording differs
MSG_OK = {"cl.alpha.chr", "cm.bad.chr", "pf.mv.s2.chr", "pf.tau2.notfit", "rb.nonrma"}



@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_prof_match_r(name):
    N.check(name, CASES[name], CODE[name], ENV, rtol=3e-3 if name.startswith(("pf.alpha", "cl.")) else 1e-5, msg_ok=name in MSG_OK)


@pytest.mark.parametrize("name", [
    pytest.param(name, marks=pytest.mark.xfail(
        not (name == "pf.mv.gamma2" and mvo._DEFAULT_R_LINALG and mvo._R_LINALG),
        strict=True, reason=KNOWN[name]))
    for name in sorted(KNOWN)
])
def test_prof_known_divergence_from_r(name):
    N.check(name, CASES[name], CODE[name], ENV)
