# Examples of R help page emmprep (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

from metafor.tr_rma_model_object_utilities import model_matrix_rma   # not exported at top level (exported model_matrix has another signature)
# R: if (require(emmeans)) emmeans(sav, ...) -- R's emmeans package is not part of the package; EmmGrid.emmeans() is the counterpart.
# R recorded nothing for those lines, so they are run only to check that they do not fail.

### calculate log risk ratios and corresponding sampling variances
bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
# Python: emmprep() fails ("'Escalc' object has no attribute 'items'") when the model was fitted with an Escalc object as `data`,
# so the models below are fitted with a plain dict of columns instead.
dat = {k: np.asarray(dat[k]) for k in dat.keys()}

### fit meta-regression model with absolute latitude as predictor
res = rma("yi", "vi", mods="~ ablat", data=dat)
rec("L13", res)

### create reference grid
sav = emmprep(res, verbose=True)
### estimated marginal mean (back-transformed to the risk ratio scale)
with step("L19"): sav.emmeans("1")
### same as the predicted effect at the mean absolute latitude
rec("L23", predict(res, newmods=np.mean(np.asarray(bcg["ablat"], dtype=float)), transf=np.exp, digits=3))   # Python: mean of ablat taken from the data, R uses model.matrix(res, asdf=TRUE)$ablat

### fit meta-regression model with allocation factor
res = rma("yi", "vi", mods="~ alloc", data=dat)
rec("L27", res)
### create reference grid
sav = emmprep(res)
### estimated marginal mean using proportional cell weighting
with step("L33"): sav.emmeans("1", weights="proportional")
### estimated marginal mean using equal cell weighting (this is actually the default)
with step("L37"): sav.emmeans("1", weights="equal")
al = np.asarray(bcg["alloc"])
cm = [np.mean(al == "random"), np.mean(al == "systematic")]   # colMeans(model.matrix(res))[-1]; reference level is 'alternate'
### same as the predicted effect using cell proportions as observed in the data
### or using equal proportions for the three groups
rec("L42", predict(res, newmods=cm, transf=np.exp, digits=3))
rec("L43", predict(res, newmods=[1 / 3, 1 / 3], transf=np.exp, digits=3))

### fit meta-regression model with absolute latitude and allocation as predictors
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
rec("L47", res)
### create reference grid
sav = emmprep(res)
### estimated marginal mean using equal cell weighting
with step("L53"): sav.emmeans("1")
### same as the predicted effect at the mean absolute latitude and using equal proportions
### for the allocation factor
rec("L58", predict(res, newmods=[np.mean(np.asarray(bcg["ablat"], dtype=float)), 1 / 3, 1 / 3], transf=np.exp, digits=3))
### create reference grid with ablat set equal to 10, 30, and 50 degrees
with step("L61"): sav = emmprep(res, at={"ablat": [10, 30, 50]})
### estimated marginal means at the three ablat values
with step("L64"): sav.emmeans("1", by="ablat")
### same as the predicted effect at the chosen absolute latitude values and using equal
### proportions for the allocation factor
rec("L69", predict(res, newmods=np.column_stack([[10, 30, 50], np.full(3, 1 / 3), np.full(3, 1 / 3)]), transf=np.exp, digits=3))

############################################################################

### copy data into 'dat' and examine data
mc = load_dataset("dat.mcdaniel1994")

### calculate r-to-z transformed correlations and corresponding sampling variances
dat = escalc(measure="ZCOR", ri="ri", ni="ni", data=mc)
dat = {k: np.asarray(dat[k]) for k in dat.keys()}

### mixed-effects model with interview type as factor
res = rma("yi", "vi", mods="~ factor(type)", data=dat, test="knha")
rec("L82", res)
### create reference grid
sav = emmprep(res, verbose=True)
### estimated marginal mean (back-transformed to the correlation scale)
with step("L88"): sav.emmeans("1")
### same as the predicted correlation using equal cell proportions
rec("L92", predict(res, newmods=[1 / 3, 1 / 3], transf=transf_ztor, digits=3))
### estimated marginal means for the three interview types
with step("L95"): sav.emmeans("type")
### same as the predicted correlations
rec("L99", predict(res, newmods=np.array([[0, 0], [1, 0], [0, 1]]), transf=transf_ztor, digits=3))

### illustrate use of the 'df' and 'sigma' arguments
res = rma_mv("yi", "vi", mods="~ factor(type)", random="~ 1 | study", data=dat, test="t", dfs="contain")
rec("L104", res)
### create reference grid
with step("L107"):   # emmprep() is only implemented for rma.uni and rma.glmm objects
    sav = emmprep(res, verbose=True, df=154, sigma=0.1681)
### estimated marginal mean (back-transformed to the correlation scale)
with step("L110"): sav.emmeans("1")
