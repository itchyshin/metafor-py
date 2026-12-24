# Examples of R help page transf (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, predict, transf_exp_int

### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
### fit random-effects model
res = rma("yi", "vi", data=dat)

### average risk ratio with 95% CI (but technically, this provides an
### estimate of the median risk ratio, not the mean risk ratio!)
rec("L30", predict(res, transf=np.exp))

### average risk ratio with 95% CI using the integral transformation
rec("L33", predict(res, transf=transf_exp_int, targs={"tau2": res.tau2, "lower": -4, "upper": 4}))
### this also works
rec("L36", predict(res, transf=transf_exp_int, targs={"tau2": res.tau2}))
### this as well
rec("L39", predict(res, transf=transf_exp_int))
