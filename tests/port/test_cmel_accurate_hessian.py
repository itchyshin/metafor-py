# SPDX-License-Identifier: GPL-2.0-or-later
"""CM.EL (rma_glmm, model = "CM.EL", measure = "OR"): the ML standard errors, Wald tests and QE.Wld come from an accurate
Hessian, not from R's noisy default one.  Owner ruling of 16 December 2026 (option B of planning/w5/cmel-sheet-16dec/SHEET.md).

R's default hessianCtrl (numDeriv, r = 16) is noise limited on this likelihood: R's own other settings (r = 4, 6, 8, 12,
hesspack = "pracma", hesspack = "calculus") agree with one another to about 1e-7 and the default is the outlier.  For
dat.bcg R prints QE.Wld = 268.45 at its default against 163.09 from the other settings and from the exact closed form.
This package does not copy R's default; it must match R's own non-default values.

Reference values: R 4.6.0, metafor 5.3-4, vecLib BLAS, measured on 16 December 2026 by planning/w5/cmel-sheet-16dec/evidence/
cmel-stab.R (dat.bcg; log-stab.txt) and cmel-stab2.R (the three small data sets; log-stab2.txt).  The R columns used are the
non-default ones (r = 4, r = 8, pracma, calculus); the default column is kept only to show that it is NOT the target.
"""
import json
import os
import warnings

import numpy as np
import pytest

from metafor.rma_glmm import rma_glmm

_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "oracle_pyfix20", "oracle-pyfix20.json")) as _fh:
    _B = {k: np.array(v, float) for k, v in json.load(_fh)["data"]["bcg"].items()}

_SMALL = {
    "pcT": ([10, 8, 15, 3, 12, 7, 9, 20], [90, 92, 85, 97, 88, 93, 91, 80], [5, 9, 6, 7, 4, 10, 8, 12], [95, 91, 94, 93, 96, 90, 92, 88]),
    "rtT": ([12, 9, 16, 4, 13, 8, 10, 21], [88, 91, 84, 96, 87, 92, 90, 79], [6, 10, 7, 8, 5, 11, 9, 13], [94, 90, 93, 92, 95, 89, 91, 87]),
    "usD": ([20, 5, 30, 8, 25, 9, 12, 6, 28, 4], [40, 35, 40, 27, 40, 36, 38, 24, 47, 21], [10, 9, 12, 15, 10, 13, 19, 12, 8, 10],
            [50, 32, 57, 18, 52, 33, 29, 17, 66, 14]),
}
_DATA = {"bcg": (_B["tpos"], _B["tneg"], _B["cpos"], _B["cneg"]), **{k: tuple(np.array(x, float) for x in v) for k, v in _SMALL.items()}}

# se, se.tau2, QE.Wld of R at hessianCtrl r = 4 / r = 8 / pracma / calculus (the settings that agree), and R's default
_R = {
    "bcg": dict(se=[0.1800721054, 0.1800721584, 0.1800721554, 0.1800721584], se_tau2=[0.1612110407, 0.1612119643, 0.1612119523, 0.1612119643],
                wld=[163.0902445, 163.2686359, 163.0932162, 163.107405], default=dict(se=0.1800660396, wld=268.4537033)),
    "pcT": dict(se=[0.2095808646, 0.2095808851, 0.2095808902, 0.2095808849], se_tau2=[0.19657434, 0.19657436, 0.19657461, 0.19657436],
                wld=[10.790132] * 4, default=dict(se=0.209586977, wld=10.789798)),
    "rtT": dict(se=[0.1898449543, 0.1898449305, 0.1898449304, 0.1898449299], se_tau2=[0.15964715, 0.1596471, 0.15964708, 0.1596471],
                wld=[10.173229] * 4, default=dict(se=0.189864207, wld=10.176882)),
    "usD": dict(se=[0.3435458067, 0.3435454044, 0.3435452935, 0.3435453235], se_tau2=[0.52384113, 0.52372769, 0.52372769, 0.5237277],
                wld=[47.198112, 47.198112, 47.198105, 47.198112], default=dict(se=0.3629911205, wld=47.204861)),
}


def _fit(nm):
    a, b, c, d = _DATA[nm]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return rma_glmm(measure="OR", ai=a, bi=b, ci=c, di=d, model="CM.EL")


@pytest.mark.parametrize("nm", sorted(_R))
def test_se_matches_r_non_default_hessian(nm):
    """se within 2e-6 (relative) of R's non-default value (R's own r = 4 .. pracma spread is below 1.2e-6 on these sets)."""
    se = float(np.ravel(_fit(nm).se)[0])
    ref = float(np.median(_R[nm]["se"]))
    assert abs(se - ref) / ref < 2e-6, (nm, se, ref)


@pytest.mark.parametrize("nm", sorted(_R))
def test_se_tau2_matches_r_non_default_hessian(nm):
    """se.tau2 within 3e-6 (relative) of R's non-default value (R's own spread among r = 4, 8, pracma, calculus is 3e-4 on usD, whose usD tolerance is 5e-5 around the median, and 1.3e-6 elsewhere)."""
    f = _fit(nm)
    ref = float(np.median(_R[nm]["se_tau2"]))
    tol = 5e-5 if nm == "usD" else 3e-6
    assert abs(float(f.se_tau2) - ref) / ref < tol, (nm, float(f.se_tau2), ref)


@pytest.mark.parametrize("nm", sorted(_R))
def test_qe_wld_matches_r_non_default_settings(nm):
    """QE.Wld within R's own non-default range, widened by 1e-5 (bcg: 163.0902 to 163.2686 across r = 4 .. 8, pracma, calculus)."""
    w = float(_fit(nm).QE_Wld)
    lo, hi = min(_R[nm]["wld"]), max(_R[nm]["wld"])
    assert lo * (1 - 1e-5) <= w <= hi * (1 + 1e-5), (nm, w, lo, hi)


def test_bcg_wld_is_not_r_default_value():
    """R's default prints 268.45 for dat.bcg; the exact closed form and R's other settings give 163.09.  The port prints 163.09."""
    w = float(_fit("bcg").QE_Wld)
    assert abs(w - 163.0895) < 2e-4
    assert abs(w - _R["bcg"]["default"]["wld"]) > 100


@pytest.mark.parametrize("nm", sorted(_R))
def test_se_is_not_r_default_value_where_r_default_is_off(nm):
    """Where R's default se is off its own other settings by more than the guard (usD: 5.7 %), the port is not at R's default."""
    d = _R[nm]["default"]["se"]
    ref = float(np.median(_R[nm]["se"]))
    if abs(d - ref) / ref > 1e-2:
        assert abs(float(np.ravel(_fit(nm).se)[0]) - d) / d > 1e-2
