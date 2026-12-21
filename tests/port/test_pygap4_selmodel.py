# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel(): optimizer = "constrOptim.nl" / "alabama" / "auglag" (R package alabama 2025.1.0) for type = "stepcon", and
control hesspack = "calculus" (R package calculus 1.1.0), against fresh R output (metafor 5.3-4).

Oracles (tests/port/data/pygap4_selmodel_*.json) come from seeded data; every fit starts from the same tau2.init and
beta.init in R and in Python, because R's own rma(method = "ML") start value differs from ours in the last bit, and a
barrier or augmented-Lagrangian run is sensitive to that.  With equal starts the 1,170 objective and gradient calls
of the first constrOptim.nl fit were identical to the last bit in a separate check (optim's BFGS follows R's fused
multiply-add arithmetic since PYGAP4), so the agreement below is at rounding level.

Platform: R's C code is compiled with fused multiply-add on arm64 macOS and without it on x86-64 Linux, and sum() uses
an 80-bit accumulator on x86-64.  The package follows the platform (fused arithmetic and a long double sum where R has
them, the C library's log and exp), and each platform is compared with an R run on that platform: the macOS oracles
(data/pygap4_selmodel_*.json) and, on x86-64 Linux, data/pygap4_selmodel_linux.json (R 4.6.1, metafor 5.3-4, alabama
2025.1.0, calculus 1.1.0).  Both give agreement at
rounding level for every case.  On any other platform no R run exists, so only the kind of outcome and a
log-likelihood within 1e-3 are checked.
"""
import json
import os
import platform
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor._fma import R_FUSES
from metafor._selmodel import selmodel

HERE = os.path.dirname(os.path.abspath(__file__))
# which R oracle applies on this platform: "mac" (arm64 macOS), "linux" (x86-64 Linux), or None (no R run available)
if R_FUSES:
    PLAT = "mac"
elif sys.platform.startswith("linux") and platform.machine() in ("x86_64", "AMD64"):
    PLAT = "linux"
else:
    PLAT = None


def _load(name):
    with open(os.path.join(HERE, "data", name)) as fh:
        return json.load(fh)


ALA = _load("pygap4_selmodel_alabama.json")
MISC = _load("pygap4_selmodel_alabama_misc.json")
CAL = _load("pygap4_selmodel_calculus.json")
LIN = _load("pygap4_selmodel_linux.json")


def _ref(kind, cid, mac):
    """The R result for this platform (the macOS oracle entry ``mac``, or the Linux one); None if there is none."""
    if PLAT == "mac":
        return mac
    if PLAT == "linux":
        return LIN[kind][cid]
    return None


def _num(v):
    v = v if isinstance(v, list) else [v]
    return np.array([np.nan if x in ("NA", "NaN") else x for x in v], float)


def _same(a, b, tol, what):
    a = np.ravel(np.asarray(a, float))
    b = _num(b)
    assert a.shape == b.shape, what
    assert np.array_equal(np.isnan(a), np.isnan(b)), what
    ok = ~np.isnan(b)
    assert np.all(np.abs(a[ok] - b[ok]) <= tol * np.maximum(1.0, np.abs(b[ok]))), (what, a, b)


def _fit_stepcon(c, extra=None):
    s = c["spec"]
    res = mf.rma(np.array(c["yi"]), np.array(c["vi"]), method="ML")
    ctrl = {"optimizer": s["opt"], "tau2_init": 0.05, "beta_init": round(float(np.mean(c["yi"])), 3)}
    for k, v in (s.get("ctrl") or {}).items():
        if k == "control.outer":
            v = {kk: (vv.strip("'") if isinstance(vv, str) else vv) for kk, vv in v.items()}
        ctrl[k] = v
    steps = s["steps"] if isinstance(s["steps"], list) else [s["steps"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return selmodel(res, type="stepcon", steps=steps, control=ctrl)


def _loose_kind(c, run):
    """No R run for this platform: the outcome must be of R's kind (a fit, or an optimiser stop) and, for a fit, its
    log-likelihood within 1e-3 of the macOS one."""
    try:
        r = run()
    except RuntimeError as err:
        assert "error" in c or "convergence = 11" in str(err)
        return
    if "error" not in c:
        _same(r.ll, c["ll"], 1e-3, "ll")


@pytest.mark.parametrize("cid", sorted(ALA))
def test_stepcon_alabama(cid):
    c = ALA[cid]
    ref = _ref("ala", cid, c)
    if ref is None:
        _loose_kind(c, lambda: _fit_stepcon(c))
        return
    if "error" in ref:
        with pytest.raises(RuntimeError) as ei:
            _fit_stepcon(c)
        assert str(ei.value).strip() == ref["error"].replace("Error : ", "").strip()
        return
    r = _fit_stepcon(c)
    _same(r.ll, ref["ll"], 1e-9, "ll")
    _same(r.beta, ref["beta"], 1e-8, "beta")
    _same(r.tau2, ref["tau2"], 1e-8, "tau2")
    _same(r.delta, ref["delta"], 1e-8, "delta")
    _same(r.se, ref["se"], 1e-6, "se")
    _same(r.se_delta, ref["se.delta"], 1e-6, "se.delta")
    _same(r.LRT, ref["LRT"], 1e-8, "LRT")
    if "LRT.tau2" in c:                                        # R: the unconstrained refit stops, so NA
        assert np.isnan(r.LRT_tau2) and c["LRT.tau2"] == "NA"


CFG = {"b1": ("beta", {"optimizer": "constrOptim.nl", "tau2_init": 0.05, "beta_init": 0.2}, {}),
       "b2": ("halfnorm", {"optimizer": "auglag", "tau2_init": 0.05, "beta_init": 0.2}, {}),
       "b3": ("stepfun", {"optimizer": "alabama", "tau2_init": 0.05, "beta_init": 0.2}, {"steps": [0.05, 1]}),
       "b4": ("stepcon", {"optimizer": "auglag", "tau2_init": 0.05, "beta_init": 0.2,
                          "control.outer": {"itmax": 2, "trace": False}}, {"steps": [0.05, 1]}),
       "b5": ("stepcon", {"optimizer": "alabama", "tau2_init": 0.05, "beta_init": 0.2, "maxit": 20,
                          "control.outer": {"trace": False}}, {"steps": [0.025, 0.1, 0.5, 1]})}


@pytest.mark.parametrize("cid", sorted(CFG))
def test_alabama_other_types_and_errors(cid):
    t, ctrl, kw = CFG[cid]
    c = MISC[cid]
    ref = _ref("misc", cid, c)
    res = mf.rma(np.array(c["yi"]), np.array(c["vi"]), method="ML")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        if ref is None:
            _loose_kind(c, lambda: selmodel(res, type=t, control=ctrl, **kw))
            return
        if "error" in ref:
            with pytest.raises(RuntimeError) as ei:
                selmodel(res, type=t, control=ctrl, **kw)
            assert str(ei.value).strip() == ref["error"].replace("Error : ", "").strip()
            return
        r = selmodel(res, type=t, control=ctrl, **kw)
    _same(r.ll, ref["ll"], 1e-9, "ll")
    _same(r.tau2, ref["tau2"], 1e-8, "tau2")
    _same(r.beta, ref["beta"], 1e-8, "beta")
    _same(r.delta, ref["delta"], 1e-8, "delta")
    msgs = [str(x.message) for x in w]
    for m in (c["warnings"] if isinstance(c["warnings"], list) else [c["warnings"]]):
        assert m in msgs, (m, msgs)


def test_nloptr_rejects_budget_exhaustion():
    c = ALA["a1"]
    res = mf.rma(np.array(c["yi"]), np.array(c["vi"]), method="ML")
    # Pinned R runs COBYLA and rejects the returned evaluation-limit status.
    with pytest.raises(RuntimeError, match=r"Optimizer \(nloptr::nloptr\) did not achieve convergence \(status = 5\)\."):
        selmodel(res, type="stepcon", steps=[0.025, 0.5, 1], control={"optimizer": "nloptr"})


@pytest.mark.parametrize("cid", sorted(CAL))
def test_hesspack_calculus(cid):
    c = CAL[cid]
    s = c["spec"]
    ref = _ref("cal", cid, c)
    res = mf.rma(np.array(c["yi"]), np.array(c["vi"]), method="ML")
    ctrl = {"hesspack": "calculus", "tau2_init": 0.05, "beta_init": round(float(np.mean(c["yi"])), 3)}
    ctrl.update(s.get("ctrl") or {})
    kw = {}
    if s["args"]:
        kw["steps"] = s["args"]["steps"] if isinstance(s["args"]["steps"], list) else [s["args"]["steps"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = selmodel(res, type=s["type"], control=ctrl, **kw)
    if ref is None:
        _same(r.ll, c["ll"], 1e-3, "ll")
        return
    _same(r.ll, ref["ll"], 1e-9, "ll")
    _same(r.beta, ref["beta"], 1e-8, "beta")
    _same(r.tau2, ref["tau2"], 1e-8, "tau2")
    _same(r.delta, ref["delta"], 1e-8, "delta")
    # Standard errors: each platform against its own R run.  Where the selection parameter sits on its boundary the
    # likelihood is flat, the Hessian entry of that parameter is rounding noise, and its last bits depend on the BLAS
    # inside R (sum order of the matrix-vector product in the finite-difference formula).  On Linux, case h2 (delta at
    # 6e-4) differs from R by 3e-4 (se) to 7e-4 (se.delta) relative for that reason; R itself differs more between its
    # macOS and Linux builds (se 0.067279 vs 0.067384, 1.6e-3 relative; h4: 0.37354 vs 0.37593), so it is a floor.
    tol = 1e-3 if (PLAT == "linux" and cid == "h2") else 1e-6
    _same(r.se, ref["se"], tol, "se")
    _same(r.se_tau2, ref["se.tau2"], tol, "se.tau2")
    _same(r.se_delta, ref["se.delta"], tol, "se.delta")
    _same(r.vb, ref["vb"], tol, "vb")



def test_selmodel_singleton_missing_cutoff_uses_default():
    fit = mf.rma([0.1, 0.3, -0.2, 0.6, 0.8, -0.7], [0.2] * 6, method="FE")
    kwargs = {"type": "negexp", "delta": 1.0, "skiphes": True}
    default = mf.selmodel(fit, **kwargs)

    np.testing.assert_array_equal(default.steps, [0.0])
    for steps in (None, np.nan, [None], [np.nan]):
        selected = mf.selmodel(fit, steps=steps, **kwargs)
        np.testing.assert_array_equal(selected.steps, default.steps)
        assert selected.ll == default.ll

    error = r"No missing values allowed in 'steps' argument\."
    for steps in ([0.05, None], [0.05, np.nan], [None, None]):
        with pytest.raises(ValueError, match=error):
            mf.selmodel(fit, steps=steps, **kwargs)
