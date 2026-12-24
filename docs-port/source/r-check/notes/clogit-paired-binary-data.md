# Numbers checked against R: Matched-pair binary data: conditional logistic regression in a meta-analysis

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Matched-pair binary data: conditional logistic regression in a meta-analysis</p>
```

This page is for readers who want to see how closely the numbers of [Matched-pair binary data: conditional logistic regression in a meta-analysis](../../notes/clogit-paired-binary-data.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Matched-pair binary data: conditional logistic regression in a meta-analysis](../../notes/clogit-paired-binary-data.md)

```{raw} html
<p class="count-line" data-n="24" data-big="6.9e-08" data-bad="0"><strong>Values listed on this page: 24</strong> (Python beside R, in the tables below). Largest difference 6.9e-08; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Meta-analysis of matched-pair binary data: conditional logistic regression through rma.glmm (12 simulated studies)
library(metafor)

tab <- read.csv("tables-sim.csv")      # study, n11, n10, n01, n00: counts of pairs by (case exposed?, control exposed?)
tab$m <- tab$n10 + tab$n01             # discordant pairs: the only pairs that carry information about the odds ratio

# Given m discordant pairs, the number n10 in which only the case is exposed is binomial with
# logit(p) = log odds ratio, so the conditional analysis is a logistic model for n10 out of m ("PLO", logit of a proportion).
# (For this outcome measure rma.glmm fits a binomial logit model; its model argument is not needed.)
# Common log odds ratio: binomial model with one intercept (this is what clogit gives)
fit_fe <- rma.glmm(measure = "PLO", xi = n10, ni = m, data = tab, method = "FE")
# Random log odds ratio: the same model with a study-level random intercept (what glmer gives)
fit_re <- rma.glmm(measure = "PLO", xi = n10, ni = m, data = tab, method = "ML")
# Two-stage alternative: logit(n10 / m) with its known sampling variance, then an ordinary random-effects model
dat <- escalc(measure = "PLO", xi = n10, ni = m, data = tab)
fit_ts <- rma(yi, vi, data = dat, method = "REML")
fit_fe; fit_re

# The common-effect estimate by hand: log of (all type-10 pairs) / (all type-01 pairs)
hand <- c(est = log(sum(tab$n10) / sum(tab$n01)), se = sqrt(1 / sum(tab$n10) + 1 / sum(tab$n01)))
hand

# R-only cross-check with the packages the common R workflow uses: survival::clogit on the pair-level data, lme4::glmer on the study tables
library(survival)
library(lme4)

pairs <- read.csv("pairs-sim.csv")      # study, pair, ctrl, case (0/1 exposure of the control and of the case in each pair)
long <- data.frame(pid = rep(paste(pairs$study, pairs$pair), 2), y = rep(c(1, 0), each = nrow(pairs)), x = c(pairs$case, pairs$ctrl))
fit_clogit <- clogit(y ~ x + strata(pid), data = long)          # conditional logistic regression, one stratum per pair
coef(fit_clogit); sqrt(vcov(fit_clogit))

fit_glmer <- glmer(cbind(n10, n01) ~ 1 + (1 | study), family = binomial, data = tab, nAGQ = 7)   # needs tab from the main snippet; 7 quadrature points, as rma.glmm uses
fixef(fit_glmer); sqrt(diag(vcov(fit_glmer))); as.data.frame(VarCorr(fit_glmer))$vcov
```

## Python beside R

### Common log odds ratio (rma.glmm, method FE)

| Common log odds ratio (rma.glmm, method FE) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Log odds ratio (estimate) | 0.481692 | 0.481692 | 3.9e-16 | ok |
| Standard error | 0.0894902 | 0.0894902 | 5.6e-17 | ok |
| z value | 5.38263 | 5.38263 | 6.2e-15 | ok |
| p value | 7.3406e-08 | 7.3406e-08 | 5.4e-22 | ok |
| CI lower | 0.306295 | 0.306295 | 5.0e-16 | ok |
| CI upper | 0.65709 | 0.65709 | 2.2e-16 | ok |
| Log-likelihood | -46.8841 | -46.8841 | 3.6e-14 | ok |

### Random log odds ratio (rma.glmm, ML, random study intercept)

| Random log odds ratio (rma.glmm, ML, random study intercept) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Log odds ratio (estimate) | 0.501092 | 0.501092 | 2.5e-10 | ok |
| Standard error | 0.197579 | 0.197579 | 1.8e-09 | ok |
| z value | 2.53616 | 2.53616 | 2.5e-08 | ok |
| p value | 0.0112076 | 0.0112076 | 7.9e-10 | ok |
| CI lower | 0.113844 | 0.113844 | 3.8e-09 | ok |
| CI upper | 0.88834 | 0.88834 | 3.3e-09 | ok |
| Among-study variance (tau^2) | 0.337326 | 0.337326 | 9.6e-09 | ok |
| Log-likelihood | -25.4851 | -25.4851 | 6.9e-08 | ok |

### Two-stage random-effects model on the logit of n10 / m (REML)

| Two-stage random-effects model on the logit of n10 / m (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Log odds ratio (estimate) | 0.494372 | 0.494372 | 2.8e-16 | ok |
| Standard error | 0.198184 | 0.198184 | 4.4e-16 | ok |
| z value | 2.49451 | 2.49451 | 8.9e-16 | ok |
| p value | 0.012613 | 0.012613 | 2.6e-17 | ok |
| CI lower | 0.105939 | 0.105939 | 6.7e-16 | ok |
| CI upper | 0.882805 | 0.882805 | 1.1e-16 | ok |
| Among-study variance (tau^2) | 0.333406 | 0.333406 | 2.8e-16 | ok |

### Common-effect estimate by hand

| Common-effect estimate by hand | Python | R | Python minus R | Check |
|---|---|---|---|---|
| log(sum n10 / sum n01) | 0.481692 | 0.481692 | 2.8e-16 | ok |
| Standard error | 0.0894908 | 0.0894908 | 2.8e-17 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 24 quantities. The largest absolute difference from R in any of them is 8.9e-08; no quantity differs by more than 1e-6.
The tolerance used for the check column is 1e-6. The random-effects model is fitted by a numerical optimiser and numerical integration, so tau^2, the standard error and the likelihood agree less tightly than closed-form quantities.
Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
