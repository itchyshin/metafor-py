# Estimators of between-study variance, Knapp-Hartung and robust inference

## Description

A random-effects meta-analysis needs an estimate of the between-study variance tau^2, and the choice of estimator changes the pooled effect and its standard error.
This page puts five estimators side by side on one data set, the 19 teacher-expectancy experiments in `dat.raudenbush1985` (standardised mean differences `yi`,
sampling variances `vi`, and the weeks of prior contact `weeks`), and then looks at three ways to test the effect of a moderator: the usual z-test,
the Knapp-Hartung adjustment (a t- or F-test with an adjusted variance) and cluster-robust (sandwich) standard errors. It finishes with prediction intervals
and BLUPs. The same code runs in R metafor 5.3-4, metafor for Python and metafor for Julia; all numbers come from running it in all three.

The page is an original write-up, inspired by the treatment of these data in the metafor project's worked examples (see the credit line at the end). A companion page covers the
REML fit, predictions and plot in more detail.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and give each study its own cluster id (one row per study).
2. Fit the intercept-only model with five estimators: EE (equal effects, no tau^2), DL (DerSimonian-Laird), HE (Hedges), ML and REML.
3. Regress the effect on `weeks` with REML and compare the z-test, the Knapp-Hartung test (`test = "knha"`) and the sandwich estimator from `robust`.
4. Predict the average effect at 0, 4, 10 and 20 weeks from the Knapp-Hartung model.
5. Compute BLUPs for the first three studies from the DerSimonian-Laird model.
6. Compare the numbers across languages.

### R

```r
# Teacher expectancy data (19 studies): estimators of tau^2, Knapp-Hartung test, robust inference, prediction
library(metafor)

dat <- dat.raudenbush1985   # yi, vi, weeks of prior contact
dat$study <- seq_len(nrow(dat))   # one row per study: use the row number as the cluster id

# Intercept-only models with five estimators: equal-effects (no tau^2), DerSimonian-Laird, Hedges, maximum likelihood, REML
methods <- c("EE", "DL", "HE", "ML", "REML")
fits <- lapply(methods, function(m) rma(yi, vi, data = dat, method = m))
names(fits) <- methods
sapply(fits, function(f) c(estimate = f$beta[1], se = f$se, tau2 = f$tau2))

# Meta-regression on weeks (REML): the usual z-test and the Knapp-Hartung adjustment
fit_z  <- rma(yi, vi, mods = ~ weeks, data = dat, method = "REML")
fit_kh <- rma(yi, vi, mods = ~ weeks, data = dat, method = "REML", test = "knha")
fit_kh

# The same model with sandwich standard errors, clusters = studies
fit_rob <- robust(fit_z, cluster = dat$study)
fit_rob

# Prediction intervals at 0, 4, 10 and 20 weeks, with the Knapp-Hartung model (t-based)
pr <- predict(fit_kh, newmods = c(0, 4, 10, 20))
pr

# BLUPs of the first three studies under the DerSimonian-Laird model
head(blup(fits[["DL"]]), 3)
```

### Python

```python
# Teacher expectancy data (19 studies): estimators of tau^2, Knapp-Hartung test, robust inference, prediction
import numpy as np
import metadat
import metafor as mf

d = metadat.load("dat.raudenbush1985")   # dict of arrays: yi, vi, weeks of prior contact
yi, vi = d["yi"], d["vi"]
weeks = np.asarray(d["weeks"], dtype=float)
study = np.arange(1, len(yi) + 1)        # one row per study: use the row number as the cluster id

# Intercept-only models with five estimators: equal-effects (no tau^2), DerSimonian-Laird, Hedges, maximum likelihood, REML
methods = ["EE", "DL", "HE", "ML", "REML"]
fits = {m: mf.rma(yi, vi, method=m) for m in methods}
for m, f in fits.items():
    print(m, f.beta, f.se, f.tau2)

# Meta-regression on weeks (REML): the usual z-test and the Knapp-Hartung adjustment
fit_z = mf.rma(yi, vi, mods=weeks, method="REML")
fit_kh = mf.rma(yi, vi, mods=weeks, method="REML", test="knha")
print(fit_kh.beta, fit_kh.se, fit_kh.pval)

# The same model with sandwich standard errors, clusters = studies
fit_rob = mf.robust(fit_z, cluster=study)
print(fit_rob.beta, fit_rob.se, fit_rob.pval)

# Prediction intervals at 0, 4, 10 and 20 weeks, with the Knapp-Hartung model (t-based)
pr = mf.predict(fit_kh, newmods=np.array([[0.0], [4.0], [10.0], [20.0]]))
print(pr.pred, pr.pi_lb, pr.pi_ub)

# BLUPs of the first three studies under the DerSimonian-Laird model
bl = mf.blup(fits["DL"])
print(bl.pred[:3])
```

### Julia

```julia
# Teacher expectancy data (19 studies): estimators of tau^2, Knapp-Hartung test, robust inference, prediction
using Metafor, Metadat

d = Metadat.dat_raudenbush1985()   # named tuple: yi, vi, weeks of prior contact
weeks = Float64.(d.weeks)
study = collect(1:length(d.yi))    # one row per study: use the row number as the cluster id

# Intercept-only models with five estimators: equal-effects (no tau^2), DerSimonian-Laird, Hedges, maximum likelihood, REML
methods = ["EE", "DL", "HE", "ML", "REML"]
fits = Dict(m => rma(d.yi, d.vi; method = m) for m in methods)
for m in methods
    f = fits[m]
    println(m, " ", f.beta, " ", f.se, " ", f.tau2)
end

# Meta-regression on weeks (REML): the usual z-test and the Knapp-Hartung adjustment
fit_z = rma(d.yi, d.vi; mods = weeks, method = "REML")
fit_kh = rma(d.yi, d.vi; mods = weeks, method = "REML", test = "knha")
println(fit_kh.beta, " ", fit_kh.se, " ", fit_kh.pval)

# The same model with sandwich standard errors, clusters = studies
fit_rob = robust(fit_z; cluster = study)
println(fit_rob.beta, " ", fit_rob.se, " ", fit_rob.pval)

# Prediction intervals at 0, 4, 10 and 20 weeks, with the Knapp-Hartung model (t-based)
pr = predict(fit_kh; newmods = [0.0, 4.0, 10.0, 20.0])
println(pr.pred, " ", pr.pi_lb, " ", pr.pi_ub)

# BLUPs of the first three studies under the DerSimonian-Laird model
bl = blup(fits["DL"])
println(bl.pred[1:3])
```

The snippets run on their own once the packages are installed. The scripts that produced the saved results (`raudenbush2009.R`, `raudenbush2009.py`, `raudenbush2009.jl`) run these snippets and also write the numbers to the results files.
The Python and Julia calls take the moderator as a plain numeric vector (no R formula); a single moderator does not need one.

## Results

R 5.3-4 values first; the tables after that set R, Python and Julia side by side.

| Estimator | pooled effect | SE | tau^2 |
|---|---|---|---|
| EE | 0.0604 | 0.0365 | 0.0000 |
| DL | 0.0893 | 0.0558 | 0.0259 |
| HE | 0.1143 | 0.0792 | 0.0804 |
| ML | 0.0777 | 0.0475 | 0.0126 |
| REML | 0.0837 | 0.0516 | 0.0188 |

### Estimators of tau^2, intercept-only model

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| EE: estimate | 0.0603656 | 0.0603656 | 0.0603656 | 1.4e-17 | ok |
| EE: SE | 0.0364679 | 0.0364679 | 0.0364679 | 3.5e-17 | ok |
| EE: p value | 0.0978618 | 0.0978618 | 0.0978618 | 2.1e-16 | ok |
| EE: CI lower | -0.0111101 | -0.0111101 | -0.0111101 | 2.3e-16 | ok |
| EE: CI upper | 0.131841 | 0.131841 | 0.131841 | 1.7e-16 | ok |
| EE: tau^2 | 0 | 0 | 0 | 0 | ok |
| EE: I^2 (%) | 49.7621 | 49.7621 | 49.7621 | 2.8e-14 | ok |
| DL: estimate | 0.0893221 | 0.0893221 | 0.0893221 | 5.6e-17 | ok |
| DL: SE | 0.0557939 | 0.0557939 | 0.0557939 | 6.9e-18 | ok |
| DL: p value | 0.109393 | 0.109393 | 0.109393 | 3.2e-16 | ok |
| DL: CI lower | -0.020032 | -0.020032 | -0.020032 | 2.6e-16 | ok |
| DL: CI upper | 0.198676 | 0.198676 | 0.198676 | 3.9e-16 | ok |
| DL: tau^2 | 0.0259037 | 0.0259037 | 0.0259037 | 3.5e-18 | ok |
| DL: I^2 (%) | 49.7621 | 49.7621 | 49.7621 | 3.6e-14 | ok |
| HE: estimate | 0.114318 | 0.114318 | 0.114318 | 4.6e-16 | ok |
| HE: SE | 0.0792138 | 0.0792138 | 0.0792138 | 1.4e-17 | ok |
| HE: p value | 0.148977 | 0.148977 | 0.148977 | 3.3e-16 | ok |
| HE: CI lower | -0.0409384 | -0.0409384 | -0.0409384 | 4.2e-16 | ok |
| HE: CI upper | 0.269574 | 0.269574 | 0.269574 | 6.1e-16 | ok |
| HE: tau^2 | 0.0803702 | 0.0803702 | 0.0803702 | 2.8e-17 | ok |
| HE: I^2 (%) | 75.4497 | 75.4497 | 75.4497 | 0 | ok |
| ML: estimate | 0.0777472 | 0.0777472 | 0.0777472 | 2.8e-17 | ok |
| ML: SE | 0.0474983 | 0.0474983 | 0.0474983 | 4.2e-17 | ok |
| ML: p value | 0.101663 | 0.101663 | 0.101663 | 2.8e-16 | ok |
| ML: CI lower | -0.0153477 | -0.0153477 | -0.0153477 | 2.7e-16 | ok |
| ML: CI upper | 0.170842 | 0.170842 | 0.170842 | 2.2e-16 | ok |
| ML: tau^2 | 0.0125621 | 0.0125621 | 0.0125621 | 8.7e-18 | ok |
| ML: I^2 (%) | 32.4489 | 32.4489 | 32.4489 | 5.7e-14 | ok |
| REML: estimate | 0.0837082 | 0.0837082 | 0.0837082 | 1.4e-17 | ok |
| REML: SE | 0.0516457 | 0.0516457 | 0.0516457 | 2.1e-17 | ok |
| REML: p value | 0.105057 | 0.105057 | 0.105057 | 3.5e-16 | ok |
| REML: CI lower | -0.0175154 | -0.0175154 | -0.0175154 | 2.7e-16 | ok |
| REML: CI upper | 0.184932 | 0.184932 | 0.184932 | 3.6e-16 | ok |
| REML: tau^2 | 0.0188263 | 0.0188263 | 0.0188263 | 1.7e-17 | ok |
| REML: I^2 (%) | 41.8571 | 41.8571 | 41.8571 | 1.4e-14 | ok |

### Slope on weeks: z-test, Knapp-Hartung and sandwich

For the Knapp-Hartung and sandwich models the "test statistic" is a t value (the p value comes from a t distribution with 17 degrees of freedom), and the moderator test is an F test.

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| z-test: intercept | 0.19416 | 0.19416 | 0.19416 | 2.2e-16 | ok |
| z-test: slope | -0.015743 | -0.015743 | -0.015743 | 2.8e-17 | ok |
| z-test: SE of slope | 0.00574492 | 0.00574492 | 0.00574492 | 1.7e-18 | ok |
| z-test: test statistic of slope | -2.74034 | -2.74034 | -2.74034 | 3.1e-15 | ok |
| z-test: p value of slope | 0.00613762 | 0.00613762 | 0.00613762 | 7.8e-18 | ok |
| z-test: slope CI lower | -0.0270029 | -0.0270029 | -0.0270029 | 2.1e-17 | ok |
| z-test: slope CI upper | -0.00448318 | -0.00448318 | -0.00448318 | 2.7e-17 | ok |
| z-test: p value of moderator test | 0.00613762 | 0.00613762 | 0.00613762 | 1.6e-17 | ok |
| Knapp-Hartung: intercept | 0.19416 | 0.19416 | 0.19416 | 2.2e-16 | ok |
| Knapp-Hartung: slope | -0.015743 | -0.015743 | -0.015743 | 2.8e-17 | ok |
| Knapp-Hartung: SE of slope | 0.00641267 | 0.00641267 | 0.00641267 | 0 | ok |
| Knapp-Hartung: test statistic of slope | -2.45499 | -2.45499 | -2.45499 | 3.1e-15 | ok |
| Knapp-Hartung: p value of slope | 0.0251564 | 0.0251564 | 0.0251564 | 7.6e-17 | ok |
| Knapp-Hartung: slope CI lower | -0.0292726 | -0.0292726 | -0.0292726 | 8.6e-16 | ok |
| Knapp-Hartung: slope CI upper | -0.00221348 | -0.00221348 | -0.00221348 | 8.7e-16 | ok |
| Knapp-Hartung: p value of moderator test | 0.0251564 | 0.0251564 | 0.0251564 | 9.4e-17 | ok |
| Sandwich (CR1): intercept | 0.19416 | 0.19416 | 0.19416 | 2.2e-16 | ok |
| Sandwich (CR1): slope | -0.015743 | -0.015743 | -0.015743 | 2.8e-17 | ok |
| Sandwich (CR1): SE of slope | 0.00545902 | 0.00545902 | 0.00545902 | 7.8e-18 | ok |
| Sandwich (CR1): test statistic of slope | -2.88385 | -2.88385 | -2.88385 | 5.8e-15 | ok |
| Sandwich (CR1): p value of slope | 0.0103092 | 0.0103092 | 0.0103092 | 2.4e-17 | ok |
| Sandwich (CR1): slope CI lower | -0.0272606 | -0.0272606 | -0.0272606 | 7.4e-16 | ok |
| Sandwich (CR1): slope CI upper | -0.00422549 | -0.00422549 | -0.00422549 | 7.4e-16 | ok |
| Sandwich (CR1): p value of moderator test | 0.0103092 | 0.0103092 | 0.0103092 | 4.2e-17 | ok |

### Predictions, Knapp-Hartung model

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| 0 weeks: predicted effect | 0.19416 | 0.19416 | 0.19416 | 2.2e-16 | ok |
| 0 weeks: SE | 0.0707131 | 0.0707131 | 0.0707131 | 8.3e-17 | ok |
| 0 weeks: CI lower | 0.0449684 | 0.0449684 | 0.0449684 | 9.6e-15 | ok |
| 0 weeks: CI upper | 0.343352 | 0.343352 | 0.343352 | 9.3e-15 | ok |
| 0 weeks: PI lower | -0.0741841 | -0.0741841 | -0.0741841 | 1.7e-14 | ok |
| 0 weeks: PI upper | 0.462504 | 0.462504 | 0.462504 | 1.7e-14 | ok |
| 4 weeks: predicted effect | 0.131188 | 0.131188 | 0.131188 | 4.7e-16 | ok |
| 4 weeks: SE | 0.0565208 | 0.0565208 | 0.0565208 | 6.9e-17 | ok |
| 4 weeks: CI lower | 0.0119396 | 0.0119396 | 0.0119396 | 7.7e-15 | ok |
| 4 weeks: CI upper | 0.250436 | 0.250436 | 0.250436 | 7.5e-15 | ok |
| 4 weeks: PI lower | -0.121736 | -0.121736 | -0.121736 | 1.6e-14 | ok |
| 4 weeks: PI upper | 0.384112 | 0.384112 | 0.384112 | 1.6e-14 | ok |
| 10 weeks: predicted effect | 0.0367299 | 0.0367299 | 0.0367299 | 3.5e-17 | ok |
| 10 weeks: SE | 0.0543443 | 0.0543443 | 0.0543443 | 4.9e-17 | ok |
| 10 weeks: CI lower | -0.0779266 | -0.0779266 | -0.0779266 | 7.4e-15 | ok |
| 10 weeks: CI upper | 0.151386 | 0.151386 | 0.151386 | 6.9e-15 | ok |
| 10 weeks: PI lower | -0.214062 | -0.214062 | -0.214062 | 1.6e-14 | ok |
| 10 weeks: PI upper | 0.287522 | 0.287522 | 0.287522 | 1.6e-14 | ok |
| 20 weeks: predicted effect | -0.1207 | -0.1207 | -0.1207 | 2.9e-16 | ok |
| 20 weeks: SE | 0.0955548 | 0.0955548 | 0.0955548 | 5.6e-17 | ok |
| 20 weeks: CI lower | -0.322303 | -0.322303 | -0.322303 | 1.3e-14 | ok |
| 20 weeks: CI upper | 0.0809027 | 0.0809027 | 0.0809027 | 1.3e-14 | ok |
| 20 weeks: PI lower | -0.421357 | -0.421357 | -0.421357 | 1.9e-14 | ok |
| 20 weeks: PI upper | 0.179956 | 0.179956 | 0.179956 | 1.9e-14 | ok |

### BLUPs under the DerSimonian-Laird model

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Study 1: BLUP | 0.0522974 | 0.0522974 | 0.0522974 | 3.5e-17 | ok |
| Study 1: SE | 0.100877 | 0.100877 | 0.100877 | 1.7e-16 | ok |
| Study 1: PI lower | -0.145418 | -0.145418 | -0.145418 | 8.9e-16 | ok |
| Study 1: PI upper | 0.250013 | 0.250013 | 0.250013 | 3.9e-16 | ok |
| Study 2: BLUP | 0.106051 | 0.106051 | 0.106051 | 2.5e-16 | ok |
| Study 2: SE | 0.111454 | 0.111454 | 0.111454 | 2.8e-17 | ok |
| Study 2: PI lower | -0.112396 | -0.112396 | -0.112396 | 3.7e-16 | ok |
| Study 2: PI upper | 0.324497 | 0.324497 | 0.324497 | 8.9e-16 | ok |
| Study 3: BLUP | -0.0210846 | -0.0210846 | -0.0210846 | 4.2e-17 | ok |
| Study 3: SE | 0.119455 | 0.119455 | 0.119455 | 3.6e-16 | ok |
| Study 3: PI lower | -0.255212 | -0.255212 | -0.255212 | 5.6e-16 | ok |
| Study 3: PI upper | 0.213043 | 0.213043 | 0.213043 | 3.1e-16 | ok |

### Not yet available

Nothing used on this page is missing in the Python or Julia copies. Options of `robust` not used here, such as the clubSandwich small-sample corrections, were not run.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 95 quantities. The largest absolute difference from R in any of them is 5.7e-14 (for: ML: I^2 (%)); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

tau^2 for DL, HE and EE is closed-form; ML and REML come from an iterative search, which is why their agreement is a little looser than that of closed-form quantities.

## How to read it

- **The estimator matters.** The pooled effect moves from 0.0604 (equal effects) to 0.1143 (Hedges) as tau^2 goes from 0 to 0.0804, because a larger tau^2 gives small studies relatively more weight.
  In these data the small studies have the larger effects, so the more tau^2 the estimator allows, the larger the pooled effect.
  This is a reason to name the estimator in any report and to check that conclusions survive a change of estimator.
- **Equal effects versus random effects.** With tau^2 = 0 the standard error (0.0365) is the smallest. The random-effects standard errors are larger (0.0516 for REML and 0.0792 for Hedges),
  which is the honest price for the heterogeneity that the Q test detects.
- **Knapp-Hartung.** For the slope on weeks, the z-test gives p = 0.0061 and Knapp-Hartung gives p = 0.0252. The adjustment widens the interval (the slope CI is -0.0293 to -0.0022 instead of -0.0270 to -0.0045) because it
  uses a t distribution and a variance estimate that accounts for the uncertainty in tau^2. With 19 studies this is the more cautious choice.
- **Sandwich standard errors.** With one row per study, the sandwich estimator is heteroskedasticity-robust; it gives p = 0.0103. It guards against a wrong weighting model but is itself
  unreliable with few clusters, so treat it as a sensitivity check, not a replacement.
- **Prediction intervals.** The Knapp-Hartung prediction at 0 weeks is 0.1942 with a prediction interval of -0.0742 to 0.4625; at 20 weeks the interval is -0.4214 to 0.1800.
  Because of the t-based adjustment these are wider than the ones in the companion page.
- **BLUPs depend on the estimator too.** Under DL the BLUP of study 1 is 0.0523; its observed effect is 0.03. BLUPs shrink the observed effects toward the model average, more strongly when tau^2 is small.

## Credit

Inspired by the Raudenbush (2009) analysis on the metafor project site (https://www.metafor-project.org/doku.php/analyses:raudenbush2009); see the original for the R version. Text, code and the way the comparisons are organised on this page were written for this project.
