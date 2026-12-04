# Examples of R help page regtest (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, regtest, funnel

### copy data into 'dat' and examine data
dat0 = load_dataset("dat.egger2001")

def rr(key, reg):
    rec(key, reg, ret_fit=0)     # R's ret.fit is the argument default (FALSE); the package needs ret_fit=True to expose 'fit'


keep = np.arange(len(dat0["ai"])) != 15            # R: subset=-16
### calculate log odds ratios and corresponding sampling variances (but remove ISIS-4 trial)
dat = escalc(measure="OR", ai="ai", n1i="n1i", ci="ci", n2i="n2i", data=dat0, subset=keep)

### fit random-effects model
res = rma("yi", "vi", data=dat)
rec("L16", res)

### classical Egger test
rr("L19", regtest(res, model="lm", ret_fit=True))
### mixed-effects meta-regression version of the Egger test
rr("L22", regtest(res, ret_fit=True))

yi, vi = dat["yi"], dat["vi"]
### same tests, but passing the estimates to the function directly
rr("L25", regtest(yi, vi=vi, model="lm", ret_fit=True))
rr("L26", regtest(yi, vi=vi, ret_fit=True))

### if dat$yi is computed with escalc(), sample size information is stored in attributes
rec("L29", np.asarray(dat["yi"], dtype=float))

# NOTE: R finds the sample sizes in the 'ni' attribute of yi; the package's escalc() yi has none, so ni is passed explicitly
nitotal = np.asarray(dat["n1i"], dtype=float) + np.asarray(dat["n2i"], dtype=float)
print("ni attribute on yi:", getattr(dat["yi"], "ni", None) is not None)
### then this will also work
with step("L32"): rr("L32", regtest(yi, vi=vi, ni=nitotal, predictor="ni", ret_fit=True))

### similarly when passing a model object to the function
with step("L35"): rr("L35", regtest(res, model="lm", predictor="ni", ni=nitotal, ret_fit=True))
with step("L36"): rr("L36", regtest(res, model="lm", predictor="ninv", ni=nitotal, ret_fit=True))
with step("L37"): rr("L37", regtest(res, predictor="ni", ni=nitotal, ret_fit=True))
with step("L38"): rr("L38", regtest(res, predictor="ninv", ni=nitotal, ret_fit=True))

### otherwise have to supply sample sizes manually
yi = np.asarray(dat["yi"], dtype=float)            ### this removes the 'ni' attribute from 'yi'
with step("L43"): rr("L43", regtest(yi, vi=vi, ni=nitotal, predictor="ni", ret_fit=True))
res = rma("yi", "vi", data=dat)
with step("L45"): rr("L45", regtest(res, predictor="ni", ni=nitotal, ret_fit=True))

### standard funnel plot (with standard errors on the y-axis)
funnel(res, refline=0, draw=False)      # Python: matplotlib is not installed in the example server venv, so no drawing

### regression test (by default the standard errors are used as predictor)
reg = regtest(res, ret_fit=True)
rr("L52", reg)

### add regression line to funnel plot
# lines(...) is a base-R drawing call on the funnel plot; not translated

### regression test (using the sampling variances as predictor)
reg = regtest(res, predictor="vi", ret_fit=True)

### add regression line to funnel plot (using the sampling variances as predictor)
### add legend
# lines(...) / legend(...) are base-R drawing calls; not translated

### testing for asymmetry after accounting for the influence of a moderator
res = rma("yi", "vi", mods="~ year", data=dat)
rr("L71", regtest(res, model="lm", ret_fit=True))
rr("L72", regtest(res, ret_fit=True))
