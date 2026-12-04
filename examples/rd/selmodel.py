# Examples of R help page selmodel (metafor 5.3-4), translated to Python.
# All selmodel() calls are inside \dontrun in R (they are slow), so only the rma/predict/funnel calls are run.
# matplotlib is not installed in the example server's venv, so funnel() uses draw=False.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, rma_mh, predict, funnel, transf_ztor

### example from Citkowicz and Vevea (2017) for beta selection model
### copy data into 'dat' and examine data
dat = load_dataset("dat.baskerville2012")
rec("L14", dat)

### fit random-effects model
res = rma("smd", np.asarray(dat["se"], dtype=float) ** 2, data=dat, method="ML", digits=3)
rec("L18", res)

### funnel plot
funnel(res, ylim=[0, 0.6], xlab="Standardized Mean Difference", draw=False)

### fit beta selection model
### fit mixed-effects meta-regression model with 'blind' dummy variable as moderator
res = rma("smd", np.asarray(dat["se"], dtype=float) ** 2, data=dat, mods="~ blind", method="ML", digits=3)
rec("L42", res)

### predicted average effect for studies that do not and that do use blinding
rec("L45", predict(res, newmods=[0, 1]))

### fit beta selection model

############################################################################
### example from Preston et al. (2004)
### copy data into 'dat' and examine data
dat = load_dataset("dat.hahn2001")
rec("L60", dat)

### meta-analysis of (log) odds rations using the Mantel-Haenszel method
res = rma_mh(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat, digits=2, slab=dat["study"])
rec("L64", res)

### calculate log odds ratios and corresponding sampling variances
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat, drop00=True)
rec("L68", dat)

### fit equal-effects model
res = rma("yi", "vi", data=dat, method="EE")

### predicted odds ratio (with 95% CI)
rec("L74", predict(res, transf=np.exp, digits=2))

### funnel plot
funnel(res, atransf=np.exp, at=np.log([0.01, 0.1, 1, 10, 100]), ylim=[0, 2], draw=False)

### fit half-normal, negative-exponential, logistic, and power selection models
### fit selection models including standard error as precision measure (note: using
### scaleprec=FALSE here since Preston et al. (2004) did not use the rescaling)

############################################################################
### meta-analysis on the effect of environmental tobacco smoke on lung cancer risk
### copy data into 'dat' and examine data
dat = load_dataset("dat.hackshaw1998")
rec("L138", dat)

### fit random-effects model
res = rma("yi", "vi", data=dat, method="ML")
rec("L142", res)

### funnel plot
funnel(res, atransf=np.exp, at=np.log([0.25, 0.5, 1, 2, 4, 8]), ylim=[0, 0.8], draw=False)

### step function selection model

############################################################################
### meta-analysis on the effect of the color red on attractiveness ratings
### copy data into 'dat', select only results for male raters, and examine data
dat = load_dataset("dat.lehmann2018")
m = np.asarray(dat["Gender"], dtype=object) == "Males"
dat = {k: np.asarray(v)[m] for k, v in dat.items()}
rec("L167", dat)

### fit random-effects model
res = rma("yi", "vi", data=dat, method="ML")
rec("L171", res)

### step function selection model (3PSM)

############################################################################
### validity of student ratings example from Vevea & Woods (2005)
### copy data into 'dat' and examine data
dat = load_dataset("dat.cohen1981")
cols = list(dat.keys())
dat = {cols[i]: dat[cols[i]] for i in (0, 3, 4)}       # R: dat[c(1,4,5)]
rec("L190", dat)

### calculate r-to-z transformed correlations and corresponding sampling variances
dat = escalc(measure="ZCOR", ri="ri", ni="ni", data=dat)
rec("L194", dat)

### fit random-effects model
res = rma("yi", "vi", data=dat, method="ML", digits=3)
rec("L198", res)

### predicted average correlation (with 95% CI)
rec("L201", predict(res, transf=transf_ztor))

### funnel plot
funnel(res, ylim=[0, 0.4], draw=False)

### selection functions from Vevea & Woods (2005)
### apply step function model with a priori chosen selection weights
