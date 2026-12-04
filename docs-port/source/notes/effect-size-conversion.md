# Recovering effect sizes from incomplete reports

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Recovering effect sizes from incomplete reports</p>
```

R functions used here: [`conv.2x2`](https://wviechtb.github.io/metafor/reference/conv.2x2.html) (R has no separate tip on this).

Checked against R <code>metafor</code> 5.3-4: 10 values, largest difference 3.3e-15. [Details](../r-check/notes/effect-size-conversion.md)

## Description

Published studies rarely report what a meta-analysis needs. One gives a two-by-two table, another only an odds ratio and the sample margins, a third a confidence interval, a fourth a median with a range. <code>metafor</code> has a family of `conv` functions that turn such partial reports into the inputs of `escalc()` and `rma()`: `conv.2x2()` rebuilds cell counts, `conv.wald()` gets sampling variances from confidence intervals and test statistics, `conv.fivenum()` estimates means and standard deviations from five-number summaries, and `conv.delta()` transforms an estimate and its variance to another scale. All four fill in only what is missing (`replace = "ifna"` is the default) and return the data with the new columns appended.

This page works through each function on small invented tables, so that no real study is misrepresented, and shows how the pieces fit together in a review where every study reports differently. Treat reconstructed values as approximations: they are less certain than values reported directly, and a sensitivity analysis that leaves them out is good practice.

## Code

1. Part 1, `conv.2x2()`: rebuild the cell counts of three studies from an odds ratio, a phi coefficient or a chi-square statistic plus the total and the two margins, and of two diagnostic studies from sensitivity, specificity and predictive values. Check how close the odds ratio of the rebuilt table is to the reported one.
2. Part 2, `conv.wald()`: get log ratios and sampling variances from seven studies that report a ratio with a confidence interval, with only one bound, with a z value or with a p value; change the confidence level; pool the studies that can be used.
3. Part 3, `conv.fivenum()`: estimate means and SDs from minimum, quartiles, median and maximum, in the combinations that studies report; see why the default returns missing values for skewed summaries and how `test`, `dist` and `transf` change that. Then run a small two-arm review, build standardised mean differences with `escalc()` and pool them with `rma()`.
4. Part 4, `conv.delta()`: transform Fisher z values to correlations and logits to proportions together with their variances.

```python
# Recovering effect sizes from incomplete reports: conv_2x2, conv_wald, conv_fivenum, conv_delta (invented tables)
import numpy as np
import pandas as pd
import metafor as mf

nan = np.nan

## Part 1: cell counts of 2x2 tables from summary statistics. The same three studies, reported three ways.
base = pd.DataFrame({"ni": [120, 200, 80], "n1i": [60, 90, 30], "n2i": [50, 120, 25]})
tab_or = mf.conv_2x2(ori="ori", ni="ni", n1i="n1i", n2i="n2i", data=base.assign(ori=[2.5, 0.6, 4.1]))
tab_ri = mf.conv_2x2(ri="ri", ni="ni", n1i="n1i", n2i="n2i", data=base.assign(ri=[0.25, -0.15, 0.30]))
tab_x2 = mf.conv_2x2(x2i="x2i", ni="ni", n1i="n1i", n2i="n2i", data=base.assign(x2i=[9.1, 4.0, 5.5]))
dx = pd.DataFrame({"ni": [200, 150], "sens": [0.85, 0.70], "spec": [0.90, 0.80], "ppv": [0.80, 0.60], "npv": [nan, 0.85]})
tab_dx = mf.conv_2x2(sens="sens", spec="spec", ppv="ppv", npv="npv", ni="ni", data=dx)
es_or = mf.escalc("OR", ai=tab_or["ai"], bi=tab_or["bi"], ci=tab_or["ci"], di=tab_or["di"])
print(np.column_stack([np.log(tab_or["ori"]), es_or["yi"]]))   # log odds ratio: reported versus from the rebuilt table

## Part 2: sampling variances from confidence intervals, z values and p values (ratios reported on the ratio scale)
w = pd.DataFrame({"study": range(1, 8), "est": [1.8, 0.62, 2.4, 1.1, 1.5, nan, 0.9],
                  "lb": [1.1, 0.40, nan, 0.70, nan, nan, nan], "ub": [2.9, 0.96, 3.9, 1.7, nan, nan, nan],
                  "zv": [nan, nan, nan, nan, 2.2, 2.0, nan], "pv": [nan, nan, nan, nan, nan, nan, 0.03]})
wald = mf.conv_wald(out="est", ci_lb="lb", ci_ub="ub", zval="zv", pval="pv", transf=np.log, data=w)
wald90 = mf.conv_wald(out="est", ci_lb="lb", ci_ub="ub", zval="zv", pval="pv", transf=np.log, level=90, data=w)
ok = ~np.isnan(np.asarray(wald["yi"], float))                  # study 6 has no estimate: drop it
fit_w = mf.rma(np.asarray(wald["yi"], float)[ok], np.asarray(wald["vi"], float)[ok])
print(mf.predict(fit_w, transf=np.exp).pred)

## Part 3: means and SDs from five-number summaries
f = pd.DataFrame({"min": [2, nan, 1, 3], "q1": [nan, 5, 4, 6], "med": [8, 9, 10, 11], "q3": [nan, 14, 15, 16],
                  "max": [22, nan, 30, 33], "n": [40, 60, 35, 50]})
fiv = dict(min="min", q1="q1", median="med", q3="q3", max="max", n="n", data=f)
fn_def = mf.conv_fivenum(**fiv)                          # skewed rows give NaN
fn_all = mf.conv_fivenum(**fiv, test=False)              # estimate anyway
fn_log = mf.conv_fivenum(**fiv, dist="lnorm")            # log-normal data
print(fn_def.col_attrs["mean"])                          # the skewness test behind the NaNs

# A small two-arm review in which every study reports differently
trial = pd.DataFrame({
    "min1": [nan, 6, 4, nan, 8],     "q11": [12, nan, 11, 14, nan], "med1": [16, 15, 15, 17, 18], "q31": [21, nan, 20, 22, nan],
    "max1": [nan, 31, 33, nan, 34],  "n1i": [30, 24, 40, 55, 20],
    "min2": [nan, 5, 3, nan, 6],     "q12": [10, nan, 9, 11, nan],  "med2": [13, 12, 12.5, 15, 15], "q32": [19, nan, 18, 20, nan],
    "max2": [nan, 29, 30, nan, 33],  "n2i": [30, 26, 40, 52, 22]})
a1 = mf.conv_fivenum(min="min1", q1="q11", median="med1", q3="q31", max="max1", n="n1i", test=False, data=trial,
                     var_names=("m1i", "sd1i"))
a2 = mf.conv_fivenum(min="min2", q1="q12", median="med2", q3="q32", max="max2", n="n2i", test=False, data=a1,
                     var_names=("m2i", "sd2i"))
smd = mf.escalc("SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i", data=a2)
fit_s = mf.rma(np.asarray(smd["yi"], float), np.asarray(smd["vi"], float))

## Part 4: transform estimates and variances with the delta method. replace="all" overwrites existing values.
n = np.array([40, 90, 25])
z = pd.DataFrame({"yi": [0.30, 0.55, -0.10], "vi": 1 / (n - 3), "ni": n})
r_z = mf.conv_delta("yi", "vi", "ni", transf=mf.transf_ztor, data=z, replace="all")      # Fisher z to correlation
p = pd.DataFrame({"yi": np.log(np.array([0.2, 0.5, 0.7]) / (1 - np.array([0.2, 0.5, 0.7]))), "vi": [0.04, 0.02, 0.05]})
p_t = mf.conv_delta("yi", "vi", transf=mf.transf_ilogit, data=p, replace="all")           # logit to proportion
```

In Python the arguments name columns of the data frame (`ori="ori"`), and a conv result is returned as a data frame that can be indexed by column name.

## Output

What the code above prints:

```text
[[ 0.91629073  0.98082925]
 [-0.51082562 -0.50554857]
 [ 1.41098697  1.38629436]]
[1.23516356]
{'tval': array([0.4       , 0.11111111, 0.51728004, 0.59483907]), 'crit': array([0.31792478, 0.34044686, 0.50615961, 0.42394407]), 'sig': [True, False, True, True], 'dist': ['norm', 'norm', 'norm', 'norm']}
```

## Results

**Part 1.** The three routes use the same margins, yet rebuild different tables, because each statistic carries different information. For the second study (total 200, margins 90 and 120) the odds ratio of 0.6 gives cells [48, 42, 72, 38], the phi coefficient gives [47, 43, 73, 37] and the chi-square statistic gives [61, 29, 59, 51]. The log odds ratio of the rebuilt table is not the reported one: 0.981 against 0.916 for the first study, -0.506 against -0.511 for the second, because counts are whole numbers. The diagnostic route finds the counts by optimisation so that sensitivity, specificity and the predictive values match as well as possible.

### Cell counts rebuilt by conv.2x2 (ai, bi, ci, di for each study)

| Cell counts rebuilt by conv.2x2 (ai, bi, ci, di for each study) | Python |
|---|---|
| from the odds ratio: ai | 32, 48, 15 |
| from the odds ratio: bi | 28, 42, 15 |
| from the odds ratio: ci | 18, 72, 10 |
| from the odds ratio: di | 42, 38, 40 |
| from the phi coefficient: ai | 32, 47, 15 |
| from the phi coefficient: bi | 28, 43, 15 |
| from the phi coefficient: ci | 18, 73, 10 |
| from the phi coefficient: di | 42, 37, 40 |
| from the chi-square statistic: ai | 34, 61, 15 |
| from the chi-square statistic: bi | 26, 29, 15 |
| from the chi-square statistic: ci | 16, 59, 10 |
| from the chi-square statistic: di | 44, 51, 40 |
| diagnostic accuracy: ai | 54, 32 |
| diagnostic accuracy: bi | 14, 21 |
| diagnostic accuracy: ci | 10, 14 |
| diagnostic accuracy: di | 122, 83 |
| odds ratio route with correct = FALSE: ai | 32, 48, 15 |
| odds ratio route with correct = FALSE: bi | 28, 42, 15 |
| odds ratio route with correct = FALSE: ci | 18, 72, 10 |
| odds ratio route with correct = FALSE: di | 42, 38, 40 |

### Log odds ratio: reported and from the rebuilt table (odds ratio route)

| Log odds ratio: reported and from the rebuilt table (odds ratio route) | Python |
|---|---|
| log of the reported odds ratio | 0.9163, -0.5108, 1.411 |
| log odds ratio from the rebuilt counts (escalc) | 0.9808, -0.5055, 1.386 |
| Sampling variance from the rebuilt counts | 0.1463, 0.08485, 0.2583 |

**Part 2.** The variance comes from whichever information is present, in this order: the interval, then the z value, then the p value. Studies 1, 2 and 4 give both bounds; study 3 gives only the upper bound, so the variance comes from the distance to the estimate; study 5 gives a z value of 2.2, study 7 a p value of 0.03. Study 6 has a z value but no estimate, so nothing can be recovered and its row stays missing. If the same intervals are read as 90% intervals the variances change (for study 1 from 0.0612 to 0.0868): a 90% interval of the same width covers fewer standard errors, so it implies a larger variance. Supplying the sample sizes with `n` made no difference to the variances in either language for this table. The pooled ratio from the six usable studies is 1.235 (95% interval 0.844 to 1.808), with tau^2 = 0.186.

### Sampling variances from conv.wald (7 studies, log scale)

| Sampling variances from conv.wald (7 studies, log scale) | Python |
|---|---|
| Log ratio, yi | 0.5878, -0.478, 0.8755, 0.09531, 0.4055, NA, -0.1054 |
| Sampling variance, vi (95% intervals) | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 |
| Sampling variance, vi (level = 90) | 0.08683, 0.07082, 0.08712, 0.07275, 0.03397, NA, 0.002357 |
| Sampling variance, vi (n supplied) | 0.06116, 0.04988, 0.06136, 0.05124, 0.03397, NA, 0.002357 |
| Pooled log ratio (REML, 6 studies) | 0.2112 |
| Standard error | 0.1944 |
| tau^2 | 0.1856 |
| Pooled ratio (predict, transf = exp) | 1.235 |
| Pooled ratio, CI lower | 0.8438 |
| Pooled ratio, CI upper | 1.808 |

**Part 3.** The default of `conv.fivenum()` has a safeguard: with `test = TRUE` a study is excluded when a skewness test is significant, because the formulas assume roughly normal data. Here the test statistics are 0.400, 0.111, 0.517 and 0.595 against critical values of 0.318, 0.340, 0.506 and 0.424, so three of the four rows are flagged and return missing values. With `test = FALSE` all four rows get estimates (means 8.80, 9.35, 10.43, 11.73); with `dist = "lnorm"` they are estimated as log-normal data and are higher (8.91, 11.40, 11.49, 12.23), with larger SDs in every row. Which assumption is right depends on the outcome; the point of the page is that the choice moves the numbers, not that either is correct for these invented data.

### Means and SDs from five-number summaries (4 rows)

| Means and SDs from five-number summaries (4 rows) | Python |
|---|---|
| Default (test = TRUE): mean | NA, 9.353, NA, NA |
| Default (test = TRUE): SD | NA, 6.836, NA, NA |
| test = FALSE: mean | 8.804, 9.353, 10.43, 11.73 |
| test = FALSE: SD | 4.637, 6.836, 7.492, 7.087 |
| dist = lnorm: mean | 8.909, 11.4, 11.49, 12.23 |
| dist = lnorm: SD | 5.16, 9.67, 11.59, 8.192 |
| dist = lnorm, transf = FALSE: mean (log scale) | 2.042, 2.146, 2.07, 2.316 |
| dist = lnorm, transf = FALSE: SD (log scale) | 0.5483, 0.772, 0.8781, 0.6193 |
| Skewness test statistic | 0.4, 0.1111, 0.5173, 0.5948 |
| Critical value | 0.3179, 0.3404, 0.5062, 0.4239 |
| Significant (1 = yes) | 1, 0, 1, 1 |

The two-arm review has five studies that report a mix of min / median / max, quartiles or all five values for each arm. All of them get means and SDs with `test = FALSE`, giving five standardised mean differences between 0.32 and 0.42; the pooled SMD is 0.353 (standard error 0.110), with tau^2 = 0.000 and I^2 = 0.0%. Estimated means and SDs are more variable than reported ones, so these sampling variances are somewhat too small.

### A small two-arm review: means and SDs estimated, then SMD pooled (5 studies)

| A small two-arm review: means and SDs estimated, then SMD pooled (5 studies) | Python |
|---|---|
| Treatment mean | 16.36, 15.94, 15.73, 17.71, 18.89 |
| Treatment SD | 7.006, 6.42, 6.801, 6.09, 6.958 |
| Control mean | 14.07, 13.29, 13.59, 15.35, 16.27 |
| Control SD | 7.006, 6.058, 6.518, 6.862, 7.069 |
| Standardised mean difference | 0.3222, 0.419, 0.3177, 0.3608, 0.3664 |
| Sampling variance | 0.06753, 0.08188, 0.05063, 0.03802, 0.09705 |
| Pooled SMD (REML) | 0.3529 |
| Standard error | 0.1095 |
| tau^2 | 0 |
| I^2 | 0 |

**Part 4.** A Fisher z of 0.30 with variance 0.0270 (n = 40) becomes a correlation of 0.2913 with variance 0.0226; the variance is multiplied by the squared derivative, here (1 - r^2)^2. The default `replace = "ifna"` would leave yi and vi untouched when they already exist, which is why the snippets pass `replace = "all"`.

### conv.delta

| conv.delta | Python |
|---|---|
| Fisher z to correlation: yi | 0.2913, 0.5005, -0.09967 |
| Fisher z to correlation: vi | 0.02263, 0.006457, 0.04456 |
| Logit to proportion: yi | 0.2, 0.5, 0.7 |
| Logit to proportion: vi | 0.001024, 0.00125, 0.002205 |

## How to read this

The three routes rebuild different 2 x 2 tables from the same margins. For the second study (total 200) the odds ratio gives cells 48, 42, 72, 38, the phi coefficient gives 47, 43, 73, 37 and the chi-square statistic gives 61, 29, 59, 51. Counts are whole numbers, so the log odds ratio of a rebuilt table is close to the reported one but not equal to it (0.981 against 0.916 for the first study). The variance of a converted estimate comes from the interval first, then the z value, then the p value, and a study with only a z value and no estimate cannot be recovered. The pooled ratio from the six usable studies is 1.235.

Wolfgang Viechtbauer's reference pages for the functions used here: [`conv.2x2`](https://wviechtb.github.io/metafor/reference/conv.2x2.html).

## Credit

Inspired by the documentation of the `conv` functions in the <code>metafor</code> project (https://www.metafor-project.org/doku.php/metafor, function manual at https://wviechtb.github.io/metafor/); see the original for the R version. The methods follow Bonett (2007), Luo et al. (2016), Wan et al. (2014) and Shi et al. (2020, 2023); the tables on this page are invented.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
