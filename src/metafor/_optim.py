# SPDX-License-Identifier: GPL-2.0-or-later
#
# Numerical helpers for the translation of rma.uni() (metafor 5.3-4, pinned commit 0031b3e).
# `zeroin2`/`uniroot` are translated from R-core (src/library/stats/src/zeroin.c and
# R/nlm.R) because metafor uses uniroot() for the PM/PMM/GENQM estimators and for the
# Q-profile CI; the iterates (not just the root) matter because uniroot() stops at the
# default tolerance .Machine$double.eps^0.25.  `numderiv_hessian` calls the translation of
# numDeriv::hessian(method="Richardson") (Paul Gilbert and Ravi Varadhan) in _numderiv.py and is
# kept under its old name for existing callers.  `nlminb` runs the
# translation of R's nlminb() (PORT library, module _nlminb.py) the way metafor calls it.
# `minimize_newton` (BFGS, then Newton steps) is kept only as the stand-in for the optimizers
# that are not translated (optim and the others).  See PROVENANCE.md.
"""uniroot (Brent zeroin), numDeriv Richardson Hessian, nlminb as metafor calls it, BFGS+Newton stand-in."""

import math
import sys
import warnings
from ._warn import MetaforWarning

import numpy as np

from . import _numderiv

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
        raise NotImplementedError("uniroot(extendInt != 'no') is not implemented.")
    if not (tol > 0):
        raise ValueError("'tol' must be strictly positive")  # R: stopifnot(tol > 0)

    def fcn(x):  # R's fcn2 in zeroin.c: non-finite values are replaced
        v = float(f(x))
        if not math.isfinite(v):
            if v == -math.inf:
                warnings.warn("-Inf replaced by maximally negative value", MetaforWarning)
                return -_DBL_MAX
            warnings.warn("NA/Inf replaced by maximum positive value", MetaforWarning)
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
            raise ValueError(("_NOT_ converged in %d iteration%s" % (maxiter, "" if maxiter == 1 else "s")))
        warnings.warn(("_NOT_ converged in %d iteration%s" % (maxiter, "" if maxiter == 1 else "s")), MetaforWarning)
        it = maxiter
    return {"root": root, "f_root": float(f(root)), "iter": it, "estim_prec": prec}


def numderiv_hessian(func, x, d=0.1, eps=1e-4, zero_tol=None, r=4, v=2):
    """numDeriv::hessian(method="Richardson"); kept for callers of the old name (see _numderiv.hessian)."""
    args = {"d": d, "eps": eps, "r": r, "v": v}
    if zero_tol is not None:
        args["zero.tol"] = zero_tol
    return _numderiv.hessian(func, x, method_args=args)


def nlminb(start, objective, control=None, fun="rma", check=True):
    """R: opt.res <- try(suppressWarnings(nlminb(start, objective, control=optcontrol))) followed by .chkconv().

    ``start`` is the complete parameter vector that R hands to nlminb() (fixed parameters included: R leaves
    them in the vector and the objective ignores them), ``control`` the optimizer control list (R names,
    for example ``rel.tol``, ``iter.max``, ``eval.max``, ``x.tol``; '_' may be written for '.').  The
    optimizer is the translation of the PORT routine DRMNF in _nlminb.py: same iterates and same stopping
    point as R.  The convergence code agrees with R's in ordinary fits; on a flat likelihood (a variance component
    at zero, for example) it can differ, so R and this function can disagree about whether a fit stops with
    singular (7) or false (8) convergence (see COMPATIBILITY.md).  Raises ValueError with R's messages when the optimizer fails
    or stops with a convergence code other than 0 (``check=False`` returns such a result to the caller
    instead, with nlminb's own return code in ``iv1``).  Returns R's value as a dict (par, objective,
    convergence, iterations, evaluations, message)."""
    from ._nlminb import nlminb as _port_nlminb

    ctl = {str(k_).replace("_", "."): v_ for k_, v_ in dict(control or {}).items()}
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res = _port_nlminb(np.asarray(start, dtype=float), objective, control=ctl or None)
    except (ValueError, TypeError, ArithmeticError, np.linalg.LinAlgError):
        raise ValueError("Error during the optimization. Use verbose=TRUE and see\n       help(%s) for more details on "
                         "the optimization routines." % fun) from None
    if check and res["convergence"] != 0:
        raise ValueError("Optimizer (nlminb) did not achieve convergence (convergence = %d)." % res["convergence"])
    return res


def minimize_newton(fun, x0, jac, maxiter=200, gtol=1e-13):
    """Minimise a smooth function: BFGS (scipy) from x0, then Newton polishing with a
    finite-difference Hessian of the analytic gradient.  Not R's nlminb().

    Floating-point warnings are silenced: a bounded objective returns inf outside its bounds, and the
    overflow that this causes inside the line search is part of normal operation (R's optimizers do not
    report it either).  Results are unchanged."""
    with np.errstate(all="ignore"):
        return _minimize_newton(fun, x0, jac, maxiter, gtol)


def _minimize_newton(fun, x0, jac, maxiter, gtol):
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
