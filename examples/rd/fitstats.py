# Examples of R help page fitstats (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
res1 = rma("yi", "vi", data=dat, method="ML")
### random-effects model
### mixed-effects model with absolute latitude and publication year as moderators
res2 = rma("yi", "vi", mods="~ ablat + year", data=dat, method="ML")
### compare fit statistics
rec("L19", fitstats(res1, res2, names=["res1", "res2"]))
### log-likelihoods
rec("L22", logLik(res1)); rec("L23", logLik(res2))
### deviances
rec("L26", deviance(res1)); rec("L27", deviance(res2))
### AIC, AICc, and BIC values
rec("L30", AIC(res1, res2, names=["res1", "res2"]))
rec("L31", AIC(res1, res2, correct=True, names=["res1", "res2"]))
rec("L32", BIC(res1, res2, names=["res1", "res2"]))
