# Examples of R help page profile.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mv, profile, to_long
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

b = load_dataset("dat.bcg")

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=b)

### fit random-effects model using rma.uni()
res = rma("yi", "vi", data=dat)

### profile over tau^2
profile(res, progbar=False)

### adjust xlim
profile(res, progbar=False, xlim=[0, 1])

### specify tau^2 values at which to profile the likelihood
profile(res, progbar=False, steps=list(np.linspace(0, 0.2, 20)) + list(np.arange(0.3, 1.0001, 0.1)))

### change data into long format
dl = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_cols(b), append=False).to_dict()
dl["study"] = np.asarray(dl["study"].as_character())   # Factor columns do not survive np.asarray, use plain arrays

### set levels/labels for group ("con" = control/non-vaccinated, "exp" = experimental/vaccinated)
dl["group"] = np.where(np.asarray(dl["group"].as_character()) == "2", "con", "exp")   # R: factor(group, levels=c(2,1), labels=c("con","exp"))

### calculate log odds and corresponding sampling variances
dat_long = escalc(measure="PLO", xi="out1", mi="out2", data=dl)
rec("L33", dat_long)

### fit bivariate random-effects model using rma.mv()
res = rma_mv("yi", "vi", mods="~ group", random="~ group | study", struct="UN", data=dat_long)
rec("L37", res)

### profile over tau^2_1, tau^2_2, and rho
### note: for rho, adjust region over which profiling is done ('zoom in' on area around estimate)
# Python: the profile() calls for tau^2_1, tau^2_2 and rho are \dontrun in R and are not translated

### an example where the peak of the likelihood profile is at 0
dat = escalc(measure="RD", n1i="n1i", n2i="n2i", ai="ai", ci="ci", data=load_dataset("dat.hine1989"))
res = rma("yi", "vi", data=dat)
profile(res, progbar=False)
