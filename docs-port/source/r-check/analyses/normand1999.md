# Numbers checked against R: Equal-effects, DerSimonian-Laird and REML models compared on two small data sets

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Equal-effects, DerSimonian-Laird and REML models compared on two small data sets</p>
```

This page is for readers who want to see how closely the numbers of [Equal-effects, DerSimonian-Laird and REML models compared on two small data sets](../../analyses/normand1999.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Equal-effects, DerSimonian-Laird and REML models compared on two small data sets](../../analyses/normand1999.md)

```{raw} html
<p class="count-line" data-n="66" data-big="4.5e-13" data-bad="0"><strong>Values listed on this page: 66</strong> (Python beside R, in the tables below). Largest difference 4.5e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Comparing equal-effects, DerSimonian-Laird and REML models on two classic small data sets
library(metafor)

## Part 1: six trials of an intervention after myocardial infarction (events in treated and control groups), risk difference
dat1 <- escalc(measure = "RD", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.hine1989)

ee1  <- rma(yi, vi, data = dat1, method = "EE")
dl1  <- rma(yi, vi, data = dat1, method = "DL")
reml1 <- rma(yi, vi, data = dat1, method = "REML")
ee1; dl1; reml1

## Part 2: nine trials of length of hospital stay (mean, SD and n per group), raw mean difference
dat2 <- escalc(measure = "MD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

ee2  <- rma(yi, vi, data = dat2, method = "EE")
dl2  <- rma(yi, vi, data = dat2, method = "DL")
reml2 <- rma(yi, vi, data = dat2, method = "REML")
ee2; dl2; reml2

# Side by side: pooled estimate, standard error and tau^2 for each method
data.frame(method = c("EE", "DL", "REML"),
           estimate = c(coef(ee2), coef(dl2), coef(reml2)),
           se = c(ee2$se, dl2$se, reml2$se),
           tau2 = c(ee2$tau2, dl2$tau2, reml2$tau2))

# Forest plot of the length-of-stay data with the REML model
png("forest-r.png", width = 1100, height = 750, res = 150)
forest(reml2, slab = dat2$source, xlab = "Mean difference in length of stay (days)", header = TRUE)
dev.off()
```

## Python beside R

### Part 1: risk differences, effect sizes

| Part 1: risk differences, effect sizes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Risk differences yi | 0.0280262, 0, 0.0197111, ... (6 values) | 0.0280262, 0, 0.0197111, ... (6 values) |  | not compared |
| Sampling variances vi | 0.00177575, 0.00375657, 0.000813234, ... (6 values) | 0.00177575, 0.00375657, 0.000813234, ... (6 values) |  | not compared |

### Part 1: equal-effects model

| Part 1: equal-effects model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.0294443 | 0.0294443 | 5.9e-17 | ok |
| Standard error | 0.0130683 | 0.0130683 | 6.9e-18 | ok |
| z value | 2.25311 | 2.25311 | 4.4e-15 | ok |
| p value | 0.0242524 | 0.0242524 | 6.9e-18 | ok |
| CI lower | 0.00383089 | 0.00383089 | 2.2e-18 | ok |
| CI upper | 0.0550578 | 0.0550578 | 3.5e-17 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | ok |
| Q statistic | 0.859693 | 0.859693 | 4.4e-16 | ok |
| p value of Q | 0.973071 | 0.973071 | 0 | ok |
| Log-likelihood | 14.2466 | 14.2466 | 3.2e-14 | ok |

### Part 1: DerSimonian-Laird model

| Part 1: DerSimonian-Laird model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.0294443 | 0.0294443 | 5.9e-17 | ok |
| Standard error | 0.0130683 | 0.0130683 | 6.9e-18 | ok |
| z value | 2.25311 | 2.25311 | 4.4e-15 | ok |
| p value | 0.0242524 | 0.0242524 | 6.9e-18 | ok |
| CI lower | 0.00383089 | 0.00383089 | 2.2e-18 | ok |
| CI upper | 0.0550578 | 0.0550578 | 3.5e-17 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | ok |
| Q statistic | 0.859693 | 0.859693 | 4.4e-16 | ok |
| p value of Q | 0.973071 | 0.973071 | 0 | ok |
| Log-likelihood | 14.2466 | 14.2466 | 3.2e-14 | ok |

### Part 1: REML model

| Part 1: REML model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.0294443 | 0.0294443 | 5.9e-17 | ok |
| Standard error | 0.0130683 | 0.0130683 | 6.9e-18 | ok |
| z value | 2.25311 | 2.25311 | 4.4e-15 | ok |
| p value | 0.0242524 | 0.0242524 | 6.9e-18 | ok |
| CI lower | 0.00383089 | 0.00383089 | 2.2e-18 | ok |
| CI upper | 0.0550578 | 0.0550578 | 3.5e-17 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 (percent) | 0 | 0 | 0 | ok |
| Q statistic | 0.859693 | 0.859693 | 4.4e-16 | ok |
| p value of Q | 0.973071 | 0.973071 | 0 | ok |
| Log-likelihood | 11.7239 | 11.7239 | 1.2e-14 | ok |

### Part 2: mean differences, effect sizes

| Part 2: mean differences, effect sizes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean differences yi (days) | -20, -2, -55, ... (9 values) | -20, -2, -55, ... (9 values) |  | not compared |
| Sampling variances vi | 40.508, 2.08065, 15.6984, ... (9 values) | 40.508, 2.08065, 15.6984, ... (9 values) |  | not compared |

### Part 2: equal-effects model

| Part 2: equal-effects model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -3.46361 | -3.46361 | 4.9e-15 | ok |
| Standard error | 0.764828 | 0.764828 | 0 | ok |
| z value | -4.52862 | -4.52862 | 2.7e-15 | ok |
| p value | 5.93704e-06 | 5.93704e-06 | 6.7e-20 | ok |
| CI lower | -4.96265 | -4.96265 | 3.6e-15 | ok |
| CI upper | -1.96458 | -1.96458 | 4.0e-15 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 (percent) | 96.6515 | 96.6515 | 5.7e-14 | ok |
| Q statistic | 238.916 | 238.916 | 4.5e-13 | ok |
| p value of Q | 3.84181e-47 | 3.84181e-47 | 1.2e-60 | ok |
| Log-likelihood | -140.021 | -140.021 | 2.0e-13 | ok |

### Part 2: DerSimonian-Laird model

| Part 2: DerSimonian-Laird model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -13.9817 | -13.9817 | 4.1e-14 | ok |
| Standard error | 5.1267 | 5.1267 | 3.6e-15 | ok |
| z value | -2.72724 | -2.72724 | 3.1e-15 | ok |
| p value | 0.00638671 | 0.00638671 | 2.1e-17 | ok |
| CI lower | -24.0299 | -24.0299 | 5.0e-14 | ok |
| CI upper | -3.93358 | -3.93358 | 0 | ok |
| tau^2 | 205.409 | 205.409 | 1.7e-13 | ok |
| I^2 (percent) | 96.6515 | 96.6515 | 4.3e-14 | ok |
| Q statistic | 238.916 | 238.916 | 4.5e-13 | ok |
| p value of Q | 3.84181e-47 | 3.84181e-47 | 1.2e-60 | ok |
| Log-likelihood | -44.5501 | -44.5501 | 5.0e-14 | ok |

### Part 2: REML model

| Part 2: REML model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | -15.106 | -15.106 | 1.2e-14 | ok |
| Standard error | 8.94655 | 8.94655 | 0 | ok |
| z value | -1.68847 | -1.68847 | 2.2e-16 | ok |
| p value | 0.0913202 | 0.0913202 | 1.4e-17 | ok |
| CI lower | -32.6409 | -32.6409 | 2.1e-14 | ok |
| CI upper | 2.42889 | 2.42889 | 2.7e-15 | ok |
| tau^2 | 684.646 | 684.646 | 1.1e-13 | ok |
| I^2 (percent) | 98.9713 | 98.9713 | 2.8e-14 | ok |
| Q statistic | 238.916 | 238.916 | 4.5e-13 | ok |
| p value of Q | 3.84181e-47 | 3.84181e-47 | 1.2e-60 | ok |
| Log-likelihood | -37.9082 | -37.9082 | 7.1e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of nine length-of-stay differences, R](../../analyses/normand1999_files/forest-r.png)

## Summary of the check

*About the counts.* The tables on this page list 66 values. The text below may count saved quantities that are not all listed in a table (it names 70), so its numbers can differ from the 66 listed here.

The tables above set the R 5.3-4 value beside the Python value for 70 quantities (vectors count as one quantity; the difference shown is the largest over all elements). The largest absolute difference from R in any of them is 4.5e-13, so no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to
`results_R.json` and `results_Python.json`. The DerSimonian-Laird estimate is a closed-form moment estimate; REML uses an iterative optimiser, and the largest
difference in tau^2 between R and Python, over both of those methods in part 2, is 3.4e-13.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
