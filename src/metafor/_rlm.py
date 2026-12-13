# SPDX-License-Identifier: GPL-2.0-or-later
"""R's weighted ``lm()`` and the standard errors of ``summary.lm()``, step for step.

``lm(y ~ 0 + X, weights = w)`` is ``lm.wfit()``: ``.Call(C_Cdqrls, x * sqrt(w), y * sqrt(w), tol = 1e-7)``, which runs LINPACK ``dqrdc2`` on the weighted model
matrix and ``dqrsl`` (job 1110: Q'y, the coefficients, the residuals) on the weighted response (R 4.6.0 src/appl/dqrls.f, dqrdc2.f, dqrsl.f; the BLAS calls ``dnrm2``,
``ddot``, ``daxpy``, ``dscal``, ``dcopy`` are made in the order of the Fortran).  ``summary.lm()`` then takes ``rss = sum(w * r^2)``, ``resvar = rss / rdf`` and
``se = sqrt(diag(chol2inv(R)) * resvar)`` with ``R`` the upper triangle of the compact QR.  Where the response is exactly constant (all ``yi`` equal) the slope and its
statistic are rounding errors, and only the same arithmetic reproduces R's number; a normal-equations solve gives another one.
"""
import math

import numpy as np
from scipy.linalg import blas as _B
from scipy.linalg import lapack as _L


def _dqrdc2(x, tol=1e-7):
    """R 4.6.0 src/appl/dqrdc2.f on the Fortran-ordered array ``x`` (overwritten by the compact QR).  Returns (qraux, pivot (0-based), rank)."""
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


def _dqrsl(x, qraux, k, y):
    """R 4.6.0 src/appl/dqrsl.f with job = 1110 on one response: returns (qty, b, rsd)."""
    n = x.shape[0]
    qty = np.array(y, dtype=float)
    ju = min(k, n - 1)
    if ju == 0:
        rsd = np.zeros(n)
        return qty, np.array([qty[0] / x[0, 0]]), rsd
    for j in range(ju):
        if qraux[j] == 0:
            continue
        xj = x[:, j]
        temp = xj[j]
        xj[j] = qraux[j]
        t = -_B.ddot(xj, qty, n=n - j, offx=j, offy=j) / xj[j]
        _B.daxpy(xj, qty, n=n - j, a=t, offx=j, offy=j)
        xj[j] = temp
    b = np.array(qty[:k])
    rsd = np.zeros(n)
    if k < n:
        rsd[k:] = qty[k:]
    for j in range(k - 1, -1, -1):
        b[j] = b[j] / x[j, j]
        if j > 0:
            _B.daxpy(x[:, j], b, n=j, a=-b[j])
    for j in range(ju - 1, -1, -1):
        if qraux[j] == 0:
            continue
        xj = x[:, j]
        temp = xj[j]
        xj[j] = qraux[j]
        t = -_B.ddot(xj, rsd, n=n - j, offx=j, offy=j) / xj[j]
        _B.daxpy(xj, rsd, n=n - j, a=t, offx=j, offy=j)
        xj[j] = temp
    return qty, b, rsd


def lm_wfit(X, y, w):
    """lm(y ~ 0 + X, weights = w) followed by summary(): a dict with ``coef``, ``se``, ``t``, ``residuals`` (unweighted, as R), ``rank`` and ``df`` (residual degrees of freedom).
    Stops, with the text of R's C code, when the weighted model matrix or response is not finite; the coefficients of a rank deficient X are not handled (the caller has
    checked the rank, as regtest() does)."""
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    w = np.asarray(w, dtype=float)
    if np.any(np.isnan(w)) or np.any(w < 0):
        raise ValueError("missing or negative weights not allowed")
    n, p = X.shape
    with np.errstate(invalid="ignore"):
        sw = np.sqrt(w)
        A = np.asfortranarray(X * sw[:, None])
        yy = y * sw
    if not np.all(np.isfinite(A)):
        raise ValueError("NA/NaN/Inf in 'x'")
    if not np.all(np.isfinite(yy)):
        raise ValueError("NA/NaN/Inf in 'y'")
    qraux, jpvt, rank = _dqrdc2(A, 1e-7)
    qty, b, rsd = _dqrsl(A, qraux, rank, yy)
    coef = np.full(p, np.nan)
    coef[jpvt[:rank]] = b
    resid = rsd / sw
    rdf = n - rank
    if rdf == 0:        # summary.lm: no residual degrees of freedom, so the standard errors, statistics and p-values are NaN
        se = np.full(p, np.nan)
    else:
        rss = float(np.sum(w * resid ** 2))
        resvar = rss / rdf
        inv, _info = _L.dpotri(np.asfortranarray(np.triu(A[:rank, :rank])), lower=0)
        se = np.sqrt(np.diag(inv) * resvar)
    t = coef[jpvt[:rank]] / se[: rank] if rank == p else coef / se
    return dict(coef=coef, se=se, t=t, residuals=resid, rank=rank, df=rdf)
