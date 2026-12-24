# Two outcomes per study with missing outcomes: coaching for the SAT

## Description

Coaching programmes for the Scholastic Aptitude Test (SAT) have been evaluated in many studies. Some studies report the effect of
coaching on the verbal part of the test, some on the math part, and some on both. Two effects measured on the same students are not
independent, and a study that reports only one of them still tells us something about the other when the two true effects are correlated.
A bivariate random-effects model uses all of this at once: it estimates one average effect per outcome, lets the true effects of the two
outcomes vary and correlate across studies, and takes the correlation of the sampling errors within a study as known.
Kalaian and Raudenbush (1996) proposed a multivariate mixed linear model for exactly this situation; this page is an independent worked example written for this project.

The data are the `dat.kalaian1996` data set of the metadat package (47 studies, 67 effect sizes; the companion data packages for
Python and Julia carry the same data). There is one row per study and outcome: 27 studies contribute one row and 20 studies contribute two.
`yi` is the standardized mean difference between coached and uncoached students, `vi` its sampling variance, `outcome` is `verbal` or `math`,
and `hrs` is the length of the coaching in hours (missing in two rows). The first rows:

| id | study | year | n1i | n2i | outcome | yi | vi | hrs |
|---|---|---|---|---|---|---|---|---|
| 1 | Alderman & Powers (A) | 1980 | 28 | 22 | verbal | 0.22 | 0.0817 | 7 |
| 2 | Alderman & Powers (B) | 1980 | 39 | 40 | verbal | 0.09 | 0.0507 | 10 |
| 3 | Alderman & Powers (C) | 1980 | 22 | 17 | verbal | 0.14 | 0.1045 | 10.5 |

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and count how many studies have one row and how many have two.
2. Build the sampling covariance matrix with `vcalc`: rows of the same `study` with different `outcome` get a sampling correlation of 0.66, the correlation between the verbal and math scores of the test. Studies with one outcome just keep their variance.
3. Fit the bivariate model with `rma.mv`: no intercept and `outcome` as moderator (one mean per outcome), random effects `~ outcome | study` with an unstructured (`UN`) covariance matrix.
4. Test whether the two means differ with `anova` and a contrast.
5. Add the logarithm of the coaching hours, centred at 20 hours, with a separate slope for each outcome, test the two slopes, and use `predict` for 10, 20 and 40 hours, with prediction intervals.
6. Refit with other assumed sampling correlations (0.3 and 0.9), and with the correlation of the true effects fixed at 0, to see what the conclusions depend on.

### R

```r
# Two outcomes per study, some studies with only one: coaching for the SAT
library(metafor)
library(metadat)

dat <- dat.kalaian1996                       # one row per study and outcome ("verbal" or "math")
table(table(dat$study))                      # how many studies report one outcome, how many report both

# Sampling covariance matrix: verbal and math scores of the same students correlate about 0.66
V <- vcalc(vi, cluster = study, type = outcome, data = dat, rho = 0.66)

# Bivariate random-effects model: one mean per outcome, unstructured covariance of the true effects
res <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | study, struct = "UN", data = dat)

# Is the coaching effect the same for the two outcomes? (coefficients are ordered math, verbal)
con <- anova(res, X = c(1, -1))

# Does the effect grow with the hours of coaching? Log hours, centred at 20 hours, separately for each outcome
dat$lhrs <- log(dat$hrs / 20)
res_h <- rma.mv(yi, V, mods = ~ 0 + outcome + outcome:lhrs, random = ~ outcome | study, struct = "UN", data = dat)
slopes <- anova(res_h, btt = 3:4)

# Expected effect after 10, 20 and 40 hours of coaching (rows: math 10, 20, 40, then verbal 10, 20, 40)
h <- log(c(10, 20, 40) / 20)
newX <- rbind(cbind(1, 0, h, 0), cbind(0, 1, 0, h))
pr <- predict(res_h, newmods = newX, tau2.levels = rep(c("math", "verbal"), each = 3))   # the levels pick the variance for the prediction interval

# How much do the results depend on the assumed correlation of 0.66?
sens <- lapply(c(0.3, 0.66, 0.9), function(r) {
   Vr <- vcalc(vi, cluster = study, type = outcome, data = dat, rho = r)
   rma.mv(yi, Vr, mods = ~ 0 + outcome, random = ~ outcome | study, struct = "UN", data = dat)
})

# The estimated correlation of the true effects sits at -1 (see the text): compare with a model that fixes it at 0
res_r0 <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | study, struct = "UN", rho = 0, data = dat)
lrt <- anova(res, res_r0)
```

### Python

```python
# Two outcomes per study, some studies with only one: coaching for the SAT
import numpy as np
import pandas as pd
import metadat
import metafor as mf

dat = metadat.load("dat.kalaian1996", as_frame=True)   # one row per study and outcome ("verbal" or "math")
print(dat.groupby("study").size().value_counts())      # how many studies report one outcome, how many report both

# Sampling covariance matrix: verbal and math scores of the same students correlate about 0.66
V = mf.vcalc(dat["vi"], dat["study"], type=dat["outcome"], rho=0.66)

# Bivariate random-effects model: one mean per outcome, unstructured covariance of the true effects
res = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome", random="~ outcome | study", struct="UN", data=dat)

# Is the coaching effect the same for the two outcomes? (coefficients are ordered math, verbal)
con = mf.anova(res, X=[1, -1])

# Does the effect grow with the hours of coaching? Log hours, centred at 20 hours, separately for each outcome
dat = dat.assign(lhrs=np.log(dat["hrs"] / 20))
res_h = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome + outcome:lhrs", random="~ outcome | study", struct="UN", data=dat)
slopes = mf.anova(res_h, btt=[3, 4])

# Expected effect after 10, 20 and 40 hours of coaching (rows: math 10, 20, 40, then verbal 10, 20, 40)
h = np.log(np.array([10, 20, 40]) / 20)
one, zero = np.ones(3), np.zeros(3)
newX = np.vstack([np.column_stack([one, zero, h, zero]), np.column_stack([zero, one, zero, h])])
pr = mf.predict(res_h, newmods=newX, tau2_levels=["math"] * 3 + ["verbal"] * 3)   # the levels pick the variance for the prediction interval

# How much do the results depend on the assumed correlation of 0.66?
sens = [mf.rma_mv(dat["yi"], mf.vcalc(dat["vi"], dat["study"], type=dat["outcome"], rho=r), mods="~ 0 + outcome",
                  random="~ outcome | study", struct="UN", data=dat) for r in (0.3, 0.66, 0.9)]

# The estimated correlation of the true effects sits at -1 (see the text): compare with a model that fixes it at 0
res_r0 = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome", random="~ outcome | study", struct="UN", rho=0, data=dat)
lrt = mf.anova(res, res_r0)
```

### Julia

```julia
# Two outcomes per study, some studies with only one: coaching for the SAT
using Metafor, Metadat, DataFrames

dat = DataFrame(Metadat.dat_kalaian1996())          # one row per study and outcome ("verbal" or "math")
per_study = combine(groupby(dat, :study), :outcome => length => :outcomes)
println(combine(groupby(per_study, :outcomes), :study => length => :studies))   # studies with one outcome, with both

# Sampling covariance matrix: verbal and math scores of the same students correlate about 0.66
V = vcalc(dat.vi; cluster = dat.study, type = dat.outcome, rho = 0.66)

# Bivariate random-effects model: one mean per outcome, unstructured covariance of the true effects
res = rma_mv(dat.yi, V; mods = "~ 0 + outcome", random = "~ outcome | study", struct_ = "UN", data = dat)

# Is the coaching effect the same for the two outcomes? (coefficients are ordered math, verbal)
con = anova(res; X = [1 -1])

# Does the effect grow with the hours of coaching? Log hours, centred at 20 hours, separately for each outcome
dat.lhrs = log.(dat.hrs ./ 20)
res_h = rma_mv(dat.yi, V; mods = "~ 0 + outcome + outcome:lhrs", random = "~ outcome | study", struct_ = "UN", data = dat)
slopes = anova(res_h; btt = 3:4)

# Expected effect after 10, 20 and 40 hours of coaching (rows: math 10, 20, 40, then verbal 10, 20, 40)
h = log.([10, 20, 40] ./ 20)
newX = [ones(3) zeros(3) h zeros(3); zeros(3) ones(3) zeros(3) h]
pr = predict(res_h; newmods = newX, tau2_levels = [fill("math", 3); fill("verbal", 3)])   # the levels pick the variance for the prediction interval

# How much do the results depend on the assumed correlation of 0.66?
sens = [rma_mv(dat.yi, vcalc(dat.vi; cluster = dat.study, type = dat.outcome, rho = r); mods = "~ 0 + outcome",
               random = "~ outcome | study", struct_ = "UN", data = dat) for r in (0.3, 0.66, 0.9)]

# The estimated correlation of the true effects sits at -1 (see the text): compare with a model that fixes it at 0
res_r0 = rma_mv(dat.yi, V; mods = "~ 0 + outcome", random = "~ outcome | study", struct_ = "UN", rho = 0, data = dat)
lrt = anova(res, res_r0)
```

Each language keeps its own habits: the Python snippet works on a pandas DataFrame (`groupby`, `assign`) and passes columns as Series; the Julia snippet
works on a `DataFrame` with `groupby` and `combine`, uses broadcasting (`log.(...)`) and the keyword `struct_` (because `struct` is a reserved word in Julia).
In Julia, `nrow` is exported by both DataFrames and Metafor, so write `DataFrames.nrow` if you need it next to `using Metafor` (the snippet counts with `length` to stay clear of the clash).
The scripts that produced the saved results (`kalaian1996.R`, `kalaian1996.py`, `kalaian1996.jl`) run these snippets and additionally write the
numbers to `results_*.json`.

## Results

The summary shows R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Average effect on math (standard error) | 0.1379 (0.0434) |
| Average effect on verbal (standard error) | 0.1168 (0.0337) |
| Between-study variance, math and verbal | 0.0122 and 0.0026 |
| Estimated correlation of the true effects | -1.0000 (on the boundary) |
| Math minus verbal | 0.0211, p = 0.6651 |
| Slope per unit of log hours, math and verbal | 0.1694 and 0.0490 |
| Test of the two slopes | QM = 5.792, p = 0.0553 |
| Predicted math effect at 10, 20, 40 hours | 0.057, 0.174, 0.292 |
| Predicted verbal effect at 10, 20, 40 hours | 0.097, 0.131, 0.165 |

### Sampling covariance matrix V (67 x 67)

| Sampling covariance matrix V (67 x 67) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Sum of the diagonal | 5.4236 | 5.4236 | 5.4236 | 8.9e-16 | ok |
| Sum of all elements | 7.37082 | 7.37082 | 7.37082 | 8.9e-16 | ok |
| Number of non-zero covariances (pairs) | 20 | 20 | 20 | 0 | ok |
| Studies with one outcome | 27 | 27 | 27 | 0 | ok |
| Studies with both outcomes | 20 | 20 | 20 | 0 | ok |

### Bivariate model, rho = 0.66 in V

| Bivariate model, rho = 0.66 in V | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Math: estimate | 0.13787 | 0.13787 | 0.13787 | 1.4e-11 | ok |
| Math: standard error | 0.0433787 | 0.0433787 | 0.0433787 | 1.6e-10 | ok |
| Math: z value | 3.17829 | 3.17829 | 3.17829 | 1.2e-08 | ok |
| Math: p value | 0.00148148 | 0.00148148 | 0.00148148 | 6.3e-11 | ok |
| Math: CI lower | 0.0528492 | 0.0528492 | 0.0528492 | 3.3e-10 | ok |
| Math: CI upper | 0.222891 | 0.222891 | 0.222891 | 3.1e-10 | ok |
| Verbal: estimate | 0.116758 | 0.116758 | 0.116758 | 1.1e-11 | ok |
| Verbal: standard error | 0.0337425 | 0.0337425 | 0.0337425 | 6.7e-12 | ok |
| Verbal: z value | 3.46025 | 3.46025 | 3.46025 | 1.0e-09 | ok |
| Verbal: p value | 0.000539669 | 0.000539669 | 0.000539669 | 2.0e-12 | ok |
| Verbal: CI lower | 0.0506235 | 0.0506235 | 0.0506235 | 2.4e-11 | ok |
| Verbal: CI upper | 0.182892 | 0.182892 | 0.182892 | 2.5e-12 | ok |
| tau2, math | 0.012154 | 0.012154 | 0.012154 | 2.8e-10 | ok |
| tau2, verbal | 0.00257414 | 0.00257414 | 0.00257414 | 1.1e-11 | ok |
| rho (correlation of the true effects) | -1 | -1 | -1 | 9.0e-15 | ok |
| QE | 72.163 | 72.163 | 72.163 | 2.8e-14 | ok |
| p value of QE | 0.253174 | 0.253174 | 0.253174 | 5.6e-17 | ok |
| QM | 18.1285 | 18.1285 | 18.1285 | 2.9e-08 | ok |
| p value of QM | 0.00011573 | 0.00011573 | 0.00011573 | 1.7e-12 | ok |
| Log-likelihood (REML) | 5.83954 | 5.83954 | 5.83954 | 3.7e-13 | ok |
| AIC | -1.67907 | -1.67907 | -1.67907 | 7.4e-13 | ok |

### Math minus verbal (anova with X = [1, -1])

| Math minus verbal (anova with X = [1, -1]) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Difference | 0.0211123 | 0.0211123 | 0.0211123 | 2.4e-11 | ok |
| Standard error | 0.0487792 | 0.0487792 | 0.0487792 | 1.7e-10 | ok |
| z value | 0.432815 | 0.432815 | 0.432815 | 2.0e-09 | ok |
| p value | 0.665149 | 0.665149 | 0.665149 | 1.5e-09 | ok |
| QM | 0.187328 | 0.187328 | 0.187328 | 1.8e-09 | ok |

### Model with log hours (65 rows)

The two rows with missing hours are dropped by all three languages (each gives the same warning), so this model uses 65 rows from 46 studies.

| Model with log hours (65 rows) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Math at 20 hours: estimate | 0.174158 | 0.174158 | 0.174158 | 1.1e-10 | ok |
| Math at 20 hours: standard error | 0.0484639 | 0.0484639 | 0.0484639 | 6.9e-11 | ok |
| Math at 20 hours: z value | 3.59355 | 3.59355 | 3.59355 | 2.9e-09 | ok |
| Math at 20 hours: p value | 0.000326201 | 0.000326201 | 0.000326201 | 3.7e-12 | ok |
| Math at 20 hours: CI lower | 0.0791701 | 0.0791701 | 0.0791701 | 3.0e-11 | ok |
| Math at 20 hours: CI upper | 0.269145 | 0.269145 | 0.269145 | 2.4e-10 | ok |
| Verbal at 20 hours: estimate | 0.130722 | 0.130722 | 0.130722 | 2.0e-11 | ok |
| Verbal at 20 hours: standard error | 0.0349958 | 0.0349958 | 0.0349958 | 8.0e-12 | ok |
| Verbal at 20 hours: z value | 3.73537 | 3.73537 | 3.73537 | 1.4e-09 | ok |
| Verbal at 20 hours: p value | 0.000187437 | 0.000187437 | 0.000187437 | 1.1e-12 | ok |
| Verbal at 20 hours: CI lower | 0.0621319 | 0.0621319 | 0.0621319 | 3.6e-11 | ok |
| Verbal at 20 hours: CI upper | 0.199313 | 0.199313 | 0.199313 | 4.4e-12 | ok |
| Math slope: estimate | 0.16942 | 0.16942 | 0.16942 | 1.5e-10 | ok |
| Math slope: standard error | 0.0725434 | 0.0725434 | 0.0725434 | 7.7e-11 | ok |
| Math slope: z value | 2.33542 | 2.33542 | 2.33542 | 4.2e-10 | ok |
| Math slope: p value | 0.0195213 | 0.0195213 | 0.0195213 | 2.2e-11 | ok |
| Math slope: CI lower | 0.0272372 | 0.0272372 | 0.0272372 | 6.9e-12 | ok |
| Math slope: CI upper | 0.311602 | 0.311602 | 0.311602 | 3.0e-10 | ok |
| Verbal slope: estimate | 0.0489989 | 0.0489989 | 0.0489989 | 5.2e-11 | ok |
| Verbal slope: standard error | 0.0458727 | 0.0458727 | 0.0458727 | 9.1e-12 | ok |
| Verbal slope: z value | 1.06815 | 1.06815 | 1.06815 | 1.3e-09 | ok |
| Verbal slope: p value | 0.285454 | 0.285454 | 0.285454 | 6.0e-10 | ok |
| Verbal slope: CI lower | -0.04091 | -0.04091 | -0.04091 | 6.9e-11 | ok |
| Verbal slope: CI upper | 0.138908 | 0.138908 | 0.138908 | 3.4e-11 | ok |
| tau2, math | 0.015217 | 0.015217 | 0.015217 | 1.0e-10 | ok |
| tau2, verbal | 0.00139313 | 0.00139313 | 0.00139313 | 9.3e-12 | ok |
| rho (correlation of the true effects) | -1 | -1 | -1 | 8.9e-15 | ok |
| QE | 67.9575 | 67.9575 | 67.9575 | 1.4e-14 | ok |
| p value of QE | 0.252295 | 0.252295 | 0.252295 | 6.1e-16 | ok |
| QM | 23.6459 | 23.6459 | 23.6459 | 9.5e-09 | ok |
| p value of QM | 9.40486e-05 | 9.40486e-05 | 9.40486e-05 | 4.1e-13 | ok |
| Log-likelihood (REML) | 6.24242 | 6.24242 | 6.24242 | 1.8e-14 | ok |
| AIC | 1.51516 | 1.51516 | 1.51516 | 4.5e-14 | ok |
| QM for the two slopes (anova, btt = 3:4) | 5.79151 | 5.79151 | 5.79151 | 3.1e-10 | ok |
| p value for the two slopes | 0.0552573 | 0.0552573 | 0.0552573 | 8.6e-12 | ok |

### Predicted effect by hours of coaching

| Predicted effect by hours of coaching | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Math, 10 hours: prediction | 0.0567249 | 0.0567249 | 0.0567249 | 1.8e-12 | ok |
| Math, 10 hours: CI lower | -0.0567812 | -0.0567812 | -0.0567812 | 9.0e-11 | ok |
| Math, 10 hours: CI upper | 0.170231 | 0.170231 | 0.170231 | 9.4e-11 | ok |
| Math, 10 hours: prediction interval lower | -0.210369 | -0.210369 | -0.210369 | 7.6e-10 | ok |
| Math, 10 hours: prediction interval upper | 0.323818 | 0.323818 | 0.323818 | 7.7e-10 | ok |
| Math, 20 hours: prediction | 0.174158 | 0.174158 | 0.174158 | 1.1e-10 | ok |
| Math, 20 hours: CI lower | 0.0791701 | 0.0791701 | 0.0791701 | 3.0e-11 | ok |
| Math, 20 hours: CI upper | 0.269145 | 0.269145 | 0.269145 | 2.4e-10 | ok |
| Math, 20 hours: prediction interval lower | -0.0856075 | -0.0856075 | -0.0856075 | 6.9e-10 | ok |
| Math, 20 hours: prediction interval upper | 0.433923 | 0.433923 | 0.433923 | 9.0e-10 | ok |
| Math, 40 hours: prediction | 0.29159 | 0.29159 | 0.29159 | 2.1e-10 | ok |
| Math, 40 hours: CI lower | 0.134787 | 0.134787 | 0.134787 | 1.9e-11 | ok |
| Math, 40 hours: CI upper | 0.448393 | 0.448393 | 0.448393 | 4.4e-10 | ok |
| Math, 40 hours: prediction interval lower | 0.00341945 | 0.00341945 | 0.00341945 | 5.9e-10 | ok |
| Math, 40 hours: prediction interval upper | 0.579761 | 0.579761 | 0.579761 | 1.0e-09 | ok |
| Verbal, 10 hours: prediction | 0.096759 | 0.096759 | 0.096759 | 1.6e-11 | ok |
| Verbal, 10 hours: CI lower | 0.0189687 | 0.0189687 | 0.0189687 | 5.2e-12 | ok |
| Verbal, 10 hours: CI upper | 0.174549 | 0.174549 | 0.174549 | 2.6e-11 | ok |
| Verbal, 10 hours: prediction interval lower | -0.0100256 | -0.0100256 | -0.0100256 | 1.6e-10 | ok |
| Verbal, 10 hours: prediction interval upper | 0.203544 | 0.203544 | 0.203544 | 1.9e-10 | ok |
| Verbal, 20 hours: prediction | 0.130722 | 0.130722 | 0.130722 | 2.0e-11 | ok |
| Verbal, 20 hours: CI lower | 0.0621319 | 0.0621319 | 0.0621319 | 3.6e-11 | ok |
| Verbal, 20 hours: CI upper | 0.199313 | 0.199313 | 0.199313 | 4.4e-12 | ok |
| Verbal, 20 hours: prediction interval lower | 0.0304414 | 0.0304414 | 0.0304414 | 2.1e-10 | ok |
| Verbal, 20 hours: prediction interval upper | 0.231004 | 0.231004 | 0.231004 | 1.7e-10 | ok |
| Verbal, 40 hours: prediction | 0.164686 | 0.164686 | 0.164686 | 5.6e-11 | ok |
| Verbal, 40 hours: CI lower | 0.059208 | 0.059208 | 0.059208 | 8.3e-11 | ok |
| Verbal, 40 hours: CI upper | 0.270164 | 0.270164 | 0.270164 | 2.9e-11 | ok |
| Verbal, 40 hours: prediction interval lower | 0.0363223 | 0.0363223 | 0.0363223 | 2.2e-10 | ok |
| Verbal, 40 hours: prediction interval upper | 0.293049 | 0.293049 | 0.293049 | 1.1e-10 | ok |

### Correlation of the true effects fixed at 0

| Correlation of the true effects fixed at 0 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Math: estimate | 0.13973 | 0.13973 | 0.13973 | 2.9e-12 | ok |
| Math: standard error | 0.0475868 | 0.0475868 | 0.0475868 | 1.9e-11 | ok |
| Math: z value | 2.93632 | 2.93632 | 2.93632 | 1.2e-09 | ok |
| Math: p value | 0.00332129 | 0.00332129 | 0.00332129 | 1.3e-11 | ok |
| Math: CI lower | 0.0464618 | 0.0464618 | 0.0464618 | 4.0e-11 | ok |
| Math: CI upper | 0.232999 | 0.232999 | 0.232999 | 3.4e-11 | ok |
| Verbal: estimate | 0.118757 | 0.118757 | 0.118757 | 1.2e-12 | ok |
| Verbal: standard error | 0.0317444 | 0.0317444 | 0.0317444 | 3.5e-13 | ok |
| Verbal: z value | 3.74104 | 3.74104 | 3.74104 | 7.9e-11 | ok |
| Verbal: p value | 0.000183259 | 0.000183259 | 0.000183259 | 5.7e-14 | ok |
| Verbal: CI lower | 0.0565393 | 0.0565393 | 0.0565393 | 1.9e-12 | ok |
| Verbal: CI upper | 0.180975 | 0.180975 | 0.180975 | 5.0e-13 | ok |
| tau2, math | 0.0206443 | 0.0206443 | 0.0206443 | 3.9e-11 | ok |
| tau2, verbal | 3.17345e-13 | 3.17131e-13 | 3.17278e-13 | 2.1e-16 | ok |
| rho (correlation of the true effects) | 0 | 0 | 0 | 0 | ok |
| Log-likelihood (REML) | 4.98466 | 4.98466 | 4.98466 | 1.2e-14 | ok |
| Likelihood ratio statistic against the unstructured model | 1.70975 | 1.70975 | 1.70975 | 7.6e-13 | ok |
| p value | 0.191018 | 0.191018 | 0.191018 | 9.8e-14 | ok |

### Sensitivity to the assumed sampling correlation

| Sensitivity to the assumed sampling correlation | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rho = 0.30: estimate, math | 0.132941 | 0.132941 | 0.132941 | 1.1e-11 | ok |
| rho = 0.30: standard error, math | 0.0388598 | 0.0388598 | 0.0388598 | 2.8e-11 | ok |
| rho = 0.30: tau2, math | 0.00395224 | 0.00395224 | 0.00395224 | 3.2e-11 | ok |
| rho = 0.30: estimate, verbal | 0.118149 | 0.118149 | 0.118149 | 6.9e-12 | ok |
| rho = 0.30: standard error, verbal | 0.0328691 | 0.0328691 | 0.0328691 | 7.4e-12 | ok |
| rho = 0.30: tau2, verbal | 0.000792199 | 0.000792199 | 0.000792199 | 8.8e-12 | ok |
| rho = 0.66: estimate, math | 0.13787 | 0.13787 | 0.13787 | 1.4e-11 | ok |
| rho = 0.66: standard error, math | 0.0433787 | 0.0433787 | 0.0433787 | 1.6e-10 | ok |
| rho = 0.66: tau2, math | 0.012154 | 0.012154 | 0.012154 | 2.8e-10 | ok |
| rho = 0.66: estimate, verbal | 0.116758 | 0.116758 | 0.116758 | 1.1e-11 | ok |
| rho = 0.66: standard error, verbal | 0.0337425 | 0.0337425 | 0.0337425 | 6.7e-12 | ok |
| rho = 0.66: tau2, verbal | 0.00257414 | 0.00257414 | 0.00257414 | 1.1e-11 | ok |
| rho = 0.90: estimate, math | 0.142012 | 0.142012 | 0.142012 | 5.1e-12 | ok |
| rho = 0.90: standard error, math | 0.045916 | 0.045916 | 0.045916 | 6.7e-12 | ok |
| rho = 0.90: tau2, math | 0.0210171 | 0.0210171 | 0.0210171 | 1.6e-11 | ok |
| rho = 0.90: estimate, verbal | 0.115378 | 0.115378 | 0.115378 | 1.4e-12 | ok |
| rho = 0.90: standard error, verbal | 0.0340481 | 0.0340481 | 0.0340481 | 5.2e-12 | ok |
| rho = 0.90: tau2, verbal | 0.00399695 | 0.00399695 | 0.00399695 | 9.6e-12 | ok |

### Figure

Each panel is drawn with the plotting tools of its own language (base graphics in R, matplotlib in Python, CairoMakie in Julia): the observed effects
against the hours of coaching, with larger symbols for more precise estimates, and the fitted line with its 95% confidence band for each outcome from the model with log hours.

**R**

![Coaching effect against hours of coaching for the two outcomes, R](fig_kalaian1996_R.png)

**Python**

![Coaching effect against hours of coaching for the two outcomes, Python](fig_kalaian1996_Python.png)

**Julia**

![Coaching effect against hours of coaching for the two outcomes, Julia](fig_kalaian1996_Julia.png)

## Compared with R

The tables above set the R value beside the Python and Julia value for 132 quantities. The largest absolute difference from R in any of them is 2.9e-08;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

The variance components come from a numerical optimiser and, in this example, the correlation of the true effects ends on the boundary of its range (-1).
A boundary solution is the hardest case for agreement, and the three languages still land on the same values: the largest differences are in the test statistics (z and QM),
which divide by standard errors that depend on the variance components.

## How to read it

- **Both outcomes benefit a little.** Coaching raises the math score by about 0.14 and the verbal score by about 0.12 standard deviations on average. Both intervals exclude zero, and the difference between the two (0.021, p = 0.67) is well within chance.
- **There is little heterogeneity to model.** The residual Q test is not significant (QE = 72.2 on 65 degrees of freedom, p = 0.25) and the two between-study variances are small (0.0122 and 0.0026).
- **The correlation of -1 is not a finding.** With small variances and only 20 studies that report both outcomes, the correlation of the true effects is barely identified and the estimate runs to the edge of its range. Fixing it at 0 changes the log-likelihood by less than one unit (likelihood ratio statistic 1.71, p = 0.19), and the two average effects stay close (0.140 and 0.119). Report the means, not the correlation. Note that the test is only a rough guide here, because the fitted value lies on the boundary.
- **Longer coaching goes with larger math effects.** Doubling the hours raises the expected math effect by 0.117 (slope 0.169 per unit of log hours, p = 0.020); for verbal the slope is 0.049 (p = 0.29). The joint test of the two slopes gives p = 0.055. Hours were not assigned at random to studies, so this is an association between studies, not the effect of adding hours.
- **The assumed sampling correlation matters little for the means.** Moving it from 0.3 to 0.9 changes the math estimate from 0.133 to 0.142 and the verbal estimate from 0.118 to 0.115. The variance components move more (0.0040 to 0.0210 for math), which is one more reason not to lean on them.
- **Why not two separate meta-analyses?** Separate analyses would ignore that 20 studies contribute to both and would treat their two estimates as independent. The bivariate model keeps the dependence in `V` and lets a study with one outcome inform the other mean through the covariance of the true effects.
- **Prediction intervals.** Because the between-study variance differs by outcome, `predict` needs to be told which variance belongs to each row: `tau2.levels` in R, `tau2_levels` in Python and Julia. Without it the prediction interval comes back missing in all three languages (tested). At 20 hours the interval for math runs from -0.09 to 0.43 and the one for verbal from 0.03 to 0.23: a new study could plausibly show no math benefit at all.
- **Not yet available.** Nothing needed for this page was missing: every call used here works in R, Python and Julia.

Inspired by the worked analyses on the metafor project site (https://www.metafor-project.org/doku.php/analyses) and by the example that accompanies this data set in the metadat package; see the originals for the R version. The code, text and figures on this page were written for this project.
