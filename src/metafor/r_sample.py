# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of the parts of R 4.6.0 that gosh() uses to draw random subsets:
#   sample(x, size, replace=TRUE, prob=)   (src/main/random.c: FixupProb, ProbSampleReplace,
#                                           walker_ProbSampleReplace; src/main/sort.c: revsort)
#   sample(n, size)                        (src/main/random.c: do_sample, the partial shuffle)
#   dbinom(x, n, p)                        (src/nmath/dbinom.c, bd0.c, stirlerr.c)
# R is GPL-2 | GPL-3; this file is GPL-2.0-or-later.  The uniform deviates come from r_rng (R's
# Mersenne-Twister), so the draws equal R's after the same set.seed().
"""R's weighted sampling, sampling without replacement, and dbinom(), draw for draw.

``sample_prob_replace`` orders the probabilities with R's heapsort (``revsort``), which is not stable:
the order of (nearly) equal probabilities decides which value a uniform deviate maps to.  ``dbinom``
therefore follows R's saddle-point algorithm operation by operation, so that probabilities that R
computes as equal, or as different in the last bit, come out the same here.

R's own ``dbinom`` values depend on the build in the last bit: compilers contract ``a * b + c`` into one
fused multiply-add on arm64 (Apple silicon, aarch64 Linux) and not on x86-64, where the baseline
instruction set has none.  ``FUSED`` selects the arithmetic and defaults to that of the machine, so the
random subsets of gosh() are those R draws on the same kind of machine (checked bit for bit against
R 4.6.0 on arm64 macOS and R 4.6.1 on x86-64 Linux: 4219 values each).  R itself draws different
subsets on the two for some numbers of studies.
"""

import math
import platform

import numpy as np

from . import r_rng
from ._fma import fma as _fma

FUSED = platform.machine().lower() in ("arm64", "aarch64")     # see the module docstring


def _mul_add(x, y, z):
    """x * y + z in two rounded operations (an R build without fused multiply-add)."""
    return x * y + z

_M_LN_2PI = 1.837877066409345483560659472811
_S = (0.083333333333333333333, 0.00277777777777777777778, 0.00079365079365079365079365,
      0.000595238095238095238095238, 0.0008417508417508417508417508, 0.0019175269175269175269175262,
      0.0064102564102564102564102561, 0.029550653594771241830065352, 0.17964437236883057316493850,
      1.3924322169059011164274315, 13.402864044168391994478957, 156.84828462600201730636509,
      2193.1033333333333333333333, 36108.771253724989357173269, 691472.26885131306710839498,
      15238221.539407416192283370, 382900751.39141414141414141)
_SFERR_HALVES = (
    0.0, 0.1534264097200273452913848, 0.0810614667953272582196702, 0.0548141210519176538961390,
    0.0413406959554092940938221, 0.03316287351993628748511048, 0.02767792568499833914878929,
    0.02374616365629749597132920, 0.02079067210376509311152277, 0.01848845053267318523077934,
    0.01664469118982119216319487, 0.01513497322191737887351255, 0.01387612882307074799874573,
    0.01281046524292022692424986, 0.01189670994589177009505572, 0.01110455975820691732662991,
    0.010411265261972096497478567, 0.009799416126158803298389475, 0.009255462182712732917728637,
    0.008768700134139385462952823, 0.008330563433362871256469318, 0.007934114564314020547248100,
    0.007573675487951840794972024, 0.007244554301320383179543912, 0.006942840107209529865664152,
    0.006665247032707682442354394, 0.006408994188004207068439631, 0.006171712263039457647532867,
    0.005951370112758847735624416, 0.005746216513010115682023589, 0.005554733551962801371038690)


def _series(n, nn, k):
    """(S0-(S1-(...(S[k-1] - S[k]/nn)/nn...)/nn)/nn)/n as R writes it (innermost term first)."""
    v = _S[k - 1] - _S[k] / nn
    for j in range(k - 2, -1, -1):
        v = _S[j] - v / nn
    return v / n


def _stirlerr(n):
    """R: stirlerr(n) for n > 0 with 2n an integer when n <= 15 (all that dbinom() of integers needs)."""
    if n <= 23.5:
        nn = n + n
        if n <= 15.0 and nn == int(nn):
            return _SFERR_HALVES[int(nn)]
        if n <= 5.25:
            if n >= 1.0:
                l_n = math.log(n)
                return math.lgamma(n) + n * (1 - l_n) + math.ldexp(l_n - _M_LN_2PI, -1)
            raise ValueError("stirlerr(n) for n < 1 is not needed here.")
        nn = n * n
        if n > 12.8:
            return _series(n, nn, 6)
        if n > 12.3:
            return _series(n, nn, 7)
        if n > 8.9:
            return _series(n, nn, 8)
        if n > 7.3:
            return _series(n, nn, 10)
        if n > 6.6:
            return _series(n, nn, 12)
        if n > 6.1:
            return _series(n, nn, 14)
        return _series(n, nn, 16)
    nn = n * n
    if n > 15.7e6:
        return _S[0] / n
    if n > 6180:
        return _series(n, nn, 1)
    if n > 205:
        return _series(n, nn, 2)
    if n > 86:
        return _series(n, nn, 3)
    if n > 27:
        return _series(n, nn, 4)
    return _series(n, nn, 5)


def _bd0(x, np_, fma=_fma):
    """R: bd0(x, np) = x log(x/np) + np - x, evaluated as R does."""
    if abs(x - np_) < 0.1 * (x + np_):
        d = x - np_
        v = d / (x + np_)
        s = math.ldexp(d, -1) * v
        if abs(math.ldexp(s, 1)) < 2.2250738585072014e-308:
            return math.ldexp(s, 1)
        ej = x * v
        v *= v
        for j in range(1, 1000):
            ej *= v
            s_ = s
            s += ej / ((j << 1) + 1)
            if s == s_:
                return math.ldexp(s, 1)
    lg = math.log(x / np_)
    if x > np_:
        return fma(x, lg - 1.0, np_)           # x*(lg - 1) + np, one fused operation in a build with fma
    return fma(x, lg, np_) - x                 # x*lg + np - x


def _pow1p(x, y, fma=_fma):
    """R: pow1p(x, y) = (1 + x)^y."""
    if 0 <= y and y == math.trunc(y) and y <= 4.0:
        iy = int(y)
        if iy == 0:
            return 1.0
        if iy == 1:
            return x + 1.0
        if iy == 2:
            return fma(x, x + 2.0, 1.0)
        if iy == 3:
            return fma(x, fma(x, x + 3.0, 3.0), 1.0)
        return fma(x, fma(x, fma(x, x + 4.0, 6.0), 4.0), 1.0)
    xp1 = x + 1.0
    x_ = xp1 - 1.0
    if x_ == x or abs(x) > 0.5:
        return math.pow(xp1, y)
    return math.exp(y * math.log1p(x))


def dbinom(x, n, p):
    """R: dbinom(x, n, p) for integer 0 <= x <= n (not on the log scale)."""
    x, n, p = float(x), float(n), float(p)
    fma = _fma if FUSED else _mul_add
    q = 1 - p
    if p == 0:
        return 1.0 if x == 0 else 0.0
    if q == 0:
        return 1.0 if x == n else 0.0
    if x == 0:
        if n == 0:
            return 1.0
        return math.pow(q, n) if p > q else _pow1p(-p, n, fma)
    if x == n:
        return _pow1p(-q, n, fma) if p > q else math.pow(p, n)
    if x < 0 or x > n:
        return 0.0
    lc = _stirlerr(n) - _stirlerr(x) - _stirlerr(n - x) - _bd0(x, n * p, fma) - _bd0(n - x, n * q, fma)
    lf = _M_LN_2PI + math.log(x) + math.log1p(-x / n)
    return math.exp(fma(-0.5, lf, lc))         # lc - 0.5*lf, one fused operation in a build with fma


def revsort(a, ib):
    """R: revsort(a, ib, n): sorts ``a`` into descending order by heapsort (in place), ``ib`` alongside."""
    n = len(a)
    if n <= 1:
        return
    a.insert(0, None)        # 1-based indexing, as in the C code
    ib.insert(0, None)
    l = (n >> 1) + 1
    ir = n
    while True:
        if l > 1:
            l -= 1
            ra = a[l]
            ii = ib[l]
        else:
            ra = a[ir]
            ii = ib[ir]
            a[ir] = a[1]
            ib[ir] = ib[1]
            ir -= 1
            if ir == 1:
                a[1] = ra
                ib[1] = ii
                break
        i = l
        j = l << 1
        while j <= ir:
            if j < ir and a[j] > a[j + 1]:
                j += 1
            if ra > a[j]:
                a[i] = a[j]
                ib[i] = ib[j]
                i = j
                j += i
            else:
                j = ir + 1
        a[i] = ra
        ib[i] = ii
    del a[0]
    del ib[0]


def sample_prob_replace(n, size, prob):
    """R: sample.int(n, size, replace=TRUE, prob=prob); returns 1-based values, as R does."""
    p = [float(v) for v in prob]
    if len(p) != n:
        raise ValueError("incorrect number of probabilities")
    total = 0.0
    npos = 0
    for v in p:
        if not math.isfinite(v):
            raise ValueError("NA in probability vector")
        if v < 0.0:
            raise ValueError("negative probability")
        if v > 0.0:
            npos += 1
            total += v
    if npos == 0:
        raise ValueError("too few positive probabilities")
    p = [v / total for v in p]
    out = np.empty(int(size), dtype=int)
    if sum(1 for v in p if n * v > 0.1) > 200:        # Walker's alias method
        q = [v * n for v in p]
        hl = [0] * n
        a = [0] * n
        h, low = 0, n
        for i in range(n):
            if q[i] < 1.0:
                hl[h] = i
                h += 1
            else:
                low -= 1
                hl[low] = i
        if h > 0 and low < n:
            for k in range(n - 1):
                i = hl[k]
                j = hl[low]
                a[i] = j
                q[j] += q[i] - 1.0
                if q[j] < 1.0:
                    low += 1
                if low >= n:
                    break
        for i in range(n):
            q[i] += i
        for i in range(int(size)):
            k = int(r_rng.unif_index(n))
            ru = k + r_rng.unif_rand()
            out[i] = k + 1 if ru < q[k] else a[k] + 1
        return out
    perm = list(range(1, n + 1))
    revsort(p, perm)
    for i in range(1, n):
        p[i] += p[i - 1]
    nm1 = n - 1
    for i in range(int(size)):
        ru = r_rng.unif_rand()
        j = 0
        while j < nm1:
            if ru <= p[j]:
                break
            j += 1
        out[i] = perm[j]
    return out


def sample_noreplace(n, size):
    """R: sample.int(n, size) (without replacement, n <= 1e7); returns 0-based indices."""
    n = int(n)
    size = int(size)
    if size > n:
        raise ValueError("cannot take a sample larger than the population when 'replace = FALSE'")
    x = list(range(n))
    out = np.empty(size, dtype=int)
    m = n
    for i in range(size):
        j = int(r_rng.unif_index(m))
        out[i] = x[j]
        m -= 1
        x[j] = x[m]
    return out
