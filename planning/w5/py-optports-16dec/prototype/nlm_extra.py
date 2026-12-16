import sys, numpy as np
sys.path.insert(0, '.')
import nlm_proto2 as P
def rosen(x): return 100*(x[1]-x[0]*x[0])**2 + (1-x[0])**2
def wood(x):
    return (100*(x[1]-x[0]*x[0])**2 + (1-x[0])**2 + 90*(x[3]-x[2]*x[2])**2 + (1-x[2])**2
            + 10.1*((x[1]-1)**2 + (x[3]-1)**2) + 19.8*(x[1]-1)*(x[3]-1))
for nm, f in (('rosen', rosen), ('wood', wood)):
    T = np.loadtxt('nlm-%s.tsv' % nm, delimiter='\t'); n = T.shape[1] - 1
    look = {T[i, :n].tobytes(): T[i, n] for i in range(len(T))}
    def fn(x, look=look, f=f):
        x = np.asarray(x, float); P.log.append(x.copy())
        if x.tobytes() not in look: raise KeyError
        return f(x)
    P.fn = fn; P.T = T[:, :n]
    for fma in (False, True):
        P.log.clear()
        try:
            x = T[0, :n].copy(); fv = fn(x); fv = fn(x); g = P.fstofd(x, fv); L = np.eye(n); first = True
            for it in range(200):
                p = P.lltslv(L, g, fma); xp, fp = P.lnsrch(x, fv, g, p, fma); gp = P.fstofd(xp, fp)
                L, first = P.secfac(L, x, g, xp, gp, first, fma); x, fv, g = xp, fp, gp
        except (KeyError, NotImplementedError, ValueError, ZeroDivisionError):
            pass
        m = 0
        for a, b in zip(P.log, T[:, :n]):
            if np.array_equal(a, b): m += 1
            else: break
        print(nm, 'fma', fma, 'bit-equal leading', m, 'of', len(T))
