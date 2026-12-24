# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel(): R's arithmetic for the starting values and the truncation likelihood, against live-R references
(R 4.6.0, metafor 5.3-4, R's BLAS = Accelerate on arm64 macOS).

Reference: oracle_r21_selperm/selperm_oracle.json, made by oracle_r21_selperm/make_oracle.R.

Cause of the selmodel gaps of the fits comparison (planning/w5/py-selmodel-perm-13dec): selmodel's BFGS path is
chaotic in the last bit of its starting values.  With R's starting values (beta and tau2 of the ML fit) the port
evaluates the same likelihood at the same parameters, bit for bit, at every step, and gives R's standard errors.
Before 13 December 2026 two pieces of selmodel itself were not R's arithmetic: type="truncest" took mean(yi) and
sd(yi) from numpy (pairwise sums; R's mean() adds a correction pass), and the truncation likelihood used scipy's
logpdf / cdf and numpy sums.  The rescaling of X (scaleX) used numpy's mean and std where R uses colMeans(), sd()
and scale().
"""
import json
import math
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _selmodel as S

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_r21_selperm", "selperm_oracle.json")) as _fh:
    ORACLE = json.load(_fh)


def _h(v):
    return np.array([math.nan if z == "NA" else float.fromhex(z) for z in np.atleast_1d(v)])


# Strict xfail off arm64 macOS (owner ruling of 21 Dec 2026): ids, reasons and evidence in tests/port/XFAIL-OFF-ARM64-21dec.md.
_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_LD64 = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "reference recorded from R on arm64 macOS, where C long double is a 64-bit double; R's mean(), sd(), colMeans() and "
    "scale() accumulate in long double, and with the 80-bit long double of x86-64 the result differs in the last bit"))
_R_PATH = pytest.mark.xfail(not _ARM64_MAC, strict=True, reason=(
    "likelihood trace recorded from R on arm64 macOS (64-bit long double, fused multiply-adds, Accelerate); elsewhere the "
    "evaluations differ in the last bit from the first one on (bcg/negexp/greater) or the optimiser takes 725 evaluations "
    "where R has 723 (kon/truncest/less)"))
_LD64_IDS = {"bcg", "hackshaw", "kon", "raudenbush", "bcg_year", "bcg_ablatc"}   # molloy and bcg_ablat agree everywhere


@pytest.mark.parametrize("name", [pytest.param(n, marks=_LD64) if n in _LD64_IDS else n for n in
                                  ["bcg", "hackshaw", "kon", "molloy", "raudenbush", "bcg_ablat", "bcg_year", "bcg_ablatc"]])
def test_r_mean_sd_colmeans_scale_bitwise(name):
    if name.startswith("bcg_"):
        y = _h(ORACLE["data"]["bcg"][name[4:]])
    else:
        y = _h(ORACLE["data"][name]["yi"])
        y = y[~np.isnan(y)]
    st = ORACLE["stats"][name]
    assert S._r_mean(y) == _h(st["mean"])[0]
    assert S._r_sd(y) == _h(st["sd"])[0]
    assert S._r_colmean(y) == _h(st["colMeans"])[0]
    np.testing.assert_array_equal(S._r_scale(y), _h(st["scale"]))


def _traced_selmodel(data, type_, alternative, r_start=True):
    """selmodel on rma(yi, vi, method="ML"), logging every likelihood evaluation as hex; with r_start the ML fit's
    beta and tau2 are R's bits (selmodel's starting values)."""
    d = ORACLE["data"][data]
    yi, vi = _h(d["yi"]), _h(d["vi"])
    log = []
    saved = {nm: getattr(S, nm) for nm in ("_ll_cont", "_ll_trunc")}

    def wrap(fn):
        def w(par, *a, **k):
            v = fn(par, *a, **k)
            if not k.get("dofit"):
                log.append(" ".join(float(z).hex() for z in list(np.ravel(par)) + [v]))
            return v
        return w

    try:
        for nm, fn in saved.items():
            setattr(S, nm, wrap(fn))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = mf.rma(yi, vi, method="ML")
            if r_start:
                st = ORACLE["start"][data]
                b = np.array(fit.beta, dtype=float, copy=True)
                b.ravel()[0] = _h(st["beta"])[0]
                fit.beta = b
                fit.tau2 = _h(st["tau2"])[0]
            sel = mf.selmodel(fit, type=type_, alternative=alternative)
    finally:
        for nm, fn in saved.items():
            setattr(S, nm, fn)
    return sel, log


def _same_trace(r_evals, py_evals):
    assert len(py_evals) == len(r_evals)
    for i, (a, b) in enumerate(zip(r_evals, py_evals)):
        assert [float.fromhex(z) for z in a.split()] == [float.fromhex(z) for z in b.split()], "evaluation %d" % i


@_R_PATH
@pytest.mark.parametrize("case", ["kon/truncest/less", "bcg/negexp/greater"])
def test_selmodel_path_bitwise_from_r_start(case):
    """Every likelihood evaluation of the optimiser and of the Hessian equals R's, and so do se and ll."""
    data, type_, alt = case.split("/")
    sel, log = _traced_selmodel(data, type_, alt)
    ref = ORACLE["trace"][case]
    _same_trace(ref["evals"], log)
    np.testing.assert_array_equal(np.ravel(sel.beta), _h(ref["beta"]))
    assert float(sel.tau2) == _h(ref["tau2"])[0]
    np.testing.assert_array_equal(np.ravel(sel.delta), _h(ref["delta"]))
    assert float(sel.ll) == _h(ref["ll"])[0]
    np.testing.assert_array_equal(np.ravel(sel.se), _h(ref["se"]))        # NA where R's Hessian is not invertible
    np.testing.assert_array_equal(np.ravel(sel.se_delta), _h(ref["se_delta"]))
