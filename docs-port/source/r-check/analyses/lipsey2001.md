# Numbers checked against R: Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators</p>
```

This page is for readers who want to see how closely the numbers of [Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators](../../analyses/lipsey2001.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators](../../analyses/lipsey2001.md)

```{raw} html
<p class="count-line" data-n="39" data-big="9.3e-13" data-bad="0"><strong>Values listed on this page: 39</strong> (Python beside R, in the tables below). Largest difference 9.3e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Random-effects meta-analysis of standardised mean differences with a categorical and a continuous moderator (ten invented studies)
library(metafor)

dat <- read.csv("studies.csv")   # columns: study, setting, hours, n1i, m1i, sd1i, n2i, m2i, sd2i (invented data)

# Standardised mean difference (bias-corrected, Hedges' g) from the group summaries
dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat, slab = study)

# Overall effect: method-of-moments (DerSimonian-Laird) and REML estimates of the between-study variance
res_dl   <- rma(yi, vi, data = dat, method = "DL")
res_reml <- rma(yi, vi, data = dat, method = "REML")
res_reml

# Categorical moderator (the "analogue to the ANOVA"): test of the moderator and the mean effect in each setting
res_set  <- rma(yi, vi, mods = ~ setting, data = dat)
res_mean <- rma(yi, vi, mods = ~ setting - 1, data = dat)
res_set
coef(summary(res_mean))

# Continuous moderator (a weighted regression on the hours of treatment)
res_hrs <- rma(yi, vi, mods = ~ hours, data = dat)
res_hrs

# Forest plot of the ten studies with the REML summary
png("forest_R.png", width = 7, height = 4.5, units = "in", res = 200)
forest(res_reml, header = TRUE, xlab = "Standardised mean difference", mlab = "Random effects (REML)")
dev.off()
```

## Python beside R

### Effect sizes (Hedges' g, ten studies)

| Effect sizes (Hedges' g, ten studies) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Sum of the ten effect sizes | 2.60226 | 2.60226 | 2.1e-14 | ok |
| Sum of the ten sampling variances | 0.593788 | 0.593788 | 4.4e-16 | ok |
| Effect size of study A | 0.307983 | 0.307983 | 4.0e-15 | ok |
| Sampling variance of study A | 0.0604227 | 0.0604227 | 1.4e-17 | ok |

### Overall random-effects model

| Overall random-effects model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: estimate | 0.288402 | 0.288402 | 1.3e-15 | ok |
| DL: standard error | 0.0869541 | 0.0869541 | 5.6e-16 | ok |
| DL: CI lower | 0.117975 | 0.117975 | 5.6e-16 | ok |
| DL: CI upper | 0.458829 | 0.458829 | 2.1e-15 | ok |
| DL: tau^2 | 0.0196705 | 0.0196705 | 9.7e-16 | ok |
| DL: I^2 (percent) | 26.2492 | 26.2492 | 9.3e-13 | ok |
| DL: Q statistic (9 df) | 12.2033 | 12.2033 | 1.7e-13 | ok |
| DL: p value of Q | 0.202092 | 0.202092 | 7.8e-15 | ok |
| REML: estimate | 0.286747 | 0.286747 | 1.9e-15 | ok |
| REML: standard error | 0.0895091 | 0.0895091 | 4.4e-16 | ok |
| REML: CI lower | 0.111312 | 0.111312 | 5.7e-16 | ok |
| REML: CI upper | 0.462182 | 0.462182 | 2.2e-15 | ok |
| REML: tau^2 | 0.0239996 | 0.0239996 | 8.0e-16 | ok |
| REML: I^2 (percent) | 30.277 | 30.277 | 6.9e-13 | ok |
| REML: Q statistic (9 df) | 12.2033 | 12.2033 | 1.7e-13 | ok |
| REML: p value of Q | 0.202092 | 0.202092 | 7.8e-15 | ok |

### Categorical moderator: setting (school or clinic), REML

| Categorical moderator: setting (school or clinic), REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean effect in clinics (intercept) | 0.0975528 | 0.0975528 | 1.2e-15 | ok |
| Difference, schools minus clinics | 0.357261 | 0.357261 | 1.7e-15 | ok |
| Standard error of the difference | 0.149332 | 0.149332 | 4.4e-16 | ok |
| QM (moderator test, 1 df) | 5.72351 | 5.72351 | 5.3e-14 | ok |
| p value of QM | 0.0167392 | 0.0167392 | 5.4e-16 | ok |
| QE (residual heterogeneity, 8 df) | 6.47974 | 6.47974 | 1.1e-13 | ok |
| p value of QE | 0.593656 | 0.593656 | 1.2e-14 | ok |
| Residual tau^2 | 0 | 0 | 0 | ok |
| Mean effect in schools (model without intercept) | 0.454813 | 0.454813 | 3.4e-15 | ok |
| Its standard error | 0.0983339 | 0.0983339 | 5.6e-17 | ok |
| Its CI lower | 0.262083 | 0.262083 | 2.9e-15 | ok |
| Its CI upper | 0.647544 | 0.647544 | 2.9e-15 | ok |

### Continuous moderator: hours of treatment, REML

| Continuous moderator: hours of treatment, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | -0.0999794 | -0.0999794 | 2.5e-15 | ok |
| Slope per hour | 0.0228026 | 0.0228026 | 2.8e-16 | ok |
| Standard error of the slope | 0.0101145 | 0.0101145 | 1.2e-17 | ok |
| QM (1 df) | 5.08254 | 5.08254 | 1.5e-13 | ok |
| p value of QM | 0.024168 | 0.024168 | 2.0e-15 | ok |
| QE (8 df) | 7.12071 | 7.12071 | 3.4e-14 | ok |
| Residual tau^2 | 0 | 0 | 0 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of the ten studies, R](../../analyses/lipsey2001_files/forest_R.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 39 quantities. The largest absolute difference from R in any of them is 2.4e-12;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
