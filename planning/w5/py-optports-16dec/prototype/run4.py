import sys, numpy as np
sys.path.insert(0,'.')
import ucminf_v2 as U, rblas, spblas
def rosen(x): return 100*(x[1]-x[0]*x[0])**2 + (1-x[0])**2
def wood(x):
    return (100*(x[1]-x[0]*x[0])**2 + (1-x[0])**2 + 90*(x[3]-x[2]*x[2])**2 + (1-x[2])**2
            + 10.1*((x[1]-1)**2 + (x[3]-1)**2) + 19.8*(x[1]-1)*(x[3]-1))
cases=[('rosen',rosen,[-1.2,1],{}),('wood',wood,[-3,-1,-3,-1],{}),('rosen_ctl',rosen,[-1.2,1],dict(stepmax=0.5,grtol=1e-10,xtol=1e-14,maxeval=60))]
for nm,f,p0,kw in cases:
    T=np.loadtxt('ucm-%s.tsv'%nm,delimiter='\t'); n=len(p0)
    for bn,B in (('veclib',rblas),('scipy-accelerate',spblas),('py',U.PyBLAS)):
        log=[]
        def fn(x): x=np.asarray(x,float); v=f(x); log.append(np.append(x,v)); return v
        r=U.ucminf(fn,p0,B=B,**kw)
        m=0
        for a,b in zip(log,T):
            if np.array_equal(a,b): m+=1
            else: break
        print(nm,bn,'calls R',len(T),'py',len(log),'bit-equal leading',m,'| conv',r['convergence'],'neval',r['neval'],'value %.17g'%r['value'],'stepmax %.17g'%r['stepmax'],'maxgrad %.17g'%r['maxgradient'])
        print('   invh', ' '.join('%.17g'%v for v in r['D']))
