# End-to-end slice: the port's own rma.mv objective (R's 6-vector) driven by the ucminf prototype, compared
# call by call with R's .ll.rma.mv trace.
import json, sys, numpy as np
sys.path.insert(0, '.')
import metafor as mf
from metafor import _mv_optim as mo
import ucminf_v2 as U, spblas
inp = json.load(open('inputs.json'))
d = {k: (np.array([np.nan if z is None else z for z in v], dtype=float) if all(isinstance(z, (int, float)) or z is None for z in v) else v)
     for k, v in inp['data']['kon'].items()}
cap = {}
orig = mo.MVLik.optimise
def spy(self, par0, optimizer="nlminb", optmethod="BFGS", optcontrol=None):
    cap['self'] = self; cap['par0'] = par0
    return orig(self, par0, optimizer=optimizer, optmethod=optmethod, optcontrol=optcontrol)
mo.MVLik.optimise = spy
mf.rma_mv(d['yi'], d['vi'], random="~ 1 | district/school", data=d)
S = cap['self']; par0 = cap['par0']; start, pos = S._r_start(par0); fr = np.where(S.free)[0]
log = []
def f(xr):
    xr = np.asarray(xr, float); x = xr[pos][fr]; pp = par0.copy(); pp[fr] = x; v = S.negll(pp); log.append(np.append(xr, v)); return v
r = U.ucminf(f, start, B=spblas)
T = np.loadtxt('trace-ucminf.tsv', delimiter='\t')
m = 0
for a, b in zip(log, T):
    if np.array_equal(a, b): m += 1
    else: break
print('start', start, '| calls', len(log), 'R', len(T), '| bit-equal leading (x and f)', m)
print('result conv', r['convergence'], 'neval', r['neval'], 'value %.17g' % r['value'], 'maxgrad %.7g' % r['maxgradient'], 'stepmax %.7g' % r['stepmax'])
print('R:     conv 4 neval 18 value 7.958724 maxgrad 1.014242e-06 stepmax 4.2875e-02 -> metafor error "Optimizer (ucminf::ucminf) did not achieve convergence (convergence = 4)."')
