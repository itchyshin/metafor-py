"""metafor._dfoptim.hjk / nmk / mads against R's dfoptim 2023.1.0 (live R 4.6.0): every call of the objective, in
order, and every returned field, the warnings and the error text.

Oracle (a new file, written by R): tests/dfoptim_r_oracle.json.gz (tests/dfoptim_make_oracle.R): test functions with
default and non-default controls (restarts, maximize, partial control names, maxfeval, target, bounds, scale vector,
both poll styles, line search on and off, NaN values of the objective, the argument errors).  Every call is stored as
C99 hex strings, so -0, NaN and Inf are exact.  The test functions use only + - * (exact in IEEE arithmetic), so the
same functions are evaluated here; the second test feeds the optimiser R's own function values by look-up, so the
optimiser is tested alone.

Bit-equality of nmk() needs the BLAS R used (vecLib on macOS arm64; crossprod() is a dgemv call): elsewhere the call
by call test of nmk is skipped and only the outcome is checked to a tolerance.
"""
import gzip
import json
import os
import platform
import warnings

import numpy as np
import pytest

from metafor import _dfoptim, r_rng

HERE = os.path.dirname(__file__)
ORACLE = json.load(gzip.open(os.path.join(HERE, "dfoptim_r_oracle.json.gz"), "rt"))
CASES = ORACLE["cases"]


def _accelerate():
    try:
        import scipy
        cfg = scipy.show_config(mode="dicts")
        return "accelerate" in str(cfg["Build Dependencies"]["blas"].get("name", "")).lower()
    except Exception:  # pragma: no cover
        return False


EXACT = platform.system() == "Darwin" and _accelerate()


def hx(v):
    v = float(v)
    if v != v:
        return "NaN"
    if v in (float("inf"), float("-inf")):
        return "Inf" if v > 0 else "-Inf"
    return v.hex()


def unhx(s):
    return {"NaN": float("nan"), "NA": float("nan"), "Inf": float("inf"), "-Inf": float("-inf")}.get(s) \
        if s in ("NaN", "NA", "Inf", "-Inf") else float.fromhex(s)


def unhx_vec(v):
    return np.array([unhx(z) for z in (v if isinstance(v, list) else [v])], dtype=float)


def _canon(o):
    """Respell every C99 hex string of the oracle the way float.hex() does (the same doubles)."""
    if isinstance(o, str):
        return hx(unhx(o)) if (o.startswith(("0x", "-0x")) or o in ("NaN", "NA", "Inf", "-Inf")) else o
    if isinstance(o, list):
        return [_canon(z) for z in o]
    if isinstance(o, dict):
        return {k: (_canon(v) if k not in ("error", "warnings", "messages", "algo", "fn") else v) for k, v in o.items()}
    return o


for _c in CASES.values():
    for _k in ("x", "f", "par0", "result", "iterlog", "extra"):
        if _k in _c:
            _c[_k] = _canon(_c[_k])
for _k, _v in ORACLE["facts"].items():
    ORACLE["facts"][_k] = _canon(_v)


def _same(a, b):
    """Bit equality of two doubles (NaN equal NaN, -0 differs from 0)."""
    return hx(a) == hx(b)


# R's arithmetic: sums from left to right, x^2 is x*x (the functions only use + - *)
def rosen(x):
    return 100 * (x[1] - x[0] * x[0]) * (x[1] - x[0] * x[0]) + (1 - x[0]) * (1 - x[0])


def wood(x):
    return (100 * (x[1] - x[0] * x[0]) * (x[1] - x[0] * x[0]) + (1 - x[0]) * (1 - x[0])
            + 90 * (x[3] - x[2] * x[2]) * (x[3] - x[2] * x[2]) + (1 - x[2]) * (1 - x[2])
            + 10.1 * ((x[1] - 1) * (x[1] - 1) + (x[3] - 1) * (x[3] - 1)) + 19.8 * (x[1] - 1) * (x[3] - 1))


def quad6(x):
    s = 0.0
    for i in range(1, 7):
        s = s + i * (x[i - 1] - i / 10) * (x[i - 1] - i / 10)
    return s + 0.5 * x[0] * x[1]


def abs6(x):
    s = 0.0
    for i in range(1, 7):
        s = s + abs(x[i - 1] - i / 4)
    return s + 0.1 * abs(x[0] * x[1])


def nanf(x):
    return float("nan") if (x[0] < -0.5 or x[1] > 2) else rosen(x)


def mrosen(x):
    return -rosen(x)


FUNS = dict(rosen=rosen, wood=wood, quad6=quad6, abs6=abs6, nanf=nanf, mrosen=mrosen)


def _control(case):
    c = case.get("control")
    return dict(c) if c else None


def _extra(case):
    out = {}
    for k, v in (case.get("extra") or {}).items():
        out[k] = unhx_vec(v)
    return out


def _call(case, fn):
    algo = getattr(_dfoptim, case["algo"])
    par0 = unhx_vec(case["par0"])
    kw = _extra(case)
    if case.get("seed") is not None:
        r_rng.set_seed(case["seed"])
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            res = algo(par0, fn, control=_control(case), **kw)
            err = None
        except (ValueError, RuntimeError) as e:
            res, err = None, str(e)
    return res, err, [str(z.message) for z in w if issubclass(z.category, _dfoptim.DfoptimWarning)]


def _run(case, lookup):
    log = []
    fnr = FUNS[case["fn"]]
    table = {}
    if lookup:
        for xs, fs in zip(case["x"], case["f"]):
            table.setdefault(tuple(xs), []).append(fs)

    def fn(x):
        key = tuple(hx(z) for z in x)
        v = None
        if lookup:
            lst = table.get(key)
            v = unhx(lst[0]) if lst else float("nan")
        else:
            v = fnr(np.asarray(x, dtype=float))
        log.append((key, hx(v)))
        return v

    res, err, warns = _call(case, fn)
    return res, err, warns, log


def _check(name, lookup):
    case = CASES[name]
    res, err, warns, log = _run(case, lookup)
    if case.get("error"):
        assert err == case["error"]
        if case["algo"] in ("hjk", "nmk") or case["x"] == []:
            pass
    else:
        assert err is None, err
    r_calls = list(zip(map(tuple, case["x"]), case["f"]))
    if case["algo"] != "nmk" or EXACT:
        if lookup:
            assert [k for k, _ in log] == [k for k, _ in r_calls]
        else:
            assert log == r_calls
    else:  # pragma: no cover - other BLAS: only the outcome
        pass
    assert warns == [str(z) for z in case["warnings"]]
    if res is None:
        return
    R = case["result"]
    for k, v in R.items():
        if k == "message":
            assert res[k] == v
        elif k in ("par",):
            if case["algo"] != "nmk" or EXACT:
                assert [hx(z) for z in res[k]] == list(v)
            else:  # pragma: no cover
                np.testing.assert_allclose(res[k], unhx_vec(v), rtol=1e-7, atol=1e-9)
        else:
            if case["algo"] != "nmk" or EXACT:
                assert _same(res[k], unhx(v[0] if isinstance(v, list) else v)), (k, res[k], v)
            else:  # pragma: no cover
                np.testing.assert_allclose(float(res[k]), unhx(v[0] if isinstance(v, list) else v), rtol=1e-7, atol=1e-9)
    if "iterlog" in case:
        for k, v in case["iterlog"].items():
            assert [hx(z) for z in res["iterlog"][k]] == list(v), k


NAMES = sorted(CASES)


@pytest.mark.parametrize("name", NAMES)
def test_dfoptim_matches_r_feeding_r_values(name):
    """The optimiser alone: R's function values by look-up; every point asked for must be R's, in order."""
    _check(name, lookup=True)


@pytest.mark.parametrize("name", [n for n in NAMES if not CASES[n].get("error")])
def test_dfoptim_matches_r_with_python_function(name):
    """The same functions evaluated here: every call (point and value) and every returned field bit for bit."""
    _check(name, lookup=False)


def test_r_arithmetic_facts():
    F = ORACLE["facts"]
    a = _dfoptim._rmean([0.1, 0.2, 0.7, 1 / 3]), _dfoptim._rmean([1e16, 1, -1e16, 3, 7]), \
        _dfoptim._rmean([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7])
    assert [hx(z) for z in a] == F["mean"]
    M = np.array([0.1, 0.7, 1 / 3, 0.2, 0.9, 1 / 7, 0.3, 0.45, 2 / 3]).reshape(3, 3, order="F")
    assert [hx(z) for z in _dfoptim._rowmeans(M)] == F["rowmeans"]
    assert [hx(z) for z in _dfoptim._colsums(M * M)] == F["colsums"]
    assert [hx(z) for z in _dfoptim._colsums(M) / 3] == F["colmeans"]
    import math
    assert [hx(math.floor(math.log2(1 / t))) for t in (1e-6, 1e-8, 2 ** -10, 2 ** -20, 1e-3, 3e-7)] == F["log2"]


def test_partial_control_name_semantics():
    # match.arg(several.ok = TRUE): unmatched names are dropped when another matches; none matching is an error
    assert _dfoptim._match_arg_several(["maxf", "zzz"], ["tol", "maxfeval"]) == ["maxfeval"]
    with pytest.raises(ValueError):
        _dfoptim._match_arg_several(["zzz"], ["tol", "maxfeval"])
    with pytest.raises(ValueError):  # ambiguous partial match: pmatch gives 0
        _dfoptim._match_arg_several(["ma"], ["maxfeval", "maximize"])
