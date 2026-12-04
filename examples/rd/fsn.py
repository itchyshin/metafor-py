# Examples of R help page fsn (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### fit equal-effects model
rec("L12", rma("yi", "vi", data=dat, method="EE"))
yi, vi = dat["yi"], dat["vi"]
### fail-safe N computations
rec("L15", fsn(yi, vi))
rec("L16", fsn(yi, type="Orwin", target=np.log(0.95)))  # target corresponds to a 5% risk reduction
rec("L17", fsn(yi, vi, type="Orwin", target=np.log(0.95)))  # Orwin's method with 1/vi weights
rec("L18", fsn(yi, vi, type="General", target=np.log(0.95), method="EE"))  # like Orwin's method
rec("L19", fsn(yi, vi, type="Rosenberg"))
rec("L20", fsn(yi, vi, type="General", method="EE"))  # like Rosenberg's method
rec("L21", fsn(yi, vi, type="General"))  # based on a random-effects model
rec("L22", fsn(yi, vi, type="General", target=np.log(0.95)))  # based on a random-effects model
### fit a random-effects model and use fsn() on the model object
res = rma("yi", "vi", data=dat)
rec("L26", fsn(res))
rec("L27", fsn(res, target=np.log(0.95)))
