import numpy as np
from metafor import load_dataset, escalc, rma, confint, predict

bcg = load_dataset("dat.bcg")
dat = escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
res = rma(dat["yi"], dat["vi"], method="REML", control={"threshold": 1e-12, "maxiter": 1000})
print(res.summary())
print(confint(res))
print(predict(res, transf=np.exp))