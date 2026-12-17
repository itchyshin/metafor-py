import sys, numpy as np, scipy
sys.path.insert(0,'.'); import rblas as B
from scipy.linalg import blas as SB
print(scipy.__version__, [k for k in scipy.show_config(mode='dicts')['Build Dependencies']['blas'].items() if k[0] in ('name','version')])
rng=np.random.default_rng(3); N=3000
c=dict(npdot=0, np_norm=0, sp_ddot=0, sp_dnrm2=0, sp_dspmv=0, sp_dspr2=0, sp_daxpy=0)
for _ in range(N):
    n=int(rng.integers(2,13)); x=rng.standard_normal(n); y=rng.standard_normal(n)
    c['npdot']+= float(np.dot(x,y))==B.ddot(x,y)
    c['np_norm']+= float(np.linalg.norm(x))==B.dnrm2(x)
    c['sp_ddot']+= SB.ddot(x,y)==B.ddot(x,y)
    c['sp_dnrm2']+= SB.dnrm2(x)==B.dnrm2(x)
    M=rng.standard_normal((n,n)); M=M+M.T; Ap=B.packL(M)
    c['sp_dspmv']+= np.array_equal(SB.dspmv(n,-1.0,Ap,x,lower=1),B.dspmv(-1.,Ap,x,0.,np.zeros(n)))
    c['sp_dspr2']+= np.array_equal(SB.dspr2(n,1.0,x,y,Ap,lower=1),B.dspr2(1.,x,y,Ap))
    c['sp_daxpy']+= np.array_equal(SB.daxpy(x,y.copy(),a=0.7),B.daxpy(0.7,x,y))
print({k:'%d/%d'%(v,N) for k,v in c.items()})
