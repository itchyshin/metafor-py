"""metafor._nlm.nlm against R's stats::nlm (R 4.6.0): every call of the objective, in order, and the returned fields.

Oracles (new files, written by R):
* tests/nlm_r_oracle.json (tests/nlm_make_oracle.R): test functions with default and non-default arguments,
  covering codes 1 to 5, hessian = TRUE, typsize / fscale, the central-difference retry after a failed line search,
  cubic backtracking, replaced non-finite values (with nlm's warnings) and a 1-d problem.
* tests/nlm_r_kon.json (tests/nlm_make_kon.R): the calls of .ll.rma.mv made by nlm inside
  rma.mv(yi, vi, random = ~ 1 | district/school, data = dat.konstantopoulos2011, control = list(optimizer = "nlm")),
  fed back here by look-up so the optimiser is tested alone.

Bit-equality needs the BLAS R used (vecLib on macOS arm64) and fused multiply-adds; elsewhere the module is the
same algorithm, so the call-by-call tests are skipped there and only the outcome is checked to a tolerance.
"""
import json
import math
import os
import platform
import warnings

import numpy as np
import pytest

from metafor import _nlm
from metafor._nlm import nlm

HERE = os.path.dirname(__file__)
ORACLE = json.load(open(os.path.join(HERE, "nlm_r_oracle.json")))
KON = json.load(open(os.path.join(HERE, "nlm_r_kon.json")))


def _accelerate():
    try:
        import scipy
        cfg = scipy.show_config(mode="dicts")
        return "accelerate" in str(cfg["Build Dependencies"]["blas"].get("name", "")).lower()
    except Exception:  # pragma: no cover
        return False


EXACT = _nlm.FUSED and platform.system() == "Darwin" and _accelerate()


# R's arithmetic: x^2 is x*x; sums from left to right
def _sq(v):
    return v * v


def rosen(x):
    return 100 * _sq(x[1] - _sq(x[0])) + _sq(1 - x[0])


def wood(x):
    return (100 * _sq(x[1] - _sq(x[0])) + _sq(1 - x[0]) + 90 * _sq(x[3] - _sq(x[2])) + _sq(1 - x[2])
            + 10.1 * (_sq(x[1] - 1) + _sq(x[3] - 1)) + 19.8 * (x[1] - 1) * (x[3] - 1))


def quad3(x):
    return _sq(x[0] - 1) + 2 * _sq(x[1] + 0.5) + 3 * _sq(x[2]) + x[0] * x[1]


def _exp(v):  # R: exp() overflows to Inf
    try:
        return math.exp(v)
    except OverflowError:
        return math.inf


def expw(x):
    return _exp(_sq(x[0]) + _sq(x[1]) / 2) + _sq(x[0] - 2)


def logw(x):  # R: log() of a negative number is NaN (with a warning)
    def lg(v):
        return math.log(v) if v > 0 else (-math.inf if v == 0 else math.nan)
    return -lg(x[0]) - lg(x[1]) + _sq(x[0]) + _sq(x[1]) - x[0] * x[1]


def noisy(x):
    return _sq(x[0] - 1) + _sq(x[1] - 2) + 1e-7 * math.sin(1e4 * x[0]) * math.cos(1e4 * x[1])


def flat(x):
    return math.floor(1e6 * (_sq(x[0] - 1) + _sq(x[1] - 2))) / 1e6


def oned(x):
    return _sq(x[0] - 3) + 1


def _lin(x):
    return -x[0] - x[1]


def _zero(x):
    return _sq(x[0]) + _sq(x[1])


FUNS = {"rosen": rosen, "wood": wood, "quad3": quad3, "expw": expw, "logw": logw, "noisy": noisy, "flat": flat,
        "oned": oned, "big": rosen, "stepmax": _lin, "quad3start": _zero}


def _fun(name):
    if name == "quad3_start_opt":
        return _zero
    if name.startswith("big_"):
        return rosen
    if name.startswith("stepmax_"):
        return _lin
    return FUNS[name.split("_")[0]]


def _kwargs(args):
    """R argument names to the translation's."""
    out = {}
    for k, v in (args or {}).items():
        out[k.replace(".", "_")] = v if not isinstance(v, list) else np.array(v, dtype=float)
    return out


def _calls(case):
    c = case.get("calls")
    return np.zeros((0, 0)) if c is None or len(c) == 0 else np.array(c, dtype=float)


def _run(case, fn):
    log = []

    def f(x):
        v = fn(x)
        log.append(np.append(np.array(x, dtype=float), v))
        return v

    kw = _kwargs(case["args"])
    if "hessian" in kw:
        kw["hessian"] = bool(kw["hessian"])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        res = nlm(f, np.array(case["par0"], dtype=float), **kw)
    nlm_warn = [str(x.message) for x in w if "replaced by maxim" in str(x.message)]
    return res, log, nlm_warn


@pytest.mark.parametrize("name", sorted(ORACLE["cases"]))
def test_nlm_matches_r(name):
    case = ORACLE["cases"][name]
    if not EXACT:  # pragma: no cover
        pytest.skip("call-by-call equality needs vecLib BLAS and fused multiply-add (macOS arm64)")
    res, log, nlm_warn = _run(case, _fun(name))
    calls = _calls(case)
    assert len(log) == len(calls)
    for a, b in zip(log, calls):
        assert np.array_equal(a, b, equal_nan=True)  # R logs the NaN the function returned, not the replacement
    assert res["code"] == case["code"]
    assert res["iterations"] == case["iterations"]
    assert res["minimum"] == case["minimum"]
    assert np.array_equal(res["estimate"], np.atleast_1d(np.array(case["estimate"], dtype=float)))
    assert np.array_equal(res["gradient"], np.atleast_1d(np.array(case["gradient"], dtype=float)))
    if case.get("hessian") is not None:
        assert np.array_equal(res["hessian"].ravel(order="F"), np.array(case["hessian"], dtype=float))
    r_nlm_warn = [w for w in case["warnings"] if "replaced by maxim" in w]
    assert nlm_warn == r_nlm_warn


def test_nlm_kon_trace():
    """The rma.mv kon case: R's objective calls reproduced from R's own values."""
    if not EXACT:  # pragma: no cover
        pytest.skip("call-by-call equality needs vecLib BLAS and fused multiply-add (macOS arm64)")
    calls = np.array(KON["calls"], dtype=float)
    look = {row[:6].tobytes(): row[6] for row in calls}
    log = []

    def f(x):
        x = np.array(x, dtype=float)
        log.append(x.copy())
        return look[x.tobytes()]   # KeyError = the path left R's

    res = nlm(f, calls[0, :6])
    assert len(log) == len(calls)
    assert all(np.array_equal(a, b[:6]) for a, b in zip(log, calls))
    assert res["code"] == KON["code"]
    assert res["iterations"] == KON["iterations"]
    assert res["minimum"] == KON["minimum"]
    assert np.array_equal(res["estimate"], np.array(KON["estimate"], dtype=float))
    assert np.array_equal(res["gradient"], np.array(KON["gradient"], dtype=float))


def test_nlm_argument_errors():
    with pytest.raises(ValueError, match="invalid gradient tolerance in nlm"):
        nlm(rosen, [-1.2, 1.0], gradtol=-1)
    with pytest.raises(ValueError, match="invalid iteration limit in nlm"):
        nlm(rosen, [-1.2, 1.0], iterlim=0)
    with pytest.raises(ValueError, match="minimization function has no good digits in nlm"):
        nlm(rosen, [-1.2, 1.0], ndigit=0)
    with pytest.raises(ValueError, match="invalid function value in 'nlm' optimizer"):
        nlm(lambda x: np.array([1.0, 2.0]), [1.0, 2.0])
