# Examples of R help page conv.wald (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, conv_wald, summary_escalc
from metafor._rhelp import R_NA

def col(s, *names):
    for n in names:
        try:
            return np.asarray(s[n], float)
        except Exception:
            pass
    raise KeyError(names)

### a very simple example
dat = {"or": np.array([1.37, 1.89]), "or.lb": np.array([1.03, 1.60]), "or.ub": np.array([1.82, 2.23])}
rec("L11", dat)

### convert the odds ratios and CIs into log odds ratios with corresponding sampling variances
with step("L14"):
    dat = conv_wald(out="or", ci_lb="or.lb", ci_ub="or.ub", data=dat, transf=np.log)
    rec("L15", dat)

############################################################################

### a more elaborate example based on the BCG vaccine dataset
d0 = load_dataset("dat.bcg")
dat = {k: d0[k] for k in ("author", "year", "tpos", "tneg", "cpos", "cneg")}   # dat.bcg[, c(2:7)]
rec("L21", dat)

### with complete data, we can use escalc() in the usual way
dat1 = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat)
rec("L25", dat1)

### random-effects model fitted to these data
res1 = rma("yi", "vi", data=dat1)
rec("L29", res1)

### now suppose that the 2x2 table data are not reported in all studies, but that the
### following dataset could be assembled based on information reported in the studies
dat2 = None
with step("L33"):
    s1 = summary_escalc(dat1)
    s2 = summary_escalc(dat1, transf=np.exp)
    r2 = lambda v: np.round(np.asarray(v, float), 2)
    dat2 = {"author": np.asarray(dat["author"], dtype=object), "year": np.asarray(dat["year"], float)}
    for k in ("tpos", "tneg", "cpos", "cneg"):
        dat2[k] = np.array(dat[k], float)
    dat2["or"] = r2(col(s2, "yi"))
    dat2["pval"] = r2(col(s1, "pval"))
    dat2["ci.lb"] = r2(col(s2, "ci.lb", "ci_lb"))
    dat2["ci.ub"] = r2(col(s2, "ci.ub", "ci_ub"))
    dat2["ntot"] = dat2["tpos"] + dat2["tneg"] + dat2["cpos"] + dat2["cneg"]
    four = ("tpos", "tneg", "cpos", "cneg")
    for i in (0, 11):      # dat2[c(1,12), c(3:6, 9:10)] <- NA
        for k in four + ("ci.lb", "ci.ub"):
            dat2[k][i] = R_NA
    for i in (3, 8):       # dat2[c(4,9), c(3:6, 8)] <- NA
        for k in four + ("pval",):
            dat2[k][i] = R_NA
    for i in (1, 2, 4, 5, 6, 7, 9, 10, 12):   # dat2[c(2:3,5:8,10:11,13), c(7:10)] <- NA
        for k in ("or", "pval", "ci.lb", "ci.ub"):
            dat2[k][i] = R_NA
    dat2["ntot"][~np.isnan(dat2["tpos"])] = R_NA   # dat2$ntot[!is.na(dat2$tpos)] <- NA
    rec("L43", dat2)

### in studies 1 and 12, authors reported only the odds ratio and the corresponding p-value
### in studies 4 and 9, authors reported only the odds ratio and the corresponding 95% CI

### use the escalc() function first to compute log odds ratios and corresponding sampling
### variances for the studies for which we have 2x2 table data
with step("L50"):
    dat2 = escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat2)
    rec("L51", dat2)

### fill in the missing log odds ratios and sampling variances using conv.wald()
with step("L54"):
    dat2 = conv_wald(out="or", ci_lb="ci.lb", ci_ub="ci.ub", pval="pval", n="ntot", data=dat2, transf=np.log)
    rec("L55", dat2)

### random-effects model fitted to these data
with step("L58"):
    res2 = rma("yi", "vi", data=dat2)
    rec("L59", res2)

### any differences between res1 and res2 are a result of or, ci_lb, ci_ub, and pval being
### rounded in dat2 to two decimal places; without rounding, the results would be identical
