# Examples of R help page influence.rma.mv (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### copy data from Konstantopoulos (2011) into 'dat'
dat = load_dataset("dat.konstantopoulos2011")
### multilevel random-effects model
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat)
rec("L14", res)
# Cook's distance for each estimate
### compute Cook's distance for each estimate
x = cooks_distance(res)
rec("L18", x)
# L19 plot(x, ...) is base-R plotting of a numeric vector: nothing to translate
# Cook's distance for each district
### compute Cook's distance for each district
x = cooks_distance(res, cluster=dat["district"])
rec("L23", x)
### hat values
rec("L28", hatvalues(res))
