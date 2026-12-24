# Examples of R help page radial (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, radial

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
rec("L10", dat)

### fit equal-effects model
res = rma("yi", "vi", data=dat, method="EE")
### draw radial plot
radial(res, draw=False)
### abline(a=0, b=dat$yi[4], lty="dotted") adds a line to the R base-graphics device: no counterpart here
### the line from (0,0) with a slope equal to the log risk ratio from the 4th study
### points to the corresponding effect size estimate on the arc (i.e., -1.44)
rec("L21", np.asarray(dat["yi"], dtype=float)[3])

### random-effects model
### meta-analysis of the log risk ratios using a random-effects model
res = rma("yi", "vi", data=dat)
### draw radial plot
radial(res, draw=False)
### center the values around the pooled estimate
radial(res, center=True, draw=False)
### show risk ratio values on the y-axis arc
radial(res, transf=np.exp, draw=False)
