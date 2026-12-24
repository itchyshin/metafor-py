# Examples of R help page addpoly.default (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
# Graphics only (R recorded no numbers for this topic).
# matplotlib is not installed in the example server's venv, so every plotting call uses draw=False (primitives are recorded in the trace only).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, predict, addpoly
from metafor.forest_plot import forest_rma  # top-level forest() returns no trace; addpoly needs the trace of forest_rma

dat0 = load_dataset("dat.bcg")
slab = np.array(["%s, %d" % (a, int(y)) for a, y in zip(dat0["author"], dat0["year"])])

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### fit mixed-effects model with absolute latitude as a moderator
res = rma("yi", "vi", mods="~ ablat", slab=slab, data=dat)

### forest plot of the observed risk ratios
fo = None
with step("L15"):
    fo = forest_rma(res, addfit=False, atransf=np.exp, xlim=(-9, 5), ylim=(-5, 16), cex=0.9,
                    order=np.asarray(dat0["ablat"], float), ilab=np.asarray(dat0["ablat"], float).reshape(-1, 1),
                    ilab_lab=["Lattitude"], ilab_xpos=[-4.5], header="Author(s) and Year", draw=False)

### predicted average log risk ratios for 10, 30, and 50 degrees absolute latitude
x = predict(res, newmods=np.array([[10.0], [30.0], [50.0]]))

### add predicted average risk ratios to the forest plot
with step("L23"):
    addpoly(np.ravel(x["pred"]), sei=np.ravel(x["se"]), rows=-2,
            mlab=["- at 10 Degrees", "- at 30 Degrees", "- at 50 Degrees"], trace=fo["trace"], draw=False)
with step("L24"):
    fo["trace"].abline(h=0)
    fo["trace"].text(-9, -1, "Model-Based Estimates:", pos=4, cex=0.9, font=2)

rec("DONE", None)   # R recorded no numbers; this only (re)creates the output file so that errors are visible
