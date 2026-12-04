# Examples of R help page leave1out (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
### random-effects model
res = rma("yi", "vi", data=dat)
### leave-one-out analysis
rec("L16", leave1out(res))
rec("L17", leave1out(res, transf=np.exp))
### leave-one-out analysis with a cluster variable
with step("L20"):
    rec("L20", leave1out(res, cluster=bcg["alloc"]))
### meta-analysis of the (log) risk ratios using the Mantel-Haenszel method
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
### leave-one-out analysis
rec("L26", leave1out(res))
rec("L27", leave1out(res, transf=np.exp))
### meta-analysis of the (log) odds ratios using Peto's method
res = rma_peto(ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
### leave-one-out analysis
rec("L33", leave1out(res))
rec("L34", leave1out(res, transf=np.exp))
