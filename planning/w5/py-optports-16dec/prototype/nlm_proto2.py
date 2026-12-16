"""Stage-0 nlm probe, part 2: add the BFGS factored secant update (secfac + qrupdt, Dennis & Schnabel A9.4.2 /
A3.4.1) as remembered from uncmin.c, then the next Newton step.  FMA on/off variants."""
import math, sys, ctypes, itertools, numpy as np
sys.path.insert(0, '.'); import spblas as B
libm = ctypes.CDLL('/usr/lib/libSystem.B.dylib'); libm.hypot.restype = ctypes.c_double; libm.hypot.argtypes = [ctypes.c_double]*2
hyp = libm.hypot
T = np.loadtxt('trace-nlm.tsv', delimiter='\t')
look = {T[i, :6].tobytes(): T[i, 6] for i in range(len(T))}
log = []
def fn(x):
    x = np.asarray(x, float); log.append(x.copy()); k = x.tobytes()
    if k not in look: raise KeyError
    return look[k]
def fstofd(x, f):
    g = np.zeros(len(x)); rn = math.sqrt(1e-12)
    for j in range(len(x)):
        st = rn * max(abs(x[j]), 1.0); xp = x.copy(); xp[j] = x[j] + st
        g[j] = (fn(xp) - f) / st
    return g
def mac(a, b, c, fma): return math.fma(a, b, c) if fma else a * b + c
def lltslv(L, g, fma):
    n = len(g); b = -g; y = np.zeros(n)
    for i in range(n):
        s = 0.0
        for j in range(i): s = mac(L[i, j], y[j], s, fma) if False else s + L[i, j] * y[j]
        y[i] = (b[i] - s) / L[i, i]
    p = np.zeros(n)
    for i in reversed(range(n)):
        s = 0.0
        for j in range(i + 1, n): s += L[j, i] * p[j]
        p[i] = (y[i] - s) / L[i, i]
    return p
def lnsrch(x, f, g, p, fma):
    slp = B.ddot(g, p); lam = 1.0; first = True
    while True:
        xp = np.array([mac(lam, p[i], x[i], fma) for i in range(len(x))])
        fp = fn(xp)
        if fp <= mac(slp * 1e-4, lam, f, fma): return xp, fp
        if first:
            t = -lam * slp / ((fp - f - slp) * 2.0); first = False
        else:
            t1 = fp - f - lam * slp; t2 = pf - f - pl * slp; t3 = 1.0 / (lam - pl)
            a3 = 3.0 * t3 * (t1 / (lam * lam) - t2 / (pl * pl)); b = t3 * (t2 * lam / (pl * pl) - t1 * pl / (lam * lam))
            disc = b * b - a3 * slp
            t = (-b + math.copysign(1, a3) * math.sqrt(disc)) / a3 if disc > b * b else (-b - math.copysign(1, a3) * math.sqrt(disc)) / a3
            t = min(t, lam * 0.5)
        pl, pf = lam, fp
        lam = lam * 0.1 if t < lam * 0.1 else t
def qraux2(R, i, a, b):
    den = hyp(a, b); c = a / den; s = b / den
    for j in range(i, R.shape[0]):
        y = R[i, j]; z = R[i + 1, j]; R[i, j] = c * y - s * z; R[i + 1, j] = s * y + c * z
def secfac(L, x, g, xp, gp, first, fma):
    n = len(x); s = xp - x; y = gp - g
    den1 = B.ddot(s, y); sn = B.dnrm2(s); yn = B.dnrm2(y)
    if den1 < math.sqrt(np.finfo(float).eps) * sn * yn: return L, first
    u = L.T @ s if not fma else np.array([sum(L[j, i] * s[j] for j in range(i, n)) for i in range(n)])
    den2 = B.ddot(u, u); alp = math.sqrt(den1 / den2)
    if first:
        u = alp * u; L = np.tril(L) * alp; first = False; den2 = den1; alp = 1.0
    w = np.array([sum(L[i, j] * u[j] for j in range(i + 1)) for i in range(n)])
    reltol = math.sqrt(1e-12)
    if all(abs(y[i] - w[i]) < reltol * max(abs(g[i]), abs(gp[i])) for i in range(n)): return L, first
    w = y - alp * w; alp = alp / den1; u = alp * u
    R = np.triu(L.T.copy())
    k = n - 1
    while k > 0 and u[k] == 0.0: k -= 1
    for i in range(k - 1, -1, -1):
        if u[i] == 0.0:
            raise NotImplementedError('qraux1')
        qraux2(R, i, u[i], -u[i + 1]); u[i] = hyp(u[i], u[i + 1])
    for j in range(n): R[0, j] = mac(u[0], w[j], R[0, j], fma)
    for i in range(k):
        if R[i, i] == 0.0: raise NotImplementedError('qraux1')
        qraux2(R, i, R[i, i], -R[i + 1, i])
    return np.tril(R.T), first
def run(fma):
    log.clear()
    try:
        x = T[0, :6].copy(); f = fn(x); f = fn(x); g = fstofd(x, f); L = np.eye(6); first = True
        for it in range(12):
            p = lltslv(L, g, fma)
            xp, fp = lnsrch(x, f, g, p, fma)
            gp = fstofd(xp, fp)
            L, first = secfac(L, x, g, xp, gp, first, fma)
            x, f, g = xp, fp, gp
    except (KeyError, NotImplementedError, FloatingPointError):
        pass
    m = 0
    for a, b in zip(log, T):
        if np.array_equal(a, b[:6]): m += 1
        else: break
    return m, len(log)
for fma in (False, True):
    m, nc = run(fma)
    print('fma', fma, 'bit-equal leading R trace points', m, 'of', len(T), '(calls made %d)' % nc)
