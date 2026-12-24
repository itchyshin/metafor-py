# SPDX-License-Identifier: GPL-2.0-or-later
"""rma_glmm() must not pass NumPy's RuntimeWarning on to the user.

R and the Julia port give no message on these fits.  Until 22 December 2026 this package gave

* "overflow encountered in scalar divide" on plain data (the first pass of pwrssUpdate in _lme4_exact divides the
  largest double by the penalised deviance, as lme4's C++ does without a message),
* "invalid value encountered in scalar divide" and "divide by zero encountered in scalar divide" where I2 and H2
  are 0/0 or x/0 (k = 1, or as many studies with a finite outcome as coefficients; R returns NA or Inf).

The numbers were R's; only the messages were not.

Run:  python3 -m pytest tests/port/test_glmm_no_runtime_warning.py"""
import warnings

import numpy as np
import pytest

from metafor.rma_glmm import rma_glmm

B6 = dict(ai=[19, 21, 10, 8, 8, 16], bi=[32, 45, 46, 13, 12, 9], ci=[34, 12, 22, 6, 34, 19], di=[44, 28, 33, 14, 46, 33])
CASES = {
    "irr-umfs-plain": dict(measure="IRR", x1i=[31, 23, 40, 33, 13, 28], x2i=[26, 22, 35, 7, 45, 5],
                           t1i=[1818, 1195, 1976, 1196, 761, 1545], t2i=[1145, 731, 1143, 375, 1575, 217], model="UM.FS"),
    "or-umfs-plain": dict(measure="OR", model="UM.FS", **B6),
    "or-umrs-plain": dict(measure="OR", model="UM.RS", **B6),
    "or-cmal-plain": dict(measure="OR", model="CM.AL", **B6),
    "plo-plain": dict(measure="PLO", xi=[5, 9, 3, 12, 7], ni=[20, 30, 25, 40, 22]),
    "irln-plain": dict(measure="IRLN", xi=[5, 9, 3, 12, 7], ti=[200, 300, 250, 400, 220]),
    "or-k1-fe": dict(measure="OR", model="CM.EL", method="FE", ai=[12], bi=[28], ci=[10], di=[25]),
    "plo-add0-two-finite": dict(measure="PLO", add=0, xi=[0, 0, 5, 7, 0], ni=[20, 30, 25, 40, 22],
                                mods=np.arange(1.0, 6.0).reshape(-1, 1)),
}


@pytest.mark.parametrize("nm", list(CASES))
def test_no_runtime_warning(nm):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        rma_glmm(**CASES[nm])
    assert not [str(x.message) for x in w if issubclass(x.category, RuntimeWarning)]
