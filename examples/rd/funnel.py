# Examples of R help page funnel (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# matplotlib is not installed in the server environment, so every plot call uses draw=False (nothing drawn)
from metafor.funnel_plot import funnel_default   # funnel() on a plain vector is not exported at top level

### copy BCG vaccine data into 'dat'
bcg = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)

### fit random-effects model
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
res = rma("yi", "vi", data=dat, slab=slab)
D = dict(draw=False)

### draw a standard funnel plot
with step("L18"): funnel(res, **D)

### show risk ratio values on x-axis (log scale)
with step("L21"): funnel(res, atransf=np.exp, **D)

### label points outside of the pseudo confidence interval region
with step("L24"): funnel(res, atransf=np.exp, label="out", **D)

### passing log risk ratios and sampling variances directly to the function
### note: same plot, except that the reference line is centered at zero
with step("L28"): funnel_default(dat["yi"], dat["vi"], **D)
# Python: funnel() on plain vectors is funnel_default()

### the with() function can be used to avoid having to retype dat$... over and over
with step("L31"): funnel_default(dat["yi"], dat["vi"], **D)
# Python: with() is not needed, the columns are passed directly

### can accomplish the same thing by setting refline=0
with step("L34"): funnel(res, refline=0, **D)

### adjust the position of the x-axis labels, number of digits, and y-axis limits
with step("L37"): funnel(res, atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2]), digits=3, ylim=(0, 0.8), **D)

### contour-enhanced funnel plot centered at 0 (see Peters et al., 2008)
with step("L40"): funnel(res, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, legend=True, **D)

### default shades are chosen if the argument is not specified
with step("L43"): funnel(res, level=[90, 95, 99], refline=0, legend=True, **D)

### same, but show risk ratio values on the x-axis and some further adjustments
with step("L46"): funnel(res, level=[90, 95, 99], digits=3, ylim=(0, 0.8), atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2, 4, 8]), refline=0, legend=True, **D)

### same, but show confidence interval levels in the legend
with step("L50"): funnel(res, level=[90, 95, 99], digits=3, ylim=(0, 0.8), atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2, 4, 8]), refline=0, legend=dict(show="cis"), **D)

### illustrate the use of vectors for 'pch' and 'col'
res = rma("yi", "vi", data=dat, subset=np.arange(2, 11))   # R: subset=2:10 (numeric subsets are 1-based, as in R)
yi_ = np.asarray(res.yi); vi_ = np.asarray(res.vi)
with step("L55"): funnel(res, pch=np.where(yi_ > -1, 19, 21), col=np.where(np.sqrt(vi_) > 0.3, "red", "blue"), **D)

### can add a second funnel via (undocumented) argument refline2
with step("L58"): funnel(res, atransf=np.exp, at=np.log([0.125, 0.25, 0.5, 1, 2, 4]), digits=3, ylim=(0, 0.8), refline2=0, **D)

### mixed-effects model with absolute latitude in the model
res = rma("yi", "vi", mods="~ ablat", data=dat)
### funnel plot of the residuals
with step("L64"): funnel(res, **D)

### simulate a large meta-analytic dataset (correlations with rho = 0.2)
### with no heterogeneity or publication bias; then try out different
### versions of the funnel plot

# Python: the package's R-compatible RNG (r_rng.py) only has runif/sample, no rnorm/rchisq, so numpy's generator is used;
# the simulated values cannot match R's (nothing numeric was recorded for these lines anyway)
rng = np.random.default_rng(1234)
def gencor(rhoi, ni):
    x1 = rng.normal(0, 1, ni); x2 = rng.normal(0, 1, ni)
    x3 = rhoi * x1 + np.sqrt(1 - rhoi ** 2) * x2
    return np.corrcoef(x1, x3)[0, 1]

k = 200   # number of studies to simulate
ni = np.round(rng.chisquare(2, k) * 20 + 20).astype(int)   # simulate sample sizes (skewed distribution)
ri = np.array([gencor(0.2, int(n)) for n in ni])   # simulate correlations

res = rma(measure="ZCOR", ri=ri, ni=ni, method="EE")   # use r-to-z transformed correlations
for key, ya in zip(("L84", "L85", "L86", "L87", "L88", "L89", "L90", "L91", "L92", "L93"),
                   ("sei", "vi", "seinv", "vinv", "ni", "ninv", "sqrtni", "sqrtninv", "lni", "wi")):
    with step(key): funnel(res, yaxis=ya, **D)
