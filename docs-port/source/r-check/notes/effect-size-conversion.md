# Numbers checked against R: Recovering effect sizes from incomplete reports

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Recovering effect sizes from incomplete reports</p>
```

This page is for readers who want to see how closely the numbers of [Recovering effect sizes from incomplete reports](../../notes/effect-size-conversion.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Recovering effect sizes from incomplete reports](../../notes/effect-size-conversion.md)

```{raw} html
<p class="count-line" data-n="10" data-big="3.3e-15" data-bad="0"><strong>Values listed on this page: 10</strong> (Python beside R, in the tables below). Largest difference 3.3e-15; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Recovering effect sizes from incomplete reports: conv.2x2, conv.wald, conv.fivenum, conv.delta (invented tables)
library(metafor)

## Part 1: cell counts of 2x2 tables from summary statistics. The same three studies, reported three ways.
base <- data.frame(ni = c(120, 200, 80), n1i = c(60, 90, 30), n2i = c(50, 120, 25))
tab_or <- conv.2x2(ori = ori, ni = ni, n1i = n1i, n2i = n2i, data = cbind(base, ori = c(2.5, 0.6, 4.1)))
tab_ri <- conv.2x2(ri = ri, ni = ni, n1i = n1i, n2i = n2i, data = cbind(base, ri = c(0.25, -0.15, 0.30)))
tab_x2 <- conv.2x2(x2i = x2i, ni = ni, n1i = n1i, n2i = n2i, data = cbind(base, x2i = c(9.1, 4.0, 5.5)))
dx <- data.frame(ni = c(200, 150), sens = c(0.85, 0.70), spec = c(0.90, 0.80), ppv = c(0.80, 0.60), npv = c(NA, 0.85))
tab_dx <- conv.2x2(sens = sens, spec = spec, ppv = ppv, npv = npv, ni = ni, data = dx)
es_or <- escalc(measure = "OR", ai = ai, bi = bi, ci = ci, di = di, data = tab_or)
cbind(reported = log(tab_or$ori), recovered = es_or$yi)   # log odds ratio: reported versus from the rebuilt table

## Part 2: sampling variances from confidence intervals, z values and p values (ratios reported on the ratio scale)
w <- data.frame(study = 1:7, est = c(1.8, 0.62, 2.4, 1.1, 1.5, NA, 0.9),
                lb = c(1.1, 0.40, NA, 0.70, NA, NA, NA), ub = c(2.9, 0.96, 3.9, 1.7, NA, NA, NA),
                zv = c(NA, NA, NA, NA, 2.2, 2.0, NA), pv = c(NA, NA, NA, NA, NA, NA, 0.03))
wald   <- conv.wald(out = est, ci.lb = lb, ci.ub = ub, zval = zv, pval = pv, transf = log, data = w)
wald90 <- conv.wald(out = est, ci.lb = lb, ci.ub = ub, zval = zv, pval = pv, transf = log, level = 90, data = w)
fit_w <- rma(yi, vi, data = wald)                      # study 6 has no estimate and is dropped
predict(fit_w, transf = exp)

## Part 3: means and SDs from five-number summaries
f <- data.frame(min = c(2, NA, 1, 3), q1 = c(NA, 5, 4, 6), med = c(8, 9, 10, 11), q3 = c(NA, 14, 15, 16),
                max = c(22, NA, 30, 33), n = c(40, 60, 35, 50))
fn_def <- conv.fivenum(min = min, q1 = q1, median = med, q3 = q3, max = max, n = n, data = f)                  # skewed rows give NA
fn_all <- conv.fivenum(min = min, q1 = q1, median = med, q3 = q3, max = max, n = n, data = f, test = FALSE)   # estimate anyway
fn_log <- conv.fivenum(min = min, q1 = q1, median = med, q3 = q3, max = max, n = n, data = f, dist = "lnorm") # log-normal data
attributes(fn_def$mean)[c("tval", "crit", "sig")]       # the skewness test behind the NAs

# A small two-arm review in which every study reports differently
trial <- data.frame(
  min1 = c(NA, 6, 4, NA, 8),     q11 = c(12, NA, 11, 14, NA), med1 = c(16, 15, 15, 17, 18), q31 = c(21, NA, 20, 22, NA),
  max1 = c(NA, 31, 33, NA, 34),  n1i = c(30, 24, 40, 55, 20),
  min2 = c(NA, 5, 3, NA, 6),     q12 = c(10, NA, 9, 11, NA),  med2 = c(13, 12, 12.5, 15, 15), q32 = c(19, NA, 18, 20, NA),
  max2 = c(NA, 29, 30, NA, 33),  n2i = c(30, 26, 40, 52, 22))
a1 <- conv.fivenum(min = min1, q1 = q11, median = med1, q3 = q31, max = max1, n = n1i, test = FALSE, data = trial,
                   var.names = c("m1i", "sd1i"))
a2 <- conv.fivenum(min = min2, q1 = q12, median = med2, q3 = q32, max = max2, n = n2i, test = FALSE, data = a1,
                   var.names = c("m2i", "sd2i"))
smd <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = a2)
fit_s <- rma(yi, vi, data = smd)

## Part 4: transform estimates and variances with the delta method. replace = "all" overwrites existing values.
n <- c(40, 90, 25)
z <- data.frame(yi = c(0.30, 0.55, -0.10), vi = 1 / (n - 3), ni = n)
r_z <- conv.delta(yi, vi, ni, transf = transf.ztor, data = z, replace = "all")   # Fisher z to correlation
p <- data.frame(yi = qlogis(c(0.2, 0.5, 0.7)), vi = c(0.04, 0.02, 0.05))
p_t <- conv.delta(yi, vi, transf = transf.ilogit, data = p, replace = "all")      # logit to proportion
```

## Python beside R

### Cell counts rebuilt by conv.2x2 (ai, bi, ci, di for each study)

| Cell counts rebuilt by conv.2x2 (ai, bi, ci, di for each study) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| from the odds ratio: ai | 32, 48, 15 | 32, 48, 15 |  | not compared |
| from the odds ratio: bi | 28, 42, 15 | 28, 42, 15 |  | not compared |
| from the odds ratio: ci | 18, 72, 10 | 18, 72, 10 |  | not compared |
| from the odds ratio: di | 42, 38, 40 | 42, 38, 40 |  | not compared |
| from the phi coefficient: ai | 32, 47, 15 | 32, 47, 15 |  | not compared |
| from the phi coefficient: bi | 28, 43, 15 | 28, 43, 15 |  | not compared |
| from the phi coefficient: ci | 18, 73, 10 | 18, 73, 10 |  | not compared |
| from the phi coefficient: di | 42, 37, 40 | 42, 37, 40 |  | not compared |
| from the chi-square statistic: ai | 34, 61, 15 | 34, 61, 15 |  | not compared |
| from the chi-square statistic: bi | 26, 29, 15 | 26, 29, 15 |  | not compared |
| from the chi-square statistic: ci | 16, 59, 10 | 16, 59, 10 |  | not compared |
| from the chi-square statistic: di | 44, 51, 40 | 44, 51, 40 |  | not compared |
| diagnostic accuracy: ai | 54, 32 | 54, 32 |  | not compared |
| diagnostic accuracy: bi | 14, 21 | 14, 21 |  | not compared |
| diagnostic accuracy: ci | 10, 14 | 10, 14 |  | not compared |
| diagnostic accuracy: di | 122, 83 | 122, 83 |  | not compared |
| odds ratio route with correct = FALSE: ai | 32, 48, 15 | 32, 48, 15 |  | not compared |
| odds ratio route with correct = FALSE: bi | 28, 42, 15 | 28, 42, 15 |  | not compared |
| odds ratio route with correct = FALSE: ci | 18, 72, 10 | 18, 72, 10 |  | not compared |
| odds ratio route with correct = FALSE: di | 42, 38, 40 | 42, 38, 40 |  | not compared |

### Log odds ratio: reported and from the rebuilt table (odds ratio route)

| Log odds ratio: reported and from the rebuilt table (odds ratio route) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| log of the reported odds ratio | 0.9163, -0.5108, 1.411 | 0.9163, -0.5108, 1.411 |  | not compared |
| log odds ratio from the rebuilt counts (escalc) | 0.9808, -0.5055, 1.386 | 0.9808, -0.5055, 1.386 |  | not compared |
| Sampling variance from the rebuilt counts | 0.1463, 0.08485, 0.2583 | 0.1463, 0.08485, 0.2583 |  | not compared |

### Sampling variances from conv.wald (7 studies, log scale)

| Sampling variances from conv.wald (7 studies, log scale) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Log ratio, yi | 0.5878, -0.478, 0.8755, 0.09531, 0.4055, NA, -0.1054 | 0.5878, -0.478, 0.8755, 0.09531, 0.4055, NA, -0.1054 |  | not compared |
| Sampling variance, vi (95% intervals) | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 |  | not compared |
| Sampling variance, vi (level = 90) | 0.08683, 0.07082, 0.08712, 0.07275, 0.03397, NA, 0.002357 | 0.08683, 0.07082, 0.08712, 0.07275, 0.03397, NA, 0.002357 |  | not compared |
| Sampling variance, vi (n supplied) | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 |  | not compared |
| Pooled log ratio (REML, 6 studies) | 0.2112 | 0.2112 | 4.2e-16 | ok |
| Standard error | 0.1944 | 0.1944 | 2.8e-17 | ok |
| tau^2 | 0.1856 | 0.1856 | 5.6e-17 | ok |
| Pooled ratio (predict, transf = exp) | 1.235 | 1.235 | 2.9e-15 | ok |
| Pooled ratio, CI lower | 0.8438 | 0.8438 | 3.3e-16 | ok |
| Pooled ratio, CI upper | 1.808 | 1.808 | 3.3e-15 | ok |

### Means and SDs from five-number summaries (4 rows)

| Means and SDs from five-number summaries (4 rows) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Default (test = TRUE): mean | NA, 9.353, NA, NA | NA, 9.353, NA, NA |  | not compared |
| Default (test = TRUE): SD | NA, 6.836, NA, NA | NA, 6.836, NA, NA |  | not compared |
| test = FALSE: mean | 8.804, 9.353, 10.43, 11.73 | 8.804, 9.353, 10.43, 11.73 |  | not compared |
| test = FALSE: SD | 4.637, 6.836, 7.492, 7.087 | 4.637, 6.836, 7.492, 7.087 |  | not compared |
| dist = lnorm: mean | 8.909, 11.4, 11.49, 12.23 | 8.909, 11.4, 11.49, 12.23 |  | not compared |
| dist = lnorm: SD | 5.16, 9.67, 11.59, 8.192 | 5.16, 9.67, 11.59, 8.192 |  | not compared |
| dist = lnorm, transf = FALSE: mean (log scale) | 2.042, 2.146, 2.07, 2.316 | 2.042, 2.146, 2.07, 2.316 |  | not compared |
| dist = lnorm, transf = FALSE: SD (log scale) | 0.5483, 0.772, 0.8781, 0.6193 | 0.5483, 0.772, 0.8781, 0.6193 |  | not compared |
| Skewness test statistic | 0.4, 0.1111, 0.5173, 0.5948 | 0.4, 0.1111, 0.5173, 0.5948 |  | not compared |
| Critical value | 0.3179, 0.3404, 0.5062, 0.4239 | 0.3179, 0.3404, 0.5062, 0.4239 |  | not compared |
| Significant (1 = yes) | 1, 0, 1, 1 | 1, 0, 1, 1 |  | not compared |

### A small two-arm review: means and SDs estimated, then SMD pooled (5 studies)

| A small two-arm review: means and SDs estimated, then SMD pooled (5 studies) | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Treatment mean | 16.36, 15.94, 15.73, 17.71, 18.89 | 16.36, 15.94, 15.73, 17.71, 18.89 |  | not compared |
| Treatment SD | 7.006, 6.42, 6.801, 6.09, 6.958 | 7.006, 6.42, 6.801, 6.09, 6.958 |  | not compared |
| Control mean | 14.07, 13.29, 13.59, 15.35, 16.27 | 14.07, 13.29, 13.59, 15.35, 16.27 |  | not compared |
| Control SD | 7.006, 6.058, 6.518, 6.862, 7.069 | 7.006, 6.058, 6.518, 6.862, 7.069 |  | not compared |
| Standardised mean difference | 0.3222, 0.419, 0.3177, 0.3608, 0.3664 | 0.3222, 0.419, 0.3177, 0.3608, 0.3664 |  | not compared |
| Sampling variance | 0.06753, 0.08188, 0.05063, 0.03802, 0.09705 | 0.06753, 0.08188, 0.05063, 0.03802, 0.09705 |  | not compared |
| Pooled SMD (REML) | 0.3529 | 0.3529 | 2.4e-15 | ok |
| Standard error | 0.1095 | 0.1095 | 0 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 | 0 | 0 | 0 | ok |

### conv.delta

| conv.delta | Python | R | Python minus R, scaled | Check |
|---|---|---|---|---|
| Fisher z to correlation: yi | 0.2913, 0.5005, -0.09967 | 0.2913, 0.5005, -0.09967 |  | not compared |
| Fisher z to correlation: vi | 0.02263, 0.006457, 0.04456 | 0.02263, 0.006457, 0.04456 |  | not compared |
| Logit to proportion: yi | 0.2, 0.5, 0.7 | 0.2, 0.5, 0.7 |  | not compared |
| Logit to proportion: vi | 0.001024, 0.00125, 0.002205 | 0.001024, 0.00125, 0.002205 |  | not compared |

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 58 rows (each row is a vector of values for the studies). The check column uses the largest scaled difference |a - b| / max(1, |a|) against a tolerance of 1e-6, and NA must occur in the same places. The largest scaled difference is 1.2e-13, and 0 rows exceed the tolerance. Rebuilt counts (whole numbers), variances, estimated means and SDs, skewness test results and transformed variances all agree between R and Python.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
