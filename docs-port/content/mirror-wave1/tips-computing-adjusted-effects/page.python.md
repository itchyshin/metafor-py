# Computing adjusted effects from a meta-regression

## Description

A meta-regression gives coefficients, but what readers often want are effects: the expected effect for a type of study, with the other moderators held at a stated value. Such an adjusted
effect is a linear combination of the coefficients, so it comes with a standard error and a confidence interval. This page computes adjusted effects in two ways. First, directly with `predict`, by building the
rows of the design matrix for the cases of interest. Second, with the reference-grid approach of the emmeans R package through metafor's `emmprep`, which does the row building from the model formula.

The example uses the BCG vaccine trials (`dat.bcg`, from the metadat companion packages). The effect size is the log risk ratio, and the model has the allocation method (alternate, random, systematic) and the absolute
latitude as moderators. The adjusted effect of each allocation method is the model prediction at the mean latitude of the 13 trials (33.46 degrees).
Versions: R metafor 5.3-4 (and the emmeans R package), Python metafor.

## Steps

1. Compute the log risk ratios with `escalc`.
2. Fit the meta-regression `~ alloc + ablat` by REML.
3. Build one row of moderator values per allocation method, with latitude set to its mean, and call `predict(res, newmods = ...)`.
4. Get the same marginal means with `emmprep` followed by emmeans (R and Python).
5. Average the three adjusted effects with equal weights.
6. Show the observed trial effects with the adjusted effects added as polygons.
7. Compare R and Python.

### Python

```python
# Adjusted effects from a meta-regression: BCG vaccine trials, allocation method adjusted for absolute latitude
import numpy as np
import pandas as pd
import metafor as mf
import metadat

bcg = pd.DataFrame(metadat.load("dat.bcg"))
dat = pd.DataFrame(mf.escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg))
for c in ("yi", "vi", "ablat"):
    dat[c] = dat[c].astype(float)

# Meta-regression with allocation method (3 levels) and absolute latitude
res = mf.rma(dat["yi"], dat["vi"], mods="~ alloc + ablat", data=dat, method="REML")
print(res)

# Adjusted effect for each allocation method: the model prediction at the mean latitude of the trials
mlat = dat["ablat"].mean()
newmods = np.array([[0, 0, mlat],     # alternate
                    [1, 0, mlat],     # random
                    [0, 1, mlat]])    # systematic
pred = mf.predict(res, newmods=newmods)
print(pred)

# The same quantities from emmprep() and its emmeans method (reference grid at the mean latitude)
sav = mf.emmprep(res)
emm = sav.emmeans("alloc")
print(emm)

# Average adjusted effect over the three allocation methods (equal weights): predict at the average of the three design rows
avg = mf.predict(res, newmods=newmods.mean(axis=0))
print(avg)

# Forest plot of the trials with the three adjusted effects added as polygons
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
mf.forest(np.asarray(dat["yi"]), vi=np.asarray(dat["vi"]), slab=list(dat["author"]), ylim=(-2.5, 17), rows=list(range(14, 1, -1)),
          xlab="Log risk ratio")
mf.addpoly(pred, rows=[1, 0, -1], mlab=["alternate", "random", "systematic"])
plt.savefig("fig-adjusted-Python.png", dpi=150)
```

### R

```r
# Adjusted effects from a meta-regression: BCG vaccine trials, allocation method adjusted for absolute latitude
library(metafor)
library(metadat)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Meta-regression with allocation method (3 levels) and absolute latitude
res <- rma(yi, vi, mods = ~ alloc + ablat, data = dat, method = "REML")
res

# Adjusted effect for each allocation method: the model prediction at the mean latitude of the trials
mlat <- mean(dat$ablat)
newmods <- rbind(alternate = c(0, 0, mlat), random = c(1, 0, mlat), systematic = c(0, 1, mlat))
pred <- predict(res, newmods = newmods)
pred

# The same quantities from emmprep() and the emmeans package (reference grid at the mean latitude)
sav <- emmprep(res)
emm <- emmeans::emmeans(sav, ~ alloc)
emm

# Average adjusted effect over the three allocation methods (equal weights): predict at the average of the three design rows
avg <- predict(res, newmods = colMeans(newmods))
avg

# Forest plot of the trials with the three adjusted effects added as polygons
png("fig-adjusted-R.png", width = 1050, height = 750, res = 150)
forest(dat$yi, dat$vi, slab = dat$author, ylim = c(-2.5, 17), rows = 14:2, xlab = "Log risk ratio")
addpoly(pred, rows = c(1, 0, -1), mlab = rownames(newmods))
dev.off()
```

The snippets run on their own once the packages are installed. The scripts that produced the saved results (`computing-adjusted-effects.R`, `computing-adjusted-effects.py`) run these snippets and write the numbers to a results file;
`build_page.py` turns the results files into this page. The R snippet needs the emmeans package.

## Results

In R metafor 5.3-4 the model gives an intercept of 0.2932, a latitude slope of -0.0273 per degree (SE 0.0092, p = 0.0030), and allocation coefficients of
-0.2675 (random) and 0.0585 (systematic) relative to alternate allocation. The residual heterogeneity variance is 0.1446.

### The meta-regression

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| intercept: estimate | 0.293194 | 0.293194 | 5.1e-15 | ok |
| intercept: standard error | 0.404996 | 0.404996 | 7.8e-16 | ok |
| allocrandom: estimate | -0.267492 | -0.267492 | 1.2e-15 | ok |
| allocrandom: standard error | 0.35043 | 0.35043 | 6.7e-16 | ok |
| allocsystematic: estimate | 0.058462 | 0.058462 | 1.5e-15 | ok |
| allocsystematic: standard error | 0.379512 | 0.379512 | 5.6e-17 | ok |
| ablat: estimate | -0.0272757 | -0.0272757 | 3.5e-18 | ok |
| ablat: standard error | 0.00919935 | 0.00919935 | 5.2e-18 | ok |
| residual tau2 | 0.144596 | 0.144596 | 5.6e-17 | ok |
| QM (3 df) | 11.0605 | 11.0605 | 3.6e-14 | ok |
| QE (9 df) | 26.2034 | 26.2034 | 1.4e-13 | ok |
| mean latitude of the 13 trials | 33.4615 | 33.4615 | 4.3e-14 | ok |

### Adjusted effects with `predict`

At the mean latitude the adjusted log risk ratio is -0.6195 for alternate, -0.8870 for random and -0.5610 for systematic allocation. The confidence intervals describe the uncertainty about each adjusted mean effect; the prediction intervals
(PI) describe where the true effect of a new trial would lie, so they are wider.

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alternate: adjusted effect | -0.619494 | -0.619494 | 5.7e-15 | ok |
| alternate: SE | 0.293543 | 0.293543 | 2.2e-16 | ok |
| alternate: CI lower | -1.19483 | -1.19483 | 2.4e-15 | ok |
| alternate: CI upper | -0.0441607 | -0.0441607 | 4.5e-15 | ok |
| alternate: PI lower | -1.56102 | -1.56102 | 1.0e-14 | ok |
| alternate: PI upper | 0.322029 | 0.322029 | 4.5e-15 | ok |
| random: adjusted effect | -0.886986 | -0.886986 | 4.7e-15 | ok |
| random: SE | 0.191178 | 0.191178 | 1.4e-16 | ok |
| random: CI lower | -1.26169 | -1.26169 | 3.3e-15 | ok |
| random: CI upper | -0.512283 | -0.512283 | 3.9e-15 | ok |
| random: PI lower | -1.72117 | -1.72117 | 1.0e-14 | ok |
| random: PI upper | -0.0528037 | -0.0528037 | 3.2e-15 | ok |
| systematic: adjusted effect | -0.561033 | -0.561033 | 4.2e-15 | ok |
| systematic: SE | 0.244332 | 0.244332 | 6.1e-16 | ok |
| systematic: CI lower | -1.03991 | -1.03991 | 6.7e-15 | ok |
| systematic: CI upper | -0.0821506 | -0.0821506 | 3.3e-15 | ok |
| systematic: PI lower | -1.44691 | -1.44691 | 5.6e-15 | ok |
| systematic: PI upper | 0.324849 | 0.324849 | 2.7e-15 | ok |

### The same quantities from `emmprep` and emmeans

The marginal means from the reference grid agree with the `predict` results, as they must: both are the linear combination of the coefficients at the same covariate values. emmeans reports the interval as
`asymp.LCL` and `asymp.UCL` because no degrees of freedom are used (a z-based test, as in the model).

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alternate: marginal mean | -0.619494 | -0.619494 | 5.7e-15 | ok |
| alternate: SE | 0.293543 | 0.293543 | 2.2e-16 | ok |
| alternate: CI lower | -1.19483 | -1.19483 | 2.4e-15 | ok |
| alternate: CI upper | -0.0441607 | -0.0441607 | 4.6e-15 | ok |
| random: marginal mean | -0.886986 | -0.886986 | 4.7e-15 | ok |
| random: SE | 0.191178 | 0.191178 | 1.4e-16 | ok |
| random: CI lower | -1.26169 | -1.26169 | 3.1e-15 | ok |
| random: CI upper | -0.512283 | -0.512283 | 4.0e-15 | ok |
| systematic: marginal mean | -0.561033 | -0.561033 | 4.2e-15 | ok |
| systematic: SE | 0.244332 | 0.244332 | 6.1e-16 | ok |
| systematic: CI lower | -1.03991 | -1.03991 | 6.4e-15 | ok |
| systematic: CI upper | -0.0821506 | -0.0821506 | 3.4e-15 | ok |

### Average adjusted effect

Averaging the three design rows (equal weight for each allocation method) and predicting at that average row gives the equal-weight average of the three adjusted effects: -0.6892 with standard error 0.1430.
It is not the average over the trials as they happen to be distributed across the allocation methods; for that, use weights equal to the observed shares of the three methods in the data.

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| average adjusted effect | -0.689171 | -0.689171 | 4.1e-15 | ok |
| SE | 0.143009 | 0.143009 | 2.8e-17 | ok |
| CI lower | -0.969463 | -0.969463 | 5.2e-15 | ok |
| CI upper | -0.408879 | -0.408879 | 4.1e-15 | ok |

### Figure

The forest plot shows the 13 observed log risk ratios and, below them, the three adjusted effects as polygons (95 percent confidence intervals). The same plot was drawn in R and Python with each package's own forest and addpoly functions.

| Python | R |
|---|---|
| ![Forest plot with adjusted effects, Python](fig-adjusted-Python.png) | ![Forest plot with adjusted effects, R](fig-adjusted-R.png) |

## Compared with R

The tables above set the R 5.3-4 value beside the Python value for 46 quantities. The largest absolute difference from R in any of them is 2.4e-13 (for: QE (9 df)); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

### Not yet available

## How to read it

- **What "adjusted" means.** An adjusted effect is a prediction with the other moderators set to a chosen value. Here latitude is set to its mean; a different choice (say 20 or 45 degrees) gives different adjusted effects, because each coefficient is estimated
  from a model without interactions that holds the allocation differences constant across latitudes.
- **Differences between adjusted effects.** The coefficient of `random` (-0.2675) is the difference between random and alternate allocation at any fixed latitude; it has a large standard error (0.3504), so the three adjusted effects overlap a lot even though the
  latitude slope is clearly negative. Adjusted effects with wide, overlapping intervals do not show a difference between methods.
- **Confidence versus prediction intervals.** Use the confidence interval for the mean effect of a type of study and the prediction interval for a new study.
- **Few trials.** With 13 trials and 4 coefficients the model is estimated from 9 residual degrees of freedom. A Knapp-Hartung test (`test = "knha"`) would give wider intervals; the intervals above are the default z-based ones.
- **Several moderators of different type.** `predict` with a matrix of rows is explicit but error-prone when there are many factor levels or interactions; the reference-grid route builds the rows from the formula, which is the safer choice for larger models.

## Credit

Inspired by the metafor project page "Computing Adjusted Effects Based on Meta-Regression Models" (https://www.metafor-project.org/doku.php/tips:computing_adjusted_effects); see the original for the R version.
The text, code and results on this page were written for this project.
