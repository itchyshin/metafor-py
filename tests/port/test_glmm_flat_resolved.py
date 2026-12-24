# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm() on tables with a cell without events: the choice between glmer()'s finite-difference Hessian and RX.

1. ``_glmm_lme4._flat_unresolved``: the rule glmer() uses off the exact path (the same rule as the Julia port).  A
   diagonal entry of the Hessian below 64 ulp of the deviance is suspect; it is kept when a step 16 times wider
   shows a curvature of at least 4 ulp, otherwise the covariance matrix comes from RX.

2. measure="RR" (binomial model with log link, glmer_link()) on the exact path (default on macOS arm64).  There the
   Hessian is R's bit for bit, so lme4's own logic has to decide.  Until 22 December 2026 a negative entry below
   64 ulp was turned positive when a wider step showed a positive second difference; R, with the same Hessian,
   falls back to RX ("falling back to var-cov estimated from RX").  On the eleven fits below QE.Wld was 0.2 percent
   to a factor of 41000 from R (model="UM.RS") and the standard error 0.04 to 0.29 percent (model="UM.FS").

Reference: R 4.6.0, metafor 5.3-4, lme4 2.0-1, macOS arm64; R's results are hexadecimal doubles written with
sprintf("%a") (script fit2.R, tables.tsv and output r_mac_RR.tsv in the evidence folder perfect22/glmm-default of
22 December 2026).  The counts are integers, so both sides work from the same numbers.

Run:  python3 -m pytest tests/port/test_glmm_flat_resolved.py"""
import warnings

import numpy as np
import pytest

from metafor import _glmm_lme4 as L
from metafor.rma_glmm import rma_glmm

H = float.fromhex
U = np.finfo(float).eps * 138.0          # one ulp of a deviance of 138


def _quad(c):
    return lambda x: 138.0 + c * x[1] ** 2      # second difference at step h: 2 c h^2


def _hess(c):
    return np.array([[2.0, 0.0], [0.0, 2.0 * c]])


X0 = np.array([1.0, 0.0])
C20, C2 = 20 * U / 2e-8, 2 * U / 2e-8


def test_a_curvature_of_20_ulp_is_resolved_and_one_of_2_ulp_is_not():
    assert not L._flat_unresolved(_hess(C20), _quad(C20), X0, 138.0)
    assert L._flat_unresolved(_hess(C2), _quad(C2), X0, 138.0)


def test_an_entry_of_20_ulp_over_a_flat_deviance_is_noise():
    assert L._flat_unresolved(_hess(C20), lambda x: 138.0, X0, 138.0)


def test_a_suspect_negative_entry_is_never_resolved():
    assert L._flat_unresolved(_hess(-C20), _quad(-C20), X0, 138.0)


def test_entries_outside_the_band_are_left_to_lme4_without_a_call():
    calls = []
    assert not L._flat_unresolved(np.array([[2.0, 0.0], [0.0, 1e-3]]), lambda x: calls.append(1) or 138.0, X0, 138.0)
    assert not calls


# (table, model, ai, bi, ci, di, drop00, R's results)
CASES = [
    ("a-n19", "UM.RS", [9, 1, 15, 10, 0, 11, 16, 4, 3, 5, 17, 6, 7, 6, 8, 3], [41, 22, 42, 39, 124, 95, 41, 100, 29, 111, 112, 71, 101, 40, 66, 122], [2, 0, 3, 6, 1, 13, 7, 3, 6, 2, 8, 4, 6, 26, 1, 7], [14, 56, 23, 53, 67, 67, 27, 77, 58, 34, 123, 76, 124, 80, 34, 78], True, {"QE.Wld": "0x1.5a0963033e53dp+4", "QEp.Wld": "0x1.e32574742f797p-4", "QE.LRT": "0x1.e2c35b930f878p+4", "beta": "0x1.4ed7563386828p-3", "se": "0x1.659e1a33242e5p-3", "tau2": "0x1.4df02b2de3337p-3"}),
    ("a-n21", "UM.RS", [0, 6, 31, 1, 0, 2, 19, 1], [31, 32, 80, 16, 77, 53, 57, 18], [5, 14, 3, 9, 0, 0, 3, 5], [121, 46, 128, 106, 45, 21, 102, 130], True, {"QE.Wld": "0x1.65be6683ed818p+4", "QEp.Wld": "0x1.113567194280ep-10", "QE.LRT": "0x1.08892c8ed73f1p+5", "beta": "0x1.6fefdb819ab27p-1", "se": "0x1.0a8ee83b2eebcp-1", "tau2": "0x1.5144d79b66243p+0"}),
    ("a-n24-keep00", "UM.RS", [18, 4, 33, 23, 9, 14, 0, 2, 1, 61, 4, 0, 12, 12, 2, 26], [109, 145, 71, 72, 15, 64, 109, 31, 45, 72, 11, 91, 43, 46, 31, 123], [16, 6, 9, 4, 20, 7, 0, 2, 1, 27, 33, 2, 15, 6, 22, 15], [83, 42, 42, 25, 114, 34, 98, 41, 114, 120, 98, 97, 80, 135, 121, 78], False, {"QE.Wld": "0x1.13864a689810bp+5", "QEp.Wld": "0x1.82eb84685a185p-9", "QE.LRT": "0x1.7f0b6f09633fcp+5", "beta": "0x1.18b2fe4ea14dap-2", "se": "0x1.74b25ab8368afp-3", "tau2": "0x1.15964fc95daedp-2"}),
    ("c05", "UM.RS", [3, 7, 5, 2, 13, 0, 0, 4, 55, 5, 3, 6, 14, 7], [43, 70, 126, 139, 143, 46, 125, 112, 95, 9, 75, 85, 57, 35], [2, 6, 2, 4, 25, 5, 1, 3, 12, 21, 3, 3, 1, 1], [21, 70, 62, 68, 134, 98, 130, 36, 32, 91, 154, 64, 12, 57], True, {"QE.Wld": "0x1.5560fb96249bfp+4", "QEp.Wld": "0x1.108c4d2930ebp-4", "QE.LRT": "0x1.f415d3b38e03p+4", "beta": "0x1.656b54f5c5085p-4", "se": "0x1.a960b93e20ef2p-3", "tau2": "0x1.b7cbb39274edbp-3"}),
    ("c08-keep00", "UM.RS", [20, 3, 15, 19, 11, 25, 6, 16, 14, 5, 0, 4, 14, 2, 37, 6], [63, 27, 122, 138, 34, 29, 28, 21, 62, 24, 65, 75, 68, 84, 111, 57], [9, 5, 1, 14, 13, 14, 7, 7, 10, 11, 0, 29, 10, 5, 13, 11], [18, 151, 16, 118, 103, 111, 132, 51, 64, 97, 55, 114, 70, 103, 143, 134], False, {"QE.Wld": "0x1.5f5607718dd8dp+5", "QEp.Wld": "0x1.db3964c093547p-14", "QE.LRT": "0x1.ee370a37f81bp+5", "beta": "0x1.e220bba8f6bf1p-2", "se": "0x1.8e3e2a1ecee44p-3", "tau2": "0x1.86daad969303dp-2"}),
    ("c13", "UM.RS", [1, 18, 8, 8, 1, 8, 10, 2, 5, 7, 8, 10, 0, 24, 5], [29, 133, 64, 36, 35, 82, 49, 10, 65, 66, 71, 145, 109, 124, 54], [2, 4, 20, 21, 1, 17, 33, 15, 13, 11, 19, 16, 2, 16, 11], [134, 68, 61, 95, 45, 107, 127, 72, 129, 119, 131, 85, 139, 113, 89], True, {"QE.Wld": "0x1.809128a92ada1p+3", "QEp.Wld": "0x1.35b2cab10075p-1", "QE.LRT": "0x1.1e35cd3eb9a08p+4", "beta": "-0x1.77505f4140166p-3", "se": "0x1.05d8a63dc91cbp-3", "tau2": "0x1.585ca03c4a641p-5"}),
    ("a-bcg00-keep", "UM.FS", [4, 0, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27], [119, 306, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886], [11, 0, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29], [128, 303, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825], False, {"QE.LRT": "0x1.3c453d5570b29p+7", "beta": "-0x1.4e529a4c1d49cp-1", "se": "0x1.5b753337cabccp-3", "tau2": "0x1.02bb8444d0577p-2", "pval": "0x1.f1e24b54b082cp-14"}),
    ("a-n08-keep00", "UM.FS", [11, 3, 0, 5, 11, 5, 4, 19, 9, 5, 0], [103, 70, 15, 95, 32, 44, 46, 67, 132, 115, 54], [20, 4, 2, 5, 13, 3, 18, 11, 6, 10, 0], [104, 113, 146, 88, 71, 27, 65, 102, 85, 77, 39], False, {"QE.LRT": "0x1.2bb91676b3fccp+4", "beta": "-0x1.ad4ff38b82f4ap-4", "se": "0x1.c24343da8b12ep-3", "tau2": "0x1.9838a9e667a6dp-3", "pval": "0x1.4460befbeaf8p-1"}),
    ("a-n32-keep00", "UM.FS", [9, 0, 0, 9, 1], [77, 117, 24, 34, 124], [2, 0, 0, 23, 9], [86, 100, 112, 112, 119], False, {"QE.LRT": "0x1.9d93d17720928p+3", "beta": "-0x1.a6c4cd8aa7096p-6", "se": "0x1.70614cc5f075cp-1", "tau2": "0x1.2d0f9c6ef5428p+0", "pval": "0x1.f15a26e4b1719p-1"}),
    ("a-n36-keep00", "UM.FS", [2, 0, 8, 60, 4, 1, 0, 7, 15], [17, 68, 120, 55, 84, 127, 34, 140, 93], [2, 0, 3, 14, 3, 4, 0, 8, 20], [127, 108, 44, 103, 145, 90, 24, 142, 106], False, {"QE.LRT": "0x1.d287e6801ea9cp+4", "beta": "0x1.7abeb21203134p-2", "se": "0x1.66a35dc4f93b9p-2", "tau2": "0x1.f2ec43d1b2233p-2", "pval": "0x1.29ebe28f46f84p-2"}),
    ("c04-keep00", "UM.FS", [4, 15, 4, 3, 4, 0], [59, 34, 84, 135, 11, 85], [2, 12, 5, 7, 20, 0], [122, 69, 59, 78, 77, 85], False, {"QE.LRT": "0x1.6fe98af2f4ffcp+3", "beta": "0x1.e8ef3ad45f9a4p-4", "se": "0x1.6f16269dc7736p-2", "tau2": "0x1.4b040d66d04dap-2", "pval": "0x1.7a717a2f7566ap-1"}),
]


@pytest.mark.skipif(not L._EXACT, reason="R's values are matched on the exact glmer path (default on macOS arm64) only")
@pytest.mark.parametrize("case", CASES, ids=[c[0] + "-" + c[1] for c in CASES])
def test_rr_on_the_exact_path_takes_the_branch_r_takes(case):
    nm, model, ai, bi, ci, di, drop00, r = case
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = rma_glmm(measure="RR", model=model, ai=ai, bi=bi, ci=ci, di=di, drop00=drop00)
    got = {"QE.Wld": res.QE_Wld, "QEp.Wld": res.QEp_Wld, "QE.LRT": res.QE_LRT, "beta": np.ravel(res.beta)[0],
           "se": np.ravel(res.se)[0], "tau2": res.tau2, "pval": np.ravel(res.pval)[0]}
    for key, val in r.items():
        np.testing.assert_allclose(got[key], H(val), rtol=1e-6 if key in ("QE.Wld", "QEp.Wld") else 1e-9, err_msg=key)
