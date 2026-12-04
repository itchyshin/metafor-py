# Numbers checked against R: The random-effects Mantel-Haenszel method

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / The random-effects Mantel-Haenszel method</p>
```

This page is for readers who want to see how closely the numbers of [The random-effects Mantel-Haenszel method](../../notes/random-effects-mh-method.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: The random-effects Mantel-Haenszel method](../../notes/random-effects-mh-method.md)

```{raw} html
<p class="count-line" data-n="27" data-big="5.7e-14" data-bad="0"><strong>Values listed on this page: 27</strong> (Python beside R, in the tables below). Largest difference 5.7e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# The "random-effects Mantel-Haenszel" calculation, step by step (five invented trials)
library(metafor)

# Invented counts: events and group sizes in the treated and the control arm
dat <- data.frame(trial = paste("Trial", 1:5),
                  ai = c(12, 30, 8, 45, 5),   n1i = c(120, 250, 95, 400, 60),
                  ci = c(22, 34, 21, 52, 14), n2i = c(118, 245, 98, 410, 62))

# Log risk ratios and their sampling variances
dat <- escalc(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = trial)

# 1. Usual random-effects model with the DerSimonian-Laird estimate of tau^2
res_dl  <- rma(yi, vi, data = dat, method = "DL")
pred_dl <- predict(res_dl, transf = exp)

# 2. Mantel-Haenszel pooled risk ratio (a common-effect method) and its heterogeneity statistic
res_mh <- rma.mh(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)
Q_mh   <- res_mh$QE

# The same statistic by hand: inverse-variance weighted squared distances from the MH estimate
wi <- 1 / dat$vi
k  <- nrow(dat)
Q_hand <- sum(wi * (dat$yi - coef(res_mh))^2)

# 3. Put that Q into the DerSimonian-Laird formula
C       <- sum(wi) - sum(wi^2) / sum(wi)
tau2_mh <- max(0, (Q_mh - (k - 1)) / C)

# 4. Random-effects model with tau^2 fixed at that value
res_remh  <- rma(yi, vi, data = dat, tau2 = tau2_mh)
pred_remh <- predict(res_remh, transf = exp)

# Forest plot of the final model
png("forest_R.png", width = 8, height = 4.5, units = "in", res = 150)
forest(res_remh, atransf = exp, at = log(c(0.1, 0.25, 0.5, 1, 2)), xlab = "Risk ratio (log scale)",
       header = c("Trial", "Risk ratio [95% CI]"), mlab = "Random effects, tau^2 from the MH-based Q")
dev.off()
```

## Python beside R

### Effect sizes

| Effect sizes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| log risk ratios (5 trials) | -0.622943, -0.145366, -0.93399, ... (5 values) | -0.622943, -0.145366, -0.93399, ... (5 values) |  | not compared |
| sampling variances | 0.11198, 0.0546635, 0.151889, ... (5 values) | 0.11198, 0.0546635, 0.151889, ... (5 values) |  | not compared |

### Usual DerSimonian-Laird model

| Usual DerSimonian-Laird model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Q statistic (around the inverse-variance estimate) | 6.86318 | 6.86318 | 8.9e-16 | ok |
| I2 (%) | 41.718 | 41.718 | 5.7e-14 | ok |
| tau2 | 0.0613831 | 0.0613831 | 6.9e-18 | ok |
| pooled log risk ratio | -0.422181 | -0.422181 | 6.1e-16 | ok |
| standard error | 0.175083 | 0.175083 | 2.2e-16 | ok |
| pooled risk ratio | 0.655615 | 0.655615 | 0 | ok |
| risk ratio, CI lower | 0.465177 | 0.465177 | 1.7e-16 | ok |
| risk ratio, CI upper | 0.924016 | 0.924016 | 5.6e-16 | ok |
| risk ratio, prediction interval lower | 0.361755 | 0.361755 | 5.0e-16 | ok |
| risk ratio, prediction interval upper | 1.18818 | 1.18818 | 2.2e-15 | ok |

### Mantel-Haenszel step

| Mantel-Haenszel step | Python | R | Python minus R | Check |
|---|---|---|---|---|
| MH pooled log risk ratio | -0.349407 | -0.349407 | 2.2e-16 | ok |
| standard error | 0.1221 | 0.1221 | 4.0e-16 | ok |
| MH pooled risk ratio | 0.705106 | 0.705106 | 3.3e-16 | ok |
| risk ratio, CI lower | 0.555038 | 0.555038 | 3.3e-16 | ok |
| risk ratio, CI upper | 0.895749 | 0.895749 | 3.3e-16 | ok |
| Q statistic from rma.mh (around the MH estimate) | 6.8789 | 6.8789 | 4.4e-15 | ok |
| the same Q computed by hand | 6.8789 | 6.8789 | 4.4e-15 | ok |
| C, the scaling constant of the DL formula | 46.6445 | 46.6445 | 4.3e-14 | ok |
| tau2 from the MH-based Q | 0.0617202 | 0.0617202 | 2.1e-17 | ok |

### Random-effects model with tau2 fixed at the MH-based value

| Random-effects model with tau2 fixed | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 (fixed) | 0.0617202 | 0.0617202 | 2.1e-17 | ok |
| pooled log risk ratio | -0.422467 | -0.422467 | 2.2e-16 | ok |
| standard error | 0.175304 | 0.175304 | 3.6e-16 | ok |
| pooled risk ratio | 0.655428 | 0.655428 | 3.3e-16 | ok |
| risk ratio, CI lower | 0.464843 | 0.464843 | 3.9e-16 | ok |
| risk ratio, CI upper | 0.924153 | 0.924153 | 5.6e-16 | ok |
| risk ratio, prediction interval lower | 0.361168 | 0.361168 | 1.1e-16 | ok |
| risk ratio, prediction interval upper | 1.18943 | 1.18943 | 1.3e-15 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot drawn in R](../../notes/random-effects-mh-method_files/forest_R.png)

## Summary of the check

*About the counts.* The tables on this page list 27 values. The text below may count saved quantities that are not all listed in a table (it names 29), so its numbers can differ from the 27 listed here.

The tables above set the R 5.3-4 value beside the Python value for 29 quantities (a vector counts as one quantity, and the difference shown is the largest over its elements). The largest absolute difference from R is 5.7e-14. No quantity differs by more than 1e-6, the tolerance of the check column. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.
All quantities on this page are closed-form calculations (no iterative estimation is involved once tau2 is fixed), so the agreement is at the level of rounding error.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
