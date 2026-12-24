import numpy as np
from metafor import escalc, rma, leave1out, load_dataset

bcg = load_dataset("dat.bcg")
dat = escalc("RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
res = rma(dat["yi"], dat["vi"])                        # random-effects model, REML
l1o = leave1out(res)                                   # also res.leave1out()
print(l1o)
l1o_rr = leave1out(res, transf=np.exp)                 # back-transform to risk ratios
print(l1o_rr)
l1o_grp = leave1out(res, cluster=bcg["alloc"])         # leave out whole allocation groups
print(l1o_grp)