# Examples of R help page methods.list.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rstudent
from metafor.tr_list_rma_vcovmat import subset_list_rma  # not exported at top level

### copy data into 'dat' and examine data
dat = load_dataset("dat.viechtbauer2021")
### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="xTi", n1i="nTi", ci="xCi", n2i="nCi", add=1/2, to="all", data=dat)
### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ dose", data=dat)

### get studentized residuals
sav = rstudent(res)
rec("L20", sav)
### studies with studentized residuals larger than +-1.96

sel = np.abs(np.asarray(sav["z"], dtype=float)) > 1.96
rec("L23", subset_list_rma(sav, sel))
### 'z' is searched for within the object itself in R; the package has no such evaluation, same call again
### variables specified are automatically searched for within the object itself
rec("L26", subset_list_rma(sav, sel))
### note: this behavior is specific to 'rma.list' objects; this doesn't work for regular data frames
