# Examples of R help page plot.rma.uni.selmodel (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import rma, selmodel
from metafor.tr_selmodel_confint_plot import plot_selmodel  # not exported at top level

### copy data into 'dat' and examine data
dat = load_dataset("dat.hackshaw1998")
### fit random-effects model using the log odds ratios
res = rma("yi", "vi", data=dat, method="ML")
rec("L13", res)

### fit step selection model
sel1 = selmodel(res, type="stepfun", steps=[0.05, 0.10, 0.50, 1.00])
### plot selection function
plot_selmodel(sel1, scale=True, draw=False)
### fit negative exponential selection model
sel2 = selmodel(res, type="negexp")
### add selection function to the existing plot
plot_selmodel(sel2, add=True, col="blue", draw=False)
### plot selection function with CI
plot_selmodel(sel1, ci="wald", draw=False)
### plot selection function with CI
plot_selmodel(sel2, ci="wald", draw=False)
