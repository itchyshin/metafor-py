"""Pure-Python translation of the PORT routine DRMNF (R's nlminb without bounds and without a gradient).

Credits and sources
-------------------
* David M. Gay, PORT mathematical subroutine library, AT&T Bell Laboratories. The routines translated
  here (DRMNF, DRMNG, DA7SST, DPARCK, DS7GRD, DD7DOG, DL7UPD, DW7ZBF, DV7DFL and the small DL7*
  and DV7* kernels) are his. Reference: Gay, D. M. (1990), Usage Summary for Selected Optimization
  Routines, Computing Science Technical Report 153 (CSTR 153), AT&T Bell Laboratories.
* The Fortran text comes from the netlib PORT source as shipped in R 4.6.0 (src/library/stats/src/portsrc.f).
* The R interface of nlminb() is by Douglas Bates and Deepayan Sarkar (src/library/stats/R/nlminb.R).
* The C glue (Rf_divset, the nlminb call loop, the BLAS-backed dd7tpr and dv2nrm) is by the R Core Team
  (src/library/stats/src/port.c).

LICENCE: the licence terms of the original PORT code are unresolved pending the owner.
The netlib PORT readme calls these routines publicly available but states no copying terms
(see NOTICE and PROVENANCE.md, section "nlminb").

Target of bitwise agreement
---------------------------
arm64 R 4.6.0 (Apple clang and gfortran, which contract a*b+c into one fused multiply-add) linked to the
REFERENCE BLAS (libRblas.0.dylib). The two BLAS entry points used by PORT in R are ddot and dnrm2;
they are written here in the operation order of the reference BLAS (LAPACK 3.12 dnrm2). With Apple's
vecLib BLAS the last bits of ddot and dnrm2 differ, so no pure translation can match that BLAS.
Where the compiled code fuses a multiply and an add, a fused multiply-add is used at the same place
(read from the disassembly of stats.so): math.fma on Python 3.13 or later, and otherwise the exact
fallback in _fma.py (computed with fractions.Fraction and rounded once), which gives the same bits.

Conventions: arrays are numpy float64 (or int32 for iv), 0-based; Fortran subscripts are shifted by one
inside the code (v[F - 1] is V(F)). Numpy scalars give IEEE results for division by zero and overflow,
as the compiled code does. Reverse communication and the goto structure of the Fortran are kept with
explicit label variables, so the code can be compared with portsrc.f line by line.
"""
import math
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np

from ._fma import fma as _fma_impl

_F = np.float64
_INF = _F(np.inf)
_NAN = _F(np.nan)
_fma = _fma_impl


# ---------------------------------------------------------------------------------------------
# floating point helpers
# ---------------------------------------------------------------------------------------------
def fma(a, b, c):
    """a*b+c with one rounding, as an arm64 fmadd; IEEE special cases instead of Python exceptions."""
    try:
        return _F(_fma(a, b, c))
    except ValueError:        # invalid operation: inf*0 or inf-inf, hardware gives NaN
        return _NAN
    except OverflowError:     # finite inputs, result beyond the double range: hardware gives +-inf
        return _F(a) * _F(b) + _F(c)


def sqrt(x):
    return np.sqrt(_F(x))


def fmaxnm(a, b):
    """FMAXNM (what gfortran emits for DMAX1 on arm64): a NaN operand is ignored."""
    if a != a:
        return _F(b)
    if b != b:
        return _F(a)
    if a == b:
        return _F(a) if not math.copysign(1.0, a) < 0 else _F(b)
    return _F(a) if a > b else _F(b)


def dpow(a, b):
    """C pow()."""
    try:
        return _F(math.pow(a, b))
    except ValueError:
        return _NAN
    except OverflowError:
        return _INF


# machine constants (DR7MDC through D1MACH) ----------------------------------------------------
_BIG = float(np.finfo(np.float64).max)
_ETA = float(np.finfo(np.float64).tiny)
_MACHEP = float(np.finfo(np.float64).eps)


def dr7mdc(k):
    if k == 1:
        return _ETA
    if k == 2:
        return math.sqrt(256.0 * _ETA) / 16.0
    if k == 3:
        return _MACHEP
    if k == 4:
        return math.sqrt(_MACHEP)
    if k == 5:
        return math.sqrt(_BIG / 256.0) * 16.0
    return _BIG


# ---------------------------------------------------------------------------------------------
# small kernels (R maps DD7TPR and DV2NRM to the BLAS routines ddot and dnrm2)
# ---------------------------------------------------------------------------------------------
def dd7tpr(p, x, y):
    t = _F(0.0)
    for i in range(p):
        t = fma(x[i], y[i], t)
    return t


def dv2nrm(n, x):
    """dnrm2 of the reference BLAS (LAPACK 3.10 and later, Blue's algorithm with three accumulators)."""
    tsml, tbig = 2.0 ** -511, 2.0 ** 486
    ssml, sbig = 2.0 ** 537, 2.0 ** -538
    if n <= 0:
        return _F(0.0)
    notbig = True
    asml = amed = abig = _F(0.0)
    for i in range(n):
        ax = abs(x[i])
        if ax > tbig:
            y = ax * sbig
            abig = fma(y, y, abig)
            notbig = False
        elif ax < tsml:
            if notbig:
                y = ax * ssml
                asml = fma(y, y, asml)
        else:
            amed = fma(x[i], x[i], amed)   # the compiler squares x, not abs(x): the sign of a NaN survives
    if abig > 0.0:
        if amed > 0.0 or amed != amed:
            abig = abig + (amed * sbig) * sbig
        scl = 1.0 / sbig
        sumsq = abig
    elif asml > 0.0:
        if amed > 0.0 or amed != amed:
            amed = sqrt(amed)
            asml = sqrt(asml) / ssml
            if asml > amed:
                ymin, ymax = amed, asml
            else:
                ymin, ymax = asml, amed
            scl = 1.0
            sumsq = ymax * ymax * (1.0 + (ymin / ymax) * (ymin / ymax))
        else:
            scl = 1.0 / ssml
            sumsq = asml
    else:
        scl = 1.0
        sumsq = amed
    return scl * sqrt(sumsq)


def dv7scp(n, dest, c):
    for i in range(n):
        dest[i] = c


def dv7cpy(n, dest, src):
    if n:
        dest[:n] = src[:n].copy()      # memmove


def dv2axy(n, w, a, x, y):
    for i in range(n):
        w[i] = fma(a, x[i], y[i])      # C loop in the R sources, compiled with a fused multiply-add


def dv7vmp(n, x, y, z, k):
    if k < 0:
        for i in range(n):
            x[i] = y[i] / z[i]
    else:
        for i in range(n):
            x[i] = y[i] * z[i]


def dl7tvm(n, x, l, y):
    """X = L**T * Y, L lower triangular stored by rows."""
    i0 = 0
    for i in range(1, n + 1):
        yi = y[i - 1]
        x[i - 1] = 0.0
        for j in range(1, i + 1):
            ij = i0 + j
            x[j - 1] = fma(yi, l[ij - 1], x[j - 1])
        i0 = i0 + i


def dl7itv(n, x, l, y):
    """Solve L**T * X = Y."""
    for i in range(1, n + 1):
        x[i - 1] = y[i - 1]
    np1 = n + 1
    i0 = n * (n + 1) // 2
    for ii in range(1, n + 1):
        i = np1 - ii
        xi = x[i - 1] / l[i0 - 1]
        x[i - 1] = xi
        if i <= 1:
            return
        i0 = i0 - i
        if xi == 0.0:
            continue
        im1 = i - 1
        for j in range(1, im1 + 1):
            ij = i0 + j
            x[j - 1] = fma(-xi, l[ij - 1], x[j - 1])


def dl7ivm(n, x, l, y):
    """Solve L * X = Y."""
    k = 1
    while k <= n:
        if y[k - 1] != 0.0:
            break
        x[k - 1] = 0.0
        k += 1
    else:
        return
    j = k * (k + 1) // 2
    x[k - 1] = y[k - 1] / l[j - 1]
    if k >= n:
        return
    k = k + 1
    for i in range(k, n + 1):
        t = dd7tpr(i - 1, l[j:], x)
        j = j + i
        x[i - 1] = (y[i - 1] - t) / l[j - 1]


def dl7vml(n, x, l, y):
    """X = L * Y."""
    np1 = n + 1
    i0 = n * (n + 1) // 2
    for ii in range(1, n + 1):
        i = np1 - ii
        i0 = i0 - i
        t = _F(0.0)
        for j in range(1, i + 1):
            ij = i0 + j
            t = fma(l[ij - 1], y[j - 1], t)
        x[i - 1] = t


def drldst(p, d, x, x0):
    emax = _F(0.0)
    xmax = _F(0.0)
    for i in range(p):
        t = abs(d[i] * (x[i] - x0[i]))
        if emax < t:
            emax = t
        t = d[i] * (abs(x[i]) + abs(x0[i]))
        if xmax < t:
            xmax = t
    r = _F(0.0)
    if xmax > 0.0:
        r = emax / xmax
    return r


# ---------------------------------------------------------------------------------------------
# DD7DOG: double dogleg step
# ---------------------------------------------------------------------------------------------
BIAS, DGNORM, DSTNRM, DST0, GRDFAC, GTHG, GTSTEP, NREDUC, NWTFAC, PREDUC, RADIUS, STPPAR = (
    43, 1, 2, 3, 45, 44, 4, 6, 46, 7, 8, 5)


def dd7dog(dig, lv, n, nwtstp, step, v):
    HALF, ONE, TWO, ZERO = 0.5, 1.0, 2.0, 0.0

    def V(k):
        return v[k - 1]

    nwtnrm = V(DST0)
    rlambd = ONE
    if nwtnrm > ZERO:
        rlambd = V(RADIUS) / nwtnrm
    gnorm = V(DGNORM)
    ghinvg = TWO * V(NREDUC)
    v[GRDFAC - 1] = ZERO
    v[NWTFAC - 1] = ZERO
    if not (rlambd < ONE):
        v[STPPAR - 1] = ZERO
        v[DSTNRM - 1] = nwtnrm
        v[GTSTEP - 1] = -ghinvg
        v[PREDUC - 1] = V(NREDUC)
        v[NWTFAC - 1] = -ONE
        for i in range(n):
            step[i] = -nwtstp[i]
        return 1
    v[DSTNRM - 1] = V(RADIUS)
    cfact = (gnorm / V(GTHG))
    cfact = cfact * cfact
    cnorm = gnorm * cfact
    relax = fma(-V(BIAS), ONE - gnorm * cnorm / ghinvg, ONE)
    if not (rlambd < relax):
        v[STPPAR - 1] = ONE - (rlambd - relax) / (ONE - relax)
        t = -rlambd
        v[GTSTEP - 1] = t * ghinvg
        v[PREDUC - 1] = rlambd * fma(-HALF, rlambd, ONE) * ghinvg
        v[NWTFAC - 1] = t
        for i in range(n):
            step[i] = t * nwtstp[i]
        return 2
    if not (cnorm < V(RADIUS)):
        t = -V(RADIUS) / gnorm
        v[GRDFAC - 1] = t
        v[STPPAR - 1] = ONE + cnorm / V(RADIUS)
        v[GTSTEP - 1] = -V(RADIUS) * gnorm
        q = V(GTHG) / gnorm
        q = q * q
        v[PREDUC - 1] = V(RADIUS) * fma(-(HALF * V(RADIUS)), q, gnorm)
        for i in range(n):
            step[i] = t * dig[i]
        return 3
    ctrnwt = cfact * relax * ghinvg / gnorm
    cf2 = cfact * cfact
    t1 = fma(-gnorm, cf2, ctrnwt)
    t2 = fma(-gnorm, cf2, V(RADIUS) * (V(RADIUS) / gnorm))
    t = relax * nwtnrm
    femnsq = fma(t / gnorm, t, -ctrnwt) - t1
    t = t2 / (t1 + sqrt(fma(t1, t1, femnsq * t2)))
    t1 = (t - ONE) * cfact
    v[GRDFAC - 1] = t1
    t2 = -t * relax
    v[NWTFAC - 1] = t2
    v[STPPAR - 1] = TWO - t
    v[GTSTEP - 1] = fma(t1, gnorm * gnorm, t2 * ghinvg)
    a = (t1 * gnorm)
    b = fma(HALF, t2, ONE)
    c = (t2 * b) * ghinvg
    g1 = V(GTHG) * t1
    p = fma(-a, (t2 + ONE) * gnorm, -c)
    v[PREDUC - 1] = fma(-(g1 * g1), HALF, p)
    for i in range(n):
        step[i] = fma(t1, dig[i], t2 * nwtstp[i])
    return 4


# ---------------------------------------------------------------------------------------------
# DL7UPD: secant update of a Cholesky factor
# ---------------------------------------------------------------------------------------------
def dl7upd(beta, gamma, l, lam, lplus, n, w, z):
    ONE, ZERO = 1.0, 0.0
    nu = _F(ONE)
    eta = _F(ZERO)
    if n > 1:
        nm1 = n - 1
        s = _F(ZERO)
        for i in range(1, nm1 + 1):
            j = n - i
            s = fma(w[j], w[j], s)
            lam[j - 1] = s
        for j in range(1, nm1 + 1):
            wj = w[j - 1]
            a = fma(z[j - 1], nu, -(eta * wj))
            theta = fma(a, wj, ONE)
            s = a * lam[j - 1]
            lj = sqrt(fma(theta, theta, a * s))
            if theta > ZERO:
                lj = -lj
            lam[j - 1] = lj
            b = fma(theta, wj, s)
            gamma[j - 1] = b * nu / lj
            beta[j - 1] = fma(-b, eta, a) / lj
            nu = -nu / lj
            eta = -(eta + (a * a) / (theta - lj)) / lj
    lam[n - 1] = fma(fma(z[n - 1], nu, -(eta * w[n - 1])), w[n - 1], ONE)
    np1 = n + 1
    jj = n * (n + 1) // 2
    for k in range(1, n + 1):
        j = np1 - k
        lj = lam[j - 1]
        ljj = l[jj - 1]
        lplus[jj - 1] = lj * ljj
        wj = w[j - 1]
        w[j - 1] = ljj * wj
        zj = z[j - 1]
        z[j - 1] = ljj * zj
        if k != 1:
            bj = beta[j - 1]
            gj = gamma[j - 1]
            ij = jj + j
            jp1 = j + 1
            for i in range(jp1, n + 1):
                lij = l[ij - 1]
                lplus[ij - 1] = fma(gj, z[i - 1], fma(lj, lij, bj * w[i - 1]))
                w[i - 1] = fma(lij, wj, w[i - 1])
                z[i - 1] = fma(lij, zj, z[i - 1])
                ij = ij + i
        jj = jj - j


# ---------------------------------------------------------------------------------------------
# DW7ZBF
# ---------------------------------------------------------------------------------------------
def dw7zbf(l, n, s, w, y, z):
    EPS, ONE = 0.1, 1.0
    dl7tvm(n, w, l, s)
    shs = dd7tpr(n, w, w)
    ys = dd7tpr(n, y, s)
    if not (ys >= EPS * shs):
        theta = (ONE - EPS) * shs / (shs - ys)
        epsrt = math.sqrt(EPS)
        cy = theta / (shs * epsrt)
        cs = (ONE + (theta - ONE) / epsrt) / shs
    else:
        cy = ONE / (sqrt(ys) * sqrt(shs))
        cs = ONE / shs
    dl7ivm(n, z, l, y)
    for i in range(n):
        z[i] = fma(z[i], cy, -(cs * w[i]))


# ---------------------------------------------------------------------------------------------
# DV7DFL: default values of v
# ---------------------------------------------------------------------------------------------
def dv7dfl(alg, lv, v):
    AFCTOL, BIAS_, COSMIN, DECFAC, DELTA0, DFAC, DINIT, DLTFDC = 31, 43, 47, 22, 44, 41, 38, 42
    DLTFDJ, DTINIT, D0INIT, EPSLON, ETA0, FUZZ = 43, 39, 40, 19, 42, 45
    INCFAC, LMAX0, LMAXS, PHMNFC, PHMXFC, RDFCMN, RDFCMX = 23, 35, 36, 20, 21, 24, 25
    RFCTOL, RLIMIT, RSPTOL, SCTOL, SIGMIN, TUNER1, TUNER2 = 32, 46, 49, 37, 50, 26, 27
    TUNER3, TUNER4, TUNER5, XCTOL, XFTOL = 28, 29, 30, 33, 34

    def S(k, val):
        v[k - 1] = val

    machep = dr7mdc(3)
    if machep > 1.0e-10:
        S(AFCTOL, machep * machep)
    else:
        S(AFCTOL, 1.0e-20)
    S(DECFAC, 0.5)
    sqteps = dr7mdc(4)
    S(DFAC, 0.6)
    S(DTINIT, 1.0e-6)
    mepcrt = machep ** (1.0 / 3.0)
    S(D0INIT, 1.0)
    S(EPSLON, 0.1)
    S(INCFAC, 2.0)
    S(LMAX0, 1.0)
    S(LMAXS, 1.0)
    S(PHMNFC, -0.1)
    S(PHMXFC, 0.1)
    S(RDFCMN, 0.1)
    S(RDFCMX, 4.0)
    S(RFCTOL, max(1.0e-10, mepcrt * mepcrt))
    S(SCTOL, v[RFCTOL - 1])
    S(TUNER1, 0.1)
    S(TUNER2, 1.0e-4)
    S(TUNER3, 0.75)
    S(TUNER4, 0.5)
    S(TUNER5, 0.75)
    S(XCTOL, sqteps)
    S(XFTOL, 1.0e2 * machep)
    if alg == 1:
        S(COSMIN, max(1.0e-6, 1.0e2 * machep))
        S(DINIT, 0.0)
        S(DELTA0, sqteps)
        S(DLTFDC, mepcrt)
        S(DLTFDJ, sqteps)
        S(FUZZ, 1.5)
        S(RLIMIT, dr7mdc(5))
        S(RSPTOL, 1.0e-3)
        S(SIGMIN, 1.0e-4)
    else:
        S(BIAS_, 0.8)
        S(DINIT, -1.0)
        S(ETA0, 1.0e3 * machep)


# ---------------------------------------------------------------------------------------------
# DIVSET (Rf_divset in port.c): default iv and v
# ---------------------------------------------------------------------------------------------
def divset(alg, iv, liv, lv, v):
    PRUNIT, ALGSAV, IVNEED, LASTIV, LASTV, LMAT, MXFCAL, MXITER = 21, 51, 3, 44, 45, 42, 17, 18
    OUTLEV, PARPRT, PERM, SOLPRT, STATPR, VNEED, X0PRT = 19, 20, 58, 22, 23, 4, 24
    COVPRT, COVREQ, DTYPE, HC, IERR, INITH, INITS, IPIVOT = 14, 15, 16, 71, 75, 25, 25, 76
    NFCOV, NGCOV, NVDFLT, PARSAV, QRTYP, RDREQ, RMAT, VSAVE = 52, 53, 50, 49, 80, 57, 78, 60
    AFCTOL = 31
    miniv = [0, 82, 59, 103, 103]
    minv = [0, 98, 71, 101, 85]

    def I(k, val):
        iv[k - 1] = val

    if PRUNIT <= liv:
        I(PRUNIT, 0)
    if ALGSAV <= liv:
        I(ALGSAV, alg)
    if alg < 1 or alg > 4:
        raise ValueError("Rf_divset: alg = %d must be 1, 2, 3, or 4" % alg)
    miv = miniv[alg]
    if liv < miv:
        I(1, 15)
        return
    mv = minv[alg]
    if lv < mv:
        I(1, 16)
        return
    alg1 = (alg - 1) % 2 + 1
    dv7dfl(alg1, lv, v)
    I(1, 12)
    if alg > 2:
        raise ValueError("algorithms 3 or higher are not supported")
    I(IVNEED, 0)
    I(LASTIV, miv)
    I(LASTV, mv)
    I(LMAT, mv + 1)
    I(MXFCAL, 200)
    I(MXITER, 150)
    I(OUTLEV, 0)
    I(PARPRT, 1)
    I(PERM, miv + 1)
    I(SOLPRT, 0)
    I(STATPR, 0)
    I(VNEED, 0)
    I(X0PRT, 1)
    if alg1 >= 2:
        I(DTYPE, 0)
        I(INITS, 1)
        I(NFCOV, 0)
        I(NGCOV, 0)
        I(NVDFLT, 25)
        I(PARSAV, 61 if alg > 2 else 47)
        v[AFCTOL - 1] = 0.0
    else:
        I(COVPRT, 3)
        I(COVREQ, 1)
        I(DTYPE, 1)
        I(HC, 0)
        I(IERR, 0)
        I(INITH, 0)
        I(IPIVOT, 0)
        I(NVDFLT, 32)
        I(VSAVE, 61 if alg > 2 else 58)
        I(PARSAV, iv[60 - 1] + 9)
        I(QRTYP, 1)
        I(RDREQ, 3)
        I(RMAT, 0)


# ---------------------------------------------------------------------------------------------
# DS7GRD: finite difference gradient (Stewart's scheme, forward and central differences)
# ---------------------------------------------------------------------------------------------
def ds7grd(alpha, d, eta0, fx, g, irc, n, w, x):
    """Returns (fx, irc). alpha, g, w, x are modified in place (w has 6 used entries)."""
    C2000, FOUR, HMAX0, HMIN0 = 2.0e3, 4.0, 0.02, 5.0e1
    ONE, P002, THREE, TWO, ZERO = 1.0, 0.002, 3.0, 2.0, 0.0
    FH, FX0, HSAVE, XISAVE = 3, 4, 5, 6
    lab = 0
    if irc < 0:
        lab = 140
    elif irc > 0:
        lab = 210
    else:
        w[0] = dr7mdc(3)
        w[1] = sqrt(w[0])
        w[FX0 - 1] = fx
        lab = 110
    h = _F(0.0)
    i = 0
    while True:
        if lab == 110:
            i = abs(irc) + 1
            if i > n:
                lab = 300
                continue
            irc = i
            afx = abs(w[FX0 - 1])
            machep = w[0]
            h0 = w[1]
            hmin = HMIN0 * machep
            w[XISAVE - 1] = x[i - 1]
            axi = abs(x[i - 1])
            axibar = fmaxnm(axi, ONE / d[i - 1])
            gi = g[i - 1]
            agi = abs(gi)
            eta = abs(eta0)
            if afx > ZERO:
                eta = fmaxnm(eta, agi * axi * machep / afx)
            alphai = alpha[i - 1]
            if alphai == ZERO:
                lab = 170
                continue
            if gi == ZERO or fx == ZERO:
                lab = 180
                continue
            afxeta = afx * eta
            aai = abs(alphai)
            if gi * gi <= afxeta * aai:
                lab = 120
                continue
            h = TWO * sqrt(afxeta / aai)
            h = h * (ONE - aai * h / fma(h, THREE * aai, FOUR * agi))
            lab = 130
            continue
        if lab == 120:
            h = TWO * dpow(afxeta * agi, ONE / THREE) * dpow(aai, -TWO / THREE)
            h = h * (ONE - TWO * agi / fma(h, THREE * aai, FOUR * agi))
            lab = 130
            continue
        if lab == 130:
            h = fmaxnm(h, hmin * axibar)
            if aai * h <= P002 * agi:
                lab = 160
                continue
            discon = C2000 * afxeta
            h = discon / (agi + sqrt(fma(aai, discon, gi * gi)))
            h = fmaxnm(h, hmin * axibar)
            if h >= HMAX0 * axibar:
                h = axibar * dpow(h0, TWO / THREE)
            irc = -i
            lab = 200
            continue
        if lab == 140:
            h = -w[HSAVE - 1]
            i = abs(irc)
            if h > ZERO:
                lab = 150
                continue
            w[FH - 1] = fx
            lab = 200
            continue
        if lab == 150:
            g[i - 1] = (w[FH - 1] - fx) / (TWO * h)
            x[i - 1] = w[XISAVE - 1]
            lab = 110
            continue
        if lab == 160:
            if h >= HMAX0 * axibar:
                h = h0 * axibar
            if alphai * gi < ZERO:
                h = -h
            lab = 200
            continue
        if lab == 170:
            h = axibar
            lab = 200
            continue
        if lab == 180:
            h = h0 * axibar
            lab = 200
            continue
        if lab == 200:
            x[i - 1] = w[XISAVE - 1] + h
            w[HSAVE - 1] = h
            return fx, irc
        if lab == 210:
            g[irc - 1] = (fx - w[FX0 - 1]) / w[HSAVE - 1]
            x[irc - 1] = w[XISAVE - 1]
            lab = 110
            continue
        if lab == 300:
            fx = w[FX0 - 1]
            irc = 0
            return fx, irc
        raise RuntimeError("ds7grd: bad label %d" % lab)


# ---------------------------------------------------------------------------------------------
# DPARCK: check iv and v
# ---------------------------------------------------------------------------------------------
_VM = [None] * 35      # 1-based, filled below
_VX = [None] * 35


def _init_parck_tables():
    vm, vx = _VM, _VX
    for k, val in {1: 1.0e-3, 2: -0.99, 3: 1.0e-3, 4: 1.0e-2, 5: 1.2, 6: 1.0e-2, 7: 1.2, 8: 0.0,
                   9: 0.0, 10: 1.0e-3, 11: -1.0, 13: 0.0, 15: 0.0, 16: 0.0, 19: 0.0, 20: -10.0,
                   21: 0.0, 22: 0.0, 23: 0.0, 27: 1.01, 28: 1.0e10, 30: 0.0, 31: 0.0, 32: 0.0,
                   34: 0.0}.items():
        vm[k] = val
    for k, val in {1: 0.9, 2: -1.0e-3, 3: 1.0e1, 4: 0.8, 5: 1.0e2, 6: 0.8, 7: 1.0e2, 8: 0.5, 9: 0.5,
                   10: 1.0, 11: 1.0, 14: 0.1, 15: 1.0, 16: 1.0, 19: 1.0, 23: 1.0, 24: 1.0, 25: 1.0,
                   26: 1.0, 27: 1.0e10, 29: 1.0, 31: 1.0, 32: 1.0, 33: 1.0, 34: 1.0}.items():
        vx[k] = val
    tiny = dr7mdc(1)
    machep = dr7mdc(3)
    big = dr7mdc(6)
    vm[12] = machep
    vx[12] = big
    vx[13] = big
    vm[14] = machep
    vm[17] = tiny
    vx[17] = big
    vm[18] = tiny
    vx[18] = big
    vx[20] = big
    vx[21] = big
    vx[22] = big
    vm[24] = machep
    vm[25] = machep
    vm[26] = machep
    vx[28] = dr7mdc(5)
    vm[29] = machep
    vx[30] = big
    vm[33] = machep


_init_parck_tables()


def dparck(alg, d, iv, liv, lv, n, v):
    ALGSAV, DINIT, DTYPE, DTYPE0, EPSLON = 51, 38, 16, 54, 19
    INITS, IVNEED, LASTIV, LASTV, LMAT = 25, 3, 44, 45, 42
    NEXTIV, NEXTV, NVDFLT, OLDN, PARPRT = 46, 47, 50, 38, 20
    PARSAV, PERM, PRUNIT, VNEED = 49, 58, 21, 4
    IJMP = 33
    JLIM = [0, 0, 24, 0, 24]
    NDFLT = [0, 32, 25, 32, 25]
    MINIV = [0, 82, 59, 103, 103]

    def IV(k):
        return int(iv[k - 1])

    def setiv(k, val):
        iv[k - 1] = val

    pu = 0
    if PRUNIT <= liv:
        pu = IV(PRUNIT)
    if ALGSAV <= liv:
        if alg != IV(ALGSAV):
            setiv(1, 67)
            return
    # label 20
    if alg < 1 or alg > 4:
        setiv(1, 67)                                   # label 340
        return
    miv1 = MINIV[alg]
    if IV(1) == 15:
        if LASTIV <= liv:                              # label 360
            setiv(LASTIV, miv1)
        if LASTV <= liv:
            setiv(LASTV, 0)
        return
    alg1 = (alg - 1) % 2 + 1
    if IV(1) == 0:
        divset(alg, iv, liv, lv, v)
    iv1 = IV(1)
    miv2 = 0
    if iv1 == 13 or iv1 == 12:
        if PERM <= liv:
            miv1 = max(miv1, IV(PERM) - 1)
        if IVNEED <= liv:
            miv2 = miv1 + max(IV(IVNEED), 0)
        if LASTIV <= liv:
            setiv(LASTIV, miv2)
        bad = None
        if liv < miv1:
            bad = 300
        else:
            setiv(IVNEED, 0)
            setiv(LASTV, max(IV(VNEED), 0) + IV(LMAT) - 1)
            setiv(VNEED, 0)
            if liv < miv2:
                bad = 300
            elif lv < IV(LASTV):
                bad = 320
        if bad == 300:
            setiv(1, 15)                               # label 300
            return
        if bad == 320:
            setiv(1, 16)                               # label 320
            return
    # label 30
    if 12 <= iv1 <= 14:
        if n < 1:
            setiv(1, 81)
            return
        if iv1 != 14:
            setiv(NEXTIV, IV(PERM))
        if iv1 != 14:
            setiv(NEXTV, IV(LMAT))
        if iv1 == 13:
            return
        k = IV(PARSAV) - EPSLON
        dv7dfl(alg1, lv - k, v[k:])
        setiv(DTYPE0, 2 - alg1)
        setiv(OLDN, n)
    else:
        # label 60
        if n != IV(OLDN):
            setiv(1, 17)
            return
        if not (iv1 <= 11 and iv1 >= 1):
            setiv(1, 80)
            return
    # label 110
    if iv1 == 14:
        iv1 = 12
    m = 0
    i = 1
    j = JLIM[alg1]
    k = EPSLON
    ndfalt = NDFLT[alg1]
    for _ in range(1, ndfalt + 1):
        vk = v[k - 1]
        if vk >= _VM[i] and vk <= _VX[i]:
            pass
        else:
            m = k
        k += 1
        i += 1
        if i == j:
            i = IJMP
    if IV(NVDFLT) != ndfalt:
        setiv(1, 51)
        return
    # label 170
    if (IV(DTYPE) > 0 or v[DINIT - 1] > 0.0) and iv1 == 12:
        pass
    else:
        for i in range(1, n + 1):
            if d[i - 1] > 0.0:
                continue
            m = 18
    # label 200
    if m != 0:
        setiv(1, m)
        return
    # label 210
    if pu == 0 or IV(PARPRT) == 0:
        return
    # Labels 230 to 290 only update the saved defaults (and the print flag m, which has no effect here);
    # pu is IV(PRUNIT), which divset sets to 0 and nlminb cannot change, so this part is not reached.
    setiv(DTYPE0, IV(DTYPE))
    parsv1 = IV(PARSAV)
    nv = IV(NVDFLT)
    v[parsv1 - 1:parsv1 - 1 + nv] = v[EPSLON - 1:EPSLON - 1 + nv].copy()


# ---------------------------------------------------------------------------------------------
# DA7SST: assess a candidate step
# ---------------------------------------------------------------------------------------------
def da7sst(iv, liv, lv, v):
    HALF, ONE, ONEP2, TWO, ZERO = 0.5, 1.0, 1.2, 2.0, 0.0
    IRC, MLSTGD, MODEL, NFCALL, NFGCAL, RADINC, RESTOR, STAGE, STGLIM, SWITCH, TOOBIG, XIRC = (
        29, 32, 5, 6, 7, 8, 9, 10, 11, 12, 2, 13)
    AFCTOL, DECFAC, DSTNRM, DSTSAV, DST0, F, FDIF, FLSTGD, F0, GTSLST, GTSTEP = (
        31, 22, 2, 18, 3, 10, 11, 12, 13, 14, 4)
    INCFAC, LMAXS, NREDUC, PLSTGD, PREDUC, RADFAC, RDFCMN, RDFCMX, RELDX = (
        23, 36, 6, 15, 7, 16, 24, 25, 17)
    RFCTOL, SCTOL, STPPAR, TUNER1, TUNER2, TUNER3, XCTOL, XFTOL = 32, 37, 5, 26, 27, 28, 33, 34

    def IV(k):
        return int(iv[k - 1])

    def setiv(k, val):
        iv[k - 1] = val

    def V(k):
        return v[k - 1]

    def setv(k, val):
        v[k - 1] = val

    nfc = IV(NFCALL)
    setiv(SWITCH, 0)
    setiv(RESTOR, 0)
    rfac1 = _F(ONE)
    goodx = True
    i = IV(IRC)
    if 1 <= i <= 12:
        lab = {1: 20, 2: 30, 3: 10, 4: 10, 5: 40, 6: 280, 7: 220, 8: 220, 9: 220, 10: 220, 11: 220,
               12: 170}[i]
    else:
        setiv(IRC, 13)
        return
    emax = emaxs = _F(0.0)
    while True:
        if lab == 10:
            setiv(STAGE, 1)
            setiv(RADINC, 0)
            setv(FLSTGD, V(F0))
            if IV(TOOBIG) == 0:
                lab = 110
                continue
            setiv(STAGE, -1)
            setiv(XIRC, i)
            lab = 60
            continue
        if lab == 20:
            if IV(MODEL) != IV(MLSTGD):
                lab = 30
                continue
            setiv(STAGE, IV(STGLIM))
            setiv(RADINC, -1)
            lab = 110
            continue
        if lab == 30:
            setiv(STAGE, IV(STAGE) + 1)
            lab = 40
            continue
        if lab == 40:
            if IV(STAGE) > 0:
                lab = 50
                continue
            if IV(TOOBIG) != 0:
                lab = 60
                continue
            setiv(STAGE, -IV(STAGE))
            i = IV(XIRC)
            # select case(I): 1 -> 20, 2 -> 30, 3 and 4 -> 110, 5 -> 70; no match falls through to 50
            lab = {1: 20, 2: 30, 3: 110, 4: 110, 5: 70}.get(i, 50)
            continue
        if lab == 50:
            if IV(TOOBIG) == 0:
                lab = 70
                continue
            setiv(TOOBIG, 0)
            if IV(RADINC) > 0:
                lab = 80
                continue
            setiv(STAGE, -IV(STAGE))
            setiv(XIRC, IV(IRC))
            lab = 60
            continue
        if lab == 60:
            setiv(TOOBIG, 0)
            setv(RADFAC, V(DECFAC))
            setiv(RADINC, IV(RADINC) - 1)
            setiv(IRC, 5)
            setiv(RESTOR, 1)
            setv(F, V(FLSTGD))
            return
        if lab == 70:
            if V(F) < V(FLSTGD):
                lab = 110
                continue
            if IV(MODEL) == IV(MLSTGD):
                lab = 80
                continue
            setiv(MODEL, IV(MLSTGD))
            setiv(SWITCH, 1)
            lab = 80
            continue
        if lab == 80:
            if V(FLSTGD) >= V(F0):
                lab = 110
                continue
            if IV(STAGE) < IV(STGLIM):
                goodx = False
            elif nfc < IV(NFGCAL) + IV(STGLIM) + 2:
                goodx = False
            elif IV(SWITCH) != 0:
                goodx = False
            setiv(RESTOR, 3)
            setv(F, V(FLSTGD))
            setv(PREDUC, V(PLSTGD))
            setv(GTSTEP, V(GTSLST))
            if IV(SWITCH) == 0:
                rfac1 = V(DSTNRM) / V(DSTSAV)
            setv(DSTNRM, V(DSTSAV))
            if goodx:
                setv(FDIF, V(F0) - V(F))
                setiv(IRC, 4)
                setv(RADFAC, rfac1)
                return
            nfc = IV(NFGCAL)
            lab = 110
            continue
        if lab == 110:
            setv(FDIF, V(F0) - V(F))
            if V(FDIF) > V(TUNER2) * V(PREDUC):
                lab = 140
                continue
            if IV(RADINC) > 0:
                lab = 140
                continue
            if V(F) < V(F0):
                lab = 120
                continue
            setiv(MLSTGD, IV(MODEL))
            setv(FLSTGD, V(F))
            setv(F, V(F0))
            setiv(RESTOR, 1)
            lab = 130
            continue
        if lab == 120:
            setiv(NFGCAL, nfc)
            lab = 130
            continue
        if lab == 130:
            setiv(IRC, 1)
            if IV(STAGE) < IV(STGLIM):
                lab = 160
                continue
            setiv(IRC, 5)
            setiv(RADINC, IV(RADINC) - 1)
            lab = 160
            continue
        if lab == 140:
            setiv(NFGCAL, nfc)
            rfac1 = _F(ONE)
            setv(DSTSAV, V(DSTNRM))
            if V(FDIF) > V(PREDUC) * V(TUNER1):
                lab = 190
                continue
            if IV(STAGE) >= IV(STGLIM):
                lab = 150
                continue
            setiv(IRC, 2)
            lab = 160
            continue
        if lab == 150:
            setiv(IRC, 4)
            lab = 160
            continue
        if lab == 160:
            setiv(XIRC, IV(IRC))
            emax = V(GTSTEP) + V(FDIF)
            setv(RADFAC, HALF * rfac1)
            if emax < V(GTSTEP):
                setv(RADFAC, rfac1 * fmaxnm(V(RDFCMN), HALF * V(GTSTEP) / emax))
            lab = 170
            continue
        if lab == 170:
            if V(RELDX) <= V(XFTOL):
                lab = 180
                continue
            setiv(IRC, IV(XIRC))
            if V(F) < V(F0):
                lab = 200
                continue
            lab = 230
            continue
        if lab == 180:
            setiv(IRC, 12)
            lab = 240
            continue
        if lab == 190:
            if V(FDIF) < (-V(TUNER3) * V(GTSTEP)):
                lab = 210
                continue
            if IV(RADINC) < 0:
                lab = 210
                continue
            if IV(RESTOR) == 1:
                lab = 210
                continue
            if IV(RESTOR) == 3:
                lab = 210
                continue
            setv(RADFAC, V(RDFCMX))
            gts = V(GTSTEP)
            if V(FDIF) < (HALF / V(RADFAC) - ONE) * gts:
                setv(RADFAC, fmaxnm(V(INCFAC), HALF * gts / (gts + V(FDIF))))
            setiv(IRC, 4)
            if V(STPPAR) == ZERO:
                lab = 230
                continue
            if V(DST0) >= ZERO and (V(DST0) < TWO * V(DSTNRM) or V(NREDUC) < ONEP2 * V(FDIF)):
                lab = 230
                continue
            setiv(IRC, 5)
            setiv(RADINC, IV(RADINC) + 1)
            lab = 200
            continue
        if lab == 200:
            setv(FLSTGD, V(F))
            setiv(MLSTGD, IV(MODEL))
            if IV(RESTOR) == 0:
                setiv(RESTOR, 2)
            setv(DSTSAV, V(DSTNRM))
            setiv(NFGCAL, nfc)
            setv(PLSTGD, V(PREDUC))
            setv(GTSLST, V(GTSTEP))
            lab = 230
            continue
        if lab == 210:
            setv(RADFAC, ONE)
            setiv(IRC, 3)
            lab = 230
            continue
        if lab == 220:
            setiv(IRC, IV(XIRC))
            if V(DSTSAV) >= ZERO:
                lab = 240
                continue
            setiv(IRC, 12)
            lab = 240
            continue
        if lab == 230:
            setiv(XIRC, IV(IRC))
            lab = 240
            continue
        if lab == 240:
            if IV(RESTOR) == 1 and V(FLSTGD) < V(F0):
                setiv(RESTOR, 3)
            if abs(V(F)) < V(AFCTOL):
                setiv(IRC, 10)
            if HALF * V(FDIF) > V(PREDUC):
                return
            emax = V(RFCTOL) * abs(V(F0))
            emaxs = V(SCTOL) * abs(V(F0))
            if V(PREDUC) <= emaxs and (V(DSTNRM) > V(LMAXS) or V(STPPAR) == ZERO):
                setiv(IRC, 11)
            if V(DST0) < ZERO:
                lab = 250
                continue
            i = 0
            if (V(NREDUC) > ZERO and V(NREDUC) <= emax) or (V(NREDUC) == ZERO and V(PREDUC) == ZERO):
                i = 2
            if V(STPPAR) == ZERO and V(RELDX) <= V(XCTOL) and goodx:
                i = i + 1
            if i > 0:
                setiv(IRC, i + 6)
            lab = 250
            continue
        if lab == 250:
            if IV(IRC) > 5 and IV(IRC) != 12:
                return
            if V(STPPAR) == ZERO:
                return
            if V(DSTNRM) > V(LMAXS):
                lab = 260
                continue
            if V(PREDUC) >= emaxs:
                return
            if V(DST0) <= ZERO:
                lab = 270
                continue
            if HALF * V(DST0) <= V(LMAXS):
                return
            lab = 270
            continue
        if lab == 260:
            if HALF * V(DSTNRM) <= V(LMAXS):
                return
            xmax = V(LMAXS) / V(DSTNRM)
            if xmax * (TWO - xmax) * V(PREDUC) >= emaxs:
                return
            lab = 270
            continue
        if lab == 270:
            if V(NREDUC) < ZERO:
                lab = 290
                continue
            setv(GTSLST, V(GTSTEP))
            setv(DSTSAV, V(DSTNRM))
            if IV(IRC) == 12:
                setv(DSTSAV, -V(DSTSAV))
            setv(PLSTGD, V(PREDUC))
            i = IV(RESTOR)
            setiv(RESTOR, 2)
            if i == 3:
                setiv(RESTOR, 0)
            setiv(IRC, 6)
            return
        if lab == 280:
            setv(GTSTEP, V(GTSLST))
            setv(DSTNRM, abs(V(DSTSAV)))
            setiv(IRC, IV(XIRC))
            if V(DSTSAV) <= ZERO:
                setiv(IRC, 12)
            setv(NREDUC, -V(PREDUC))
            setv(PREDUC, V(PLSTGD))
            setiv(RESTOR, 3)
            lab = 290
            continue
        if lab == 290:
            if -V(NREDUC) <= V(SCTOL) * abs(V(F0)):
                setiv(IRC, 11)
            return
        raise RuntimeError("da7sst: bad label %d" % lab)


# ---------------------------------------------------------------------------------------------
# DITSUM (trace output from the R sources, port.c)
# ---------------------------------------------------------------------------------------------
def ditsum(iv, v, x, n, out):
    OUTLEV, NITER, F = 19, 31, 10
    outlev = int(iv[OUTLEV - 1])
    if not outlev:
        return
    niter = int(iv[NITER - 1])
    if not (niter % outlev):
        out.write("%3d:%#14.8g:" % (niter, v[F - 1]))
        for i in range(n):
            out.write(" %#8g" % x[i])
        out.write("\n")


# ---------------------------------------------------------------------------------------------
# DRMNG: quasi-Newton minimiser with a user-supplied gradient (reverse communication)
# ---------------------------------------------------------------------------------------------
def drmng(d, fx, g, iv, liv, lv, n, v, x, out=None):
    HALF, NEGONE, ONE, ONEP2, ZERO = 0.5, -1.0, 1.0, 1.2, 0.0
    CNVCOD, DG, G0, INITH, IRC, KAGQT, MODE, MODEL, MXFCAL, MXITER = 55, 37, 48, 25, 29, 33, 35, 5, 17, 18
    NFCALL, NFGCAL, NGCALL, NITER, NWTSTP, RADINC, RESTOR, STEP, STGLIM, STLSTG = (
        6, 7, 30, 31, 34, 8, 9, 40, 11, 41)
    TOOBIG, VNEED, XIRC, X0 = 2, 4, 13, 43
    DGNORM, DINIT, DSTNRM, DST0, F, F0, FDIF, GTHG, GTSTEP, INCFAC, LMAT = (
        1, 38, 2, 3, 10, 13, 11, 44, 4, 23, 42)
    LMAX0, LMAXS, NEXTV, NREDUC, PREDUC, RADFAC, RADIUS, RAD0, RELDX, TUNER4, TUNER5 = (
        35, 36, 47, 6, 7, 16, 8, 9, 17, 29, 30)
    if out is None:
        out = sys.stdout

    def IV(k):
        return int(iv[k - 1])

    def setiv(k, val):
        iv[k - 1] = val

    def V(k):
        return v[k - 1]

    def setv(k, val):
        v[k - 1] = val

    def at(k):                      # V(k) as an array view starting at Fortran index k
        return v[k - 1:]

    rstrst = 0
    k = 0
    lab = 0
    i = IV(1)
    if i == 1:
        lab = 50
    elif i == 2:
        lab = 60
    else:
        if IV(1) == 0:
            divset(2, iv, liv, lv, v)
        if IV(1) == 12 or IV(1) == 13:
            setiv(VNEED, IV(VNEED) + n * (n + 13) // 2)
        dparck(2, d, iv, liv, lv, n, v)
        i = IV(1) - 2
        if i > 12:
            return
        # select case(I): no match (I <= 0) falls through to label 10
        if 1 <= i <= 6:
            lab = 190
        elif i == 7 or i == 9:
            lab = 120
        elif i == 8:
            lab = 90
        elif i == 12:
            lab = 20
        else:
            lab = 10
    while True:
        if lab == 10:
            l = IV(LMAT)
            setiv(X0, l + n * (n + 1) // 2)
            setiv(STEP, IV(X0) + n)
            setiv(STLSTG, IV(STEP) + n)
            setiv(G0, IV(STLSTG) + n)
            setiv(NWTSTP, IV(G0) + n)
            setiv(DG, IV(NWTSTP) + n)
            setiv(NEXTV, IV(DG) + n)
            if IV(1) != 13:
                lab = 20
                continue
            setiv(1, 14)
            return
        if lab == 20:
            setiv(NITER, 0)
            setiv(NFCALL, 1)
            setiv(NGCALL, 1)
            setiv(NFGCAL, 1)
            setiv(MODE, -1)
            setiv(MODEL, 1)
            setiv(STGLIM, 1)
            setiv(TOOBIG, 0)
            setiv(CNVCOD, 0)
            setiv(RADINC, 0)
            setv(RAD0, ZERO)
            if V(DINIT) >= ZERO:
                dv7scp(n, d, V(DINIT))
            if IV(INITH) != 1:
                lab = 40
                continue
            l = IV(LMAT)
            dv7scp(n * (n + 1) // 2, at(l), ZERO)
            k = l - 1
            for i in range(1, n + 1):
                k = k + i
                t = d[i - 1]
                if t <= ZERO:
                    t = ONE
                setv(k, t)
            lab = 40
            continue
        if lab == 40:
            setiv(1, 1)
            return
        if lab == 50:
            setv(F, fx)
            if IV(MODE) >= 0:
                lab = 190
                continue
            setv(F0, fx)
            setiv(1, 2)
            if IV(TOOBIG) == 0:
                return
            setiv(1, 63)
            lab = 350
            continue
        if lab == 60:
            if IV(TOOBIG) == 0:
                lab = 70
                continue
            setiv(1, 65)
            lab = 350
            continue
        if lab == 70:
            dg1 = IV(DG)
            dv7vmp(n, at(dg1), g, d, -1)
            setv(DGNORM, dv2nrm(n, at(dg1)))
            if IV(CNVCOD) != 0:
                lab = 340
                continue
            if IV(MODE) == 0:
                lab = 300
                continue
            setv(RADIUS, V(LMAX0))
            setiv(MODE, 0)
            lab = 80
            continue
        if lab == 80:
            ditsum(iv, v, x, n, out)
            lab = 90
            continue
        if lab == 90:
            k = IV(NITER)
            if k < IV(MXITER):
                lab = 100
                continue
            setiv(1, 10)
            lab = 350
            continue
        if lab == 100:
            setiv(NITER, k + 1)
            if k > 0:
                setv(RADIUS, V(RADFAC) * V(DSTNRM))
            g01 = IV(G0)
            x01 = IV(X0)
            setv(F0, V(F))
            setiv(IRC, 4)
            setiv(KAGQT, -1)
            dv7cpy(n, at(x01), x)
            dv7cpy(n, at(g01), g)
            lab = 110
            continue
        if lab == 110:
            # STOPX() is the constant .FALSE. in the R sources
            lab = 130
            continue
        if lab == 120:
            if V(F) >= V(F0):
                lab = 130
                continue
            setv(RADFAC, ONE)
            k = IV(NITER)
            lab = 100
            continue
        if lab == 130:
            if IV(NFCALL) < IV(MXFCAL):
                lab = 150
                continue
            setiv(1, 9)
            lab = 140
            continue
        if lab == 140:
            if V(F) >= V(F0):
                lab = 350
                continue
            setiv(CNVCOD, IV(1))
            lab = 290
            continue
        if lab == 150:
            step1 = IV(STEP)
            dg1 = IV(DG)
            nwtst1 = IV(NWTSTP)
            if IV(KAGQT) >= 0:
                lab = 160
                continue
            l = IV(LMAT)
            dl7ivm(n, at(nwtst1), at(l), g)
            setv(NREDUC, HALF * dd7tpr(n, at(nwtst1), at(nwtst1)))
            dl7itv(n, at(nwtst1), at(l), at(nwtst1))
            dv7vmp(n, at(step1), at(nwtst1), d, 1)
            setv(DST0, dv2nrm(n, at(step1)))
            dv7vmp(n, at(dg1), at(dg1), d, -1)
            dl7tvm(n, at(step1), at(l), at(dg1))
            setv(GTHG, dv2nrm(n, at(step1)))
            setiv(KAGQT, 0)
            lab = 160
            continue
        if lab == 160:
            dd7dog(at(dg1), lv, n, at(nwtst1), at(step1), v)
            if IV(IRC) != 6:
                lab = 170
                continue
            if IV(RESTOR) != 2:
                lab = 190
                continue
            rstrst = 2
            lab = 200
            continue
        if lab == 170:
            setiv(TOOBIG, 0)
            if V(DSTNRM) <= ZERO:
                lab = 190
                continue
            if IV(IRC) != 5:
                lab = 180
                continue
            if V(RADFAC) <= ONE:
                lab = 180
                continue
            if V(PREDUC) > ONEP2 * V(FDIF):
                lab = 180
                continue
            if IV(RESTOR) != 2:
                lab = 190
                continue
            rstrst = 0
            lab = 200
            continue
        if lab == 180:
            x01 = IV(X0)
            step1 = IV(STEP)
            dv2axy(n, x, ONE, at(step1), at(x01))
            setiv(NFCALL, IV(NFCALL) + 1)
            setiv(1, 1)
            return
        if lab == 190:
            rstrst = 3
            lab = 200
            continue
        if lab == 200:
            x01 = IV(X0)
            setv(RELDX, drldst(n, d, x, at(x01)))
            da7sst(iv, liv, lv, v)
            step1 = IV(STEP)
            lstgst = IV(STLSTG)
            i = IV(RESTOR) + 1
            # select case(I): 1 -> 240, 2 -> 210, 3 -> 220, 4 -> 230, no match falls to 210
            lab = {1: 240, 2: 210, 3: 220, 4: 230}.get(i, 210)
            continue
        if lab == 210:
            dv7cpy(n, x, at(x01))
            lab = 240
            continue
        if lab == 220:
            dv7cpy(n, at(lstgst), at(step1))
            lab = 240
            continue
        if lab == 230:
            dv7cpy(n, at(step1), at(lstgst))
            dv2axy(n, x, ONE, at(step1), at(x01))
            setv(RELDX, drldst(n, d, x, at(x01)))
            setiv(RESTOR, rstrst)
            lab = 240
            continue
        if lab == 240:
            k = IV(IRC)
            # select case(K): 1,5 -> 250; 2:4 -> 280; 6 -> 260; 7:12 -> 270; 13 -> 330; 14 -> 300; else 250
            if k == 1 or k == 5:
                lab = 250
            elif 2 <= k <= 4:
                lab = 280
            elif k == 6:
                lab = 260
            elif 7 <= k <= 12:
                lab = 270
            elif k == 13:
                lab = 330
            elif k == 14:
                lab = 300
            else:
                lab = 250
            continue
        if lab == 250:
            setv(RADIUS, V(RADFAC) * V(DSTNRM))
            lab = 110
            continue
        if lab == 260:
            setv(RADIUS, V(LMAXS))
            lab = 150
            continue
        if lab == 270:
            setiv(CNVCOD, k - 4)
            if V(F) >= V(F0):
                lab = 340
                continue
            if IV(XIRC) == 14:
                lab = 340
                continue
            setiv(XIRC, 14)
            lab = 280
            continue
        if lab == 280:
            if IV(IRC) != 3:
                lab = 290
                continue
            step1 = IV(STEP)
            temp1 = IV(STLSTG)
            l = IV(LMAT)
            dl7tvm(n, at(temp1), at(l), at(step1))
            dl7vml(n, at(temp1), at(l), at(temp1))
            lab = 290
            continue
        if lab == 290:
            setiv(NGCALL, IV(NGCALL) + 1)
            setiv(1, 2)
            return
        if lab == 300:
            g01 = IV(G0)
            dv2axy(n, at(g01), NEGONE, at(g01), g)
            step1 = IV(STEP)
            temp1 = IV(STLSTG)
            if IV(IRC) != 3:
                lab = 320
                continue
            dv2axy(n, at(temp1), NEGONE, at(g01), at(temp1))
            dv7vmp(n, at(temp1), at(temp1), d, -1)
            if dv2nrm(n, at(temp1)) <= V(DGNORM) * V(TUNER4):
                lab = 310
                continue
            if dd7tpr(n, g, at(step1)) >= V(GTSTEP) * V(TUNER5):
                lab = 320
                continue
            lab = 310
            continue
        if lab == 310:
            setv(RADFAC, V(INCFAC))
            lab = 320
            continue
        if lab == 320:
            w = IV(NWTSTP)
            z = IV(X0)
            l = IV(LMAT)
            dw7zbf(at(l), n, at(step1), at(w), at(g01), at(z))
            dl7upd(at(temp1), at(step1), at(l), at(g01), at(l), n, at(w), at(z))
            setiv(1, 2)
            lab = 80
            continue
        if lab == 330:
            setiv(1, 64)
            lab = 350
            continue
        if lab == 340:
            setiv(1, IV(CNVCOD))
            setiv(CNVCOD, 0)
            lab = 350
            continue
        if lab == 350:
            ditsum(iv, v, x, n, out)
            return
        raise RuntimeError("drmng: bad label %d" % lab)


# ---------------------------------------------------------------------------------------------
# DRMNF: quasi-Newton minimiser, gradient by finite differences (reverse communication)
# ---------------------------------------------------------------------------------------------
def drmnf(d, fx, iv, liv, lv, n, v, x, out=None):
    """fx is a one-element array (the caller's objective value; DS7GRD may restore it)."""
    ETA0, F, G, LMAT, NEXTV, NGCALL, NITER, SGIRC, TOOBIG, VNEED = 42, 10, 28, 42, 47, 30, 31, 57, 2, 4

    def IV(k):
        return int(iv[k - 1])

    def setiv(k, val):
        iv[k - 1] = val

    iv1 = IV(1)
    g1 = 0
    lab = 0
    if iv1 == 1:
        lab = 10
    elif iv1 == 2:
        lab = 50
    else:
        if IV(1) == 0:
            divset(2, iv, liv, lv, v)
        iv1 = IV(1)
        if iv1 == 12 or iv1 == 13:
            setiv(VNEED, IV(VNEED) + 2 * n + 6)
        if iv1 == 14:
            lab = 10
        elif iv1 > 2 and iv1 < 12:
            lab = 10
        else:
            g1 = 1
            if iv1 == 12:
                setiv(1, 13)
            lab = 20
    while True:
        if lab == 10:
            g1 = IV(G)
            lab = 20
            continue
        if lab == 20:
            drmng(d, fx[0], v[g1 - 1:], iv, liv, lv, n, v, x, out)
            if IV(1) < 2:
                return
            if IV(1) > 2:
                lab = 70
                continue
            if IV(NITER) == 0:
                dv7scp(n, v[g1 - 1:], 0.0)
            j = IV(LMAT)
            k = g1 - n
            for i in range(1, n + 1):
                v[k - 1] = dd7tpr(i, v[j - 1:], v[j - 1:])
                k = k + 1
                j = j + i
            setiv(NGCALL, IV(NGCALL) - 1)
            setiv(SGIRC, 0)
            fx[0] = v[F - 1]
            lab = 60
            continue
        if lab == 50:
            if IV(TOOBIG) != 0:
                lab = 10
                continue
            lab = 60
            continue
        if lab == 60:
            g1 = IV(G)
            alpha = g1 - n
            w = alpha - 6
            fxv, irc = ds7grd(v[alpha - 1:], d, v[ETA0 - 1], fx[0], v[g1 - 1:], IV(SGIRC), n, v[w - 1:], x)
            fx[0] = fxv
            setiv(SGIRC, irc)
            if IV(SGIRC) == 0:
                lab = 10
                continue
            setiv(NGCALL, IV(NGCALL) + 1)
            return
        if lab == 70:
            if IV(1) != 14:
                return
            setiv(G, IV(NEXTV) + n + 6)
            setiv(NEXTV, IV(G) + n)
            if iv1 != 13:
                lab = 10
                continue
            return
        raise RuntimeError("drmnf: bad label %d" % lab)


# ---------------------------------------------------------------------------------------------
# R level: nlminb() without gradient, Hessian or bounds (stats/R/nlminb.R and the call loop of port.c)
# ---------------------------------------------------------------------------------------------
_CPOS = [("eval.max", 17), ("iter.max", 18), ("trace", 19), ("maxiter", 18), ("abs.tol", 31),
         ("rel.tol", 32), ("x.tol", 33), ("xf.tol", 34), ("step.min", 35), ("step.max", 36),
         ("sing.tol", 37), ("scale.init", 38), ("diff.g", 42)]

_MSG = {3: "X-convergence (3)", 4: "relative convergence (4)",
        5: "both X-convergence and relative convergence (5)", 6: "absolute function convergence (6)",
        7: "singular convergence (7)", 8: "false convergence (8)",
        9: "function evaluation limit reached without convergence (9)",
        10: "iteration limit reached without convergence (10)",
        14: "storage only has been allocated (14)", 15: "LIV too small (15)", 16: "LV too small (16)",
        63: "fn cannot be computed at initial par (63)", 65: "gr cannot be computed at initial par (65)",
        300: "initial par violates constraints"}


def _pmatch(names, table):
    """R's pmatch(names, table): exact matches first, then unique partial matches; None for no match."""
    res = [None] * len(names)
    used = set()
    for i, nm in enumerate(names):
        if nm == "":
            continue
        for j, t in enumerate(table):
            if j not in used and t == nm:
                res[i] = j
                used.add(j)
                break
    for i, nm in enumerate(names):
        if res[i] is not None or nm == "":
            continue
        cand = [j for j, t in enumerate(table) if j not in used and t.startswith(nm)]
        if len(cand) == 1:
            res[i] = cand[0]
            used.add(cand[0])
    return res


def _as_integer(x):
    """R as.integer() of a double: truncation toward zero."""
    return int(math.trunc(float(x)))


def message_for(iv1, v):
    if 19 <= iv1 <= 43:
        hits = [nm for nm, pos in _CPOS if pos == iv1]
        if hits:
            msgs = ["'control' component '%s' = %g, is out of range" % (nm, v[iv1 - 1]) for nm in hits]
            return msgs if len(msgs) > 1 else msgs[0]
        return "V[IV[1]] = V[%d] = %g is out of range (see PORT docu.)" % (iv1, v[iv1 - 1])
    return _MSG.get(iv1, "See PORT documentation.  Code (%d)" % iv1)


def setup(start, scale=1.0, control=None):
    """What nlminb.R does before the call loop: iv, v, d and the control list. Returns par, d, iv, v."""
    par = np.array(start, dtype=np.float64).copy()
    n = len(par)
    if n < 1:
        raise ValueError("'d' must be a nonempty numeric (double) vector")
    iv = np.zeros(78 + 3 * n, dtype=np.int32)
    v = np.zeros(130 + (n * (n + 27)) // 2, dtype=np.float64)
    with np.errstate(all="ignore"):
        divset(2, iv, len(iv), len(v), v)
        if control:
            if not isinstance(control, dict):
                raise TypeError("'control' argument must be a named list")
            nms = list(control.keys())
            pos = _pmatch(nms, [nm for nm, _ in _CPOS])
            for nm, p in zip(nms, pos):
                if p is None:
                    warnings.warn("unrecognized control element named %s ignored" % ("\u2018%s\u2019" % nm), MetaforWarning)
                    continue
                idx = _CPOS[p][1]
                val = control[nm]
                if p < 4:
                    iv[idx - 1] = _as_integer(val)
                else:
                    v[idx - 1] = float(val)
    d = np.resize(np.asarray(scale, dtype=np.float64), n).copy()
    return par, d, iv, v


def nlminb(start, objective, scale=1.0, control=None, lower=-np.inf, upper=np.inf, hook=None, out=None):
    """R's nlminb(start, objective, scale=, control=) for objective functions of the form f(par) -> float.

    No gradient, no Hessian and no bounds (that is what metafor 5.3-4 uses). Returns a dict with the same
    components as R's value: par, objective, convergence, iterations, evaluations, message, plus
    nan_warnings (number of NaN objective values replaced by +Inf, each of which R warns about).
    hook, if given, is called as hook(iv, v, x, fx) after each objective evaluation (for lockstep tests).
    """
    if out is None:
        out = sys.stdout
    if np.any(np.asarray(lower) != -np.inf) or np.any(np.asarray(upper) != np.inf):
        raise NotImplementedError("bounds need DRMNFB, which is not translated")
    x, d, iv, v = setup(start, scale, control)
    n = len(x)
    fx = np.array([np.inf])
    nan_warnings = 0
    n_obj_calls = 0
    with np.errstate(all="ignore"):
        while True:
            drmnf(d, fx, iv, len(iv), len(v), n, v, x, out)
            r = objective(x.copy())     # R also evaluates the objective once after the final call
            n_obj_calls += 1
            fx[0] = float(np.asarray(r, dtype=np.float64).ravel()[0])
            if fx[0] != fx[0]:
                warnings.warn("NA/NaN function evaluation", MetaforWarning)
                nan_warnings += 1
                fx[0] = np.inf
            if hook is not None:
                hook(iv, v, x, fx)
            if iv[0] >= 3:
                break
        iv1 = int(iv[0])
    return {"par": x, "objective": float(v[9]), "convergence": 0 if iv1 in (3, 4, 5, 6) else 1,
            "iterations": int(iv[30]), "evaluations": {"function": int(iv[5]), "gradient": int(iv[29])},
            "message": message_for(iv1, v), "nan_warnings": nan_warnings, "objective_calls": n_obj_calls,
            "iv1": iv1}
