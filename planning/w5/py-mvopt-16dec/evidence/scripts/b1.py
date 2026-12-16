import numpy as np
from metafor._bobyqa import minqa_bobyqa
pts=[]
dx=np.array([3.6744937287043653,3.6744937287043653,1,1,1,1.])
def f(z):
    pts.append(np.array(z)*dx); return float(np.sum((z-0.3)**2))
for lo,hi in [(-np.inf,np.inf),(-1e30,1e30)]:
    pts.clear()
    minqa_bobyqa(f, np.array([-1,-1,0,0,0,0.]), lower=lo, upper=hi, npt=13, rhobeg=1.0, rhoend=1e-6, maxfun=30)
    for i,p in enumerate(pts[:16]): print(i+1,np.round(p,4))
    print()
