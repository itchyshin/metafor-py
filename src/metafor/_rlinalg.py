# SPDX-License-Identifier: GPL-2.0-or-later
"""R's own matrix arithmetic, call for call: ``%*%``, ``crossprod()``, ``tcrossprod()`` and metafor's
``.invcalc()``.

R does matrix products through the BLAS (``dgemm``, ``dgemv``, ``dsyrk``; R 4.6.0 src/main/array.c, matprod,
crossprod, symtcrossprod) and ``qr()`` / ``qr.coef()`` through LINPACK ``dqrdc2`` / ``dqrsl`` (R 4.6.0
src/appl/dqrdc2.f, dqrsl.f, dqrutl.f), which call the BLAS ``dnrm2``, ``ddot``, ``daxpy``, ``dscal``, ``dcopy``.
The functions here make the same calls, in the same order, on the same column-major memory layout (a column of an
``n``-row matrix starts ``8 n`` bytes after the previous one; a LINPACK call on ``x(l, j)`` starts ``l`` elements
into that column), through ``scipy.linalg.blas``.  Where SciPy links the same BLAS as R (Accelerate / vecLib on
macOS), results agree with R to the last bit; elsewhere they are the same algorithm with that BLAS's rounding.

Matrices with a non-finite value take R's NaN-safe path (``simple_matprod``: plain triple loop), as R does.
"""

import contextlib
import math

import numpy as np
from scipy.linalg import blas as _B

# Memory alignment of R's work arrays (rma.ls, D-287 stage S2).  vecLib's ddot and dnrm2 return different last bits for a vector at an address
# that is 8 mod 16 than for one that is 16-aligned, and R's .Fortran() copies of a matrix of at most 16 doubles (128 bytes) come from R's small-vector
# pools, whose data start 8 mod 16 (R_PAGE header of 8 bytes), while the copies of larger matrices come from malloc and are 16-aligned (measured:
# qr() and qr.coef() of 792 random matrices, 3 to 24 rows, 1 to 3 columns: every one with at most 16 elements matches with an 8 mod 16 base, every
# larger one with a 16-aligned base).  invcalc() allocates the matrix it factorises, and the right-hand side of qr.coef, at that alignment when the
# flag is on.  Off by default (the earlier copies, 16-aligned by NumPy's allocator); rma_uni(scale=) turns it on inside its R-order scope on macOS
# arm64 (see rma_uni._ls_r_scope).
_R_ALIGN = [False]


@contextlib.contextmanager
def r_alloc_alignment(on=True):
    """Within the block, invcalc() puts its work matrices at the alignment of R's copies (see _R_ALIGN)."""
    saved = _R_ALIGN[0]
    _R_ALIGN[0] = bool(on)
    try:
        yield
    finally:
        _R_ALIGN[0] = saved


def _ralloc(a):
    """A Fortran-ordered copy of ``a`` whose data pointer has R's alignment for an array of that size (see _R_ALIGN)."""
    a = np.asarray(a, dtype=float)
    if not _R_ALIGN[0] or a.size == 0:
        return np.asfortranarray(a.copy())
    want = 8 if a.size <= 16 else 0
    buf = np.empty(a.size + 2)
    off = 0
    while (buf.ctypes.data + 8 * off) % 16 != want:
        off += 1
    v = buf[off:off + a.size].reshape(a.shape, order="F")
    v[...] = a
    return v


def _f(a):
    return np.asfortranarray(np.asarray(a, dtype=float))


def _finite(a):
    return bool(np.all(np.isfinite(a)))


def _simple_matprod(x, y):
    """R's simple_matprod: z[i, j] = sum_k x[i, k] * y[k, j], accumulated left to right in long double (a double on
    arm64)."""
    n, m = x.shape[0], y.shape[1]
    z = np.empty((n, m))
    with np.errstate(invalid="ignore", over="ignore"):
        for i in range(n):
            for j in range(m):
                s = 0.0
                for kk in range(x.shape[1]):
                    s += x[i, kk] * y[kk, j]
                z[i, j] = s
    return z


def mm(x, y):
    """R: x %*% y for two matrices (2-d arrays); returns a 2-d array."""
    x = _f(x)
    y = _f(y)
    if x.shape[1] != y.shape[0]:
        raise ValueError("non-conformable arguments")
    if x.size == 0 or y.size == 0:
        return np.zeros((x.shape[0], y.shape[1]))
    if not (_finite(x) and _finite(y)):
        return _simple_matprod(x, y)
    if y.shape[1] == 1:   # matrix-vector or dot product: dgemv("N")
        return _B.dgemv(1.0, x, y[:, 0]).reshape(-1, 1)
    if x.shape[0] == 1:   # vector-matrix: dgemv("T") on y
        return _B.dgemv(1.0, y, x[0, :], trans=1).reshape(1, -1)
    return np.asarray(_B.dgemm(1.0, x, y))


def crossprod(x, y):
    """R: crossprod(x, y) = t(x) %*% y for two matrices."""
    x = _f(x)
    y = _f(y)
    if x.shape[0] != y.shape[0]:
        raise ValueError("non-conformable arguments")
    if x.size == 0 or y.size == 0:
        return np.zeros((x.shape[1], y.shape[1]))
    if not (_finite(x) and _finite(y)):
        return _simple_matprod(np.ascontiguousarray(x.T), y)
    if y.shape[1] == 1:   # dgemv("T") on x
        return _B.dgemv(1.0, x, y[:, 0], trans=1).reshape(-1, 1)
    if x.shape[1] == 1:   # dgemv("T") on y
        return _B.dgemv(1.0, y, x[:, 0], trans=1).reshape(1, -1)
    return np.asarray(_B.dgemm(1.0, x, y, trans_a=1))


def tcrossprod1(x):
    """R: tcrossprod(x) = x %*% t(x) (dsyrk on the upper triangle, then mirrored)."""
    x = _f(x)
    n = x.shape[0]
    if x.size == 0:
        return np.zeros((n, n))
    if not _finite(x):
        return _simple_matprod(x, np.ascontiguousarray(x.T))
    z = np.array(_B.dsyrk(1.0, x, trans=0, lower=0))
    iu = np.triu_indices(n, 1)
    z[(iu[1], iu[0])] = z[iu]
    return z


def tcrossprod(x, y):
    """R: tcrossprod(x, y) = x %*% t(y) for two matrices."""
    x = _f(x)
    y = _f(y)
    if x.shape[1] != y.shape[1]:
        raise ValueError("non-conformable arguments")
    if x.size == 0 or y.size == 0:
        return np.zeros((x.shape[0], y.shape[0]))
    if not (_finite(x) and _finite(y)):
        return _simple_matprod(x, np.ascontiguousarray(y.T))
    if y.shape[0] == 1:   # dgemv("N") on x
        return _B.dgemv(1.0, x, y[0, :]).reshape(-1, 1)
    if x.shape[0] == 1:   # dgemv("N") on y
        return _B.dgemv(1.0, y, x[0, :]).reshape(1, -1)
    return np.asarray(_B.dgemm(1.0, x, y, trans_b=1))


def rsum(x):
    """R: sum() of doubles, accumulated left to right in R's (column-major) element order (R's long double is a
    double on arm64)."""
    s = 0.0
    for v in np.ravel(np.asarray(x, dtype=float), order="F").tolist():
        s += v
    return s


def rtr(A):
    """metafor .tr(): sum(diag(A))."""
    return rsum(np.diag(np.asarray(A, dtype=float)))


def center(y):
    """R: scale(y, center = TRUE, scale = FALSE) for a vector: y minus colMeans(y, na.rm = TRUE) (the sum of the
    non-missing values, then divided by their number)."""
    y = np.asarray(y, dtype=float)
    ok = ~np.isnan(y)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = rsum(y[ok]) / float(ok.sum()) if ok.any() else np.nan
        return y - m


def P_matrix(W, X, stXWX):
    """metafor's W - W %*% X %*% stXWX %*% crossprod(X, W)."""
    return np.asarray(W, dtype=float) - mm(mm(mm(W, X), stXWX), crossprod(X, W))


def quadform(Y, A):
    """R: c(crossprod(Y, A) %*% Y) for a vector Y held as a one-column matrix."""
    Y = np.asarray(Y, dtype=float).reshape(-1, 1)
    return float(mm(crossprod(Y, A), Y)[0, 0])


def wls_beta(st, X, W, Y):
    """metafor's stXWX %*% crossprod(X, W) %*% Y, as a vector."""
    return mm(mm(st, crossprod(X, W)), np.asarray(Y, dtype=float).reshape(-1, 1))[:, 0]


def xb(X, b):
    """R: c(X %*% b)."""
    return mm(X, np.asarray(b, dtype=float).reshape(-1, 1))[:, 0]


# ---------------------------------------------------------------------------------------------------------------
# LINPACK QR (R's qr.default with LAPACK = FALSE) and qr.coef
# ---------------------------------------------------------------------------------------------------------------

def dqrdc2(x, tol=1e-7):
    """R 4.6.0 src/appl/dqrdc2.f on the Fortran-ordered array ``x`` (overwritten by the compact QR).  Returns
    (qraux, pivot (0-based), rank)."""
    n, p = x.shape
    qraux = np.zeros(p)
    work = np.zeros((p, 2))
    for j in range(p):
        qraux[j] = _B.dnrm2(x[:, j], n=n)
        work[j, 0] = qraux[j]
        work[j, 1] = qraux[j] if qraux[j] != 0 else 1.0
    jpvt = list(range(p))
    k = p + 1
    for l in range(min(n, p)):
        # cycle the columns from l to p left-to-right until one with non-negligible norm is located
        while not (l + 1 >= k or qraux[l] >= work[l, 1] * tol):
            order = list(range(l)) + list(range(l + 1, p)) + [l]
            x[:, :] = x[:, order]
            qraux[:] = qraux[order]
            work[:, :] = work[order, :]
            jpvt = [jpvt[i] for i in order]
            k -= 1
        if l == n - 1:
            break
        xl = x[:, l]
        nrmxl = _B.dnrm2(xl, n=n - l, offx=l)
        if nrmxl == 0:
            continue
        if xl[l] != 0:
            nrmxl = math.copysign(nrmxl, xl[l])
        _B.dscal(1.0 / nrmxl, xl, n=n - l, offx=l)
        xl[l] = 1.0 + xl[l]
        for j in range(l + 1, p):
            xj = x[:, j]
            t = -_B.ddot(xl, xj, n=n - l, offx=l, offy=l) / xl[l]
            _B.daxpy(xl, xj, n=n - l, a=t, offx=l, offy=l)
            if qraux[j] != 0:
                tt = max(1.0 - (abs(xj[l]) / qraux[j]) ** 2, 0.0)
                if abs(tt) < 1e-6:     # modified 9/99 by doug and ross
                    qraux[j] = _B.dnrm2(xj, n=n - l - 1, offx=l + 1)
                    work[j, 0] = qraux[j]
                else:
                    qraux[j] = qraux[j] * math.sqrt(tt)
        qraux[l] = xl[l]
        xl[l] = -nrmxl
    return qraux, jpvt, min(k - 1, n)


def dqrcf(x, qraux, k, y):
    """R 4.6.0 src/appl/dqrutl.f dqrcf: dqrsl(job = 100) on every column of ``y`` (Fortran n x ny, overwritten by
    Q'y); returns the k x ny coefficients."""
    n = x.shape[0]
    ny = y.shape[1]
    b = np.zeros((k, ny), order="F")
    ju = min(k, n - 1)
    for c in range(ny):
        qty = y[:, c]
        bc = b[:, c]
        if ju == 0:            # n = 1: dqrsl's special case
            if x[0, 0] == 0:
                raise ValueError("exact singularity in 'qr.coef'")
            bc[0] = qty[0] / x[0, 0]
            continue
        for j in range(ju):
            if qraux[j] == 0:
                continue
            xj = x[:, j]
            temp = xj[j]
            xj[j] = qraux[j]
            t = -_B.ddot(xj, qty, n=n - j, offx=j, offy=j) / xj[j]
            _B.daxpy(xj, qty, n=n - j, a=t, offx=j, offy=j)
            xj[j] = temp
        _B.dcopy(qty, bc, n=k)
        for j in range(k - 1, -1, -1):
            if x[j, j] == 0:
                raise ValueError("exact singularity in 'qr.coef'")
            bc[j] = bc[j] / x[j, j]
            if j > 0:
                _B.daxpy(x[:, j], bc, n=j, a=-bc[j])
    return b


def invcalc(X, W, k):
    """metafor .invcalc(X, W, k): tcrossprod(qr.solve(sqrt(W) %*% X, diag(k)))."""
    X = np.asarray(X, dtype=float)
    W = np.asarray(W, dtype=float)
    with np.errstate(invalid="ignore"):
        sW = np.sqrt(W)
    sWX = mm(sW, X)
    if not _finite(sWX):   # .Fortran(dqrdc2) without NAOK
        raise ValueError("NA/NaN/Inf in foreign function call (arg 1)")
    n, p = sWX.shape
    qr = _ralloc(sWX)
    qraux, jpvt, rank = dqrdc2(qr, 1e-7)
    if rank != min(n, p):
        raise ValueError("singular matrix 'a' in solve")
    y = _ralloc(np.eye(k))
    coef = dqrcf(qr, qraux, rank, y)
    res = np.zeros((p, k), order="F")
    res[jpvt[:rank], :] = coef
    return tcrossprod1(res)

