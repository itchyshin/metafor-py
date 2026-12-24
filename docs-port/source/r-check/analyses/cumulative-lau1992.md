# Numbers checked against R: Cumulative meta-analysis over time

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Cumulative meta-analysis over time</p>
```

This page is for readers who want to see how closely the numbers of [Cumulative meta-analysis over time](../../analyses/cumulative-lau1992.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Cumulative meta-analysis over time](../../analyses/cumulative-lau1992.md)

```{raw} html
<p class="count-line" data-n="18" data-big="5.7e-14" data-bad="0"><strong>Values listed on this page: 18</strong> (Python beside R, in the tables below). Largest difference 5.7e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Cumulative meta-analysis of 33 trials of intravenous streptokinase after myocardial infarction
library(metafor)
library(metadat)

# Log risk ratios of death (treatment versus control)
dat <- escalc(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.lau1992, slab = trial)

# Random-effects model (REML) on all 33 trials
res <- rma(yi, vi, data = dat)

# Add the trials one at a time in order of publication year
cu <- cumul(res, order = year)

# Same, but trials from the same year enter together, and the answer shown as a risk ratio
cu_year <- cumul(res, order = year, collapse = TRUE, transf = exp)

# Largest trials first (smallest sampling variance first)
cu_prec <- cumul(res, order = vi)

# Leave-one-out for comparison
l1 <- leave1out(res)
```

## Python beside R

### Random-effects model on all 33 trials (REML)

| Random-effects model on all 33 trials (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log risk ratio) | -0.229916 | -0.229916 | 1.4e-16 | ok |
| Standard error | 0.0324351 | 0.0324351 | 6.9e-17 | ok |
| tau2 | 0.000790133 | 0.000790133 | 8.3e-18 | ok |
| I2 (percent) | 2.04567 | 2.04567 | 2.0e-14 | ok |
| H2 | 1.02088 | 1.02088 | 3.6e-15 | ok |
| QE | 38.4942 | 38.4942 | 5.7e-14 | ok |
| p value of QE | 0.19914 | 0.19914 | 1.7e-15 | ok |

### cumul(): trials added in year order

| cumul(): trials added in year order | Python (last step) | R (last step) | Python minus R | Check |
|---|---|---|---|---|
| Number of trials included (k) | 33 | 33 | 0 | ok |
| Estimate (log risk ratio) | -0.229916 | -0.229916 | ≤ 6.7e-16 | ok |
| Standard error | 0.0324351 | 0.0324351 | ≤ 4.2e-15 | ok |
| z value | -7.0885 | -7.0885 | 5.3e-15 | ok |
| p value | 1.35572e-12 | 1.35572e-12 | ≤ 4.7e-16 | ok |
| CI lower | -0.293488 | -0.293488 | ≤ 9.3e-15 | ok |
| CI upper | -0.166345 | -0.166345 | ≤ 5.3e-15 | ok |
| Q | 38.4942 | 38.4942 | 5.7e-14 | ok |
| p value of Q | 0.19914 | 0.19914 | 1.7e-15 | ok |
| tau2 | 0.000790133 | 0.000790133 | ≤ 3.9e-16 | ok |
| I2 (percent) | 2.04567 | 2.04567 | ≤ 7.5e-14 | ok |
| H2 | 1.02088 | 1.02088 | ≤ 5.6e-15 | ok |
| Order of trials (labels) | same as R: True | 33 labels |  | not compared |

### cumul(): same year together (collapse), shown as risk ratio (transf = exp)

| cumul(): same year together (collapse), shown as risk ratio (transf = exp) | Python (last step) | R (last step) | Python minus R | Check |
|---|---|---|---|---|
| Number of trials included (k) | 33 | 33 | 0 | ok |
| Estimate (log risk ratio) | 0.7946 | 0.7946 | ≤ 5.6e-16 | ok |
| z value | -7.0885 | -7.0885 | 5.3e-15 | ok |
| p value | 1.35572e-12 | 1.35572e-12 | ≤ 4.7e-16 | ok |
| CI lower | 0.745658 | 0.745658 | ≤ 1.5e-15 | ok |
| CI upper | 0.846754 | 0.846754 | ≤ 1.0e-14 | ok |
| Q | 38.4942 | 38.4942 | 5.7e-14 | ok |
| p value of Q | 0.19914 | 0.19914 | 1.7e-15 | ok |
| tau2 | 0.000790133 | 0.000790133 | ≤ 3.9e-16 | ok |
| I2 (percent) | 2.04567 | 2.04567 | ≤ 7.3e-14 | ok |
| H2 | 1.02088 | 1.02088 | ≤ 4.9e-15 | ok |
| Order of trials (labels) | same as R: True | 13 labels |  | not compared |

### cumul(): largest trials first (order by sampling variance)

| cumul(): largest trials first (order by sampling variance) | Python (last step) | R (last step) | Python minus R | Check |
|---|---|---|---|---|
| Number of trials included (k) | 33 | 33 | 0 | ok |
| Estimate (log risk ratio) | -0.229916 | -0.229916 | ≤ 6.4e-16 | ok |
| Standard error | 0.0324351 | 0.0324351 | ≤ 6.9e-17 | ok |
| z value | -7.0885 | -7.0885 | 3.6e-15 | ok |
| p value | 1.35572e-12 | 1.35572e-12 | ≤ 2.2e-19 | ok |
| CI lower | -0.293488 | -0.293488 | ≤ 9.4e-16 | ok |
| CI upper | -0.166345 | -0.166345 | ≤ 7.8e-16 | ok |
| Q | 38.4942 | 38.4942 | ≤ 7.1e-14 | ok |
| p value of Q | 0.19914 | 0.19914 | ≤ 3.2e-15 | ok |
| tau2 | 0.000790133 | 0.000790133 | 1.1e-19 | ok |
| I2 (percent) | 2.04567 | 2.04567 | ≤ 7.1e-14 | ok |
| H2 | 1.02088 | 1.02088 | ≤ 4.7e-15 | ok |
| Order of trials (labels) | same as R: True | 33 labels |  | not compared |

### leave1out(): drop each trial in turn

| leave1out(): drop each trial in turn | Python (last step) | R (last step) | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log risk ratio) | -0.227954 | -0.227954 | ≤ 5.6e-16 | ok |
| Standard error | 0.0324896 | 0.0324896 | ≤ 9.0e-17 | ok |
| z value | -7.0162 | -7.0162 | ≤ 2.0e-14 | ok |
| p value | 2.27981e-12 | 2.27981e-12 | ≤ 3.8e-19 | ok |
| CI lower | -0.291632 | -0.291632 | ≤ 6.7e-16 | ok |
| CI upper | -0.164275 | -0.164275 | ≤ 7.5e-16 | ok |
| Q | 36.2992 | 36.2992 | ≤ 9.2e-14 | ok |
| p value of Q | 0.235231 | 0.235231 | ≤ 2.3e-15 | ok |
| tau2 | 0.000797365 | 0.000797365 | ≤ 2.9e-17 | ok |
| I2 (percent) | 2.12418 | 2.12418 | ≤ 7.1e-14 | ok |
| H2 | 1.0217 | 1.0217 | ≤ 4.9e-15 | ok |
| Order of trials (labels) | same as R: True | 33 labels |  | not compared |

### The cumulative path by year (R values)

| Year | Trials so far | Cumulative risk ratio | 95% CI | tau2 | I2 (percent) |
|---|---|---|---|---|---|
| 1959 | 1 | 0.229 | 0.030 to 1.750 | 0.0000 | 0.0 |
| 1963 | 2 | 0.469 | 0.182 to 1.208 | 0.0000 | 0.0 |
| 1969 | 3 | 0.774 | 0.317 to 1.887 | 0.3121 | 50.6 |
| 1971 | 6 | 0.892 | 0.654 to 1.216 | 0.0471 | 33.4 |
| 1973 | 8 | 0.801 | 0.615 to 1.043 | 0.0496 | 37.5 |
| 1974 | 9 | 0.836 | 0.637 to 1.097 | 0.0614 | 40.2 |
| 1975 | 11 | 0.850 | 0.671 to 1.078 | 0.0430 | 29.9 |
| 1976 | 13 | 0.863 | 0.706 to 1.055 | 0.0273 | 21.9 |
| 1977 | 18 | 0.843 | 0.710 to 1.001 | 0.0359 | 30.6 |
| 1979 | 19 | 0.826 | 0.701 to 0.973 | 0.0342 | 29.7 |
| 1986 | 26 | 0.819 | 0.733 to 0.915 | 0.0093 | 14.0 |
| 1987 | 29 | 0.808 | 0.723 to 0.904 | 0.0108 | 14.6 |
| 1988 | 33 | 0.795 | 0.746 to 0.847 | 0.0008 | 2.0 |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Cumulative forest plot of the streptokinase trials, R](../../analyses/cumulative-lau1992_files/fig1_cumulative-lau1992_R.png)

![Cumulative risk ratio by publication year, R](../../analyses/cumulative-lau1992_files/fig2_cumulative-lau1992_R.png)

## Summary of the check

The tables above set the R value beside the Python value for 53 columns or quantities. The largest absolute difference from R in any of them, over all
steps, is 9.2e-14; no quantity differs by more than 1e-6, and the order in which the trials are added is identical in R and Python
(this includes the trials that tie on year, which enter in the order of the data). The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
