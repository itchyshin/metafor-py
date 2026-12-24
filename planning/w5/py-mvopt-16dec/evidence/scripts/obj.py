import json, numpy as np, metafor as mf, sys
sys.path.insert(0,'fm')
inp=json.load(open('fm/inputs.json'))
d={k:(np.array([np.nan if z is None else z for z in v],dtype=float) if all(isinstance(z,(int,float)) or z is None for z in v) else v) for k,v in inp['data']['kon'].items()}
from metafor import _mv_optim as mo
cap={}
orig=mo.MVLik.optimise
def spy(self, par0, optimizer="nlminb", optmethod="BFGS", optcontrol=None):
    cap['self']=self; cap['par0']=par0; return orig(self, par0, optimizer=optimizer, optmethod=optmethod, optcontrol=optcontrol)
mo.MVLik.optimise=spy
fit=mf.rma_mv(d['yi'], d['vi'], random="~ 1 | district/school", data=d)
S=cap['self']; par0=cap['par0']
start,pos=S._r_start(par0)
fr=np.where(S.free)[0]
print('start',start,'pos',pos,'fr',fr)
def f(xr):
    x=np.asarray(xr)[pos][fr]; pp=par0.copy(); pp[fr]=x; return S.negll(pp)
for nm in ['nloptr','ucminf','nlm','nlminb']:
    T=np.loadtxt('trace-%s.tsv'%nm,delimiter='\t')
    bad=0; mx=0; ulps=[]
    for row in T:
        v=f(row[:6]); r=row[6]
        ulps.append(abs(np.float64(v).view(np.int64)-np.float64(r).view(np.int64)))
    print(nm,len(T),'bit-equal',sum(u==0 for u in ulps),'max ulps',max(ulps))
