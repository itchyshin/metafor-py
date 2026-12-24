# Examples of R help page forest.default (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# matplotlib is not installed in the server environment, so every plot call uses draw=False (layout only, nothing drawn)
from metafor.forest_plot import forest_default   # forest() on a plain vector is not exported at top level
### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
yi, vi = dat["yi"], dat["vi"]
at5 = np.log([0.05, 0.25, 1, 4, 20])
### default forest plot of the observed log risk ratios
with step("L13"): forest_default(yi, vi, slab=slab, draw=False)
### directly specify the CI bounds
out = summary_escalc(dat)
with step("L17"): forest_default(yi, ci_lb=out["ci.lb"], ci_ub=out["ci.ub"], slab=slab, draw=False)
### the with() function can be used to avoid having to retype dat$... over and over
with step("L20"): forest_default(yi, vi, slab=slab, draw=False)
### forest plot of the observed risk ratios (transform the estimates)
with step("L23"): forest_default(yi, vi, slab=slab, transf=np.exp, alim=(0, 2), steps=5, xlim=(-2.5, 4), refline=1, draw=False)
### forest plot of the observed risk ratios (transform the x-axis)
with step("L27"): forest_default(yi, vi, slab=slab, atransf=np.exp, at=at5, xlim=(-10, 8), draw=False)
### make all points the same size
with step("L31"): forest_default(yi, vi, slab=slab, atransf=np.exp, at=at5, xlim=(-10, 8), psize=1, draw=False)
### and remove the vertical lines at the end of the CI bounds
with step("L35"): forest_default(yi, vi, slab=slab, atransf=np.exp, at=at5, xlim=(-10, 8), psize=1, efac=0, draw=False)
### forest plot of the observed risk ratios with studies ordered by the RRs
with step("L39"): forest_default(yi, vi, slab=slab, atransf=np.exp, at=at5, xlim=(-10, 8), order="est", draw=False)
### forest plot of the observed risk ratios with studies ordered by absolute latitude
with step("L43"): forest_default(yi, vi, slab=slab, atransf=np.exp, at=at5, xlim=(-10, 8), order=bcg["ablat"], draw=False)

### see also examples for the forest.rma function