# SPDX-License-Identifier: GPL-2.0-or-later
"""nlminb(): the translation of the PORT routine DRMNF (src/metafor/_nlminb.py) against R, and the optimizer
control arguments that rma_uni(scale=), rma_mv() and selmodel(optimizer="nlminb") hand to it.

References (both made by the R scripts next to the JSON files in tests/port/data):
  nlminb_r_reference.json        R 4.6.0 nlminb() on arm64 with the reference BLAS, results stored as hexadecimal
                                 doubles.  This is the target of bitwise agreement: on arm64 macOS every bit of par
                                 and objective, and every count, must be equal.  On other platforms the C library
                                 pow() used in the finite-difference step can differ in the last bit, so the same
                                 results are compared with a tolerance there.
  nlminb_metafor_reference.json  R metafor 5.3-4 fits with optimizer control arguments (R with its default BLAS on
                                 the machine that made it, as for the other stored R values; tolerance comparisons).
"""
import json
import math
import os
import platform
import random
import sys
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import _fma, _mv_optim, _nlminb
from metafor._optim import nlminb as nlminb_metafor

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "data", "nlminb_r_reference.json")) as _fh:
    REF = json.load(_fh)
with open(os.path.join(HERE, "data", "nlminb_metafor_reference.json")) as _fh:
    MREF = json.load(_fh)
CASES = REF["cases"]
BITWISE = sys.platform == "darwin" and platform.machine() == "arm64"


# ---- objectives: same operations in the same order as in data/nlminb_r_reference.R ----------------------------------
def rosen(x):
    n, s, i = len(x), 0.0, 0
    while i < n - 1:
        t1 = x[i + 1] - x[i] * x[i]
        t2 = 1 - x[i]
        s = s + (100 * (t1 * t1) + t2 * t2)
        i += 2
    return s


def wood(x):
    a, b, c, e, g, h = x[1] - x[0] * x[0], 1 - x[0], x[3] - x[2] * x[2], 1 - x[2], x[1] - 1, x[3] - 1
    return ((((100 * (a * a) + b * b) + 90 * (c * c)) + e * e) + 10.1 * ((g * g) + (h * h))) + 19.8 * (g * h)


def powell(x):
    a, b, c, e = x[0] + 10 * x[1], x[2] - x[3], x[1] - 2 * x[2], x[0] - x[3]
    return ((a * a + 5 * (b * b)) + (c * c) * (c * c)) + 10 * ((e * e) * (e * e))


def beale(x):
    y2 = x[1] * x[1]
    a, b, c = 1.5 - x[0] + x[0] * x[1], 2.25 - x[0] + x[0] * y2, 2.625 - x[0] + x[0] * (y2 * x[1])
    return (a * a + b * b) + c * c


def brown(x):
    a, b, c = x[0] - 1e6, x[1] - 2e-6, x[0] * x[1] - 2
    return (a * a + b * b) + c * c


def sqrtnan(x):
    s = 0.0
    for i in range(len(x)):
        u = x[i] + 0.5
        r = math.nan if u < 0 else math.sqrt(u)
        r = r - (i + 1)
        s = s + r * r
    return s


def flat(x):
    return 3.0


FUNS = dict(rosen=rosen, wood=wood, powell=powell, beale=beale, brown=brown, sqrtnan=sqrtnan, flat=flat)


def _hex(v):
    return float.fromhex(v)


def _run(case):
    start = np.array([_hex(v) for v in case["start"]])
    control = {k: _hex(v) for k, v in case["control"].items()}
    fn = FUNS[case["fn"]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return _nlminb.nlminb(start, lambda x: fn([float(v) for v in x]), control=control or None)


def _bits(v):
    return np.asarray(v, dtype=np.float64).view(np.int64).tolist()


# ---- fused multiply-add: the exact fallback and math.fma give the same bits -----------------------------------------
def test_fma_fallback_known_values():
    f = _fma._fma_exact
    assert f(1 + 2.0 ** -30, 1 - 2.0 ** -30, -1.0) == -(2.0 ** -60)          # a plain a*b+c gives 0
    assert f(0.1, 10.0, -1.0) == 2.0 ** -54                                  # the rounding error of 0.1
    assert f(3.0, 4.0, 5.0) == 17.0
    assert math.copysign(1.0, f(-0.0, 1.0, -0.0)) == -1.0 and math.copysign(1.0, f(-0.0, 1.0, 0.0)) == 1.0
    assert math.isnan(f(math.nan, 1.0, 1.0)) and f(math.inf, 2.0, 1.0) == math.inf and f(2.0, 3.0, -math.inf) == -math.inf
    with pytest.raises(ValueError):
        f(math.inf, 0.0, 1.0)
    with pytest.raises(OverflowError):
        f(1e308, 10.0, 1e308)
    assert f(5e-324, 0.5, 5e-324) == 1e-323 and f(2.0 ** -1000, 2.0 ** -70, 0.0) == 2.0 ** -1070   # subnormal results
    # the wrapper used by the optimizer maps the two exceptions to IEEE results, as the hardware instruction does
    with np.errstate(over="ignore"):
        assert math.isnan(_nlminb.fma(math.inf, 0.0, 1.0)) and _nlminb.fma(1e308, 10.0, 1e308) == math.inf


def test_fma_fallback_equals_math_fma():
    if not hasattr(math, "fma"):
        pytest.skip("math.fma needs Python 3.13")
    rng = random.Random(20261130)
    specials = [0.0, -0.0, 1.0, -1.0, math.inf, -math.inf, math.nan, 5e-324, 2.2250738585072014e-308, 1.7976931348623157e308]
    n = 0
    for it in range(20000):
        if it % 10 == 0:
            a, b, c = (rng.choice(specials) for _ in range(3))
        elif it % 3 == 0:    # products that nearly cancel against c: the case where one rounding matters
            a, b = rng.uniform(-2, 2), rng.uniform(-2, 2)
            c = -(a * b)
        else:
            a, b, c = (math.ldexp(rng.uniform(-1, 1), rng.randint(-600, 600)) for _ in range(3))
        try:
            want = math.fma(a, b, c)
        except (ValueError, OverflowError) as e:
            with pytest.raises(type(e)):
                _fma._fma_exact(a, b, c)
            continue
        got = _fma._fma_exact(a, b, c)
        assert (math.isnan(got) and math.isnan(want)) or _bits([got]) == _bits([want]), (a, b, c, got, want)
        n += 1
    assert n > 15000


# ---- nlminb against R ------------------------------------------------------------------------------------------------
def test_reference_is_reference_blas():
    assert REF["meta"]["BLAS"] == "libRblas.0.dylib" and REF["meta"]["platform"].startswith("aarch64-apple")
    assert len(CASES) == 16


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_nlminb_matches_R(case):
    r = _run(case)
    par, obj = np.array([_hex(v) for v in case["par"]]), _hex(case["objective"])
    assert r["convergence"] == case["convergence"]
    assert r["message"] == case["message"]
    assert r["nan_warnings"] == case["nan_warnings"]
    if BITWISE:
        assert _bits(r["par"]) == _bits(par), (r["par"], par)
        assert _bits([r["objective"]]) == _bits([obj]), (r["objective"], obj)
        assert (r["iterations"], r["evaluations"]["function"], r["evaluations"]["gradient"]) == \
            (case["iterations"], case["function"], case["gradient"])
    else:
        np.testing.assert_allclose(r["par"], par, rtol=1e-6, atol=1e-9)
        assert r["objective"] == obj or abs(r["objective"] - obj) <= 1e-9 + 1e-6 * abs(obj)


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_nlminb_same_bits_with_fallback_fma(case, monkeypatch):
    """Python < 3.13 has no math.fma: the exact fallback must lead to the same iterates, bit for bit."""
    a = _run(case)
    monkeypatch.setattr(_nlminb, "_fma", _fma._fma_exact)
    b = _run(case)
    assert _bits(a["par"]) == _bits(b["par"]) and _bits([a["objective"]]) == _bits([b["objective"]])
    assert (a["iterations"], a["evaluations"], a["message"], a["convergence"]) == \
        (b["iterations"], b["evaluations"], b["message"], b["convergence"])


def test_nlminb_control_names_and_errors():
    x0 = np.array([-1.2, 1.0])
    full = _nlminb.nlminb(x0, rosen)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        part = _nlminb.nlminb(x0, rosen, control={"iter": 3})                      # R: partial matching of names
        unk = _nlminb.nlminb(x0, rosen, control={"no.such.control": 1})          # R: warning, then ignored
    assert part["iterations"] == 3 and part["convergence"] == 1
    assert _bits(unk["par"]) == _bits(full["par"])
    with pytest.warns(UserWarning, match="unrecognized control element"):
        _nlminb.nlminb(x0, rosen, control={"no.such.control": 1})
    with pytest.raises(NotImplementedError):
        _nlminb.nlminb(x0, rosen, lower=0.0)
    # the wrapper used by the fitting functions: R's .chkconv() error, '_' accepted for '.'
    with pytest.raises(ValueError, match=r"Optimizer \(nlminb\) did not achieve convergence \(convergence = 1\)\."):
        nlminb_metafor(x0, rosen, control={"iter_max": 3})
    assert _bits(nlminb_metafor(x0, rosen)["par"]) == _bits(full["par"])


# ---- optimizer control arguments in the fitting functions (R metafor 5.3-4) -----------------------------------------
_BCG = {k: (np.array(v, dtype=float) if k != "alloc" else np.array(v, dtype=object)) for k, v in MREF["data"]["bcg"].items()}
_HACK = {k: np.array(v, dtype=float) for k, v in MREF["data"]["hack"].items()}
_CTLS = list(MREF["controls"])
# Measured gaps on arm64 macOS: location-scale alpha 4.8e-9 (default) and 3.2e-7 (early stop), beta 1.1e-10;
# rma_mv beta and se 1.2e-9; selmodel 3.9e-9.  The fits stop where R stops up to the rounding of the objective.
_FIT_TOL = dict(ls=(1e-6, 1e-8), mv=(1e-6, 1e-8), sel=(1e-6, 1e-8))


def _fit(kind, ctl):
    ctl = dict(ctl)
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        if kind == "ls":
            f = mf.rma_uni("yi", "vi", mods="~ ablat", scale="~ ablat", data=_BCG, control=ctl)
            out = {"alpha": f.alpha, "beta": f.beta, "se.alpha": f.se_alpha, "ll": f.logLik()}
        elif kind == "mv":
            f = mf.rma_mv("yi", "vi", mods="~ ablat", random="~ 1 | alloc/trial", data=_BCG, control=ctl)
            out = {"sigma2": f.sigma2, "beta": f.beta, "se": f.se, "ll": f.logLik()}
        else:
            base = mf.rma_uni("yi", "vi", data=_HACK, method="ML")
            f = mf.selmodel(base, type="halfnorm", control=dict(ctl, optimizer="nlminb"))
            out = {"delta": f.delta, "beta": f.beta, "tau2": f.tau2, "se.delta": f.se_delta, "ll": f.logLik(),
                   "LRT.tau2": f.LRT_tau2}
    return out, [str(w.message) for w in wl]


@pytest.mark.parametrize("kind", ["ls", "mv", "sel"])
@pytest.mark.parametrize("name", _CTLS)
def test_optimizer_control_like_R(kind, name):
    want, ctl = MREF[kind][name], MREF["controls"][name]
    if "error" in want and kind == "mv" and "nlminb" in want["error"] and not {"iter.max", "eval.max"} & set(ctl):
        # deliberate difference from R (COMPATIBILITY.md): singular or false convergence of nlminb in rma_mv is a
        # warning and a fit with the fallback optimizer; R stops with want["error"]
        got, wl = _fit(kind, ctl)
        assert [w for w in wl if "nlminb returned convergence code" in w and "R may stop with an error" in w], wl
        assert np.all(np.isfinite(np.ravel(got["beta"])))
        return
    if "error" in want:
        with pytest.raises((ValueError, RuntimeError)) as ei:
            _fit(kind, ctl)
        assert str(ei.value) == want["error"]
        return
    got, wl = _fit(kind, ctl)
    assert not [w for w in wl if "control" in w.lower()], wl          # R passes these names on without a warning
    rt, at = _FIT_TOL[kind]
    for nm, w in want.items():
        if kind == "mv" and nm == "sigma2":
            # a variance component that R reports as 1e-10 or 1e-4 is a zero estimate stopped early
            np.testing.assert_allclose(np.ravel(got[nm]), np.ravel(w), rtol=1e-4, atol=1e-6, err_msg="%s/%s/%s" % (kind, name, nm))
            continue
        hess = nm == "se.alpha"            # numerical Hessian, noise of 1e-4 in R itself: see PROVENANCE-rma-uni.md
        np.testing.assert_allclose(np.ravel(got[nm]), np.ravel(w), rtol=1e-3 if hess else rt, atol=at,
                                   err_msg="%s/%s/%s" % (kind, name, nm))


@pytest.mark.parametrize("kind", ["ls", "mv", "sel"])
def test_optimizer_control_changes_the_fit(kind):
    """rel.tol = 1e-4 stops early: the estimates differ from the default fit, as they do in R."""
    a, _ = _fit(kind, {})
    b, _ = _fit(kind, {"rel.tol": 1e-4})
    key = {"ls": "alpha", "mv": "ll", "sel": "delta"}[kind]
    assert not np.allclose(np.ravel(a[key]), np.ravel(b[key]), rtol=1e-7, atol=0)
    c, _ = _fit(kind, {"rel_tol": 1e-4})                                # '_' may be written for '.'
    assert _bits(np.ravel(b[key])) == _bits(np.ravel(c[key]))


def test_ls_norm_alpha_within_1e6_of_R():
    """The flat location-scale likelihood (case ls-norm of test_rma_uni): R stops at alpha[2] = -24.16; the scale
    coefficients agree to 1e-6 relative (the stand-in used before went on to -34.9).

    Oracle: the case ls-norm of the "rma" oracle read by oracle_common, except under R-order arithmetic (the default on
    arm64 macOS), where the case and its data come from oracle_uni/oracle-e1-ls-norm-live.json (generator:
    tests/port/oracle_e1/make_ls_norm.R; its meta block records R 4.6.0, metafor 5.3.4, aarch64-apple-darwin23; no
    separate session file is stored).  The spec must equal the original case's spec.
    Why the original still fails there (measured 21 Dec 2026 with R-order on and the original oracle forced): alpha[0]
    is 0.0672762753 against 0.0672761488, relative 1.9e-6, above the 1e-6 of this test (the likelihood is flat in
    alpha[1], near -24.16).  The commit that added the paired file (7092c6c7) gives as cause that the older oracles
    hold 15-digit data or values from another BLAS; that was not re-derived here."""
    sys.path.insert(0, HERE)
    import oracle_common as C
    O = C.load("rma")
    case = next(c for c in O["cases"] if c["id"] == "ls-norm")
    if _mv_optim._DEFAULT_R_LINALG and _mv_optim._R_LINALG:
        path = os.path.join(HERE, "oracle_uni", "oracle-e1-ls-norm-live.json")
        with open(path) as fh:
            O = C._walk(json.load(fh))
        matched, = O["cases"]
        assert matched["id"] == case["id"] and matched["spec"] == case["spec"]
        case = matched
    dd, kw = C.build_args(case["spec"], O["meta"]["data"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        f = mf.rma_uni(data=dd, **kw)
    np.testing.assert_allclose(f.alpha, case["alpha"], rtol=1e-6, atol=0)
    np.testing.assert_allclose(f.beta, case["beta"], rtol=1e-6, atol=0)
    np.testing.assert_allclose(f.logLik(), case["ll"], rtol=1e-8, atol=0)
