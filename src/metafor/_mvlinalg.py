# SPDX-License-Identifier: GPL-2.0-or-later
"""R's dense linear algebra for rma.mv(), call for call: ``chol()``, ``chol2inv()``, ``solve()``, ``determinant()``,
``%*%``, ``crossprod()``, ``tcrossprod()``, ``mean()`` and ``var()``.

R 4.6.0 does ``chol()`` / ``chol2inv()`` / ``solve()`` / ``determinant()`` through its own bundled reference LAPACK
3.12.1 (``libRlapack``: DPOTRF, DPOTRI, DGESV, DGETRF; src/modules/lapack/Lapack.c La_chol, La_chol2inv, La_solve,
det_ge_real) and the matrix products through the BLAS (src/main/array.c matprod, crossprod, symcrossprod,
symtcrossprod).  On macOS with R's vecLib option the BLAS is Accelerate, but the LAPACK is still R's own Fortran.
NumPy and SciPy on the same machine call Accelerate's LAPACK, a different factorisation with different rounding.

This module therefore translates the reference LAPACK routines R reaches (DPOTRF/DPOTRF2, DPOTRI = DTRTRI/DTRTI2 +
DLAUUM/DLAUU2, DGETRF/DGETRF2, DGETRS, DLASWP; LAPACK 3.12.1, BSD licence) into Python, and makes every BLAS call
they make, with the same arguments, on the same column-major memory, through the BLAS R loads.  On macOS that is
Accelerate's Fortran interface (``dgemm_`` ...), called here through ctypes, so the results agree with R to the last
bit.  Elsewhere SciPy's BLAS is used: the same algorithm with that BLAS's rounding.

Both branches of DPOTRF / DTRTRI / DLAUUM / DGETRF are translated: the unblocked one for order <= NB = 64 (ILAENV's
block size) and the blocked loop above it.

Used only by rma_mv (``_mv_optim``): on by default on macOS arm64 when the Accelerate symbols load, off elsewhere;
``METAFOR_MV_RLINALG=0`` / ``=1`` overrides (see ``_mv_optim._R_LINALG`` and COMPATIBILITY.md).
"""

import ctypes
import math
import sys

import numpy as np

NB = 64          # ILAENV(1, 'DPOTRF' / 'DTRTRI' / 'DLAUUM' / 'DGETRF', ...) in reference LAPACK
_SFMIN = np.finfo(float).tiny   # DLAMCH('S')

# ---------------------------------------------------------------------------------------------------------------
# BLAS access: Accelerate's Fortran symbols on macOS (what R's libRblas.vecLib.dylib re-exports); SciPy otherwise
# ---------------------------------------------------------------------------------------------------------------

_lib = None
if sys.platform == "darwin":
    try:
        _lib = ctypes.CDLL("/System/Library/Frameworks/Accelerate.framework/Accelerate")
        _lib.ddot_.restype = ctypes.c_double
        _lib.dnrm2_.restype = ctypes.c_double
        _lib.idamax_.restype = ctypes.c_int
    except OSError:  # pragma: no cover
        _lib = None

BLAS_SOURCE = "Accelerate (ctypes, Fortran interface)" if _lib is not None else "scipy.linalg.blas"

_c = ctypes.c_char_p
_I = ctypes.c_int
_D = ctypes.c_double


def _ip(v):
    return ctypes.byref(_I(int(v)))


def _dp(v):
    return ctypes.byref(_D(float(v)))


def _ptr(base, off=0):
    """Pointer to element ``off`` (in doubles) of the buffer whose first element is at address ``base``."""
    return ctypes.c_void_p(base + 8 * off)


class _Mat:
    """A column-major view: buffer ``a`` (1-d float64, contiguous), leading dimension ``ld``, element (i, j) at
    ``off + i + j * ld`` (0-based)."""
    __slots__ = ("a", "ld", "off", "base")

    def __init__(self, a, ld, off=0, base=None):
        self.a, self.ld, self.off = a, ld, off
        self.base = a.ctypes.data if base is None else base

    def at(self, i, j):
        return self.off + i + j * self.ld

    def sub(self, i, j):
        return _Mat(self.a, self.ld, self.at(i, j), self.base)

    def vec(self, i, j):
        """(buffer, base address, offset) of element (i, j), for the vector arguments of the BLAS."""
        return (self.a, self.base, self.at(i, j))

    def get(self, i, j):
        return self.a[self.at(i, j)]

    def set(self, i, j, v):
        self.a[self.at(i, j)] = v


def _v(b):
    """A whole 1-d buffer as a BLAS vector argument."""
    return (b, b.ctypes.data, 0)


def _buf(A):
    """(1-d column-major copy of A, nrow, ncol)."""
    A = np.asarray(A, dtype=float)
    if A.ndim == 1:
        A = A.reshape(-1, 1)
    return np.array(A.ravel(order="F")), A.shape[0], A.shape[1]


def _unbuf(b, n, m):
    return b.reshape((n, m), order="F").copy()


if _lib is not None:
    def dgemm(ta, tb, m, n, k, alpha, A, B, beta, C):
        if m == 0 or n == 0 or ((alpha == 0.0 or k == 0) and beta == 1.0):   # the BLAS's quick return
            return
        _lib.dgemm_(_c(ta.encode()), _c(tb.encode()), _ip(m), _ip(n), _ip(k), _dp(alpha), _ptr(A.base, A.off), _ip(A.ld),
                    _ptr(B.base, B.off), _ip(B.ld), _dp(beta), _ptr(C.base, C.off), _ip(C.ld))

    def dgemv(t, m, n, alpha, A, x, incx, beta, y, incy):
        """x, y: (buffer, offset)."""
        if m == 0 or n == 0:
            return
        _lib.dgemv_(_c(t.encode()), _ip(m), _ip(n), _dp(alpha), _ptr(A.base, A.off), _ip(A.ld), _ptr(x[1], x[2]), _ip(incx),
                    _dp(beta), _ptr(y[1], y[2]), _ip(incy))

    def dsyrk(uplo, t, n, k, alpha, A, beta, C):
        if n == 0 or ((alpha == 0.0 or k == 0) and beta == 1.0):   # the BLAS's quick return
            return
        _lib.dsyrk_(_c(uplo.encode()), _c(t.encode()), _ip(n), _ip(k), _dp(alpha), _ptr(A.base, A.off), _ip(A.ld), _dp(beta),
                    _ptr(C.base, C.off), _ip(C.ld))

    def dtrsm(side, uplo, ta, diag, m, n, alpha, A, B):
        if m == 0 or n == 0:
            return
        _lib.dtrsm_(_c(side.encode()), _c(uplo.encode()), _c(ta.encode()), _c(diag.encode()), _ip(m), _ip(n), _dp(alpha),
                    _ptr(A.base, A.off), _ip(A.ld), _ptr(B.base, B.off), _ip(B.ld))

    def dtrmm(side, uplo, ta, diag, m, n, alpha, A, B):
        if m == 0 or n == 0:
            return
        _lib.dtrmm_(_c(side.encode()), _c(uplo.encode()), _c(ta.encode()), _c(diag.encode()), _ip(m), _ip(n), _dp(alpha),
                    _ptr(A.base, A.off), _ip(A.ld), _ptr(B.base, B.off), _ip(B.ld))

    def dtrmv(uplo, t, diag, n, A, x, incx):
        if n == 0:
            return
        _lib.dtrmv_(_c(uplo.encode()), _c(t.encode()), _c(diag.encode()), _ip(n), _ptr(A.base, A.off), _ip(A.ld),
                    _ptr(x[1], x[2]), _ip(incx))

    def ddot(n, x, incx, y, incy):
        if n <= 0:
            return 0.0
        return float(_lib.ddot_(_ip(n), _ptr(x[1], x[2]), _ip(incx), _ptr(y[1], y[2]), _ip(incy)))

    def dscal(n, alpha, x, incx):
        if n <= 0:
            return
        _lib.dscal_(_ip(n), _dp(alpha), _ptr(x[1], x[2]), _ip(incx))

    def idamax(n, x, incx):
        """1-based, as the BLAS."""
        if n <= 0:
            return 0
        return int(_lib.idamax_(_ip(n), _ptr(x[1], x[2]), _ip(incx)))
else:  # pragma: no cover - non-macOS: same calls through SciPy's BLAS on copies of the operands
    from scipy.linalg import blas as _B

    def _view(M, m, n):
        idx = M.off + np.arange(m)[:, None] + M.ld * np.arange(n)[None, :]
        return idx

    def _gm(M, m, n):
        return np.asfortranarray(M.a[_view(M, m, n)])

    def _pm(M, m, n, V):
        M.a[_view(M, m, n)] = V

    def dgemm(ta, tb, m, n, k, alpha, A, B, beta, C):
        if m == 0 or n == 0 or ((alpha == 0.0 or k == 0) and beta == 1.0):   # the BLAS's quick return
            return
        Am = _gm(A, *((m, k) if ta == "N" else (k, m)))
        Bm = _gm(B, *((k, n) if tb == "N" else (n, k)))
        Cm = _gm(C, m, n)
        _pm(C, m, n, _B.dgemm(alpha, Am, Bm, beta, Cm, trans_a=int(ta != "N"), trans_b=int(tb != "N")))

    def _vec(x, n, inc):
        return x[0][x[2] + inc * np.arange(n)]

    def _pvec(x, n, inc, v):
        x[0][x[2] + inc * np.arange(n)] = v

    def dgemv(t, m, n, alpha, A, x, incx, beta, y, incy):
        if m == 0 or n == 0:
            return
        lx, ly = (n, m) if t == "N" else (m, n)
        Am = _gm(A, m, n)
        _pvec(y, ly, incy, _B.dgemv(alpha, Am, _vec(x, lx, incx), beta, _vec(y, ly, incy), trans=int(t != "N")))

    def dsyrk(uplo, t, n, k, alpha, A, beta, C):
        if n == 0 or ((alpha == 0.0 or k == 0) and beta == 1.0):   # the BLAS's quick return
            return
        Am = _gm(A, *((n, k) if t == "N" else (k, n)))
        Cm = _gm(C, n, n)
        _pm(C, n, n, _B.dsyrk(alpha, Am, beta, Cm, trans=int(t != "N"), lower=int(uplo == "L")))

    def dtrsm(side, uplo, ta, diag, m, n, alpha, A, B):
        if m == 0 or n == 0:
            return
        na = m if side == "L" else n
        _pm(B, m, n, _B.dtrsm(alpha, _gm(A, na, na), _gm(B, m, n), side=int(side != "L"), lower=int(uplo == "L"),
                              trans_a=int(ta != "N"), diag=int(diag == "U")))

    def dtrmm(side, uplo, ta, diag, m, n, alpha, A, B):
        if m == 0 or n == 0:
            return
        na = m if side == "L" else n
        _pm(B, m, n, _B.dtrmm(alpha, _gm(A, na, na), _gm(B, m, n), side=int(side != "L"), lower=int(uplo == "L"),
                              trans_a=int(ta != "N"), diag=int(diag == "U")))

    def dtrmv(uplo, t, diag, n, A, x, incx):
        if n == 0:
            return
        _pvec(x, n, incx, _B.dtrmv(_gm(A, n, n), _vec(x, n, incx), lower=int(uplo == "L"), trans=int(t != "N"),
                                   diag=int(diag == "U")))

    def ddot(n, x, incx, y, incy):
        if n <= 0:
            return 0.0
        return float(_B.ddot(_vec(x, n, incx), _vec(y, n, incy)))

    def dscal(n, alpha, x, incx):
        if n <= 0:
            return
        _pvec(x, n, incx, alpha * _vec(x, n, incx))

    def idamax(n, x, incx):
        if n <= 0:
            return 0
        return int(_B.idamax(_vec(x, n, incx))) + 1


# ---------------------------------------------------------------------------------------------------------------
# reference LAPACK 3.12.1 (the routines R 4.6.0's libRlapack runs for these calls)
# ---------------------------------------------------------------------------------------------------------------

def dpotrf2_u(n, A):
    """DPOTRF2 (recursive Cholesky), UPLO = 'U'.  Returns INFO (0 or the order of the failing leading minor)."""
    if n == 0:
        return 0
    if n == 1:
        a = A.get(0, 0)
        if a <= 0.0 or math.isnan(a):
            return 1
        A.set(0, 0, math.sqrt(a))
        return 0
    n1 = n // 2
    n2 = n - n1
    info = dpotrf2_u(n1, A)
    if info != 0:
        return info
    dtrsm("L", "U", "T", "N", n1, n2, 1.0, A, A.sub(0, n1))
    dsyrk("U", "T", n2, n1, -1.0, A.sub(0, n1), 1.0, A.sub(n1, n1))
    info = dpotrf2_u(n2, A.sub(n1, n1))
    return info + n1 if info != 0 else 0


def dpotrf_u(n, A):
    """DPOTRF, UPLO = 'U' (DPOTRF2 for n <= NB, else the blocked loop)."""
    if NB >= n:
        return dpotrf2_u(n, A)
    for j in range(0, n, NB):
        jb = min(NB, n - j)
        dsyrk("U", "T", jb, j, -1.0, A.sub(0, j), 1.0, A.sub(j, j))
        info = dpotrf2_u(jb, A.sub(j, j))
        if info != 0:
            return info + j
        if j + jb < n:
            dgemm("T", "N", jb, n - j - jb, j, -1.0, A.sub(0, j), A.sub(0, j + jb), 1.0, A.sub(j, j + jb))
            dtrsm("L", "U", "T", "N", jb, n - j - jb, 1.0, A.sub(j, j), A.sub(j, j + jb))
    return 0


def dtrti2_un(n, A):
    """DTRTI2, UPLO = 'U', DIAG = 'N'."""
    for j in range(n):
        A.set(j, j, 1.0 / A.get(j, j))
        ajj = -A.get(j, j)
        dtrmv("U", "N", "N", j, A, A.vec(0, j), 1)
        dscal(j, ajj, A.vec(0, j), 1)
    return 0


def dtrtri_un(n, A):
    for i in range(n):
        if A.get(i, i) == 0.0:
            return i + 1
    if NB >= n:
        return dtrti2_un(n, A)
    for j in range(0, n, NB):
        jb = min(NB, n - j)
        dtrmm("L", "U", "N", "N", j, jb, 1.0, A, A.sub(0, j))
        dtrsm("R", "U", "N", "N", j, jb, -1.0, A.sub(j, j), A.sub(0, j))
        dtrti2_un(jb, A.sub(j, j))
    return 0


def dlauu2_u(n, A):
    """DLAUU2, UPLO = 'U'."""
    for i in range(n):
        aii = A.get(i, i)
        if i < n - 1:
            A.set(i, i, ddot(n - i, A.vec(i, i), A.ld, A.vec(i, i), A.ld))
            dgemv("N", i, n - i - 1, 1.0, A.sub(0, i + 1), A.vec(i, i + 1), A.ld, aii, A.vec(0, i), 1)
        else:
            dscal(i + 1, aii, A.vec(0, i), 1)


def dlauum_u(n, A):
    if NB >= n:
        dlauu2_u(n, A)
        return
    for i in range(0, n, NB):
        ib = min(NB, n - i)
        dtrmm("R", "U", "T", "N", i, ib, 1.0, A.sub(i, i), A.sub(0, i))
        dlauu2_u(ib, A.sub(i, i))
        if i + ib < n:
            dgemm("N", "T", i, ib, n - i - ib, 1.0, A.sub(0, i + ib), A.sub(i, i + ib), 1.0, A.sub(0, i))
            dsyrk("U", "N", ib, n - i - ib, 1.0, A.sub(i, i + ib), 1.0, A.sub(i, i))


def dpotri_u(n, A):
    info = dtrtri_un(n, A)
    if info > 0:
        return info
    dlauum_u(n, A)
    return 0


def dlaswp(n, A, k1, k2, ipiv):
    """DLASWP with INCX = 1 (k1, k2 1-based, ipiv 1-based values; pure row interchanges)."""
    if n <= 0:
        return
    cols = A.off + A.ld * np.arange(n)
    for i in range(k1 - 1, k2):
        ip = ipiv[i] - 1
        if ip != i:
            ri, rp = cols + i, cols + ip
            tmp = A.a[ri].copy()
            A.a[ri] = A.a[rp]
            A.a[rp] = tmp


def dgetrf2(m, n, A, ipiv, poff=0):
    """DGETRF2 (recursive LU with partial pivoting).  ipiv: int list (1-based values), written at poff.."""
    if m == 0 or n == 0:
        return 0
    info = 0
    if m == 1:
        ipiv[poff] = 1
        if A.get(0, 0) == 0.0:
            info = 1
    elif n == 1:
        i = idamax(m, A.vec(0, 0), 1)
        ipiv[poff] = i
        if A.get(i - 1, 0) != 0.0:
            if i != 1:
                t = A.get(0, 0)
                A.set(0, 0, A.get(i - 1, 0))
                A.set(i - 1, 0, t)
            if abs(A.get(0, 0)) >= _SFMIN:
                dscal(m - 1, 1.0 / A.get(0, 0), A.vec(1, 0), 1)
            else:
                for ii in range(1, m):
                    A.set(ii, 0, A.get(ii, 0) / A.get(0, 0))
        else:
            info = 1
    else:
        n1 = min(m, n) // 2
        n2 = n - n1
        iinfo = dgetrf2(m, n1, A, ipiv, poff)
        if info == 0 and iinfo > 0:
            info = iinfo
        sub = ipiv[poff:poff + n1]
        dlaswp(n2, A.sub(0, n1), 1, n1, sub)
        dtrsm("L", "L", "N", "U", n1, n2, 1.0, A, A.sub(0, n1))
        dgemm("N", "N", m - n1, n2, n1, -1.0, A.sub(n1, 0), A.sub(0, n1), 1.0, A.sub(n1, n1))
        iinfo = dgetrf2(m - n1, n2, A.sub(n1, n1), ipiv, poff + n1)
        if info == 0 and iinfo > 0:
            info = iinfo + n1
        for i in range(n1, min(m, n)):
            ipiv[poff + i] += n1
        dlaswp(n1, A, n1 + 1, min(m, n), ipiv[poff:poff + min(m, n)])
    return info


def dgetrf(m, n, A, ipiv):
    """DGETRF (DGETRF2 for min(m, n) <= NB, else the blocked loop).  ipiv: 1-based values."""
    mn = min(m, n)
    if NB >= mn:
        return dgetrf2(m, n, A, ipiv, 0)
    info = 0
    for j in range(0, mn, NB):
        jb = min(mn - j, NB)
        iinfo = dgetrf2(m - j, jb, A.sub(j, j), ipiv, j)
        if info == 0 and iinfo > 0:
            info = iinfo + j
        for i in range(j, min(m, j + jb)):
            ipiv[i] += j
        dlaswp(j, A, j + 1, j + jb, ipiv)
        if j + jb < n:
            dlaswp(n - j - jb, A.sub(0, j + jb), j + 1, j + jb, ipiv)
            dtrsm("L", "L", "N", "U", jb, n - j - jb, 1.0, A.sub(j, j), A.sub(j, j + jb))
            if j + jb < m:
                dgemm("N", "N", m - j - jb, n - j - jb, jb, -1.0, A.sub(j + jb, j), A.sub(j, j + jb), 1.0, A.sub(j + jb, j + jb))
    return info


def dgetrs_n(n, nrhs, A, ipiv, B):
    """DGETRS, TRANS = 'N'."""
    dlaswp(nrhs, B, 1, n, ipiv)
    dtrsm("L", "L", "N", "U", n, nrhs, 1.0, A, B)
    dtrsm("L", "U", "N", "N", n, nrhs, 1.0, A, B)


# ---------------------------------------------------------------------------------------------------------------
# R's wrappers (R 4.6.0)
# ---------------------------------------------------------------------------------------------------------------

class RLinAlgError(ValueError):
    pass


def _finite(*xs):
    return all(bool(np.all(np.isfinite(x))) for x in xs)


def chol(A):
    """R: chol(A) (La_chol, pivot = FALSE): zero the lower triangle, DPOTRF('U').  Raises RLinAlgError with R's
    message when a leading minor is not positive."""
    A = np.asarray(A, dtype=float)
    n, m = A.shape
    if n != m:
        raise RLinAlgError("'a' must be a square matrix")
    b = np.array(np.triu(np.asarray(A, dtype=float).reshape(n, n)).ravel(order="F"))
    M = _Mat(b, n)
    info = dpotrf_u(n, M)
    if info != 0:
        raise RLinAlgError("the leading minor of order %d is not positive" % info)
    return _unbuf(b, n, n)


def chol2inv(R):
    """R: chol2inv(R) (La_chol2inv, size = ncol): copy the upper triangle, DPOTRI('U'), mirror."""
    R = np.asarray(R, dtype=float)
    n = R.shape[1]
    b = np.array(np.triu(R[:n, :n]).ravel(order="F"))
    M = _Mat(b, n)
    info = dpotri_u(n, M)
    if info != 0:
        raise RLinAlgError("element (%d, %d) is zero, so the inverse cannot be computed" % (info, info))
    out = _unbuf(b, n, n)
    iu = np.triu_indices(n, 1)
    out[(iu[1], iu[0])] = out[iu]
    return out


def det_modulus(A):
    """R: determinant(A, logarithm = TRUE)$modulus (det_ge_real: DGETRF, then sum of log|U_ii| in order)."""
    b, n, m = _buf(A)
    M = _Mat(b, n)
    ipiv = [0] * n
    info = dgetrf(n, n, M, ipiv)
    if info > 0:
        return -math.inf
    s = 0.0
    for i in range(n):
        d = b[i * (n + 1)]
        s += math.log(-d if d < 0 else d)
    return s


def solve(A, B):
    """R: solve(A, B) (La_solve: DGESV = DGETRF + DGETRS; the rcond check is not made here, it does not change the
    values).  Raises RLinAlgError when A is exactly singular."""
    a, n, m = _buf(A)
    bb, nb, nrhs = _buf(B)
    M = _Mat(a, n)
    ipiv = [0] * n
    info = dgetrf(n, n, M, ipiv)
    if info > 0:
        raise RLinAlgError("Lapack routine dgesv: system is exactly singular: U[%d,%d] = 0" % (info, info))
    dgetrs_n(n, nrhs, M, ipiv, _Mat(bb, nb))
    return _unbuf(bb, nb, nrhs)


def _simple(x, y):
    """R's simple_matprod (NaN/Inf present): plain loops, accumulated left to right."""
    n, k = x.shape
    m = y.shape[1]
    z = np.empty((n, m))
    with np.errstate(invalid="ignore", over="ignore"):
        for i in range(n):
            for j in range(m):
                s = 0.0
                for kk in range(k):
                    s += x[i, kk] * y[kk, j]
                z[i, j] = s
    return z


def mm(x, y):
    """R: x %*% y (matprod): dgemv for a matrix-vector or vector-matrix product, dgemm otherwise."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim == 1:
        x = x.reshape(1, -1)
    if y.ndim == 1:
        y = y.reshape(-1, 1)
    nrx, ncx = x.shape
    nry, ncy = y.shape
    if ncx != nry:
        raise ValueError("non-conformable arguments")
    if nrx == 0 or ncx == 0 or ncy == 0:
        return np.zeros((nrx, ncy))
    if not _finite(x, y):
        return _simple(x, y)
    bx, _, _ = _buf(x)
    by, _, _ = _buf(y)
    z = np.zeros(nrx * ncy)
    if ncy == 1:
        dgemv("N", nrx, ncx, 1.0, _Mat(bx, nrx), _v(by), 1, 0.0, _v(z), 1)
    elif nrx == 1:
        dgemv("T", nry, ncy, 1.0, _Mat(by, nry), _v(bx), 1, 0.0, _v(z), 1)
    else:
        dgemm("N", "N", nrx, ncy, ncx, 1.0, _Mat(bx, nrx), _Mat(by, nry), 0.0, _Mat(z, nrx))
    return _unbuf(z, nrx, ncy)


def crossprod(x, y=None):
    """R: crossprod(x, y) (= t(x) %*% y); crossprod(x) is symcrossprod (dsyrk 'U','T', then mirrored)."""
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x.reshape(-1, 1)
    nrx, ncx = x.shape
    bx, _, _ = _buf(x)
    if y is None:
        if not _finite(x):
            return _simple(np.ascontiguousarray(x.T), x)
        z = np.zeros(ncx * ncx)
        dsyrk("U", "T", ncx, nrx, 1.0, _Mat(bx, nrx), 0.0, _Mat(z, ncx))
        out = _unbuf(z, ncx, ncx)
        iu = np.triu_indices(ncx, 1)
        out[(iu[1], iu[0])] = out[iu]
        return out
    y = np.asarray(y, dtype=float)
    if y.ndim == 1:
        y = y.reshape(-1, 1)
    nry, ncy = y.shape
    if nrx != nry:
        raise ValueError("non-conformable arguments")
    if not _finite(x, y):
        return _simple(np.ascontiguousarray(x.T), y)
    by, _, _ = _buf(y)
    z = np.zeros(ncx * ncy)
    if ncy == 1:
        dgemv("T", nrx, ncx, 1.0, _Mat(bx, nrx), _v(by), 1, 0.0, _v(z), 1)
    elif ncx == 1:
        dgemv("T", nry, ncy, 1.0, _Mat(by, nry), _v(bx), 1, 0.0, _v(z), 1)
    else:
        dgemm("T", "N", ncx, ncy, nrx, 1.0, _Mat(bx, nrx), _Mat(by, nry), 0.0, _Mat(z, ncx))
    return _unbuf(z, ncx, ncy)


def tcrossprod1(x):
    """R: tcrossprod(x) (symtcrossprod: dsyrk 'U','N', then mirrored)."""
    x = np.asarray(x, dtype=float)
    nr, nc = x.shape
    if not _finite(x):
        return _simple(x, np.ascontiguousarray(x.T))
    bx, _, _ = _buf(x)
    z = np.zeros(nr * nr)
    dsyrk("U", "N", nr, nc, 1.0, _Mat(bx, nr), 0.0, _Mat(z, nr))
    out = _unbuf(z, nr, nr)
    iu = np.triu_indices(nr, 1)
    out[(iu[1], iu[0])] = out[iu]
    return out


def rmean(x):
    """R: mean() of doubles (summary.c: sum / n, then one correction pass; long double = double on arm64)."""
    x = np.ravel(np.asarray(x, dtype=float)).tolist()
    n = len(x)
    s = 0.0
    for v in x:
        s += v
    s /= n
    if math.isfinite(s):
        t = 0.0
        for v in x:
            t += v - s
        s += t / n
    return s


def rsum(x):
    """R: sum() of doubles, left to right (long double = double on arm64)."""
    s = 0.0
    for v in np.ravel(np.asarray(x, dtype=float)).tolist():
        s += v
    return s


def rvar(x):
    """R: var(x) of a numeric vector without NAs (cov.c, complete case: two-pass mean as mean(), then
    sum((x - m) * (x - m)) / (n - 1))."""
    x = np.ravel(np.asarray(x, dtype=float)).tolist()
    n = len(x)
    s = 0.0
    for v in x:
        s += v
    m = s / n
    if math.isfinite(m):
        s = 0.0
        for v in x:
            s += v - m
        m = m + s / n
    s = 0.0
    for v in x:
        d = v - m
        s += d * d
    return s / (n - 1)


# ---------------------------------------------------------------------------------------------------------------
# nlminb's two BLAS calls (PORT DD7TPR = ddot, DV2NRM = dnrm2) through the BLAS R loads (owner ruling R-b2, 15 Dec 2026)
# ---------------------------------------------------------------------------------------------------------------

def nlminb_ddot(p, x, y):
    """ddot_(p, x, 1, y, 1) of Accelerate (R's vecLib BLAS), for the PORT routine DD7TPR."""
    if p <= 0:
        return np.float64(0.0)
    a = np.ascontiguousarray(x[:p], dtype=np.float64)
    b = np.ascontiguousarray(y[:p], dtype=np.float64)
    one = _I(1)
    return np.float64(_lib.ddot_(_ip(p), a.ctypes.data_as(ctypes.c_void_p), ctypes.byref(one),
                                 b.ctypes.data_as(ctypes.c_void_p), ctypes.byref(one)))


def nlminb_dnrm2(n, x):
    """dnrm2_(n, x, 1) of Accelerate (R's vecLib BLAS), for the PORT routine DV2NRM."""
    if n <= 0:
        return np.float64(0.0)
    a = np.ascontiguousarray(x[:n], dtype=np.float64)
    return np.float64(_lib.dnrm2_(_ip(n), a.ctypes.data_as(ctypes.c_void_p), ctypes.byref(_I(1))))
