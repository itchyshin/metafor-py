# Numbers checked against R: Multivariate model with a given sampling covariance matrix

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Multivariate model with a given sampling covariance matrix</p>
```

This page is for readers who want to see how closely the numbers of [Multivariate model with a given sampling covariance matrix](../../analyses/multivariate.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Multivariate model with a given sampling covariance matrix](../../analyses/multivariate.md)

```{raw} html
<p class="count-line" data-n="62" data-big="8.0e-07" data-bad="0"><strong>Values listed on this page: 62</strong> (Python beside R, in the tables below). Largest difference 8.0e-07; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Multivariate model with a given sampling covariance matrix (5 trials, 2 outcomes each)
library(metafor)

dat <- dat.berkey1998

# V: one 2 x 2 block per trial (variances and covariance of AL and PD), zeros between trials
V <- bldiag(lapply(split(dat[, c("v1i", "v2i")], dat$trial), as.matrix))

# One coefficient per outcome; each outcome gets its own random effect, and the two may correlate
un_ml   <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")
un_reml <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat)

# Compound symmetry: the two between-trial variances are forced to be equal
cs_ml <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "CS", data = dat, method = "ML")
anova(un_ml, cs_ml)   # likelihood-ratio test of equal variances

# A separate year slope for each outcome (year centred at 1983)
dat$yearc_AL <- (dat$year - 1983) * (dat$outcome == "AL")
dat$yearc_PD <- (dat$year - 1983) * (dat$outcome == "PD")
un_ml_year <- rma.mv(yi, V, mods = ~ 0 + outcome + yearc_AL + yearc_PD, random = ~ outcome | trial,
                     struct = "UN", data = dat, method = "ML")

# V built from the variances alone, assuming a within-trial correlation of 0.5
V2 <- vcalc(vi, cluster = trial, obs = outcome, rho = 0.5, data = dat)
un_ml_vcalc <- rma.mv(yi, V2, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")

coef(un_ml)
```

## Python beside R

### Unstructured, ML

| Unstructured, ML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient: AL | -0.337938 | -0.337938 | 2.0e-09 | ok |
| Coefficient: PD | 0.344839 | 0.344839 | 6.4e-10 | ok |
| Standard error: AL | 0.0797632 | 0.0797631 | 3.4e-09 | ok |
| Standard error: PD | 0.0494598 | 0.0494598 | 7.8e-10 | ok |
| Between-trial variance, AL | 0.0261445 | 0.0261445 | 2.5e-09 | ok |
| Between-trial variance, PD | 0.007002 | 0.007002 | 3.6e-10 | ok |
| Correlation of random effects | 0.69923 | 0.69923 | 2.5e-08 | ok |
| Q statistic | 128.227 | 128.227 | 4.3e-13 | ok |
| Log-likelihood | 5.84066 | 5.84066 | 2.4e-14 | ok |
| AIC | -1.68131 | -1.68131 | 5.8e-14 | ok |
| BIC | -0.168388 | -0.168388 | 5.3e-14 | ok |

### Unstructured, REML

| Unstructured, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient: AL | -0.339215 | -0.339215 | 1.9e-09 | ok |
| Coefficient: PD | 0.353428 | 0.353428 | 3.3e-10 | ok |
| Standard error: AL | 0.0879051 | 0.0879051 | 1.4e-08 | ok |
| Standard error: PD | 0.0588486 | 0.0588486 | 4.0e-09 | ok |
| Between-trial variance, AL | 0.0326513 | 0.0326513 | 1.2e-08 | ok |
| Between-trial variance, PD | 0.011733 | 0.011733 | 2.3e-09 | ok |
| Correlation of random effects | 0.608799 | 0.608799 | 1.1e-07 | ok |
| Q statistic | 128.227 | 128.227 | 4.3e-13 | ok |
| Log-likelihood | 3.69177 | 3.69177 | 1.2e-13 | ok |
| AIC | 2.61646 | 2.61646 | 2.5e-13 | ok |
| BIC | 3.01367 | 3.01367 | 2.5e-13 | ok |

### Compound symmetry, ML

| Compound symmetry, ML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient: AL | -0.336807 | -0.336807 | 1.2e-11 | ok |
| Coefficient: PD | 0.360472 | 0.360472 | 1.6e-10 | ok |
| Standard error: AL | 0.0705928 | 0.0705928 | 3.9e-10 | ok |
| Standard error: PD | 0.0715904 | 0.0715904 | 3.7e-10 | ok |
| Between-trial variance (shared by AL and PD) | 0.0197396 | 0.0197396 | 2.6e-10 | ok |
| Correlation of random effects | 0.553061 | 0.553061 | 1.1e-10 | ok |
| Q statistic | 128.227 | 128.227 | 4.3e-13 | ok |
| Log-likelihood | 5.20556 | 5.20556 | 8.9e-16 | ok |
| AIC | -2.41111 | -2.41111 | 1.3e-15 | ok |
| BIC | -1.20077 | -1.20077 | 5.1e-15 | ok |

### Unstructured, ML, with a year slope for each outcome

| Unstructured, ML, with a year slope for each outcome | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient: AL | -0.335129 | -0.335129 | 9.5e-09 | ok |
| Coefficient: PD | 0.347899 | 0.347899 | 4.7e-09 | ok |
| Coefficient: AL year slope | -0.0108278 | -0.0108278 | 4.0e-09 | ok |
| Coefficient: PD year slope | 0.000974663 | 0.000974665 | 1.7e-09 | ok |
| Standard error: AL | 0.0786518 | 0.0786517 | 8.4e-09 | ok |
| Standard error: PD | 0.0519742 | 0.0519743 | 6.6e-09 | ok |
| Standard error: AL year slope | 0.0243286 | 0.0243286 | 2.6e-09 | ok |
| Standard error: PD year slope | 0.0154369 | 0.0154369 | 2.0e-09 | ok |
| Between-trial variance, AL | 0.0250135 | 0.0250135 | 6.0e-09 | ok |
| Between-trial variance, PD | 0.00804054 | 0.00804054 | 3.2e-09 | ok |
| Correlation of random effects | 0.658686 | 0.658686 | 2.5e-07 | ok |
| Q statistic | 125.756 | 125.756 | 4.4e-13 | ok |
| Log-likelihood | 6.0043 | 6.0043 | 4.3e-13 | ok |
| AIC | 1.99141 | 1.99141 | 8.6e-13 | ok |
| BIC | 4.1095 | 4.1095 | 8.6e-13 | ok |

### Unstructured, ML, V from vcalc (correlation 0.5)

| Unstructured, ML, V from vcalc (correlation 0.5) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Coefficient: AL | -0.345494 | -0.345494 | 2.1e-08 | ok |
| Coefficient: PD | 0.351125 | 0.351124 | 1.1e-07 | ok |
| Standard error: AL | 0.079904 | 0.0799036 | 3.5e-07 | ok |
| Standard error: PD | 0.0518809 | 0.0518807 | 1.8e-07 | ok |
| Between-trial variance, AL | 0.0261915 | 0.0261912 | 2.7e-07 | ok |
| Between-trial variance, PD | 0.00807322 | 0.00807313 | 8.9e-08 | ok |
| Correlation of random effects | 0.597547 | 0.597547 | 8.0e-07 | ok |
| Q statistic | 135.749 | 135.749 | 5.1e-13 | ok |
| Log-likelihood | 5.67108 | 5.67108 | 1.4e-10 | ok |
| AIC | -1.34216 | -1.34216 | 2.7e-10 | ok |
| BIC | 0.170762 | 0.170762 | 2.7e-10 | ok |

### Likelihood-ratio test

| Likelihood-ratio test, compound symmetry against unstructured (ML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Test statistic (1 df) | 1.2702 | 1.2702 | 4.9e-14 | ok |
| p value | 0.259729 | 0.259729 | 1.2e-14 | ok |

### Check of the covariance matrix

| Sampling covariance matrix V | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Sum of the diagonal of V (bldiag) | 0.0748 | 0.0748 | 0 | ok |
| Sum of all elements of V (vcalc) | 0.109546 | 0.109546 | 2.2e-16 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 62 quantities. The largest absolute difference from R
in any of them is 8.0e-07; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json` and `results_Python.json`.

The correlation between the random effects is the least tightly determined quantity (largest difference 8.0e-07), as is usual for a
correlation estimated from five trials. The differences are optimiser-tolerance effects: the log-likelihoods agree to 1e-10 or better.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
