# SPDX-License-Identifier: GPL-2.0-or-later
"""optim(method = "L-BFGS-B"): the translation of R 4.6.0 src/appl/lbfgsb.c (src/metafor/_lbfgsb.py) against R.

Oracle: tests/port/oracle_pyfix17/lbfgsb.json, made by tests/port/oracle_pyfix17/make_lbfgsb.R with R 4.6.0 on
arm64 macOS linked to the REFERENCE BLAS (libRblas.0.dylib, the BLAS whose ddot summation order the port
reproduces; R on this Mac defaults to Apple vecLib, whose ddot can differ in the last bits).  The JSON holds par,
value, counts, convergence and message for 31 problems, plus (as hexadecimal doubles) par and value for bitwise
comparison.

Three groups of problems:
* pure arithmetic (Rosenbrock, Wood, a bounded quadratic, parscale/fnscale, ...): the objective is computed by the
  same IEEE operations in R and Python, so par, value, counts, convergence and message agree exactly (bitwise on
  arm64 macOS, where the oracle was made).
* quantile-matching least squares as in estmeansd::qe.fit with the normal, log-normal and Weibull quantile
  functions: R's qnorm (AS 241) is reproduced bit for bit here (with the fused multiply-adds of the compiled R), and
  qlnorm, qweibull use libm exp/log1p/pow, so these fits are bitwise equal too.  The Weibull fits for two of
  the three quantile sets make R stop ("L-BFGS-B needs finite values of 'fn'": the line search steps to a tiny
  shape where qweibull overflows); Python raises the same error.  Guarded variants (non-finite -> 1e10) run to
  convergence.
* the same with gamma and beta quantile functions, for which scipy.special stands in for R's qgamma and qbeta:
  the objective differs from R's at about 1e-15 to 3e-14 (relative), the fits agree to 1e-12 in par with the
  same iteration counts (details at INEXACT_TOL).
"""
import json
import math
import os
import platform

import numpy as np
import pytest

from metafor._fma import fma as _fma
from metafor._lbfgsb import optim_lbfgsb

special = pytest.importorskip("scipy.special")

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "oracle_pyfix17", "lbfgsb.json")) as _fh:
    ORACLE = json.load(_fh)
PROBLEMS = {p["name"]: p for p in ORACLE["problems"]}


# ---------------------------------------------------------------------------------------------------------------
# pure-arithmetic objectives (same operation order as the R code in make_lbfgsb.R)
# ---------------------------------------------------------------------------------------------------------------
def fr(x):
    d = x[1] - x[0] * x[0]
    e = 1.0 - x[0]
    return 100.0 * (d * d) + e * e


def grr(x):
    d = x[1] - x[0] * x[0]
    return np.array([-400.0 * x[0] * d - 2.0 * (1.0 - x[0]), 200.0 * d])


_CC = (3.0, -2.0, 0.5)
_WW = (1.0, 4.0, 2.0)


def fq(x):
    s = 0.0
    for i in range(3):
        d = x[i] - _CC[i]
        s = s + _WW[i] * (d * d)
    return s


def gq(x):
    return np.array([2.0 * _WW[i] * (x[i] - _CC[i]) for i in range(3)])


def fw(x):
    a = x[0] * x[0] - x[1]
    b = x[0] - 1.0
    c = x[2] - 1.0
    e = x[2] * x[2] - x[3]
    f2 = x[1] - 1.0
    f4 = x[3] - 1.0
    return (100.0 * (a * a) + b * b + c * c + 90.0 * (e * e) + 10.1 * (f2 * f2 + f4 * f4)
            + 19.8 * f2 * f4)


def fr5(x):
    s = 0.0
    for i in range(4):
        a = x[i + 1] - x[i] * x[i]
        b = 1.0 - x[i]
        s = s + (100.0 * (a * a) + b * b)
    return s


def fps(x):
    a = x[0] - 0.3
    b = x[1] - 30.0
    return 100.0 * (a * a) + (b * b) / 100.0 + 0.01 * x[0] * x[1]


def f1s(x):
    a = x[0] - 2.0
    return a * a + math.exp(x[1]) + x[0] * x[1]


ARITH = {
    "rosen_nograd": (fr, None), "rosen_grad": (fr, grr), "rosen_bnd_grad": (fr, grr),
    "rosen_bnd_nograd": (fr, None), "rosen_maxit5": (fr, grr), "rosen_factr_pgtol_lmm": (fr, grr),
    "rosen_ndeps": (fr, None), "quad_bound3": (fq, gq), "wood4_box": (fw, None), "wood4_unbounded": (fw, None),
    "rosen5_box": (fr5, None), "parscale_fnscale": (fps, None), "onesided_lower": (f1s, None),
}


# ---------------------------------------------------------------------------------------------------------------
# quantile-matching objectives; scipy.special in place of R's q-functions
# ---------------------------------------------------------------------------------------------------------------
def _pow(a, b):
    try:
        return a ** b
    except OverflowError:
        return math.inf
    except ZeroDivisionError:
        return math.inf


# R's qnorm (Wichura's AS 241, PPND16, as in R 4.6.0 src/nmath/qnorm.c) with the fused multiply-adds the compiled
# R uses on arm64; checked bit for bit against R's qnorm on 2,500 probabilities when the port was made.
_QA = (3.3871328727963666080, 133.14166789178437745, 1971.5909503065514427, 13731.693765509461125,
       45921.953931549871457, 67265.770927008700853, 33430.575583588128105, 2509.0809287301226727)
_QB = (1.0, 42.313330701600911252, 687.18700749205790830, 5394.1960214247511077, 21213.794301586595867,
       39307.895800092710610, 28729.085735721942674, 5226.4952788528545610)
_QC = (1.42343711074968357734, 4.63033784615654529590, 5.76949722146069140550, 3.64784832476320460504,
       1.27045825245236838258, 0.241780725177450611770, 0.0227238449892691845833, 7.74545014278341407640e-4)
_QD = (1.0, 2.05319162663775882187, 1.67638483018380384940, 0.689767334985100004550, 0.148103976427480074590,
       0.0151986665636164571966, 5.47593808499534494600e-4, 1.05075007164441684324e-9)
_QE = (6.65790464350110377720, 5.46378491116411436990, 1.78482653991729133580, 0.296560571828504891230,
       0.0265321895265761230930, 0.00124266094738807843860, 2.71155556874348757815e-5, 2.01033439929228813265e-7)
_QF = (1.0, 0.599832206555887937690, 0.136929880922735805310, 0.0148753612908506148525,
       7.86869131145613259100e-4, 1.84631831751005468180e-5, 1.42151175831644588870e-7, 2.04426310338993978564e-15)


def _horner(c, r):
    v = c[7]
    for k in range(6, -1, -1):
        v = _fma(v, r, c[k])
    return v


def _qnorm_std(p):
    q = p - 0.5
    if abs(q) <= 0.425:
        r = _fma(-q, q, 0.180625)
        return q * _horner(_QA, r) / _horner(_QB, r)
    lp = math.log(p if q < 0 else (0.5 - p) + 0.5)
    r = math.sqrt(-lp)
    if r <= 5.0:
        r += -1.6
        val = _horner(_QC, r) / _horner(_QD, r)
    else:
        r += -5.0
        val = _horner(_QE, r) / _horner(_QF, r)
    return -val if q < 0 else val


def _q_norm(p, mu, sd):
    return _fma(sd, _qnorm_std(p), mu)


def _q_lnorm(p, mu, sd):
    return math.exp(_q_norm(p, mu, sd))


def _q_gamma(p, shape, rate):
    return float(special.gammaincinv(shape, p)) * (1.0 / rate)


def _q_weibull(p, shape, scale):
    return scale * _pow(-math.log1p(-p), 1.0 / shape)


def _q_beta(p, a, b):
    return float(special.betaincinv(a, b, p))


def quantile_objective(family, probs, quants):
    qf = {"norm": _q_norm, "lnorm": _q_lnorm, "gamma": _q_gamma, "weibull": _q_weibull,
          "weibullguard": _q_weibull, "beta": _q_beta}[family]
    guard = family == "weibullguard"

    def obj(th):
        t0 = float(th[0])
        t1 = float(th[1])
        s = 0.0
        for p, q in zip(probs, quants):
            d = qf(p, t0, t1) - q
            s = s + d * d
        if guard and not math.isfinite(s):
            return 1e10
        return s
    return obj


def _dec(ent, key):
    """Exact doubles: the JSON decimals are rounded to 15 digits, the *_hex fields are exact."""
    return [float.fromhex(h) for h in _scalar_or_list(ent[key + "_hex"])]


def objective_for(ent):
    """(fn, gr) for an oracle entry."""
    if ent["name"] in ARITH:
        return ARITH[ent["name"]]
    quants = _dec(ent, "quants_scaled") if ent["family"] == "beta" else _dec(ent, "quants")
    return quantile_objective(ent["family"], _dec(ent, "probs"), quants), None


def run_py(ent):
    fn, gr = objective_for(ent)
    return optim_lbfgsb(fn, _dec(ent, "par0"), lower=_dec(ent, "lower"), upper=_dec(ent, "upper"), gr=gr,
                        control=ent["control"] or None)


def _scalar_or_list(v):
    return v if isinstance(v, list) else [v]


def _hex_equal(py_vals, hex_strs):
    return all(float(v).hex() == float.fromhex(h).hex() for v, h in zip(py_vals, _scalar_or_list(hex_strs)))


# ---------------------------------------------------------------------------------------------------------------
# agreement with the oracle
# ---------------------------------------------------------------------------------------------------------------
# The oracle was made on arm64 macOS; there R's libm and the fused multiply-adds of the compiled code are what the
# port reproduces, so par, value and counts are bitwise equal.  On other platforms libm (log, exp, pow, sqrt) can
# differ in the last bit and a fit can take a different path, so only a tolerance is checked there.
BITWISE = platform.system() == "Darwin" and platform.machine() == "arm64"


def _check_exact(ent, r):
    assert r["convergence"] == ent["convergence"]
    assert r["message"] == ent["message"]
    if BITWISE:
        assert list(r["counts"]) == ent["counts"]
        assert _hex_equal(r["par"], ent["par_hex"]), (list(r["par"]), ent["par"])
        assert _hex_equal([r["value"]], ent["value_hex"])
    else:
        np.testing.assert_allclose(r["par"], ent["par"], rtol=1e-6, atol=1e-8)
        assert r["value"] == pytest.approx(ent["value"], rel=1e-6, abs=1e-10)


@pytest.mark.parametrize("name", sorted(ARITH))
def test_arithmetic_problem(name):
    ent = PROBLEMS[name]
    r = run_py(ent)
    _check_exact(ent, r)
    np.testing.assert_allclose(r["par"], ent["par"], rtol=1e-8, atol=1e-10)
    assert r["value"] == pytest.approx(ent["value"], rel=1e-8, abs=1e-12)


def test_counts_object_matches_r_names():
    r = optim_lbfgsb(fr, [-1.2, 1.0], gr=grr)
    assert r["counts"]["function"] == 47 and r["counts"]["gradient"] == 47
    fn_count, gr_count = r["counts"]
    assert (fn_count, gr_count) == (47, 47)
    assert r["par"].shape == (2,) and isinstance(r["value"], float)


def test_r_documented_rosenbrock_result():
    # example(optim) in R: optim(c(-1.2, 1), fr, grr, method = "L-BFGS-B") gives value 2.267e-13 in 47 evaluations
    r = optim_lbfgsb(fr, [-1.2, 1.0], gr=grr)
    assert r["convergence"] == 0 and r["value"] == pytest.approx(2.267e-13, rel=1e-3)
    assert r["message"] == "CONVERGENCE: REL_REDUCTION_OF_F <= FACTR*EPSMCH"


def test_maxit_reached():
    r = optim_lbfgsb(fr, [-1.2, 1.0], gr=grr, control={"maxit": 5})
    assert r["convergence"] == 1 and r["message"] == "NEW_X"


def test_nonfinite_fn_raises_like_r():
    with pytest.raises(ValueError, match="L-BFGS-B needs finite values of 'fn'"):
        optim_lbfgsb(lambda x: math.inf, [1.0, 2.0])
    with pytest.raises(ValueError, match="L-BFGS-B needs finite values of 'fn'"):
        optim_lbfgsb(lambda x: math.nan, [1.0, 2.0], lower=0.0, upper=3.0)


def test_other_r_errors():
    with pytest.raises(ValueError, match="non-finite value supplied by optim"):
        optim_lbfgsb(fr, [math.nan, 1.0], gr=grr)
    with pytest.raises(ValueError, match="evaluates to length 2 not 1"):
        optim_lbfgsb(lambda x: np.array([1.0, 2.0]), [1.0])
    with pytest.raises(ValueError, match="gradient in optim evaluated to length 1 not 2"):
        optim_lbfgsb(fr, [-1.2, 1.0], gr=lambda x: np.array([1.0]))
    with pytest.raises(ValueError, match="'ndeps' is of the wrong length"):
        optim_lbfgsb(fr, [-1.2, 1.0], control={"ndeps": [1e-3]})
    with pytest.raises(ValueError, match="'parscale' is of the wrong length"):
        optim_lbfgsb(fr, [-1.2, 1.0], control={"parscale": [1.0]})


def test_infeasible_bounds_gives_error_52():
    r = optim_lbfgsb(fr, [0.0, 0.0], lower=[1.0, 1.0], upper=[0.0, 0.0], gr=grr)
    assert r["convergence"] == 52 and r["message"] == "ERROR: NO FEASIBLE SOLUTION"
    assert tuple(r["counts"]) == (0, 0)


def test_zero_parameters_nothing_to_do():
    r = optim_lbfgsb(lambda x: 3.0, [])
    assert r["message"] == "NOTHING TO DO" and r["value"] == 3.0 and tuple(r["counts"]) == (1, 0)


# ---------------------------------------------------------------------------------------------------------------
# quantile-matching problems

# ---------------------------------------------------------------------------------------------------------------
# quantile-matching problems (estmeansd::qe.fit objectives)
# ---------------------------------------------------------------------------------------------------------------
QNAMES = [n for n in PROBLEMS if "family" in PROBLEMS[n]]
# normal, log-normal and Weibull objectives reproduce R's q-functions bit for bit (AS 241 with the compiled code's
# fused multiply-adds above; exp/log/pow from libm), so those fits are bitwise equal to R's.
EXACT_FAMILIES = {"norm", "lnorm", "weibull", "weibullguard"}
# gamma and beta use scipy.special (gammaincinv, betaincinv) in place of R's qgamma (AS 91 + Newton) and qbeta
# (TOMS 708 based): the objectives agree to about 1e-15 (start) and 5e-15 to 3e-14 (at the solution) relative to R's,
# and the optimiser's path then differs at that level.  Measured against the reference-BLAS oracle (max |dpar|,
# |dvalue|): qgamma_A 8.7e-13, 5e-16; qgamma_B 1.4e-13, 1.9e-15; qbeta_A 2.3e-14, 9e-19; qbeta_B 2.4e-13,
# 4e-17; qbeta_C 8.2e-14, 3e-17; iteration counts equal.  Tolerances below are about 100 times the measured values.
INEXACT_TOL = {"par": 1e-10, "value": 1e-12}
# qgamma_C_five: R's own run ends with "ERROR: ABNORMAL_TERMINATION_IN_LNSRCH" (convergence 52, 50 evaluations)
# because noise in R's qgamma (~1e-15 relative) defeats the line search near the solution; the Python run, whose
# noise is different, converges normally in 24 evaluations (so does R with Apple's vecLib BLAS: 24 evaluations,
# convergence 0).  Both stop at the same point: max |dpar| 1.1e-12, |dvalue| 4.4e-16.
ABNORMAL_R = {"qgamma_C_five"}


def test_oracle_has_expected_quantile_problems():
    fams = {PROBLEMS[n]["family"] for n in QNAMES}
    assert fams == {"norm", "lnorm", "gamma", "weibull", "weibullguard", "beta"}
    assert len(PROBLEMS) >= 10


@pytest.mark.parametrize("name", QNAMES)
def test_quantile_problem(name):
    ent = PROBLEMS[name]
    if "error" in ent:
        # R stops: the objective overflowed to Inf during the line search (qweibull with a tiny shape)
        with pytest.raises(ValueError, match=ent["error"].replace("(", r"\(").replace(")", r"\)")):
            run_py(ent)
        return
    r = run_py(ent)
    if ent["family"] in EXACT_FAMILIES:
        _check_exact(ent, r)
        return
    if name in ABNORMAL_R:
        assert ent["convergence"] == 52 and r["convergence"] == 0
        np.testing.assert_allclose(r["par"], ent["par"], rtol=0, atol=1e-9)
        assert abs(r["value"] - ent["value"]) <= 1e-12 * max(1.0, abs(ent["value"]))
        return
    assert r["convergence"] == ent["convergence"] and r["message"] == ent["message"]
    # platform-fragile (PYFIX18): scipy's gammaincinv / betaincinv stand-ins for R's qgamma / qbeta give other last
    # bits on Linux than on macOS, which changes the evaluation count of the line search (qgamma_B on Linux: 35 vs
    # R's 32); counts are compared exactly only where the oracle was made (arm64 macOS)
    if BITWISE:
        assert list(r["counts"]) == ent["counts"]
    np.testing.assert_allclose(r["par"], ent["par"], rtol=INEXACT_TOL["par"], atol=INEXACT_TOL["par"])
    assert abs(r["value"] - ent["value"]) <= INEXACT_TOL["value"] * max(1.0, abs(ent["value"]))


@pytest.mark.parametrize("name", [n for n in QNAMES if PROBLEMS[n]["family"] in ("gamma", "beta")])
def test_gamma_beta_objective_close_to_r(name):
    """scipy's gamma/beta quantile functions against R's, through the objective at the start and at R's solution."""
    ent = PROBLEMS[name]
    fn, _ = objective_for(ent)
    f0 = fn(_dec(ent, "par0"))
    assert f0 == pytest.approx(float.fromhex(ent["f_start_hex"]), rel=1e-13)
    f1 = fn(_dec(ent, "par"))
    assert f1 == pytest.approx(float.fromhex(ent["f_par_hex"]), rel=1e-12)
