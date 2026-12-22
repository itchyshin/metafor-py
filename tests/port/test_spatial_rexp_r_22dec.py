# SPDX-License-Identifier: GPL-2.0-or-later
"""The correlations of struct="SPEXP" and "SPGAU" use R's exp(), which is 1 + x for small x (22 December 2026).

R's exp() (Rexp() in arithmetic.c) returns 1 + x when |x| <= sqrt(DBL_EPSILON) = 2^-26 and calls the C library otherwise.  For
x near -1.3e-8 that is one unit in the last place below the correctly rounded value in about 5 percent of the cases.  The spatial
structures compute exp(-d/rho) and exp(-d^2/rho^2); when the range rho is estimated in the millions such arguments occur, and the
port, which called numpy's exp(), got another last bit in a few correlations.  With a nearly singular marginal matrix that changed
the objective by 5e-12 (scan fit SPEXP-15, evaluation 182, 2 of 1764 correlations) or 2e-12 (SPGAU-15, evaluation 133), and nlminb
left R's path: SPEXP-15 stopped where R fits, SPGAU-15 ended in the fallback.

Record: data/spatial_rexp_r_22dec.json, made by data/make_spatial_rexp_r_22dec.R with R 4.6.0 / metafor 5.3-4 on arm64 macOS;
all inputs and results are hexadecimal doubles.  The cases "all_small" need no C library exp() and no fused arithmetic (integer
coordinates), so they hold on every platform; the others are compared on arm64 macOS, where the record was made.

Run:  python3 -m pytest tests/port/test_spatial_rexp_r_22dec.py"""
import json
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim

_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
with open(os.path.join(_DATA, "spatial_rexp_r_22dec.json")) as _fh:
    REC = json.load(_fh)
with open(os.path.join(_DATA, "spatial_rexp_r_22dec_inputs.json")) as _fh:
    INP = json.load(_fh)

_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)


def _hex(values):
    return np.array([float.fromhex(v) for v in values])


def _data(d):
    dat = {key: _hex(d[key]) for key in ("yi", "vi", "px", "py")}
    dat["grp"] = np.ones(len(dat["yi"]), dtype=int)
    return dat


def test_the_record_shows_rs_exp_is_one_plus_x_up_to_2_to_the_minus_26():
    x, value, one_plus_x = (_hex(REC["exp"][key]) for key in ("x", "value", "one_plus_x"))
    small = np.abs(x) <= 2.0 ** -26
    assert small.sum() >= 8 and (~small).sum() >= 4
    assert np.array_equal(value[small], one_plus_x[small]) and np.array_equal(one_plus_x, 1.0 + x)
    assert not np.any(value[~small] == one_plus_x[~small])
    # and that this is not the correctly rounded exponential: two arguments taken from the scan fits
    assert value[8] == float.fromhex("0x1.ffffff9a53b83p-1") and value[9] == float.fromhex("0x1.ffffff984941cp-1")


@pytest.mark.parametrize("name", sorted(REC["G"]))
def test_g_matrix_with_a_large_range_equals_rs(name):
    rec = REC["G"][name]
    if rec["large"] and not _ARM64_MAC:
        pytest.skip("this case also needs the C library's exp() of the machine the record was made on (arm64 macOS)")
    fit = mf.rma_mv("yi", "vi", random="~ px + py | grp", struct=rec["struct"], tau2=rec["tau2"], rho=rec["rho"], data=_data(INP["grid"]))
    got, want = np.asarray(fit.G, dtype=float).ravel(order="F"), _hex(rec["G"])
    assert got.shape == want.shape
    assert int(np.sum(got != want)) == 0, "%d of %d entries of G differ from R's" % (int(np.sum(got != want)), len(want))
    assert rec["small"] > 0


@pytest.mark.skipif(not (_ARM64_MAC and R_ORDER), reason="R's nlminb path is reproduced on the R-order path (arm64 macOS) only")
@pytest.mark.parametrize("name", sorted(REC["fits"]))
def test_scan_fit_follows_rs_nlminb_and_gives_rs_fit(name, monkeypatch):
    ref = REC["fits"][name]
    assert "error" not in ref                                             # R on arm64 macOS fits both
    calls, real = [], _mv_optim.nlminb

    def counting(start, objective, **kw):
        def f(x):
            calls.append(1)
            return objective(x)
        res = real(start, f, **kw)
        calls.append(("code", res["convergence"]))
        return res

    monkeypatch.setattr(_mv_optim, "nlminb", counting)
    with warnings.catch_warnings():
        warnings.simplefilter("error")                                    # no fallback warning: nlminb itself converges
        fit = mf.rma_mv("yi", "vi", random="~ px + py | grp", struct=INP["fits"][name]["struct"], data=_data(INP["fits"][name]))
    assert calls[-1] == ("code", 0)
    # R's count holds the objective evaluations of nlminb() plus the one call rma.mv() makes afterwards to compute the fit
    assert len(calls) - 1 == ref["evaluations"] - 1
    assert float(mf.logLik(fit)).hex() == float.fromhex(ref["logLik"]).hex()
    for key, got in (("tau2", fit.tau2), ("rho", fit.rho), ("beta", fit.beta), ("se", fit.se)):
        want = _hex(ref[key] if isinstance(ref[key], list) else [ref[key]])
        assert [float(v).hex() for v in np.ravel(got)] == [float(v).hex() for v in want], key
