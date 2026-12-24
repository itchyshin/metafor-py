# Numbers checked against R: Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals</p>
```

This page is for readers who want to see how closely the numbers of [Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals](../../analyses/heterogeneity.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals](../../analyses/heterogeneity.md)

```{raw} html
<p class="count-line" data-n="98" data-big="3.6e-13" data-bad="0"><strong>Values listed on this page: 98</strong> (Python beside R, in the tables below). Largest difference 3.6e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
library(metafor)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee <- rma(yi, vi, data = dat, method = "EE")
ee

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res <- rma(yi, vi, data = dat, method = "REML")
res

# other estimators of tau^2, for comparison
dl <- rma(yi, vi, data = dat, method = "DL")
ml <- rma(yi, vi, data = dat, method = "ML")
pm <- rma(yi, vi, data = dat, method = "PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp <- confint(res)
ci_pl <- confint(res, type = "PL")
ci_qp
ci_pl

# I^2 by hand: tau^2 against the typical sampling variance
wi <- 1 / dat$vi
vt <- (res$k - 1) * sum(wi) / (sum(wi)^2 - sum(wi^2))
100 * res$tau2 / (res$tau2 + vt)

# 95% prediction interval for the true effect in a new trial
pred <- predict(res)
pred

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")
rg
confint(rg)
pred_lat <- predict(rg, newmods = c(20, 35, 50))
pred_lat
```

## Python beside R

### Q test

| Q test (equal-effects model) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Q | 152.233 | 152.233 | 2.6e-13 | ok |
| Degrees of freedom | 12 | 12 | 0 | ok |
| p value | 1.99676e-26 | 1.99676e-26 | 8.0e-41 | ok |

### Four estimators of tau^2

| Estimators of tau^2 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DerSimonian-Laird: tau^2 | 0.30876 | 0.30876 | 1.1e-16 | ok |
| DerSimonian-Laird: tau | 0.555662 | 0.555662 | 3.3e-16 | ok |
| DerSimonian-Laird: I^2 (%) | 92.1173 | 92.1173 | 4.3e-14 | ok |
| DerSimonian-Laird: H^2 | 12.6861 | 12.6861 | 3.9e-14 | ok |
| DerSimonian-Laird: standard error of tau^2 | 0.22987 | 0.22987 | 2.2e-16 | ok |
| DerSimonian-Laird: pooled log risk ratio | -0.714117 | -0.714117 | 2.2e-16 | ok |
| DerSimonian-Laird: standard error of the pooled log risk ratio | 0.178742 | 0.178742 | 8.3e-17 | ok |
| REML: tau^2 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| REML: tau | 0.559681 | 0.559681 | 3.3e-16 | ok |
| REML: I^2 (%) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| REML: H^2 | 12.8558 | 12.8558 | 3.7e-14 | ok |
| REML: standard error of tau^2 | 0.166426 | 0.166426 | 1.4e-16 | ok |
| REML: pooled log risk ratio | -0.714532 | -0.714532 | 1.1e-16 | ok |
| REML: standard error of the pooled log risk ratio | 0.179782 | 0.179782 | 4.4e-16 | ok |
| ML: tau^2 | 0.280028 | 0.280028 | 0 | ok |
| ML: tau | 0.529177 | 0.529177 | 3.3e-16 | ok |
| ML: I^2 (%) | 91.3783 | 91.3783 | 2.8e-14 | ok |
| ML: H^2 | 11.5986 | 11.5986 | 1.6e-14 | ok |
| ML: standard error of tau^2 | 0.144252 | 0.144252 | 2.5e-16 | ok |
| ML: pooled log risk ratio | -0.711199 | -0.711199 | 4.4e-16 | ok |
| ML: standard error of the pooled log risk ratio | 0.171897 | 0.171897 | 4.4e-16 | ok |
| Paule-Mandel: tau^2 | 0.318094 | 0.318094 | 5.6e-17 | ok |
| Paule-Mandel: tau | 0.563998 | 0.563998 | 3.3e-16 | ok |
| Paule-Mandel: I^2 (%) | 92.3309 | 92.3309 | 1.4e-14 | ok |
| Paule-Mandel: H^2 | 13.0393 | 13.0393 | 4.1e-14 | ok |
| Paule-Mandel: standard error of tau^2 | 0.173674 | 0.173674 | 8.3e-17 | ok |
| Paule-Mandel: pooled log risk ratio | -0.71497 | -0.71497 | 1.1e-16 | ok |
| Paule-Mandel: standard error of the pooled log risk ratio | 0.180898 | 0.180898 | 4.2e-16 | ok |

### Confidence intervals for tau^2, tau, I^2 and H^2

| Confidence intervals (REML fit; last eight rows from the DerSimonian-Laird fit) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Q-profile: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| Q-profile: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| Q-profile: tau lower | 0.34597 | 0.34597 | 7.8e-16 | ok |
| Q-profile: tau upper | 1.05427 | 1.05427 | 2.0e-15 | ok |
| Q-profile: I^2 (%) lower | 81.9177 | 81.9177 | 7.1e-14 | ok |
| Q-profile: I^2 (%) upper | 97.6781 | 97.6781 | 2.8e-14 | ok |
| Q-profile: H^2 lower | 5.53028 | 5.53028 | 8.0e-15 | ok |
| Q-profile: H^2 upper | 43.068 | 43.068 | 1.4e-14 | ok |
| Profile likelihood: tau^2 lower | 0.115239 | 0.115239 | 1.7e-16 | ok |
| Profile likelihood: tau^2 upper | 0.964666 | 0.964666 | 1.2e-15 | ok |
| Profile likelihood: tau lower | 0.339469 | 0.339469 | 3.3e-16 | ok |
| Profile likelihood: tau upper | 0.982174 | 0.982174 | 1.1e-16 | ok |
| Profile likelihood: I^2 (%) lower | 81.3489 | 81.3489 | 0 | ok |
| Profile likelihood: I^2 (%) upper | 97.3341 | 97.3341 | 1.4e-14 | ok |
| Profile likelihood: H^2 lower | 5.36163 | 5.36163 | 0 | ok |
| Profile likelihood: H^2 upper | 37.5111 | 37.5111 | 1.4e-14 | ok |
| Q-profile, DerSimonian-Laird fit: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| Q-profile, DerSimonian-Laird fit: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| Q-profile, DerSimonian-Laird fit: tau lower | 0.34597 | 0.34597 | 7.8e-16 | ok |
| Q-profile, DerSimonian-Laird fit: tau upper | 1.05427 | 1.05427 | 2.0e-15 | ok |
| Q-profile, DerSimonian-Laird fit: I^2 (%) lower | 81.9177 | 81.9177 | 7.1e-14 | ok |
| Q-profile, DerSimonian-Laird fit: I^2 (%) upper | 97.6781 | 97.6781 | 2.8e-14 | ok |
| Q-profile, DerSimonian-Laird fit: H^2 lower | 5.53028 | 5.53028 | 8.0e-15 | ok |
| Q-profile, DerSimonian-Laird fit: H^2 upper | 43.068 | 43.068 | 1.4e-14 | ok |

### I^2 by hand and the prediction interval

| I^2 and the prediction interval, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Typical sampling variance | 0.0264212 | 0.0264212 | 2.4e-17 | ok |
| I^2 by hand (%) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| H^2 by hand | 12.8558 | 12.8558 | 4.1e-14 | ok |
| Prediction interval by hand: lower | -1.86669 | -1.86669 | 1.3e-15 | ok |
| Prediction interval by hand: upper | 0.437628 | 0.437628 | 3.3e-16 | ok |
| predict: Pooled estimate | -0.714532 | -0.714532 | 1.1e-16 | ok |
| predict: Standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| predict: Confidence interval lower | -1.0669 | -1.0669 | 2.9e-15 | ok |
| predict: Confidence interval upper | -0.362167 | -0.362167 | 5.0e-16 | ok |
| predict: Prediction interval lower | -1.86669 | -1.86669 | 1.1e-15 | ok |
| predict: Prediction interval upper | 0.437628 | 0.437628 | 4.4e-16 | ok |

### Heterogeneity left after latitude

| Latitude as a moderator, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Residual Q (QE) | 30.7331 | 30.7331 | 1.7e-13 | ok |
| Degrees of freedom | 11 | 11 | 0 | ok |
| p value of QE | 0.00121429 | 0.00121429 | 5.1e-17 | ok |
| Test of moderators (QM) | 16.3571 | 16.3571 | 3.2e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 8.8e-20 | ok |
| tau^2 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| Standard error of tau^2 | 0.059051 | 0.059051 | 2.1e-17 | ok |
| tau | 0.276324 | 0.276324 | 4.4e-16 | ok |
| I^2 (%) | 68.3931 | 68.3931 | 2.8e-14 | ok |
| H^2 | 3.16387 | 3.16387 | 4.4e-15 | ok |
| R^2 (%) | 75.6245 | 75.6245 | 1.4e-14 | ok |
| Q-profile tau^2 lower | 0.0166878 | 0.0166878 | 2.2e-16 | ok |
| Q-profile tau^2 upper | 0.784864 | 0.784864 | 1.9e-15 | ok |
| Q-profile I^2 (%) lower | 32.108 | 32.108 | 3.6e-13 | ok |
| Q-profile I^2 (%) upper | 95.6976 | 95.6976 | 4.3e-14 | ok |
| Latitude 20: confidence interval lower | -0.59317 | -0.59317 | 7.8e-16 | ok |
| Latitude 20: confidence interval upper | -0.0679681 | -0.0679681 | 7.9e-16 | ok |
| Latitude 20: prediction interval lower | -0.93246 | -0.93246 | 8.9e-16 | ok |
| Latitude 20: prediction interval upper | 0.271322 | 0.271322 | 1.2e-15 | ok |
| Latitude 35: confidence interval lower | -0.982313 | -0.982313 | 7.8e-16 | ok |
| Latitude 35: confidence interval upper | -0.551875 | -0.551875 | 7.8e-16 | ok |
| Latitude 35: prediction interval lower | -1.34987 | -1.34987 | 2.9e-15 | ok |
| Latitude 35: prediction interval upper | -0.184314 | -0.184314 | 1.2e-15 | ok |
| Latitude 50: confidence interval lower | -1.54004 | -1.54004 | 5.6e-15 | ok |
| Latitude 50: confidence interval upper | -0.867193 | -0.867193 | 1.0e-15 | ok |
| Latitude 50: prediction interval lower | -1.84119 | -1.84119 | 4.7e-15 | ok |
| Latitude 50: prediction interval upper | -0.566049 | -0.566049 | 6.7e-16 | ok |

## Summary of the check

*About the counts.* The tables on this page list 98 values. The text below may count saved quantities that are not all listed in a table (it names 93), so its numbers can differ from the 98 listed here.

The tables above set the R 5.3-4 value beside the Python value for 93 quantities. The largest absolute difference from R
in any of them is 3.6e-13; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json` and `results_Python.json`. The largest difference per table:

| Table | Quantities | Python minus R | Check |
|---|---|---|---|
| Q test (equal-effects model) | 3 | 2.8e-13 | ok |
| Estimators of tau^2 | 28 | 5.7e-14 | ok |
| Confidence intervals (REML fit; last eight rows from the DerSimonian-Laird fit) | 24 | 8.5e-14 | ok |
| I^2 and the prediction interval, REML | 11 | 4.3e-14 | ok |
| Latitude as a moderator, REML | 27 | 3.6e-13 | ok |

For a very small value an absolute difference says little: the Q-test p value is about 2.0e-26, and its largest relative difference from R is 1e-14.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
