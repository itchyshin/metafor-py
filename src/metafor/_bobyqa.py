"""Pure-Python translation of M. J. D. Powell's BOBYQA as called by R's minqa::bobyqa() (minqa 1.2.8).

Credits and sources
-------------------
* M. J. D. Powell, BOBYQA (January 2009): the Fortran 77 subroutines BOBYQA, BOBYQB, PRELIM, TRSBOX, ALTMOV,
  UPDATE and RESCUE translated here are his.  Reference: Powell, M. J. D. (2009), The BOBYQA algorithm for
  bound constrained optimization without derivatives, Report DAMTP 2009/NA06, University of Cambridge.
* The R interface (minqa::bobyqa and minqa:::commonArgs, R/minqa.R) is by Douglas Bates, Katharine M. Mullen,
  John C. Nash and Ravi Varadhan; read here from the installed minqa 1.2.8 with body().  minqa replaces the
  PRINT statements of the Fortran by an error code (IERR = the Fortran format label: 10, 20, 320, 390, 430),
  mapped to ierr 1 to 5 by the R function.

Provenance of the Fortran text: the minqa source tarball was NOT on this machine (only the compiled minqa.so
of the installed package), and nothing was downloaded.  The subroutines below are therefore translated from
Powell's published bobyqa.f as known to the translator, label by label, and checked against R by the
sequence of points R's bobyqa evaluates (tests/test_r19_bobyqa_*.py: every evaluated point and the
evaluation count of minqa::bobyqa on test functions and on the first stage of glmer()).

Conventions: all arrays are numpy float64 with Fortran's 1-based subscripts (element 0 unused, 2-d arrays
carry an unused row 0 and column 0), so that the code reads as the Fortran.  A Fortran argument W(K) (an array
that starts at element K of W) is the numpy view ``w[K - 1:]``, whose element 1 is W(K) and which shares
memory with w, as the Fortran does.  The goto structure is kept with an explicit label variable.

Fused multiply-add: the CRAN arm64 build of minqa.so (gfortran 14.2, -O2 -mcpu=apple-m1) contracts many
a*b + c into one fused multiply-add (fmadd / fmsub / fnmadd / fnmsub, one rounding).  The contracted
statements were read from the disassembly of the installed minqa.so (otool -tvV) mapped to source lines with
its debug line table (dwarfdump --debug-line on minqa.so.dSYM); each is written here as ``_fm(a, b, c)``, with
the operand order and signs of the instruction.  Statements the compiler left unfused are plain Python
arithmetic, and squares X*Y**2 are X*(Y*Y), as in the Fortran.  On arm64 (FUSED) this makes the port bitwise
equal to minqa::bobyqa on every oracle case when fed R's objective values (tests/test_r19_bobyqa_minqa.py,
tests/test_r19_bobyqa_glmer.py); on other machines ``_fm`` is a*b + c with two roundings, as an x86-64 build
without contraction would compute it.  RESCUE is translated with the same map but no oracle case reaches it.
"""
import math
import platform

import numpy as np

from ._fma import fma as _fma_impl

__all__ = ["bobyqa", "minqa_bobyqa"]

# gfortran contracts a*b+c into one fused multiply-add on arm64 (aarch64) and not on x86-64.
FUSED = platform.machine().lower() in ("arm64", "aarch64")


def _fm(a, b, c):
    """a*b + c as the compiled minqa computes it at a contracted site: one rounding where the compiler
    fuses (arm64), two elsewhere.  IEEE results for the special cases instead of Python exceptions."""
    if not FUSED:
        return a * b + c
    try:
        return float(_fma_impl(float(a), float(b), float(c)))
    except ValueError:      # inf*0 or inf-inf: the hardware gives NaN
        return math.nan
    except OverflowError:   # finite inputs, result beyond the double range: the hardware gives +-inf
        return float(a) * float(b) + float(c)


def _v(n):
    return np.zeros(n + 1)


# ----------------------------------------------------------------------------------------------------------------
# BOBYQA: partition of the work space and the initial adjustment of X to the bounds
# ----------------------------------------------------------------------------------------------------------------
def bobyqa(calfun, n, npt, x, xl, xu, rhobeg, rhoend, maxfun):
    """SUBROUTINE BOBYQA (N,NPT,X,XL,XU,RHOBEG,RHOEND,IPRINT,MAXFUN,W) with minqa's IERR.

    x, xl, xu: 1-based arrays (element 0 unused); x is overwritten with the final point.
    calfun(xvec) with xvec the 0-based numpy copy of X(1..N).  Returns (nf, ierr)."""
    np_ = n + 1
    if npt < n + 2 or npt > ((n + 2) * np_) // 2:
        return 0, 10
    ndim = npt + n
    sl, su = _v(n), _v(n)
    for j in range(1, n + 1):
        temp = xu[j] - xl[j]
        if temp < rhobeg + rhobeg:
            return 0, 20
        sl[j] = xl[j] - x[j]
        su[j] = xu[j] - x[j]
        if sl[j] >= -rhobeg:
            if sl[j] >= 0.0:
                x[j] = xl[j]
                sl[j] = 0.0
                su[j] = temp
            else:
                x[j] = xl[j] + rhobeg
                sl[j] = -rhobeg
                su[j] = max(xu[j] - x[j], rhobeg)
        elif su[j] <= rhobeg:
            if su[j] <= 0.0:
                x[j] = xu[j]
                sl[j] = -temp
                su[j] = 0.0
            else:
                x[j] = xu[j] - rhobeg
                sl[j] = min(xl[j] - x[j], -rhobeg)
                su[j] = rhobeg
    xbase = _v(n)
    xpt = np.zeros((npt + 1, n + 1))
    fval = _v(npt)
    xopt, gopt = _v(n), _v(n)
    hq = _v((n * np_) // 2)
    pq = _v(npt)
    bmat = np.zeros((ndim + 1, n + 1))
    zmat = np.zeros((npt + 1, npt - np_ + 1))
    xnew, xalt, d = _v(n), _v(n), _v(n)
    vlag = _v(ndim)
    w = _v(3 * ndim + 6 * n + 2 * npt + 10)
    return _bobyqb(calfun, n, npt, x, xl, xu, rhobeg, rhoend, maxfun, xbase, xpt, fval, xopt, gopt, hq, pq,
                   bmat, zmat, ndim, sl, su, xnew, xalt, d, vlag, w)


def _call(calfun, n, x):
    return float(calfun(np.array(x[1:n + 1], dtype=float)))


# ----------------------------------------------------------------------------------------------------------------
# BOBYQB
# ----------------------------------------------------------------------------------------------------------------
def _bobyqb(calfun, n, npt, x, xl, xu, rhobeg, rhoend, maxfun, xbase, xpt, fval, xopt, gopt, hq, pq, bmat, zmat,
            ndim, sl, su, xnew, xalt, d, vlag, w):
    half, one, ten, tenth, two, zero = 0.5, 1.0, 10.0, 0.1, 2.0, 0.0
    np_ = n + 1
    nptm = npt - np_
    nh = (n * np_) // 2
    ierr = 0

    nf, kopt = _prelim(calfun, n, npt, x, xl, xu, rhobeg, maxfun, xbase, xpt, fval, gopt, hq, pq, bmat, zmat,
                       ndim, sl, su)
    xoptsq = zero
    for i in range(1, n + 1):
        xopt[i] = xpt[kopt, i]
        xoptsq = _fm(xopt[i], xopt[i], xoptsq)
    fsave = fval[1]
    # variables that the Fortran may read before it sets them on some paths
    rho = delta = dnorm = ratio = diffa = diffb = diffc = denom = alpha = cauchy = adelt = zero
    dsq = crvmin = distsq = vquad = beta = f = fopt = diff = zero
    knew = kbase = nresc = ntrits = itest = nfsav = 0
    if nf < npt:
        ierr = 390
        label = 720
    else:
        kbase = 1
        rho = rhobeg
        delta = rho
        nresc = nf
        ntrits = 0
        diffa = zero
        diffb = zero
        itest = 0
        nfsav = nf
        label = 20

    while True:
        if label == 20:
            if kopt != kbase:
                ih = 0
                for j in range(1, n + 1):
                    for i in range(1, j + 1):
                        ih += 1
                        if i < j:
                            gopt[j] = _fm(hq[ih], xopt[i], gopt[j])
                        gopt[i] = _fm(hq[ih], xopt[j], gopt[i])
                if nf > npt:
                    for k in range(1, npt + 1):
                        temp = zero
                        for j in range(1, n + 1):
                            temp = _fm(xpt[k, j], xopt[j], temp)
                        temp = pq[k] * temp
                        for i in range(1, n + 1):
                            gopt[i] = _fm(temp, xpt[k, i], gopt[i])
            label = 60
            continue

        if label == 60:
            dsq, crvmin = _trsbox(n, npt, xpt, xopt, gopt, hq, pq, sl, su, delta, xnew, d,
                                  w, w[np_ - 1:], w[np_ + n - 1:], w[np_ + 2 * n - 1:], w[np_ + 3 * n - 1:])
            dnorm = min(delta, math.sqrt(dsq))
            if dnorm < half * rho:
                ntrits = -1
                distsq = (ten * rho) * (ten * rho)
                if nf <= nfsav + 2:
                    label = 650
                    continue
                errbig = max(diffa, diffb, diffc)
                frhosq = 0.125 * rho * rho
                if crvmin > zero and errbig > frhosq * crvmin:
                    label = 650
                    continue
                bdtol = errbig / rho
                goto650 = False
                for j in range(1, n + 1):
                    bdtest = bdtol
                    if xnew[j] == sl[j]:
                        bdtest = w[j]
                    if xnew[j] == su[j]:
                        bdtest = -w[j]
                    if bdtest < bdtol:
                        curv = hq[(j + j * j) // 2]
                        for k in range(1, npt + 1):
                            curv = _fm(pq[k], xpt[k, j] * xpt[k, j], curv)
                        bdtest = _fm(curv * half, rho, bdtest)
                        if bdtest < bdtol:
                            goto650 = True
                            break
                label = 650 if goto650 else 680
                continue
            ntrits = ntrits + 1
            label = 90
            continue

        if label == 90:
            if dsq <= 1.0e-3 * xoptsq:
                fracsq = 0.25 * xoptsq
                sumpq = zero
                for k in range(1, npt + 1):
                    sumpq = sumpq + pq[k]
                    sum_ = -half * xoptsq
                    for i in range(1, n + 1):
                        sum_ = _fm(xpt[k, i], xopt[i], sum_)
                    w[npt + k] = sum_
                    temp = _fm(-half, sum_, fracsq)
                    for i in range(1, n + 1):
                        w[i] = bmat[k, i]
                        vlag[i] = _fm(xpt[k, i], sum_, temp * xopt[i])
                        ip = npt + i
                        for j in range(1, i + 1):
                            bmat[ip, j] = _fm(vlag[i], w[j], _fm(w[i], vlag[j], bmat[ip, j]))
                for jj in range(1, nptm + 1):
                    sumz = zero
                    sumw = zero
                    for k in range(1, npt + 1):
                        sumz = sumz + zmat[k, jj]
                        vlag[k] = w[npt + k] * zmat[k, jj]
                        sumw = sumw + vlag[k]
                    for j in range(1, n + 1):
                        sum_ = _fm(fracsq, sumz, -(sumw * half)) * xopt[j]
                        for k in range(1, npt + 1):
                            sum_ = _fm(vlag[k], xpt[k, j], sum_)
                        w[j] = sum_
                        for k in range(1, npt + 1):
                            bmat[k, j] = _fm(sum_, zmat[k, jj], bmat[k, j])
                    for i in range(1, n + 1):
                        ip = i + npt
                        temp = w[i]
                        for j in range(1, i + 1):
                            bmat[ip, j] = _fm(temp, w[j], bmat[ip, j])
                ih = 0
                for j in range(1, n + 1):
                    w[j] = -half * sumpq * xopt[j]
                    for k in range(1, npt + 1):
                        w[j] = _fm(pq[k], xpt[k, j], w[j])
                        xpt[k, j] = xpt[k, j] - xopt[j]
                    for i in range(1, j + 1):
                        ih += 1
                        hq[ih] = _fm(xopt[i], w[j], _fm(w[i], xopt[j], hq[ih]))
                        bmat[npt + i, j] = bmat[npt + j, i]
                for i in range(1, n + 1):
                    xbase[i] = xbase[i] + xopt[i]
                    xnew[i] = xnew[i] - xopt[i]
                    sl[i] = sl[i] - xopt[i]
                    su[i] = su[i] - xopt[i]
                    xopt[i] = zero
                xoptsq = zero
            label = 210 if ntrits == 0 else 230
            continue

        if label == 190:
            nfsav = nf
            kbase = kopt
            nf, kopt = _rescue(calfun, n, npt, xl, xu, maxfun, xbase, xpt, fval, xopt, gopt, hq, pq, bmat, zmat,
                               ndim, sl, su, nf, delta, kopt, vlag, w, w[n + np_ - 1:], w[ndim + np_ - 1:])
            xoptsq = zero
            if kopt != kbase:
                for i in range(1, n + 1):
                    xopt[i] = xpt[kopt, i]
                    xoptsq = _fm(xopt[i], xopt[i], xoptsq)
            if nf < 0:
                nf = maxfun
                ierr = 390
                label = 720
                continue
            nresc = nf
            if nfsav < nf:
                nfsav = nf
                label = 20
                continue
            if ntrits > 0:
                label = 60
                continue
            label = 210
            continue

        if label == 210:
            knew, alpha, cauchy = _altmov(n, npt, xpt, xopt, bmat, zmat, ndim, sl, su, kopt, knew, adelt, xnew, xalt,
                                          w, w[np_ - 1:], w[ndim:])
            for i in range(1, n + 1):
                d[i] = xnew[i] - xopt[i]
            label = 230
            continue

        if label == 230:
            for k in range(1, npt + 1):
                suma = zero
                sumb = zero
                sum_ = zero
                for j in range(1, n + 1):
                    suma = _fm(xpt[k, j], d[j], suma)
                    sumb = _fm(xpt[k, j], xopt[j], sumb)
                    sum_ = _fm(bmat[k, j], d[j], sum_)
                w[k] = suma * _fm(suma, half, sumb)
                vlag[k] = sum_
                w[npt + k] = suma
            beta = zero
            for jj in range(1, nptm + 1):
                sum_ = zero
                for k in range(1, npt + 1):
                    sum_ = _fm(zmat[k, jj], w[k], sum_)
                beta = _fm(-sum_, sum_, beta)
                for k in range(1, npt + 1):
                    vlag[k] = _fm(sum_, zmat[k, jj], vlag[k])
            dsq = zero
            bsum = zero
            dx = zero
            for j in range(1, n + 1):
                dsq = _fm(d[j], d[j], dsq)
                sum_ = zero
                for k in range(1, npt + 1):
                    sum_ = _fm(w[k], bmat[k, j], sum_)
                bsum = _fm(sum_, d[j], bsum)
                jp = npt + j
                for i in range(1, n + 1):
                    sum_ = _fm(bmat[jp, i], d[i], sum_)
                vlag[jp] = sum_
                bsum = _fm(sum_, d[j], bsum)
                dx = _fm(d[j], xopt[j], dx)
            beta = _fm(xoptsq + dx + dx + dsq * half, dsq, dx * dx) + beta - bsum
            vlag[kopt] = vlag[kopt] + one
            if ntrits == 0:
                denom = _fm(alpha, beta, vlag[knew] * vlag[knew])
                if denom < cauchy and cauchy > zero:
                    for i in range(1, n + 1):
                        xnew[i] = xalt[i]
                        d[i] = xnew[i] - xopt[i]
                    cauchy = zero
                    label = 230
                    continue
                if denom <= (vlag[knew] * vlag[knew]) * half:
                    if nf > nresc:
                        label = 190
                        continue
                    ierr = 320
                    label = 720
                    continue
            else:
                delsq = delta * delta
                scaden = zero
                biglsq = zero
                knew = 0
                for k in range(1, npt + 1):
                    if k == kopt:
                        continue
                    hdiag = zero
                    for jj in range(1, nptm + 1):
                        hdiag = _fm(zmat[k, jj], zmat[k, jj], hdiag)
                    den = _fm(beta, hdiag, vlag[k] * vlag[k])
                    distsq = zero
                    for j in range(1, n + 1):
                        t = xpt[k, j] - xopt[j]
                        distsq = _fm(t, t, distsq)
                    q = distsq / delsq
                    temp = max(one, q * q)
                    if temp * den > scaden:
                        scaden = temp * den
                        knew = k
                        denom = den
                    biglsq = max(biglsq, temp * (vlag[k] * vlag[k]))
                if scaden <= half * biglsq:
                    if nf > nresc:
                        label = 190
                        continue
                    ierr = 320
                    label = 720
                    continue
            label = 360
            continue

        if label == 360:
            for i in range(1, n + 1):
                x[i] = min(max(xl[i], xbase[i] + xnew[i]), xu[i])
                if xnew[i] == sl[i]:
                    x[i] = xl[i]
                if xnew[i] == su[i]:
                    x[i] = xu[i]
            if nf >= maxfun:
                ierr = 390
                label = 720
                continue
            nf = nf + 1
            f = _call(calfun, n, x)
            if ntrits == -1:
                fsave = f
                label = 720
                continue
            fopt = fval[kopt]
            vquad = zero
            ih = 0
            for j in range(1, n + 1):
                vquad = _fm(d[j], gopt[j], vquad)
                for i in range(1, j + 1):
                    ih += 1
                    temp = d[i] * d[j]
                    if i == j:
                        temp = half * temp
                    vquad = _fm(hq[ih], temp, vquad)
            for k in range(1, npt + 1):
                vquad = _fm(pq[k] * half, w[npt + k] * w[npt + k], vquad)
            diff = f - fopt - vquad
            diffc = diffb
            diffb = diffa
            diffa = abs(diff)
            if dnorm > rho:
                nfsav = nf
            if ntrits > 0:
                if vquad >= zero:
                    ierr = 430
                    label = 720
                    continue
                ratio = (f - fopt) / vquad
                if ratio <= tenth:
                    delta = min(half * delta, dnorm)
                elif ratio <= 0.7:
                    delta = max(half * delta, dnorm)
                else:
                    delta = max(half * delta, dnorm + dnorm)
                if delta <= 1.5 * rho:
                    delta = rho
                if f < fopt:
                    ksav = knew
                    densav = denom
                    delsq = delta * delta
                    scaden = zero
                    biglsq = zero
                    knew = 0
                    for k in range(1, npt + 1):
                        hdiag = zero
                        for jj in range(1, nptm + 1):
                            hdiag = _fm(zmat[k, jj], zmat[k, jj], hdiag)
                        den = _fm(beta, hdiag, vlag[k] * vlag[k])
                        distsq = zero
                        for j in range(1, n + 1):
                            t = xpt[k, j] - xnew[j]
                            distsq = _fm(t, t, distsq)
                        q = distsq / delsq
                        temp = max(one, q * q)
                        if temp * den > scaden:
                            scaden = temp * den
                            knew = k
                            denom = den
                        biglsq = max(biglsq, temp * (vlag[k] * vlag[k]))
                    if scaden <= half * biglsq:
                        knew = ksav
                        denom = densav
            _update(n, npt, bmat, zmat, ndim, vlag, beta, denom, knew, w)
            ih = 0
            pqold = pq[knew]
            pq[knew] = zero
            for i in range(1, n + 1):
                temp = pqold * xpt[knew, i]
                for j in range(1, i + 1):
                    ih += 1
                    hq[ih] = _fm(temp, xpt[knew, j], hq[ih])
            for jj in range(1, nptm + 1):
                temp = diff * zmat[knew, jj]
                for k in range(1, npt + 1):
                    pq[k] = _fm(temp, zmat[k, jj], pq[k])
            fval[knew] = f
            for i in range(1, n + 1):
                xpt[knew, i] = xnew[i]
                w[i] = bmat[knew, i]
            for k in range(1, npt + 1):
                suma = zero
                for jj in range(1, nptm + 1):
                    suma = _fm(zmat[knew, jj], zmat[k, jj], suma)
                sumb = zero
                for j in range(1, n + 1):
                    sumb = _fm(xpt[k, j], xopt[j], sumb)
                temp = suma * sumb
                for i in range(1, n + 1):
                    w[i] = _fm(temp, xpt[k, i], w[i])
            for i in range(1, n + 1):
                gopt[i] = _fm(diff, w[i], gopt[i])
            if f < fopt:
                kopt = knew
                xoptsq = zero
                ih = 0
                for j in range(1, n + 1):
                    xopt[j] = xnew[j]
                    xoptsq = _fm(xopt[j], xopt[j], xoptsq)
                    for i in range(1, j + 1):
                        ih += 1
                        if i < j:
                            gopt[j] = _fm(hq[ih], d[i], gopt[j])
                        gopt[i] = _fm(hq[ih], d[j], gopt[i])
                for k in range(1, npt + 1):
                    temp = zero
                    for j in range(1, n + 1):
                        temp = _fm(xpt[k, j], d[j], temp)
                    temp = pq[k] * temp
                    for i in range(1, n + 1):
                        gopt[i] = _fm(temp, xpt[k, i], gopt[i])
            if ntrits > 0:
                for k in range(1, npt + 1):
                    vlag[k] = fval[k] - fval[kopt]
                    w[k] = zero
                for j in range(1, nptm + 1):
                    sum_ = zero
                    for k in range(1, npt + 1):
                        sum_ = _fm(zmat[k, j], vlag[k], sum_)
                    for k in range(1, npt + 1):
                        w[k] = _fm(sum_, zmat[k, j], w[k])
                for k in range(1, npt + 1):
                    sum_ = zero
                    for j in range(1, n + 1):
                        sum_ = _fm(xpt[k, j], xopt[j], sum_)
                    w[k + npt] = w[k]
                    w[k] = sum_ * w[k]
                gqsq = zero
                gisq = zero
                for i in range(1, n + 1):
                    sum_ = zero
                    for k in range(1, npt + 1):
                        sum_ = _fm(xpt[k, i], w[k], _fm(bmat[k, i], vlag[k], sum_))
                    if xopt[i] == sl[i]:
                        t1, t2 = min(zero, gopt[i]), min(zero, sum_)
                        gqsq = _fm(t1, t1, gqsq)
                        gisq = _fm(t2, t2, gisq)
                    elif xopt[i] == su[i]:
                        t1, t2 = max(zero, gopt[i]), max(zero, sum_)
                        gqsq = _fm(t1, t1, gqsq)
                        gisq = _fm(t2, t2, gisq)
                    else:
                        gqsq = _fm(gopt[i], gopt[i], gqsq)
                        gisq = _fm(sum_, sum_, gisq)
                    vlag[npt + i] = sum_
                itest = itest + 1
                if gqsq < ten * gisq:
                    itest = 0
                if itest >= 3:
                    for i in range(1, max(npt, nh) + 1):
                        if i <= n:
                            gopt[i] = vlag[npt + i]
                        if i <= npt:
                            pq[i] = w[npt + i]
                        if i <= nh:
                            hq[i] = zero
                        itest = 0
            if ntrits == 0:
                label = 60
                continue
            if f <= _fm(vquad, tenth, fopt):
                label = 60
                continue
            distsq = max((two * delta) * (two * delta), (ten * rho) * (ten * rho))
            label = 650
            continue

        if label == 650:
            knew = 0
            for k in range(1, npt + 1):
                sum_ = zero
                for j in range(1, n + 1):
                    t = xpt[k, j] - xopt[j]
                    sum_ = _fm(t, t, sum_)
                if sum_ > distsq:
                    knew = k
                    distsq = sum_
            if knew > 0:
                dist = math.sqrt(distsq)
                if ntrits == -1:
                    delta = min(tenth * delta, half * dist)
                    if delta <= 1.5 * rho:
                        delta = rho
                ntrits = 0
                adelt = max(min(tenth * dist, delta), rho)
                dsq = adelt * adelt
                label = 90
                continue
            if ntrits == -1:
                label = 680
                continue
            if ratio > zero:
                label = 60
                continue
            if max(delta, dnorm) > rho:
                label = 60
                continue
            label = 680
            continue

        if label == 680:
            if rho > rhoend:
                delta = half * rho
                ratio = rho / rhoend
                if ratio <= 16.0:
                    rho = rhoend
                elif ratio <= 250.0:
                    rho = math.sqrt(ratio) * rhoend
                else:
                    rho = tenth * rho
                delta = max(delta, rho)
                ntrits = 0
                nfsav = nf
                label = 60
                continue
            if ntrits == -1:
                label = 360
                continue
            label = 720
            continue

        if label == 720:
            if fval[kopt] <= fsave:
                for i in range(1, n + 1):
                    x[i] = min(max(xl[i], xbase[i] + xopt[i]), xu[i])
                    if xopt[i] == sl[i]:
                        x[i] = xl[i]
                    if xopt[i] == su[i]:
                        x[i] = xu[i]
                f = fval[kopt]
            return nf, ierr

        raise RuntimeError("bobyqb: unknown label %r" % label)


# ----------------------------------------------------------------------------------------------------------------
# PRELIM
# ----------------------------------------------------------------------------------------------------------------
def _prelim(calfun, n, npt, x, xl, xu, rhobeg, maxfun, xbase, xpt, fval, gopt, hq, pq, bmat, zmat, ndim, sl, su):
    half, one, two, zero = 0.5, 1.0, 2.0, 0.0
    rhosq = rhobeg * rhobeg
    recip = one / rhosq
    np_ = n + 1
    for j in range(1, n + 1):
        xbase[j] = x[j]
        for k in range(1, npt + 1):
            xpt[k, j] = zero
        for i in range(1, ndim + 1):
            bmat[i, j] = zero
    for ih in range(1, (n * np_) // 2 + 1):
        hq[ih] = zero
    for k in range(1, npt + 1):
        pq[k] = zero
        for j in range(1, npt - np_ + 1):
            zmat[k, j] = zero
    nf = 0
    kopt = 0
    fbeg = zero
    stepa = stepb = zero
    ipt = jpt = 0
    while True:
        nfm = nf
        nfx = nf - n
        nf = nf + 1
        if nfm <= 2 * n:
            if 1 <= nfm <= n:
                stepa = rhobeg
                if su[nfm] == zero:
                    stepa = -stepa
                xpt[nf, nfm] = stepa
            elif nfm > n:
                stepa = xpt[nf - n, nfx]
                stepb = -rhobeg
                if sl[nfx] == zero:
                    stepb = min(two * rhobeg, su[nfx])
                if su[nfx] == zero:
                    stepb = max(-two * rhobeg, sl[nfx])
                xpt[nf, nfx] = stepb
        else:
            itemp = (nfm - np_) // n
            jpt = nfm - itemp * n - n
            ipt = jpt + itemp
            if ipt > n:
                itemp = jpt
                jpt = ipt - n
                ipt = itemp
            xpt[nf, ipt] = xpt[ipt + 1, ipt]
            xpt[nf, jpt] = xpt[jpt + 1, jpt]
        for j in range(1, n + 1):
            x[j] = min(max(xl[j], xbase[j] + xpt[nf, j]), xu[j])
            if xpt[nf, j] == sl[j]:
                x[j] = xl[j]
            if xpt[nf, j] == su[j]:
                x[j] = xu[j]
        f = _call(calfun, n, x)
        fval[nf] = f
        if nf == 1:
            fbeg = f
            kopt = 1
        elif f < fval[kopt]:
            kopt = nf
        if nf <= 2 * n + 1:
            if 2 <= nf <= n + 1:
                gopt[nfm] = (f - fbeg) / stepa
                if npt < nf + n:
                    bmat[1, nfm] = -one / stepa
                    bmat[nf, nfm] = one / stepa
                    bmat[npt + nfm, nfm] = -half * rhosq
            elif nf >= n + 2:
                ih = (nfx * (nfx + 1)) // 2
                temp = (f - fbeg) / stepb
                diff = stepb - stepa
                hq[ih] = two * (temp - gopt[nfx]) / diff
                gopt[nfx] = _fm(gopt[nfx], stepb, -(stepa * temp)) / diff
                if stepa * stepb < zero:
                    if f < fval[nf - n]:
                        fval[nf] = fval[nf - n]
                        fval[nf - n] = f
                        if kopt == nf:
                            kopt = nf - n
                        xpt[nf - n, nfx] = stepb
                        xpt[nf, nfx] = stepa
                bmat[1, nfx] = -(stepa + stepb) / (stepa * stepb)
                bmat[nf, nfx] = -half / xpt[nf - n, nfx]
                bmat[nf - n, nfx] = -bmat[1, nfx] - bmat[nf, nfx]
                zmat[1, nfx] = math.sqrt(two) / (stepa * stepb)
                zmat[nf, nfx] = math.sqrt(half) / rhosq
                zmat[nf - n, nfx] = -zmat[1, nfx] - zmat[nf, nfx]
        else:
            ih = (ipt * (ipt - 1)) // 2 + jpt
            zmat[1, nfx] = recip
            zmat[nf, nfx] = recip
            zmat[ipt + 1, nfx] = -recip
            zmat[jpt + 1, nfx] = -recip
            temp = xpt[nf, ipt] * xpt[nf, jpt]
            hq[ih] = (fbeg - fval[ipt + 1] - fval[jpt + 1] + f) / temp
        if not (nf < npt and nf < maxfun):
            return nf, kopt


# ----------------------------------------------------------------------------------------------------------------
# TRSBOX
# ----------------------------------------------------------------------------------------------------------------
def _trsbox(n, npt, xpt, xopt, gopt, hq, pq, sl, su, delta, xnew, d, gnew, xbdi, s, hs, hred):
    half, one, onemin, zero = 0.5, 1.0, -1.0, 0.0
    iterc = 0
    nact = 0
    for i in range(1, n + 1):
        xbdi[i] = zero
        if xopt[i] <= sl[i]:
            if gopt[i] >= zero:
                xbdi[i] = onemin
        elif xopt[i] >= su[i]:
            if gopt[i] <= zero:
                xbdi[i] = one
        if xbdi[i] != zero:
            nact = nact + 1
        d[i] = zero
        gnew[i] = gopt[i]
    delsq = delta * delta
    qred = zero
    crvmin = onemin
    beta = gredsq = stepsq = ds = shs = resid = blen = stplen = sdec = ggsav = zero
    dredsq = dredg = sredg = angbd = xsav = dhs = dhd = angt = sth = cth = rdprev = rdnext = zero
    itermax = itcsav = iact = 0
    label = 20
    while True:
        if label == 20:
            beta = zero
            label = 30
            continue
        if label == 30:
            stepsq = zero
            for i in range(1, n + 1):
                if xbdi[i] != zero:
                    s[i] = zero
                elif beta == zero:
                    s[i] = -gnew[i]
                else:
                    s[i] = _fm(beta, s[i], -gnew[i])
                stepsq = stepsq + s[i] * s[i]
            if stepsq == zero:
                label = 190
                continue
            if beta == zero:
                gredsq = stepsq
                itermax = iterc + n - nact
            if gredsq * delsq <= 1.0e-4 * qred * qred:
                label = 190
                continue
            label = 210
            continue
        if label == 50:
            resid = delsq
            ds = zero
            shs = zero
            for i in range(1, n + 1):
                if xbdi[i] == zero:
                    resid = _fm(-d[i], d[i], resid)
                    ds = _fm(s[i], d[i], ds)
                    shs = _fm(s[i], hs[i], shs)
            if resid <= zero:
                label = 90
                continue
            temp = math.sqrt(_fm(stepsq, resid, ds * ds))
            if ds < zero:
                blen = (temp - ds) / stepsq
            else:
                blen = resid / (temp + ds)
            stplen = blen
            if shs > zero:
                stplen = min(blen, gredsq / shs)
            iact = 0
            for i in range(1, n + 1):
                if s[i] != zero:
                    xsum = xopt[i] + d[i]
                    if s[i] > zero:
                        temp = (su[i] - xsum) / s[i]
                    else:
                        temp = (sl[i] - xsum) / s[i]
                    if temp < stplen:
                        stplen = temp
                        iact = i
            sdec = zero
            if stplen > zero:
                iterc = iterc + 1
                temp = shs / stepsq
                if iact == 0 and temp > zero:
                    crvmin = min(crvmin, temp)
                    if crvmin == onemin:
                        crvmin = temp
                ggsav = gredsq
                gredsq = zero
                for i in range(1, n + 1):
                    gnew[i] = _fm(stplen, hs[i], gnew[i])
                    if xbdi[i] == zero:
                        gredsq = _fm(gnew[i], gnew[i], gredsq)
                    d[i] = _fm(stplen, s[i], d[i])
                sdec = max(stplen * _fm(-(stplen * half), shs, ggsav), zero)
                qred = qred + sdec
            if iact > 0:
                nact = nact + 1
                xbdi[iact] = one
                if s[iact] < zero:
                    xbdi[iact] = onemin
                delsq = _fm(-d[iact], d[iact], delsq)
                if delsq <= zero:
                    label = 90
                    continue
                label = 20
                continue
            if stplen < blen:
                if iterc == itermax:
                    label = 190
                    continue
                if sdec <= 0.01 * qred:
                    label = 190
                    continue
                beta = gredsq / ggsav
                label = 30
                continue
            label = 90
            continue
        if label == 90:
            crvmin = zero
            label = 100
            continue
        if label == 100:
            if nact >= n - 1:
                label = 190
                continue
            dredsq = zero
            dredg = zero
            gredsq = zero
            for i in range(1, n + 1):
                if xbdi[i] == zero:
                    dredsq = _fm(d[i], d[i], dredsq)
                    dredg = _fm(d[i], gnew[i], dredg)
                    gredsq = _fm(gnew[i], gnew[i], gredsq)
                    s[i] = d[i]
                else:
                    s[i] = zero
            itcsav = iterc
            label = 210
            continue
        if label == 120:
            iterc = iterc + 1
            temp = _fm(dredsq, gredsq, -(dredg * dredg))
            if temp <= 1.0e-4 * qred * qred:
                label = 190
                continue
            temp = math.sqrt(temp)
            for i in range(1, n + 1):
                if xbdi[i] == zero:
                    s[i] = _fm(d[i], dredg, -(dredsq * gnew[i])) / temp
                else:
                    s[i] = zero
            sredg = -temp
            angbd = one
            iact = 0
            goto100 = False
            for i in range(1, n + 1):
                if xbdi[i] == zero:
                    tempa = xopt[i] + d[i] - sl[i]
                    tempb = su[i] - xopt[i] - d[i]
                    if tempa <= zero:
                        nact = nact + 1
                        xbdi[i] = onemin
                        goto100 = True
                        break
                    elif tempb <= zero:
                        nact = nact + 1
                        xbdi[i] = one
                        goto100 = True
                        break
                    ssq = _fm(d[i], d[i], s[i] * s[i])
                    t = xopt[i] - sl[i]
                    temp = _fm(-t, t, ssq)
                    if temp > zero:
                        temp = math.sqrt(temp) - s[i]
                        if angbd * temp > tempa:
                            angbd = tempa / temp
                            iact = i
                            xsav = onemin
                    t = su[i] - xopt[i]
                    temp = _fm(-t, t, ssq)
                    if temp > zero:
                        temp = math.sqrt(temp) + s[i]
                        if angbd * temp > tempb:
                            angbd = tempb / temp
                            iact = i
                            xsav = one
            if goto100:
                label = 100
                continue
            label = 210
            continue
        if label == 150:
            shs = zero
            dhs = zero
            dhd = zero
            for i in range(1, n + 1):
                if xbdi[i] == zero:
                    shs = _fm(s[i], hs[i], shs)
                    dhs = _fm(d[i], hs[i], dhs)
                    dhd = _fm(d[i], hred[i], dhd)
            redmax = zero
            isav = 0
            redsav = zero
            iu = int(_fm(angbd, 17.0, 3.1))
            for i in range(1, iu + 1):
                angt = angbd * float(i) / float(iu)
                sth = (angt + angt) / (one + angt * angt)
                temp = _fm(_fm(dhd, angt, -dhs) - dhs, angt, shs)
                rednew = _fm(-(sth * half), temp, _fm(dredg, angt, -sredg)) * sth
                if rednew > redmax:
                    redmax = rednew
                    isav = i
                    rdprev = redsav
                elif i == isav + 1:
                    rdnext = rednew
                redsav = rednew
            if isav == 0:
                label = 190
                continue
            if isav < iu:
                temp = (rdnext - rdprev) / (redmax + redmax - rdprev - rdnext)
                angt = _fm(temp, half, float(isav)) * angbd / float(iu)
            cth = (one - angt * angt) / (one + angt * angt)
            sth = (angt + angt) / (one + angt * angt)
            temp = _fm(_fm(dhd, angt, -dhs) - dhs, angt, shs)
            sdec = _fm(-(sth * half), temp, _fm(dredg, angt, -sredg)) * sth
            if sdec <= zero:
                label = 190
                continue
            dredg = zero
            gredsq = zero
            for i in range(1, n + 1):
                sthhs = sth * hs[i]
                gnew[i] = _fm(hred[i], cth - one, gnew[i]) + sthhs
                if xbdi[i] == zero:
                    d[i] = _fm(d[i], cth, sth * s[i])
                    dredg = _fm(d[i], gnew[i], dredg)
                    gredsq = _fm(gnew[i], gnew[i], gredsq)
                hred[i] = _fm(hred[i], cth, sthhs)
            qred = qred + sdec
            if iact > 0 and isav == iu:
                nact = nact + 1
                xbdi[iact] = xsav
                label = 100
                continue
            if sdec > 0.01 * qred:
                label = 120
                continue
            label = 190
            continue
        if label == 190:
            dsq = zero
            for i in range(1, n + 1):
                xnew[i] = max(min(xopt[i] + d[i], su[i]), sl[i])
                if xbdi[i] == onemin:
                    xnew[i] = sl[i]
                if xbdi[i] == one:
                    xnew[i] = su[i]
                d[i] = xnew[i] - xopt[i]
                dsq = _fm(d[i], d[i], dsq)
            return dsq, crvmin
        if label == 210:
            ih = 0
            for j in range(1, n + 1):
                hs[j] = zero
                for i in range(1, j + 1):
                    ih += 1
                    if i < j:
                        hs[j] = _fm(hq[ih], s[i], hs[j])
                    hs[i] = _fm(hq[ih], s[j], hs[i])
            for k in range(1, npt + 1):
                if pq[k] != zero:
                    temp = zero
                    for j in range(1, n + 1):
                        temp = _fm(xpt[k, j], s[j], temp)
                    temp = temp * pq[k]
                    for i in range(1, n + 1):
                        hs[i] = _fm(temp, xpt[k, i], hs[i])
            if crvmin != zero:
                label = 50
                continue
            if iterc > itcsav:
                label = 150
                continue
            for i in range(1, n + 1):
                hred[i] = hs[i]
            label = 120
            continue
        raise RuntimeError("trsbox: unknown label %r" % label)


# ----------------------------------------------------------------------------------------------------------------
# ALTMOV
# ----------------------------------------------------------------------------------------------------------------
def _altmov(n, npt, xpt, xopt, bmat, zmat, ndim, sl, su, kopt, knew, adelt, xnew, xalt, glag, hcol, w):
    """Returns (knew, alpha, cauchy); knew is unchanged (an input of the Fortran)."""
    half, one, zero = 0.5, 1.0, 0.0
    const = one + math.sqrt(2.0)
    for k in range(1, npt + 1):
        hcol[k] = zero
    for j in range(1, npt - n - 1 + 1):
        temp = zmat[knew, j]
        for k in range(1, npt + 1):
            hcol[k] = _fm(temp, zmat[k, j], hcol[k])
    alpha = hcol[knew]
    ha = half * alpha
    for i in range(1, n + 1):
        glag[i] = bmat[knew, i]
    for k in range(1, npt + 1):
        temp = zero
        for j in range(1, n + 1):
            temp = _fm(xpt[k, j], xopt[j], temp)
        temp = hcol[k] * temp
        for i in range(1, n + 1):
            glag[i] = _fm(temp, xpt[k, i], glag[i])
    presav = zero
    ksav = 0
    stpsav = zero
    ibdsav = 0
    for k in range(1, npt + 1):
        if k == kopt:
            continue
        dderiv = zero
        distsq = zero
        for i in range(1, n + 1):
            temp = xpt[k, i] - xopt[i]
            dderiv = _fm(glag[i], temp, dderiv)
            distsq = _fm(temp, temp, distsq)
        subd = adelt / math.sqrt(distsq)
        slbd = -subd
        ilbd = 0
        iubd = 0
        sumin = min(one, subd)
        for i in range(1, n + 1):
            temp = xpt[k, i] - xopt[i]
            if temp > zero:
                if slbd * temp < sl[i] - xopt[i]:
                    slbd = (sl[i] - xopt[i]) / temp
                    ilbd = -i
                if subd * temp > su[i] - xopt[i]:
                    subd = max(sumin, (su[i] - xopt[i]) / temp)
                    iubd = i
            elif temp < zero:
                if slbd * temp > su[i] - xopt[i]:
                    slbd = (su[i] - xopt[i]) / temp
                    ilbd = i
                if subd * temp < sl[i] - xopt[i]:
                    subd = max(sumin, (sl[i] - xopt[i]) / temp)
                    iubd = -i
        if k == knew:
            diff = dderiv - one
            step = slbd
            vlag = slbd * (dderiv - slbd * diff)
            isbd = ilbd
            temp = subd * (dderiv - subd * diff)
            if abs(temp) > abs(vlag):
                step = subd
                vlag = temp
                isbd = iubd
            tempd = half * dderiv
            tempa = tempd - diff * slbd
            tempb = tempd - diff * subd
            if tempa * tempb < zero:
                temp = tempd * tempd / diff
                if abs(temp) > abs(vlag):
                    step = tempd / diff
                    vlag = temp
                    isbd = 0
        else:
            step = slbd
            vlag = slbd * (one - slbd)
            isbd = ilbd
            temp = subd * (one - subd)
            if abs(temp) > abs(vlag):
                step = subd
                vlag = temp
                isbd = iubd
            if subd > half:
                if abs(vlag) < 0.25:
                    step = half
                    vlag = 0.25
                    isbd = 0
            vlag = vlag * dderiv
        temp = step * (one - step) * distsq
        vlag2 = vlag * vlag
        predsq = vlag2 * _fm(ha * temp, temp, vlag2)
        if predsq > presav:
            presav = predsq
            ksav = k
            stpsav = step
            ibdsav = isbd
    for i in range(1, n + 1):
        temp = _fm(xpt[ksav, i] - xopt[i], stpsav, xopt[i])
        xnew[i] = max(sl[i], min(su[i], temp))
    if ibdsav < 0:
        xnew[-ibdsav] = sl[-ibdsav]
    if ibdsav > 0:
        xnew[ibdsav] = su[ibdsav]
    bigstp = adelt + adelt
    iflag = 0
    csave = zero
    cauchy = zero
    step = zero
    while True:
        # label 100
        wfixsq = zero
        ggfree = zero
        for i in range(1, n + 1):
            w[i] = zero
            tempa = min(xopt[i] - sl[i], glag[i])
            tempb = max(xopt[i] - su[i], glag[i])
            if tempa > zero or tempb < zero:
                w[i] = bigstp
                ggfree = _fm(glag[i], glag[i], ggfree)
        if ggfree == zero:
            cauchy = zero
            return knew, alpha, cauchy
        # label 120
        while True:
            temp = adelt * adelt - wfixsq
            if temp > zero:
                wsqsav = wfixsq
                step = math.sqrt(temp / ggfree)
                ggfree = zero
                for i in range(1, n + 1):
                    if w[i] == bigstp:
                        temp = _fm(-step, glag[i], xopt[i])
                        if temp <= sl[i]:
                            w[i] = sl[i] - xopt[i]
                            wfixsq = _fm(w[i], w[i], wfixsq)
                        elif temp >= su[i]:
                            w[i] = su[i] - xopt[i]
                            wfixsq = _fm(w[i], w[i], wfixsq)
                        else:
                            ggfree = _fm(glag[i], glag[i], ggfree)
                if wfixsq > wsqsav and ggfree > zero:
                    continue
            break
        gw = zero
        for i in range(1, n + 1):
            if w[i] == bigstp:
                w[i] = -step * glag[i]
                xalt[i] = max(sl[i], min(su[i], xopt[i] + w[i]))
            elif w[i] == zero:
                xalt[i] = xopt[i]
            elif glag[i] > zero:
                xalt[i] = sl[i]
            else:
                xalt[i] = su[i]
            gw = _fm(glag[i], w[i], gw)
        curv = zero
        for k in range(1, npt + 1):
            temp = zero
            for j in range(1, n + 1):
                temp = _fm(xpt[k, j], w[j], temp)
            curv = _fm(hcol[k] * temp, temp, curv)
        if iflag == 1:
            curv = -curv
        if curv > -gw and curv < -const * gw:
            scale = -gw / curv
            for i in range(1, n + 1):
                temp = _fm(scale, w[i], xopt[i])
                xalt[i] = max(sl[i], min(su[i], temp))
            t = half * gw * scale
            cauchy = t * t
        elif iflag == 0 and not curv > -gw:
            t = gw + half * curv            # the one copy of this statement that minqa.so computes unfused
            cauchy = t * t
        else:
            t = _fm(curv, half, gw)
            cauchy = t * t
        if iflag == 0:
            for i in range(1, n + 1):
                glag[i] = -glag[i]
                w[n + i] = xalt[i]
            csave = cauchy
            iflag = 1
            continue
        if csave > cauchy:
            for i in range(1, n + 1):
                xalt[i] = w[n + i]
            cauchy = csave
        return knew, alpha, cauchy


# ----------------------------------------------------------------------------------------------------------------
# UPDATE
# ----------------------------------------------------------------------------------------------------------------
def _update(n, npt, bmat, zmat, ndim, vlag, beta, denom, knew, w):
    one, zero = 1.0, 0.0
    nptm = npt - n - 1
    ztest = zero
    for k in range(1, npt + 1):
        for j in range(1, nptm + 1):
            ztest = max(ztest, abs(zmat[k, j]))
    ztest = 1.0e-20 * ztest
    for j in range(2, nptm + 1):
        if abs(zmat[knew, j]) > ztest:
            temp = math.sqrt(_fm(zmat[knew, 1], zmat[knew, 1], zmat[knew, j] * zmat[knew, j]))
            tempa = zmat[knew, 1] / temp
            tempb = zmat[knew, j] / temp
            for i in range(1, npt + 1):
                temp = _fm(tempa, zmat[i, 1], tempb * zmat[i, j])
                zmat[i, j] = _fm(tempa, zmat[i, j], -(tempb * zmat[i, 1]))
                zmat[i, 1] = temp
        zmat[knew, j] = zero
    for i in range(1, npt + 1):
        w[i] = zmat[knew, 1] * zmat[i, 1]
    alpha = w[knew]
    tau = vlag[knew]
    vlag[knew] = vlag[knew] - one
    temp = math.sqrt(denom)
    tempb = zmat[knew, 1] / temp
    tempa = tau / temp
    for i in range(1, npt + 1):
        zmat[i, 1] = _fm(tempa, zmat[i, 1], -(tempb * vlag[i]))
    for j in range(1, n + 1):
        jp = npt + j
        w[jp] = bmat[knew, j]
        tempa = _fm(alpha, vlag[jp], -(tau * w[jp])) / denom
        tempb = _fm(-w[jp], beta, -(tau * vlag[jp])) / denom
        for i in range(1, jp + 1):
            bmat[i, j] = _fm(tempb, w[i], _fm(tempa, vlag[i], bmat[i, j]))
            if i > npt:
                bmat[jp, i - npt] = bmat[i, j]


# ----------------------------------------------------------------------------------------------------------------
# RESCUE
# ----------------------------------------------------------------------------------------------------------------
def _rescue(calfun, n, npt, xl, xu, maxfun, xbase, xpt, fval, xopt, gopt, hq, pq, bmat, zmat, ndim, sl, su, nf,
            delta, kopt, vlag, ptsaux_w, ptsid, w):
    """ptsaux_w: the view of W whose first 2 N elements hold PTSAUX(2,N) (column-major, as the Fortran)."""
    half, one, zero = 0.5, 1.0, 0.0
    np_ = n + 1
    sfrac = half / float(np_)
    nptm = npt - np_

    def pa(r, j):                      # PTSAUX(r, j), r = 1 or 2
        return ptsaux_w[2 * (j - 1) + r]

    def set_pa(r, j, v):
        ptsaux_w[2 * (j - 1) + r] = v

    sumpq = zero
    winc = zero
    for k in range(1, npt + 1):
        distsq = zero
        for j in range(1, n + 1):
            xpt[k, j] = xpt[k, j] - xopt[j]
            distsq = _fm(xpt[k, j], xpt[k, j], distsq)
        sumpq = sumpq + pq[k]
        w[ndim + k] = distsq
        winc = max(winc, distsq)
        for j in range(1, nptm + 1):
            zmat[k, j] = zero
    ih = 0
    for j in range(1, n + 1):
        w[j] = half * sumpq * xopt[j]
        for k in range(1, npt + 1):
            w[j] = _fm(pq[k], xpt[k, j], w[j])
        for i in range(1, j + 1):
            ih += 1
            hq[ih] = _fm(w[j], xopt[i], _fm(w[i], xopt[j], hq[ih]))
    for j in range(1, n + 1):
        xbase[j] = xbase[j] + xopt[j]
        sl[j] = sl[j] - xopt[j]
        su[j] = su[j] - xopt[j]
        xopt[j] = zero
        set_pa(1, j, min(delta, su[j]))
        set_pa(2, j, max(-delta, sl[j]))
        if pa(1, j) + pa(2, j) < zero:
            temp = pa(1, j)
            set_pa(1, j, pa(2, j))
            set_pa(2, j, temp)
        if abs(pa(2, j)) < half * abs(pa(1, j)):
            set_pa(2, j, half * pa(1, j))
        for i in range(1, ndim + 1):
            bmat[i, j] = zero
    fbase = fval[kopt]
    ptsid[1] = sfrac
    for j in range(1, n + 1):
        jp = j + 1
        jpn = jp + n
        ptsid[jp] = float(j) + sfrac
        if jpn <= npt:
            ptsid[jpn] = float(j) / float(np_) + sfrac
            temp = one / (pa(1, j) - pa(2, j))
            bmat[jp, j] = -temp + one / pa(1, j)
            bmat[jpn, j] = temp + one / pa(2, j)
            bmat[1, j] = -bmat[jp, j] - bmat[jpn, j]
            zmat[1, j] = math.sqrt(2.0) / abs(pa(1, j) * pa(2, j))
            zmat[jp, j] = zmat[1, j] * pa(2, j) * temp
            zmat[jpn, j] = -zmat[1, j] * pa(1, j) * temp
        else:
            bmat[1, j] = -one / pa(1, j)
            bmat[jp, j] = one / pa(1, j)
            bmat[j + npt, j] = -(half * (pa(1, j) * pa(1, j)))
    if npt >= n + np_:
        for k in range(2 * np_, npt + 1):
            iw = int((float(k - np_) - half) / float(n))
            ip = k - np_ - iw * n
            iq = ip + iw
            if iq > n:
                iq = iq - n
            ptsid[k] = float(ip) + float(iq) / float(np_) + sfrac
            temp = one / (pa(1, ip) * pa(1, iq))
            zmat[1, k - np_] = temp
            zmat[ip + 1, k - np_] = -temp
            zmat[iq + 1, k - np_] = -temp
            zmat[k, k - np_] = temp
    nrem = npt
    kold = 1
    knew = kopt
    beta = denom = zero
    label = 80
    while True:
        if label == 80:
            for j in range(1, n + 1):
                temp = bmat[kold, j]
                bmat[kold, j] = bmat[knew, j]
                bmat[knew, j] = temp
            for j in range(1, nptm + 1):
                temp = zmat[kold, j]
                zmat[kold, j] = zmat[knew, j]
                zmat[knew, j] = temp
            ptsid[kold] = ptsid[knew]
            ptsid[knew] = zero
            w[ndim + knew] = zero
            nrem = nrem - 1
            if knew != kopt:
                temp = vlag[kold]
                vlag[kold] = vlag[knew]
                vlag[knew] = temp
                _update(n, npt, bmat, zmat, ndim, vlag, beta, denom, knew, w)
                if nrem == 0:
                    return nf, kopt
                for k in range(1, npt + 1):
                    w[ndim + k] = abs(w[ndim + k])
            label = 120
            continue
        if label == 120:
            dsqmin = zero
            for k in range(1, npt + 1):
                if w[ndim + k] > zero:
                    if dsqmin == zero or w[ndim + k] < dsqmin:
                        knew = k
                        dsqmin = w[ndim + k]
            if dsqmin == zero:
                label = 260
                continue
            for j in range(1, n + 1):
                w[npt + j] = xpt[knew, j]
            for k in range(1, npt + 1):
                sum_ = zero
                if k == kopt:
                    pass
                elif ptsid[k] == zero:
                    for j in range(1, n + 1):
                        sum_ = _fm(w[npt + j], xpt[k, j], sum_)
                else:
                    ip = int(ptsid[k])
                    if ip > 0:
                        sum_ = w[npt + ip] * pa(1, ip)
                    iq = int(_fm(float(np_), ptsid[k], -float(ip * np_)))
                    if iq > 0:
                        iw = 1
                        if ip == 0:
                            iw = 2
                        sum_ = _fm(w[npt + iq], pa(iw, iq), sum_)
                w[k] = half * sum_ * sum_
            for k in range(1, npt + 1):
                sum_ = zero
                for j in range(1, n + 1):
                    sum_ = _fm(bmat[k, j], w[npt + j], sum_)
                vlag[k] = sum_
            beta = zero
            for j in range(1, nptm + 1):
                sum_ = zero
                for k in range(1, npt + 1):
                    sum_ = _fm(zmat[k, j], w[k], sum_)
                beta = _fm(-sum_, sum_, beta)
                for k in range(1, npt + 1):
                    vlag[k] = _fm(sum_, zmat[k, j], vlag[k])
            bsum = zero
            distsq = zero
            for j in range(1, n + 1):
                sum_ = zero
                for k in range(1, npt + 1):
                    sum_ = _fm(bmat[k, j], w[k], sum_)
                jp = j + npt
                bsum = bsum + sum_ * w[jp]          # not contracted in minqa.so
                for ip in range(npt + 1, ndim + 1):
                    sum_ = _fm(bmat[ip, j], w[ip], sum_)
                bsum = bsum + sum_ * w[jp]          # not contracted in minqa.so
                vlag[jp] = sum_
                distsq = _fm(xpt[knew, j], xpt[knew, j], distsq)
            beta = half * distsq * distsq + beta - bsum
            vlag[kopt] = vlag[kopt] + one
            denom = zero
            vlmxsq = zero
            for k in range(1, npt + 1):
                if ptsid[k] != zero:
                    hdiag = zero
                    for j in range(1, nptm + 1):
                        hdiag = _fm(zmat[k, j], zmat[k, j], hdiag)
                    den = _fm(beta, hdiag, vlag[k] * vlag[k])
                    if den > denom:
                        kold = k
                        denom = den
                vlmxsq = max(vlmxsq, vlag[k] * vlag[k])
            if denom <= 1.0e-2 * vlmxsq:
                w[ndim + knew] = -w[ndim + knew] - winc
                label = 120
                continue
            label = 80
            continue
        if label == 260:
            for kpt in range(1, npt + 1):
                if ptsid[kpt] == zero:
                    continue
                if nf >= maxfun:
                    return -1, kopt
                ih = 0
                for j in range(1, n + 1):
                    w[j] = xpt[kpt, j]
                    xpt[kpt, j] = zero
                    temp = pq[kpt] * w[j]
                    for i in range(1, j + 1):
                        ih += 1
                        hq[ih] = _fm(temp, w[i], hq[ih])
                pq[kpt] = zero
                ip = int(ptsid[kpt])
                iq = int(_fm(float(np_), ptsid[kpt], -float(ip * np_)))
                xp = xq = zero
                ihp = 0
                if ip > 0:
                    xp = pa(1, ip)
                    xpt[kpt, ip] = xp
                if iq > 0:
                    xq = pa(1, iq)
                    if ip == 0:
                        xq = pa(2, iq)
                    xpt[kpt, iq] = xq
                vquad = fbase
                if ip > 0:
                    ihp = (ip + ip * ip) // 2
                    vquad = _fm(xp, _fm(xp * half, hq[ihp], gopt[ip]), vquad)
                if iq > 0:
                    ihq = (iq + iq * iq) // 2
                    vquad = _fm(xq, _fm(xq * half, hq[ihq], gopt[iq]), vquad)
                    if ip > 0:
                        iw = max(ihp, ihq) - abs(ip - iq)
                        vquad = _fm(xp * xq, hq[iw], vquad)
                for k in range(1, npt + 1):
                    temp = zero
                    if ip > 0:
                        temp = _fm(xp, xpt[k, ip], temp)
                    if iq > 0:
                        temp = _fm(xq, xpt[k, iq], temp)
                    vquad = _fm(half * pq[k] * temp, temp, vquad)
                for i in range(1, n + 1):
                    w[i] = min(max(xl[i], xbase[i] + xpt[kpt, i]), xu[i])
                    if xpt[kpt, i] == sl[i]:
                        w[i] = xl[i]
                    if xpt[kpt, i] == su[i]:
                        w[i] = xu[i]
                nf = nf + 1
                f = _call(calfun, n, w)
                fval[kpt] = f
                if f < fval[kopt]:
                    kopt = kpt
                diff = f - vquad
                for i in range(1, n + 1):
                    gopt[i] = _fm(diff, bmat[kpt, i], gopt[i])
                for k in range(1, npt + 1):
                    sum_ = zero
                    for j in range(1, nptm + 1):
                        sum_ = _fm(zmat[k, j], zmat[kpt, j], sum_)
                    temp = diff * sum_
                    if ptsid[k] == zero:
                        pq[k] = pq[k] + temp
                    else:
                        ip = int(ptsid[k])
                        iq = int(_fm(float(np_), ptsid[k], -float(ip * np_)))
                        ihq = (iq * iq + iq) // 2
                        if ip == 0:
                            hq[ihq] = _fm(temp, pa(2, iq) * pa(2, iq), hq[ihq])
                        else:
                            ihp = (ip * ip + ip) // 2
                            hq[ihp] = _fm(temp, pa(1, ip) * pa(1, ip), hq[ihp])
                            if iq > 0:
                                hq[ihq] = _fm(temp, pa(1, iq) * pa(1, iq), hq[ihq])
                                iw = max(ihp, ihq) - abs(iq - ip)
                                hq[iw] = _fm(temp * pa(1, ip), pa(1, iq), hq[iw])
                ptsid[kpt] = zero
            return nf, kopt
        raise RuntimeError("rescue: unknown label %r" % label)


# ----------------------------------------------------------------------------------------------------------------
# minqa::bobyqa (R level) and minqa:::commonArgs
# ----------------------------------------------------------------------------------------------------------------
_MSG = {0: "Normal exit from bobyqa",
        1: "bobyqa -- maximum number of function evaluations exceeded",
        2: "bobyqa -- NPT is not in the required interval",
        3: "bobyqa -- a trust region step failed to reduce q",
        4: "bobyqa -- one of the box constraint ranges is too small (< 2*RHOBEG)",
        5: "bobyqa detected too much cancellation in denominator"}
_IERR = {0: 0, 390: 1, 10: 2, 430: 3, 20: 4, 320: 5}


def minqa_bobyqa(fn, par, lower=-np.inf, upper=np.inf, npt=None, rhobeg=None, rhoend=None, maxfun=10000):
    """minqa::bobyqa(par, fn, lower, upper, control = list(npt, rhobeg, rhoend, maxfun)), iprint = 0.

    As in R, fn is called once at par before the search (the check of the objective) and once at the final
    point after it (the returned fval); feval counts only the calls of the Fortran code.
    Returns dict(par, fval, feval, ierr, msg)."""
    par = np.array(par, dtype=float).ravel()
    n = len(par)
    fn(par.copy())                                          # checkObj <- fn1(par)
    lower = np.broadcast_to(np.asarray(lower, float), (n,)).copy()
    upper = np.broadcast_to(np.asarray(upper, float), (n,)).copy()
    if npt is None:
        npt = min(n + 2, 2 * n)
    npt = int(max(n + 2, min(npt, ((n + 1) * (n + 2)) // 2)))
    if rhobeg is None:
        rhobeg = min(0.95, 0.2 * float(np.max(np.abs(par))))
    if rhoend is None:
        rhoend = 1e-6 * rhobeg
    if not (0 < rhoend <= rhobeg):
        raise ValueError("0 < ctrl$rhoend && ctrl$rhoend <= ctrl$rhobeg is not TRUE")
    if not np.all(lower < upper):
        raise ValueError("all(lower < upper) is not TRUE")
    if np.any((par < lower) | (par > upper)):
        raise ValueError("Starting values violate bounds")
    rng = upper - lower
    if np.any(rng < 2 * rhobeg):
        rhobeg = 0.2 * float(np.min(rng))
    if np.all(np.isfinite(upper)) and np.all(np.isfinite(lower)):
        i = rng < rhobeg
        par[i] = lower[i] + rhobeg
        i = rng < rhobeg
        par[i] = upper[i] - rhobeg
    x = np.concatenate([[0.0], par])
    xl = np.concatenate([[0.0], lower])
    xu = np.concatenate([[0.0], upper])
    nf, ierr = bobyqa(fn, n, npt, x, xl, xu, float(rhobeg), float(rhoend), int(maxfun))
    xf = x[1:].copy()
    fval = float(fn(xf.copy()))
    code = _IERR.get(ierr, ierr)
    return dict(par=xf, fval=fval, feval=nf, ierr=code, msg=_MSG.get(code, ""))
