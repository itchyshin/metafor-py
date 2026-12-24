# Numbers checked against R: Several treatments against one control: correlated effects and a block-diagonal covariance matrix

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Several treatments against one control: correlated effects and a block-diagonal covariance matrix</p>
```

This page is for readers who want to see how closely the numbers of [Several treatments against one control: correlated effects and a block-diagonal covariance matrix](../../analyses/gleser2009.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Several treatments against one control: correlated effects and a block-diagonal covariance matrix](../../analyses/gleser2009.md)

```{raw} html
<p class="count-line" data-n="76" data-big="3.7e-14" data-bad="0"><strong>Values listed on this page: 76</strong> (Python beside R, in the tables below). Largest difference 3.7e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Trials with two treatments and one shared control: correlated effect sizes and a block-diagonal covariance matrix
library(metafor)

# Invented trials. Each row is one treatment-versus-control contrast: events and group sizes in the
# treatment arm (ai, n1i) and in the control arm (ci, n2i). Trials 5 and 6 compare A and B with the SAME control arm.
dat <- data.frame(study = c(1, 2, 3, 4, 5, 5, 6, 6),
                  trt   = c("A", "A", "B", "B", "A", "B", "A", "B"),
                  ai  = c(20, 33, 12, 36, 28, 22, 17, 15),
                  n1i = c(100, 150, 80, 200, 120, 120, 90, 90),
                  ci  = c(30, 45, 22, 58, 40, 40, 27, 27),
                  n2i = c(100, 150, 80, 200, 120, 120, 90, 90))

# Covariance between two contrasts of one trial: it is the sampling variance of the shared control term
cov_shared <- function(measure, ci, n2i) switch(measure,
  RD = ci * (n2i - ci) / n2i^3,        # risk difference
  RR = 1 / ci - 1 / n2i,               # log risk ratio
  OR = 1 / ci + 1 / (n2i - ci),        # log odds ratio
  AS = 1 / (4 * n2i))                  # arcsine difference

fits <- list(); Vs <- list()
for (m in c("RD", "RR", "OR", "AS")) {
  es <- escalc(measure = m, ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)
  # One small matrix per trial, then bldiag() puts them on the diagonal of the full matrix
  blocks <- lapply(split(es, es$study), function(d) {
    V <- diag(d$vi, nrow = nrow(d))
    if (nrow(d) == 2) V[1, 2] <- V[2, 1] <- cov_shared(m, d$ci[1], d$n2i[1])
    V
  })
  V <- bldiag(blocks)
  Vs[[m]] <- V
  fits[[m]] <- list(
    common = rma.mv(yi, V, data = es, method = "FE"),                          # one effect for both treatments
    bytrt  = rma.mv(yi, V, mods = ~ trt, data = es, method = "FE"),            # A, and B minus A
    random = rma.mv(yi, V, random = ~ 1 | study, data = es, method = "REML"))  # random trial effect on top
}
fits$OR$common
```

## Python beside R

### RD: risk difference

| RD: risk difference | Python | R | Python minus R | Check |
|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.0264518 | 0.0264518 | 2.8e-17 | ok |
| sum of all elements of V | 0.0348221 | 0.0348221 | 6.9e-18 | ok |
| V[5,6] (trial 5, shared control) | 0.00185185 | 0.00185185 | 2.0e-18 | ok |
| V[7,8] (trial 6, shared control) | 0.00233333 | 0.00233333 | 3.5e-18 | ok |
| Common effect: estimate | -0.110019 | -0.110019 | 4.4e-16 | ok |
| Common effect: standard error | 0.0213826 | 0.0213826 | 2.4e-17 | ok |
| Common effect: p value | 2.67169e-07 | 2.67169e-07 | 1.0e-21 | ok |
| Common effect: QE (7 df) | 1.66996 | 1.66996 | 2.2e-16 | ok |
| Common effect: log-likelihood | 15.2057 | 15.2057 | 1.4e-14 | ok |
| By treatment: Treatment A effect | -0.0918552 | -0.0918552 | 5.6e-17 | ok |
| By treatment: Treatment A effect, standard error | 0.0272678 | 0.0272678 | 2.1e-17 | ok |
| By treatment: B minus A | -0.0333142 | -0.0333142 | 6.9e-17 | ok |
| By treatment: B minus A, standard error | 0.0310348 | 0.0310348 | 3.5e-18 | ok |
| By treatment: p value of B minus A | 0.283072 | 0.283072 | 5.0e-16 | ok |
| By treatment: QM (B minus A) | 1.15228 | 1.15228 | 8.9e-16 | ok |
| Random trial effect: estimate | -0.110019 | -0.110019 | 4.2e-16 | ok |
| Random trial effect: standard error | 0.0213826 | 0.0213826 | 1.5e-16 | ok |
| Random trial effect: sigma2 | 1.53039e-12 | 1.53042e-12 | 2.5e-17 | ok |
| Random trial effect: log-likelihood | 13.3192 | 13.3192 | 1.2e-14 | ok |

### RR: log risk ratio

| RR: log risk ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.494288 | 0.494288 | 2.8e-16 | ok |
| sum of all elements of V | 0.579473 | 0.579473 | 0 | ok |
| V[5,6] (trial 5, shared control) | 0.0166667 | 0.0166667 | 3.1e-17 | ok |
| V[7,8] (trial 6, shared control) | 0.0259259 | 0.0259259 | 2.1e-17 | ok |
| Common effect: estimate | -0.447274 | -0.447274 | 1.1e-16 | ok |
| Common effect: standard error | 0.0878008 | 0.0878008 | 4.2e-17 | ok |
| Common effect: p value | 3.50242e-07 | 3.50242e-07 | 2.9e-21 | ok |
| Common effect: QE (7 df) | 1.93703 | 1.93703 | 3.8e-15 | ok |
| Common effect: log-likelihood | 3.19026 | 3.19026 | 1.3e-15 | ok |
| By treatment: Treatment A effect | -0.363485 | -0.363485 | 1.7e-16 | ok |
| By treatment: Treatment A effect, standard error | 0.11176 | 0.11176 | 2.8e-16 | ok |
| By treatment: B minus A | -0.180435 | -0.180435 | 1.4e-16 | ok |
| By treatment: B minus A, standard error | 0.148906 | 0.148906 | 3.3e-16 | ok |
| By treatment: p value of B minus A | 0.225612 | 0.225612 | 8.3e-17 | ok |
| By treatment: QM (B minus A) | 1.46832 | 1.46832 | 2.0e-15 | ok |
| Random trial effect: estimate | -0.447274 | -0.447274 | 2.8e-16 | ok |
| Random trial effect: standard error | 0.0878008 | 0.0878008 | 2.8e-17 | ok |
| Random trial effect: sigma2 | 6.26844e-12 | 6.26843e-12 | 9.6e-18 | ok |
| Random trial effect: log-likelihood | 2.71624 | 2.71624 | 1.3e-15 | ok |

### OR: log odds ratio

| OR: log odds ratio | Python | R | Python minus R | Check |
|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.835194 | 0.835194 | 4.4e-16 | ok |
| sum of all elements of V | 1.01601 | 1.01601 | 4.4e-16 | ok |
| V[5,6] (trial 5, shared control) | 0.0375 | 0.0375 | 6.9e-18 | ok |
| V[7,8] (trial 6, shared control) | 0.0529101 | 0.0529101 | 6.9e-18 | ok |
| Common effect: estimate | -0.59626 | -0.59626 | 2.2e-16 | ok |
| Common effect: standard error | 0.11659 | 0.11659 | 1.4e-17 | ok |
| Common effect: p value | 3.15162e-07 | 3.15162e-07 | 2.6e-22 | ok |
| Common effect: QE (7 df) | 1.8293 | 1.8293 | 4.2e-15 | ok |
| Common effect: log-likelihood | 1.1612 | 1.1612 | 4.4e-16 | ok |
| By treatment: Treatment A effect | -0.48866 | -0.48866 | 1.1e-16 | ok |
| By treatment: Treatment A effect, standard error | 0.148612 | 0.148612 | 4.4e-16 | ok |
| By treatment: B minus A | -0.220541 | -0.220541 | 1.7e-16 | ok |
| By treatment: B minus A, standard error | 0.188882 | 0.188882 | 2.8e-17 | ok |
| By treatment: p value of B minus A | 0.242962 | 0.242962 | 6.4e-16 | ok |
| By treatment: QM (B minus A) | 1.36332 | 1.36332 | 3.6e-15 | ok |
| Random trial effect: estimate | -0.59626 | -0.59626 | 3.3e-16 | ok |
| Random trial effect: standard error | 0.11659 | 0.11659 | 3.1e-16 | ok |
| Random trial effect: sigma2 | 4.23766e-12 | 4.23767e-12 | 5.7e-18 | ok |
| Random trial effect: log-likelihood | 0.97077 | 0.97077 | 0 | ok |

### AS: arcsine difference

| AS: arcsine difference | Python | R | Python minus R | Check |
|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.0365278 | 0.0365278 | 2.1e-17 | ok |
| sum of all elements of V | 0.04625 | 0.04625 | 0 | ok |
| V[5,6] (trial 5, shared control) | 0.00208333 | 0.00208333 | 3.5e-18 | ok |
| V[7,8] (trial 6, shared control) | 0.00277778 | 0.00277778 | 2.2e-18 | ok |
| Common effect: estimate | -0.128224 | -0.128224 | 1.9e-16 | ok |
| Common effect: standard error | 0.0248452 | 0.0248452 | 3.8e-17 | ok |
| Common effect: p value | 2.45724e-07 | 2.45724e-07 | 2.1e-22 | ok |
| Common effect: QE (7 df) | 1.73802 | 1.73802 | 3.1e-15 | ok |
| Common effect: log-likelihood | 13.7751 | 13.7751 | 3.7e-14 | ok |
| By treatment: Treatment A effect | -0.106012 | -0.106012 | 3.7e-16 | ok |
| By treatment: Treatment A effect, standard error | 0.0317821 | 0.0317821 | 1.4e-17 | ok |
| By treatment: B minus A | -0.042839 | -0.042839 | 1.1e-16 | ok |
| By treatment: B minus A, standard error | 0.0382235 | 0.0382235 | 2.1e-17 | ok |
| By treatment: p value of B minus A | 0.262395 | 0.262395 | 9.4e-16 | ok |
| By treatment: QM (B minus A) | 1.25608 | 1.25608 | 1.6e-15 | ok |
| Random trial effect: estimate | -0.128224 | -0.128224 | 1.4e-16 | ok |
| Random trial effect: standard error | 0.0248452 | 0.0248452 | 2.4e-17 | ok |
| Random trial effect: sigma2 | 2.53032e-12 | 2.53031e-12 | 1.2e-17 | ok |
| Random trial effect: log-likelihood | 12.0387 | 12.0387 | 1.6e-14 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Log odds ratios of the eight contrasts, R](../../analyses/gleser2009_files/fig_gleser2009_R.png)

## Summary of the check

The tables above compare 76 quantities. The largest absolute difference from R in any of them is 3.7e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The matrix `V` is a closed-form calculation; the fixed-effects models are weighted least squares in closed form, so these agree to rounding error.
The random-effects model has one variance component estimated numerically, and its agreement is the entry for sigma2 and the log-likelihood.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
