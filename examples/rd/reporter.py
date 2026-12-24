# Examples of R help page reporter (metafor 5.3-4), translated to Python.
# The only call to reporter() is inside \dontrun in R, so it is not translated; only the model fit is run.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma

### copy BCG vaccine data into 'dat'
dat_bcg = load_dataset("dat.bcg")
slab = [f"{a}, {int(y)}" for a, y in zip(dat_bcg["author"], dat_bcg["year"])]
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg, slab=slab)
### fit random-effects model
res = rma("yi", "vi", data=dat)
# reporter(res)   # \dontrun in R
