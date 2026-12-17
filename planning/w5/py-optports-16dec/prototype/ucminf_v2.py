"""Stage-0 prototype v2 of ucminf 1.2.3 (UCMINF, H.B. Nielsen), translated from the routine structure of the
compiled ucminf.so in the oracle library (gfortran 14.2 -O2, arm64; disassembly read with otool: subroutines
UCMINF, SLINE and the C gradient GR).  Fused multiply-adds that gfortran/clang emitted are reproduced with
math.fma.  BLAS level-1/2 calls go through a pluggable backend ('veclib' = R's libRblas via ctypes, for
diagnosis; 'py' = plain numpy/Python loops)."""
import math, numpy as np

class PyBLAS:
    @staticmethod
    def ddot(x, y):
        s = 0.0
        for a, b in zip(x, y): s += a * b
        return s
    @staticmethod
    def dnrm2(x):
        return math.sqrt(PyBLAS.ddot(x, x))
    @staticmethod
    def daxpy(a, x, y): return np.array([yi + a * xi for xi, yi in zip(x, y)])
    @staticmethod
    def dscal(a, x): return np.array([a * xi for xi in x])
    @staticmethod
    def dspmv(alpha, Ap, x, beta, y):
        n = len(x); A = unpackL(Ap, n); out = np.zeros(n)
        for i in range(n):
            t = 0.0
            for j in range(n): t += A[i, j] * x[j]
            out[i] = alpha * t + (beta * y[i] if beta != 0 else 0.0)
        return out
    @staticmethod
    def dspr2(alpha, x, y, Ap):
        n = len(x); Ap = np.array(Ap, float); k = 0
        for j in range(n):
            t1 = alpha * y[j]; t2 = alpha * x[j]
            for i in range(j, n):
                Ap[k] = Ap[k] + x[i] * t1 + y[i] * t2; k += 1
        return Ap

def packL(M):
    n = M.shape[0]; return np.concatenate([M[j:, j] for j in range(n)])
def unpackL(Ap, n):
    M = np.zeros((n, n)); k = 0
    for j in range(n):
        M[j:, j] = Ap[k:k + n - j]; M[j, j:] = Ap[k:k + n - j]; k += n - j
    return M

def gr(fn, x, f0, grstep):
    """ucminf's C routine gr (forward differences): dx = fma(|x_i|, grstep1, grstep2)."""
    n = len(x); g = np.zeros(n)
    for i in range(n):
        xp = x.copy(); dx = math.fma(abs(x[i]), grstep[0], grstep[1]); xp[i] = x[i] + dx
        g[i] = (fn(xp) - f0) / dx
    return g

def sline(B, fn, x, f, g, h, meval, grstep):
    """UCMINF's soft line search.  Returns (alpha, fn, g, sl, neval)."""
    alpha = 0.0; fnew = f; neval = 0
    d0 = B.ddot(g, h); sl = [d0, d0]
    if d0 >= 0: return alpha, fnew, g, sl, neval
    gam = d0 * 0.995; agam = abs(gam); b1 = d0 * 0.05; f0 = f
    xa = [0.0, f, d0]            # a: (alpha, f, dphi)
    xb = [1.0, None, None]
    expanded = False; atrial = 1.0
    while True:   # evaluate b
        w = B.daxpy(atrial, h, x.copy())
        fb = fn(w); gb = gr(fn, w, fb, grstep); neval += 1
        db = B.ddot(gb, h); xb = [atrial, fb, db]
        lam = math.fma(b1, xb[0], f0)
        if atrial == 1.0: sl[1] = db
        if not (lam >= fb): break
        if not (db <= agam): break
        alpha = xb[0]; fnew = fb; sl[1] = db; g = gb
        if atrial < 2.0 and db < gam:
            xa = list(xb); expanded = True; atrial = 2.0; continue
        return alpha, fnew, g, sl, neval
    if expanded: return alpha, fnew, g, sl, neval
    D = xb[0] - xa[0]
    while neval != meval:
        c = (xb[1] - xa[1]); c = math.fma(-D, xa[2], c)          # fmsub: c - D*d_a
        if n_e15(len(x)) * xb[0] < c:
            lo = math.fma(D, 0.1, xa[0]); hi = math.fma(-D, 0.1, xb[0])
            t = (D * D) / c
            an = math.fma(-(xa[2] * 0.5), t, xa[0])
            an = min(max(an, lo), hi)
        else:
            an = (xa[0] + xb[0]) * 0.5
        w = B.daxpy(an, h, x.copy())
        fc = fn(w); gc = gr(fn, w, fc, grstep); neval += 1
        dc = B.ddot(gc, h)
        lam = math.fma(b1, an, f0)
        if fc < lam:
            alpha = an; sl[1] = dc; fnew = fc; g = gc; xa = [an, fc, dc]
            if abs(dc) <= agam: return alpha, fnew, g, sl, neval
        else:
            xb = [an, fc, dc]
        D = xb[0] - xa[0]
        if D <= 0: return alpha, fnew, g, sl, neval
    return alpha, fnew, g, sl, neval

def n_e15(n): return float(n) * 1e-15

def ucminf(fn, par, B=PyBLAS, stepmax=1.0, grtol=1e-6, xtol=1e-12, maxeval=500, grstep=(1e-6, 1e-8)):
    x = np.asarray(par, float).copy(); n = len(x)
    Dp = packL(np.eye(n)); Delta = float(stepmax)
    f = fn(x.copy()); g = gr(fn, x, f, grstep); neval = 1
    nx = B.dnrm2(x); gn = float(np.max(np.abs(g)))
    if gn <= grtol:
        return dict(par=x, value=f, convergence=1, maxgradient=gn, laststep=0.0, stepmax=Delta, neval=neval)
    redu = True; icontr = 0
    while True:
        xp = x.copy(); gp = g.copy()
        h = B.dspmv(-1.0, Dp, g, 0.0, np.zeros(n))
        nh = B.dnrm2(h)
        thrx = (xtol + nx) * xtol
        if thrx >= nh:
            return dict(par=x, value=f, convergence=2, maxgradient=gn, laststep=nh, stepmax=Delta, neval=neval, D=Dp)
        if Delta < nh or redu:
            h = B.dscal(Delta / nh, h); redu = True
        alpha, fnew, gnew, sl, ne = sline(B, fn, x, f, g, h, 5, grstep)
        if alpha == 0.0:
            return dict(par=x, value=f, convergence=4, maxgradient=gn, laststep=0.0, stepmax=Delta, neval=neval, D=Dp)
        neval += ne; g = gnew; gn = float(np.max(np.abs(g))); f = fnew
        x = B.daxpy(alpha, h, x)
        nx = B.dnrm2(x)
        w1 = B.daxpy(-1.0, x, xp)            # xp - x
        ns = B.dnrm2(w1)
        if alpha < 1.0: Delta = Delta * 0.35
        elif redu and sl[1] < sl[0] * 0.7: Delta = Delta * 3.0
        s = B.dscal(-1.0, w1)
        w2 = B.daxpy(-1.0, g, gp)            # gp - g = -y
        d8 = B.ddot(w2, s)                   # -y's
        if ns * 1e-8 * B.dnrm2(w2) < -d8:
            v = B.dspmv(-1.0, Dp, w2, 0.0, np.zeros(n))   # D y
            yv = B.ddot(w2, v)                             # -y'Dy
            a = -((yv / d8) + 1.0) / d8
            v = B.dscal(1.0 / d8, v)                       # -Dy/yh
            v = B.daxpy(a * 0.5, s, v)
            Dp = B.dspr2(1.0, s, v, Dp)
        thrx = (xtol + nx) * xtol
        Delta = max(Delta, thrx)
        if neval >= maxeval: icontr = 3
        if ns <= thrx:
            icontr = 1 if gn <= grtol else 2
        elif gn <= grtol:
            icontr = 1
        redu = False
        if icontr != 0:
            return dict(par=x, value=f, convergence=icontr, maxgradient=gn, laststep=ns, stepmax=Delta, neval=neval, D=Dp)
