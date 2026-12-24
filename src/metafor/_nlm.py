# SPDX-License-Identifier: GPL-2.0-or-later
"""Pure-Python translation of R's ``stats::nlm()``: the Dennis-Schnabel optimiser ``optif9`` (method 1, line search,
secant (BFGS) updates of the Cholesky factor, forward-difference gradient) of R 4.6.0's src/appl/uncmin.c and the
interface ``do_nlm`` with its table of recent function values of src/library/stats/src/optimize.c.

Credits and sources
-------------------
* J. E. Dennis and R. B. Schnabel (1983), Numerical Methods for Unconstrained Optimization and Nonlinear Equations,
  Prentice-Hall; the algorithms are theirs (UNCMIN by R. B. Schnabel, J. E. Koontz and B. E. Weiss, translated to C
  for R by Saikat DebRoy, and since maintained by the R Core Team).  ``dtrsl`` is LINPACK (J. Dongarra).
* The text translated is the R 4.6.0 source (src/appl/uncmin.c, src/appl/dtrsl.f,
  src/library/stats/src/optimize.c; GPL-2 or later) from the R source tarball already on the machine.
  Routines translated: optdrv (the iteration), optchk, hsnint, fstofd, fstocd, lnsrch, secfac (with qrupdt, qraux1,
  qraux2, mvmltl, mvmltu), lltslv, opt_stop, optdrv_end, fdhess, the R code of nlm() and the interface functions
  fcn (value cache of size 5, FT_lookup, FT_store).  Not translated, because ``nlm()`` never reaches them: the
  analytic gradient and Hessian paths (grdchk, heschk, d1fcn, d2fcn), the trust-region and dogleg methods
  (method 2 and 3) and sndofd, the printing (print.level must be 0).

Arithmetic: R is built here with clang -O2 for arm64, which contracts a*b+c inside one expression into a fused
multiply-add (clang's rule: the multiplication of the left operand, else of the right operand, is fused).  Those
sites are written with ``_fm``.  The BLAS routines (ddot, daxpy, dscal, dnrm2) are R's libRblas, which on macOS is
vecLib (Accelerate); scipy.linalg.blas is the same library in the macOS arm64 wheels.  hypot is the system libm's.
On another platform the algorithm is the same and the results agree to rounding, not to the bit.

Checked against R: every call of the objective (point and value), in order, and every returned field, on test
functions and on the rma.mv kon case (tests/test_nlm_r.py, tests/test_rma_mv_nlm.py).
"""
import ctypes
import math
import platform
import sys
import warnings

import numpy as np
from scipy.linalg import blas as _B

from ._fma import fma as _fma_impl
from ._warn import MetaforWarning

__all__ = ["nlm"]

FUSED = platform.machine().lower() in ("arm64", "aarch64")
DBL_MAX = sys.float_info.max
DBL_EPSILON = sys.float_info.epsilon

try:  # the system libm's hypot (R calls it); math.hypot differs from it in the last bit now and then
    _libm = ctypes.CDLL(None)
    _libm.hypot.restype = ctypes.c_double
    _libm.hypot.argtypes = [ctypes.c_double, ctypes.c_double]
    _hypot = _libm.hypot
except (OSError, AttributeError):  # pragma: no cover
    _hypot = math.hypot


def _fm(a, b, c):
    """a*b + c at a site the compiled code fuses (one rounding on arm64, two elsewhere)."""
    if not FUSED:
        return a * b + c
    try:
        return float(_fma_impl(float(a), float(b), float(c)))
    except ValueError:
        return math.nan
    except OverflowError:
        return float(a) * float(b) + float(c)


def _fmax2(x, y):
    """Rmath fmax2."""
    if x != x or y != y:
        return x + y
    return y if x < y else x


class _RError(ValueError):
    """An error R's nlm() raises."""


# ---------------------------------------------------------------------------------------------------------------
# the interface of optimize.c: the table of recent function values and the objective seen by the optimiser
# ---------------------------------------------------------------------------------------------------------------
class _State:
    FT_SIZE = 5

    def __init__(self, f, n):
        self.f = f
        self.n = n
        self.size = self.FT_SIZE
        self.last = -1
        self.fval = [0.0] * self.size
        self.x = [[DBL_MAX] * n for _ in range(self.size)]

    def lookup(self, x):
        n = self.n
        for i in range(self.size):
            ind = (self.last - i) % self.size  # C's % is truncating; the code then adds size when negative: same value
            ftx = self.x[ind]
            if all(x[j] == ftx[j] for j in range(n)):
                return ind
        return -1

    def fcn(self, x):
        """fcn() of optimize.c: the cached value or a call of the R function; returns the double handed to uncmin."""
        i = self.lookup(x)
        if i >= 0:
            return self.fval[i]
        n = self.n
        for j in range(n):
            if not math.isfinite(x[j]):
                raise _RError("non-finite value supplied by 'nlm'")
        v = self.f(np.array(x[:n], dtype=float))
        v = _as_value(v)
        self.last += 1
        ind = self.last % self.size
        self.fval[ind] = v
        self.x[ind] = [float(t) for t in x[:n]]
        return v


def _as_value(s):
    """The REALSXP / INTSXP branches of fcn(): a length-one number; NA, NaN, Inf are replaced with a warning."""
    if isinstance(s, (bool, np.bool_)):
        raise _RError("invalid function value in 'nlm' optimizer")
    if isinstance(s, (int, np.integer)):
        return float(s)
    a = np.asarray(s)
    if a.dtype.kind not in "f" or a.size != 1:
        if a.dtype.kind in "iu" and a.size == 1:
            return float(a.ravel()[0])
        raise _RError("invalid function value in 'nlm' optimizer")
    v = float(a.ravel()[0])
    if not math.isfinite(v):
        if v == -math.inf:
            warnings.warn("-Inf replaced by maximally negative value", MetaforWarning, stacklevel=3)
            return -DBL_MAX
        warnings.warn("%s replaced by maximum positive value" % ("NA/NaN" if v != v else "Inf"), MetaforWarning,
                      stacklevel=3)
        return DBL_MAX
    return v


# ---------------------------------------------------------------------------------------------------------------
# uncmin.c.  Matrices are column-major flat arrays with row dimension nr, as in C: a[i + j*nr].
# ---------------------------------------------------------------------------------------------------------------
def _mvmltl(nr, n, a, x, y):
    """y = L x, L lower triangular."""
    for i in range(n):
        s = 0.0
        for j in range(i + 1):
            s = _fm(a[i + j * nr], x[j], s)
        y[i] = s


def _mvmltu(nr, n, a, x, y):
    """y = L' x."""
    for i in range(n):
        y[i] = _B.ddot(a, x, n=n - i, offx=i + i * nr, incx=1, offy=i, incy=1)


def _dtrsl(t, ldt, n, b, job):
    """LINPACK dtrsl for job 0 (solve T x = b) and job 10 (solve T' x = b), T lower triangular; b overwritten."""
    for k in range(n):
        if t[k + k * ldt] == 0.0:
            return b  # info != 0: nothing done
    if job == 0:
        b[0] = b[0] / t[0]
        for j in range(1, n):
            temp = -b[j - 1]
            b = _B.daxpy(t, b, n=n - j, a=temp, offx=j + (j - 1) * ldt, incx=1, offy=j, incy=1)
            b[j] = b[j] / t[j + j * ldt]
    else:  # job 10
        b[n - 1] = b[n - 1] / t[(n - 1) + (n - 1) * ldt]
        for jj in range(2, n + 1):
            j = n - jj  # zero-based
            b[j] = b[j] - _B.ddot(t, b, n=jj - 1, offx=(j + 1) + j * ldt, incx=1, offy=j + 1, incy=1)
            b[j] = b[j] / t[j + j * ldt]
    return b


def _lltslv(nr, n, a, b):
    """x = solve(L L', b); returns x (a new array)."""
    x = np.array(b, dtype=float)
    x = _dtrsl(a, nr, n, x, 0)
    x = _dtrsl(a, nr, n, x, 10)
    return x


def _qraux1(nr, n, r, i):
    """Interchange rows i, i+1 of the upper Hessenberg matrix r, columns i to n-1."""
    for col in range(i, n):
        k1 = i + col * nr
        r[k1], r[k1 + 1] = r[k1 + 1], r[k1]


def _qraux2(nr, n, r, i, a, b):
    """Pre-multiply r by the Jacobi rotation J(i, i+1, a, b)."""
    den = _hypot(a, b)
    c = a / den
    s = b / den
    for col in range(i, n):
        k1 = i + col * nr
        y = r[k1]
        z = r[k1 + 1]
        r[k1] = _fm(c, y, -(s * z))        # c*y - s*z
        r[k1 + 1] = _fm(s, y, c * z)       # s*y + c*z


def _qrupdt(nr, n, a, u, v):
    """Find Q*, R* with Q* R* = R + u v'; a holds R on entry and R* on exit (u is destroyed)."""
    k = n - 1
    while k > 0 and u[k] == 0.0:
        k -= 1
    if k > 0:
        ii = k
        while ii > 0:
            i = ii - 1
            if u[i] == 0.0:
                _qraux1(nr, n, a, i)
                u[i] = u[ii]
            else:
                _qraux2(nr, n, a, i, u[i], -u[ii])
                u[i] = _hypot(u[i], u[ii])
            ii = i
    for j in range(n):
        a[j * nr] = _fm(u[0], v[j], a[j * nr])
    for i in range(k):
        if a[i + i * nr] == 0.0:
            _qraux1(nr, n, a, i)
        else:
            t1 = a[i + i * nr]
            t2 = -a[i + 1 + i * nr]
            _qraux2(nr, n, a, i, t1, t2)


def _secfac(nr, n, x, g, a, xpls, gpls, epsm, itncnt, rnf, iagflg, st):
    """BFGS update of the Cholesky factor (method 1 and 2).  st is a one-element list holding noupdt."""
    st[0] = (itncnt == 1)
    s = np.array(xpls, dtype=float) - np.array(x, dtype=float)
    y = np.array(gpls, dtype=float) - np.array(g, dtype=float)
    den1 = _B.ddot(s, y, n=n)
    snorm2 = _B.dnrm2(s, n=n)
    ynrm2 = _B.dnrm2(y, n=n)
    if den1 < math.sqrt(epsm) * snorm2 * ynrm2:
        return
    u = np.zeros(n)
    w = np.zeros(n)
    _mvmltu(nr, n, a, s, u)
    den2 = _B.ddot(u, u, n=n)
    alp = math.sqrt(den1 / den2)
    if st[0]:
        for j in range(n):
            u[j] = alp * u[j]
            for i in range(j, n):
                a[i + j * nr] *= alp
        st[0] = False
        den2 = den1
        alp = 1.0
    _mvmltl(nr, n, a, u, w)
    reltol = math.sqrt(rnf) if iagflg == 0 else rnf
    skpupd = True
    for i in range(n):
        skpupd = abs(y[i] - w[i]) < reltol * _fmax2(abs(g[i]), abs(gpls[i]))
        if not skpupd:
            break
    if skpupd:
        return
    for i in range(n):
        w[i] = _fm(-alp, w[i], y[i])       # y - alp*w
    alp /= den1
    for i in range(n):
        u[i] *= alp
    for i in range(1, n):
        for j in range(i):
            a[j + i * nr] = a[i + j * nr]
            a[i + j * nr] = 0.0
    _qrupdt(nr, n, a, u, w)
    for i in range(1, n):
        for j in range(i):
            a[i + j * nr] = a[j + i * nr]


def _hsnint(nr, n, a, sx, method):
    for i in range(n):
        a[i + i * nr] = sx[i] * sx[i] if method == 3 else sx[i]
        for j in range(i):
            a[i + j * nr] = 0.0


def _fstofd_grad(n, xpls, st, fpls, g, sx, rnoise):
    """fstofd with m = 1, icase = 1: forward-difference gradient g at xpls (xpls restored on exit)."""
    for j in range(n):
        temp1 = abs(xpls[j])
        temp2 = 1.0 / sx[j]
        stepsz = math.sqrt(rnoise) * _fmax2(temp1, temp2)
        xtmpj = xpls[j]
        xpls[j] = xtmpj + stepsz
        fhat = st.fcn(xpls)
        xpls[j] = xtmpj
        g[j] = (fhat - fpls) / stepsz


def _fstocd(n, x, st, sx, rnoise, g):
    """Central-difference gradient (x restored on exit)."""
    for i in range(n):
        xtempi = x[i]
        temp1 = abs(xtempi)
        temp2 = 1.0 / sx[i]
        stepi = math.pow(rnoise, 1.0 / 3.0) * _fmax2(temp1, temp2)
        x[i] = xtempi + stepi
        fplus = st.fcn(x)
        x[i] = xtempi - stepi
        fminus = st.fcn(x)
        x[i] = xtempi
        g[i] = (fplus - fminus) / (stepi * 2.0)


def _lnsrch(n, x, f, g, p, xpls, st, stepmx, steptl, sx):
    """Line search (method 1).  p is scaled in place when the step is too long.  Returns (fpls, iretcd, mxtake)."""
    firstback = True
    pfpls = 0.0
    plmbda = 0.0
    tlmbda = 0.0
    temp1 = 0.0
    for i in range(n):
        temp1 = _fm(sx[i] * sx[i] * p[i], p[i], temp1)
    sln = math.sqrt(temp1)
    if sln > stepmx:
        scl = stepmx / sln
        for i in range(n):  # dscal; the product is rounded once whatever the BLAS
            p[i] = scl * p[i]
        sln = stepmx
    slp = _B.ddot(g, p, n=n)
    rln = 0.0
    for i in range(n):
        temp1 = abs(p[i]) / _fmax2(abs(x[i]), 1.0 / sx[i])
        if rln < temp1:
            rln = temp1
    rmnlmb = steptl / rln
    lam = 1.0
    mxtake = False
    iretcd = 2
    fpls = 0.0
    while True:
        for i in range(n):
            xpls[i] = _fm(lam, p[i], x[i])
        fpls = st.fcn(xpls)
        if fpls <= _fm(slp * 1e-4, lam, f):
            iretcd = 0
            if lam == 1.0 and sln > stepmx * 0.99:
                mxtake = True
            return fpls, iretcd, mxtake
        if lam < rmnlmb:
            iretcd = 1
            return fpls, iretcd, mxtake
        if fpls >= DBL_MAX:
            lam *= 0.1
            firstback = True
        else:
            if firstback:
                tlmbda = -lam * slp / ((fpls - f - slp) * 2.0)
                firstback = False
            else:
                t1 = _fm(-lam, slp, fpls - f)                       # fpls - f - lambda*slp
                t2 = _fm(-plmbda, slp, pfpls - f)
                t3 = 1.0 / (lam - plmbda)
                a3 = 3.0 * t3 * (t1 / (lam * lam) - t2 / (plmbda * plmbda))
                b = t3 * (t2 * lam / (plmbda * plmbda) - t1 * plmbda / (lam * lam))
                disc = _fm(b, b, -(a3 * slp))                       # b*b - a3*slp
                if disc > b * b:
                    tlmbda = (-b + (-math.sqrt(disc) if a3 < 0 else math.sqrt(disc))) / a3
                else:
                    tlmbda = (-b + (math.sqrt(disc) if a3 < 0 else -math.sqrt(disc))) / a3
                if tlmbda > lam * 0.5:
                    tlmbda = lam * 0.5
            plmbda = lam
            pfpls = fpls
            if tlmbda < lam * 0.1:
                lam *= 0.1
            else:
                lam = tlmbda


def _opt_stop(n, xpls, fpls, gpls, x, itncnt, icscmx, gradtl, steptl, sx, fscale, itnlim, iretcd, mxtake):
    """Stopping rule; icscmx is a one-element list."""
    if iretcd == 1:
        return 3
    d = _fmax2(abs(fpls), fscale)
    rgx = 0.0
    for i in range(n):
        relgrd = abs(gpls[i]) * _fmax2(abs(xpls[i]), 1.0 / sx[i]) / d
        if rgx < relgrd:
            rgx = relgrd
    jtrmcd = 1
    if rgx > gradtl:
        if itncnt == 0:
            return 0
        rsx = 0.0
        for i in range(n):
            relstp = abs(xpls[i] - x[i]) / _fmax2(abs(xpls[i]), 1.0 / sx[i])
            if rsx < relstp:
                rsx = relstp
        jtrmcd = 2
        if rsx > steptl:
            jtrmcd = 4
            if itncnt < itnlim:
                if not mxtake:
                    icscmx[0] = 0
                    return 0
                icscmx[0] += 1
                if icscmx[0] < 5:
                    return 0
                jtrmcd = 5
    return jtrmcd


def _optchk(n, x, typsiz, sx, fscale, gradtl, itnlim, ndigit, epsm, stepmx, msg):
    """optchk for method 1, no analytic derivatives.  Returns (fscale, itnlim, ndigit, stepmx, msg)."""
    if msg // 2 % 2 == 1 and False:  # no analytic gradient: nlm() removes bit 2 and 4 before the call
        msg = -6
        return fscale, itnlim, ndigit, stepmx, msg
    if n <= 0:
        return fscale, itnlim, ndigit, stepmx, -1
    if n == 1 and msg % 2 == 0:
        return fscale, itnlim, ndigit, stepmx, -2
    for i in range(n):
        if typsiz[i] == 0.0:
            typsiz[i] = 1.0
        elif typsiz[i] < 0.0:
            typsiz[i] = -typsiz[i]
        sx[i] = 1.0 / typsiz[i]
    if stepmx <= 0.0:
        stpsiz = 0.0
        for i in range(n):
            stpsiz = _fm(x[i] * x[i] * sx[i], sx[i], stpsiz)
        stepmx = 1000.0 * _fmax2(math.sqrt(stpsiz), 1.0)
    if fscale == 0.0:
        fscale = 1.0
    elif fscale < 0.0:
        fscale = -fscale
    if gradtl < 0.0:
        return fscale, itnlim, ndigit, stepmx, -3
    if itnlim <= 0:
        return fscale, itnlim, ndigit, stepmx, -4
    if ndigit == 0:
        return fscale, itnlim, ndigit, stepmx, -5
    elif ndigit < 0:
        ndigit = int(-math.log10(epsm))
    return fscale, itnlim, ndigit, stepmx, msg


def _optdrv(n, x, st, typsiz, fscale, itnlim, ndigit, gradtl, stepmx, steptl, msg):
    """optdrv with method = 1, iexp = 1, iagflg = 0, iahflg = 0.
    Returns dict(xpls, fpls, gpls, itrmcd, itncnt, msg, a)."""
    nr = n
    sx = [0.0] * n
    itncnt = 0
    epsm = DBL_EPSILON
    fscale, itnlim, ndigit, stepmx, msg = _optchk(n, x, typsiz, sx, fscale, gradtl, itnlim, ndigit, epsm, stepmx, msg)
    if msg < 0:
        return dict(msg=msg)
    p = [0.0] * n
    rnf = math.pow(10.0, -float(ndigit))
    rnf = _fmax2(rnf, epsm)
    iagflg = 0
    mxtake = False
    iretcd = 0
    icscmx = [0]
    noupdt = [False]
    g = [0.0] * n
    a = np.zeros(n * nr)
    x = list(x)

    f = st.fcn(x)
    _fstofd_grad(n, x, st, f, g, sx, rnf)
    iretcd = -1
    itrmcd = _opt_stop(n, x, f, g, [0.0] * n, itncnt, icscmx, gradtl, steptl, sx, fscale, itnlim, iretcd, False)
    if itrmcd != 0:  # optdrv_end(itrmcd = 3): xpls = x, fpls = f, gpls = g
        return dict(xpls=list(x), fpls=f, gpls=list(g), itrmcd=itrmcd, itncnt=itncnt, msg=0, a=a)
    _hsnint(nr, n, a, sx, 1)

    xpls = [0.0] * n
    gpls = [0.0] * n
    fpls = 0.0
    while True:
        itncnt += 1
        while True:  # L105
            wrk1 = np.array([-g[i] for i in range(n)], dtype=float)
            p = list(_lltslv(nr, n, a, wrk1))
            pa = np.array(p, dtype=float)
            fpls, iretcd, mxtake = _lnsrch_wrap(n, x, f, g, pa, xpls, st, stepmx, steptl, sx)
            p = list(pa)
            if iretcd == 1 and iagflg == 0:
                iagflg = -1
                _fstocd(n, x, st, sx, rnf, g)
                continue
            break
        for i in range(n):
            p[i] = xpls[i] - x[i]
        if iagflg == -1:
            _fstocd(n, xpls, st, sx, rnf, gpls)
        else:
            _fstofd_grad(n, xpls, st, fpls, gpls, sx, rnf)
        itrmcd = _opt_stop(n, xpls, fpls, gpls, x, itncnt, icscmx, gradtl, steptl, sx, fscale, itnlim, iretcd, mxtake)
        if itrmcd != 0:
            break
        _secfac(nr, n, x, g, a, xpls, gpls, epsm, itncnt, rnf, iagflg, noupdt)
        f = fpls
        for i in range(n):
            x[i] = xpls[i]
            g[i] = gpls[i]
    if itrmcd == 3:
        fpls = f
        for i in range(n):
            xpls[i] = x[i]
            gpls[i] = g[i]
    return dict(xpls=list(xpls), fpls=fpls, gpls=list(gpls), itrmcd=itrmcd, itncnt=itncnt, msg=0, a=a)


def _lnsrch_wrap(n, x, f, g, pa, xpls, st, stepmx, steptl, sx):
    return _lnsrch(n, x, f, np.asarray(g, dtype=float), pa, xpls, st, stepmx, steptl, sx)


def _fdhess(n, x, fval, st, ndigit, typx):
    """fdhess: finite-difference Hessian at x; returns the n*n column-major array with the upper triangle filled."""
    x = list(x)
    h = np.zeros(n * n)
    step = [0.0] * n
    f = [0.0] * n
    eta = math.pow(10.0, -ndigit / 3.0)
    for i in range(n):
        step[i] = eta * _fmax2(x[i], typx[i])
        if typx[i] < 0.0:
            step[i] = -step[i]
        tempi = x[i]
        x[i] += step[i]
        step[i] = x[i] - tempi
        f[i] = st.fcn(x)
        x[i] = tempi
    for i in range(n):
        tempi = x[i]
        x[i] = _fm(step[i], 2.0, x[i])
        fii = st.fcn(x)
        h[i + i * n] = (fval - f[i] + (fii - f[i])) / (step[i] * step[i])
        x[i] = tempi + step[i]
        for j in range(i + 1, n):
            tempj = x[j]
            x[j] += step[j]
            fij = st.fcn(x)
            h[i + j * n] = (fval - f[i] + (fij - f[j])) / (step[i] * step[j])
            x[j] = tempj
        x[i] = tempi
    return h


_OPTERROR = {
    -1: "non-positive number of parameters in nlm",
    -2: "nlm is inefficient for 1-d problems",
    -3: "invalid gradient tolerance in nlm",
    -4: "invalid iteration limit in nlm",
    -5: "minimization function has no good digits in nlm",
}


def nlm(f, p, hessian=False, typsize=None, fscale=1.0, print_level=0, ndigit=12, gradtol=1e-6, stepmax=None,
        steptol=1e-6, iterlim=100):
    """R's ``nlm(f, p, hessian, typsize, fscale, print.level, ndigit, gradtol, stepmax, steptol, iterlim)`` for an
    objective without gradient attribute (check.analyticals is then immaterial).

    ``f`` takes a numpy vector and returns a number.  Returns a dict with minimum, estimate, gradient, [hessian],
    code and iterations, as R's list.  Errors are R's error texts (ValueError)."""
    if int(print_level) != 0:
        raise NotImplementedError("nlm(print.level = %s) is not implemented (only 0)." % print_level)
    p = np.asarray(p, dtype=float).ravel()
    if p.size == 0:
        raise _RError("invalid parameter length")
    if not np.all(np.isfinite(p)):
        raise _RError("missing value in parameter")
    n = p.size
    typsize = np.ones(n) if typsize is None else np.asarray(typsize, dtype=float).ravel()
    if typsize.size != n:
        raise _RError("conflicting parameter lengths")
    if not np.all(np.isfinite(typsize)):
        raise _RError("missing value in parameter")
    if stepmax is None:  # max(1000 * sqrt(sum((p/typsize)^2)), 1000); R's sum() is a plain left-to-right sum here
        s = 0.0
        for i in range(n):
            q = p[i] / typsize[i]
            s += q * q
        stepmax = max(1000.0 * math.sqrt(s), 1000.0)
    msg = 1 + 8  # print.level 0
    st = _State(f, n)
    # do_nlm evaluates the function once at p (outside the table) to look for a gradient attribute
    st.f(np.array(p, dtype=float))
    # (the value itself is only inspected for attributes; non-numeric values fail in the first fcn() below)
    x = [float(t) for t in p]
    typsiz = [float(t) for t in typsize]
    r = _optdrv(n, x, st, typsiz, float(fscale), int(iterlim), int(ndigit), float(gradtol), float(stepmax),
                float(steptol), msg)
    if r["msg"] < 0:
        raise _RError(_OPTERROR.get(r["msg"], "*** unknown error message (msg = %d) in nlm()\n*** should not happen!"
                                    % r["msg"]))
    xpls, fpls = r["xpls"], r["fpls"]
    out = dict(minimum=fpls, estimate=np.array(xpls, dtype=float), gradient=np.array(r["gpls"], dtype=float))
    if hessian:
        h = _fdhess(n, xpls, fpls, st, int(ndigit), typsiz)
        for i in range(n):
            for j in range(i):
                h[i + j * n] = h[j + i * n]
        out["hessian"] = h.reshape((n, n), order="F")
    out["code"] = r["itrmcd"]
    out["iterations"] = r["itncnt"]
    return out
