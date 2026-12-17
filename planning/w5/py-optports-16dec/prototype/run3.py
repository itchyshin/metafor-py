import sys, numpy as np
sys.path.insert(0,'.')
import ucminf_v2 as U, rblas, spblas
T=np.loadtxt('trace-ucminf.tsv',delimiter='\t')
look={T[i,:6].tobytes():T[i,6] for i in range(len(T))}
class Div(Exception): pass
for name,B in (('veclib',rblas),('scipy-accelerate',spblas),('py',U.PyBLAS)):
    log=[]
    def fn(x):
        x=np.asarray(x,float); log.append(x.copy()); k=x.tobytes()
        if k not in look: raise Div(x)
        return look[k]
    try: r=U.ucminf(fn, T[0,:6], B=B); out={k:r[k] for k in ('convergence','value','maxgradient','laststep','stepmax','neval')}; out['par']=r['par'][:2]
    except Div as e: out='DIVERGED at call %d'%len(log)
    m=0
    for x,row in zip(log,T):
        if np.array_equal(x,row[:6]): m+=1
        else: break
    print(name,'bit-equal leading calls',m,'of',len(T),'| calls made',len(log),'|',out)
