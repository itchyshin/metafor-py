import numpy as np
import metafor as mf

bcg = mf.load_dataset("dat.bcg")
dat = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
res = mf.rma("yi", "vi", mods="~ ablat", data=dat, method="REML", control=dict(optimizer="nlminb"))
print(round(float(res.tau2), 4))
print(np.round(np.asarray(res.beta).ravel(), 4))
sub = mf.rma("yi", "vi", data=dat, subset=[1, 2, 3, 4, 5], method="REML")
print(round(float(sub.beta[0]), 4), sub.k)
print(round(float(mf.transf_ilogit(0.0)), 2))
