# SPDX-License-Identifier: GPL-2.0-only
"""Pure-Python translation of M. J. D. Powell's UOBYQA as called by R's minqa::uobyqa() (minqa 1.2.8).

Credits and sources
-------------------
* M. J. D. Powell, UOBYQA: the Fortran 77 subroutines UOBYQA, UOBYQB, TRSTEP and LAGMAX translated here are
  his.  Reference: Powell, M. J. D. (2002), UOBYQA: unconstrained optimization by quadratic approximation,
  Mathematical Programming 92, 555-582 (Report DAMTP 2000/NA14, University of Cambridge).
* The R package minqa 1.2.8 (Douglas Bates, Katharine M. Mullen, John C. Nash, Ravi Varadhan; licence GPL-2)
  distributes that Fortran (src/uobyqa.f, src/uobyqb.f, src/trstep.f, src/lagmax.f) with the PRINT statements
  replaced by an error code (IERR = 390, 2101), and adds the interface: minqa::uobyqa and minqa:::commonArgs
  (R/minqa.R), uobyqa_cpp, calfun and rval (src/minqa.cpp).  The text translated is that of
  minqa_1.2.8.tar.gz from CRAN (https://cran.r-project.org/src/contrib/minqa_1.2.8.tar.gz, 54644 bytes,
  sha256 5941e4b9b01978fc6d9fe24e6ca60cca66883fe9fa6ff3cbfa32aa1ac9db5467).  This file is a derived work of
  it and is under the GNU General Public License version 2, the licence of minqa and of this package.

Conventions (those of metafor._bobyqa): arrays are numpy float64 with Fortran's 1-based subscripts (element 0
unused; 2-d arrays carry an unused row 0 and column 0); a Fortran argument W(K) is the view ``w[K - 1:]``; the
goto structure is kept with an explicit label variable.  In uobyqa.f the arrays H and VLAG share storage (for
N = 2 and 3 VLAG also runs into G); every element is written again before it is read after the other array
was used, so they are separate arrays here.

Fused multiply-add: the CRAN arm64 build of minqa.so (gfortran, -O2 -mcpu=apple-m1) contracts a*b + c into one
fused multiply-add.  The contracted statements were read from the disassembly of the installed minqa.so
(otool -tvV) mapped to source lines with its debug line table (dwarfdump --debug-line on minqa.so.dSYM); each
is written ``_fm(a, b, c)``.  Where one sum holds two products the compiler fuses one and rounds the other
(the first product is the fused one except in TEMPB of TRSTEP), and the product RATIO*RATIO*VHV of LAGMAX is
fused into both of its uses.  The libm pow of ``**1.5D0`` is math.pow.  On arm64 this makes the evaluated
points bitwise those of minqa::uobyqa when the objective returns R's values (tests/test_uobyqa_minqa.py); on
other machines ``_fm`` is a*b + c with two roundings and the results agree to rounding only.

N must be at least 2 (Powell's condition; with N = 1 the Fortran reads past its arrays).
"""
import math
import sys

import numpy as np

from ._bobyqa import _fm

__all__ = ["uobyqa", "minqa_uobyqa"]

_DBL_MAX = sys.float_info.max


def _v(n):
    return np.zeros(n + 1)


def _div(a, b):
    """a / b with IEEE results for a zero divisor (the Fortran does not trap)."""
    try:
        return a / b
    except ZeroDivisionError:
        if a != a or a == 0.0:
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)


def _pow15(x):
    try:
        return math.pow(x, 1.5)
    except (OverflowError, ValueError):
        return math.inf if x > 0 else math.nan


def _mx(a, b):
    """DMAX1 as compiled (fmaxnm: a NaN operand gives the other one)."""
    if a != a:
        return b
    if b != b:
        return a
    return a if a >= b else b


def _mn(a, b):
    if a != a:
        return b
    if b != b:
        return a
    return a if a <= b else b


def _sign(a, b):
    """DSIGN(A, B)."""
    return math.copysign(abs(a), b)


# ----------------------------------------------------------------------------------------------------------------
# TRSTEP
# ----------------------------------------------------------------------------------------------------------------
def trstep(n, g, h, delta, tol, d, gg, td, tn, w, piv, z):
    """SUBROUTINE TRSTEP (N,G,H,DELTA,TOL,D,GG,TD,TN,W,PIV,Z,EVALUE): returns EVALUE; D is set."""
    one, two, zero = 1.0, 2.0, 0.0
    delsq = delta * delta
    evalue = zero
    nm = n - 1
    for i in range(1, n + 1):
        d[i] = zero
        td[i] = h[i, i]
        for j in range(1, i + 1):
            h[i, j] = h[j, i]
    # Householder transformations to a tridiagonal matrix
    for k in range(1, nm + 1):
        kp = k + 1
        sum_ = zero
        if kp < n:
            for i in range(kp + 1, n + 1):
                sum_ = _fm(h[i, k], h[i, k], sum_)
        if sum_ == zero:
            tn[k] = h[kp, k]
            h[kp, k] = zero
        else:
            temp = h[kp, k]
            tn[k] = _sign(math.sqrt(_fm(temp, temp, sum_)), temp)
            h[kp, k] = -sum_ / (temp + tn[k])
            temp = math.sqrt(two / _fm(h[kp, k], h[kp, k], sum_))
            for i in range(kp, n + 1):
                w[i] = temp * h[i, k]
                h[i, k] = w[i]
                z[i] = td[i] * w[i]
            wz = zero
            for j in range(kp, nm + 1):
                for i in range(j + 1, n + 1):
                    z[i] = _fm(h[i, j], w[j], z[i])
                    z[j] = _fm(h[i, j], w[i], z[j])
                wz = _fm(w[j], z[j], wz)
            wz = _fm(w[n], z[n], wz)
            for j in range(kp, n + 1):
                td[j] = _fm(w[j], _fm(wz, w[j], -(two * z[j])), td[j])
                if j < n:
                    for i in range(j + 1, n + 1):
                        h[i, j] = _fm(-w[j], _fm(-wz, w[i], z[i]), _fm(-w[i], z[j], h[i, j]))
    # GG: the similarity transformation applied to G
    gsq = zero
    for i in range(1, n + 1):
        gg[i] = g[i]
        gsq = _fm(g[i], g[i], gsq)
    gnorm = math.sqrt(gsq)
    for k in range(1, nm + 1):
        kp = k + 1
        sum_ = zero
        for i in range(kp, n + 1):
            sum_ = _fm(gg[i], h[i, k], sum_)
        for i in range(kp, n + 1):
            gg[i] = _fm(-sum_, h[i, k], gg[i])
    # the norm of H; the case H = 0
    hnorm = abs(td[1]) + abs(tn[1])
    tdmin = td[1]
    tn[n] = zero
    for i in range(2, n + 1):
        temp = abs(tn[i - 1]) + abs(td[i]) + abs(tn[i])
        hnorm = _mx(hnorm, temp)
        tdmin = _mn(tdmin, td[i])
    label = 0
    if hnorm == zero:
        if gnorm == zero:
            return evalue
        scale = delta / gnorm
        for i in range(1, n + 1):
            d[i] = -scale * gg[i]
        label = 370
    else:
        parl = _mx(_mx(zero, -tdmin), _div(gnorm, delta) - hnorm)
        parlest = parl
        par = parl
        paru = zero
        paruest = zero
        posdef = zero
        iterc = 0
        phil = phiu = zero
        label = 140
    k = 0
    dsq = dhd = zero
    while True:
        if label == 140:      # pivots of the Cholesky factorization of H + PAR*I
            iterc += 1
            ksav = 0
            piv[1] = td[1] + par
            k = 1
            to160 = False
            while True:       # label 150
                if piv[k] > zero:
                    piv[k + 1] = td[k + 1] + par - tn[k] * tn[k] / piv[k]
                else:
                    if piv[k] < zero or tn[k] != zero:
                        to160 = True
                        break
                    ksav = k
                    piv[k + 1] = td[k + 1] + par
                k += 1
                if not k < n:
                    break
            if not to160:
                if piv[k] < zero:
                    to160 = True
                else:
                    if piv[k] == zero:
                        ksav = k
                    if ksav == 0 and gsq > zero:
                        label = 230
                        continue
                    if gsq == zero:
                        if par == zero:
                            label = 370
                            continue
                        paru = par
                        paruest = par
                        if ksav == 0:
                            label = 190
                            continue
                    k = ksav
            # label 160: a direction of nonpositive curvature of the tridiagonal matrix
            d[k] = one
            if abs(tn[k]) <= abs(piv[k]):
                dsq = one
                dhd = piv[k]
            else:
                temp = td[k + 1] + par
                if temp <= abs(piv[k]):
                    d[k + 1] = _sign(one, -tn[k])
                    dhd = piv[k] + temp - two * abs(tn[k])
                else:
                    d[k + 1] = -tn[k] / temp
                    dhd = _fm(tn[k], d[k + 1], piv[k])
                dsq = _fm(d[k + 1], d[k + 1], one)
            while k > 1:      # label 170
                k -= 1
                if tn[k] != zero:
                    d[k] = -(tn[k] * d[k + 1] / piv[k])
                    dsq = _fm(d[k], d[k], dsq)
                    continue
                for i in range(1, k + 1):
                    d[i] = zero
                break
            parl = par
            parlest = par - dhd / dsq
            label = 190
        if label == 190:      # terminate with a multiple of the current D if the test allows it
            temp = paruest
            if gsq == zero:
                temp = temp * (one - tol)
            if paruest > zero and parlest >= temp:
                dtg = zero
                for i in range(1, n + 1):
                    dtg = _fm(d[i], gg[i], dtg)
                scale = -_sign(delta / math.sqrt(dsq), dtg)
                for i in range(1, n + 1):
                    d[i] = scale * d[i]
                label = 370
                continue
            label = 220
        if label == 220:      # the value of PAR for the next iteration
            if paru == zero:
                par = two * parlest + _div(gnorm, delta)
            else:
                par = 0.5 * (parl + paru)
                par = _mx(par, parlest)
            if paruest > zero:
                par = _mn(par, paruest)
            label = 140
            continue
        if label == 230:      # D for the current PAR in the positive definite case
            w[1] = -gg[1] / piv[1]
            for i in range(2, n + 1):
                w[i] = -_fm(tn[i - 1], w[i - 1], gg[i]) / piv[i]
            d[n] = w[n]
            for i in range(nm, 0, -1):
                d[i] = w[i] - tn[i] * d[i + 1] / piv[i]
            dsq = zero
            wsq = zero
            for i in range(1, n + 1):
                dsq = _fm(d[i], d[i], dsq)
                wsq = _fm(piv[i], w[i] * w[i], wsq)
            if par == zero and dsq <= delsq:
                label = 320
                continue
            # the usual test for acceptability of a full trust region step
            dnorm = math.sqrt(dsq)
            phi = _div(one, dnorm) - _div(one, delta)
            temp = _fm(tol, one + _div(par * dsq, wsq), -(dsq * phi * phi))
            if temp >= zero:
                scale = _div(delta, dnorm)
                for i in range(1, n + 1):
                    d[i] = scale * d[i]
                label = 370
                continue
            if iterc >= 2 and par <= parl:
                label = 370
                continue
            if paru > zero and par >= paru:
                label = 370
                continue
            if phi < zero:    # complete the iteration when PHI is negative
                parlest = par
                if posdef == one:
                    if phi <= phil:
                        label = 370
                        continue
                    slope = _div(phi - phil, par - parl)
                    parlest = par - _div(phi, slope)
                slope = _div(one, gnorm)
                if paru > zero:
                    slope = _div(phiu - phi, paru - par)
                temp = par - _div(phi, slope)
                if paruest > zero:
                    temp = _mn(temp, paruest)
                paruest = temp
                posdef = one
                parl = par
                phil = phi
                label = 220
                continue
            if posdef == zero:  # Z for the alternative test for convergence
                w[1] = one / piv[1]
                for i in range(2, n + 1):
                    temp = -(tn[i - 1] * w[i - 1])
                    w[i] = (_sign(one, temp) + temp) / piv[i]
                z[n] = w[n]
                for i in range(nm, 0, -1):
                    z[i] = w[i] - tn[i] * z[i + 1] / piv[i]
                wwsq = zero
                zsq = zero
                dtz = zero
                for i in range(1, n + 1):
                    wwsq = _fm(piv[i], w[i] * w[i], wwsq)
                    zsq = _fm(z[i], z[i], zsq)
                    dtz = _fm(d[i], z[i], dtz)
                tempa = abs(delsq - dsq)
                tempb = math.sqrt(_fm(tempa, zsq, dtz * dtz))
                gam = _div(tempa, _sign(tempb, dtz) + dtz)
                temp = _fm(tol, _fm(par, delsq, wsq), -(gam * gam * wwsq))
                if temp >= zero:
                    for i in range(1, n + 1):
                        d[i] = _fm(gam, z[i], d[i])
                    label = 370
                    continue
                parlest = _mx(parlest, par - _div(wwsq, zsq))
            # complete the iteration when PHI is positive
            slope = _div(one, gnorm)
            if paru > zero:
                if phi >= phiu:
                    label = 370
                    continue
                slope = _div(phiu - phi, paru - par)
            parlest = _mx(parlest, par - _div(phi, slope))
            paruest = par
            if posdef == one:
                slope = _div(phi - phil, par - parl)
                paruest = par - _div(phi, slope)
            paru = par
            phiu = phi
            label = 220
            continue
        if label == 320:      # EVALUE: the least eigenvalue of the second derivative matrix (Newton-Raphson step)
            shfmin = zero
            pivot = td[1]
            shfmax = pivot
            for k in range(2, n + 1):
                pivot = td[k] - tn[k - 1] * tn[k - 1] / pivot
                shfmax = _mn(shfmax, pivot)
            ksave = 0
            pivksv = zero
            while True:       # label 340
                shift = 0.5 * (shfmin + shfmax)
                k = 1
                temp = td[1] - shift
                stop = False
                while True:   # label 350
                    if temp > zero:
                        piv[k] = temp
                        if k < n:
                            temp = td[k + 1] - shift - tn[k] * tn[k] / temp
                            k += 1
                            continue
                        shfmin = shift
                    else:
                        if k < ksave:
                            stop = True
                        elif k == ksave:
                            if pivksv == zero:
                                stop = True
                            elif piv[k] - temp < temp - pivksv:
                                pivksv = temp
                                shfmax = shift
                            else:
                                pivksv = zero
                                shfmax = _fm(shift, piv[k], -(shfmin * temp)) / (piv[k] - temp)
                        else:
                            ksave = k
                            pivksv = temp
                            shfmax = shift
                    break
                if stop or not shfmin <= 0.99 * shfmax:
                    break
            evalue = shfmin   # label 360
            label = 370
        if label == 370:      # the inverse Householder transformations applied to D
            for k in range(nm, 0, -1):
                kp = k + 1
                sum_ = zero
                for i in range(kp, n + 1):
                    sum_ = _fm(d[i], h[i, k], sum_)
                for i in range(kp, n + 1):
                    d[i] = _fm(-sum_, h[i, k], d[i])
            return evalue
        raise RuntimeError("trstep: unknown label %r" % label)  # pragma: no cover


# ----------------------------------------------------------------------------------------------------------------
# LAGMAX
# ----------------------------------------------------------------------------------------------------------------
def lagmax(n, g, h, rho, d, v):
    """SUBROUTINE LAGMAX (N,G,H,RHO,D,V,VMAX): returns VMAX; D is set, V is working space."""
    half = 0.5
    halfrt = math.sqrt(half)
    one, zero = 1.0, 0.0
    # V such that ||HV|| / ||V|| is large
    hmax = zero
    k = 1                     # (not set by the Fortran when H is zero)
    for i in range(1, n + 1):
        sum_ = zero
        for j in range(1, n + 1):
            h[j, i] = h[i, j]
            sum_ = _fm(h[i, j], h[i, j], sum_)
        if sum_ > hmax:
            hmax = sum_
            k = i
    for j in range(1, n + 1):
        v[j] = h[k, j]
    # D in the subspace spanned by V and HV that maximizes |(D,HD)|/(D,D), or D = HV
    vsq = zero
    vhv = zero
    dsq = zero
    for i in range(1, n + 1):
        vsq = _fm(v[i], v[i], vsq)
        d[i] = zero
        for j in range(1, n + 1):
            d[i] = _fm(h[i, j], v[j], d[i])
        vhv = _fm(v[i], d[i], vhv)
        dsq = _fm(d[i], d[i], dsq)
    if vhv * vhv <= 0.9999 * dsq * vsq:
        temp = _div(vhv, vsq)
        wsq = zero
        for i in range(1, n + 1):
            d[i] = _fm(-temp, v[i], d[i])
            wsq = _fm(d[i], d[i], wsq)
        whw = zero
        ratio = math.sqrt(_div(wsq, vsq))
        for i in range(1, n + 1):
            temp = zero
            for j in range(1, n + 1):
                temp = _fm(h[i, j], d[j], temp)
            whw = _fm(temp, d[i], whw)
            v[i] = ratio * v[i]
        rr = ratio * ratio    # VHV=RATIO*RATIO*VHV: the second product is fused into WHW-VHV and WHW+VHV
        vhw = ratio * wsq
        temp = half * _fm(-rr, vhv, whw)
        temp = temp + _sign(math.sqrt(_fm(temp, temp, vhw * vhw)), _fm(rr, vhv, whw))
        for i in range(1, n + 1):
            d[i] = _fm(vhw, v[i], temp * d[i])
    # the subspace spanned by G and D
    gg = zero
    gd = zero
    dd = zero
    dhd = zero
    for i in range(1, n + 1):
        gg = _fm(g[i], g[i], gg)
        gd = _fm(g[i], d[i], gd)
        dd = _fm(d[i], d[i], dd)
        sum_ = zero
        for j in range(1, n + 1):
            sum_ = _fm(h[i, j], d[j], sum_)
        dhd = _fm(sum_, d[i], dhd)
    temp = _div(gd, gg)
    vv = zero
    scale = _sign(_div(rho, math.sqrt(dd)), gd * dhd)
    for i in range(1, n + 1):
        v[i] = _fm(-temp, g[i], d[i])
        vv = _fm(v[i], v[i], vv)
        d[i] = scale * d[i]
    gnorm = math.sqrt(gg)
    c1 = gnorm * dd <= 0.5e-2 * rho * abs(dhd)
    c2 = _div(vv, dd) <= 1.0e-4
    if c1 or c2:
        return abs(scale * _fm(half * scale, dhd, gd))
    # an orthonormal basis of this subspace such that (D,HV) is negligible or zero
    ghg = zero
    vhg = zero
    vhv = zero
    for i in range(1, n + 1):
        sum_ = zero
        sumv = zero
        for j in range(1, n + 1):
            sum_ = _fm(h[i, j], g[j], sum_)
            sumv = _fm(h[i, j], v[j], sumv)
        ghg = _fm(sum_, g[i], ghg)
        vhg = _fm(sumv, g[i], vhg)
        vhv = _fm(sumv, v[i], vhv)
    vnorm = math.sqrt(vv)
    ghg = _div(ghg, gg)
    vhg = _div(vhg, vnorm * gnorm)
    vhv = _div(vhv, vv)
    if abs(vhg) <= 0.01 * _mx(abs(ghg), abs(vhv)):
        vmu = ghg - vhv
        wcos = one
        wsin = zero
    else:
        temp = half * (ghg - vhv)
        vmu = temp + _sign(math.sqrt(_fm(temp, temp, vhg * vhg)), temp)
        temp = math.sqrt(_fm(vmu, vmu, vhg * vhg))
        wcos = _div(vmu, temp)
        wsin = _div(vhg, temp)
    tempa = _div(wcos, gnorm)
    tempb = _div(wsin, vnorm)
    tempc = _div(wcos, vnorm)
    tempd = _div(wsin, gnorm)
    for i in range(1, n + 1):
        di = _fm(tempa, g[i], tempb * v[i])
        v[i] = _fm(tempc, v[i], -(tempd * g[i]))
        d[i] = di
    # the final D is a multiple of the current D, V, D+V or D-V
    dlin = wcos * gnorm / rho
    vlin = -(wsin * gnorm) / rho
    tempa = abs(dlin) + half * abs(vmu + vhv)
    tempb = abs(vlin) + half * abs(ghg - vmu)
    tempc = _fm(abs(dlin) + abs(vlin), halfrt, 0.25 * abs(ghg + vhv))
    if tempa >= tempb and tempa >= tempc:
        tempd = _sign(rho, dlin * (vmu + vhv))
        tempv = zero
    elif tempb >= tempc:
        tempd = zero
        tempv = _sign(rho, vlin * (ghg - vmu))
    else:
        tempd = _sign(halfrt * rho, dlin * (ghg + vhv))
        tempv = _sign(halfrt * rho, vlin * (ghg + vhv))
    for i in range(1, n + 1):
        d[i] = _fm(tempd, d[i], tempv * v[i])
    return rho * rho * _mx(_mx(tempa, tempb), tempc)


# ----------------------------------------------------------------------------------------------------------------
# UOBYQA / UOBYQB
# ----------------------------------------------------------------------------------------------------------------
def uobyqa(calfun, n, x, rhobeg, rhoend, maxfun):
    """SUBROUTINE UOBYQA (N,X,RHOBEG,RHOEND,IPRINT,MAXFUN,W,IERR) with IPRINT = 0.

    x is a numpy array with x[1..n] (changed in place to the point of least calculated F); calfun(xvec) takes a
    0-based copy.  Returns (nf, ierr) with ierr 0, 390 (MAXFUN reached) or 2101 (a trust region step failed to
    reduce Q)."""
    if n < 2:
        raise ValueError("uobyqa: N must be at least two")
    one, two, zero, half = 1.0, 2.0, 0.0, 0.5
    tol = 0.01
    npt = (n * n + 3 * n + 2) // 2
    nnp = n + n + 1
    nptm = npt - 1
    nftest = max(maxfun, 1)
    xbase = _v(n)
    xopt = _v(n)
    xnew = _v(n)
    xpt = np.zeros((npt + 1, n + 1))
    pq = _v(nptm)
    pl = np.zeros((npt + 1, nptm + 1))
    h = np.zeros((n + 1, n + 1))
    g = _v(n)
    d = _v(n)
    vlag = _v(npt)
    w = _v(max(6 * n, npt))
    ierr = 0
    rho = rhobeg
    rhosq = rho * rho
    nf = 0
    for i in range(1, n + 1):
        xbase[i] = x[i]
    f = fopt = fbase = fsave = zero
    kopt = j = jswitch = ih = ip = iq = knew = ksave = 0
    sixthm = delta = tworsq = dnorm = errtol = evalue = ddknew = diff = zero
    label = 30
    while True:
        if label == 30:
            for i in range(1, n + 1):
                x[i] = xbase[i] + xpt[nf + 1, i]
            label = 120
        elif label == 50:
            if nf == 1:
                fopt = f
                kopt = nf
                fbase = f
                j = 0
                jswitch = -1
                ih = n
            elif f < fopt:
                fopt = f
                kopt = nf
            # the gradient and diagonal second derivatives of the initial quadratic model and Lagrange functions
            if nf <= nnp:
                jswitch = -jswitch
                if jswitch > 0:
                    if j >= 1:
                        ih = ih + j
                        if w[j] < zero:
                            d[j] = (fsave + f - two * fbase) / rhosq
                            pq[j] = (fsave - f) / (two * rho)
                            pl[1, ih] = -two / rhosq
                            pl[nf - 1, j] = half / rho
                            pl[nf - 1, ih] = one / rhosq
                        else:
                            pq[j] = (4.0 * fsave - 3.0 * fbase - f) / (two * rho)
                            d[j] = (fbase + f - two * fsave) / rhosq
                            pl[1, j] = -1.5 / rho
                            pl[1, ih] = one / rhosq
                            pl[nf - 1, j] = two / rho
                            pl[nf - 1, ih] = -two / rhosq
                        pq[ih] = d[j]
                        pl[nf, j] = -half / rho
                        pl[nf, ih] = one / rhosq
                    if j < n:
                        j = j + 1
                        xpt[nf + 1, j] = rho
                else:
                    fsave = f
                    if f < fbase:
                        w[j] = rho
                        xpt[nf + 1, j] = two * rho
                    else:
                        w[j] = -rho
                        xpt[nf + 1, j] = -rho
                if nf < nnp:
                    label = 30
                    continue
                # the off-diagonal second derivatives of the initial quadratic model
                ih = n
                ip = 1
                iq = 2
            ih = ih + 1
            if nf > nnp:
                temp = one / (w[ip] * w[iq])
                tempa = _fm(-w[iq], pq[iq], _fm(-w[ip], pq[ip], f - fbase))
                pq[ih] = _fm(-(half * rhosq), d[ip] + d[iq], tempa) * temp
                pl[1, ih] = temp
                iw = ip + ip
                if w[ip] < zero:
                    iw = iw + 1
                pl[iw, ih] = -temp
                iw = iq + iq
                if w[iq] < zero:
                    iw = iw + 1
                pl[iw, ih] = -temp
                pl[nf, ih] = temp
                ip = ip + 1
            if ip == iq:
                ih = ih + 1
                ip = 1
                iq = iq + 1
            if nf < npt:
                xpt[nf + 1, ip] = w[ip]
                xpt[nf + 1, iq] = w[iq]
                label = 30
                continue
            # parameters to begin the iterations for the current RHO
            sixthm = zero
            delta = rho
            label = 60
        elif label == 60:
            tworsq = (two * rho) * (two * rho)
            rhosq = rho * rho
            label = 70
        elif label == 70:     # the gradient of the quadratic model at the trust region centre
            knew = 0
            ih = n
            for j_ in range(1, n + 1):
                xopt[j_] = xpt[kopt, j_]
                g[j_] = pq[j_]
                for i in range(1, j_ + 1):
                    ih = ih + 1
                    g[i] = _fm(pq[ih], xopt[j_], g[i])
                    if i < j_:
                        g[j_] = _fm(pq[ih], xopt[i], g[j_])
                    h[i, j_] = pq[ih]
            # the next trust region step
            evalue = trstep(n, g, h, delta, tol, d, w, w[n:], w[2 * n:], w[3 * n:], w[4 * n:], w[5 * n:])
            temp = zero
            for i in range(1, n + 1):
                temp = _fm(d[i], d[i], temp)
            dnorm = _mn(delta, math.sqrt(temp))
            errtol = -one
            if dnorm < half * rho:
                knew = -1
                errtol = half * evalue * rho * rho
                if nf <= npt + 9:
                    errtol = zero
                label = 290
                continue
            label = 100
        elif label == 100:    # the next value of the objective function
            for i in range(1, n + 1):
                xnew[i] = xopt[i] + d[i]
                x[i] = xbase[i] + xnew[i]
            label = 120
        elif label == 120:
            if nf >= nftest:
                ierr = 390
                label = 420
                continue
            nf = nf + 1
            f = calfun(x[1:].copy())
            if nf <= npt:
                label = 50
                continue
            if knew == -1:
                label = 420
                continue
            # the change in F predicted by the model, and the Lagrange functions at the new point
            vquad = zero
            ih = n
            for j_ in range(1, n + 1):
                w[j_] = d[j_]
                vquad = _fm(w[j_], pq[j_], vquad)
                for i in range(1, j_ + 1):
                    ih = ih + 1
                    w[ih] = _fm(d[i], xnew[j_], d[j_] * xopt[i])
                    if i == j_:
                        w[ih] = half * w[ih]
                    vquad = _fm(w[ih], pq[ih], vquad)
            for k in range(1, npt + 1):
                temp = zero
                for j_ in range(1, nptm + 1):
                    temp = _fm(w[j_], pl[k, j_], temp)
                vlag[k] = temp
            vlag[kopt] = vlag[kopt] + one
            # SIXTHM: a lower bound on one sixth of the greatest third derivative of F
            diff = f - fopt - vquad
            sum_ = zero
            for k in range(1, npt + 1):
                temp = zero
                for i in range(1, n + 1):
                    t = xpt[k, i] - xnew[i]
                    temp = _fm(t, t, temp)
                temp = math.sqrt(temp)
                sum_ = sum_ + abs(temp * temp * temp * vlag[k])
            sixthm = _mx(sixthm, _div(abs(diff), sum_))
            # FOPT and XOPT; branch if D is not a trust region step
            fsave = fopt
            if f < fopt:
                fopt = f
                for i in range(1, n + 1):
                    xopt[i] = xnew[i]
            ksave = knew
            if knew > 0:
                label = 240
                continue
            # the next value of DELTA after a trust region step
            if vquad >= zero:
                ierr = 2101
                label = 420
                continue
            ratio = (f - fsave) / vquad
            if ratio <= 0.1:
                delta = half * dnorm
            elif ratio <= 0.7:
                delta = _mx(half * delta, dnorm)
            else:
                delta = _mx(_mx(delta, 1.25 * dnorm), dnorm + rho)
            if delta <= 1.5 * rho:
                delta = rho
            # KNEW: the index of the next interpolation point to be deleted
            ktemp = 0
            detrat = zero
            if f >= fsave:
                ktemp = kopt
                detrat = one
            for k in range(1, npt + 1):
                sum_ = zero
                for i in range(1, n + 1):
                    t = xpt[k, i] - xopt[i]
                    sum_ = _fm(t, t, sum_)
                temp = abs(vlag[k])
                if sum_ > rhosq:
                    temp = temp * _pow15(sum_ / rhosq)
                if temp > detrat and k != ktemp:
                    detrat = temp
                    ddknew = sum_
                    knew = k
            if knew == 0:
                label = 290
                continue
            label = 240
        elif label == 240:    # replace the point KNEW by XNEW; update the Lagrange functions and the model
            for i in range(1, n + 1):
                xpt[knew, i] = xnew[i]
            temp = _div(one, vlag[knew])
            for j_ in range(1, nptm + 1):
                pl[knew, j_] = temp * pl[knew, j_]
                pq[j_] = _fm(diff, pl[knew, j_], pq[j_])
            for k in range(1, npt + 1):
                if k != knew:
                    temp = vlag[k]
                    for j_ in range(1, nptm + 1):
                        pl[k, j_] = _fm(-temp, pl[knew, j_], pl[k, j_])
            if f < fsave:
                kopt = knew
                label = 70
                continue
            if ksave > 0 or dnorm > two * rho or ddknew > tworsq:
                label = 70
                continue
            label = 290
        elif label == 290:    # are the interpolation points close enough to the best point so far?
            for k in range(1, npt + 1):
                w[k] = zero
                for i in range(1, n + 1):
                    t = xpt[k, i] - xopt[i]
                    w[k] = _fm(t, t, w[k])
            label = 310
        elif label == 310:
            knew = -1
            distest = tworsq
            for k in range(1, npt + 1):
                if w[k] > distest:
                    knew = k
                    distest = w[k]
            if knew > 0:
                # gradient and Hessian of the Lagrange function of the point KNEW at the trust region centre
                ih = n
                sumh = zero
                temp = zero
                for j_ in range(1, n + 1):
                    g[j_] = pl[knew, j_]
                    for i in range(1, j_ + 1):
                        ih = ih + 1
                        temp = pl[knew, ih]
                        g[j_] = _fm(temp, xopt[i], g[j_])
                        if i < j_:
                            g[i] = _fm(temp, xopt[j_], g[i])
                            sumh = _fm(temp, temp, sumh)
                        h[i, j_] = temp
                    sumh = _fm(half * temp, temp, sumh)
                wmult = zero
                if errtol > zero:
                    w[knew] = zero
                    sumg = zero
                    for i in range(1, n + 1):
                        sumg = _fm(g[i], g[i], sumg)
                    estim = rho * _fm(rho, math.sqrt(half * sumh), math.sqrt(sumg))
                    wmult = sixthm * _pow15(distest)
                    if wmult * estim <= errtol:
                        label = 310
                        continue
                # a D that gives a large modulus of the Lagrange function within the trust region
                vmax = lagmax(n, g, h, rho, d, xnew)
                if errtol > zero:
                    if wmult * vmax <= errtol:
                        label = 310
                        continue
                label = 100
                continue
            if dnorm > rho:
                label = 70
                continue
            # reduce RHO: shift XBASE to the best point so far
            if rho > rhoend:
                ih = n
                for j_ in range(1, n + 1):
                    xbase[j_] = xbase[j_] + xopt[j_]
                    for k in range(1, npt + 1):
                        xpt[k, j_] = xpt[k, j_] - xopt[j_]
                    for i in range(1, j_ + 1):
                        ih = ih + 1
                        pq[i] = _fm(pq[ih], xopt[j_], pq[i])
                        if i < j_:
                            pq[j_] = _fm(pq[ih], xopt[i], pq[j_])
                            for k in range(1, npt + 1):
                                pl[k, j_] = _fm(pl[k, ih], xopt[i], pl[k, j_])
                        for k in range(1, npt + 1):
                            pl[k, i] = _fm(pl[k, ih], xopt[j_], pl[k, i])
                # the next values of RHO and DELTA
                delta = half * rho
                ratio = rho / rhoend
                if ratio <= 16.0:
                    rho = rhoend
                elif ratio <= 250.0:
                    rho = math.sqrt(ratio) * rhoend
                else:
                    rho = 0.1 * rho
                delta = _mx(delta, rho)
                label = 60
                continue
            # return, after another Newton-Raphson step if it is too short to have been tried before
            if errtol >= zero:
                label = 100
                continue
            label = 420
        elif label == 420:
            if fopt <= f:
                for i in range(1, n + 1):
                    x[i] = xbase[i] + xopt[i]
            return nf, ierr
        else:  # pragma: no cover
            raise RuntimeError("uobyqb: unknown label %r" % label)


# ----------------------------------------------------------------------------------------------------------------
# minqa::uobyqa (R level), minqa:::commonArgs, calfun and rval of minqa.cpp
# ----------------------------------------------------------------------------------------------------------------
_MSG = {0: "Normal exit from uobyqa",
        1: "uobyqa -- maximum number of function evaluations exceeded",
        3: "uobyqa -- a trust region step failed to reduce q"}
_IERR = {0: 0, 390: 1, 2101: 3}


def minqa_uobyqa(fn, par, rhobeg=None, rhoend=None, maxfun=10000):
    """minqa::uobyqa(par, fn, control = list(rhobeg, rhoend, maxfun)), iprint = 0.

    As in R, fn is called once at par before the search (the check of the objective) and once at the final point
    after it (the returned fval); feval counts only the calls of the Fortran code, where a non-finite value of fn
    is replaced by the largest double.  Returns dict(par, fval, feval, ierr, msg)."""
    par = np.array(par, dtype=float).ravel()
    n = len(par)
    if not np.all(np.isfinite(par)):
        raise ValueError("all(is.finite(par)) is not TRUE")
    fn(par.copy())                                          # checkObj <- fn1(par)
    if rhobeg is None:
        rhobeg = min(0.95, 0.2 * float(np.max(np.abs(par))))
    if rhoend is None:
        rhoend = 1e-6 * rhobeg
    if not (0 < rhoend <= rhobeg):
        raise ValueError("0 < ctrl$rhoend && ctrl$rhoend <= ctrl$rhobeg is not TRUE")

    def calfun(xv):
        if not np.all(np.isfinite(xv)):
            raise ValueError("non-finite x values not allowed in calfun")
        f = float(fn(xv))
        return f if math.isfinite(f) else _DBL_MAX

    x = np.concatenate([[0.0], par])
    nf, ierr = uobyqa(calfun, n, x, float(rhobeg), float(rhoend), int(maxfun))
    xf = x[1:].copy()
    fval = float(fn(xf.copy()))
    code = _IERR.get(ierr, ierr)
    return dict(par=xf, fval=fval, feval=nf, ierr=code, msg=_MSG.get(code, ""))
