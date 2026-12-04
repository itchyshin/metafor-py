# Numbers checked against R: Comparing estimators of the between-study variance

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Comparing estimators of the between-study variance</p>
```

This page is for readers who want to see how closely the numbers of [Comparing estimators of the between-study variance](../../analyses/dersimonian2007.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Comparing estimators of the between-study variance](../../analyses/dersimonian2007.md)

```{raw} html
<p class="count-line" data-n="90" data-big="7.1e-14" data-bad="0"><strong>Values listed on this page: 90</strong> (Python beside R, in the tables below). Largest difference 7.1e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Nine estimators of the between-study variance, applied to ten invented trials
library(metafor)

# Invented data: effect estimate yi, sampling variance vi and sample size ni for each trial
dat <- data.frame(trial = 1:10,
                  yi = c(0.12, 0.35, -0.05, 0.48, 0.22, 0.61, 0.09, 0.30, 0.41, -0.12),
                  vi = c(0.020, 0.045, 0.012, 0.060, 0.030, 0.080, 0.015, 0.025, 0.050, 0.035),
                  ni = c(200, 90, 330, 70, 135, 50, 270, 160, 80, 115))

# One random-effects fit per estimator of tau^2 (GENQ needs weights; here the sample sizes)
methods <- c("DL", "HE", "HS", "SJ", "ML", "REML", "EB", "PM", "GENQ")
fits <- lapply(methods, function(m)
  if (m == "GENQ") rma(yi, vi, weights = ni, data = dat, method = m) else rma(yi, vi, data = dat, method = m))
names(fits) <- methods

# Between-study variance, pooled estimate and its standard error for each estimator
tab <- data.frame(method = methods,
                  tau2 = sapply(fits, function(f) f$tau2),
                  mu = sapply(fits, function(f) coef(f)),
                  se = sapply(fits, function(f) f$se))
tab
```

## Python beside R

### tau2 estimate

| tau2 estimate | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL (DerSimonian-Laird) | 0.0138178 | 0.0138178 | 5.2e-17 | ok |
| HE (Hedges) | 0.0172544 | 0.0172544 | 4.5e-17 | ok |
| HS (Hunter-Schmidt) | 0.00928028 | 0.00928028 | 1.4e-17 | ok |
| SJ (Sidik-Jonkman) | 0.0292509 | 0.0292509 | 6.9e-18 | ok |
| ML (maximum likelihood) | 0.0079746 | 0.0079746 | 1.0e-17 | ok |
| REML (restricted maximum likelihood) | 0.0126578 | 0.0126578 | 6.1e-17 | ok |
| EB (empirical Bayes) | 0.0148327 | 0.0148327 | 1.2e-17 | ok |
| PM (Paule-Mandel) | 0.0148341 | 0.0148341 | 3.1e-17 | ok |
| GENQ (generalised Q-statistic (weights = sample sizes)) | 0.0137679 | 0.0137679 | 4.3e-17 | ok |

### Pooled estimate

| Pooled estimate | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL | 0.176483 | 0.176483 | 4.2e-16 | ok |
| HE | 0.180655 | 0.180655 | 5.6e-17 | ok |
| HS | 0.169781 | 0.169781 | 2.5e-16 | ok |
| SJ | 0.191425 | 0.191425 | 8.3e-17 | ok |
| ML | 0.167521 | 0.167521 | 1.4e-16 | ok |
| REML | 0.174916 | 0.174916 | 1.4e-16 | ok |
| EB | 0.177784 | 0.177784 | 3.1e-16 | ok |
| PM | 0.177786 | 0.177786 | 2.8e-16 | ok |
| GENQ | 0.1494 | 0.1494 | 2.8e-17 | ok |

### Standard error of the pooled estimate

| Standard error of the pooled estimate | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL | 0.0660893 | 0.0660893 | 1.4e-17 | ok |
| HE | 0.0689815 | 0.0689815 | 1.4e-17 | ok |
| HS | 0.0619614 | 0.0619614 | 2.1e-17 | ok |
| SJ | 0.077977 | 0.077977 | 4.2e-17 | ok |
| ML | 0.060693 | 0.060693 | 1.4e-17 | ok |
| REML | 0.0650709 | 0.0650709 | 4.2e-17 | ok |
| EB | 0.066962 | 0.066962 | 5.6e-17 | ok |
| PM | 0.0669631 | 0.0669631 | 4.2e-17 | ok |
| GENQ | 0.0672281 | 0.0672281 | 2.8e-17 | ok |

### 95% confidence interval and test

| 95% confidence interval and test | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: CI lower | 0.0469503 | 0.0469503 | 6.2e-17 | ok |
| DL: CI upper | 0.306016 | 0.306016 | 5.0e-16 | ok |
| DL: z value | 2.67037 | 2.67037 | 8.9e-16 | ok |
| DL: p value | 0.00757674 | 0.00757674 | 1.7e-18 | ok |
| HE: CI lower | 0.0454536 | 0.0454536 | 8.3e-17 | ok |
| HE: CI upper | 0.315856 | 0.315856 | 1.7e-16 | ok |
| HE: z value | 2.61889 | 2.61889 | 1.3e-15 | ok |
| HE: p value | 0.00882169 | 0.00882169 | 1.7e-18 | ok |
| HS: CI lower | 0.0483384 | 0.0483384 | 2.8e-17 | ok |
| HS: CI upper | 0.291223 | 0.291223 | 2.2e-16 | ok |
| HS: z value | 2.7401 | 2.7401 | 4.0e-15 | ok |
| HS: p value | 0.00614203 | 0.00614203 | 5.2e-18 | ok |
| SJ: CI lower | 0.038593 | 0.038593 | 2.8e-17 | ok |
| SJ: CI upper | 0.344257 | 0.344257 | 2.2e-16 | ok |
| SJ: z value | 2.45489 | 2.45489 | 3.6e-15 | ok |
| SJ: p value | 0.0140927 | 0.0140927 | 1.7e-18 | ok |
| ML: CI lower | 0.048565 | 0.048565 | 1.4e-17 | ok |
| ML: CI upper | 0.286477 | 0.286477 | 3.9e-16 | ok |
| ML: z value | 2.76014 | 2.76014 | 4.0e-15 | ok |
| ML: p value | 0.00577771 | 0.00577771 | 2.9e-17 | ok |
| REML: CI lower | 0.0473793 | 0.0473793 | 2.1e-17 | ok |
| REML: CI upper | 0.302452 | 0.302452 | 2.8e-16 | ok |
| REML: z value | 2.68808 | 2.68808 | 3.6e-15 | ok |
| REML: p value | 0.00718636 | 0.00718636 | 8.7e-19 | ok |
| EB: CI lower | 0.0465409 | 0.0465409 | 1.4e-17 | ok |
| EB: CI upper | 0.309027 | 0.309027 | 6.1e-16 | ok |
| EB: z value | 2.655 | 2.655 | 2.2e-15 | ok |
| EB: p value | 0.00793087 | 0.00793087 | 1.4e-17 | ok |
| PM: CI lower | 0.0465403 | 0.0465403 | 4.2e-17 | ok |
| PM: CI upper | 0.309031 | 0.309031 | 2.2e-16 | ok |
| PM: z value | 2.65498 | 2.65498 | 5.3e-15 | ok |
| PM: p value | 0.00793136 | 0.00793136 | 3.5e-18 | ok |
| GENQ: CI lower | 0.0176354 | 0.0176354 | 8.3e-17 | ok |
| GENQ: CI upper | 0.281165 | 0.281165 | 5.6e-16 | ok |
| GENQ: z value | 2.22229 | 2.22229 | 3.1e-15 | ok |
| GENQ: p value | 0.026264 | 0.026264 | 5.2e-17 | ok |

### Heterogeneity statistics

| Heterogeneity statistics | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: I2 | 33.1564 | 33.1564 | 4.3e-14 | ok |
| DL: H2 | 1.49603 | 1.49603 | 1.3e-15 | ok |
| DL: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| HE: I2 | 38.2486 | 38.2486 | 2.8e-14 | ok |
| HE: H2 | 1.6194 | 1.6194 | 8.9e-16 | ok |
| HE: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| HS: I2 | 24.9892 | 24.9892 | 7.1e-14 | ok |
| HS: H2 | 1.33314 | 1.33314 | 6.7e-16 | ok |
| HS: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| SJ: I2 | 51.2206 | 51.2206 | 5.0e-14 | ok |
| SJ: H2 | 2.05004 | 2.05004 | 4.4e-15 | ok |
| SJ: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| ML: I2 | 22.2559 | 22.2559 | 6.8e-14 | ok |
| ML: H2 | 1.28627 | 1.28627 | 4.4e-16 | ok |
| ML: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| REML: I2 | 31.2425 | 31.2425 | 4.3e-14 | ok |
| REML: H2 | 1.45439 | 1.45439 | 2.0e-15 | ok |
| REML: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| EB: I2 | 34.7455 | 34.7455 | 7.1e-15 | ok |
| EB: H2 | 1.53246 | 1.53246 | 2.4e-15 | ok |
| EB: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| PM: I2 | 34.7476 | 34.7476 | 7.1e-15 | ok |
| PM: H2 | 1.53251 | 1.53251 | 4.4e-15 | ok |
| PM: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |
| GENQ: I2 | 33.0763 | 33.0763 | 2.8e-14 | ok |
| GENQ: H2 | 1.49424 | 1.49424 | 4.2e-15 | ok |
| GENQ: Q | 13.4643 | 13.4643 | 1.1e-14 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![tau2 and pooled estimate by estimator, R](../../analyses/dersimonian2007_files/fig_dersimonian2007_R.png)

## Summary of the check

The tables above compare 90 quantities. The largest absolute difference from R in any of them is 7.1e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The largest difference in a tau2 estimate is 6.2e-17. The moment estimators (`DL`, `HE`, `HS`, `SJ`, `GENQ`) are closed-form calculations;
`ML`, `REML`, `EB` and `PM` are solved iteratively, so they agree to the convergence tolerance of the iteration rather than to rounding error.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
