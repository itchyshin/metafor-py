# Numbers checked against R: Computing adjusted effects from a meta-regression

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Computing adjusted effects from a meta-regression</p>
```

This page is for readers who want to see how closely the numbers of [Computing adjusted effects from a meta-regression](../../notes/computing-adjusted-effects.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Computing adjusted effects from a meta-regression](../../notes/computing-adjusted-effects.md)

```{raw} html
<p class="count-line" data-n="46" data-big="1.4e-13" data-bad="0"><strong>Values listed on this page: 46</strong> (Python beside R, in the tables below). Largest difference 1.4e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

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

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| average adjusted effect | -0.689171 | -0.689171 | 4.1e-15 | ok |
| SE | 0.143009 | 0.143009 | 2.8e-17 | ok |
| CI lower | -0.969463 | -0.969463 | 5.2e-15 | ok |
| CI upper | -0.408879 | -0.408879 | 4.1e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot with adjusted effects, R](../../notes/computing-adjusted-effects_files/fig-adjusted-R.png)

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 46 quantities. The largest absolute difference from R in any of them is 2.4e-13 (for: QE (9 df)); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

### Not yet available

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
