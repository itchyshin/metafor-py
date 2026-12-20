"""Copy of tests/test_rma_ls_r_order.py::test_opt_out_is_the_earlier_path with the premise corrected (lane P0 of PLAN-PARITY-100, 20 Dec 2026).

The old test fits with the switch off (r_order_linalg(False)) and compares with a direct call of the plain function `_rma_uni_plain` made while the
switch is ON.  The plain rma.ls fit calls rma_uni() for its start values (the heterogeneity-estimator fit), and since rma_uni runs in R's call order by
default on macOS arm64 (17 Dec 2026) that nested call is an R-order fit, so the two differ in the last bit (alpha[1] -2.18410290e-04 vs
-2.18410289e-04); py-e1-16dec NOTES Section 6.  The old test fails identically at 2b16f328 and on py-int-19dec (not a py-int regression); it is untouched.
Here both calls are made with the switch off: the opt-out fit must be the plain function, bit for bit, for the same bcg case (and the other three
cases of the old file).  tests/test_rma_uni_r_order_default.py::test_switch_off_is_byte_identical_to_the_plain_function covers other data."""
import os
import sys
import warnings

import numpy as np
import pytest

from metafor import _mv_optim as mvo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_rma_ls_r_order as L  # noqa: E402

ru = L.ru


@pytest.mark.parametrize("cid", sorted(L._ARGS))
def test_opt_out_is_the_plain_function(cid):
    mods, scale, method = L._ARGS[cid]
    d = L._csv("d16.csv" if cid.startswith("d16") else "bcg.csv")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with mvo.r_order_linalg(False):
            a = L._fit(cid)
            b = ru._rma_uni_plain(yi=d["yi"], vi=d["vi"], mods=mods, scale=scale, data=d, method=method)
    for nm in ("alpha", "beta", "se", "tau2", "va", "vb"):
        assert np.array_equal(np.ravel(getattr(a, nm)), np.ravel(getattr(b, nm)), equal_nan=True), nm
