# Numbers checked against R: Funnel asymmetry tests and their options: the magnesium trials

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Funnel asymmetry tests and their options: the magnesium trials</p>
```

This page is for readers who want to see how closely the numbers of [Funnel asymmetry tests and their options: the magnesium trials](../../analyses/funnel-asymmetry-magnesium.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Funnel asymmetry tests and their options: the magnesium trials](../../analyses/funnel-asymmetry-magnesium.md)

```{raw} html
<p class="count-line" data-n="234" data-big="1.1e-12" data-bad="0"><strong>Values listed on this page: 234</strong> (Python beside R, in the tables below). Largest difference 1.1e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Funnel plot asymmetry in the magnesium trials: how much the answer depends on the options
library(metafor)

dat <- dat.egger2001   # 16 trials of intravenous magnesium after a heart attack: deaths and patients per arm
dat$label <- paste(dat$study, dat$year)

# Log odds ratios pooled with an equal-effects and a random-effects model
ee <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = label, method = "EE")
re <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = label, method = "REML")

# 1. Regression tests: two models times six predictors
grid <- expand.grid(predictor = c("sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"), model = c("rma", "lm"),
                    stringsAsFactors = FALSE)
reg <- lapply(seq_len(nrow(grid)), function(i) regtest(re, model = grid$model[i], predictor = grid$predictor[i]))
grid$statistic <- sapply(reg, function(r) r$zval)
grid$pval      <- sapply(reg, function(r) r$pval)
grid$limit     <- sapply(reg, function(r) if (is.null(r$est)) NA else r$est)   # estimate for an infinitely large trial
print(grid, digits = 4)

# 2. Rank correlation test
rank <- ranktest(re)
print(rank)

# 3. Trim and fill: two estimators, both sides, both models
tf <- expand.grid(side = c("left", "right"), estimator = c("L0", "R0"), model = c("EE", "RE"), stringsAsFactors = FALSE)
fills <- lapply(seq_len(nrow(tf)), function(i)
   trimfill(if (tf$model[i] == "EE") ee else re, estimator = tf$estimator[i], side = tf$side[i]))
tf$k0  <- sapply(fills, function(f) f$k0)
tf$or  <- sapply(fills, function(f) exp(coef(f)))
tf$lb  <- sapply(fills, function(f) exp(f$ci.lb))
tf$ub  <- sapply(fills, function(f) exp(f$ci.ub))
print(tf, digits = 3)
tf_default <- trimfill(re)   # side chosen by the function, estimator L0

# 4. Fail-safe N: four definitions
fs_rosenthal <- fsn(re$yi, re$vi)                                        # Rosenthal: how many null trials until p > 0.05
fs_orwin     <- fsn(re$yi, type = "Orwin", target = log(0.9))            # Orwin: until the plain mean reaches OR = 0.9
fs_rosenberg <- fsn(re$yi, re$vi, type = "Rosenberg")                    # Rosenberg: weighted, equal-effects version
fs_general   <- fsn(re$yi, re$vi, type = "General")                      # General: random-effects version
fs_general_t <- fsn(re$yi, re$vi, type = "General", target = log(0.9))   # General with an effect size target
print(c(fs_rosenthal$fsnum, fs_orwin$fsnum, fs_rosenberg$fsnum, fs_general$fsnum, fs_general_t$fsnum))

# 5. Cumulative meta-analysis, adding trials from the most to the least precise, and in order of publication
cum_precision <- cumul(re, order = re$vi)
cum_year      <- cumul(re, order = dat$year)
print(cum_precision)
```

## Python beside R

### The two pooled estimates already disagree

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Trials | 16 | 16 | 0 | ok |
| Equal-effects: estimate | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| Equal-effects: standard error | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| Equal-effects: odds ratio | 1.01486 | 1.01486 | 3.6e-15 | ok |
| Equal-effects: odds ratio CI lower | 0.95595 | 0.95595 | 2.2e-16 | ok |
| Equal-effects: odds ratio CI upper | 1.07741 | 1.07741 | 1.6e-15 | ok |
| Random-effects: estimate | -0.766589 | -0.766589 | 0 | ok |
| Random-effects: standard error | 0.211801 | 0.211801 | 2.5e-16 | ok |
| Random-effects: odds ratio | 0.464595 | 0.464595 | 5.6e-17 | ok |
| Random-effects: odds ratio CI lower | 0.306753 | 0.306753 | 5.0e-16 | ok |
| Random-effects: odds ratio CI upper | 0.703655 | 0.703655 | ≤ 1.1e-15 | ok |
| Random-effects: tau^2 | 0.292636 | 0.292636 | 3.9e-16 | ok |
| Random-effects: I^2 | 73.6401 | 73.6401 | 9.9e-14 | ok |
| Q statistic | 47.0593 | 47.0593 | 1.1e-12 | ok |
| Q test p value | 3.60222e-05 | 3.60222e-05 | 1.5e-17 | ok |

### Regression tests: twelve versions

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma, sei: statistic | -4.66865 | -4.66865 | 6.2e-15 | ok |
| rma, sei: p value | 3.03186e-06 | 3.03186e-06 | 2.3e-20 | ok |
| rma, sei: limit estimate | 0.0419181 | 0.0419181 | 1.9e-16 | ok |
| rma, sei: limit CI lower | -0.160445 | -0.160445 | 4.4e-16 | ok |
| rma, sei: limit CI upper | 0.244281 | 0.244281 | 2.8e-16 | ok |
| rma, vi: statistic | -2.09136 | -2.09136 | 6.2e-15 | ok |
| rma, vi: p value | 0.036496 | 0.036496 | 1.9e-16 | ok |
| rma, vi: limit estimate | -0.400077 | -0.400077 | 5.0e-16 | ok |
| rma, vi: limit CI lower | -0.809619 | -0.809619 | 1.1e-16 | ok |
| rma, vi: limit CI upper | 0.00946619 | 0.00946619 | 5.0e-16 | ok |
| rma, ni: statistic | 2.01175 | 2.01175 | 4.0e-15 | ok |
| rma, ni: p value | 0.0442468 | 0.0442468 | 1.7e-16 | ok |
| rma, ninv: statistic | -2.11246 | -2.11246 | 5.8e-15 | ok |
| rma, ninv: p value | 0.0346472 | 0.0346472 | 1.6e-16 | ok |
| rma, ninv: limit estimate | -0.359101 | -0.359101 | 0 | ok |
| rma, ninv: limit CI lower | -0.79154 | -0.79154 | 0 | ok |
| rma, ninv: limit CI upper | 0.073337 | 0.073337 | 3.6e-16 | ok |
| rma, sqrtni: statistic | 2.346 | 2.346 | 7.5e-15 | ok |
| rma, sqrtni: p value | 0.0189762 | 0.0189762 | 1.6e-16 | ok |
| rma, sqrtninv: statistic | -4.97725 | -4.97725 | 9.8e-15 | ok |
| rma, sqrtninv: p value | 6.44948e-07 | 6.44948e-07 | 2.6e-20 | ok |
| rma, sqrtninv: limit estimate | 0.0735084 | 0.0735084 | 2.5e-16 | ok |
| rma, sqrtninv: limit CI lower | -0.0867101 | -0.0867101 | 1.1e-15 | ok |
| rma, sqrtninv: limit CI upper | 0.233727 | 0.233727 | 1.7e-16 | ok |
| lm, sei: statistic | -5.78462 | -5.78462 | 0 | ok |
| lm, sei: p value | 4.72866e-05 | 4.72866e-05 | 1.0e-19 | ok |
| lm, sei: limit estimate | 0.0996171 | 0.0996171 | 5.6e-17 | ok |
| lm, sei: limit CI lower | 0.0272528 | 0.0272528 | 3.0e-14 | ok |
| lm, sei: limit CI upper | 0.171981 | 0.171981 | 2.9e-14 | ok |
| lm, vi: statistic | -3.34729 | -3.34729 | 4.9e-15 | ok |
| lm, vi: p value | 0.00478974 | 0.00478974 | 8.7e-18 | ok |
| lm, vi: limit estimate | 0.033642 | 0.033642 | 0 | ok |
| lm, vi: limit CI lower | -0.056597 | -0.056597 | 3.7e-14 | ok |
| lm, vi: limit CI upper | 0.123881 | 0.123881 | 3.7e-14 | ok |
| lm, ni: statistic | 4.28219 | 4.28219 | 9.8e-15 | ok |
| lm, ni: p value | 0.000759276 | 0.000759276 | 8.8e-18 | ok |
| lm, ninv: statistic | -3.61617 | -3.61617 | 1.3e-15 | ok |
| lm, ninv: p value | 0.00280697 | 0.00280697 | 1.3e-17 | ok |
| lm, ninv: limit estimate | 0.0371727 | 0.0371727 | 1.4e-17 | ok |
| lm, ninv: limit CI lower | -0.0501224 | -0.0501224 | 3.6e-14 | ok |
| lm, ninv: limit CI upper | 0.124468 | 0.124468 | 3.6e-14 | ok |
| lm, sqrtni: statistic | 4.64104 | 4.64104 | 7.1e-15 | ok |
| lm, sqrtni: p value | 0.000381514 | 0.000381514 | 2.1e-18 | ok |
| lm, sqrtninv: statistic | -5.60829 | -5.60829 | 5.3e-15 | ok |
| lm, sqrtninv: p value | 6.45087e-05 | 6.45087e-05 | 5.4e-20 | ok |
| lm, sqrtninv: limit estimate | 0.105015 | 0.105015 | 3.6e-16 | ok |
| lm, sqrtninv: limit CI lower | 0.0300096 | 0.0300096 | 3.1e-14 | ok |
| lm, sqrtninv: limit CI upper | 0.18002 | 0.18002 | 3.1e-14 | ok |
| equal-effects fit, rma, sei: statistic | -5.76004 | -5.76004 | 7.1e-15 | ok |
| equal-effects fit, rma, sei: p value | 8.40934e-09 | 8.40934e-09 | 1.7e-22 | ok |

### Rank correlation test: no signal at all

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Kendall tau | 0.15 | 0.15 | 0 | ok |
| p value | 0.450285 | 0.450285 | 3.3e-16 | ok |

### Trim and fill: side, estimator and model all matter

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| EE, L0, left: k0 | 0 | 0 | 0 | ok |
| EE, L0, left: estimate | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| EE, L0, left: standard error | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| EE, L0, left: odds ratio | 1.01486 | 1.01486 | 3.6e-15 | ok |
| EE, L0, left: odds ratio CI lower | 0.95595 | 0.95595 | 2.2e-16 | ok |
| EE, L0, left: odds ratio CI upper | 1.07741 | 1.07741 | 1.6e-15 | ok |
| EE, L0, left: tau^2 | 0 | 0 | 0 | ok |
| EE, L0, right: k0 | 8 | 8 | 0 | ok |
| EE, L0, right: estimate | 0.0352058 | 0.0352058 | 4.9e-17 | ok |
| EE, L0, right: standard error | 0.030305 | 0.030305 | 3.8e-17 | ok |
| EE, L0, right: odds ratio | 1.03583 | 1.03583 | 3.8e-15 | ok |
| EE, L0, right: odds ratio CI lower | 0.976099 | 0.976099 | 0 | ok |
| EE, L0, right: odds ratio CI upper | 1.09922 | 1.09922 | 2.9e-15 | ok |
| EE, L0, right: tau^2 | 0 | 0 | 0 | ok |
| EE, R0, left: k0 | 0 | 0 | 0 | ok |
| EE, R0, left: estimate | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| EE, R0, left: standard error | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| EE, R0, left: odds ratio | 1.01486 | 1.01486 | 3.6e-15 | ok |
| EE, R0, left: odds ratio CI lower | 0.95595 | 0.95595 | 2.2e-16 | ok |
| EE, R0, left: odds ratio CI upper | 1.07741 | 1.07741 | 1.6e-15 | ok |
| EE, R0, left: tau^2 | 0 | 0 | 0 | ok |
| EE, R0, right: k0 | 12 | 12 | 0 | ok |
| EE, R0, right: estimate | 0.0423762 | 0.0423762 | 4.9e-17 | ok |
| EE, R0, right: standard error | 0.0301766 | 0.0301766 | 3.8e-17 | ok |
| EE, R0, right: odds ratio | 1.04329 | 1.04329 | 2.7e-15 | ok |
| EE, R0, right: odds ratio CI lower | 0.983371 | 0.983371 | 1.1e-16 | ok |
| EE, R0, right: odds ratio CI upper | 1.10685 | 1.10685 | 8.9e-16 | ok |
| EE, R0, right: tau^2 | 0 | 0 | 0 | ok |
| RE, L0, left: k0 | 0 | 0 | 0 | ok |
| RE, L0, left: estimate | -0.766589 | -0.766589 | 0 | ok |
| RE, L0, left: standard error | 0.211801 | 0.211801 | 2.5e-16 | ok |
| RE, L0, left: odds ratio | 0.464595 | 0.464595 | 5.6e-17 | ok |
| RE, L0, left: odds ratio CI lower | 0.306753 | 0.306753 | 5.0e-16 | ok |
| RE, L0, left: odds ratio CI upper | 0.703655 | 0.703655 | ≤ 1.1e-15 | ok |
| RE, L0, left: tau^2 | 0.292636 | 0.292636 | 3.9e-16 | ok |
| RE, L0, right: k0 | 7 | 7 | 0 | ok |
| RE, L0, right: estimate | -0.391534 | -0.391534 | 0 | ok |
| RE, L0, right: standard error | 0.215389 | 0.215389 | 3.1e-16 | ok |
| RE, L0, right: odds ratio | 0.676019 | 0.676019 | 2.2e-16 | ok |
| RE, L0, right: odds ratio CI lower | 0.443221 | 0.443221 | 5.0e-16 | ok |
| RE, L0, right: odds ratio CI upper | 1.03109 | 1.03109 | 8.9e-16 | ok |
| RE, L0, right: tau^2 | 0.482907 | 0.482907 | 5.6e-17 | ok |
| RE, R0, left: k0 | 0 | 0 | 0 | ok |
| RE, R0, left: estimate | -0.766589 | -0.766589 | 0 | ok |
| RE, R0, left: standard error | 0.211801 | 0.211801 | 2.5e-16 | ok |
| RE, R0, left: odds ratio | 0.464595 | 0.464595 | 5.6e-17 | ok |
| RE, R0, left: odds ratio CI lower | 0.306753 | 0.306753 | 5.0e-16 | ok |
| RE, R0, left: odds ratio CI upper | 0.703655 | 0.703655 | ≤ 1.1e-15 | ok |
| RE, R0, left: tau^2 | 0.292636 | 0.292636 | 3.9e-16 | ok |
| RE, R0, right: k0 | 3 | 3 | 0 | ok |
| RE, R0, right: estimate | -0.586889 | -0.586889 | 1.1e-16 | ok |
| RE, R0, right: standard error | 0.205679 | 0.205679 | 2.8e-16 | ok |
| RE, R0, right: odds ratio | 0.556055 | 0.556055 | 1.1e-16 | ok |
| RE, R0, right: odds ratio CI lower | 0.371572 | 0.371572 | 4.4e-16 | ok |
| RE, R0, right: odds ratio CI upper | 0.832131 | 0.832131 | 4.4e-16 | ok |
| RE, R0, right: tau^2 | 0.318185 | 0.318185 | 1.1e-16 | ok |
| Default call: side is right (1 = yes) | 1 | 1 | 0 | ok |
| Default call: k0 | 7 | 7 | 0 | ok |
| Default call: standard error of k0 | 2.44522 | 2.44522 | 1.8e-15 | ok |
| RE, R0, right: p value for k0 | 0.0625 | 0.0625 | 0 | ok |
| EE, R0, right: p value for k0 | 0.00012207 | 0.00012207 | 0 | ok |
| Q0, right, RE: stops with an error (1 = yes) | 1 | 1 | 0 | ok |
| Q0, right, EE: stops with an error (1 = yes) | 1 | 1 | 0 | ok |
| Q0, left, RE: k0 | 0 | 0 | 0 | ok |

### Fail-safe N: four numbers that answer four questions

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Rosenthal: N | 131 | 131 | 0 | ok |
| Rosenthal: observed p value | 3.23243e-07 | 3.23243e-07 | 1.5e-21 | ok |
| Orwin (target OR 0.9): N | 139 | 139 | 0 | ok |
| Orwin: unweighted mean log odds ratio | -1.01646 | -1.01646 | 8.9e-16 | ok |
| Rosenberg: N | 0 | 0 | 0 | ok |
| Rosenberg: observed p value | 0.628707 | 0.628707 | 4.4e-16 | ok |
| General: N | 17 | 17 | 0 | ok |
| General: estimate with the added trials | -0.260263 | -0.260263 | 5.6e-17 | ok |
| General: tau^2 with the added trials | 0.434858 | 0.434858 | 2.2e-16 | ok |
| General: p value with the added trials | 0.0527094 | 0.0527094 | 9.0e-17 | ok |
| General (target OR 0.9): N | 52 | 52 | 0 | ok |
| General (target OR 0.9): estimate with the added trials | -0.10359 | -0.10359 | 6.9e-17 | ok |

### Cumulative meta-analysis: the order tells the story

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| after 1 trial: odds ratio | 1.05928 | 1.05928 | 3.8e-15 | ok |
| after 1 trial: CI lower | 0.99558 | 0.99558 | 1.1e-16 | ok |
| after 1 trial: CI upper | 1.12705 | 1.12705 | 4.4e-16 | ok |
| after 2 trials: odds ratio | 0.911938 | 0.911938 | 1.1e-16 | ok |
| after 2 trials: CI lower | 0.645703 | 0.645703 | 2.2e-16 | ok |
| after 2 trials: CI upper | 1.28795 | 1.28795 | 8.9e-16 | ok |
| after 3 trials: odds ratio | 0.730465 | 0.730465 | 0 | ok |
| after 3 trials: CI lower | 0.425572 | 0.425572 | 3.3e-16 | ok |
| after 3 trials: CI upper | 1.25379 | 1.25379 | 4.2e-15 | ok |
| after 4 trials: odds ratio | 0.805693 | 0.805693 | 2.2e-16 | ok |
| after 4 trials: CI lower | 0.527013 | 0.527013 | 5.6e-16 | ok |
| after 4 trials: CI upper | 1.23174 | 1.23174 | 4.4e-15 | ok |
| after 5 trials: odds ratio | 0.770149 | 0.770149 | 1.1e-16 | ok |
| after 5 trials: CI lower | 0.52028 | 0.52028 | 0 | ok |
| after 5 trials: CI upper | 1.14002 | 1.14002 | 1.6e-15 | ok |
| after 6 trials: odds ratio | 0.64654 | 0.64654 | 5.6e-16 | ok |
| after 6 trials: CI lower | 0.399299 | 0.399299 | 5.6e-17 | ok |
| after 6 trials: CI upper | 1.04687 | 1.04687 | 4.0e-15 | ok |
| after 7 trials: odds ratio | 0.6284 | 0.6284 | 2.2e-16 | ok |
| after 7 trials: CI lower | 0.402868 | 0.402868 | 3.9e-16 | ok |
| after 7 trials: CI upper | 0.980191 | 0.980191 | 1.1e-16 | ok |
| after 8 trials: odds ratio | 0.61773 | 0.61773 | 1.1e-16 | ok |
| after 8 trials: CI lower | 0.408433 | 0.408433 | 3.3e-16 | ok |
| after 8 trials: CI upper | 0.934281 | 0.934281 | 5.6e-16 | ok |
| after 9 trials: odds ratio | 0.548895 | 0.548895 | 3.3e-16 | ok |
| after 9 trials: CI lower | 0.351667 | 0.351667 | 4.4e-16 | ok |
| after 9 trials: CI upper | 0.856736 | 0.856736 | 1.1e-16 | ok |
| after 10 trials: odds ratio | 0.52951 | 0.52951 | 0 | ok |
| after 10 trials: CI lower | 0.343469 | 0.343469 | 1.7e-16 | ok |
| after 10 trials: CI upper | 0.816321 | 0.816321 | 7.8e-16 | ok |
| after 11 trials: odds ratio | 0.488761 | 0.488761 | 1.7e-16 | ok |
| after 11 trials: CI lower | 0.312669 | 0.312669 | 1.1e-16 | ok |
| after 11 trials: CI upper | 0.764028 | 0.764028 | 5.6e-16 | ok |
| after 12 trials: odds ratio | 0.459172 | 0.459172 | 0 | ok |
| after 12 trials: CI lower | 0.292106 | 0.292106 | 5.6e-17 | ok |
| after 12 trials: CI upper | 0.721791 | 0.721791 | 3.3e-16 | ok |
| after 13 trials: odds ratio | 0.454085 | 0.454085 | 5.6e-17 | ok |
| after 13 trials: CI lower | 0.291787 | 0.291787 | 5.6e-16 | ok |
| after 13 trials: CI upper | 0.706656 | 0.706656 | 7.8e-16 | ok |
| after 14 trials: odds ratio | 0.456568 | 0.456568 | 3.3e-16 | ok |
| after 14 trials: CI lower | 0.29684 | 0.29684 | 3.9e-16 | ok |
| after 14 trials: CI upper | 0.702247 | 0.702247 | 4.4e-16 | ok |
| after 15 trials: odds ratio | 0.466601 | 0.466601 | 5.6e-17 | ok |
| after 15 trials: CI lower | 0.306579 | 0.306579 | 3.9e-16 | ok |
| after 15 trials: CI upper | 0.710148 | 0.710148 | 4.4e-16 | ok |
| after 16 trials: odds ratio | 0.464595 | 0.464595 | 0 | ok |
| after 16 trials: CI lower | 0.306753 | 0.306753 | 5.6e-16 | ok |
| after 16 trials: CI upper | 0.703655 | 0.703655 | ≤ 1.1e-15 | ok |

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| after 1 trial: odds ratio | 0.435897 | 0.435897 | 0 | ok |
| after 1 trial: CI lower | 0.0378374 | 0.0378374 | 2.8e-17 | ok |
| after 1 trial: CI upper | 5.02166 | 5.02166 | 8.9e-16 | ok |
| after 2 trials: odds ratio | 0.35571 | 0.35571 | 5.0e-16 | ok |
| after 2 trials: CI lower | 0.164663 | 0.164663 | 5.6e-17 | ok |
| after 2 trials: CI upper | 0.768415 | 0.768415 | 3.3e-16 | ok |
| after 3 trials: odds ratio | 0.339448 | 0.339448 | 1.1e-16 | ok |
| after 3 trials: CI lower | 0.169806 | 0.169806 | 2.8e-16 | ok |
| after 3 trials: CI upper | 0.678566 | 0.678566 | 2.2e-16 | ok |
| after 4 trials: odds ratio | 0.36034 | 0.36034 | 7.8e-16 | ok |
| after 4 trials: CI lower | 0.183944 | 0.183944 | 5.3e-16 | ok |
| after 4 trials: CI upper | 0.705894 | 0.705894 | 7.8e-16 | ok |
| after 5 trials: odds ratio | 0.545902 | 0.545902 | 1.1e-16 | ok |
| after 5 trials: CI lower | 0.254837 | 0.254837 | 2.2e-16 | ok |
| after 5 trials: CI upper | 1.16941 | 1.16941 | 4.0e-15 | ok |
| after 6 trials: odds ratio | 0.450307 | 0.450307 | 1.1e-16 | ok |
| after 6 trials: CI lower | 0.207195 | 0.207195 | 4.7e-16 | ok |
| after 6 trials: CI upper | 0.978677 | 0.978677 | 5.6e-16 | ok |
| after 7 trials: odds ratio | 0.437069 | 0.437069 | 1.7e-16 | ok |
| after 7 trials: CI lower | 0.213415 | 0.213415 | 1.4e-16 | ok |
| after 7 trials: CI upper | 0.895108 | 0.895108 | 0 | ok |
| after 8 trials: odds ratio | 0.432866 | 0.432866 | 2.2e-16 | ok |
| after 8 trials: CI lower | 0.217579 | 0.217579 | 3.1e-16 | ok |
| after 8 trials: CI upper | 0.861173 | 0.861173 | 1.1e-16 | ok |
| after 9 trials: odds ratio | 0.45528 | 0.45528 | 4.4e-16 | ok |
| after 9 trials: CI lower | 0.260378 | 0.260378 | 4.4e-16 | ok |
| after 9 trials: CI upper | 0.796073 | 0.796073 | 3.3e-16 | ok |
| after 10 trials: odds ratio | 0.416286 | 0.416286 | 3.9e-16 | ok |
| after 10 trials: CI lower | 0.237832 | 0.237832 | 1.1e-16 | ok |
| after 10 trials: CI upper | 0.728642 | 0.728642 | 5.6e-16 | ok |
| after 11 trials: odds ratio | 0.365452 | 0.365452 | 2.8e-16 | ok |
| after 11 trials: CI lower | 0.208132 | 0.208132 | 2.5e-16 | ok |
| after 11 trials: CI upper | 0.641684 | 0.641684 | 3.3e-16 | ok |
| after 12 trials: odds ratio | 0.380245 | 0.380245 | 2.8e-16 | ok |
| after 12 trials: CI lower | 0.231817 | 0.231817 | 2.8e-16 | ok |
| after 12 trials: CI upper | 0.623706 | 0.623706 | 5.6e-16 | ok |
| after 13 trials: odds ratio | 0.393936 | 0.393936 | 0 | ok |
| after 13 trials: CI lower | 0.253285 | 0.253285 | 3.3e-16 | ok |
| after 13 trials: CI upper | 0.612693 | 0.612693 | 7.8e-16 | ok |
| after 14 trials: odds ratio | 0.45174 | 0.45174 | 1.7e-16 | ok |
| after 14 trials: CI lower | 0.299702 | 0.299702 | 1.7e-16 | ok |
| after 14 trials: CI upper | 0.680905 | 0.680905 | 1.1e-16 | ok |
| after 15 trials: odds ratio | 0.41705 | 0.41705 | 5.6e-16 | ok |
| after 15 trials: CI lower | 0.27743 | 0.27743 | 3.3e-16 | ok |
| after 15 trials: CI upper | 0.626938 | 0.626938 | 0 | ok |
| after 16 trials: odds ratio | 0.464595 | 0.464595 | 5.6e-17 | ok |
| after 16 trials: CI lower | 0.306753 | 0.306753 | 5.0e-16 | ok |
| after 16 trials: CI upper | 0.703655 | 0.703655 | ≤ 1.1e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R: funnel plot after trim and fill](../../analyses/funnel-asymmetry-magnesium_files/fig_funnel_r.png)

![R: cumulative forest plot by precision](../../analyses/funnel-asymmetry-magnesium_files/fig_cumul_r.png)

## Summary of the check

*About the counts.* The tables on this page list 234 values. The text below may count saved quantities that are not all listed in a table (it names 239), so its numbers can differ from the 234 listed here.

The tables set the R 5.3-4 value beside the Python value for 239 quantities. 239 of them agree with R to within 1e-6. The largest difference is 1.1e-12.

All of these methods are closed-form or use the same one-dimensional REML fit, so agreement to many digits is expected. The three rows "stops with an error" and the row
"side is right" are yes or no checks coded as 1 or 0; they agree because Python stops where R stops and picks the side that R picks.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
