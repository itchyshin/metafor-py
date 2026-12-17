# SPDX-License-Identifier: GPL-2.0-or-later
"""Pure-Python translation of ucminf::ucminf() (R package ucminf 1.2.3): H. B. Nielsen's UCMINF.

Credits and sources
-------------------
* H. B. Nielsen (2000), UCMINF - an algorithm for unconstrained, nonlinear optimization, Report IMM-REP-2000-19,
  Technical University of Denmark.  The Fortran subroutines UCMINF, SLINE and SPCHOL and the C gradient routine
  GR translated here are his and the package authors' (ucminf maintained by K. Hansen Dakpo; earlier S. B. Nielsen,
  H. B. Nielsen).
* The R interface (ucminf::ucminf, R code) was read from the installed package with deparse().

Provenance of the compiled text: the ucminf source tarball was NOT on this machine and nothing was downloaded.
The routines were translated from the CRAN arm64 build of ucminf.so in the oracle library (gfortran 14.2 -O2
-mcpu=apple-m1, with its .dSYM), read with ``otool -tV``: control flow, constants (__TEXT,__const: 0.995, 0.05,
0.1, 1e-15, 1e-8, 0.35, 0.7, 3) and every BLAS call (DCOPY, DAXPY, DSCAL, DDOT, DNRM2, IDAMAX, DSPMV, DSPR2,
DSPR).  The fused multiply-adds the compilers emitted (one in GR, six in SLINE) are written with ``_fm``.

BLAS: R's ucminf.so calls R's libRblas, which on this machine is Apple's vecLib (Accelerate).  vecLib's daxpy
is fused and its ddot / dspmv / dspr2 sum in their own order, and on general problems those last bits change
the path (tests/test_ucminf_r.py).  The vector work below therefore goes through ``scipy.linalg.blas``; with a
scipy built on Accelerate (macOS arm64 wheels) it equals R's libRblas bit for bit.  With another BLAS the
algorithm is the same and the results agree to rounding, not to the bit.

Checked against R: every call of the objective (point and value) and every returned field, including the
inverse Hessian, on R traces of the rma.mv kon case and test functions (tests/test_ucminf_r.py).
"""
import math
import platform

import numpy as np
from scipy.linalg import blas as _B

from ._fma import fma as _fma_impl

__all__ = ["ucminf"]

FUSED = platform.machine().lower() in ("arm64", "aarch64")


def _fm(a, b, c):
    """a*b + c at a site the compiled ucminf fuses (one rounding on arm64, two elsewhere)."""
    if not FUSED:
        return a * b + c
    try:
        return float(_fma_impl(float(a), float(b), float(c)))
    except ValueError:
        return math.nan
    except OverflowError:
        return float(a) * float(b) + float(c)


def _minnm(a, b):
    """fminnm: the number when one argument is NaN."""
    if a != a:
        return b
    if b != b:
        return a
    return a if a <= b else b


def _maxnm(a, b):
    """fmaxnm: the number when one argument is NaN."""
    if a != a:
        return b
    if b != b:
        return a
    return a if a >= b else b


# BLAS through scipy (Fortran interface semantics, unit strides)
def _ddot(x, y):
    return float(_B.ddot(x, y))


def _dnrm2(x):
    return float(_B.dnrm2(x))


def _daxpy(a, x, y):          # y + a*x (new array)
    return _B.daxpy(x, np.array(y, dtype=float), a=float(a))


def _dscal(a, x):
    return _B.dscal(float(a), np.array(x, dtype=float))


def _dspmv(alpha, ap, x):      # alpha * A x, A packed lower, beta = 0
    n = len(x)
    return _B.dspmv(n, float(alpha), ap, x, beta=0.0, y=np.zeros(n), lower=1)


def _dspr2(alpha, x, y, ap):   # A + alpha (x y' + y x'), packed lower
    return _B.dspr2(len(x), float(alpha), x, y, np.array(ap, dtype=float), lower=1)


def _dspr(alpha, x, ap):
    return _B.dspr(len(x), float(alpha), x, np.array(ap, dtype=float), lower=1)


def _idamax_abs(v):
    """|v(IDAMAX(v))|: the first element of largest modulus."""
    best = abs(float(v[0]))
    for t in v[1:]:
        if abs(float(t)) > best:
            best = abs(float(t))
    return best


def _spchol(n, ap):
    """SUBROUTINE SPCHOL: Cholesky factor of a packed (lower) matrix in place.  Returns (ap, info); info = j > 0
    when the j-th pivot is not positive."""
    ap = np.array(ap, dtype=float)
    k = 0                                   # 0-based index of A(j,j)
    for j in range(1, n + 1):
        d = ap[k]
        if not (d > 0.0):
            return ap, j
        d = math.sqrt(d)
        ap[k] = d
        m = n - j
        if m <= 0:
            break
        ap[k + 1:k + 1 + m] = _dscal(1.0 / d, ap[k + 1:k + 1 + m])
        col = ap[k + 1:k + 1 + m].copy()
        k2 = k + 1 + m                      # start of the trailing packed block
        ap[k2:k2 + m * (m + 1) // 2] = _dspr(-1.0, col, ap[k2:k2 + m * (m + 1) // 2])
        k = k2
    return ap, 0


class _Fun:
    """The objective as ucminf's C routine func sees it: fn(x) as a double (no finiteness check)."""

    def __init__(self, fn):
        self.fn = fn

    def __call__(self, x):
        return float(self.fn(np.array(x, dtype=float)))


def _gr(fun, x, f0, grad, grstep):
    """C routine gr: forward (grad = 1) or central (grad = 2) differences, dx = |x_i| * grstep1 + grstep2 (fused)."""
    n = len(x)
    g = np.zeros(n)
    for i in range(n):
        xt = np.array(x, dtype=float)
        dx = _fm(abs(xt[i]), grstep[0], grstep[1])
        xt[i] = xt[i] + dx
        fp = fun(xt)
        if grad == 1:
            g[i] = (fp - f0) / dx
        else:
            dx2 = dx + dx
            xt[i] = xt[i] - dx2
            fm = fun(xt)
            g[i] = (fp - fm) / dx2
    return g


def _sline(fun, x, f, g, h, meval, grad, grstep):
    """SUBROUTINE SLINE: soft line search along h from x.  Returns (alpha, fn, g, sl, neval); g is the gradient
    at the accepted point (the input g when alpha = 0)."""
    n = len(x)
    alpha = 0.0
    fnew = f
    neval = 0
    d0 = _ddot(g, h)
    sl = [d0, d0]
    if not (d0 < 0.0):
        return alpha, fnew, g, sl, neval
    gam = d0 * 0.995                         # beta2 * phi'(0)
    agam = abs(gam)
    b1 = d0 * 0.05                           # beta1 * phi'(0)
    f0 = f
    a_ = [0.0, f, d0]                        # XFD(:,1): alpha, f, phi' at a
    expanded = False
    atrial = 1.0
    while True:                              # trial b = 1, possibly once more at b = 2
        w = _daxpy(atrial, h, x)
        fb = fun(w)
        gb = _gr(fun, w, fb, grad, grstep)
        neval += 1
        db = _ddot(gb, h)
        b_ = [atrial, fb, db]
        lam = _fm(b1, b_[0], f0)
        if atrial == 1.0:
            sl[1] = db
        if not (lam >= fb):
            break
        if not (db <= agam):
            break
        alpha, fnew, g = b_[0], fb, gb
        sl[1] = db
        if atrial < 2.0 and db < gam:
            a_ = list(b_)
            expanded = True
            atrial = 2.0
            continue
        return alpha, fnew, g, sl, neval
    if expanded:
        return alpha, fnew, g, sl, neval
    dd = b_[0] - a_[0]
    while neval != meval:
        c = _fm(-dd, a_[2], b_[1] - a_[1])   # (phi(b) - phi(a)) - D phi'(a), fused
        if float(n) * 1e-15 * b_[0] < c:
            lo = _fm(dd, 0.1, a_[0])
            hi = _fm(-dd, 0.1, b_[0])
            t = (dd * dd) / c
            an = _fm(-(a_[2] * 0.5), t, a_[0])
            an = _minnm(_maxnm(an, lo), hi)
        else:
            an = (a_[0] + b_[0]) * 0.5
        w = _daxpy(an, h, x)
        fc = fun(w)
        gc = _gr(fun, w, fc, grad, grstep)
        neval += 1
        dc = _ddot(gc, h)
        lam = _fm(b1, an, f0)
        if fc < lam:
            alpha, fnew, g = an, fc, gc
            sl[1] = dc
            a_ = [an, fc, dc]
            if abs(dc) <= agam:
                return alpha, fnew, g, sl, neval
        else:
            b_ = [an, fc, dc]
        dd = b_[0] - a_[0]
        if not (dd > 0.0):
            return alpha, fnew, g, sl, neval
    return alpha, fnew, g, sl, neval


def _ucminf_f(fun, x, stepmax, eps, maxfun, icontr_in, grad, grstep, dgiven=None):
    """SUBROUTINE UCMINF.  Returns dict(par, icontr, f, gn, laststep, stepmax, neval, d) with d the packed inverse
    Hessian (W(4n+1 : 4n+n(n+1)/2))."""
    x = np.array(x, dtype=float)
    n = len(x)
    out = dict(par=x, icontr=0, f=0.0, gn=0.0, laststep=0.0, stepmax=stepmax, neval=maxfun, d=None)
    if n <= 0:
        out["icontr"] = -2
        return out
    if icontr_in <= 0:
        raise NotImplementedError("ucminf's gradient-check mode (icontr <= 0) is not translated.")
    if not (stepmax > 0.0):
        out["icontr"] = -4
        return out
    if not (eps[0] > 0.0) or not (eps[1] > 0.0):
        out["icontr"] = -5
        return out
    if maxfun <= 0:
        out["icontr"] = -6
        return out
    nn = n * (n + 1) // 2
    if icontr_in > 2:
        dp = np.array(dgiven, dtype=float)
        _, info = _spchol(n, dp.copy())
        if info != 0:
            out["icontr"] = -7
            return out
        redu = False
    else:
        dp = np.zeros(nn)
        k = 0
        for j in range(n):
            dp[k] = 1.0
            k += n - j
        redu = True
    delta = float(stepmax)
    f = fun(x)
    g = _gr(fun, x, f, grad, grstep)
    neval = 1
    nx = _dnrm2(x)
    gn = _idamax_abs(g)
    if gn <= eps[0]:
        out.update(icontr=1, f=f, gn=gn, laststep=0.0, stepmax=delta, neval=neval, d=dp, par=x)
        return out
    icontr = 0
    while True:
        xp = x.copy()
        gp = g.copy()
        h = _dspmv(-1.0, dp, g)
        nh = _dnrm2(h)
        thrx = (eps[1] + nx) * eps[1]
        if thrx >= nh:
            out.update(icontr=2, f=f, gn=gn, laststep=nh, stepmax=delta, neval=neval, d=dp, par=x)
            return out
        if delta < nh or redu:
            h = _dscal(delta / nh, h)
            redu = True
        alpha, fnew, gnew, sl, ne = _sline(fun, x, f, g, h, 5, grad, grstep)
        if alpha == 0.0:
            out.update(icontr=4, f=f, gn=gn, laststep=0.0, stepmax=delta, neval=neval, d=dp, par=x)
            return out
        neval += ne
        g = gnew
        gn = _idamax_abs(g)
        f = fnew
        x = _daxpy(alpha, h, x)
        nx = _dnrm2(x)
        w1 = _daxpy(-1.0, x, xp)             # xp - x
        ns = _dnrm2(w1)
        if alpha < 1.0:
            delta = delta * 0.35
        elif redu and sl[1] < sl[0] * 0.7:
            delta = delta * 3.0
        s = _dscal(-1.0, w1)                 # x - xp
        w2 = _daxpy(-1.0, g, gp)             # gp - g = -y
        d8 = _ddot(w2, s)                    # -y's
        if ns * 1e-8 * _dnrm2(w2) < -d8:     # BFGS update of the inverse Hessian
            v = _dspmv(-1.0, dp, w2)         # D y
            yv = _ddot(w2, v)                # -y'Dy
            a = -((yv / d8) + 1.0) / d8
            v = _dscal(1.0 / d8, v)
            v = _daxpy(a * 0.5, s, v)
            dp = _dspr2(1.0, s, v, dp)
        thrx = (eps[1] + nx) * eps[1]
        delta = _maxnm(delta, thrx)
        if neval >= maxfun:
            icontr = 3
        if ns <= thrx:
            icontr = 1 if gn <= eps[0] else 2
        elif gn <= eps[0]:
            icontr = 1
        redu = False
        if icontr != 0:
            out.update(icontr=icontr, f=f, gn=gn, laststep=ns, stepmax=delta, neval=neval, d=dp, par=x)
            return out


_MESSAGES = {1: "Stopped by small gradient (grtol).", 2: "Stopped by small step (xtol).",
             3: "Stopped by function evaluation limit (maxeval)", 4: "Stopped by zero step from line search",
             -2: "Computation did not start: length(par) = 0.",
             -4: "Computation did not start: stepmax is too small.",
             -5: "Computation did not start: grtol or xtol <= 0.",
             -6: "Computation did not start: maxeval <= 0.",
             -7: "Computation did not start: given hessian not pos. definite.",
             -8: "Computation did not start: iw too small."}


def ucminf(par, fn, control=None):
    """ucminf::ucminf(par, fn, gr = NULL, control = control, hessian = 0).

    Returns dict(par, value, convergence, message, invhessian_lt, info) as R's list (invhessian.lt and info only
    when convergence > 0).  User gradients, the hessian argument and control$trace > 0 are not translated."""
    con = dict(trace=0, grtol=1e-6, xtol=1e-12, stepmax=1, maxeval=500, grad="forward", gradstep=[1e-6, 1e-8],
               invhessian_lt=None)
    for k, v in dict(control or {}).items():
        key = str(k).replace(".", "_")
        if key not in con:
            raise ValueError("names(control) %in% names(con) are not all TRUE")
        con[key] = v
    gradstep = [float(t) for t in np.ravel(con["gradstep"])]
    if len(gradstep) != 2 or con["grad"] not in ("forward", "central"):
        raise ValueError("length(con$gradstep) == 2 && con$grad %in% c(\"forward\", \"central\") is not TRUE")
    if float(np.ravel(con["trace"])[0]) > 0:
        raise NotImplementedError("ucminf control$trace > 0 (printing) is not translated.")
    par = np.array(np.ravel(par), dtype=float)
    n = len(par)
    grad = 1 if con["grad"] == "forward" else 2
    given = con["invhessian_lt"] is not None
    icontr_in = 1 + 2 * int(given)
    eps = (float(con["grtol"]), float(con["xtol"]))
    r = _ucminf_f(_Fun(fn), par, float(con["stepmax"]), eps, int(con["maxeval"]), icontr_in, grad, gradstep,
                  dgiven=np.ravel(con["invhessian_lt"]) if given else None)
    code = r["icontr"]
    ans = dict(par=np.array(r["par"], dtype=float), value=r["f"], convergence=code, message=_MESSAGES.get(code))
    if code > 0:
        ans["invhessian_lt"] = np.array(r["d"], dtype=float)
        ans["info"] = dict(maxgradient=r["gn"], laststep=r["laststep"], stepmax=r["stepmax"], neval=r["neval"])
    return ans
