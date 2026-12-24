# Examples of R help page plot.cumul.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_cumul
from metafor.cumul_plot import cumul  # metafor.cumul (the influence-diagnostics version) returns a ListRma that plot_cumul() cannot use (no .get)

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))
### random-effects model
res = rma("yi", "vi", data=dat)

### cumulative meta-analysis (in the order of publication year)
sav = cumul(res, order=dat["year"])

### plot of the pooled estimates and tau^2 over time
plot_cumul(sav, draw=False)

### illustrate some other plot options
plot_cumul(sav, yaxis="I2", ylim=[0, 100], transf=np.exp, xlim=[0.25, 0.55], lwd=5, cex=1.5, cols=["green", "blue", "red"], draw=False)
