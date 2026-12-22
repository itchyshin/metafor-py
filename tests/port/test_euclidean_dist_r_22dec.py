# SPDX-License-Identifier: GPL-2.0-or-later
"""The Euclidean distances of the spatial rma.mv structures equal R's dist() bit for bit (22 December 2026).

R's dist() adds the squared coordinate differences one column after the other in C (``dist += dev * dev``).  Where R is built with fused
multiply-add contraction (arm64 macOS) that statement is one fused operation; elsewhere the product is rounded first.  The port used
``sqrt(sum(diff ** 2))``, which on arm64 macOS differed from R in the last bit of about 7 percent of the distances.  For
``struct="SPLIN"`` that was enough to send nlminb() down another path: in four fits of the fallback scan of 22 December R converges on
arm64 macOS, while the port's nlminb reported false convergence and the fallback returned a point 3e-6 to 2.5e-5 lower in three of them
and R's error in the fourth.  With R's distances every objective evaluation of nlminb in these four fits equals R's bit for bit
(193, 170, 264 and 284 evaluations), nlminb converges as in R, and the fit is R's.

Record: data/euclidean_dist_r_22dec.json, made by data/make_euclidean_dist_r_22dec.R with R 4.6.0 / metafor 5.3-4 on arm64 macOS and
with R 4.6.1 / metafor 5.3-4 on x86-64 Linux; all inputs and results are hexadecimal doubles.  The two R builds do not agree with each
other: on x86-64 Linux R converges on two of the four fits and stops with its error on the other two.

Run:  python3 -m pytest tests/port/test_euclidean_dist_r_22dec.py"""
import importlib
import json
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _mv_optim

RM = importlib.import_module("metafor.rma_mv")

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "euclidean_dist_r_22dec.json")) as _fh:
    REC = json.load(_fh)

_ARM64_MAC = sys.platform == "darwin" and platform.machine().lower() in ("arm64", "aarch64")
_LINUX_X86_64 = sys.platform.startswith("linux") and platform.machine() == "x86_64"
PLATFORM = "arm64_macos" if _ARM64_MAC else "x86_64_linux" if _LINUX_X86_64 else None
R_ORDER = bool(_mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG)


def _hex(values):
    return np.array([float.fromhex(v) for v in values])


def _lower(D):
    n = D.shape[0]
    return np.array([D[i, j] for j in range(n) for i in range(j + 1, n)])    # R: Dm[lower.tri(Dm)], column by column


def _coords(name):
    rec = REC["arm64_macos"][name]
    if name == "dist12":
        return np.column_stack([_hex(rec["px"]), _hex(rec["py"])])
    return _hex(rec["x"]).reshape((-1, 30 if name == "dist9" else 10)).T     # R matrices are stored column by column (30 or 10 rows)


def test_the_two_r_builds_got_the_same_inputs():
    for name in ("dist12", "dist5", "dist9"):
        a, b = REC["arm64_macos"][name], REC["x86_64_linux"][name]
        assert all(a[key] == b[key] for key in a if key != "lower"), name
    for name, fit in REC["arm64_macos"]["fits"].items():
        assert fit["inputs"] == REC["x86_64_linux"]["fits"][name]["inputs"], name


@pytest.mark.skipif(PLATFORM is None, reason="R's dist() was recorded on arm64 macOS and on x86-64 Linux only")
@pytest.mark.parametrize("name", ["dist12", "dist5", "dist9"])
def test_euclidean_distances_equal_rs_dist_bit_for_bit(name):
    C = _coords(name)
    cols = [C[:, j] for j in range(C.shape[1])]
    D = RM._dist_matrix("euclidean", {"inner_cols": cols, "names": ["x%d" % j for j in range(len(cols))]}, cols, None)
    want = _hex(REC[PLATFORM][name]["lower"])
    got = _lower(D)
    assert got.shape == want.shape
    assert int(np.sum(got != want)) == 0, "%d of %d distances differ from R's" % (int(np.sum(got != want)), len(want))
    assert np.array_equal(D, D.T) and not np.diag(D).any()


def test_the_record_separates_the_fused_and_the_plain_sum():
    # the two R builds differ in some distances (otherwise the test above could not tell the two formulas apart), by one unit in the last place
    for name in ("dist12", "dist5", "dist9"):
        a, b = _hex(REC["arm64_macos"][name]["lower"]), _hex(REC["x86_64_linux"][name]["lower"])
        assert 0 < int(np.sum(a != b)) < len(a), name
        assert np.max(np.abs(a - b) / b) < 2.3e-16, name


@pytest.mark.skipif(not (_ARM64_MAC and R_ORDER), reason="R's nlminb path is reproduced on the R-order path (arm64 macOS) only")
@pytest.mark.parametrize("name", sorted(REC["arm64_macos"]["fits"]))
def test_splin_fit_follows_rs_nlminb_and_gives_rs_fit(name, monkeypatch):
    ref = REC["arm64_macos"]["fits"][name]
    assert "error" not in ref                                             # R on arm64 macOS converges on all four
    dat = {key: _hex(ref["inputs"][key]) for key in ("yi", "vi", "px", "py")}
    dat["grp"] = np.ones(len(dat["yi"]), dtype=int)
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
        fit = mf.rma_mv("yi", "vi", random="~ px + py | grp", struct="SPLIN", data=dat)
    assert calls[-1] == ("code", 0)
    # R's count holds the objective evaluations of nlminb() plus the one call rma.mv() makes afterwards to compute the fit
    assert len(calls) - 1 == ref["evaluations"] - 1
    assert float(mf.logLik(fit)).hex() == float.fromhex(ref["logLik"]).hex()
    for key, got in (("tau2", fit.tau2), ("rho", fit.rho), ("beta", fit.beta), ("se", fit.se)):
        want = _hex(ref[key] if isinstance(ref[key], list) else [ref[key]])
        assert [float(v).hex() for v in np.ravel(got)] == [float(v).hex() for v in want], key
