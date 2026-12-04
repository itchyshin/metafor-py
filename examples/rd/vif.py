# Examples of R help page vif (metafor 5.3-4), translated to Python.
# The R result is a list with nested components (vif$<coef name>$m / vif / sif); the package's result is a list of dicts,
# so vifrec() re-keys it as {"vif$<name>": {m, vif, sif}, "vifs", "bttspec", "table"} before recording.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, vif


def vifrec(v, rename=None):
    nm = [str(n) for n in v.names]
    if rename:
        nm = [n.replace("scale(", "u(") for n in nm]
    flat = {"vif$" + n: {"m": it["m"], "vif": it["vif"], "sif": it["sif"]} for n, it in zip(nm, v.vif)}
    flat["vifs"] = v.vifs
    for a in ("bttspec", "attspec"):
        if hasattr(v, a):
            flat[a] = getattr(v, a)
    if getattr(v, "table", None) is not None:
        flat["table"] = v.table
    return flat


### copy data from Bangert-Drowns et al. (2004) into 'dat'
dat = load_dataset("dat.bangertdrowns2004")

### fit mixed-effects meta-regression model
res = rma("yi", "vi", mods="~ length + wic + feedback + info + pers + imag + meta", data=dat)

### get variance inflation factors
rec("L15", vifrec(vif(res)))

### use the simulation approach to analyze the size of the VIFs
# vif(res, sim=TRUE, seed=1234)   # \dontrun in R

### get variance inflation factors using the re-estimation approach
rec("L23", vifrec(vif(res, reestimate=True)))

### show that VIFs are not influenced by scaling of the predictors
### to standardize the predictors (R: u <- scale; here scale() is used directly in the formula)
res = rma("yi", "vi", mods="~ scale(length) + scale(wic) + scale(feedback) + scale(info) + scale(pers) + scale(imag) + scale(meta)", data=dat)
rec("L29", vifrec(vif(res, reestimate=True), rename=True))

### get full table
rec("L32", vifrec(vif(res, reestimate=True, table=True), rename=True))

############################################################################
### an example where the VIFs are close to 1, but actually reflect considerable
### multicollinearity as can be seen based on the simulation approach
dat = load_dataset("dat.mcdaniel1994")
dat = escalc(measure="ZCOR", ri="ri", ni="ni", data=dat)
res = rma("yi", "vi", mods="~ factor(type) + factor(struct)", data=dat)
rec("L41", res)
rec("L42", vifrec(vif(res)))

### use the simulation approach to analyze the size of the VIFs
### an example for a location-scale model
res = rma("yi", "vi", mods="~ factor(type) + factor(struct)", scale="~ factor(type) + factor(struct)", data=dat)
rec("L54", res)
v = vif(res)
rec("L55", {"beta": vifrec(v.beta), "alpha": vifrec(v.alpha)})

############################################################################
### calculate log risk ratios and corresponding sampling variances
dat_bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

### fit meta-regression model where one predictor (alloc) is a three-level factor
res = rma("yi", "vi", mods="~ ablat + alloc + year", data=dat)

### get variance inflation factors for all individual coefficients
rec("L66", vifrec(vif(res, table=True)))

### generalized variance inflation factor for the 'alloc' factor
rec("L69", vifrec(vif(res, btt=[3, 4])))

### can also specify a string to grep for
rec("L72", vifrec(vif(res, btt="alloc")))

### can also specify a list for the 'btt' argument (and use the simulation approach)
