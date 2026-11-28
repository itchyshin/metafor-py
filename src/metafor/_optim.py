# SPDX-License-Identifier: GPL-2.0-or-later
#
# Numerical helpers for the port of rma.uni() (metafor 5.3-4, pinned commit 0031b3e).
# `zeroin2`/`uniroot` are ported from R-core (src/library/stats/src/zeroin.c and
# R/nlm.R) because metafor uses uniroot() for the PM/PMM/GENQM estimators and for the
# Q-profile CI; the iterates (not just the root) matter because uniroot() stops at the
# default tolerance .Machine$double.eps^0.25.  `numderiv_hessian` is a port of
# numDeriv::hessian(method="Richardson") (Paul Gilbert / Ravi Varadhan), used by
# rma.uni(scale=) for the Hessian of the location-scale likelihood.  `minimize_newton`
# replaces R's nlminb() (PORT library), which is NOT ported; see PROVENANCE.md.
"""uniroot (Brent zeroin), numDeriv Richardson Hessian, tight BFGS+Newton minimiser."""

import math
import sys
import warnings

import numpy as np

_DBL_EPSILON = sys.float_info.epsilon
_DBL_MAX = sys.float_info.max


def zeroin2(f, ax, bx, fa, fb, tol, maxit):
    """R_zeroin2 (R-core zeroin.c).  Returns (root, iterations, estim_prec).

    iterations is -1 when the iteration limit was reached (R: *Maxit = -1).
    """
    a, b = ax, bx
    c, fc = a, fa
    maxit_left = maxit + 1
    if fa == 0.0:
        return a, 0, 0.0
    if fb == 0.0:
        return b, 0, 0.0
    while maxit_left:
        maxit_left -= 1
        prev_step = b - a
        if abs(fc) < abs(fb):
            a, b, c = b, c, b
            fa, fb, fc = fb, fc, fb
        tol_act = 2 * _DBL_EPSILON * abs(b) + tol / 2
        new_step = (c - b) / 2
        if abs(new_step) <= tol_act or fb == 0.0:
            return b, maxit - maxit_left, abs(c - b)
        if abs(prev_step) >= tol_act and abs(fa) > abs(fb):
            cb = c - b
            if a == c:
                t1 = fb / fa
                p = cb * t1
                q = 1.0 - t1
            else:
                q = fa / fc
                t1 = fb / fc
                t2 = fb / fa
                p = t2 * (cb * q * (q - t1) - (b - a) * (t1 - 1.0))
                q = (q - 1.0) * (t1 - 1.0) * (t2 - 1.0)
            if p > 0:
                q = -q
            else:
                p = -p
            if p < (0.75 * cb * q - abs(tol_act * q) / 2) and p < abs(prev_step * q / 2):
                new_step = p / q
        if abs(new_step) < tol_act:
            new_step = tol_act if new_step > 0 else -tol_act
        a, fa = b, fb
        b += new_step
        fb = f(b)
        if (fb > 0 and fc > 0) or (fb < 0 and fc < 0):
            c, fc = a, fa
    return b, -1, -1.0


def uniroot(f, interval=None, lower=None, upper=None, tol=_DBL_EPSILON ** 0.25,
            maxiter=1000, extend_int="no", check_conv=False):
    """R's uniroot() (R-core R/nlm.R) restricted to extendInt = "no".

    Returns a dict with root, f_root, iter, estim_prec.  Raises ValueError with R's
    message when the end-point function values do not have opposite signs.
    """
    if interval is not None:
        lower, upper = min(interval), max(interval)
    if not (lower < upper):  # R: stop("lower < upper  is not fulfilled")
        raise ValueError("lower < upper  is not fulfilled")
    if extend_int != "no":
        raise NotImplementedError("uniroot(extendInt != 'no') is not ported.")
    if not (tol > 0):
        raise ValueError("'tol' must be strictly positive")  # R: stopifnot(tol > 0)

    def fcn(x):  # R's fcn2 in zeroin.c: non-finite values are replaced
        v = float(f(x))
        if not math.isfinite(v):
            if v == -math.inf:
                warnings.warn("-Inf replaced by maximally negative value")
                return -_DBL_MAX
            warnings.warn("NA/Inf replaced by maximum positive value")
            return _DBL_MAX
        return v

    f_lower = float(f(lower))
    f_upper = float(f(upper))
    if math.isnan(f_lower):
        raise ValueError("f.lower = f(lower) is NA")
    if math.isnan(f_upper):
        raise ValueError("f.upper = f(upper) is NA")
    if not (np.sign(f_lower) * np.sign(f_upper) <= 0):
        raise ValueError("f() values at end points not of opposite sign")
    root, it, prec = zeroin2(fcn, lower, upper, f_lower, f_upper, tol, int(maxiter))
    if it < 0:
        if check_conv:
            raise ValueError("_NOT_ converged in %d iterations" % maxiter)
        warnings.warn("_NOT_ converged in %d iterations" % maxiter)
        it = maxiter
    return {"root": root, "f_root": float(f(root)), "iter": it, "estim_prec": prec}


def numderiv_hessian(func, x, d=0.1, eps=1e-4, zero_tol=None, r=4, v=2):
    """numDeriv::hessian(method="Richardson") (genD.default); metafor uses r=8."""
    x = np.asarray(x, dtype=float)
    if zero_tol is None:
        zero_tol = math.sqrt(_DBL_EPSILON / 7e-7)
    p = len(x)
    f0 = float(func(x))
    h0 = np.abs(d * x) + eps * (np.abs(x) < zero_tol)
    Hdiag = np.zeros(p)
    D1 = np.zeros(p)
    for i in range(p):
        h = h0.copy()
        Da = np.zeros(r)
        Ha = np.zeros(r)
        e = np.zeros(p)
        e[i] = 1.0
        for k in range(r):
            f1 = float(func(x + e * h))
            f2 = float(func(x - e * h))
            Da[k] = (f1 - f2) / (2 * h[i])
            Ha[k] = (f1 - 2 * f0 + f2) / h[i] ** 2
            h = h / v
        for m in range(1, r):
            for k in range(r - m):
                Da[k] = (Da[k + 1] * (4 ** m) - Da[k]) / (4 ** m - 1)
                Ha[k] = (Ha[k + 1] * (4 ** m) - Ha[k]) / (4 ** m - 1)
        D1[i] = Da[0]
        Hdiag[i] = Ha[0]
    H = np.zeros((p, p))
    for i in range(p):
        H[i, i] = Hdiag[i]
        for j in range(i):
            h = h0.copy()
            Da = np.zeros(r)
            ei = np.zeros(p)
            ei[i] = 1.0
            ej = np.zeros(p)
            ej[j] = 1.0
            for k in range(r):
                f1 = float(func(x + ei * h + ej * h))
                f2 = float(func(x - ei * h - ej * h))
                Da[k] = (f1 - 2 * f0 + f2 - Hdiag[i] * h[i] ** 2 - Hdiag[j] * h[j] ** 2) / (2 * h[i] * h[j])
                h = h / v
            for m in range(1, r):
                for k in range(r - m):
                    Da[k] = (Da[k + 1] * (4 ** m) - Da[k]) / (4 ** m - 1)
            H[i, j] = H[j, i] = Da[0]
    return H


def minimize_newton(fun, x0, jac, maxiter=200, gtol=1e-13):
    """Minimise a smooth function: BFGS (scipy) from x0, then Newton polishing with a
    finite-difference Hessian of the analytic gradient.  Not R's nlminb()."""
    from scipy import optimize

    x0 = np.asarray(x0, dtype=float)
    res = optimize.minimize(fun, x0, jac=jac, method="BFGS", options={"gtol": 1e-10, "maxiter": 10000})
    x = res.x
    n = len(x)
    for _ in range(maxiter):
        g = np.asarray(jac(x), dtype=float)
        if np.max(np.abs(g)) < gtol:
            break
        H = np.zeros((n, n))
        for j in range(n):
            hj = 1e-5 * max(1.0, abs(x[j]))
            xp = x.copy()
            xm = x.copy()
            xp[j] += hj
            xm[j] -= hj
            H[:, j] = (np.asarray(jac(xp)) - np.asarray(jac(xm))) / (2 * hj)
        H = (H + H.T) / 2
        try:
            step = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            break
        xn = x - step
        if not np.isfinite(fun(xn)) or fun(xn) > fun(x) + 1e-14 * abs(fun(x)):
            break
        x = xn
    return x, float(fun(x))
