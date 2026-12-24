# Examples of R help page simulate.rma (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma
from metafor.tr_rma_model_object_utilities import simulate_rma   # top-level export missing in the running server

### copy BCG vaccine data into 'dat'
dat_bcg = load_dataset("dat.bcg")
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)
rec("L13", dat)
### fit random-effects model
res = rma("yi", "vi", data=dat)
rec("L17", res)

### simulate 5 sets of new estimates based on the fitted model (Python uses R-compatible RNG via seed=)
### simulate 5 sets of new estimates based on the fitted model
newdat = simulate_rma(res, nsim=5, seed=1234)
rec("L21", newdat)
