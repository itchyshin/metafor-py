# Examples of R help page deltamethod (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

from metafor.tr_contrast_pair_vector_matrix_helpers import vec2mat   # not exported at top level
from metafor.tr_deltamethod_and_se_generics import deltamethod       # not exported at top level
from metafor.reshape import Factor
def _cols(df):  # Python: rcalc/to_long/to_table/to_wide do not accept a DataFrame yet, so pass its columns
    return {c: df[c].to_numpy() for c in df.columns} if hasattr(df, "columns") else df

LV = ["acog.perf", "asom.perf", "conf.perf", "acog.asom", "acog.conf", "asom.conf"]

# copy data into 'dat'; construct dataset and var-cov matrix of the correlations
############################################################################
### copy data into 'dat'
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_cols(load_dataset("dat.craft2003")))
V = tmp["V"]
dat = {k: tmp["dat"][k] for k in tmp["dat"].keys()}
dat["var1.var2"] = Factor(dat["var1.var2"], levels=LV)
### construct dataset and var-cov matrix of the correlations
### turn var1.var2 into a factor with the desired order of levels
### multivariate random-effects model
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
rec("L24", res)
### restructure estimated mean correlations into a 4x4 matrix
R = vec2mat(np.ravel(res.beta))   # coef(res): the exported coef() rejects rma.mv fits ("must be an object of class rma")
rec("L29", np.round(R, 3))
### check that order in vcov(res) corresponds to order in R
rec("L32", np.round(res.vb, 4))
# regression model with 'perf' as outcome and 'acog', 'asom', 'conf' as predictors
### fit regression model with 'perf' as outcome and 'acog', 'asom', and 'conf' as predictors
rec("L35", matreg(1, [2, 3, 4], R=(R, ["perf", "acog", "asom", "conf"]), V=res.vb))
# L38 and L44 (deltamethod(coef(res), res.vb, fun=...)) fail in R itself, so they are not translated

# r-to-z transformed correlations
tmp = rcalc("ri ~ var1 + var2 | study", ni="ni", data=_cols(load_dataset("dat.craft2003")), rtoz=True)
V = tmp["V"]
dat = {k: tmp["dat"][k] for k in tmp["dat"].keys()}
dat["var1.var2"] = Factor(dat["var1.var2"], levels=LV)
### same analysis but using the deltamethod() function
### using a function that takes a vector as input
############################################################################
### construct dataset and var-cov matrix of the r-to-z transformed correlations
### turn var1.var2 into a factor with the desired order of levels
### multivariate random-effects model
res = rma_mv("yi", V, mods="~ 0 + var1.var2", random="~ var1.var2 | study", struct="UN", data=dat)
rec("L63", res)
# L66 and L71 (deltamethod(res, fun=...)) fail in R itself, so they are not translated

### estimate the difference between r(acog,perf) and r(asom,perf)
### using a function that takes a vector as input
############################################################################