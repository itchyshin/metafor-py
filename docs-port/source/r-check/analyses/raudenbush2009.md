# Numbers checked against R: Estimators of between-study variance, Knapp-Hartung and robust inference

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Estimators of between-study variance, Knapp-Hartung and robust inference</p>
```

This page is for readers who want to see how closely the numbers of [Estimators of between-study variance, Knapp-Hartung and robust inference](../../analyses/raudenbush2009.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Estimators of between-study variance, Knapp-Hartung and robust inference](../../analyses/raudenbush2009.md)

```{raw} html
<p class="count-line" data-n="94" data-big="4.3e-14" data-bad="0"><strong>Values listed on this page: 94</strong> (Python beside R, in the tables below). Largest difference 4.3e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Estimators of tau^2, intercept-only model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| EE: estimate | 0.0603656 | 0.0603656 | 6.9e-18 | ok |
| EE: SE | 0.0364679 | 0.0364679 | 3.5e-17 | ok |
| EE: p value | 0.0978618 | 0.0978618 | 2.1e-16 | ok |
| EE: CI lower | -0.0111101 | -0.0111101 | 4.5e-17 | ok |
| EE: CI upper | 0.131841 | 0.131841 | 1.7e-16 | ok |
| EE: tau^2 | 0 | 0 | 0 | ok |
| EE: I^2 (%) | 49.7621 | 49.7621 | 2.8e-14 | ok |
| DL: estimate | 0.0893221 | 0.0893221 | 4.2e-17 | ok |
| DL: SE | 0.0557939 | 0.0557939 | 6.9e-18 | ok |
| DL: p value | 0.109393 | 0.109393 | 3.2e-16 | ok |
| DL: CI lower | -0.020032 | -0.020032 | 2.4e-17 | ok |
| DL: CI upper | 0.198676 | 0.198676 | 3.9e-16 | ok |
| DL: tau^2 | 0.0259037 | 0.0259037 | 3.5e-18 | ok |
| DL: I^2 (%) | 49.7621 | 49.7621 | 3.6e-14 | ok |
| HE: estimate | 0.114318 | 0.114318 | 4.6e-16 | ok |
| HE: SE | 0.0792138 | 0.0792138 | 1.4e-17 | ok |
| HE: p value | 0.148977 | 0.148977 | 2.8e-16 | ok |
| HE: CI lower | -0.0409384 | -0.0409384 | 5.6e-17 | ok |
| HE: CI upper | 0.269574 | 0.269574 | 2.8e-16 | ok |
| HE: tau^2 | 0.0803702 | 0.0803702 | 2.8e-17 | ok |
| HE: I^2 (%) | 75.4497 | 75.4497 | 0 | ok |
| ML: estimate | 0.0777472 | 0.0777472 | 2.8e-17 | ok |
| ML: SE | 0.0474983 | 0.0474983 | 4.2e-17 | ok |
| ML: p value | 0.101663 | 0.101663 | ≤ 2.8e-16 | ok |
| ML: CI lower | -0.0153477 | -0.0153477 | 4.3e-17 | ok |
| ML: CI upper | 0.170842 | 0.170842 | 0 | ok |
| ML: tau^2 | 0.0125621 | 0.0125621 | 1.7e-18 | ok |
| ML: I^2 (%) | 32.4489 | 32.4489 | 4.3e-14 | ok |
| REML: estimate | 0.0837082 | 0.0837082 | 1.4e-17 | ok |
| REML: SE | 0.0516457 | 0.0516457 | 1.4e-17 | ok |
| REML: p value | 0.105057 | 0.105057 | 2.9e-16 | ok |
| REML: CI lower | -0.0175154 | -0.0175154 | 6.9e-18 | ok |
| REML: CI upper | 0.184932 | 0.184932 | 1.4e-16 | ok |
| REML: tau^2 | 0.0188263 | 0.0188263 | 0 | ok |
| REML: I^2 (%) | 41.8571 | 41.8571 | 1.4e-14 | ok |

### Slope on weeks: z-test, Knapp-Hartung and sandwich

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| z-test: intercept | 0.19416 | 0.19416 | 2.2e-16 | ok |
| z-test: slope | -0.015743 | -0.015743 | 2.4e-17 | ok |
| z-test: SE of slope | 0.00574492 | 0.00574492 | 8.7e-19 | ok |
| z-test: test statistic of slope | -2.74034 | -2.74034 | 3.1e-15 | ok |
| z-test: p value of slope | 0.00613762 | 0.00613762 | 7.8e-18 | ok |
| z-test: slope CI lower | -0.0270029 | -0.0270029 | 2.1e-17 | ok |
| z-test: slope CI upper | -0.00448318 | -0.00448318 | 8.7e-19 | ok |
| z-test: p value of moderator test | 0.00613762 | 0.00613762 | 9.5e-18 | ok |
| Knapp-Hartung: intercept | 0.19416 | 0.19416 | 2.2e-16 | ok |
| Knapp-Hartung: slope | -0.015743 | -0.015743 | 2.4e-17 | ok |
| Knapp-Hartung: SE of slope | 0.00641267 | 0.00641267 | 0 | ok |
| Knapp-Hartung: test statistic of slope | -2.45499 | -2.45499 | 3.1e-15 | ok |
| Knapp-Hartung: p value of slope | 0.0251564 | 0.0251564 | 6.9e-17 | ok |
| Knapp-Hartung: slope CI lower | -0.0292726 | -0.0292726 | 8.6e-16 | ok |
| Knapp-Hartung: slope CI upper | -0.00221348 | -0.00221348 | 8.7e-16 | ok |
| Knapp-Hartung: p value of moderator test | 0.0251564 | 0.0251564 | 4.5e-17 | ok |
| Sandwich (CR1): intercept | 0.19416 | 0.19416 | 2.2e-16 | ok |
| Sandwich (CR1): slope | -0.015743 | -0.015743 | 2.4e-17 | ok |
| Sandwich (CR1): SE of slope | 0.00545902 | 0.00545902 | 6.1e-18 | ok |
| Sandwich (CR1): test statistic of slope | -2.88385 | -2.88385 | 5.3e-15 | ok |
| Sandwich (CR1): p value of slope | 0.0103092 | 0.0103092 | 1.2e-17 | ok |
| Sandwich (CR1): slope CI lower | -0.0272606 | -0.0272606 | 7.4e-16 | ok |
| Sandwich (CR1): slope CI upper | -0.00422549 | -0.00422549 | 7.4e-16 | ok |
| Sandwich (CR1): p value of moderator test | 0.0103092 | 0.0103092 | 4.2e-17 | ok |

### Predictions, Knapp-Hartung model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 0 weeks: predicted effect | 0.19416 | 0.19416 | 2.2e-16 | ok |
| 0 weeks: SE | 0.0707131 | 0.0707131 | 8.3e-17 | ok |
| 0 weeks: CI lower | 0.0449684 | 0.0449684 | 9.6e-15 | ok |
| 0 weeks: CI upper | 0.343352 | 0.343352 | 9.3e-15 | ok |
| 0 weeks: PI lower | -0.0741841 | -0.0741841 | 1.7e-14 | ok |
| 0 weeks: PI upper | 0.462504 | 0.462504 | 1.7e-14 | ok |
| 4 weeks: predicted effect | 0.131188 | 0.131188 | 4.7e-16 | ok |
| 4 weeks: SE | 0.0565208 | 0.0565208 | 6.9e-17 | ok |
| 4 weeks: CI lower | 0.0119396 | 0.0119396 | 7.7e-15 | ok |
| 4 weeks: CI upper | 0.250436 | 0.250436 | 7.5e-15 | ok |
| 4 weeks: PI lower | -0.121736 | -0.121736 | 1.6e-14 | ok |
| 4 weeks: PI upper | 0.384112 | 0.384112 | 1.6e-14 | ok |
| 10 weeks: predicted effect | 0.0367299 | 0.0367299 | 3.5e-17 | ok |
| 10 weeks: SE | 0.0543443 | 0.0543443 | 2.8e-17 | ok |
| 10 weeks: CI lower | -0.0779266 | -0.0779266 | 7.4e-15 | ok |
| 10 weeks: CI upper | 0.151386 | 0.151386 | 6.9e-15 | ok |
| 10 weeks: PI lower | -0.214062 | -0.214062 | 1.6e-14 | ok |
| 10 weeks: PI upper | 0.287522 | 0.287522 | 1.6e-14 | ok |
| 20 weeks: predicted effect | -0.1207 | -0.1207 | 2.9e-16 | ok |
| 20 weeks: SE | 0.0955548 | 0.0955548 | 4.2e-17 | ok |
| 20 weeks: CI lower | -0.322303 | -0.322303 | 1.3e-14 | ok |
| 20 weeks: CI upper | 0.0809027 | 0.0809027 | 1.3e-14 | ok |
| 20 weeks: PI lower | -0.421357 | -0.421357 | 1.9e-14 | ok |
| 20 weeks: PI upper | 0.179956 | 0.179956 | 1.9e-14 | ok |

### BLUPs under the DerSimonian-Laird model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Study 1: BLUP | 0.0522974 | 0.0522974 | 3.5e-17 | ok |
| Study 1: SE | 0.100877 | 0.100877 | 1.7e-16 | ok |
| Study 1: PI lower | -0.145418 | -0.145418 | 4.2e-16 | ok |
| Study 1: PI upper | 0.250013 | 0.250013 | 5.6e-17 | ok |
| Study 2: BLUP | 0.106051 | 0.106051 | 2.4e-16 | ok |
| Study 2: SE | 0.111454 | 0.111454 | 2.8e-17 | ok |
| Study 2: PI lower | -0.112396 | -0.112396 | 1.1e-16 | ok |
| Study 2: PI upper | 0.324497 | 0.324497 | 3.9e-16 | ok |
| Study 3: BLUP | -0.0210846 | -0.0210846 | 4.2e-17 | ok |
| Study 3: SE | 0.119455 | 0.119455 | 3.6e-16 | ok |
| Study 3: PI lower | -0.255212 | -0.255212 | 5.6e-17 | ok |
| Study 3: PI upper | 0.213043 | 0.213043 | 2.5e-16 | ok |

## Summary of the check

*About the counts.* The tables on this page list 94 values. The text below may count saved quantities that are not all listed in a table (it names 95), so its numbers can differ from the 94 listed here.

The tables above set the R 5.3-4 value beside the Python value for 95 quantities. The largest absolute difference from R in any of them is 5.7e-14 (for: ML: I^2 (%)); no quantity differs by more than 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

tau^2 for DL, HE and EE is closed-form; ML and REML come from an iterative search, which is why their agreement is a little looser than that of closed-form quantities.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
