# Examples of R help page rma.uni (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, anova, predict
from metafor.tr_contrast_pair_vector_matrix_helpers import pairmat  # Python: pairmat is not exported at top level

dat_bcg = load_dataset("dat.bcg")  # Python: bundled metadat dataset, as a pandas DataFrame

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)  # Python: column names as strings

### fit a random-effects model using the log risk ratios and sampling variances as input
### note: method="REML" is the default, so one could leave this out
rec("L13", rma("yi", "vi", data=dat, method="REML"))

### fit a random-effects model using the log risk ratios and standard errors as input
### note: the second argument of rma() is for the *sampling variances*, so we use the
### named argument 'sei' to supply the standard errors to the function
dat["sei"] = np.sqrt(np.asarray(dat["vi"], dtype=float))
rec("L19", rma("yi", sei="sei", data=dat))

### fit a random-effects model supplying the 2x2 table cell frequencies to the function
### and requesting that log risk ratios (measure="RR") should be computed based on the data
rec("L23", rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat))

### fit a mixed-effects model with two moderators (absolute latitude and publication year)
rec("L26", rma("yi", "vi", mods=np.column_stack([dat["ablat"], dat["year"]]), data=dat))  # Python: column_stack for cbind()

### using a model formula to specify the same model
rec("L29", rma("yi", "vi", mods="~ ablat + year", data=dat))  # Python: formulas are strings

### using a model formula as part of the yi argument
rec("L32", rma("yi ~ ablat + year", "vi", data=dat))

### manual dummy coding of the allocation factor
alloc = np.asarray(dat["alloc"], dtype=object)
dat["alloc_random"] = (alloc == "random").astype(float)  # Python: stored as data columns so the formula can use them
dat["alloc_alternate"] = (alloc == "alternate").astype(float)
dat["alloc_systematic"] = (alloc == "systematic").astype(float)

### test the allocation factor (in the presence of the other moderators)
### note: 'alternate' is the reference level of the allocation factor,
###       since this is the dummy/level we leave out of the model
### note: the intercept is the first coefficient, so with btt=[2, 3] we test
###       coefficients 2 and 3, corresponding to the coefficients for the
###       allocation factor
rec("L45", rma("yi", "vi", mods="~ alloc_random + alloc_systematic + year + ablat", data=dat, btt=[2, 3]))  # Python: btt is 1-based as in R

### using a model formula to specify the same model
rec("L48", rma("yi", "vi", mods="~ factor(alloc) + year + ablat", data=dat, btt=[2, 3]))

### factor() is not needed as character variables are automatically converted to factors
res = rma("yi", "vi", mods="~ alloc + year + ablat", data=dat, btt=[2, 3])
rec("L52", res)

### test all pairwise differences between the 'alloc' levels
rec("L55", anova(res, X=pairmat(res, btt="alloc")))  # Python: pairmat takes the model explicitly

### subgrouping versus using a single model with a factor (subgrouping provides
### an estimate of tau^2 within each subgroup, but the number of studies in each
### subgroup is quite small; the model with the allocation factor provides a
### single estimate of tau^2 based on a larger number of studies, but assumes
### that tau^2 is the same within each subgroup)
res_a = rma("yi", "vi", data=dat, subset=(alloc == "alternate"))  # Python: subset is a boolean mask
res_r = rma("yi", "vi", data=dat, subset=(alloc == "random"))
res_s = rma("yi", "vi", data=dat, subset=(alloc == "systematic"))
rec("L65", res_a)
rec("L66", res_r)
rec("L67", res_s)
res = rma("yi", "vi", mods="~ 0 + factor(alloc)", data=dat)
rec("L69", res)

############################################################################

### demonstrating that Q_E + Q_M = Q_Total for fixed-effects models
### note: this does not work for random/mixed-effects models, since Q_E and
### Q_Total are calculated under the assumption that tau^2 = 0, while the
### calculation of Q_M incorporates the estimate of tau^2
res = rma("yi", "vi", data=dat, method="FE")
rec("L78", res)  # this gives Q_Total
res = rma("yi", "vi", mods="~ ablat + year", data=dat, method="FE")
rec("L80", res)  # this gives Q_E and Q_M
rec("L81", res.QE + res.QM)

### decomposition of Q_E into subgroup Q-values
res = rma("yi", "vi", mods="~ factor(alloc)", data=dat)
rec("L85", res)
res_a = rma("yi", "vi", data=dat, subset=(alloc == "alternate"))
res_r = rma("yi", "vi", data=dat, subset=(alloc == "random"))
res_s = rma("yi", "vi", data=dat, subset=(alloc == "systematic"))
rec("L91", res_a.QE)  # Q-value within subgroup "alternate"
rec("L92", res_r.QE)  # Q-value within subgroup "random"
rec("L93", res_s.QE)  # Q-value within subgroup "systematic"
rec("L95", res.QE)
rec("L96", res_a.QE + res_r.QE + res_s.QE)

############################################################################

### an example of a location-scale model
dat = load_dataset("dat.bangertdrowns2004")

### fit a standard random-effects model
res = rma("yi", "vi", data=dat)
rec("L105", res)

### fit the same model as a location-scale model
res = rma("yi", "vi", scale="~ 1", data=dat)
rec("L109", res)

### check that we obtain the same estimate for tau^2
rec("L112", predict(res, newscale=1, transf=np.exp))

### add the total sample size (per 100) as a location and scale predictor
dat["ni100"] = np.asarray(dat["ni"], dtype=float) / 100
res = rma("yi", "vi", mods="~ ni100", scale="~ ni100", data=dat)
rec("L117", res)

### variables in the location and scale parts can differ
res = rma("yi", "vi", mods="~ ni100 + meta", scale="~ ni100 + imag", data=dat)
rec("L121", res)
