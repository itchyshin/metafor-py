# Examples of R help page conv.2x2 (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
import numpy as np
import math
from metafor import escalc, conv_2x2
from metafor._rhelp import R_NA, qnorm

def na(*v):
    return np.array([R_NA if x is None else float(x) for x in v], dtype=float)

def chisq_test(tab, correct=True):
    # R: chisq.test(2x2 table): statistic (with Yates' correction by default) and p-value (df = 1)
    tab = np.asarray(tab, float)
    E = np.outer(tab.sum(1), tab.sum(0)) / tab.sum()
    yates = min(0.5, np.abs(tab - E).min()) if correct else 0.0
    stat = float((((np.abs(tab - E) - yates) ** 2) / E).sum())
    return stat, math.erfc(math.sqrt(stat / 2))

def r2(x):
    return float(np.round(x, 2))

# Python: block() builds the data.frame of the R example, fill() does the dat$... <- ... assignments
def block(scale):
    dat = dict(ai=na(36 * scale, None, None, None), bi=na(86 * scale, None, None, None),
               ci=na(20 * scale, None, None, None), di=na(98 * scale, None, None, None),
               oddsratio=na(None, None, None, None), phi=na(None, None, None, None), chisq=na(None, None, None, None),
               ni=na(None, None, None, None), n1i=na(None, None, None, None), n2i=na(None, None, None, None))
    return dat

def fill(dat):
    dat["oddsratio"][1] = r2(np.exp(np.asarray(escalc(measure="OR", ai="ai", bi="bi", ci="ci", di="di", data=dat)["yi"])[0]))
    dat["phi"][2] = r2(np.asarray(escalc(measure="PHI", ai="ai", bi="bi", ci="ci", di="di", data=dat)["yi"])[0])
    tab = [[dat["ai"][0], dat["bi"][0]], [dat["ci"][0], dat["di"][0]]]
    dat["chisq"][3] = r2(chisq_test(tab)[0])
    dat["ni"][1:] = dat["ai"][0] + dat["bi"][0] + dat["ci"][0] + dat["di"][0]
    dat["n1i"][1:] = dat["ai"][0] + dat["bi"][0]
    dat["n2i"][1:] = dat["ai"][0] + dat["ci"][0]
    return dat

############################################################################

### demonstration that the reconstruction of the 2x2 table works
### (note: the values in rows 2, 3, and 4 correspond to those in row 1)
dat = fill(block(1))
rec("L20", dat)

### reconstruct cell frequencies for rows 2, 3, and 4
with step("L24"):
    dat = conv_2x2(ri="phi", ori="oddsratio", x2i="chisq", ni="ni", n1i="n1i", n2i="n2i", data=dat)
    rec("L24", dat)

### same example but with cell frequencies that are 10 times as large
dat = fill(block(10))
with step("L36"):
    dat = conv_2x2(ri="phi", ori="oddsratio", x2i="chisq", ni="ni", n1i="n1i", n2i="n2i", data=dat)
    rec("L36", dat)   # slight inaccuracy in row 3 due to rounding

### demonstrate what happens when a true marginal count is guestimated
with step("L39"):
    rec("L39", escalc(measure="PHI", ai=[176], bi=[24], ci=[72], di=[128]))
with step("L40"):
    rec("L40", conv_2x2(ri=0.54, ni=400, n1i=200, n2i=248))   # using the true marginal counts
with step("L41"):
    rec("L41", conv_2x2(ri=0.54, ni=400, n1i=200, n2i=200))   # marginal count for variable 2 is guestimated
with step("L42"):
    rec("L42", conv_2x2(ri=0.54, ni=400, n1i=200, n2i=50))    # marginal count for variable 2 is incompatible

### demonstrate that using the correct sign for the chi-square statistic is important
chisq = r2(chisq_test([[40, 60], [60, 40]])[0])
with step("L46"):
    rec("L46", conv_2x2(x2i=-chisq, ni=200, n1i=100, n2i=100))   # correct reconstruction
with step("L47"):
    rec("L47", conv_2x2(x2i=chisq, ni=200, n1i=100, n2i=100))    # incorrect reconstruction

### demonstrate use of the 'correct' argument
tab = [[28, 14], [12, 18]]
chisq = r2(chisq_test(tab)[0])   # chi-square test with Yates' continuity correction
with step("L52"):
    rec("L52", conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40))   # correct reconstruction
chisq = r2(chisq_test(tab, correct=False)[0])   # without Yates' continuity correction
with step("L54"):
    rec("L54", conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40))   # incorrect reconstruction
with step("L55"):
    rec("L55", conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40, correct=False))   # correct reconstruction

### recalculate chi-square statistic based on p-value
pval = r2(chisq_test(tab)[1])
chisq = qnorm(1 - pval / 2) ** 2   # R: qchisq(pval, df=1, lower.tail=FALSE)
with step("L60"):
    rec("L60", conv_2x2(x2i=chisq, ni=72, n1i=42, n2i=40))

############################################################################

### reconstruct the 2x2 table counts for a diagnostic study
tab = np.array([[28, 5], [7, 18]], float)

### reconstruct from the diagnostic odds ratio and the marginals
dor = tab[0, 0] * tab[1, 1] / (tab[0, 1] * tab[1, 0])
cases = tab[0, 0] + tab[1, 0]
pos = tab[0, 0] + tab[0, 1]
n = tab.sum()
with step("L73"):
    rec("L73", conv_2x2(ori=dor, n1i=pos, n2i=cases, ni=n))

### reconstruct from the diagnostic accuracy measures
sens = tab[0, 0] / tab[:, 0].sum()
spec = tab[1, 1] / tab[:, 1].sum()
ppv = tab[0, 0] / tab[0, :].sum()
npv = tab[1, 1] / tab[1, :].sum()
with step("L81"):
    rec("L81", conv_2x2(sens=sens, spec=spec, ppv=ppv, npv=npv, ni=n))

### show that only three out of the four diagnostic statistics are needed
with step("L84"):
    rec("L84", conv_2x2(sens=sens, spec=spec, ppv=ppv, ni=n))
with step("L85"):
    rec("L85", conv_2x2(sens=sens, spec=spec, npv=npv, ni=n))
with step("L86"):
    rec("L86", conv_2x2(sens=sens, ppv=ppv, npv=npv, ni=n))
with step("L87"):
    rec("L87", conv_2x2(spec=spec, ppv=ppv, npv=npv, ni=n))

### reconstruct the 2x2 table counts from rounded statistics
dor, sens, spec, ppv, npv = (r2(v) for v in (dor, sens, spec, ppv, npv))
with step("L95"):
    rec("L95", conv_2x2(ori=dor, n1i=pos, n2i=cases, ni=n))
with step("L96"):
    rec("L96", conv_2x2(sens=sens, spec=spec, ppv=ppv, npv=npv, ni=n))
