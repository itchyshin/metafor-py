# Examples of R help page matreg (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

from metafor.tr_contrast_pair_vector_matrix_helpers import vec2mat   # not exported at top level
from metafor.reshape import Factor
def _dfcols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

# mtcars (R datasets package): loaded from the CSV folder
_cols = ["mpg", "cyl", "disp", "hp", "drat", "wt", "qsec", "vs", "am", "gear", "carb"]
_mtd = data("mtcars")
mtcars = np.column_stack([_mtd[c] for c in _cols])
n = mtcars.shape[0]

############################################################################

### first an example unrelated to meta-analysis, simply demonstrating that
### one can obtain the same results from lm() and matreg()

### fit a regression model with lm() to the 'mtcars' dataset
# L15-L16 lm() and summary(): the package has no lm(), so these R-side reference fits are not translated.

### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)
mu = mtcars.mean(axis=0)

### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mu, n=n)
rec("L24", res)

### specify the outcome and predictors as character vectors
res = matreg(y="mpg", x=["hp", "wt", "am"], R=(S, _cols), cov=True, means=mu, n=n)
rec("L29", res)

### specify the outcome and predictors as indices
res = matreg(y=1, x=[4, 6, 9], R=(S, _cols), cov=True, means=mu, n=n)
rec("L34", res)

### copy the 'mtcars' dataset to 'dat' and standardize all variables
# Python: dat[] <- scale(dat) and the lm() fit are not translated (the package has no lm())

### fit a regression model with lm() to obtain standardized regression coefficients ('betas')

### correlation matrix of the dataset
R = np.corrcoef(mtcars, rowvar=False)

### fit the same regression model using matreg()
res = matreg(y="mpg", x=["hp", "wt", "am"], R=(R, _cols), n=n)
rec("L49", res)

### note: the standard errors of the betas should not be used to construct CIs
### as they assume that the null hypothesis (H0: beta_j = 0) is true

### construct the var-cov matrix of correlations in R
V = rcalc(R, ni=n)["V"]

### fit the same regression model using matreg() but now supply V
res = matreg(y="mpg", x=["hp", "wt", "am"], R=(R, _cols), V=V)
rec("L59", res)


### the standard errors computed in this way can now be used to construct
### CIs for the betas (here, the difference is relatively small)

############################################################################

### copy data into 'dat'

### construct dataset and var-cov matrix of the correlations
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_dfcols(load_dataset("dat.craft2003")))
V = tmp["V"]
dat = {k: tmp["dat"][k] for k in tmp["dat"].keys()}

### turn var1.var2 into a factor with the desired order of levels
dat["var1.var2"] = Factor(dat["var1.var2"], levels=["acog.perf", "asom.perf", "conf.perf", "acog.asom", "acog.conf", "asom.conf"])

### multivariate random-effects model
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
rec("L80", res)

### restructure estimated mean correlations into a 4x4 matrix
R = vec2mat(np.ravel(res.beta))   # coef(res): the exported coef() rejects rma.mv fits ("must be an object of class rma")
rec("L85", np.round(R, 3))

### check that order in vcov(res) corresponds to order in R
rec("L88", np.round(res.vb, 4))
names4 = ["perf", "acog", "asom", "conf"]

### fit regression model with 'perf' as outcome and 'acog', 'asom', and 'conf' as predictors
rec("L91", matreg(1, [2, 3, 4], R=(R, names4), V=res.vb))

### can also specify variable names
rec("L94", matreg("perf", ["acog", "asom", "conf"], R=(R, names4), V=res.vb))
# the r-to-z block is in \dontrun{} in the R example: not translated


############################################################################

### a different example based on van Houwelingen et al. (2002)

### create dataset in long format
dat_long0 = to_long(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=_dfcols(load_dataset("dat.colditz1994")), append=False)
# Python: escalc(data=<to_long result>) collapses the Factor columns 'study' and 'group' to length-1 object arrays,
# so escalc() gets only the numeric columns and the factor columns are re-attached afterwards.
es = escalc(measure="PLO", xi="out1", mi="out2", data={"out1": np.asarray(dat_long0["out1"]), "out2": np.asarray(dat_long0["out2"])})
dat_long = {"study": dat_long0["study"], "group": dat_long0["group"], "out1": np.asarray(es["out1"]), "out2": np.asarray(es["out2"]),
            "yi": np.asarray(es["yi"]), "vi": np.asarray(es["vi"])}
# factor(group, levels=c(2,1), labels=c("con","exp")): the package Factor has no labels argument, so relabel first
dat_long["group"] = Factor(["con" if str(v) == "2" else "exp" for v in dat_long0["group"].values], levels=["con", "exp"])
rec("L119", dat_long)

### fit bivariate model
res = rma_mv("yi", "vi", mods="~ 0 + group", random="~ group | study", struct="UN", data=dat_long, method="ML")
rec("L124", res)

### regression of log(odds)_exp on log(odds)_con
# Python: matreg(x=1) with a scalar index raises "TypeError: 'int' object is not iterable"; x=[1] is used
rec("L127", matreg(y=2, x=[1], R=res.G, cov=True, means=np.ravel(res.beta), n=res.g_levels_comb_k))

### but the SE of the 'con' coefficient is not computed correctly, since we treat res$G above as if
### it was a var-cov matrix computed from raw data based on res$g.levels.comb.k (= 13) data points

### fit bivariate model and get the var-cov matrix of the estimates in res$G
with step("L133"):  # Python: control=dict(nearpd=True) raises NotImplementedInPort (Matrix::nearPD not implemented)
    res = rma_mv("yi", "vi", mods="~ 0 + group", random="~ group | study", struct="UN", data=dat_long, method="ML",
                 cvvc="varcov", control=dict(nearpd=True))
# Python: without nearpd, rma_mv(cvvc="varcov") cannot compute the Hessian here, so res.vvc is not available

### now use res$vvc as the var-cov matrix of the estimates in res$G
with step("L137"): rec("L137", matreg(y=2, x=[1], R=res.G, cov=True, means=np.ravel(res.beta), V=res.vvc))
