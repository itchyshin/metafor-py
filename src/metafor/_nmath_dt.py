# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of R 4.6.0 src/nmath: dt.c (dt) and bd0.c (bd0).  Mathlib: Copyright (C) 1998 Ross Ihaka,
# 2000--2025 The R Core Team, 2000 Catherine Loader; GPL version 2 or later.  This file is GPL-2.0-or-later.
"""R's ``dt()`` (the density of Student's t), operation for operation.

Why: ``forest.rma()`` and ``addpoly.default()`` shade the predictive distribution with ``colorRamp`` colours of
``1 - (ys - min(ys)) / (max(ys) - min(ys))``, and ``rgb(..., maxColorValue = 255)`` truncates.  At the two ends of
the shaded range the densities are equal up to rounding, so the intensity is exactly 1 at the smaller one and
1 - 2^-53 at the other, and the two colours differ by one 8-bit step.  Which end is the smaller one is decided by
the last bits of ``dt()``.  SciPy's ``t.pdf`` differs from R's ``dt`` by several units in the last place (and
differs between SciPy versions), so the stand-in used before could colour the two ends the other way round.

What follows R's C text:
* dt.c as it stands in R 4.6.0 (Loader's saddle-point form: ``bd0``, ``stirlerr``, the three ranges of x^2/n).
* bd0.c: ``bd0`` (not ``ebd0``, which dt.c does not call), with the underflow branch.
* Fused multiply-add as in ``_nmath_gamma``: the arm64 macOS build of R contracts ``a*b + c`` inside one C
  expression.  In dt.c that is ``(n + x*x)/2.``; in bd0.c ``x*(lg - 1.) + np`` and ``x*lg + np - x``.  Elsewhere
  (x86-64) R does not fuse, and neither does this file (``rfma``).
* ``stirlerr`` (with libm's ``lgamma`` for 1 <= n <= 5.25) and ``dnorm`` are the translations in ``_nmath_gamma``;
  ``exp``, ``log``, ``log1p`` and ``sqrt`` from ``math`` are libm's.

Checked bit for bit against live R on macOS arm64 (tests/port/test_nmath_dt.py; a 358512-point grid in the
planning records).
"""

import math

import numpy as np

from ._fma import rfma
from ._nmath_gamma import (DBL_EPSILON, DBL_MIN, M_1_SQRT_2PI, M_LN_SQRT_2PI, ML_NAN, ML_NEGINF, _div, _exp, _log,
                           _log1p, dnorm, stirlerr)


def bd0(x, np_):
    """R: bd0(x, np) = x log(x/np) + np - x (bd0.c)."""
    if not math.isfinite(x) or not math.isfinite(np_) or np_ == 0.0:
        return ML_NAN
    if abs(x - np_) < 0.1 * (x + np_):
        d = x - np_
        v = _div(d, x + np_)
        if d != 0.0 and v == 0.0:           # v has underflown to 0 (as x + np = inf)
            x_ = math.ldexp(x, -2)
            n_ = math.ldexp(np_, -2)
            v = _div(x_ - n_, x_ + n_)
        s = math.ldexp(d, -1) * v
        if abs(math.ldexp(s, 1)) < DBL_MIN:
            return math.ldexp(s, 1)
        ej = x * v
        v *= v
        for j in range(1, 1000):
            ej *= v
            s_ = s
            s += ej / ((j << 1) + 1)
            if s == s_:
                return math.ldexp(s, 1)
        # R warns here ("T.series failed to converge") and falls through
    q = _div(x, np_)
    lg = _log(q) if math.isfinite(q) else _log(x) - _log(np_)
    if x > np_:
        return rfma(x, lg - 1., np_)        # x*(lg_x_n - 1.) + np
    return rfma(x, lg, np_) - x             # x*lg_x_n + np - x


def dt(x, n, give_log=False):
    """R: dt(x, n, give_log) (dt.c): the density of Student's t with n degrees of freedom at x."""
    if x != x or n != n:
        return x + n
    if n <= 0:
        return ML_NAN
    if not math.isfinite(x):
        return ML_NEGINF if give_log else 0.
    if not math.isfinite(n):
        return dnorm(x, 0., 1., give_log)

    t = -bd0(n / 2., (n + 1) / 2.) + stirlerr((n + 1) / 2.) - stirlerr(n / 2.)
    x2n = x * x / n
    ax = 0.
    lrg_x2n = x2n > 1. / DBL_EPSILON
    if lrg_x2n:
        ax = abs(x)
        l_x2n = _log(ax) - _log(n) / 2.
        u = n * l_x2n
    elif x2n > 0.2:
        l_x2n = _log(1 + x2n) / 2.
        u = n * l_x2n
    else:
        l_x2n = _log1p(x2n) / 2.
        u = -bd0(n / 2., rfma(x, x, n) / 2.) + x * x / 2.     # -bd0(n/2.,(n+x*x)/2.) + x*x/2.

    if give_log:
        return t - u - (M_LN_SQRT_2PI + l_x2n)
    i_sqrt = math.sqrt(n) / ax if lrg_x2n else _exp(-l_x2n)
    return _exp(t - u) * M_1_SQRT_2PI * i_sqrt


def dt_vec(x, n, give_log=False):
    """``dt`` over an array of x with one n: a float array of the shape of x."""
    xa = np.asarray(x, dtype=float)
    n = float(n)
    out = np.empty(xa.shape)
    flat = out.reshape(-1)
    for i, v in enumerate(xa.reshape(-1)):
        flat[i] = dt(float(v), n, give_log)
    return out


def dnorm_vec(x, mu=0.0, sigma=1.0):
    """R: dnorm(x, mean = mu, sd = sigma) over an array of x (dnorm.c, the translation in ``_nmath_gamma``)."""
    xa = np.asarray(x, dtype=float)
    mu, sigma = float(mu), float(sigma)
    out = np.empty(xa.shape)
    flat = out.reshape(-1)
    for i, v in enumerate(xa.reshape(-1)):
        flat[i] = dnorm(float(v), mu, sigma, False)
    return out
