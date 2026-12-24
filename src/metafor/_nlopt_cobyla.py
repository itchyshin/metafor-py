# SPDX-License-Identifier: MIT
# Adapted from NLopt v2.10.1 (src/api and src/util).
# Copyright (c) 2007-2014 Massachusetts Institute of Technology
#
# Permission is hereby granted, free of charge, to any person obtaining
# a copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
#

"""NLopt 2.10.1's derivative-free COBYLA solver and a small nloptr adapter."""

from math import inf, isfinite
from time import monotonic
from types import SimpleNamespace

import numpy as np

from ._nlopt_cobyla_kernel import cobylb
from ._nlopt_cobyla_support import _Array


def _vector(value, size, name):
    arr = np.asarray(value, dtype=float)
    if arr.ndim == 0:
        return np.full(size, float(arr))
    if arr.shape != (size,):
        raise ValueError(f"{name} must have one value per component.")
    return arr


def _default_step(x, lb, ub):
    """NLopt's default initial-step heuristics from src/api/options.c."""
    dx = []
    for xj, lo, hi in zip(x, lb, ub):
        step = (hi - lo) * 0.25 if isfinite(lo) and isfinite(hi) and hi > lo else inf
        if isfinite(hi) and 0 < hi - xj < step:
            step = (hi - xj) * 0.75
        if isfinite(lo) and 0 < xj - lo < step:
            step = (xj - lo) * 0.75
        if not isfinite(step):
            if isfinite(hi) and abs(hi - xj) < abs(step):
                step = (hi - xj) * 1.1
            if isfinite(lo) and abs(xj - lo) < abs(step):
                step = (xj - lo) * 1.1
        if not isfinite(step) or abs(step) < np.finfo(float).tiny:
            step = xj
        dx.append(float(step) if isfinite(step) and step != 0 else 1.0)
    return np.asarray(dx)


def _kernel(x, lb, ub, constraints, rhobeg, rhoend, stop, callback):
    """Partition Powell's work arrays, using original column-major offsets."""
    n, m = len(x), len(constraints)
    mpp = m + 2
    con = 0
    sim = mpp
    simi = sim + n * (n + 1)
    datmat = simi + n * n
    a = datmat + (n + 1) * mpp
    vsig = a + n * (m + 1)
    veta = vsig + n
    sigbar = veta + n
    dx = sigbar + n
    w = dx + n
    work = _Array([0.0] * (n * (3 * n + 2 * m + 11) + 4 * m + 6))
    act = _Array([0] * (m + 1))
    value = _Array([inf])
    vec = _Array(x)
    state = SimpleNamespace(con_tol=constraints)
    status = cobylb(
        _Array([n]), _Array([m]), _Array([mpp]), vec, value, _Array([rhobeg]), rhoend,
        stop, _Array(lb), _Array(ub), _Array([0]),
        *(work.advance(i) for i in (con, sim, simi, datmat, a, vsig, veta, sigbar, dx, w)),
        act, callback, state)
    return status, np.asarray(vec.storage), value[0]


def nlopt_cobyla(x0, fun, inequality=None, *, lb=None, ub=None, constraint_tol=0.0, dx=None,
                 xtol_rel=0.0, xtol_abs=0.0, ftol_rel=0.0, ftol_abs=0.0, maxeval=0,
                 stopval=-inf, maxtime=0.0, force_stop=None, constraint_count=None):
    """Minimize with nonlinear inequalities g(x) <= 0 and optional bounds.

    Return the native status, solution, objective, and objective evaluation count.
    Pass constraint_count to avoid a separate dimension probe of the inequality callback.
    """
    original = np.asarray(x0, dtype=float)
    if original.ndim != 1:
        raise ValueError("x0 must be a one-dimensional vector.")
    nfull = len(original)
    lower = _vector(-inf if lb is None else lb, nfull, "lb")
    upper = _vector(inf if ub is None else ub, nfull, "ub")
    if (not np.all(np.isfinite(original)) or np.any(np.isnan(lower)) or np.any(np.isnan(upper))
            or np.any(original < lower) or np.any(original > upper)):
        return -2, original.copy(), inf, 0

    # NLopt eliminates variables with equal lower and upper bounds.
    free = lower < upper
    x = original[free]
    if not len(x):
        return 1, original.copy(), float(fun(original.copy())), 0
    low, high = lower[free], upper[free]
    steps = _default_step(x, low, high) if dx is None else _vector(dx, nfull, "dx")[free]
    scale = np.ones(len(x))
    if len(x) > 1 and np.any(steps != steps[0]):
        with np.errstate(all="ignore"):
            scale[1:] = steps[1:] / steps[0]
    if not np.all(np.isfinite(scale)) or np.any(scale == 0) or not isfinite(steps[0]) or steps[0] == 0:
        return -2, original.copy(), inf, 0

    def expand(active):
        full = original.copy()
        full[free] = active
        return full

    low_r, high_r = low / scale, high / scale
    lo, hi = np.minimum(low_r, high_r), np.maximum(low_r, high_r)
    lower_bound, upper_bound = np.isfinite(lo), np.isfinite(hi)
    rhobeg = abs(float(steps[0]))
    rhoend = max(xtol_rel * rhobeg, float(np.max(_vector(xtol_abs, nfull, "xtol_abs")[free] / abs(scale))))
    if inequality is None:
        nc = 0
    elif constraint_count is None:
        nc = np.size(inequality(original.copy()))
    else:
        nc = constraint_count
    tolerances = [*_vector(constraint_tol, nc, "constraint_tol"),
                  *([0.0] * (int(lower_bound.sum()) + int(upper_bound.sum())))]
    stop = SimpleNamespace(nevals_p=_Array([0]), maxeval=maxeval, maxtime=maxtime, start=monotonic(),
                           minf_max=stopval, ftol_rel=ftol_rel, ftol_abs=ftol_abs, force_stop=force_stop)
    best_value, best = inf, None

    def callback(n, m, point, value, output, state):
        nonlocal best_value, best
        raw = np.array([point[i] for i in range(n)])
        full = expand(np.clip(raw, lo, hi) * scale)
        value[0] = float(fun(full))
        if not nc and value[0] < best_value:
            best_value, best = value[0], full
        if force_stop is not None and force_stop():
            return True
        if nc:
            g = _vector(inequality(full), nc, "inequality(x)")
            for i, g_i in enumerate(g):
                output[i] = -float(g_i)
        offset = nc
        for j in range(n):
            if lower_bound[j]:
                output[offset] = float(raw[j] - lo[j])
                offset += 1
            if upper_bound[j]:
                output[offset] = float(hi[j] - raw[j])
                offset += 1
        return False

    status, sol, value = _kernel((x / scale).tolist(), lo.tolist(), hi.tolist(), tolerances,
                                 rhobeg, rhoend, stop, callback)
    if best_value < value:
        return status, best.copy(), best_value, stop.nevals_p[0]
    return status, expand(np.clip(sol * scale, low, high)), value, stop.nevals_p[0]


def nloptr_cobyla(x0, fun, inequality=None, *, lb=None, ub=None, opts=None):
    """Small nloptr-style adapter including initial callback validation."""
    opts = dict(opts or {})
    algorithm = opts.pop("algorithm", "NLOPT_LN_COBYLA")
    if algorithm != "NLOPT_LN_COBYLA":
        raise ValueError(f"Unsupported NLopt algorithm {algorithm!r}.")
    x = np.array(x0, dtype=float)
    fun(x.copy())
    nconstraints = None
    if inequality is not None:
        inequality(x.copy())
        nconstraints = np.size(inequality(x.copy()))
    if np.any(np.isnan(x)):
        raise ValueError("x0 contains NA")
    if lb is not None and np.any(x < lb):
        raise ValueError("at least one element in x0 < lb")
    if ub is not None and np.any(x > ub):
        raise ValueError("at least one element in x0 > ub")
    if np.isnan(fun(x.copy())):
        raise ValueError("objective in x0 returns NA")
    if inequality is not None and np.any(np.isnan(inequality(x.copy()))):
        raise ValueError("inequality constraints in x0 returns NA")
    if "tol_constraints_ineq" in opts and np.size(opts["tol_constraints_ineq"]) != (nconstraints or 0):
        raise ValueError("tol_constraints_ineq must have one value per inequality.")
    absolute = np.asarray(opts.get("xtol_abs", 0.0), dtype=float)
    if absolute.size == 1:
        absolute = absolute.item()
    status, solution, value, count = nlopt_cobyla(
        x, fun, inequality, lb=lb, ub=ub, xtol_rel=opts.get("xtol_rel", 1e-4),
        xtol_abs=absolute, ftol_rel=opts.get("ftol_rel", 0.0),
        ftol_abs=opts.get("ftol_abs", 0.0), maxeval=int(opts.get("maxeval", 100)),
        stopval=opts.get("stopval", -inf), maxtime=opts.get("maxtime", 0.0),
        constraint_tol=opts.get("tol_constraints_ineq", 1e-8),
        constraint_count=nconstraints)
    return dict(status=status, solution=solution, objective=value, iterations=count)
