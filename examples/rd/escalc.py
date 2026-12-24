# Examples of R help page escalc (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

############################################################################
### data from the meta-analysis by Coliditz et al. (1994) on the efficacy of
### BCG vaccine in the prevention of tuberculosis dat.bcg
bcg = load_dataset("dat.bcg")
### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
rec("L16", dat)
# yi and vi known for some studies but 2x2 counts unknown; with replace=False they are not replaced
cols = {k: np.array(bcg[k]) for k in bcg}
cols["yi"] = np.array(dat["yi"], dtype=float); cols["vi"] = np.array(dat["vi"], dtype=float)
cols["yi"][:12] = np.nan; cols["vi"][:12] = np.nan      # dat[1:12,10:11] <- NA
for k in ("tpos", "tneg", "cpos", "cneg"):
    cols[k] = cols[k].astype(float); cols[k][12] = np.nan   # dat[13,4:7] <- NA
### suppose that for a particular study, yi and vi are known (i.e., have
### already been calculated) but the 2x2 table counts are not known; with
# replace=False, the yi and vi values for that study are not replaced
rec("L23", cols)
dat2 = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=cols, replace=False)
rec("L25", dat2)
### illustrate difference between 'subset' and 'include' arguments
with step("L28"): rec("L28", escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, subset=[1, 2, 3, 4, 5, 6]))
with step("L29"): rec("L29", escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, include=[1, 2, 3, 4, 5, 6]))
### illustrate the 'var.names' argument
with step("L32"): rec("L32", escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, var_names=("lnrr", "var")))
slab = [str(a) + ", " + str(int(y)) for a, y in zip(bcg["author"], bcg["year"])]
### illustrate the 'slab' argument
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
rec("L37", dat)
### note: the output looks the same but the study labels are stored as an attribute with the
### effect size estimates (together with the total sample size of the studies and the chosen
### effect size measure)
rec("L42", dat["yi"])
from metafor.forest_plot import forest_default   # forest() on a plain vector is not exported at top level
### this information can then be used by other functions; for example in a forest plot
with step("L45"): forest_default(dat["yi"], dat["vi"], draw=False)   # matplotlib is not installed in the server: layout only
d = {"id": np.array([100, 308, 1596, 2479, 9021, 9028, 161, 172, 537, 7049], dtype=float),
     "yi": np.array([-0.33, 0.32, 0.39, 0.31, 0.17, 0.64, -0.33, 0.15, -0.02, 0.00]),
     "vi": np.array([0.084, 0.035, 0.017, 0.034, 0.072, 0.117, 0.102, 0.093, 0.012, 0.067]),
     "random": np.array([0, 0, 0, 0, 0, 0, 1, 1, 1, 1], dtype=float),
     "intensity": np.array([7, 3, 7, 5, 7, 7, 4, 4, 5, 6], dtype=float)}
############################################################################
### convert a regular data frame to an 'escalc' object
### dataset from Lipsey & Wilson (2001), Table 7.1, page 130
rec("L56", d)
with step("L58"):
    rec("L58", escalc(measure="SMD", yi="yi", vi="vi", data=d, slab=["Study ID: %d" % i for i in d["id"]], digits=3))

############################################################################