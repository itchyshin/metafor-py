# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm(measure="OR", model="UM.RS") on data with cells without events: the Wald heterogeneity test against R.

Oracle: tests/port/data/glmm_umrs_zero_cell_r534.json (make_glmm_umrs_zero_cell_oracle.R; R 4.6.0, metafor 5.3-4,
lme4 2.0-1, macOS arm64).  The counts are integers and R's results are stored as hexadecimal doubles, so both sides
work from the same numbers.

On the exact path (macOS arm64) the finite-difference Hessian of glmer()'s second stage is formed in R's order of
operations, so the choice between that Hessian and the RX matrix falls where R's falls.  Until 21 December 2026 a
Hessian with a flat diagonal entry was never used there; that rule made QE.Wld differ from R on these four data sets
(dat.nielweise2007: R 12.9204003281, this package 12.9667669247).  The rule now applies only to the other path, which
is the default on every other platform; there R itself gives other values (it is not reproducible across platforms
for this statistic), so the comparison is made on the exact path only.

Run:  python3 -m pytest tests/port/test_glmm_umrs_zero_cell_r.py"""
import json
import os
import warnings

import numpy as np
import pytest

from metafor import _glmm_lme4 as L
from metafor.rma_glmm import rma_glmm

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "glmm_umrs_zero_cell_r534.json")) as _fh:
    O = json.load(_fh)
CASES = [k for k in O if k != "session"]
H = float.fromhex


def test_oracle_has_nielweise_and_three_more_tables_with_zero_cells():
    assert CASES[0] == "dat.nielweise2007" and len(CASES) == 4
    for nm in CASES:
        d = O[nm]
        assert min(min(d["ai"]), min(d["ci"])) == 0
    assert abs(H(O["dat.nielweise2007"]["QE.Wld"]) - 12.9204003281) < 1e-10


@pytest.mark.skipif(not L._EXACT, reason="R's values are matched on the exact glmer path (default on macOS arm64) only")
@pytest.mark.parametrize("nm", CASES)
def test_umrs_wald_heterogeneity_test_equals_r(nm):
    d = O[nm]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_glmm(measure="OR", model="UM.RS", ai=d["ai"], bi=d["bi"], ci=d["ci"], di=d["di"], drop00=bool(d["drop00"]))
    assert res.k == d["k"]
    np.testing.assert_allclose(res.QE_Wld, H(d["QE.Wld"]), rtol=1e-6)
    np.testing.assert_allclose(res.QEp_Wld, H(d["QEp.Wld"]), rtol=1e-5)
    np.testing.assert_allclose(res.QE_LRT, H(d["QE.LRT"]), rtol=1e-8)
    np.testing.assert_allclose(np.ravel(res.beta)[0], H(d["beta"]), rtol=1e-8)
    np.testing.assert_allclose(np.ravel(res.se)[0], H(d["se"]), rtol=1e-8)
    np.testing.assert_allclose(res.tau2, H(d["tau2"]), rtol=1e-7)
