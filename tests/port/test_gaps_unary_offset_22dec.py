# SPDX-License-Identifier: GPL-2.0-only
"""A unary + or - after an operator, and offset() terms, in mods, scale and rma_mv mods, against R metafor 5.3-4.

R reads a unary sign as the right operand of any binary operator (``z*-x``, ``x:-z``, ``x/-z``, ``x %in% -z``): a
unary + changes nothing, a unary - has no terms and only flips the intercept it holds (``x*-1`` drops the intercept).
A term with an ``offset()`` variable in it is dropped from the model matrix without comment (so ``x*offset(o)`` is
``x``, ``offset(o)`` alone leaves the intercept, ``0 + offset(o)`` warns about the empty model matrix), a missing
value in the offset column drops no row, and the offset argument is still evaluated: a missing object, a length
other than k, or a wrong number of arguments stops with R's message.  ``I(offset(o))`` is an ordinary column.
The R script beside this file (``test_gaps_unary_offset_22dec_make.R``) made the values below as hexadecimal doubles
(macOS arm64).
"""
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
    z=[0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5],
    o=[0.1, 0.2, 0.0, 0.3, -0.1, 0.2, 0.1, 0.0, 0.4, 0.1, 0.2, -0.2],
    on=[0.1, 0.2, np.nan, 0.3, -0.1, 0.2, 0.1, 0.0, 0.4, 0.1, 0.2, -0.2],
    g=[1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4]))

# label, beta (and alpha for scale), k, "empty model matrix" warning -- or label, 'ERR', R's message
CASES = [
    ("z*-x", ['0x1.0df471e27b166p-3', '0x1.73f3acc70437fp-6'], 12, False),
    ("x:-z", ['0x1.13a0122124ac4p-3'], 12, False),
    ("z:+x", ['0x1.58f9555bf8c3bp-3', '0x1.741ae64a72e39p-7'], 11, False),
    ("z*+x", ['0x1.b3004863f9897p-3', '-0x1.bf518217e5814p-5', '-0x1.b63d227c0bebfp-8', '0x1.2a49e790bcfddp-6'], 11, False),
    ("x + z*-x", ['0x1.a5a9a69879b5dp-3', '-0x1.b6678416985c3p-8', '0x1.14d5716d4452dp-4'], 11, False),
    ("x/-z", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x %in% -z", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("-x:z", ['0x1.13a0122124ac4p-3'], 12, False),
    ("x*-1", ['0x1.353de049dfabcp-6'], 11, False),
    ("x:-1", ['0x1.13a0122124ac4p-3'], 12, True),
    ("z*-(x+1)", ['0x1.1ead30f03e7a5p-5'], 12, False),
    ("x*- -z", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x*- - -1", ['0x1.353de049dfabcp-6'], 11, False),
    ("x - z*-x", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("(x + z)*-x", ['0x1.a5a9a69879b5dp-3', '-0x1.b6678416985c3p-8', '0x1.14d5716d4452dp-4'], 11, False),
    ("x:-z:z", ['0x1.13a0122124ac4p-3'], 12, False),
    ("x*-z*z", ['0x1.b3004863f9894p-3', '-0x1.b63d227c0becep-8', '-0x1.bf518217e5828p-5', '0x1.2a49e790bcfe3p-6'], 11, False),
    ("x*-(z-1)", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x*+-z", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x:-z + z", ['0x1.0df471e27b166p-3', '0x1.73f3acc70437fp-6'], 12, False),
    ("offset(o)", ['0x1.13a0122124ac4p-3'], 12, False),
    ("x + offset(o)", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("offset(o) + x", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x*offset(o)", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x:offset(o)", ['0x1.13a0122124ac4p-3'], 12, False),
    ("x + offset(o):z", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("offset(on) + x", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("offset(on)", ['0x1.13a0122124ac4p-3'], 12, False),
    ("z + offset(on)", ['0x1.0df471e27b166p-3', '0x1.73f3acc70437fp-6'], 12, False),
    ("x + offset(2*o)", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("0 + offset(o)", ['0x1.13a0122124ac4p-3'], 12, True),
    ("0 + x + offset(o)", ['0x1.353de049dfabcp-6'], 11, False),
    ("offset(o) - 1", ['0x1.13a0122124ac4p-3'], 12, True),
    ("x + I(offset(o))", ['0x1.162a5b2e0022ap-2', '-0x1.a0fa1cba38f98p-7', '-0x1.6f650470bde24p-2'], 11, False),
    ("x/offset(o)", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("(x+offset(o))*z", ['0x1.b3004863f9894p-3', '-0x1.b63d227c0becep-8', '-0x1.bf518217e5828p-5', '0x1.2a49e790bcfe3p-6'], 11, False),
    ("x - offset(o)", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x %in% offset(o)", ['0x1.13a0122124ac4p-3'], 12, False),
    ("(x + offset(o))^2", ['0x1.c2c978465b31ap-3', '-0x1.28862c91ba1ecp-7'], 11, False),
    ("x + offset(nonexist)", 'ERR', "object 'nonexist' not found"),
    ("x + offset(1)", 'ERR', "variable lengths differ (found for 'offset(1)')"),
    ("x + offset(o,z)", 'ERR', "unused argument (z)"),
    ("x + offset()", 'ERR', "argument \"object\" is missing, with no default"),
    ("scale: offset(o)", ['0x1.13a03e19cd213p-3', '-0x1.508664a8fecf3p+4'], 12, False),
    ("scale: z + offset(on)", ['0x1.147583616bedfp-3', '-0x1.e07a06251f111p+2', '0x1.0856a2c82888p+0'], 12, False),
    ("scale: z:offset(o) + z", ['0x1.147583616bedfp-3', '-0x1.e07a06251f111p+2', '0x1.0856a2c82888p+0'], 12, False),
    ("scale: offset(nonexist) + z", 'ERR', "object 'nonexist' not found"),
    ("mv: z + offset(o)", ['0x1.0ee83773928efp-3', '0x1.795963e97baf1p-6'], 12, False),
    ("mv: offset(on) + z", ['0x1.0ee83773928efp-3', '0x1.795963e97baf1p-6'], 12, False),
    ("mv: 0 + offset(o)", ['0x1.13a03e1ce307bp-3'], 12, True),
    ("mv: z*offset(o)", ['0x1.0ee83773928efp-3', '0x1.795963e97baf1p-6'], 12, False),
    ("mv: z + offset(nonexist)", 'ERR', "object 'nonexist' not found"),
]


def run(label):
    if label.startswith("scale: "):
        return mf.rma("yi", "vi", scale="~ " + label[7:], data=D)
    if label.startswith("mv: "):
        return mf.rma_mv("yi", "vi", mods="~ " + label[4:], random="~ 1 | g", data=D)
    return mf.rma("yi", "vi", mods="~ " + label, data=D, method="REML")


@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_matches_r(case):
    label = case[0]
    if case[1] == "ERR":
        with pytest.raises(ValueError) as e:
            run(label)
        assert case[2] in str(e.value)
        return
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        f = run(label)
    assert any("empty model matrix" in str(w.message) for w in ws) == case[3]
    assert f.k == case[2]
    got = list(np.ravel(f.beta)) + ([] if getattr(f, "alpha", None) is None else list(np.ravel(f.alpha)))
    want = [float.fromhex(s) for s in case[1]]
    assert len(got) == len(want)
    if R_ARITH:
        assert got == want
    elif label == "scale: offset(o)":
        # tau^2 = exp(alpha) is 7e-10 in R: the likelihood is flat in alpha there, so off macOS arm64 the last digits of
        # alpha depend on the linear algebra library.  The estimate is compared, and tau^2 must be 0 for all purposes.
        np.testing.assert_allclose(got[0], want[0], rtol=1e-6, atol=1e-9)
        assert np.exp(got[1]) < 1e-8
    else:
        np.testing.assert_allclose(got, want, rtol=1e-6, atol=1e-9)
