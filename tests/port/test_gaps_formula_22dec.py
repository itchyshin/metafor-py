# SPDX-License-Identifier: GPL-2.0-only
"""Formula powers, and the constants 0 and 1 inside a product, a nesting or a power, against R metafor 5.3-4.

R's terms() takes the power of ``x^n`` from a numeric constant, truncated to an integer, and stops with
"invalid power in formula" unless that integer is at least 2 (so ``x^1``, ``x^0``, ``x^-1``, ``x^1.5``, ``x^z``,
``x^(2)`` stop, ``x^2.5`` is ``x^2``).  A constant 0 or 1 inside ``*``, ``/``, ``:``, ``%in%`` or ``^`` has no terms
and only sets the intercept (last one written wins, the sign of the enclosing ``-`` flips it); an operation whose
left side has no terms has none.  ``x + -z`` and ``x - -z`` delete z from nothing.  The R script beside this file
(``test_gaps_formula_22dec_make.R``) made the values below as hexadecimal doubles (macOS arm64).
"""
import math
import platform
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf
import metafor._mv_optim as _mvo

R_ARITH = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"

D = pd.DataFrame(dict(
    yi=[0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0],
    vi=[0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03],
    x=[1.5, 2.25, 3.0, 4.5, 5.25, np.nan, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25],
    z=[0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5]))

# formula, coefficient names, beta, se, logLik, "empty model matrix" warning (R 5.3-4)
CASES = [
    ("x^2.5", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x^2L", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x^3", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("1:x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("0:x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], True),
    ("x*1", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x*0", ['x'], ['0x1.353de049dfabcp-6'], ['0x1.20e4b0d306785p-7'], ['0x1.3f2ee5309d2cp+0'], False),
    ("1*x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("0*x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], True),
    ("x:1", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("x + 1:z", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x + 0:z", ['x'], ['0x1.353de049dfabcp-6'], ['0x1.20e4b0d306785p-7'], ['0x1.3f2ee5309d2cp+0'], False),
    ("0 + 1:x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("1/x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("0/x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], True),
    ("x/1", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x %in% 1", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("1 %in% x", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("(x+1):z", ['intrcpt', 'x:z'], ['0x1.58f9555bf8c3bp-3', '0x1.741ae64a72e39p-7'], ['0x1.fa4ac4e6bdda2p-5', '0x1.1803877b87524p-7'], ['0x1.601f9c231b2fdp+1'], False),
    ("(x+0)^2", ['x'], ['0x1.353de049dfabcp-6'], ['0x1.20e4b0d306785p-7'], ['0x1.3f2ee5309d2cp+0'], False),
    ("x - 1:z", ['x'], ['0x1.353de049dfabcp-6'], ['0x1.20e4b0d306785p-7'], ['0x1.3f2ee5309d2cp+0'], False),
    ("(x-x)*z", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("z*(x-x)", ['intrcpt', 'z'], ['0x1.0df471e27b166p-3', '0x1.73f3acc70437fp-6'], ['0x1.fb5dd5f34c7dbp-5', '0x1.dfa60458b928ap-5'], ['0x1.ec73f38843fcp-1'], False),
    ("x:1:z", ['intrcpt'], ['0x1.13a0122124ac4p-3'], ['0x1.e74ef4a919555p-5'], ['0x1.78e4d07ee8e1cp+0'], False),
    ("x + -z", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x - -z", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
    ("x + -1", ['x'], ['0x1.353de049dfabcp-6'], ['0x1.20e4b0d306785p-7'], ['0x1.3f2ee5309d2cp+0'], False),
    ("x - -1", ['intrcpt', 'x'], ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], ['0x1.12c0fa3df1266p-3', '0x1.3a0a22b2afb52p-6'], ['0x1.e6d45de6b39ep+0'], False),
]

INVALID = ["x^1", "x^0", "x^-1", "x^1.5", "x^z", "x^(2)", "x^(1+1)", "x^TRUE", "x^NA", "x^0.0", "(x+z)^1", "(x+z)^1.5"]


def fit(fm):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        f = mf.rma("yi", "vi", mods="~ " + fm, data=D, method="REML")
    return f, any("empty model matrix" in str(w.message) for w in ws)


def hx(v):
    return [float.fromhex(s) for s in v]


@pytest.mark.parametrize("fm", INVALID)
def test_invalid_power_stops(fm):
    with pytest.raises(ValueError, match="invalid power in formula"):
        fit(fm)


@pytest.mark.parametrize("fm,names,beta,se,ll,empty", CASES, ids=[c[0] for c in CASES])
def test_matches_r(fm, names, beta, se, ll, empty):
    f, warned = fit(fm)
    assert list(f.beta_names) == names
    assert warned == empty
    if R_ARITH:
        np.testing.assert_allclose(np.ravel(f.beta), hx(beta), rtol=1e-9, atol=0)
        np.testing.assert_allclose(np.ravel(f.se), hx(se), rtol=1e-9, atol=0)
        assert math.isclose(float(mf.logLik(f)), hx(ll)[0], rel_tol=1e-9)
