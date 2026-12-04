# Examples of R help page addpoly.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
# Graphics only (R recorded no numbers for this topic).
# matplotlib is not installed in the example server's venv, so every plotting call uses draw=False (primitives are recorded in the trace only).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mh, addpoly
from metafor.forest_plot import forest_rma  # top-level forest() returns no trace; addpoly needs the trace of forest_rma

dat0 = load_dataset("dat.bcg")
slab = np.array(["%s, %d" % (a, int(y)) for a, y in zip(dat0["author"], dat0["year"])])

### meta-analysis of the log risk ratios using the Mantel-Haenszel method
res = rma_mh(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0, slab=slab)

### forest plot of the observed risk ratios with the pooled estimate
fo = None
with step("L13"):
    fo = forest_rma(res, atransf=np.exp, xlim=(-8, 6), ylim=(-3, 16), draw=False)

### meta-analysis of the log risk ratios using a random-effects model
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### add the pooled estimate from the random-effects model to the forest plot
with step("L19"):
    addpoly(res, trace=fo["trace"], draw=False)

### forest plot with subgrouping of studies and summaries per subgroup
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0, slab=slab)
res = rma("yi", "vi", data=dat, slab=slab)
alloc = np.asarray(dat0["alloc"], dtype=object)
ilab = np.column_stack([np.asarray(dat0[k], float) for k in ("tpos", "tneg", "cpos", "cneg")])
tmp = None
alloc_key = np.unique(alloc.astype(str), return_inverse=True)[1] * 1000.0 + np.arange(len(alloc))   # R: order=alloc (character sort keys); the package needs numeric keys
with step("L25"):
    tmp = forest_rma(res, xlim=(-16, 4.6), at=np.log([0.05, 0.25, 1, 4]), atransf=np.exp, ilab=ilab,
                     ilab_lab=["TB+", "TB-", "TB+", "TB-"], ilab_xpos=[-9.5, -8, -6, -4.5], cex=0.75,
                     ylim=(-2, 27), order=alloc_key, rows=[3, 4] + list(range(9, 16)) + list(range(20, 24)),
                     mlab="RE Model for All Studies", header="Author(s) and Year", draw=False)
with step("L31"):
    tmp["trace"].text([-8.75, -5.25], tmp["ylim"][1] - 0.2, ["Vaccinated", "Control"], font=2)
    tmp["trace"].text(-16, [24, 16, 5], ["Systematic Allocation", "Random Allocation", "Alternate Allocation"],
                      font=4, pos=4)
for key, sub, row in (("L36", "systematic", 18.5), ("L38", "random", 7.5), ("L40", "alternate", 1.5)):
    with step(key):
        res = rma("yi", "vi", data=dat, subset=(alloc == sub))
        addpoly(res, row=row, mlab="RE Model for Subgroup", trace=tmp["trace"], draw=False)

rec("DONE", None)   # R recorded no numbers; this only (re)creates the output file so that errors are visible
