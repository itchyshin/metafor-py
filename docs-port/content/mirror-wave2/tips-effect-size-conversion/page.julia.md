# Recovering effect sizes from incomplete reports

## Description

Published studies rarely report what a meta-analysis needs. One gives a two-by-two table, another only an odds ratio and the sample margins, a third a confidence interval, a fourth a median with a range. metafor has a family of `conv` functions that turn such partial reports into the inputs of `escalc()` and `rma()`: `conv.2x2()` rebuilds cell counts, `conv.wald()` gets sampling variances from confidence intervals and test statistics, `conv.fivenum()` estimates means and standard deviations from five-number summaries, and `conv.delta()` transforms an estimate and its variance to another scale. All four fill in only what is missing (`replace = "ifna"` is the default) and return the data with the new columns appended.

This page works through each function on small invented tables, so that no real study is misrepresented, and shows how the pieces fit together in a review where every study reports differently. The same steps run in R metafor 5.3-4 and metafor for Julia, with DataFrames.jl in Julia. Treat reconstructed values as approximations: they are less certain than values reported directly, and a sensitivity analysis that leaves them out is good practice.

Versions: R metafor 5.3-4, Julia Metafor.

## Steps

1. Part 1, `conv.2x2()`: rebuild the cell counts of three studies from an odds ratio, a phi coefficient or a chi-square statistic plus the total and the two margins, and of two diagnostic studies from sensitivity, specificity and predictive values. Check how close the odds ratio of the rebuilt table is to the reported one.
2. Part 2, `conv.wald()`: get log ratios and sampling variances from seven studies that report a ratio with a confidence interval, with only one bound, with a z value or with a p value; change the confidence level; pool the studies that can be used.
3. Part 3, `conv.fivenum()`: estimate means and SDs from minimum, quartiles, median and maximum, in the combinations that studies report; see why the default returns missing values for skewed summaries and how `test`, `dist` and `transf` change that. Then run a small two-arm review, build standardised mean differences with `escalc()` and pool them with `rma()`.
4. Part 4, `conv.delta()`: transform Fisher z values to correlations and logits to proportions together with their variances.

### Julia

```julia
# Recovering effect sizes from incomplete reports: conv_2x2, conv_wald, conv_fivenum, conv_delta (invented tables)
using Metafor, DataFrames

nan = NaN
col(r, k) = Float64.(coalesce.(Metafor.getcol(r, k), NaN))     # a column of a conv_* result as a plain vector

## Part 1: cell counts of 2x2 tables from summary statistics. The same three studies, reported three ways.
base = DataFrame(ni = [120.0, 200, 80], n1i = [60.0, 90, 30], n2i = [50.0, 120, 25])
tab_or = conv_2x2(; ori = [2.5, 0.6, 4.1], ni = base.ni, n1i = base.n1i, n2i = base.n2i)
tab_ri = conv_2x2(; ri = [0.25, -0.15, 0.30], ni = base.ni, n1i = base.n1i, n2i = base.n2i)
tab_x2 = conv_2x2(; x2i = [9.1, 4.0, 5.5], ni = base.ni, n1i = base.n1i, n2i = base.n2i)
dx = DataFrame(ni = [200.0, 150], sens = [0.85, 0.70], spec = [0.90, 0.80], ppv = [0.80, 0.60], npv = [nan, 0.85])
tab_dx = conv_2x2(; sens = dx.sens, spec = dx.spec, ppv = dx.ppv, npv = dx.npv, ni = dx.ni)
es_or = escalc("OR"; ai = col(tab_or, "ai"), bi = col(tab_or, "bi"), ci = col(tab_or, "ci"), di = col(tab_or, "di"))
println(hcat(log.([2.5, 0.6, 4.1]), es_or.yi))                 # log odds ratio: reported versus from the rebuilt table

## Part 2: sampling variances from confidence intervals, z values and p values (ratios reported on the ratio scale)
w = DataFrame(study = 1:7, est = [1.8, 0.62, 2.4, 1.1, 1.5, nan, 0.9],
              lb = [1.1, 0.40, nan, 0.70, nan, nan, nan], ub = [2.9, 0.96, 3.9, 1.7, nan, nan, nan],
              zv = [nan, nan, nan, nan, 2.2, 2.0, nan], pv = [nan, nan, nan, nan, nan, nan, 0.03])
wald   = conv_wald(; out = w.est, ci_lb = w.lb, ci_ub = w.ub, zval = w.zv, pval = w.pv, transf = log)
wald90 = conv_wald(; out = w.est, ci_lb = w.lb, ci_ub = w.ub, zval = w.zv, pval = w.pv, transf = log, level = 90)
ok = .!isnan.(col(wald, "yi"))                                  # study 6 has no estimate: drop it
fit_w = rma(col(wald, "yi")[ok], col(wald, "vi")[ok])
println(predict(fit_w; transf = exp).pred)

## Part 3: means and SDs from five-number summaries
f = DataFrame(min = [2.0, nan, 1, 3], q1 = [nan, 5, 4, 6.0], med = [8.0, 9, 10, 11], q3 = [nan, 14, 15, 16.0],
              max = [22.0, nan, 30, 33], n = [40.0, 60, 35, 50])
fiv = (min = f.min, q1 = f.q1, median = f.med, q3 = f.q3, max = f.max, n = f.n)
fn_def = conv_fivenum(; fiv...)                                 # skewed rows give missing values
fn_all = conv_fivenum(; fiv..., test = false)                   # estimate anyway
fn_log = conv_fivenum(; fiv..., dist = "lnorm")                 # log-normal data
println(fn_def.colattrs[findfirst(==("mean"), fn_def.names)])                       # the skewness test behind the missing values

# A small two-arm review in which every study reports differently
trial = DataFrame(
    min1 = [nan, 6, 4, nan, 8.0],   q11 = [12.0, nan, 11, 14, nan], med1 = [16.0, 15, 15, 17, 18], q31 = [21.0, nan, 20, 22, nan],
    max1 = [nan, 31, 33, nan, 34.0], n1i = [30.0, 24, 40, 55, 20],
    min2 = [nan, 5, 3, nan, 6.0],   q12 = [10.0, nan, 9, 11, nan],  med2 = [13.0, 12, 12.5, 15, 15], q32 = [19.0, nan, 18, 20, nan],
    max2 = [nan, 29, 30, nan, 33.0], n2i = [30.0, 26, 40, 52, 22])
a1 = conv_fivenum(; min = trial.min1, q1 = trial.q11, median = trial.med1, q3 = trial.q31, max = trial.max1, n = trial.n1i,
                  test = false, var_names = ["m1i", "sd1i"])
a2 = conv_fivenum(; min = trial.min2, q1 = trial.q12, median = trial.med2, q3 = trial.q32, max = trial.max2, n = trial.n2i,
                  test = false, var_names = ["m2i", "sd2i"])
smd = escalc("SMD"; m1i = col(a1, "m1i"), sd1i = col(a1, "sd1i"), n1i = trial.n1i, m2i = col(a2, "m2i"), sd2i = col(a2, "sd2i"), n2i = trial.n2i)
fit_s = rma(Float64.(smd.yi), Float64.(smd.vi))

## Part 4: transform estimates and variances with the delta method. replace = "all" overwrites existing values.
n = [40.0, 90, 25]
z = DataFrame(yi = [0.30, 0.55, -0.10], vi = 1 ./ (n .- 3), ni = n)
r_z = conv_delta(; yi = z.yi, vi = z.vi, ni = z.ni, transf = transf_ztor, replace = "all")      # Fisher z to correlation
p = DataFrame(yi = log.([0.2, 0.5, 0.7] ./ (1 .- [0.2, 0.5, 0.7])), vi = [0.04, 0.02, 0.05])
p_t = conv_delta(; yi = p.yi, vi = p.vi, transf = transf_ilogit, replace = "all")               # logit to proportion
```

### R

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

The scripts that produced the saved results (`conversion.R`, `conversion.jl`) run these snippets and write the numbers to `results_R.json` and `results_Julia.json`; they also run three options that the snippets do not show (`correct = FALSE` in `conv.2x2()`, `n` in `conv.wald()` and `transf = FALSE` in `conv.fivenum()`) and try the methods of `conv.fivenum()` that need other R packages. In Julia the functions take keyword arguments with vectors, and a helper (`col`) turns a column into a plain vector. Missing values are `NA` in R and `NaN` in Julia (results come back as `missing`, which `col()` turns into `NaN`).

## Results

**Part 1.** The three routes use the same margins, yet rebuild different tables, because each statistic carries different information. For the second study (total 200, margins 90 and 120) the odds ratio of 0.6 gives cells [48, 42, 72, 38], the phi coefficient gives [47, 43, 73, 37] and the chi-square statistic gives [61, 29, 59, 51]. The log odds ratio of the rebuilt table is not the reported one: 0.981 against 0.916 for the first study, -0.506 against -0.511 for the second, because counts are whole numbers. The diagnostic route finds the counts by optimisation so that sensitivity, specificity and the predictive values match as well as possible.

### Cell counts rebuilt by conv.2x2 (ai, bi, ci, di for each study)

| Cell counts rebuilt by conv.2x2 (ai, bi, ci, di for each study) | Julia | R | Julia minus R, scaled | Check |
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

| Log odds ratio: reported and from the rebuilt table (odds ratio route) | Julia | R | Julia minus R, scaled | Check |
|---|---|---|---|---|
| log of the reported odds ratio | 0.9163, -0.5108, 1.411 | 0.9163, -0.5108, 1.411 |  | not compared |
| log odds ratio from the rebuilt counts (escalc) | 0.9808, -0.5055, 1.386 | 0.9808, -0.5055, 1.386 |  | not compared |
| Sampling variance from the rebuilt counts | 0.1463, 0.08485, 0.2583 | 0.1463, 0.08485, 0.2583 |  | not compared |

**Part 2.** The variance comes from whichever information is present, in this order: the interval, then the z value, then the p value. Studies 1, 2 and 4 give both bounds; study 3 gives only the upper bound, so the variance comes from the distance to the estimate; study 5 gives a z value of 2.2, study 7 a p value of 0.03. Study 6 has a z value but no estimate, so nothing can be recovered and its row stays missing. If the same intervals are read as 90% intervals the variances change (for study 1 from 0.0612 to 0.0868): a 90% interval of the same width covers fewer standard errors, so it implies a larger variance. Supplying the sample sizes with `n` made no difference to the variances in either language for this table. The pooled ratio from the six usable studies is 1.235 (95% interval 0.844 to 1.808), with tau^2 = 0.186.

### Sampling variances from conv.wald (7 studies, log scale)

| Sampling variances from conv.wald (7 studies, log scale) | Julia | R | Julia minus R, scaled | Check |
|---|---|---|---|---|
| Log ratio, yi | 0.5878, -0.478, 0.8755, 0.09531, 0.4055, NA, -0.1054 | 0.5878, -0.478, 0.8755, 0.09531, 0.4055, NA, -0.1054 |  | not compared |
| Sampling variance, vi (95% intervals) | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 |  | not compared |
| Sampling variance, vi (level = 90) | 0.08683, 0.07082, 0.08712, 0.07275, 0.03397, NA, 0.002357 | 0.08683, 0.07082, 0.08712, 0.07275, 0.03397, NA, 0.002357 |  | not compared |
| Sampling variance, vi (n supplied) | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 |  | not compared |
| Pooled log ratio (REML, 6 studies) | 0.2112 | 0.2112 | 4.4e-16 | ok |
| Standard error | 0.1944 | 0.1944 | 5.6e-17 | ok |
| tau^2 | 0.1856 | 0.1856 | 1.9e-16 | ok |
| Pooled ratio (predict, transf = exp) | 1.235 | 1.235 | 2.9e-15 | ok |
| Pooled ratio, CI lower | 0.8438 | 0.8438 | 1.1e-15 | ok |
| Pooled ratio, CI upper | 1.808 | 1.808 | 4.3e-15 | ok |

**Part 3.** The default of `conv.fivenum()` has a safeguard: with `test = TRUE` a study is excluded when a skewness test is significant, because the formulas assume roughly normal data. Here the test statistics are 0.400, 0.111, 0.517 and 0.595 against critical values of 0.318, 0.340, 0.506 and 0.424, so three of the four rows are flagged and return missing values. With `test = FALSE` all four rows get estimates (means 8.80, 9.35, 10.43, 11.73); with `dist = "lnorm"` they are estimated as log-normal data and are higher (8.91, 11.40, 11.49, 12.23), with larger SDs in every row. Which assumption is right depends on the outcome; the point of the page is that the choice moves the numbers, not that either is correct for these invented data.

### Means and SDs from five-number summaries (4 rows)

| Means and SDs from five-number summaries (4 rows) | Julia | R | Julia minus R, scaled | Check |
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

The two-arm review has five studies that report a mix of min / median / max, quartiles or all five values for each arm. All of them get means and SDs with `test = FALSE`, giving five standardised mean differences between 0.32 and 0.42; the pooled SMD is 0.353 (standard error 0.110), with tau^2 = 0.000 and I^2 = 0.0%. Estimated means and SDs are more variable than reported ones, so these sampling variances are somewhat too small.

### A small two-arm review: means and SDs estimated, then SMD pooled (5 studies)

| A small two-arm review: means and SDs estimated, then SMD pooled (5 studies) | Julia | R | Julia minus R, scaled | Check |
|---|---|---|---|---|
| Treatment mean | 16.36, 15.94, 15.73, 17.71, 18.89 | 16.36, 15.94, 15.73, 17.71, 18.89 |  | not compared |
| Treatment SD | 7.006, 6.42, 6.801, 6.09, 6.958 | 7.006, 6.42, 6.801, 6.09, 6.958 |  | not compared |
| Control mean | 14.07, 13.29, 13.59, 15.35, 16.27 | 14.07, 13.29, 13.59, 15.35, 16.27 |  | not compared |
| Control SD | 7.006, 6.058, 6.518, 6.862, 7.069 | 7.006, 6.058, 6.518, 6.862, 7.069 |  | not compared |
| Standardised mean difference | 0.3222, 0.419, 0.3177, 0.3608, 0.3664 | 0.3222, 0.419, 0.3177, 0.3608, 0.3664 |  | not compared |
| Sampling variance | 0.06753, 0.08188, 0.05063, 0.03802, 0.09705 | 0.06753, 0.08188, 0.05063, 0.03802, 0.09705 |  | not compared |
| Pooled SMD (REML) | 0.3529 | 0.3529 | 2.9e-15 | ok |
| Standard error | 0.1095 | 0.1095 | 0 | ok |
| tau^2 | 0 | 0 | 0 | ok |
| I^2 | 0 | 0 | 0 | ok |

**Part 4.** A Fisher z of 0.30 with variance 0.0270 (n = 40) becomes a correlation of 0.2913 with variance 0.0226; the variance is multiplied by the squared derivative, here (1 - r^2)^2. The default `replace = "ifna"` would leave yi and vi untouched when they already exist, which is why the snippets pass `replace = "all"`.

### conv.delta

| conv.delta | Julia | R | Julia minus R, scaled | Check |
|---|---|---|---|---|
| Fisher z to correlation: yi | 0.2913, 0.5005, -0.09967 | 0.2913, 0.5005, -0.09967 |  | not compared |
| Fisher z to correlation: vi | 0.02263, 0.006457, 0.04456 | 0.02263, 0.006457, 0.04456 |  | not compared |
| Logit to proportion: yi | 0.2, 0.5, 0.7 | 0.2, 0.5, 0.7 |  | not compared |
| Logit to proportion: vi | 0.001024, 0.00125, 0.002205 | 0.001024, 0.00125, 0.002205 |  | not compared |

## Compared with R

The tables set the R 5.3-4 value beside the Julia value for 58 rows (each row is a vector of values for the studies). The check column uses the largest scaled difference |a - b| / max(1, |a|) against a tolerance of 1e-6, and NA must occur in the same places. The largest scaled difference is 1.2e-13, and 0 rows exceed the tolerance. Rebuilt counts (whole numbers), variances, estimated means and SDs, skewness test results and transformed variances all agree between R and Julia.

## How to read it

- **Which route to take for a 2x2 table.** All routes need the total and both margins. The odds ratio, phi coefficient and chi-square statistic each lead to a different table (Part 1), so take the statistic the study reports most directly. The rebuilt table is an approximation: keep a note of which studies were rebuilt.
- **Intervals first.** `conv.wald()` prefers a confidence interval over a z value and a z value over a p value. With one bound only, the distance from the estimate is used, which is often more accurate for rounded, log-transformed bounds. A reported estimate is needed when only a test statistic is available: dividing by the test statistic gives the standard error.
- **Transform before you convert.** Ratios have symmetric intervals on the log scale, so pass `transf = log` and pool log ratios. A reported ratio of 0.9 with a p value of 0.03 implies a standard error of the log ratio of about 0.05, which is small for a ratio so close to 1; check studies like this one against the paper.
- **Missing is not zero.** If a summary cannot be converted (study 6 in Part 2, or a skewed row in Part 3), the output is missing, not an imputed value. Count the studies you lose.
- **Sensitivity.** Studies whose means and SDs were estimated from five-number summaries should be examined in a sensitivity analysis. A model with a moderator that flags estimated values, or a leave-one-out analysis, serves the purpose.
- **A transformation is not a model.** `conv.delta()` applies the first-order delta method to the estimate and its variance. For a function of several estimates use `deltamethod()`, described on the [delta method page](../tips-deltamethod/page.md).

## Not yet available

- **`method = "qe"`, `"bc"`, `"mln"` and `"blue"` of `conv.fivenum()`** were not available in Julia when these numbers were produced: it raised a not-implemented error that names the R package they would need (estmeansd for the first three, metaBLUE for the fourth). In R they need those packages, which were not installed where these numbers were produced: R reported "Please install the 'estmeansd' package to use this method." for `qe` and "Please install the 'metaBLUE' package to use this method." for `blue`, so these methods were not run in R either, and no values from them appear on this page. This was tested in Julia for all four method names; the default method (`"luo/wan/shi"`) works everywhere. **Update, 2 December:** since these numbers were produced, Julia translated the four methods (from estmeansd and metaBLUE; `qe`, `bc` and `mln` need the optional add-on MetaforEstmeansd, loaded separately), and a second person compared them with R runs in which those packages were installed: `blue`, `bc` and `mln` agree to about 4e-15 and `qe` to about 7e-8. The saved results of this page were not re-run, so the page itself still shows no values from these methods.
- Nothing else needed for this page is missing: the three reconstruction routes and the diagnostic route of `conv.2x2()`, the `correct`, `level`, `n`, `test`, `dist`, `transf` and `replace` arguments all ran and agree with R.

## Credit

Inspired by the documentation of the `conv` functions in the metafor project (https://www.metafor-project.org/doku.php/metafor, function manual at https://wviechtb.github.io/metafor/); see the original for the R version. The methods follow Bonett (2007), Luo et al. (2016), Wan et al. (2014) and Shi et al. (2020, 2023); the tables on this page are invented.
