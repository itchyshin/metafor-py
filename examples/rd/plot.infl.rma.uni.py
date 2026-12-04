# Examples of R help page plot.infl.rma.uni (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
# draw=False: the server python has no matplotlib, so the package's trace is built but not rendered
from metafor import escalc, rma, plot_infl
from metafor.uni_methods import influence  # metafor.influence (the influence-diagnostics version) lacks the "type" entry that plot_infl() reads

### calculate log risk ratios and corresponding sampling variances
b = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(b["author"], b["year"])]
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=b, slab=slab)
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)

### compute the diagnostics
inf = influence(res)

### plot the values
plot_infl(inf, draw=False)

### show the abbreviated study labels on the x-axis (R: par(mar=c(8,4,4,2)) before, par(op) after)
### show the abbreviated study labels on the x-axis
plot_infl(inf, slab_style=3, las=3, draw=False)

### select which plots to show
plot_infl(inf, plotinf=[1, 2, 3, 4], draw=False)

### plot the DFBETAS values
plot_infl(inf, plotinf=False, plotdfbs=True, draw=False)
