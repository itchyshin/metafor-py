# SPDX-License-Identifier: GPL-2.0-or-later
#
# Translation of .rtet() from metafor 5.3-4 (misc.func.hidden.escalc.r, commit 0031b3e;
# Copyright (C) Wolfgang Viechtbauer) together with translations of the R-core
# routines it relies on (stats::optimize = Brent fmin, stats::optim
# Nelder-Mead = nmmin, optimhess, pnorm and qnorm) and of mvtnorm's bivariate
# normal probability (Genz's BVU, reached through pmvnorm).  The reference R is
# compiled with fused multiply-add contraction, so the arithmetic is reproduced
# operation by operation (math.fma, or an exact fallback on
# Python < 3.13) to follow R's iteration path to the last bit:
# the Nelder-Mead path and the finite-difference Hessian amplify 1-ulp
# differences to ~1e-10 in the variance.
"""Tetrachoric correlation and its sampling variance (measure 'RTET')."""

import math
import warnings
from ._warn import MetaforWarning

import numpy as np
from ._fma import fma as _fma
from ._rtet_pnorm import pnorm, qnorm

_DBL_MAX = 1.7976931348623157e308
_BIG = 1.0e35
_BT = True
_BP = lambda a, q, b, r: _fma(a, q, -(b * r))  # noqa: E731


# Gauss-Legendre tables as tabulated in Genz's BVU (negative nodes, 6/12/20-point rules)
_GL = {
    1: ([-0.9324695142031522, -0.6612093864662647, -0.2386191860831970],
        [0.1713244923791705, 0.3607615730481384, 0.4679139345726904]),
    2: ([-0.9815606342467191, -0.9041172563704750, -0.7699026741943050,
         -0.5873179542866171, -0.3678314989981802, -0.1252334085114692],
        [0.04717533638651177, 0.1069393259953183, 0.1600783285433464,
         0.2031674267230659, 0.2334925365383547, 0.2491470458134029]),
    3: ([-0.9931285991850949, -0.9639719272779138, -0.9122344282513259,
         -0.8391169718222188, -0.7463319064601508, -0.6360536807265150,
         -0.5108670019508271, -0.3737060887154196, -0.2277858511416451,
         -0.07652652113349733],
        [0.01761400713915212, 0.04060142980038694, 0.06267204833410906,
         0.08327674157670475, 0.1019301198172404, 0.1181945319615184,
         0.1316886384491766, 0.1420961093183821, 0.1491729864726037,
         0.1527533871307259]),
}


def _bvu(sh, sk, r):
    """P(X > sh, Y > sk), standard bivariate normal with correlation r (mvtnorm's MVBVU, mvt.f).

    Follows the compiled routine of the reference build (mvtnorm 1.4-1, gfortran on arm64 macOS) operation by
    operation, as read from its machine code: the fused multiply-adds gfortran emits are math.fma calls, and every
    square is a product ``t * t`` (Fortran ``**2``), never ``pow`` -- Python's ``t ** 2`` calls the C library's
    pow(), which on macOS differs from ``t * t`` in the last bit for about 1 argument in 800.  The routine does
    not clamp its result to [0, 1].
    """
    fma = _fma
    exp = math.exp
    phi = pnorm
    twopi = 6.283185307179586
    ar = abs(r)
    # the Fortran literals 0.3 and 0.925 are single precision
    ng = 1 if ar < 0.30000001192092896 else (2 if ar < 0.75 else 3)
    xs_, ws_ = _GL[ng]
    h, k = sh, sk
    hk = h * k
    bvn = 0.0
    if ar < 0.9250000119209290:
        hs = fma(h, h, k * k) / 2
        asr = math.asin(r)
        for x, w in zip(xs_, ws_):
            sn = math.sin(asr * (x + 1) / 2)
            bvn = fma(w, exp(fma(sn, hk, -hs) / fma(-sn, sn, 1.0)), bvn)
            sn = math.sin(asr * (-x + 1) / 2)
            bvn = fma(w, exp(fma(sn, hk, -hs) / fma(-sn, sn, 1.0)), bvn)
        return fma(phi(-h), phi(-k), bvn * asr / (2 * twopi))
    if r < 0:
        k, hk = -k, -hk
    if ar < 1:
        as_ = (1 - r) * (1 + r)
        a = math.sqrt(as_)
        bs = (h - k) * (h - k)
        c = (4 - hk) / 8
        d = (12 - hk) / 16
        bvn = a * exp(-(bs / as_ + hk) / 2) * (1 - c * (bs - as_) * (1 - d * bs / 5) / 3 + c * d * as_ * as_ / 5)
        if hk > -160:
            b = math.sqrt(bs)
            bvn = fma(-(exp(-hk / 2) * math.sqrt(twopi) * phi(-b / a) * b), 1 - c * bs * (1 - d * bs / 5) / 3, bvn)
        a = a / 2
        for x, w in zip(xs_, ws_):
            t = a * (x + 1)
            xs = t * t
            rs = math.sqrt(1 - xs)
            z = fma(-exp(-(bs / xs + hk) / 2), fma(c * xs, fma(d, xs, 1.0), 1.0),
                    exp(-bs / (2 * xs) - hk / (1 + rs)) / rs)
            bvn = fma(a * w, z, bvn)
            t = -x + 1
            xs = as_ * (t * t) / 4
            rs = math.sqrt(1 - xs)
            q = 1 + rs
            z = exp(-hk * xs / (2 * (q * q))) / rs - fma(c * xs, fma(d, xs, 1.0), 1.0)
            bvn = fma(a * w * exp(-(bs / xs + hk) / 2), z, bvn)
        bvn = -bvn / twopi
    if r > 0:
        return bvn + phi(-max(h, k))
    bvn = -bvn
    if k > h:
        if h < 0:
            return bvn + phi(k) - phi(h)
        return bvn + phi(-h) - phi(-k)
    return bvn


def _mvlims(a, b, infin):
    """mvtnorm's MVLIMS for infin 0 (upper limit b) or 1 (lower limit a)."""
    lo, up = 0.0, 1.0
    if infin != 0:
        lo = pnorm(a)
    if infin != 1:
        up = pnorm(b)
    return lo, max(up, lo)


def _pmv2(lo1, up1, lo2, up2, rho):
    """mvtnorm::pmvnorm(lower = c(lo1, lo2), upper = c(up1, up2), corr) for two variables with exactly one
    infinite limit each (GenzBretz; deterministic for two dimensions).

    MVTDST -> MVSORT (the variable with the smaller probability first, Cholesky factor of the correlation
    matrix) -> MVSPCL (two-dimensional case: limits and correlation rescaled) -> MVBVN -> MVBVU.
    """
    inf = [1 if math.isinf(up1) else 0, 1 if math.isinf(up2) else 0]
    A = [lo1 if inf[0] != 0 else 0.0, lo2 if inf[1] != 0 else 0.0]
    B = [up1 if inf[0] != 1 else 0.0, up2 if inf[1] != 1 else 0.0]
    d1, e1 = _mvlims(A[0], B[0], inf[0])
    d2, e2 = _mvlims(A[1], B[1], inf[1])
    if e1 - d1 >= e2 - d2:   # MVSORT: DEMIN = 1 >= E1 - D1 selects 1; 2 replaces it when E1 - D1 >= E2 - D2
        A.reverse()
        B.reverse()
        inf.reverse()
    cv = math.sqrt(_fma(-rho, rho, 1.0))
    A[1] /= cv
    B[1] /= cv
    c = rho / cv
    r = math.sqrt(_fma(c, c, 1.0))
    if inf[1] != 0:
        A[1] /= r
    if inf[1] != 1:
        B[1] /= r
    c /= r
    i1, i2 = inf
    if i1 == 1 and i2 == 0:
        return _bvu(A[0], -B[1], -c)
    if i1 == 0 and i2 == 1:
        return _bvu(-B[0], A[1], -c)
    if i1 == 1 and i2 == 1:
        return _bvu(A[0], A[1], c)
    return _bvu(-B[0], -B[1], c)


def _cell_probs(rho, cut_row, cut_col):
    inf = math.inf
    if math.isnan(rho) or math.isnan(cut_row) or math.isnan(cut_col):
        # mvtnorm::pmvnorm() stops with "'upper' not specified or contains NA"
        # (e.g. qnorm() of a negative proportion); R's try() then gives NA, NA
        raise ValueError("'upper' not specified or contains NA")
    p_ai = _pmv2(-inf, cut_col, -inf, cut_row, rho)
    p_bi = _pmv2(cut_col, inf, -inf, cut_row, rho)
    p_ci = _pmv2(-inf, cut_col, cut_row, inf, rho)
    p_di = _pmv2(cut_col, inf, cut_row, inf, rho)
    return p_ai, p_bi, p_ci, p_di


def _brent_fmin(f, ax, bx, tol):
    """R's optimize() core (Brent_fmin in optimize.c). f must return finite values."""
    c = (3.0 - math.sqrt(5.0)) * 0.5
    eps = math.sqrt(2.220446049250313e-16)
    a, b = ax, bx
    v = a + c * (b - a)
    w = x = v
    d = e = 0.0
    fx = f(x)
    fv = fw = fx
    tol3 = tol / 3.0
    while True:
        xm = (a + b) * 0.5
        tol1 = (_fma(eps, abs(x), tol3) if _BT else eps * abs(x) + tol3)
        t2 = tol1 * 2.0
        if abs(x - xm) <= t2 - (b - a) * 0.5:
            break
        p = q = r = 0.0
        if abs(e) > tol1:
            r = (x - w) * (fx - fv)
            q = (x - v) * (fx - fw)
            p = _BP(x - v, q, x - w, r)
            q = (q - r) * 2.0
            if q > 0.0:
                p = -p
            else:
                q = -q
            r = e
            e = d
        if abs(p) >= abs(q * 0.5 * r) or p <= q * (a - x) or p >= q * (b - x):
            e = (b - x) if x < xm else (a - x)
            d = c * e
        else:
            d = p / q
            u = x + d
            if u - a < t2 or b - u < t2:
                d = tol1
                if x >= xm:
                    d = -d
        if abs(d) >= tol1:
            u = x + d
        elif d > 0.0:
            u = x + tol1
        else:
            u = x - tol1
        fu = f(u)
        if fu <= fx:
            if u < x:
                b = x
            else:
                a = x
            v, w, x = w, x, u
            fv, fw, fx = fw, fx, fu
        else:
            if u < x:
                a = u
            else:
                b = u
            if fu <= fw or w == x:
                v, fv = w, fw
                w, fw = u, fu
            elif fu <= fv or v == x or v == w:
                v, fv = u, fu
    return x


def _nmmin(fn, bvec, abstol=-math.inf, intol=1.490116119384766e-08,
           alpha=1.0, bet=0.5, gamm=2.0, maxit=500):
    """R's optim(method='Nelder-Mead') core (nmmin in optim.c)."""
    n = len(bvec)
    bvec = list(map(float, bvec))
    P = np.zeros((n + 1, n + 2))
    f = fn(bvec)
    if not math.isfinite(f):
        raise RuntimeError("function cannot be evaluated at initial parameters")
    funcount = 1
    convtol = intol * (abs(f) + intol)
    n1 = n + 1
    C = n + 2
    P[n1 - 1, 0] = f
    for i in range(n):
        P[i, 0] = bvec[i]
    L = 1
    size = 0.0
    step = 0.0
    for i in range(n):
        if 0.1 * abs(bvec[i]) > step:
            step = 0.1 * abs(bvec[i])
    if step == 0.0:
        step = 0.1
    for j in range(2, n1 + 1):
        for i in range(n):
            P[i, j - 1] = bvec[i]
        trystep = step
        while P[j - 2, j - 1] == bvec[j - 2]:
            P[j - 2, j - 1] = bvec[j - 2] + trystep
            trystep *= 10
        size += trystep
    oldsize = size
    calcvert = True
    while True:
        if calcvert:
            for j in range(n1):
                if j + 1 != L:
                    bvec = [P[i, j] for i in range(n)]
                    f = fn(bvec)
                    if not math.isfinite(f):
                        f = _BIG
                    funcount += 1
                    P[n1 - 1, j] = f
            calcvert = False
        VL = P[n1 - 1, L - 1]
        VH = VL
        H = L
        for j in range(1, n1 + 1):
            if j != L:
                f = P[n1 - 1, j - 1]
                if f < VL:
                    L, VL = j, f
                if f > VH:
                    H, VH = j, f
        if VH <= VL + convtol or VL <= abstol:
            break
        for i in range(n):
            temp = -P[i, H - 1]
            for j in range(n1):
                temp += P[i, j]
            P[i, C - 1] = temp / n
        bvec = [(1.0 + alpha) * P[i, C - 1] - alpha * P[i, H - 1] for i in range(n)]
        f = fn(bvec)
        if not math.isfinite(f):
            f = _BIG
        funcount += 1
        VR = f
        if VR < VL:
            P[n1 - 1, C - 1] = f
            for i in range(n):
                f = gamm * bvec[i] + (1 - gamm) * P[i, C - 1]
                P[i, C - 1] = bvec[i]
                bvec[i] = f
            f = fn(bvec)
            if not math.isfinite(f):
                f = _BIG
            funcount += 1
            if f < VR:
                for i in range(n):
                    P[i, H - 1] = bvec[i]
                P[n1 - 1, H - 1] = f
            else:
                for i in range(n):
                    P[i, H - 1] = P[i, C - 1]
                P[n1 - 1, H - 1] = VR
        else:
            if VR < VH:
                for i in range(n):
                    P[i, H - 1] = bvec[i]
                P[n1 - 1, H - 1] = VR
            bvec = [(1 - bet) * P[i, H - 1] + bet * P[i, C - 1] for i in range(n)]
            f = fn(bvec)
            if not math.isfinite(f):
                f = _BIG
            funcount += 1
            if f < P[n1 - 1, H - 1]:
                for i in range(n):
                    P[i, H - 1] = bvec[i]
                P[n1 - 1, H - 1] = f
            elif VR >= VH:
                calcvert = True
                size = 0.0
                for j in range(n1):
                    if j + 1 != L:
                        for i in range(n):
                            P[i, j] = bet * (P[i, j] - P[i, L - 1]) + P[i, L - 1]
                            size += abs(P[i, j] - P[i, L - 1])
                if size < oldsize:
                    oldsize = size
                else:
                    break
        if not funcount <= maxit:
            break
    return [P[i, L - 1] for i in range(n)]


def _optimhess(fn, par, ndeps=1e-3):
    """R's optimhess() with numerical gradients (symmetrised)."""
    n = len(par)

    def grad(p):
        df = np.zeros(n)
        for i in range(n):
            x = list(p)
            x[i] = p[i] + ndeps
            v1 = fn(x)
            x[i] = p[i] - ndeps
            v2 = fn(x)
            df[i] = (v1 - v2) / (2 * ndeps)
            if not math.isfinite(df[i]):
                raise RuntimeError("non-finite finite-difference value [%d]" % (i + 1))
        return df

    dpar = list(map(float, par))
    H = np.zeros((n, n))
    for i in range(n):
        dpar[i] = dpar[i] + ndeps
        df1 = grad(dpar)
        dpar[i] = dpar[i] - 2 * ndeps
        df2 = grad(dpar)
        for j in range(n):
            H[i, j] = (df1[j] - df2[j]) / (2 * ndeps)
        dpar[i] = dpar[i] + ndeps
    return 0.5 * (H + H.T)


def rtet(ai, bi, ci, di, maxcor=0.9999):
    """Return (yi, vi) for one 2x2 table (R: .rtet).  vi is None for R's NA_real_ (yi kept)."""
    ni = ai + bi + ci + di

    def fn(par, fixcut=False):
        rho, cut_row, cut_col = par[0], par[1], par[2]
        if abs(rho) > maxcor:
            rho = math.copysign(maxcor, rho)
        if fixcut:
            cut_row = qnorm((ai + bi) / ni)
            cut_col = qnorm((ai + ci) / ni)
        p = _cell_probs(rho, cut_row, cut_col)
        if any(x <= 0 for x in p):
            return math.inf
        with np.errstate(all="ignore"):
            ll = (ai * math.log(p[0]) + bi * math.log(p[1])
                  + ci * math.log(p[2]) + di * math.log(p[3]))
        return -ll

    if (ai + bi) == 0 or (ci + di) == 0 or (ai + ci) == 0 or (bi + di) == 0:
        return 0.0, math.inf
    if bi == 0 and ci == 0:
        return 1.0, 0.0
    if ai == 0 and di == 0:
        return -1.0, 0.0

    def fn_fixcut(rho):
        v = fn([rho, 0.0, 0.0], fixcut=True)
        return v if math.isfinite(v) else _DBL_MAX  # optimize() replaces non-finite

    try:
        rho0 = _brent_fmin(fn_fixcut, -1.0, 1.0, 2.220446049250313e-16 ** 0.25)
        par = _nmmin(lambda p: fn(p, False),
                     [rho0, qnorm((ai + bi) / ni), qnorm((ai + ci) / ni)])
        H = _optimhess(lambda p: fn(p, False), par)
    except (RuntimeError, ValueError, ArithmeticError):
        warnings.warn("Could not estimate tetrachoric correlation coefficient.", MetaforWarning)
        return math.nan, math.nan

    try:
        Lc = np.linalg.cholesky(H)
        Li = np.linalg.inv(Lc)
        vi = float((Li.T @ Li)[0, 0])  # chol2inv(chol(H))[1,1]
    except np.linalg.LinAlgError:
        warnings.warn("Could not estimate sampling variance of tetrachoric correlation coefficient.", MetaforWarning)
        vi = None  # R: NA (not NaN), so escalc() keeps yi

    yi = par[0]
    if bi == 0 or ci == 0:
        yi = 1.0
    if ai == 0 or di == 0:
        yi = -1.0
    return yi, vi
