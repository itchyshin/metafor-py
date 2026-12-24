# Examples of R help page predict.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, predict, transf_exp_int

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### fit random-effects model
res = rma("yi", "vi", data=dat)

### estimated average log risk ratio with 95% CI/PI
rec("L15", predict(res, digits=2))

### estimated average risk ratio with 95% CI/PI
rec("L18", predict(res, transf=np.exp, digits=2))

### note: strictly speaking, the value obtained is the estimated median risk ratio
### because exponentiation is a non-linear transformation; but we can estimate the
### average risk ratio by using the integral transformation
rec("L23", predict(res, transf=transf_exp_int, targs=res.tau2, digits=2))

### predict() can automatically extract the tau^2 value needed for the integral
### transformation from the model object, so we don't need to specify it
rec("L27", predict(res, transf=transf_exp_int, digits=2))

### note: the prediction interval is not printed here, because the regular back-
### transformation gives the correct bounds for the PI (the integral transformation
### is only needed to obtain the estimated average risk ratio and its CI)

### estimate the probability that the true log risk ratio is below 0 in a new study
rec("L34", predict(res, digits=2, prob="<0"))

### fit mixed-effects model with absolute latitude as a moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
### predicted average risk ratios for given absolute latitude values
rec("L40", predict(res, transf=np.exp, addx=True))

### predicted average risk ratios for 10-60 degrees absolute latitude
rec("L43", predict(res, newmods=[10, 20, 30, 40, 50, 60], transf=np.exp, addx=True))

### can also include the intercept term in the 'newmods' matrix
nm = np.column_stack([np.ones(6), [10, 20, 30, 40, 50, 60]])
rec("L46", predict(res, newmods=nm, transf=np.exp, addx=True))

### apply a Bonferroni correction for obtaining the interval bounds
rec("L49", predict(res, newmods=nm, transf=np.exp, addx=True, adjust=True))

### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
### predicted average risk ratios for 10 and 60 degrees latitude in 1950 and 1980
rec("L55", predict(res, newmods=np.column_stack([[10, 60, 10, 60], [1950, 1950, 1980, 1980]]), transf=np.exp, addx=True))

### predicted average risk ratios for 10 and 60 degrees latitude in 1970 (row names as labels)
rec("L58", predict(res, newmods=np.array([[10, 1970], [60, 1970]]), transf=np.exp))   # R row names at10/at60 not passed

### fit mixed-effects model with two moderators (one of which is a factor)
res = rma("yi", "vi", mods="~ ablat + factor(alloc)", data=dat)
### examine how the factor was actually coded for the studies in the dataset
rec("L64", predict(res, addx=True))

### predicted average risk ratios at 30 degrees for the three factor levels
### note: the contrast (dummy) variables need to specified explicitly here
rec("L68", predict(res, newmods=[30, 0, 0], addx=True))   # for alternate  allocation
rec("L69", predict(res, newmods=[30, 1, 0], addx=True))   # for random     allocation
rec("L70", predict(res, newmods=[30, 0, 1], addx=True))   # for systematic allocation

### can also use a named vector with arbitrary order and abbreviated variable names
with step("L73"):
    rec("L73", predict(res, newmods={"sys": 0, "ran": 0, "abl": 30}))   # Python: names are given in full, the package does not partially match them
with step("L74"):
    rec("L74", predict(res, newmods={"sys": 0, "ran": 1, "abl": 30}))
with step("L75"):
    rec("L75", predict(res, newmods={"sys": 1, "ran": 0, "abl": 30}))
