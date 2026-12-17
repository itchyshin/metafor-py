"""Stage-0 nloptr probe: NLopt LN_BOBYQA as reached from nloptr::nloptr(x0, f, opts=list(algorithm=
'NLOPT_LN_BOBYQA', ftol_rel=1e-8)), modelled as the port's Powell BOBYQA (_bobyqa.py, bit-equal to minqa) on
NLopt's rescaled problem: default initial step dx_i = |x0_i| (1 if x0_i = 0), s = dx/dx[0]
(nlopt_compute_rescaling, read from nloptr.so), rhobeg = dx[0], npt = 2n+1.  Counts R trace points reproduced."""
import sys, numpy as np
sys.path.insert(0, '.')
from metafor import _bobyqa as PB
T = np.loadtxt('trace-nloptr.tsv', delimiter='\t')
look = {T[i, :6].tobytes(): T[i, 6] for i in range(len(T))}
# signed zeros: compare with == on values
x0 = T[0, :6].copy(); n = 6
dx = np.where(x0 != 0, x0, 1.0)   # nlopt_set_default_initial_step: step = x[i] (signed), 1 if x[i] == 0
s = dx / dx[0]; s[0] = 1.0; rb = abs(dx[0] / s[0])
log = [x0.copy(), x0.copy()]          # nloptr's R wrapper evaluates f(x0) twice before NLopt
def f_scaled(xs):
    x = np.asarray(xs, float)[:n] * s if len(xs) == n else None
    log.append(x.copy())
    for i in range(len(T)):
        if np.array_equal(T[i, :6], x): return T[i, 6]
    raise KeyError
for lo, hi, lab in ((-np.inf, np.inf, 'bounds +-Inf'), (-1e300, 1e300, 'bounds +-1e300 (HUGE_VAL-like)')):
    del log[2:]
    try:
        xs = np.concatenate([[0.0], x0 / s]); xl = np.full(n + 1, lo); xu = np.full(n + 1, hi)
        PB.bobyqa(f_scaled, n, 2 * n + 1, xs, xl, xu, rb, 1e-12, 200)
    except Exception:
        pass
    m = 0
    for a, b in zip(log, T):
        if np.array_equal(a, b[:6]): m += 1
        else: break
    print(lab, ': R trace points reproduced (leading)', m, 'of', len(T), '| first mismatch: R', T[m, :6], 'probe', log[m] if m < len(log) else None)
m = 21
a, b = log[m], T[m, :6]
print('call 22 difference (probe - R):', a - b, '| ulps:', [int(abs(np.float64(u).view(np.int64) - np.float64(v).view(np.int64))) for u, v in zip(a, b)])
