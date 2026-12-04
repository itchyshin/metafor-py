# Examples of R help page conv.fivenum (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
import numpy as np
from metafor import escalc, rma, predict, conv_fivenum
from metafor._rhelp import R_NA

def na(*v):
    return np.array([R_NA if x is None else float(x) for x in v], dtype=float)

def mkdat(q3=(None, 10, 10, None), mx=(14, None, 14, None)):
    return dict(case=na(1, 2, 3, None), min=na(2, None, 2, None), q1=na(None, 4, 4, None), median=na(6, 6, 6, None),
                q3=na(*q3), max=na(*mx), mean=na(None, None, None, 7.0), sd=na(None, None, None, 4.2),
                n=na(20, 20, 20, 20))

def attrs_of(dat, col):
    # R: data.frame(attributes(dat$mean)); the per-column attributes tval and crit
    ca = getattr(dat, "col_attrs", None) or {}
    return {k: np.round(np.asarray(v, float), 3) for k, v in ca.get(col, {}).items() if k in ("tval", "crit")}   # R: dfround(..., digits=3)

# example data frame
dat = mkdat()
rec("L13", dat)

# note that study 4 provides the mean and SD directly, while studies 1-3 provide five-number
# summary values or a subset thereof (corresponding to cases 1-3 above)

# estimate means/SDs (note: existing values in 'mean' and 'sd' are not touched)
with step("L19"):
    dat = conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat)
    rec("L20", dat)

# check attributes (none of the tests are significant, so means/SDs are estimated for studies 1-3)
with step("L23"):
    rec("L23", attrs_of(dat, "mean"))

# calculate the log transformed coefficient of variation and corresponding sampling variance
with step("L26"):
    dat = escalc(measure="CVLN", mi="mean", sdi="sd", ni="n", data=dat)
    rec("L27", dat)

# fit equal-effects model to the estimates
res = None
with step("L30"):
    res = rma("yi", "vi", data=dat, method="EE")
    rec("L31", res)

# estimated coefficient of variation (with 95% CI)
with step("L34"):
    rec("L34", predict(res, transf=np.exp, digits=2))

############################################################################

# example data frame
dat = mkdat()
rec("L42", dat)

# try out different methods
with step("L45"):
    rec("L45", conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat))
# L46-L50 (set.seed(1234); conv.fivenum(..., method="qe"/"bc"/"mln"/"blue")) ERROR in R itself (the optional R
# packages that these methods need are not installed), so they are skipped.

############################################################################

# example data frame
dat = mkdat(q3=(None, 10, 14, None), mx=(14, None, 20, None))
rec("L58", dat)

# for study 3, the third quartile and maximum value suggest that the data have
# a right skewed distribution (they are much further away from the median than
# the minimum and first quartile)

# estimate means/SDs
with step("L65"):
    dat = conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat)
    rec("L66", dat)

# note that the mean and SD are not estimated for study 3; this is because the
# test for skewness is significant for this study
with step("L70"):
    rec("L70", attrs_of(dat, "mean"))

# estimate means/SDs, but assume that the data for study 3 come from a log-normal distribution
# and back-transform the estimated mean/SD of the log-transformed data back to the raw data
with step("L74"):
    dat = conv_fivenum(min="min", q1="q1", median="median", q3="q3", max="max", n="n", data=dat,
                       dist=["norm", "norm", "lnorm", "norm"], replace="all")
    rec("L76", dat)

# this works now because the test for skewness of the log-transformed data is not significant
with step("L79"):
    rec("L79", attrs_of(dat, "mean"))
