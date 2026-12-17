# SPDX-License-Identifier: GPL-2.0-or-later
"""Pure-Python translation of hjk(), nmk() and mads() of the R package dfoptim 2023.1.0 (derivative-free optimisation).

Credits and sources
-------------------
* dfoptim 2023.1.0 (CRAN, GPL >= 2) by Ravi Varadhan, Hans W. Borchers and Vincent Bechard.  hjk() is the Hooke-Jeeves
  search (R/hjk.R); nmk() is the Nelder-Mead search with restarts of Kelley (1999, Iterative Methods for Optimization,
  SIAM) in the implementation of Varadhan and Borchers (R/nmk.R); mads() is the LT-MADS-style mesh adaptive direct
  search of Vincent Bechard (R/mads.R).  The source translated here is the package tarball dfoptim_2023.1.0.tar.gz
  (read from disk, nothing was downloaded); the installed package of the oracle library has the same text
  (checked with deparse()).  Every statement follows the R text one for one, including its quirks (see below).
* metafor's rma.mv() reaches them through .chkopt() as ``dfoptim::hjk(par=<vector>, .ll.rma.mv, <ll args>,
  control=optcontrol)`` (and ``dfoptim::mads`` likewise); .chkopt() adds ``trace=FALSE`` and ``tol=1e-6`` to the
  control of mads when absent.

R semantics kept on purpose
---------------------------
* ``match.arg(names(control), choices, several.ok=TRUE)``: partial matching of control names (``pmatch``), unmatched
  names dropped if at least one matches, all unmatched = R's error text; then ``ctrl[namc] <- control`` by position.
* R's random numbers: hjk() draws ``sample.int(n, n)`` for every exploratory move from the global stream (as R,
  not seeded by the function); mads() calls ``set.seed(control$seed)`` (default 1138) and draws ``runif(1)`` in a
  loop with ``j in 1:i-1`` (that is ``(1:i)-1``: one extra, discarded draw per row) and ``sample()``.  The stream is
  ``metafor.r_rng`` (R's Mersenne-Twister with set.seed scrambling and rejection sampling).
* mads() with ``maximize=TRUE`` returns the negated value (R does not undo the sign), the bounds test inside the
  loop compares the mesh points in [-1, 1] with the ORIGINAL bounds, and a function value NaN is not counted in the
  number of evaluations (``sum(!is.na())``).
* A comparison that is NA in R (``if (NA)``) is R's error "missing value where TRUE/FALSE needed" (a RuntimeError here).

Arithmetic: R's sum(), colSums(), rowMeans() and mean() accumulate in long double, which is a double on this
platform (arm64), left to right; ``mean()`` makes R's second pass.  crossprod(t(v), delf) in nmk() is a BLAS dgemv
call in R (vecLib on macOS), done here through scipy.linalg.blas.dgemv (the same library when scipy is built on
Accelerate); with NaN or Inf in the arguments R sums the products itself, left to right.
Checked against R: every call of the objective (point and value) in order, and every returned field, on R traces of
test functions and of the rma.mv kon case (tests/test_dfoptim_r.py, tests/test_rma_mv_dfoptim.py).
"""
import math
import sys
import warnings

import numpy as np

from . import r_rng
from ._rhelp import r_as_character_num as _chr
from ._warn import MetaforWarning

__all__ = ["hjk", "nmk", "mads", "DfoptimWarning"]


DfoptimWarning = MetaforWarning  # the category of the warnings R's dfoptim gives with warning()


def _na_error():
    return RuntimeError("missing value where TRUE/FALSE needed")


def _lt(a, b):
    """R: a < b inside if(); NA (NaN operand) is an error."""
    if a != a or b != b:
        raise _na_error()
    return a < b


def _rsum(a):
    """R: sum(a), left to right in column-major order."""
    s = 0.0
    for v in np.asarray(a, dtype=float).ravel(order="F"):
        s += float(v)
    return s


def _rmean(a):
    """R: mean(a) for a double vector (two passes; long double = double here)."""
    a = np.asarray(a, dtype=float).ravel()
    n = len(a)
    s = 0.0
    for v in a:
        s += float(v)
    s /= n
    t = 0.0
    for v in a:
        t += float(v) - s
    return s + t / n


def _colsums(m):
    """R: colSums(m) (each column summed top to bottom)."""
    m = np.asarray(m, dtype=float)
    out = np.zeros(m.shape[1])
    for i in range(m.shape[0]):
        out = out + m[i, :]
    return out


def _rowmeans(m):
    """R: rowMeans(m): the columns added in order, then divided by their number."""
    m = np.asarray(m, dtype=float)
    out = np.zeros(m.shape[0])
    for j in range(m.shape[1]):
        out = out + m[:, j]
    return out / m.shape[1]


def _rsign(a):
    return np.sign(a)


def _pmatch(names, choices):
    """R: pmatch(names, choices, nomatch = 0L, duplicates.ok = TRUE): exact, else a unique partial match."""
    out = []
    for nm in names:
        if nm in choices:
            out.append(choices.index(nm) + 1)
            continue
        hit = [i for i, c in enumerate(choices) if nm != "" and c.startswith(nm)]
        out.append(hit[0] + 1 if len(hit) == 1 else 0)
    return out


def _match_arg_several(names, choices):
    """R: match.arg(names, choices, several.ok = TRUE) (R 4.6.0): names NULL gives the first choice."""
    if names is None:
        return [choices[0]]
    i = _pmatch([str(n) for n in names], choices)
    if all(v == 0 for v in i):
        raise ValueError("'arg' should be one of %s" % ", ".join("“%s”" % c for c in choices))
    return [choices[v - 1] for v in i if v > 0]


def _apply_control(ctrl, control, choices):
    """R: ``namc <- match.arg(names(control), ...); if (!is.null(names(control))) ctrl[namc] <- control``."""
    names = list(control.keys()) if control else None
    namc = _match_arg_several(names, choices)
    if names is not None:
        vals = list(control.values())
        if len(vals) > len(namc):  # R: first values used, with a warning
            warnings.warn("number of items to replace is not a multiple of replacement length", MetaforWarning)
        for k, nm in enumerate(namc):
            ctrl[nm] = vals[k % len(vals)]
    return ctrl


def _is_true(v):
    return bool(v)


# ------------------------------------------------------------------------------------------------------------
# hjk
# ------------------------------------------------------------------------------------------------------------

def hjk(par, fn, control=None):
    """R: dfoptim::hjk(par, fn, control).  Returns dict(par, value, convergence, feval, niter)."""
    par = np.asarray(par, dtype=float)
    n = len(par)
    if n == 1:
        raise ValueError("For univariate functions use some different method.")
    cntrl = dict(tol=1e-06, maxfeval=math.inf, maximize=False, target=math.inf, info=False)
    _apply_control(cntrl, dict(control or {}), list(cntrl))
    tol, maxfeval, maximize, target, info = (cntrl[k] for k in ("tol", "maxfeval", "maximize", "target", "info"))

    scale = -1.0 if maximize else 1.0

    def f(x):
        return scale * fn(x)

    nsteps = math.floor(math.log2(1 / tol))
    steps = [2.0 ** (-k) for k in range(nsteps)]
    dir_ = np.eye(n)

    x = par.copy()
    fx = fbest = f(x)
    fcount = 1
    if info:
        sys.stdout.write("step\tnofc\tfmin\txpar\n")
    ns = 0
    while ns < nsteps and fcount < maxfeval and _lt(abs(fx), target):
        ns += 1
        x, fx, sf, finc = _hjsearch(x, f, steps[ns - 1], dir_, fcount, maxfeval, target)
        fcount = fcount + finc
        if info:
            sys.stdout.write("%d \t %d \t %s \t %s ...\n" % (ns, fcount, _chr(fx / scale), _chr(x[0])))

    if fcount > maxfeval:
        warnings.warn("Function evaluation limit exceeded -- may not converge.", MetaforWarning)
        conv = 1
    elif _lt(target, abs(fx)):
        warnings.warn("Function exceeds min/max value -- may not converge.", MetaforWarning)
        conv = 1
    else:
        conv = 0
    fx = fx / scale
    return dict(par=x, value=fx, convergence=conv, feval=fcount, niter=ns)


def _hjsearch(xb, f, h, dir_, fcount, maxfeval, target):
    x = xb
    xc = x
    finc = 0
    x, fx, sf, numf = _hjexplore(xb, xc, f, h, dir_)
    finc += numf
    while sf == 1:
        d = x - xb
        xb = x
        xc = x + d
        fb = fx
        x, fx, sf, numf = _hjexplore(xb, xc, f, h, dir_, fb)
        finc += numf
        if sf == 0:
            x, fx, sf, numf = _hjexplore(xb, xb, f, h, dir_, fb)
            finc += numf
        if fcount + finc > maxfeval or abs(fx) > target:
            break
    return x, fx, sf, finc


def _hjexplore(xb, xc, f, h, dir_, fbold=None):
    n = len(xb)
    x = xb
    if fbold is None:
        fb = f(x)
        numf = 1
    else:
        fb = fbold
        numf = 0
    fx = fb
    xt = xc
    sf = 0
    dirh = h * dir_
    for k in r_rng.sample_perm(n):  # sample.int(n, n)
        p1 = xt + dirh[:, k]
        ft1 = f(p1)
        numf += 1
        p2 = xt - dirh[:, k]
        ft2 = f(p2)
        numf += 1
        if ft1 != ft1 or ft2 != ft2:
            raise _na_error()  # min(ft1, ft2) is NaN
        if min(ft1, ft2) < fb:
            sf = 1
            if ft1 < ft2:
                xt = p1
                fb = ft1
            else:
                xt = p2
                fb = ft2
    if sf == 1:
        x = xt
        fx = fb
    return x, fx, sf, numf


# ------------------------------------------------------------------------------------------------------------
# nmk
# ------------------------------------------------------------------------------------------------------------

def _crossprod_t(v, delf):
    """R: ``c(crossprod(t(v), delf))`` = v %*% delf, as R computes it (dgemv, or its own loop with NaN / Inf)."""
    x = np.asfortranarray(v.T)  # t(v)
    if not (np.all(np.isfinite(x)) and np.all(np.isfinite(delf))):
        nrx, ncx = x.shape  # simple_crossprod: z[i] = sum_k x[k, i] * y[k], left to right
        z = np.zeros(ncx)
        for i in range(ncx):
            s = 0.0
            for k in range(nrx):
                s += float(x[k, i]) * float(delf[k])
            z[i] = s
        return z
    from scipy.linalg import blas as _B
    return np.array(_B.dgemv(1.0, x, np.ascontiguousarray(delf, dtype=float), trans=1), dtype=float)


def _and3(*conds):
    """R: ``a & b & c ...`` inside while()/if(): FALSE wins, else NA is an error."""
    if any(c is False for c in conds):
        return False
    if any(c is None for c in conds):
        raise _na_error()
    return True


def _cmp(op, a, b):
    if a != a or b != b:
        return None
    return bool(op(a, b))


def nmk(par, fn, control=None):
    """R: dfoptim::nmk(par, fn, control).  Returns dict(par, value, feval, restarts, convergence, message)."""
    x0 = np.asarray(par, dtype=float).copy()
    n = len(x0)
    ctrl = dict(tol=1e-06, maxfeval=min(5000, max(1500, 20 * n ** 2)), regsimp=True, maximize=False,
                restarts_max=3, trace=False)
    ctrl = {("restarts.max" if k == "restarts_max" else k): v for k, v in ctrl.items()}
    _apply_control(ctrl, dict(control or {}), list(ctrl))
    ftol = ctrl["tol"]
    maxfeval = ctrl["maxfeval"]
    regsimp = ctrl["regsimp"]
    restarts_max = ctrl["restarts.max"]
    maximize = ctrl["maximize"]
    trace = ctrl["trace"]

    if maximize:
        def fnm(p):
            return -fn(p)
    else:
        def fnm(p):
            return fn(p)

    if n == 1:
        raise ValueError("Use `optimize' for univariate optimization")
    if n > 30:
        warnings.warn("Nelder-Mead should not be used for high-dimensional optimization", MetaforWarning)

    V = np.hstack([np.zeros((n, 1)), np.eye(n)])
    f = np.zeros(n + 1)
    f[0] = fnm(x0)
    V[:, 0] = x0
    scale = max(1.0, math.sqrt(_rsum(x0 * x0)))

    if regsimp:
        c1 = math.sqrt(n + 1) + n - 1
        c2 = math.sqrt(n + 1) - 1
        k0 = scale / (n * math.sqrt(2))
        alpha = [k0 * c1, k0 * c2]
        V[:, 1:] = (x0 + alpha[1])[:, None]
        for i in range(n):
            V[i, i + 1] = x0[i] + alpha[0]
        for j in range(1, n + 1):
            f[j] = fnm(V[:, j].copy())
    else:
        V[:, 1:] = x0[:, None] + scale * V[:, 1:]
        for j in range(1, n + 1):
            f[j] = fnm(V[:, j].copy())

    f[np.isnan(f)] = math.inf

    nf = n + 1
    ordr = np.argsort(f, kind="stable")
    f = f[ordr]
    V = V[:, ordr]

    rho = 1.0
    gamma = 0.5
    chi = 2.0
    sigma = 0.5
    oshrink = 1
    restarts = 0
    orth = 0
    dist = f[n] - f[0]

    v = V[:, 1:] - V[:, [0]]
    delf = f[1:] - f[0]
    diam = np.sqrt(_colsums(v * v))
    sgrad = _crossprod_t(v, delf)
    with np.errstate(all="ignore"):  # R: division by zero is Inf / NaN
        alpha = float(np.float64(1e-04) * np.max(diam) / np.sqrt(np.float64(_rsum(sgrad * sgrad))))
    simplex_size = _rsum(np.abs(V[:, 1:] - V[:, [0]])) / max(1.0, _rsum(np.abs(V[:, 0])))

    itc = 0
    conv = 0
    message = "Succesful convergence"

    def cond():
        return _and3(_cmp(lambda a, b: a < b, nf, maxfeval), restarts < restarts_max,
                     _cmp(lambda a, b: a > b, dist, ftol), _cmp(lambda a, b: a > b, simplex_size, 1e-06))

    xnew = fnew = None
    while cond():
        fbc = _rmean(f)
        happy = 0
        itc += 1
        xbar = _rowmeans(V[:, :n])
        xr = (1 + rho) * xbar - rho * V[:, n]
        fr = fnm(xr)
        nf += 1
        if fr != fr:
            fr = math.inf

        if fr >= f[0] and fr < f[n - 1]:
            happy = 1
            xnew = xr
            fnew = fr
        elif fr < f[0]:
            xe = (1 + rho * chi) * xbar - rho * chi * V[:, n]
            fe = fnm(xe)
            if fe != fe:
                fe = math.inf
            nf += 1
            if fe < fr:
                xnew = xe
                fnew = fe
                happy = 1
            else:
                xnew = xr
                fnew = fr
                happy = 1
        elif fr >= f[n - 1] and fr < f[n]:
            xc = (1 + rho * gamma) * xbar - rho * gamma * V[:, n]
            fc = fnm(xc)
            if fc != fc:
                fc = math.inf
            nf += 1
            if fc <= fr:
                xnew = xc
                fnew = fc
                happy = 1
        elif fr >= f[n]:
            xc = (1 - gamma) * xbar + gamma * V[:, n]
            fc = fnm(xc)
            if fc != fc:
                fc = math.inf
            nf += 1
            if fc < f[n]:
                xnew = xc
                fnew = fc
                happy = 1

        if happy == 1 and oshrink == 1:
            fbt = _rmean(np.append(f[:n], fnew))
            delfb = fbt - fbc
            armtst = alpha * _rsum(sgrad * sgrad)
            if _lt(-armtst / n, delfb):
                if trace:
                    sys.stdout.write("Trouble - restarting: \n")
                restarts += 1
                orth = 1
                diams = float(np.min(diam))
                sx = _rsign(0.5 * _rsign(sgrad))
                happy = 0
                V[:, 1:] = V[:, [0]]
                for i in range(n):
                    V[i, i + 1] = V[i, i + 1] - diams * sx[i]

        if happy == 1:
            V[:, n] = xnew
            f[n] = fnew
            ordr = np.argsort(f, kind="stable")
            V = V[:, ordr]
            f = f[ordr]
        elif happy == 0 and restarts < restarts_max:
            if orth == 0:
                orth = 1
            V[:, 1:] = V[:, [0]] - sigma * (V[:, 1:] - V[:, [0]])
            for j in range(1, n + 1):
                f[j] = fnm(V[:, j].copy())
            nf += n
            ordr = np.argsort(f, kind="stable")
            V = V[:, ordr]
            f = f[ordr]

        v = V[:, 1:] - V[:, [0]]
        delf = f[1:] - f[0]
        diam = np.sqrt(_colsums(v * v))
        simplex_size = _rsum(np.abs(v)) / max(1.0, _rsum(np.abs(V[:, 0])))

        f[np.isnan(f)] = math.inf

        dist = f[n] - f[0]
        sgrad = _crossprod_t(v, delf)
        if trace and not (itc % 2):
            sys.stdout.write("iter:  %d \n value:  %s \n" % (itc, _chr7(f[0])))

    a_, b_ = _cmp(lambda a, b: a <= b, dist, ftol), _cmp(lambda a, b: a <= b, simplex_size, 1e-06)
    if a_ is True or b_ is True:  # R: dist <= ftol | simplex.size <= 1e-06
        conv = 0
        message = "Successful convergence"
    elif a_ is None or b_ is None:
        raise _na_error()
    elif nf >= maxfeval:
        conv = 1
        message = "Maximum number of fevals exceeded"
    elif restarts >= restarts_max:
        conv = 2
        message = "Stagnation in Nelder-Mead"

    return dict(par=V[:, 0].copy(), value=f[0] * (-1.0) ** int(bool(maximize)), feval=nf, restarts=restarts,
                convergence=conv, message=message)


def _chr7(x):
    """R: cat() of a double (7 significant digits)."""
    return "%.7g" % x


# ------------------------------------------------------------------------------------------------------------
# mads
# ------------------------------------------------------------------------------------------------------------

def mads(par, fn, lower=-math.inf, upper=math.inf, scale=1.0, control=None):
    """R: dfoptim::mads(par, fn, lower, upper, scale, control).
    Returns dict(par, value, feval, convergence (the final mesh size), iterlog)."""
    par = np.asarray(par, dtype=float)
    nvar = len(par)
    if nvar == 1:
        raise ValueError("For univariate functions use some different method.")
    lower = np.atleast_1d(np.asarray(lower, dtype=float))
    upper = np.atleast_1d(np.asarray(upper, dtype=float))
    if len(lower) == 1:
        lower = np.repeat(lower, nvar)
    if len(upper) == 1:
        upper = np.repeat(upper, nvar)
    if not np.all(lower <= upper):
        raise ValueError("All lower limits must be smaller than upper limits.")
    if not np.all(lower <= par) or not np.all(par <= upper):
        raise ValueError("Infeasible starting values -- check limits.")
    scale = np.atleast_1d(np.asarray(scale, dtype=float))
    if len(scale) == 1:
        scale = np.repeat(scale, nvar)
    is_bounded = True
    nfl, nfu = int(np.sum(np.isfinite(lower))), int(np.sum(np.isfinite(upper)))
    if nfl == 0 and nfu == 0:
        is_bounded = False
    elif nfl < nvar or nfu < nvar:
        raise ValueError("Bounds must be all finite or all infinite, but not partially finite.")
    elif not np.all(scale < (upper - lower)):
        raise ValueError("Scale factor is larger than bound width.")

    offset = np.zeros(nvar)
    scaling = np.ones(nvar)
    if is_bounded:
        offset = lower
        scaling = upper - lower

    param = dict(trace=True, tol=0.000001, maxfeval=10000, maximize=False, pollStyle="lite", deltaInit=0.01,
                 expand=4, lineSearch=20, seed=1138)
    _apply_control(param, dict(control or {}), list(param))
    if not np.all(scale > param["tol"]):
        raise ValueError("Scaling factor smaller than tolerance, please revise.")

    r_rng.set_seed(param["seed"])
    sgn = -1.0 if param["maximize"] else 1.0
    if is_bounded:
        def blackbox(x):
            return sgn * fn(offset + (x + 1) * scaling / 2)
        best_x = 2 * (par - offset) / scaling - 1
    else:
        def blackbox(x):
            return sgn * fn(offset + x * scaling)
        best_x = (par - offset) / scaling

    delta = param["deltaInit"]
    poll_size = nvar + 1 if param["pollStyle"] == "lite" else 2 * nvar
    n = 1
    fib = None
    zoom = param["expand"]
    if param["lineSearch"] > 2:
        fib = [1, 2]
        for k in range(3, int(param["lineSearch"]) + 1):
            fib.append(fib[k - 2] + fib[k - 3])
    best_f = blackbox(best_x)

    go_ahead = True
    log = [(1, param["deltaInit"], 0, best_f)]
    while go_ahead:
        found_better = False
        search_success = 0
        current_x = best_x

        poll_x = _poll_set(best_x, poll_size, delta, scale)
        poll_y = np.empty(poll_x.shape[0])
        for i in range(poll_x.shape[0]):
            x = poll_x[i, :]
            ok = _all3(lower <= x, x <= upper)
            poll_y[i] = blackbox(x) if ok else math.nan
        n += int(np.sum(~np.isnan(poll_y)))
        ok_idx = np.where(~np.isnan(poll_y))[0]
        if len(ok_idx):
            pm = ok_idx[int(np.argmin(poll_y[ok_idx]))]  # which.min: first minimum
            if _lt(poll_y[pm], best_f):
                found_better = True
                best_f = poll_y[pm]
                best_x = poll_x[pm, :].copy()

        if found_better and fib is not None:
            ls_x = _linesearch_set(best_x, best_x - current_x, delta, fib, scale)
            for k in range(len(fib)):
                x = ls_x[k, :]
                if not _all3(lower <= x, x <= upper):
                    break  # ifelse(..., NA) is not numeric
                ls_y = blackbox(x)
                n += 1
                if _lt(ls_y, best_f):
                    best_f = ls_y
                    best_x = x.copy()
                    search_success = fib[k]
                else:
                    break

        if found_better:
            delta = delta * zoom
            if delta > 1:
                delta = 1
        else:
            delta = delta / math.sqrt(zoom)
        if delta <= param["tol"] or n >= param["maxfeval"]:
            go_ahead = False

        log.append((n, delta, search_success, best_f))
        if param["trace"]:
            sys.stderr.write("n= %s    lsearch= %s    f= %s    delta= %s\n"
                             % (_chr(n), _chr(search_success), _chr(best_f), _chr(delta)))

    if is_bounded:
        out_par = offset + (best_x + 1) * scaling / 2
    else:
        out_par = offset + best_x * scaling
    iterlog = None
    if param["trace"]:
        iterlog = dict(n=[r[0] for r in log], delta=[r[1] for r in log], searchSuccess=[r[2] for r in log],
                       f=[r[3] for r in log])
    return dict(par=out_par, value=best_f, feval=n, convergence=delta, iterlog=iterlog)


def _all3(a, b):
    """R: all(a & b) with NaN operands: any FALSE gives FALSE, otherwise NA (ifelse then returns NA)."""
    a = np.asarray(a)
    b = np.asarray(b)
    return bool(np.all(a & b))


def _poll_set(center, npoints, mesh, custom_scale):
    n = npoints
    m = len(center)
    tempx = np.zeros((m, m))
    stepsize = 1 if mesh > 1 else math.floor(m / mesh)
    for i in range(1, m + 1):
        tempx[i - 1, i - 1] = stepsize * float(np.sign(1 - 2 * r_rng.unif_rand()))
        for j in range(0, i):  # j in 1:i-1  ==  (1:i) - 1  ==  0, 1, ..., i-1
            val = math.floor(stepsize * (1 - 2 * r_rng.unif_rand()))
            if j >= 1:
                tempx[i - 1, j - 1] = val
    # apply(tempx, 1, function(x) sample(x)): each row shuffled, the results become the columns
    t1 = np.column_stack([tempx[i, :][r_rng.sample_perm(m)] for i in range(m)])
    t2 = np.column_stack([t1[i, :][r_rng.sample_perm(m)] for i in range(m)])
    tempx = t2
    if n == m + 1:
        tempx = mesh * tempx
        avrg = _colsums(tempx) / m
        with np.errstate(all="ignore"):
            extra = -avrg / np.sqrt(avrg * avrg)
        tempx = np.vstack([tempx, extra])
    else:
        tempx = mesh * np.vstack([tempx, -tempx])
    zoom = mesh * custom_scale
    return zoom[None, :] * tempx + np.asarray(center, dtype=float)[None, :]


def _linesearch_set(center, slope, delta, increments, custom_scale):
    tempx = np.zeros((len(increments), len(center)))
    for k in range(tempx.shape[0]):
        for j in range(tempx.shape[1]):
            tempx[k, j] = center[j] + delta * custom_scale[j] * increments[k] * slope[j]
    return tempx
