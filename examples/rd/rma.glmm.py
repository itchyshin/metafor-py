# Examples of R help page rma.glmm (metafor 5.3-4), translated to Python.
# Everything except the first call is inside \dontrun in R (needs lme4), so only the rma.uni() call is run.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import rma

dat_bcg = load_dataset("dat.bcg")
### random-effects model using rma.uni() (standard RE model analysis)
rec("L11", rma(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, method="ML"))

### random-effects models using rma.glmm() (requires 'lme4' package)
### try some alternative measures
### meta-analysis of proportions
