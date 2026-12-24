# SPDX-License-Identifier: GPL-2.0-only
#
# Translation of numDeriv::hessian(method = "Richardson") and of the part of numDeriv::genD() it rests on.
#
# Original R code: package numDeriv, version 2016.8-1.1, files R/numDeriv.R (hessian.default) and
# R/genD.R (genD.default), by Paul Gilbert and Ravi Varadhan.
# Copyright 2006-2011 Bank of Canada; 2012-2016 Paul Gilbert.  Licence of numDeriv: GPL-2.
# metafor (Wolfgang Viechtbauer) calls numDeriv::hessian() in rma.uni() (location-scale models), rma.mv(),
# selmodel() and rma.glmm(), each time with its own `method.args` (control argument `hessianCtrl`).
#
# numDeriv is plain R code (NeedsCompilation: no), so its arithmetic is ordinary IEEE double arithmetic in the
# order in which R evaluates the expressions.  This module keeps that order statement by statement and uses
# Python floats only (no NumPy reductions, no fused multiply-add).  Given the same function values it returns
# the same bits as numDeriv; tests/port/test_numderiv.py checks this against R.
"""numDeriv::hessian (Richardson extrapolation) and numDeriv::genD, in the operation order of the R code."""

import math
import sys

import numpy as np

_DBL_EPSILON = sys.float_info.epsilon

#: R: sqrt(.Machine$double.eps/7e-7), the default `zero.tol` of numDeriv
ZERO_TOL = math.sqrt(_DBL_EPSILON / 7e-7)

_GEND_DEFAULTS = {"eps": 1e-4, "d": 1e-4, "zero.tol": ZERO_TOL, "r": 4, "v": 2}
_HESSIAN_DEFAULTS = {"eps": 1e-4, "d": 0.1, "zero.tol": ZERO_TOL, "r": 4, "v": 2, "show.details": False}


def _div(a, b):
    """a / b as R computes it (IEEE: division by zero gives Inf or NaN, no exception)."""
    try:
        return a / b
    except ZeroDivisionError:
        if a != a or a == 0.0:
            return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)


def _merge_args(defaults, method_args):
    """R: args <- list(<defaults>); args[names(method.args)] <- method.args ('_' may be written for '.')."""
    args = dict(defaults)
    for name, value in (method_args or {}).items():
        key = str(name)
        if key not in args and key.replace("_", ".") in args:
            key = key.replace("_", ".")
        args[key] = value
    return args


def _scalar(value, what):
    arr = np.asarray(value, dtype=float)
    if arr.size != 1:
        raise ValueError(what)
    return float(arr.reshape(-1)[0])


def genD(func, x, method="Richardson", method_args=None):
    """numDeriv::genD() for a scalar valued function.

    Returns a dict with ``D`` (list of length n*(n+3)/2: the n first derivatives, then the lower triangle of
    the Hessian row by row), ``p``, ``f0``, ``x``, ``d``, ``method`` and ``method.args``, as R's "Darray"
    object.  ``method_args`` may hold ``eps``, ``d``, ``zero.tol``, ``r`` and ``v`` (defaults 1e-4, 1e-4,
    sqrt(.Machine$double.eps/7e-7), 4, 2).  Vector valued functions (which genD accepts in R) are not
    available here.
    """
    if method != "Richardson":
        raise ValueError("method not implemented.")
    args = _merge_args(_GEND_DEFAULTS, method_args)
    d = float(args["d"])
    eps = float(args["eps"])
    zero_tol = float(args["zero.tol"])
    v = args["v"]
    if v != 2:
        raise ValueError("The current code assumes v is 2 (the default).")
    v = float(v)
    r = int(args["r"])
    x = [float(xi) for xi in np.asarray(x, dtype=float).reshape(-1)]
    n = len(x)

    def f(par):
        return _scalar(func(np.array(par, dtype=float)), "genD is only available for a scalar valued function.")

    f0 = f(x)
    if r < 2:
        # R: `for (m in 1:(r - 1))` runs over c(1, 0) when r is 1 and then indexes column r + 1
        raise IndexError("subscript out of bounds")
    # R: h0 <- abs(d * x) + args$eps * (abs(x) < args$zero.tol)
    h0 = [abs(d * xi) + eps * (1.0 if abs(xi) < zero_tol else 0.0) for xi in x]
    D = [0.0] * ((n * (n + 3)) // 2)
    Hdiag = [0.0] * n
    pw = [0.0] + [4.0 ** m for m in range(1, r)]      # R: 4^m (exact)
    for i in range(n):
        h = list(h0)
        Daprox = [0.0] * r
        Haprox = [0.0] * r
        for k in range(r):
            # R: f1 <- func(x + (i == (1:n)) * h, ...);  f2 <- func(x - (i == (1:n)) * h, ...)
            f1 = f([x[m] + (1.0 if m == i else 0.0) * h[m] for m in range(n)])
            f2 = f([x[m] - (1.0 if m == i else 0.0) * h[m] for m in range(n)])
            Daprox[k] = _div(f1 - f2, 2.0 * h[i])                       # (f1 - f2)/(2 * h[i])
            Haprox[k] = _div(f1 - 2.0 * f0 + f2, h[i] * h[i])           # (f1 - 2 * f0 + f2)/h[i]^2
            h = [hm / v for hm in h]                                    # h <- h/v
        for m in range(1, r):
            for k in range(r - m):
                Daprox[k] = (Daprox[k + 1] * pw[m] - Daprox[k]) / (pw[m] - 1.0)
                Haprox[k] = (Haprox[k + 1] * pw[m] - Haprox[k]) / (pw[m] - 1.0)
        D[i] = Daprox[0]
        Hdiag[i] = Haprox[0]
    u = n - 1
    for i in range(n):
        for j in range(i + 1):
            u += 1
            if i == j:
                D[u] = Hdiag[i]
                continue
            h = list(h0)
            Daprox = [0.0] * r
            for k in range(r):
                # R: func(x + (i == (1:n)) * h + (j == (1:n)) * h, ...) and the same with minus signs
                f1 = f([x[m] + (1.0 if m == i else 0.0) * h[m] + (1.0 if m == j else 0.0) * h[m] for m in range(n)])
                f2 = f([x[m] - (1.0 if m == i else 0.0) * h[m] - (1.0 if m == j else 0.0) * h[m] for m in range(n)])
                # R: (f1 - 2 * f0 + f2 - Hdiag[, i] * h[i]^2 - Hdiag[, j] * h[j]^2)/(2 * h[i] * h[j])
                Daprox[k] = _div(f1 - 2.0 * f0 + f2 - Hdiag[i] * (h[i] * h[i]) - Hdiag[j] * (h[j] * h[j]),
                                 2.0 * h[i] * h[j])
                h = [hm / v for hm in h]
            for m in range(1, r):
                for k in range(r - m):
                    Daprox[k] = (Daprox[k + 1] * pw[m] - Daprox[k]) / (pw[m] - 1.0)
            D[u] = Daprox[0]
    return {"D": D, "p": n, "f0": f0, "func": func, "x": x, "d": d, "method": method, "method.args": args}


def hessian(func, x, method="Richardson", method_args=None):
    """numDeriv::hessian(func, x, method = "Richardson", method.args = list()).

    ``func`` takes a 1-d float array and returns one number; ``method_args`` is R's ``method.args`` (``eps``,
    ``d``, ``zero.tol``, ``r``, ``v``; defaults 1e-4, 0.1, sqrt(.Machine$double.eps/7e-7), 4, 2).  metafor
    passes ``r = 8`` (rma.uni, rma.mv), ``r = 6`` (selmodel) or ``r = 16`` (rma.glmm) unless the user sets
    ``hessianCtrl``.  Returns the symmetric n x n matrix.  The function is evaluated 1 + 1 + 2*r*n + r*n*(n-1)
    times, in R's order (the first call is the length check of hessian.default).  ``method = "complex"`` is not
    available.
    """
    xa = np.asarray(x, dtype=float).reshape(-1)
    # R: if (1 != length(func(x, ...))) stop(...)
    if np.asarray(func(xa.copy()), dtype=float).size != 1:
        raise ValueError("Richardson method for hessian assumes a scalar valued function.")
    if method == "complex":
        raise NotImplementedError("method = \"complex\" of numDeriv::hessian is not available.")
    if method != "Richardson":
        raise ValueError("method not implemented.")
    args = _merge_args(_HESSIAN_DEFAULTS, method_args)
    gen_args = {key: val for key, val in args.items() if key != "show.details"}
    D = genD(func, xa, method=method, method_args=gen_args)["D"]
    n = len(xa)
    # R: H <- diag(NA, n); H[i, j] <- D[, u] for the lower triangle; H <- H + t(H); diag(H) <- diag(H)/2
    L = np.zeros((n, n))
    u = n - 1
    for i in range(n):
        for j in range(i + 1):
            u += 1
            L[i, j] = D[u]
    with np.errstate(all="ignore"):
        H = L + L.T
        H[np.diag_indices(n)] = np.diag(H) / 2
    return H


def pracma_hessian(func, x0, h=np.finfo(float).eps ** 0.25):
    """pracma::hessian(f, x0, h = .Machine$double.eps^(1/4)): central second differences with one step ``h`` for
    every variable (for a single variable pracma::fderiv(f, x0, n = 2, h = h)).  Same order of operations as R."""
    x0 = np.asarray(x0, dtype=float).reshape(-1)
    n = len(x0)

    def f(x):
        return float(func(np.array(x, dtype=float)))

    if n == 1:
        return np.array([[(f(x0 + h) - 2 * f(x0) + f(x0 - h)) / h ** 2]])
    H = np.full((n, n), np.nan)
    hh = np.diag(np.full(n, float(h)))
    for i in range(n - 1):
        hi = hh[:, i]
        H[i, i] = (f(x0 - hi) - 2 * f(x0) + f(x0 + hi)) / h ** 2
        for j in range(i + 1, n):
            hj = hh[:, j]
            H[i, j] = (f(x0 + hi + hj) - f(x0 + hi - hj) - f(x0 - hi + hj) + f(x0 - hi - hj)) / (4 * h ** 2)
            H[j, i] = H[i, j]
    hi = hh[:, n - 1]
    H[n - 1, n - 1] = (f(x0 - hi) - 2 * f(x0) + f(x0 + hi)) / h ** 2
    return H


def match_hesspack(hesspack, allow_calculus=False):
    """R: match.arg(con$hesspack, c("numDeriv", "pracma", "calculus")) and the check that the package is there.
    numDeriv and pracma are translated; 'calculus' is translated for selmodel() (allow_calculus=True, see
    calculus_hessian) and is otherwise reported with R's message for a package that is not installed."""
    packs = ("numDeriv", "pracma", "calculus")
    hit = [p_ for p_ in packs if p_ == hesspack] or [p_ for p_ in packs if isinstance(hesspack, str) and hesspack
                                                    and p_.startswith(hesspack)]
    if len(hit) != 1:
        raise ValueError("'arg' should be one of “numDeriv”, “pracma”, “calculus”")
    if hit[0] == "calculus" and not allow_calculus:
        raise ValueError("Please install the 'calculus' package to compute the Hessian.")
    return hit[0]


def calculus_hessian(func, x, accuracy=4, stepsize=None):
    """R: calculus::hessian(func, var = x, accuracy = accuracy, stepsize = stepsize) for a function with a scalar value
    (calculus 1.1.0, D.num: central finite differences with R's weights, step sizes and fused multiply-add sums, as
    translated for deltamethod() in tr_deltamethod_and_se_generics._fd_partial)."""
    from .tr_deltamethod_and_se_generics import _fd_partial
    if stepsize is not None:
        from .rma_uni import NotImplementedInPort
        raise NotImplementedInPort("hessianCtrl$stepsize of hesspack='calculus' is not available (default step sizes only).")
    x = np.asarray(x, dtype=float)
    n = len(x)
    H = np.empty((n, n))
    for j in range(n):
        for k in range(j, n):
            o = [0] * n
            o[j] += 1
            o[k] += 1
            H[j, k] = H[k, j] = float(_fd_partial(lambda v: func(np.asarray(v, float)), x, o, acc=int(accuracy))[0])
    return H


def hessian_by_pack(func, x, hesspack="numDeriv", ctrl=None, r=8, allow_calculus=False):
    """The Hessian as metafor computes it: numDeriv::hessian(func, x, method.args = hessianCtrl), with ``r``
    as the default number of Richardson iterations, pracma::hessian(func, x, h = hessianCtrl$h), or
    calculus::hessian(func, x, accuracy = hessianCtrl$accuracy, stepsize = hessianCtrl$stepsize)."""
    ctrl = dict(ctrl) if isinstance(ctrl, dict) else {}
    hp = match_hesspack(hesspack, allow_calculus=allow_calculus)
    if hp == "calculus":
        return calculus_hessian(func, x, accuracy=ctrl["accuracy"] if ctrl.get("accuracy") is not None else 4,
                                stepsize=ctrl.get("stepsize"))
    if hp == "pracma":
        return pracma_hessian(func, x, h=ctrl["h"] if ctrl.get("h") is not None else np.finfo(float).eps ** 0.25)
    if ctrl.get("r") is None:
        ctrl["r"] = r
    return hessian(func, x, method_args=ctrl)
