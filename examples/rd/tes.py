# Examples of R help page tes (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, tes

### calculate log risk ratios and corresponding sampling variances
dat_dorn = load_dataset("dat.dorn2007")
dat = escalc(measure="RR", ai="x.a", n1i="n.a", ci="x.p", n2i="n.p", data=dat_dorn)

### conduct test of excess significance (using test="chi2" to speed things up)
rec("L12", tes(dat["yi"], vi=dat["vi"], test="chi2", progbar=False))

### same as fitting an EE model and then passing the object to the function
res = rma("yi", "vi", data=dat, method="EE")
rec("L16", tes(res, test="chi2", progbar=False))

thetas = np.linspace(0, 1, 101)
pvals = [tes(dat["yi"], vi=dat["vi"], test="chi2", theta=th, progbar=False).pval for th in thetas]
# plot()/abline() are base-R graphics calls; not translated
sav = tes(dat["yi"], vi=dat["vi"], test="chi2", progbar=False)

alphas = np.linspace(0.01, 0.99, 101)
pvals = [tes(dat["yi"], vi=dat["vi"], test="chi2", alpha=a, progbar=False).pval for a in alphas]

### illustrate limit estimate (value of theta where p-value of test is equal to tes.alpha)
### examine significance of test as a function of alpha (to examine 'significance chasing')
