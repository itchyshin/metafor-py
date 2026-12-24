# Examples of R help page addpoly.predict.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
# Graphics only (R recorded no numbers for this topic).
# matplotlib is not installed in the example server's venv, so every plotting call uses draw=False (primitives are recorded in the trace only).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, predict, addpoly
from metafor.forest_plot import forest_default  # top-level forest() does not accept a vector of effects

dat0 = load_dataset("dat.bcg")
slab = np.array(["%s, %d" % (a, int(y)) for a, y in zip(dat0["author"], dat0["year"])])

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0, slab=slab)

### forest plot of the observed risk ratios
fo = None
alloc = np.asarray(dat0["alloc"], dtype=object)
alloc_key = np.unique(alloc.astype(str), return_inverse=True)[1] * 1000.0 + np.arange(len(alloc))   # R: order=alloc (character sort keys); the package needs numeric keys
with step("L13"):
    fo = forest_default(np.asarray(dat["yi"], float), vi=np.asarray(dat["vi"], float), measure="RR", slab=slab,
                        atransf=np.exp, xlim=(-9, 5), ylim=(-5, 16), at=np.log([0.05, 0.25, 1, 4]), cex=0.9,
                        order=alloc_key, ilab=alloc.reshape(-1, 1), ilab_lab=["Allocation"], ilab_xpos=[-4.5],
                        header="Author(s) and Year", draw=False)

### fit mixed-effects model with allocation method as a moderator
res = rma("yi", "vi", mods="~ 0 + alloc", data=dat)

### predicted log risk ratios for the different allocation methods
x = predict(res, newmods=np.eye(3))

### add predicted average risk ratios to the forest plot
with step("L25"):
    addpoly(x, efac=1.2, col="gray", addpred=True,
            mlab=["Alternate Allocation", "Random Allocation", "Systematic Allocation"], trace=fo["trace"], draw=False)
with step("L27"):
    fo["trace"].abline(h=0)
    fo["trace"].text(-9, -1, "Model-Based Estimates:", pos=4, cex=0.9, font=2)

rec("DONE", None)   # R recorded no numbers; this only (re)creates the output file so that errors are visible
