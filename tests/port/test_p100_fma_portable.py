# SPDX-License-Identifier: GPL-2.0-or-later
"""The fused multiply-add on Python < 3.13 (parity-100, 20 Dec 2026).

pyproject declares Python >= 3.10, but ``math.fma`` exists only from 3.13.  ``_fma.fma`` is ``math.fma`` where it
exists and otherwise ``_fma._fma_exact`` (exact rational product and sum, rounded once).  ``_glmm.py`` called
``math.fma`` directly, so its reference-BLAS paths failed on 3.10 to 3.12 (25 failures in
test_w5r9n_glmm_links on Linux, Python 3.12.3).  These tests check:

1. the fallback gives the same bits, and the same exceptions, as ``math.fma`` on many random and edge inputs
   (needs Python >= 3.13; skipped before);
2. Python >= 3.13 keeps using ``math.fma`` itself;
3. no module calls ``math.fma`` directly any more;
4. the three ``_glmm`` routines give the same bits with the fallback as with ``math.fma``.
"""

import math
import pathlib
import random
import re
import struct

import numpy as np
import pytest

from metafor import _fma, _glmm

HAVE_MATH_FMA = hasattr(math, "fma")
SRC = pathlib.Path(_fma.__file__).resolve().parent


def _bits(x):
    return struct.unpack("<q", struct.pack("<d", x))[0]


def _from_bits(rng):
    return struct.unpack("<d", struct.pack("<Q", rng.getrandbits(64)))[0]


def _same(a, b):
    return (math.isnan(a) and math.isnan(b)) or _bits(a) == _bits(b)


def _cases(seed=20261220, n=120000):
    rng = random.Random(seed)
    tiny, dmin, big = 5e-324, 2.2250738585072014e-308, 1.7976931348623157e308
    specials = [0.0, -0.0, 1.0, -1.0, 0.5, -2.0, math.inf, -math.inf, math.nan, tiny, -tiny, dmin, -dmin,
                dmin * (1 - 2.0 ** -52), big, -big, 2.0 ** 1023, 2.0 ** -1022, 1 + 2.0 ** -52, 1 - 2.0 ** -53]
    for it in range(n):
        k = it % 8
        if k == 0:                       # special values in every position
            yield tuple(rng.choice(specials) for _ in range(3))
        elif k == 1:                     # any bit pattern: all exponents, subnormals, NaN payloads, infinities
            yield _from_bits(rng), _from_bits(rng), _from_bits(rng)
        elif k == 2:                     # c cancels the rounded product: the result is the product's rounding error
            a, b = rng.uniform(-4, 4), rng.uniform(-4, 4)
            yield a, b, -(a * b)
        elif k == 3:                     # near-cancellation at wide exponents
            a = math.ldexp(rng.uniform(0.5, 1), rng.randint(-520, 520)) * rng.choice((1, -1))
            b = math.ldexp(rng.uniform(0.5, 1), rng.randint(-520, 520)) * rng.choice((1, -1))
            c = -(a * b) * (1 + rng.choice((-1, 1)) * 2.0 ** -rng.randint(1, 60))
            yield a, b, c
        elif k == 4:                     # results in or near the subnormal range, both signs, including underflow to 0
            a = math.ldexp(rng.uniform(0.5, 1), rng.randint(-600, -450)) * rng.choice((1, -1))
            b = math.ldexp(rng.uniform(0.5, 1), rng.randint(-640, -480)) * rng.choice((1, -1))
            c = rng.choice((0.0, -0.0, tiny, -tiny, math.ldexp(rng.uniform(-1, 1), rng.randint(-1074, -1000))))
            yield a, b, c
        elif k == 5:                     # results near the overflow threshold
            a = math.ldexp(rng.uniform(0.5, 1), rng.randint(500, 530)) * rng.choice((1, -1))
            b = math.ldexp(rng.uniform(0.5, 1), rng.randint(480, 500)) * rng.choice((1, -1))
            c = rng.choice((0.0, big, -big, math.ldexp(rng.uniform(-1, 1), 1023)))
            yield a, b, c
        elif k == 6:                     # ties: products whose exact value sits half-way between two doubles
            a = float(rng.getrandbits(27) | 1)
            b = float(rng.getrandbits(27) | 1)
            c = math.ldexp(float(rng.getrandbits(53) | 1), rng.randint(-10, 10)) * rng.choice((1, -1))
            yield a, b, c
        else:                            # ordinary magnitudes
            yield (math.ldexp(rng.uniform(-1, 1), rng.randint(-60, 60)) for _ in range(3))


@pytest.mark.skipif(not HAVE_MATH_FMA, reason="math.fma needs Python 3.13")
def test_fallback_matches_math_fma_bit_for_bit():
    n = n_exc = 0
    for case in _cases():
        a, b, c = tuple(case)
        try:
            want = math.fma(a, b, c)
        except (ValueError, OverflowError) as e:
            with pytest.raises(type(e)):
                _fma._fma_exact(a, b, c)
            n_exc += 1
            continue
        got = _fma._fma_exact(a, b, c)
        assert _same(got, want), (a.hex(), b.hex(), c.hex(), got, want)
        n += 1
    assert n > 100000 and n_exc > 100


@pytest.mark.skipif(not HAVE_MATH_FMA, reason="math.fma needs Python 3.13")
def test_fallback_signed_zero_and_underflow_edges():
    tiny = 5e-324
    for a, b, c in [(tiny, 0.5, 0.0), (-tiny, 0.5, 0.0), (tiny, -0.5, -0.0), (tiny, 0.25, -0.0),
                    (2.0 ** -540, 2.0 ** -540, -0.0), (-(2.0 ** -540), 2.0 ** -540, 0.0),
                    (tiny, 0.5000000000000001, 0.0), (-tiny, 1.5, tiny), (1.0, 1.0, -1.0), (-1.0, 1.0, 1.0),
                    (0.0, -1.0, -0.0), (-0.0, -1.0, -0.0), (0.0, 0.0, -0.0)]:
        assert _same(_fma._fma_exact(a, b, c), math.fma(a, b, c)), (a, b, c)


def test_python_313_uses_math_fma():
    if HAVE_MATH_FMA:
        assert _fma.fma is math.fma
    else:
        assert _fma.fma is _fma._fma_exact


def test_no_direct_math_fma_calls():
    """Every caller goes through _fma: no call of math.fma and no binding of it outside _fma.py."""
    bad = []
    for p in sorted(SRC.rglob("*.py")):
        if p.name == "_fma.py":
            continue
        for i, line in enumerate(p.read_text().splitlines(), 1):
            code = line.split("#", 1)[0]
            if re.search(r"math\.fma\s*\(|=\s*math\.fma\s*$", code):
                bad.append("%s:%d: %s" % (p.name, i, line.strip()))
    assert not bad, bad


def _glmm_outputs():
    rng = np.random.default_rng(20261220)
    out = []
    for n, p in [(7, 2), (25, 4), (60, 6)]:
        X = rng.standard_normal((n, p)) * np.exp(rng.uniform(-3, 3, p))
        X[:, 0] = 1.0
        y = rng.standard_normal(n)
        out.append(_glmm._ref_dnrm2(X[:, 1].tolist()))
        out.append(_glmm._ref_dnrm2((X[:, 1] * 2.0 ** 500).tolist()))     # Blue's big accumulator
        out.append(_glmm._ref_dnrm2((X[:, 1] * 2.0 ** -520).tolist()))    # Blue's small accumulator
        out.extend(np.asarray(_glmm._ref_dgemv(X, y[:p])).tolist())
        res = _glmm._gl_dqrls(X, y)
        for part in res if isinstance(res, tuple) else (res,):
            arr = np.atleast_1d(np.asarray(part, dtype=float)).ravel().tolist()
            out.extend(arr)
    return out


def test_glmm_reference_blas_same_bits_with_fallback(monkeypatch):
    a = _glmm_outputs()
    monkeypatch.setattr(_fma, "fma", _fma._fma_exact)
    b = _glmm_outputs()
    assert len(a) == len(b) and len(a) > 50
    assert all(_same(x, y) for x, y in zip(a, b))
