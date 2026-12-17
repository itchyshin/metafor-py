import sys, math, numpy as np
sys.path.insert(0,'.'); import rblas as B, ucminf_v2 as U
P=U.PyBLAS; rng=np.random.default_rng(1)
def fma_dot(x,y):
    s=0.0
    for a,b in zip(x,y): s=math.fma(a,b,s)
    return s
for n in (2,4,6):
    c={'ddot':0,'ddot_fma':0,'dnrm2':0,'dnrm2_fma':0,'daxpy':0,'daxpy_fma':0,'dscal':0,'dspmv':0,'dspr2':0}
    N=2000
    for _ in range(N):
        x=rng.standard_normal(n); y=rng.standard_normal(n); a=rng.standard_normal()
        c['ddot']+= B.ddot(x,y)==P.ddot(x,y); c['ddot_fma']+=B.ddot(x,y)==fma_dot(x,y)
        c['dnrm2']+= B.dnrm2(x)==P.dnrm2(x); c['dnrm2_fma']+= B.dnrm2(x)==math.sqrt(fma_dot(x,x))
        c['daxpy']+= np.array_equal(B.daxpy(a,x,y),P.daxpy(a,x,y)); c['daxpy_fma']+= np.array_equal(B.daxpy(a,x,y),np.array([math.fma(a,xi,yi) for xi,yi in zip(x,y)]))
        c['dscal']+= np.array_equal(B.dscal(a,x),P.dscal(a,x))
        M=rng.standard_normal((n,n)); M=M+M.T; Ap=B.packL(M)
        c['dspmv']+= np.array_equal(B.dspmv(-1.,Ap,x,0.,np.zeros(n)),P.dspmv(-1.,Ap,x,0.,np.zeros(n)))
        c['dspr2']+= np.array_equal(B.dspr2(1.,x,y,Ap),P.dspr2(1.,x,y,Ap))
    print(n,{k:'%d/%d'%(v,N) for k,v in c.items()})
