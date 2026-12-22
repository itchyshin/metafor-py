# SPDX-License-Identifier: GPL-2.0-only
"""rma(method="EB", tau2=<fixed>) with k equal to p: R divides by k - p = 0 (Inf or NaN, no error) and fits; the port
stopped with ZeroDivisionError.  When the rounding noise of t(y) P y has the other sign R's loop that halves adj never
ends (adj is -Inf), so there the port is required to return the fit R gives for any other method with that tau2.
R values: the _make.R script beside this file."""
import warnings
import numpy as np
import metafor as mf

H = float.fromhex


def _fit(x1, method):
    yi = np.array([H("0x1.08p+0"), H("-0x1.7cp+0"), H("-0x1p-1")])
    vi = np.array([H("0x1.27p-2"), H("0x1.2cp-3"), H("0x1.5cp-3")])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return mf.rma(yi, vi, mods="~ poly(x1, 2)", data=dict(x1=np.array(x1)), method=method, test="z", level=90,
                      tau2=0.125, btt=[3])


def test_u03900_matches_r():
    f = _fit([H("0x1.f61p+9"), H("0x1.e42p+9"), H("0x1.031p+10")], "EB")
    np.testing.assert_allclose(f.beta, [H("-0x1.455555555555bp-2"), H("0x1.7f1ec08e46ce4p-1"), H("-0x1.a10f78de5da12p+0")], rtol=1e-9)
    np.testing.assert_allclose(f.se, [H("0x1.51d0b11e306e8p-2"), H("0x1.104e263321919p-1"), H("0x1.377e7630a15a7p-1")], rtol=1e-9)
    np.testing.assert_allclose(f.QM, H("0x1.caebf59cf78ecp+2"), rtol=1e-9)
    assert f.fit_stats["REML"]["BIC"] == -np.inf
    np.testing.assert_allclose(f.fit_stats["ML"]["AIC"], H("0x1.03592dca6e4c4p+3"), rtol=1e-9)


def test_eb_returns_where_r_never_ends():
    f = _fit([1, 2.5, 4.5], "EB")
    np.testing.assert_allclose(f.beta, [H("-0x1.455555555555cp-2"), H("-0x1.ec5c2e5740e2cp-1"), H("0x1.83564e4d52e6p+0")], rtol=1e-9)
    np.testing.assert_allclose(f.se, [H("0x1.51d0b11e306e7p-2"), H("0x1.2e0e301579cf4p-1"), H("0x1.1abd1d61464dcp-1")], rtol=1e-9)
