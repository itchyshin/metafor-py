# Examples of R help page methods.anova.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, anova
from metafor.tr_list_rma_vcovmat import as_data_frame  # not exported at top level

### copy data into 'dat'
dat = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)

### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ alloc + ablat", data=dat)

### test the allocation factor
sav = anova(res, btt="alloc")
rec("L20", sav)

### turn object into a regular data frame
rec("L23", as_data_frame(sav))   # Python: as.data.frame() is as_data_frame()

### test the contrast between levels random and systematic
sav = anova(res, X=[0, 1, -1, 0])
rec("L27", sav)

### turn object into a regular data frame
rec("L30", as_data_frame(sav))

### fit random-effects model
res0 = rma("yi", "vi", data=dat)

### LRT comparing the two models
sav = anova(res, res0, refit=True)
rec("L37", sav)

### turn object into a regular data frame
rec("L40", as_data_frame(sav))
