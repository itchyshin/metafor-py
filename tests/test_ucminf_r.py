"""metafor._ucminf.ucminf against R's ucminf::ucminf (ucminf 1.2.3): every call of the objective, in order, and the
returned fields.

Oracles (new files, written by R):
* tests/ucminf_r_oracle.json (tests/ucminf_make_oracle.R): test functions with default and non-default controls,
  covering convergence codes 1, 2, 3, 4, -4 and -7, forward and central differences and a given inverse Hessian.
* tests/ucminf_r_kon.json (tests/ucminf_make_kon.R): the 161 calls of .ll.rma.mv made by ucminf inside
  rma.mv(yi, vi, random = ~ 1 | district/school, data = dat.konstantopoulos2011, control = list(optimizer =
  "ucminf")), fed back here by look-up so the optimiser is tested alone.

Bit-equality needs the BLAS R used (vecLib on macOS arm64) and fused multiply-adds; elsewhere the module is the
same algorithm, so the call-by-call tests are skipped there and only the outcome is checked to a tolerance.
"""
import json
import os
import platform
import sys

import numpy as np
import pytest

from metafor import _ucminf
from metafor._ucminf import ucminf

HERE = os.path.dirname(__file__)
ORACLE = json.load(open(os.path.join(HERE, "ucminf_r_oracle.json")))
KON = json.load(open(os.path.join(HERE, "ucminf_r_kon.json")))


def _accelerate():
    try:
        import scipy
        cfg = scipy.show_config(mode="dicts")
        return "accelerate" in str(cfg["Build Dependencies"]["blas"].get("name", "")).lower()
    except Exception:  # pragma: no cover
        return False


EXACT = _ucminf.FUSED and platform.system() == "Darwin" and _accelerate()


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


FUNS = {"rosen": rosen, "wood": wood, "quad3": quad3}


def _control(c):
    if not c:
        return None
    out = {}
    for k, v in c.items():
        out[k] = v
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

    res = ucminf(np.array(case["par0"], dtype=float), f, control=_control(case["control"]))
    return res, log


def _leading_equal(log, calls):
    m = 0
    for a, b in zip(log, calls):
        if np.array_equal(a, b):
            m += 1
        else:
            break
    return m


# Strict xfail on x86-64 Linux: the stored convergence code is R's on arm64 macOS (4, zero step from line search, 445 calls).  R 4.6.1 with
# ucminf 1.2.3 on x86-64 Linux (Totoro, 21 Dec 2026) stops by small gradient instead: convergence 1, 425 calls, value
# 2.6449626495719286e-09, maxgradient 5.5995194941031664e-07, and the port gives exactly these numbers there.
_LINUX_X86_64 = sys.platform.startswith("linux") and platform.machine() == "x86_64"
_WOOD_LINUX = pytest.mark.xfail(_LINUX_X86_64, strict=True, reason=(
    "reference recorded from R on arm64 macOS (convergence 4 after 445 calls); R on x86-64 Linux stops with convergence 1 after 425 calls, "
    "value 2.6449626495719286e-09, and so does the port"))


@pytest.mark.parametrize("name", [pytest.param(n, marks=[_WOOD_LINUX] if n == "wood" else []) for n in sorted(ORACLE["cases"])])
def test_ucminf_matches_r(name):
    case = ORACLE["cases"][name]
    fn = FUNS[name.split("_")[0]]
    res, log = _run(case, fn)
    calls = _calls(case)
    assert res["convergence"] == case["convergence"]
    assert res["message"] == case["message"]
    if case["convergence"] < 0:
        assert len(log) == 0 and calls.size == 0
        return
    if EXACT:
        assert len(log) == len(calls)
        assert _leading_equal(log, calls) == len(calls)
        assert np.array_equal(res["par"], np.array(case["par"], dtype=float))
        assert res["value"] == case["value"]
        assert np.array_equal(res["invhessian_lt"], np.array(case["invhessian_lt"], dtype=float))
        info = case["info"]
        assert res["info"]["maxgradient"] == info["maxgradient"]
        assert res["info"]["laststep"] == info["laststep"]
        assert res["info"]["stepmax"] == info["stepmax"]
        assert res["info"]["neval"] == info["neval"]
    else:  # pragma: no cover - other BLAS / no fused multiply-add
        np.testing.assert_allclose(res["value"], case["value"], rtol=1e-6, atol=1e-8)


def test_ucminf_kon_trace():
    """The rma.mv kon case: R's 161 objective calls reproduced from R's own values; R stops with code 4."""
    calls = np.array(KON["calls"], dtype=float)
    look = {row[:6].tobytes(): row[6] for row in calls}
    log = []

    def f(x):
        x = np.array(x, dtype=float)
        log.append(x.copy())
        return look[x.tobytes()]   # KeyError = the path left R's

    if not EXACT:  # pragma: no cover
        pytest.skip("call-by-call equality needs vecLib BLAS and fused multiply-add (macOS arm64)")
    res = ucminf(calls[0, :6], f)
    assert len(log) == len(calls) == 161
    assert all(np.array_equal(a, b[:6]) for a, b in zip(log, calls))
    assert res["convergence"] == KON["convergence"] == 4
    assert res["message"] == KON["message"]
    assert res["value"] == KON["value"]
    assert np.array_equal(res["par"], np.array(KON["par"], dtype=float))
    assert np.array_equal(res["invhessian_lt"], np.array(KON["invhessian_lt"], dtype=float))
    for k in ("maxgradient", "laststep", "stepmax", "neval"):
        assert res["info"][k] == KON["info"][k]


def test_ucminf_control_names():
    with pytest.raises(ValueError, match="names\\(control\\)"):
        ucminf([1.0, 2.0], rosen, control={"reltol": 1e-8})
