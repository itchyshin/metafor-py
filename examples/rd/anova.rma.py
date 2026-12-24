# Examples of R help page anova.rma (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mv, vcalc, anova, predict
from metafor.tr_other_rma_mv_extractor_diagnostic_methods import anova_mv  # anova() itself rejects rma.mv fits

dat0 = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat0)

### fit random-effects model
res1 = rma("yi", "vi", data=dat, method="ML")
rec("L13", res1)

### fit mixed-effects model with two moderators (absolute latitude and publication year)
res2 = rma("yi", "vi", mods="~ ablat + year", data=dat, method="ML")
rec("L17", res2)

### Wald-type test of the two moderators
rec("L20", anova(res2))

### alternative way of specifying the same test
rec("L23", anova(res2, X=np.array([[0, 1, 0], [0, 0, 1]], float)))

### corresponding likelihood ratio test
rec("L26", anova(res1, res2))

### Wald-type test of a linear combination
rec("L29", anova(res2, X=np.array([1.0, 35, 1970])))

### use predict() to obtain the same linear combination (with its CI)
rec("L32", predict(res2, newmods=np.array([[35.0, 1970]])))

### Wald-type tests of several linear combinations
Xc = np.column_stack([np.ones(7), np.arange(0, 61, 10.0), np.full(7, 1970.0)])
rec("L35", anova(res2, X=Xc))

### adjust for multiple testing with the Bonferroni method
rec("L38", anova(res2, X=Xc, adjust="bonf"))

### mixed-effects model with three moderators
res3 = rma("yi", "vi", mods="~ ablat + year + alloc", data=dat, method="ML")
rec("L42", res3)

### Wald-type test of the 'alloc' factor
rec("L45", anova(res3, btt=[4, 5]))

### instead of specifying the coefficient numbers, grep for "alloc"
rec("L48", anova(res3, btt="alloc"))

### specify a list for the 'btt' argument
rec("L51", anova(res3, btt=[[2], [3], [4, 5]]))

### adjust for multiple testing with the Bonferroni method
rec("L54", anova(res3, btt=[[2], [3], [4, 5]], adjust="bonf"))

############################################################################

### an example of doing LRTs of variance components in more complex models
dk = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk)

### likelihood ratio test of the district-level variance component
res0 = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk, sigma2=[0.0, np.nan])
with step("L64"):
    rec("L64", anova_mv(res, res0))

### likelihood ratio test of the school-level variance component
res0 = rma_mv("yi", "vi", random="~ 1 | district/school", data=dk, sigma2=[np.nan, 0.0])
with step("L68"):
    rec("L68", anova_mv(res, res0))

### likelihood ratio test of both variance components simultaneously
res0 = rma_mv("yi", "vi", data=dk)
with step("L72"):
    rec("L72", anova_mv(res, res0))

############################################################################

### an example illustrating a workflow involving cluster-robust inference
da = load_dataset("dat.assink2016")

### assume that the effect sizes within studies are correlated with rho=0.6
V = vcalc("vi", cluster="study", obs="esid", data=da, rho=0.6)

### fit multilevel model using this approximate V matrix
res = rma_mv("yi", V, random="~ 1 | study/esid", data=da)
rec("L84", res)

### likelihood ratio tests of the two variance components
res0 = rma_mv("yi", V, random="~ 1 | study/esid", data=da, sigma2=[0.0, np.nan])
with step("L88"):
    rec("L88", anova_mv(res, res0))
res0 = rma_mv("yi", V, random="~ 1 | study/esid", data=da, sigma2=[np.nan, 0.0])
with step("L90"):
    rec("L90", anova_mv(res, res0))

### use cluster-robust methods for inferences about the fixed effects
# Python: robust(res, cluster=study, clubSandwich=TRUE) is skipped, it fails in R itself (clubSandwich not installed)

### examine if 'deltype' is a potential moderator
# Python: skipped as well, the clubSandwich step needs a package that is not installed in R

### note: the (denominator) dfs for the omnibus F-test are very low, so the results
### of this test may not be trustworthy; consider using cluster wild bootstrapping
