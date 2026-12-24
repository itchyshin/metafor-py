# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of the parts of R's random number generator used by metafor's permutest(): the default
# "Mersenne-Twister" generator with R's set.seed() scrambling (src/main/RNG.c), unif_rand(), and the
# default "Rejection" sampling of R >= 3.6.0 (R_unif_index() and do_sample() in src/main/random.c, unique.c).
# R is GPL-2 | GPL-3; this file is GPL-2.0-or-later.  The Mersenne-Twister code in R is by M. Matsumoto
# and T. Nishimura, as adapted by R-core.  R's src/main/RNG.c (R 4.6.0) gives for that code only a copyright line
# (Copyright (C) 1997, 1999 Makoto Matsumoto and Takuji Nishimura) and a request to send an email to the authors and to
# cite their paper; it states no further licence text.
"""R's RNG for permutest() (reproduces set.seed(s); sample(...) and runif() streams exactly).

The state is global, like R's .Random.seed: ``set_seed(s)`` seeds it; ``runif(n)``, ``sample_replace(x, n)``
and ``sample_perm(n)`` draw from it.  If nothing was seeded yet, the first use seeds from the clock (R does
the same with time and process id), so such streams are not reproducible, as in R.
"""

import time

import numpy as np

_N, _M = 624, 397
_MATRIX_A, _UPPER, _LOWER = 0x9908B0DF, 0x80000000, 0x7FFFFFFF
_I2_32M1 = 2.328306437080797e-10


class _State:
    mt = None
    mti = _N + 1


_S = _State()


def set_seed(seed):
    """R: set.seed(seed) with kind = "Mersenne-Twister" (RNG_Init: 50 LCG scrambles, then 625 words)."""
    s = int(seed) & 0xFFFFFFFF
    for _ in range(50):
        s = (69069 * s + 1) & 0xFFFFFFFF
    words = []
    for _ in range(_N + 1):
        s = (69069 * s + 1) & 0xFFFFFFFF
        words.append(s)
    # FixupSeeds(): dummy[0] = mti = N (initial), i_seed[1..624] = mt
    _S.mt = words[1:]
    _S.mti = _N


def _sgenrand(seed):
    mt = [0] * _N
    for i in range(_N):
        mt[i] = seed & 0xFFFF0000
        seed = (69069 * seed + 1) & 0xFFFFFFFF
        mt[i] |= (seed & 0xFFFF0000) >> 16
        seed = (69069 * seed + 1) & 0xFFFFFFFF
    _S.mt = mt
    _S.mti = _N


def _genrand():
    if _S.mt is None:
        set_seed(int(time.time() * 1e6) & 0xFFFFFFFF)
    mt = _S.mt
    if _S.mti >= _N:
        if _S.mti == _N + 1:
            _sgenrand(4357)
            mt = _S.mt
        for kk in range(_N - _M):
            y = (mt[kk] & _UPPER) | (mt[kk + 1] & _LOWER)
            mt[kk] = mt[kk + _M] ^ (y >> 1) ^ (_MATRIX_A if y & 1 else 0)
        for kk in range(_N - _M, _N - 1):
            y = (mt[kk] & _UPPER) | (mt[kk + 1] & _LOWER)
            mt[kk] = mt[kk + (_M - _N)] ^ (y >> 1) ^ (_MATRIX_A if y & 1 else 0)
        y = (mt[_N - 1] & _UPPER) | (mt[0] & _LOWER)
        mt[_N - 1] = mt[_M - 1] ^ (y >> 1) ^ (_MATRIX_A if y & 1 else 0)
        _S.mti = 0
    y = mt[_S.mti]
    _S.mti += 1
    y ^= y >> 11
    y ^= (y << 7) & 0x9D2C5680
    y ^= (y << 15) & 0xEFC60000
    y ^= y >> 18
    return y * 2.3283064365386963e-10          # reals: [0,1)-interval


def unif_rand():
    """R: unif_rand() for Mersenne-Twister (fixup() keeps the value in (0, 1))."""
    v = _genrand()
    if v <= 0.0:
        return 0.5 * _I2_32M1
    if 1.0 - v <= 0.0:
        return 1.0 - 0.5 * _I2_32M1
    return v


def runif(n=1):
    return np.array([unif_rand() for _ in range(n)])


def _rbits(bits):
    v = 0
    n = 0
    while n <= bits:
        v1 = int(unif_rand() * 65536)       # floor(), value >= 0
        v = 65536 * v + v1
        n += 16
    return float(v & ((1 << bits) - 1))


def unif_index(dn):
    """R: R_unif_index(dn) with sample.kind = "Rejection"."""
    if dn <= 0:
        return 0.0
    bits = int(np.ceil(np.log2(dn)))
    while True:
        dv = _rbits(bits)
        if dn > dv:
            return dv


def sample_replace(x, size):
    """R: sample(x, size, replace=TRUE) for a vector x of length >= 2."""
    n = len(x)
    return np.array([x[int(unif_index(n))] for _ in range(size)])


def sample_perm(n):
    """R: sample(n) (a random permutation of 1..n, returned 0-based)."""
    x = list(range(n))
    out = []
    m = n
    for _ in range(n):
        j = int(unif_index(m))
        out.append(x[j])
        m -= 1
        x[j] = x[m]
    return np.array(out, dtype=int)


def seed_draw():
    """R: as.integer(runif(1) * 2e9), as used by permutest() before set.seed()."""
    return int(unif_rand() * 2e9)
