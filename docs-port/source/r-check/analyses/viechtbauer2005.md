# Numbers checked against R: Eight estimators of the between-study variance in the random-effects model

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Eight estimators of the between-study variance in the random-effects model</p>
```

This page is for readers who want to see how closely the numbers of [Eight estimators of the between-study variance in the random-effects model](../../analyses/viechtbauer2005.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Eight estimators of the between-study variance in the random-effects model](../../analyses/viechtbauer2005.md)

```{raw} html
<p class="count-line" data-n="47" data-big="1.8e-14" data-bad="0"><strong>Values listed on this page: 47</strong> (Python beside R, in the tables below). Largest difference 1.8e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Eight between-study variance estimators on two small made-up data sets
library(metafor)

# Data set A: 12 studies with clear heterogeneity (invented effect sizes and sampling variances)
yiA <- c(0.31, -0.12, 0.58, 0.07, 0.44, -0.25, 0.19, 0.71, 0.02, 0.36, -0.08, 0.52)
viA <- c(0.045, 0.032, 0.060, 0.025, 0.071, 0.040, 0.018, 0.085, 0.022, 0.050, 0.030, 0.065)
# Data set B: 8 studies with mild heterogeneity
yiB <- c(-0.10, 0.52, 0.05, 0.60, 0.15, -0.20, 0.50, 0.28)
viB <- c(0.030, 0.040, 0.025, 0.050, 0.035, 0.045, 0.020, 0.040)

methods <- c("HS", "HE", "DL", "ML", "REML", "EB", "SJ", "PM")
fitA <- lapply(methods, function(m) rma(yiA, viA, method = m))
fitB <- lapply(methods, function(m) rma(yiB, viB, method = m))
names(fitA) <- names(fitB) <- methods

# tau^2 and the pooled mean under each estimator
tab <- function(fits) data.frame(tau2 = sapply(fits, function(f) f$tau2), mu = sapply(fits, coef),
                                 se = sapply(fits, function(f) f$se))
tab(fitA)
tab(fitB)

# Equal-effects model and Cochran's Q for reference
ee <- rma(yiA, viA, method = "EE")
ee$QE; ee$QEp

# Three of the estimators written out by hand for data set A (wi = 1/vi, k studies)
wi <- 1 / viA; k <- length(yiA)
Q <- sum(wi * (yiA - sum(wi * yiA) / sum(wi))^2)
hand <- c(HS = (Q - k) / sum(wi),                          # Hunter-Schmidt
          HE = var(yiA) - mean(viA),                       # Hedges: variance of the estimates minus mean sampling variance
          DL = (Q - (k - 1)) / (sum(wi) - sum(wi^2) / sum(wi)))   # DerSimonian-Laird
pmax(hand, 0)

# Forest plot of data set A under the REML model
png("forest-R.png", width = 700, height = 520, res = 110)
forest(fitA$REML, header = TRUE, xlab = "Effect size")
dev.off()
```

## Python beside R

### Data set A (12 studies)

| Data set A: tau2 by estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HS (Hunter-Schmidt) | 0.0261807 | 0.0261807 | 4.5e-17 | ok |
| HE (Hedges) | 0.0479038 | 0.0479038 | 3.5e-17 | ok |
| DL (DerSimonian-Laird) | 0.0325396 | 0.0325396 | 6.9e-18 | ok |
| ML (maximum likelihood) | 0.0240822 | 0.0240822 | 3.5e-18 | ok |
| REML (restricted maximum likelihood) | 0.0326146 | 0.0326146 | 2.8e-17 | ok |
| EB (empirical Bayes) | 0.0419803 | 0.0419803 | 4.9e-17 | ok |
| SJ (Sidik-Jonkman) | 0.058 | 0.058 | 2.1e-17 | ok |
| PM (Paule-Mandel) | 0.0419794 | 0.0419794 | 6.2e-17 | ok |

| Data set A: pooled mean by estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HS | 0.171632 | 0.171632 | 1.1e-16 | ok |
| HE | 0.183713 | 0.183713 | 1.9e-16 | ok |
| DL | 0.175787 | 0.175787 | 3.6e-16 | ok |
| ML | 0.170115 | 0.170115 | 4.4e-16 | ok |
| REML | 0.175832 | 0.175832 | 8.3e-17 | ok |
| EB | 0.180954 | 0.180954 | 3.6e-16 | ok |
| SJ | 0.187749 | 0.187749 | 5.6e-17 | ok |
| PM | 0.180954 | 0.180954 | 5.0e-16 | ok |

| Data set A: standard error of the pooled mean | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HS | 0.0741134 | 0.0741134 | 0 | ok |
| HE | 0.086079 | 0.086079 | 1.4e-17 | ok |
| DL | 0.0778482 | 0.0778482 | 0 | ok |
| ML | 0.0728278 | 0.0728278 | 2.8e-17 | ok |
| REML | 0.0778909 | 0.0778909 | 4.2e-17 | ok |
| EB | 0.0830203 | 0.0830203 | 1.4e-17 | ok |
| SJ | 0.091021 | 0.091021 | 1.4e-17 | ok |
| PM | 0.0830198 | 0.0830198 | 1.4e-17 | ok |

### Data set B (8 studies)

| Data set B: tau2 by estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HS (Hunter-Schmidt) | 0.0399958 | 0.0399958 | 5.6e-17 | ok |
| HE (Hedges) | 0.0542036 | 0.0542036 | 2.8e-17 | ok |
| DL (DerSimonian-Laird) | 0.0510979 | 0.0510979 | 2.8e-17 | ok |
| ML (maximum likelihood) | 0.0397853 | 0.0397853 | 4.2e-17 | ok |
| REML (restricted maximum likelihood) | 0.050729 | 0.050729 | 6.2e-17 | ok |
| EB (empirical Bayes) | 0.0522532 | 0.0522532 | 6.9e-18 | ok |
| SJ (Sidik-Jonkman) | 0.0606191 | 0.0606191 | 4.2e-17 | ok |
| PM (Paule-Mandel) | 0.0522624 | 0.0522624 | 2.8e-17 | ok |

| Data set B: pooled mean by estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HS | 0.223046 | 0.223046 | 4.2e-16 | ok |
| HE | 0.223069 | 0.223069 | 2.5e-16 | ok |
| DL | 0.223055 | 0.223055 | 3.6e-16 | ok |
| ML | 0.223047 | 0.223047 | 5.6e-17 | ok |
| REML | 0.223054 | 0.223054 | 4.7e-16 | ok |
| EB | 0.22306 | 0.22306 | 1.7e-16 | ok |
| SJ | 0.223106 | 0.223106 | 3.1e-16 | ok |
| PM | 0.22306 | 0.22306 | 5.6e-17 | ok |

### The formulas written out

| Hand calculation against rma | Python | R | Python minus R | Check |
|---|---|---|---|---|
| HS by formula | 0.0261807 | 0.0261807 | 4.5e-17 | ok |
| HE by formula | 0.0479038 | 0.0479038 | 2.8e-17 | ok |
| DL by formula | 0.0325396 | 0.0325396 | 1.4e-17 | ok |

### Equal-effects model for reference

| Equal-effects model, data set A | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Q statistic (11 df) | 20.6584 | 20.6584 | 1.8e-14 | ok |
| p value of the Q test | 0.0370881 | 0.0370881 | 4.2e-17 | ok |
| Pooled mean | 0.144848 | 0.144848 | 1.9e-16 | ok |
| Standard error | 0.0549886 | 0.0549886 | 2.8e-17 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R forest plot](../../analyses/viechtbauer2005_files/forest-R.png)

## Summary of the check

The tables above set Python beside R for 47 quantities. The largest absolute difference from R is 1.8e-14 (row: Q statistic (11 df)); no quantity differs by more than 1e-6.
The tolerance for the check column is 1e-6. The non-iterative estimators (HS, HE, DL, SJ) agree to rounding error, and the iterative ones (ML,
REML, EB, PM) agree to the convergence tolerance of the optimiser or root finder. Every value was produced by the scripts in this folder and written to
`results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
