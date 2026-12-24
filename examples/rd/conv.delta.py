# Examples of R help page conv.delta (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import (escalc, rma, conv_delta, conv_wald, conv_2x2, transf_logit, transf_dtolnor_norm, transf_dtorpb,
                     transf_lnortod_norm, transf_rtod, transf_lnortortet_pearson)
from metafor._rhelp import R_NA

def na(*v):
    return np.array([R_NA if x is None else float(x) for x in v], dtype=float)

def drop(d, *names):
    # R: dat$name <- NULL
    for nm in names:
        try:
            del d[nm]
        except Exception:
            d._cols.pop(nm, None)
    return d

############################################################################

### the following examples illustrate that the use of the delta method (with numeric derivatives)
### yields essentially identical results as the analytic calculations that are done by escalc()

### compute logit transformed proportions and corresponding sampling variances for two studies
rec("L15", escalc(measure="PLO", xi=[5, 12], ni=[40, 80]))

### compute raw proportions and corresponding sampling variances for the two studies
dat = escalc(measure="PR", xi=[5, 12], ni=[40, 80])
rec("L19", dat)

### apply the logit transformation (note: this yields the same values as above with measure="PLO")
with step("L22"):
    rec("L22", conv_delta(dat["yi"], dat["vi"], transf=transf_logit))

### using the 'data' argument
with step("L25"):
    rec("L25", conv_delta("yi", "vi", data=dat, transf=transf_logit, var_names=("yi.t", "vi.t")))

### or replace the existing 'yi' and 'vi' values
with step("L28"):
    rec("L28", conv_delta("yi", "vi", data=dat, transf=transf_logit, replace="all"))

######################################

### use escalc() with measure D2ORN which transforms standardized mean differences (computed
### from means and standard deviations) into the corresponding log odds ratios
dn = load_dataset("dat.normand1999")
with step("L34"):
    rec("L34", escalc(measure="D2ORN", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn))

### use escalc() to compute standardized mean differences (without the usual bias correction) and
### then apply the same transformation to the standardized mean differences
dat = escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn, correct=False)
with step("L41"):
    rec("L41", conv_delta("yi", "vi", data=dat, transf=transf_dtolnor_norm, replace="all"))

######################################

### an example where the transformation function takes additional arguments

### use escalc() with measure RPB which transforms standardized mean differences (computed
### from means and standard deviations) into the corresponding point-biserial correlations
with step("L49"):
    rec("L49", escalc(measure="RPB", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn))

### use escalc() to compute standardized mean differences (without the usual bias correction) and
### then apply the same transformation to the standardized mean differences
dat = escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dn, correct=False)
with step("L56"):
    rec("L56", conv_delta("yi", "vi", data=dat, transf=transf_dtorpb, n1i="n1i", n2i="n2i", replace="all"))

############################################################################

### a more elaborate example showing how this function could be used in the data
### preparation steps for a meta-analysis of standardized mean differences (SMDs)

# Python: a dict of columns stands in for data.frame(); na() builds the NA entries
dat = dict(study=np.arange(1.0, 7),
           m1i=na(2.03, None, None, None, None, None), sd1i=na(0.95, None, None, None, None, None),
           n1i=na(32, 95, 145, None, None, None),
           m2i=na(1.25, None, None, None, None, None), sd2i=na(1.04, None, None, None, None, None),
           n2i=na(30, 99, 155, None, None, None),
           tval=na(None, 2.12, None, None, None, None), dval=na(None, None, 0.37, None, None, None),
           ai=na(None, None, None, 26, None, None), bi=na(None, None, None, 58, None, None),
           ci=na(None, None, None, 11, None, None), di=na(None, None, None, 74, None, None),
           **{"or": na(None, None, None, None, 2.56, None)}, lower=na(None, None, None, None, 1.23, None),
           upper=na(None, None, None, None, 5.30, None),
           corr=na(None, None, None, None, None, 0.32), ntot=na(None, None, None, None, None, 86))
rec("L71", dat)

### study types:
### 1) reports means and SDs so that the SMD can be directly calculated
### 2) reports the t-statistic from an independent samples t-test (and group sizes)
### 3) reports the standardized mean difference directly (and group sizes)
### 4) dichotomized the continuous dependent variable and reports the resulting 2x2 table
### 5) dichotomized the continuous dependent variable and reports an odds ratio with 95% CI
### 6) treated the group variable continuously and reports a Pearson product-moment correlation

### use escalc() to directly compute the SMD and its variance for studies 1, 2, and 3
with step("L82"):
    dat = escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                 ti="tval", di="dval", data=dat)
    rec("L84", dat)

### use escalc() with measure OR2DN to compute the SMD value for study 4
with step("L87"):
    dat = escalc(measure="OR2DN", ai="ai", bi="bi", ci="ci", di="di", data=dat, replace=False)
    rec("L88", dat)

### use conv.wald() to convert the OR and CI into the log odds ratio and its variance for study 5
with step("L91"):
    dat = conv_wald(out="or", ci_lb="lower", ci_ub="upper", data=dat, transf=np.log, var_names=("lnor", "vlnor"))
    rec("L93", dat)

### use conv.delta() to transform the log odds ratio into the SMD value for study 5
with step("L96"):
    dat = conv_delta("lnor", "vlnor", data=dat, transf=transf_lnortod_norm, var_names=("yi", "vi"))
    rec("L98", dat)

### remove the lnor and vlnor variables (no longer needed)
with step("L101"):
    drop(dat, "lnor", "vlnor")

### use escalc() with measure COR to compute the sampling variance of ri for study 6
with step("L105"):
    dat = escalc(measure="COR", ri="corr", ni="ntot", data=dat, var_names=("ri", "vri"))
    rec("L106", dat, yi=dat["yi"], vi=dat["vi"])   # Escalc.yi/.vi follow the var_names (ri, vri); take the columns

### use conv.delta() to transform the correlation into the SMD value for study 6
with step("L109"):
    dat = conv_delta("ri", "vri", data=dat, transf=transf_rtod, var_names=("yi", "vi"))
    rec("L110", dat)

### remove the ri and vri variables (no longer needed)
with step("L113"):
    drop(dat, "ri", "vri")

### now variable 'yi' is complete with the SMD values for all studies
rec("L117", dat)

### fit an equal-effects model to the SMD values
with step("L120"):
    rec("L120", rma("yi", "vi", data=dat, method="EE"))

############################################################################

### a more elaborate example showing how this function could be used in the data
### preparation steps for a meta-analysis of correlation coefficients

dat = dict(study=np.arange(1.0, 7),
           ri=na(0.42, None, None, None, None, None), tval=na(None, 2.85, None, None, None, None),
           phi=na(None, None, None, 0.27, None, None), ni=na(93, 182, None, 112, None, None),
           ai=na(None, None, None, None, 61, None), bi=na(None, None, None, None, 36, None),
           ci=na(None, None, None, None, 39, None), di=na(None, None, None, None, 57, None),
           **{"or": na(None, None, None, None, None, 1.86)}, lower=na(None, None, None, None, None, 1.12),
           upper=na(None, None, None, None, None, 3.10),
           m1i=na(None, None, 54.1, None, None, None), sd1i=na(None, None, 5.79, None, None, None),
           n1i=na(None, None, 66, 75, None, None),
           m2i=na(None, None, 51.7, None, None, None), sd2i=na(None, None, 6.23, None, None, None),
           n2i=na(None, None, 65, 88, None, None))
rec("L137", dat)

### study types:
### 1) reports the correlation coefficient directly
### 2) reports the t-statistic from a t-test of H0: rho = 0
### 3) dichotomized one variable and reports means and SDs for the two corresponding groups
### 4) reports the phi coefficient, marginal counts, and total sample size
### 5) dichotomized both variables and reports the resulting 2x2 table
### 6) dichotomized both variables and reports an odds ratio with 95% CI

### use escalc() to directly compute the correlation and its variance for studies 1 and 2
with step("L148"):
    dat = escalc(measure="COR", ri="ri", ni="ni", ti="tval", data=dat)
    rec("L149", dat)

### use escalc() with measure RBIS to compute the biserial correlation for study 3
with step("L152"):
    dat = escalc(measure="RBIS", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=dat,
                 replace=False)
    rec("L154", dat, ni=dat["ni"])   # Escalc.ni is the attribute of the yi variable; take the column

### use conv.2x2() to reconstruct the 2x2 table for study 4
with step("L157"):
    dat = conv_2x2(ri="phi", ni="ni", n1i="n1i", n2i="n2i", data=dat)
    rec("L158", dat)

### use escalc() with measure RTET to compute the tetrachoric correlation for studies 4 and 5
with step("L161"):
    dat = escalc(measure="RTET", ai="ai", bi="bi", ci="ci", di="di", data=dat, replace=False)
    rec("L162", dat, ni=dat["ni"])

### use conv.wald() to convert the OR and CI into the log odds ratio and its variance for study 6
with step("L165"):
    dat = conv_wald(out="or", ci_lb="lower", ci_ub="upper", data=dat, transf=np.log, var_names=("lnor", "vlnor"))
    rec("L167", dat)

### use conv.delta() to estimate the tetrachoric correlation from the log odds ratio for study 6
with step("L170"):
    dat = conv_delta("lnor", "vlnor", data=dat, transf=transf_lnortortet_pearson, var_names=("yi", "vi"))
    rec("L172", dat)

### remove the lnor and vlnor variables (no longer needed)
with step("L175"):
    drop(dat, "lnor", "vlnor")

### now variable 'yi' is complete with the correlations for all studies
rec("L179", dat)

### fit an equal-effects model to the correlations
with step("L182"):
    rec("L182", rma("yi", "vi", data=dat, method="EE"))
