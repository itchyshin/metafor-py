# Examples of R help page pairmat (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, anova, predict
from metafor.tr_contrast_pair_vector_matrix_helpers import pairmat  # not exported at top level

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=load_dataset("dat.bcg"))

### mixed-effects meta-regression model with the allocation method as a moderator;
### by removing the intercept term, we obtain the estimated average effect for each
### factor level from the model
res = rma("yi", "vi", mods="~ 0 + alloc", data=dat)
rec("L15", res)

### construct the contrast matrix for the 'alloc' factor
rec("L18", pairmat(res, btt=[1, 2, 3]))
rec("L19", pairmat(res, btt="alloc"))

### test all pairwise contrasts
# Python: pairmat() needs the model as first argument here (R without a model uses the last one)
rec("L22", anova(res, X=pairmat(res, btt=[1, 2, 3])))
rec("L23", anova(res, X=pairmat(res, btt="alloc")))

### obtain the corresponding confidence intervals
rec("L26", predict(res, newmods=pairmat(res, btt="alloc")))

### test all pairwise contrasts adjusting for multiple testing
rec("L29", anova(res, X=pairmat(res, btt="alloc"), adjust="bonf"))

### fit the same model, but including the intercept term; then 'alternate' is the
### reference level and the coefficients for 'random' and 'systematic' already
### represent pairwise contrasts with this reference level
res = rma("yi", "vi", mods="~ alloc", data=dat)
rec("L35", res)

### in this case, we want to include these coefficients directly in the contrast
### matrix (btt2=2:3) but also include the pairwise contrast between them (btt=2:3)
rec("L39", pairmat(res, btt=[2, 3], btt2=[2, 3]))
rec("L40", pairmat(res, btt="alloc", btt2="alloc"))

### test all pairwise contrasts
rec("L43", anova(res, X=pairmat(res, btt=[2, 3], btt2=[2, 3])))
rec("L44", anova(res, X=pairmat(res, btt="alloc", btt2="alloc")))

### obtain the corresponding confidence intervals
rec("L47", predict(res, newmods=pairmat(res, btt="alloc", btt2="alloc")))

### meta-regression model with 'ablat' and 'alloc' as moderators
res = rma("yi", "vi", mods="~ ablat + alloc", data=dat)
rec("L51", res)

### test all pairwise contrasts between the 'alloc' levels (while controlling for 'ablat')
rec("L54", anova(res, X=pairmat(res, btt="alloc", btt2="alloc")))
rec("L55", anova(res, X=pairmat(res, btt="alloc", btt2="alloc")))

### obtain the corresponding confidence intervals
rec("L58", predict(res, newmods=pairmat(res, btt="alloc", btt2="alloc")))

### an example of a meta-regression model with more factors levels
dat = load_dataset("dat.bangertdrowns2004")
res = rma("yi", "vi", mods="~ 0 + factor(grade)", data=dat)
rec("L63", res)

### test all pairwise contrasts between the 'grade' levels
rec("L66", anova(res, X=pairmat(res, btt="grade")))

### obtain the corresponding confidence intervals
rec("L69", predict(res, newmods=pairmat(res, btt="grade")))

### test all pairwise contrasts adjusting for multiple testing
rec("L72", anova(res, X=pairmat(res, btt="grade"), adjust="bonf"))
