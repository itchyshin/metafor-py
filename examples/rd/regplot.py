# Examples of R help page regplot (metafor 5.3-4), translated to Python.
# matplotlib is not installed in the example server's venv, so every plot call uses draw=False (computes the plot data only).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, rma, predict, regplot

### copy BCG vaccine data into 'dat'
dat_bcg = load_dataset("dat.bcg")

### calculate log risk ratios and corresponding sampling variances
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=dat_bcg)

############################################################################
### fit mixed-effects model with absolute latitude as a moderator
res = rma("yi", "vi", mods="~ ablat", data=dat)
rec("L18", res)

### draw plot
regplot(res, mod="ablat", xlab="Absolute Latitude", draw=False)
### adjust x-axis limits and back-transform to risk ratios
regplot(res, mod="ablat", xlab="Absolute Latitude", xlim=[0, 60], transf=np.exp, draw=False)
### also extend the prediction limits for the regression line
regplot(res, mod="ablat", xlab="Absolute Latitude", xlim=[0, 60], predlim=[0, 60], transf=np.exp, draw=False)
### add the prediction interval to the plot, add a reference line at 1, and add a legend
regplot(res, mod="ablat", pi=True, xlab="Absolute Latitude", xlim=[0, 60], predlim=[0, 60], transf=np.exp,
        refline=1, legend=True, draw=False)
### label points outside of the prediction interval
regplot(res, mod="ablat", pi=True, xlab="Absolute Latitude", xlim=[0, 60], predlim=[0, 60], transf=np.exp,
        refline=1, legend=True, label="piout", labsize=0.8, draw=False)

############################################################################
### fit mixed-effects model with absolute latitude and publication year as moderators
res = rma("yi", "vi", mods="~ ablat + year", data=dat)
rec("L42", res)

### plot the marginal relationships
regplot(res, mod="ablat", xlab="Absolute Latitude", draw=False)
regplot(res, mod="year", xlab="Publication Year", draw=False)

############################################################################
### fit a quadratic polynomial meta-regression model
res = rma("yi", "vi", mods="~ ablat + I(ablat^2)", data=dat)
rec("L52", res)

### compute predicted values using predict()
xs = np.linspace(0, 60, 601)
tmp = predict(res, newmods=np.column_stack([xs, xs ** 2]))

### can now pass these results to the 'pred' argument (and have to specify xvals accordingly)
with step("L59"): regplot(res, mod="ablat", pred=tmp, xlab="Absolute Latitude", xlim=[0, 60], xvals=xs, draw=False)
### back-transform to risk ratios and add reference line
with step("L62"): regplot(res, mod="ablat", pred=tmp, xlab="Absolute Latitude", xlim=[0, 60], xvals=xs,
                          transf=np.exp, refline=1, draw=False)

############################################################################
### fit a model with an interaction between a quantitative and a categorical predictor
### (note: only for illustration purposes; this model is too complex for this dataset)
res = rma("yi", "vi", mods="~ ablat * alloc", data=dat)
rec("L70", res)

### draw bubble plot but do not add regression line or CI
tmp = regplot(res, mod="ablat", xlab="Absolute Latitude", xlim=[0, 60], pred=False, ci=False, draw=False)

### add regression lines for the three alloc levels (the lines()/points() drawing calls are base R, not translated)
xs = np.linspace(0, 60, 100)
z = np.zeros_like(xs); o = np.ones_like(xs)
preds = predict(res, newmods=np.column_stack([xs, z, z, z, z]))
preds = predict(res, newmods=np.column_stack([xs, o, z, xs, z]))
preds = predict(res, newmods=np.column_stack([xs, z, o, z, xs]))

### add points back to the plot (so they are on top of the lines)
# Python: points() is a base R graphics call, not translated

############################################################################
### an example where we place a dichotomous variable on the x-axis

### dichotomize the 'random' variable
dat["random"] = (np.asarray(dat["alloc"], dtype=object) == "random").astype(float)

### fit mixed-effects model with this dummy variable as moderator
res = rma("yi", "vi", mods="~ random", data=dat)
rec("L96", res)

### draw bubble plot
regplot(res, mod="random", draw=False)
### draw bubble plot and add a nicer x-axis
regplot(res, mod="random", xlab="Method of Treatment Allocation", draw=False)   # Python: axis() is base R graphics, not translated

############################################################################
### an example where we place a categorical variable with more than two levels
### on the x-axis; this is done with a small trick, representing the moderator
### as a polynomial regression model

### fit mixed-effects model with a three-level factor
res = rma("yi", "vi", mods="~ alloc", data=dat)
rec("L113", res)

### compute the predicted pooled effect for each level of the factor
rec("L116", predict(res, newmods=np.array([[0, 0], [1, 0], [0, 1]], dtype=float)))

### represent the three-level factor as a quadratic polynomial model
levs = sorted(set(dat["alloc"]))
dat["anum"] = np.array([levs.index(a) + 1 for a in dat["alloc"]], dtype=float)
res = None
# Python: poly() is tried first, then the explicit polynomial terms
with step("L120"): res = rma("yi", "vi", mods="~ poly(anum, degree=2, raw=TRUE)", data=dat)
if res is None:
    with step("L120"): res = rma("yi", "vi", mods="~ poly(anum, 2, raw=TRUE)", data=dat)   # positional degree
if res is None:      # fall back to the explicit polynomial terms
    res = rma("yi", "vi", mods=np.column_stack([dat["anum"], dat["anum"] ** 2]), data=dat)
rec("L121", res)

### compute the predicted pooled effect for each level of the factor
### (note that these values are exactly the same as above)
pred = predict(res, newmods=np.column_stack([[1., 2., 3.], [1., 4., 9.]]))
rec("L126", pred)

### draw bubble plot, placing the linear (1:3) term on the x-axis and add a
### nicer x-axis for the three levels
with step("L130"): regplot(res, mod=2, pred=pred, xvals=[1, 2, 3], xlim=[1, 3], xlab="Allocation Method", draw=False)
