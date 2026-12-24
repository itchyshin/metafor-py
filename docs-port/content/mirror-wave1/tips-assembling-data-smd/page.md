# Assembling data for a meta-analysis of standardized mean differences

## Description

A meta-analysis of standardized mean differences needs, for each study, an effect size and its sampling variance. The usual route is the group means,
standard deviations and sample sizes, which `escalc` with `measure = "SMD"` turns into Hedges' g and its variance. Real reports are less tidy: a study may give
standard errors instead of standard deviations, or only a t statistic, or only the standard error of the mean difference. This page shows three such cases and how to
re-express each of them so the same `escalc` call handles every study.

The data are a modified copy of the `dat.normand1999` data set (nine studies of hospital stay, from the metadat companion packages). Three studies are treated as if they had been reported in the
awkward ways listed above; the numbers typed into the code were derived from the original means and standard deviations, so the page can check how well the re-expressed
version recovers the original effect sizes. No data rows are printed on this page.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and keep an untouched copy for the comparison.
2. Study 2 reports a standard error for each group mean: the standard deviation is the standard error times the square root of the group size.
3. Study 5 reports only a t statistic from a pooled-variance two-group comparison, with the group sizes: the standardized difference before bias correction is `t * sqrt(1/n1 + 1/n2)`. Entering it as a mean difference with both standard deviations set to 1 and the second mean set to 0 lets `escalc` apply the same bias correction and variance formula as for the other studies.
4. Study 7 reports the standard error of the mean difference: the pooled standard deviation is that standard error divided by `sqrt(1/n1 + 1/n2)`, used for both groups.
5. Compute Hedges' g and variances for all nine studies with one `escalc` call and fit the random-effects model by REML.
6. Compare with the model fitted on the original means and standard deviations.

### R

```r
# Assembling standardized mean differences from studies that report their results in different ways
library(metafor)

orig <- dat.normand1999                 # 9 studies: n1i, m1i, sd1i (treatment), n2i, m2i, sd2i (control)
dat  <- orig

# Study 2 reports the standard error of each group mean instead of the SD: SD = SE * sqrt(n)
dat$sd1i[2] <- 1.26 * sqrt(dat$n1i[2])
dat$sd2i[2] <- 0.71 * sqrt(dat$n2i[2])

# Study 5 reports only the t statistic of the two-group comparison (pooled variance): d = t * sqrt(1/n1 + 1/n2).
# Writing the study as a mean difference of d with both SDs equal to 1 gives the same standardized difference.
d5 <- -0.89 * sqrt(1 / dat$n1i[5] + 1 / dat$n2i[5])
dat$m1i[5] <- d5;  dat$m2i[5] <- 0
dat$sd1i[5] <- 1;  dat$sd2i[5] <- 1

# Study 7 reports the standard error of the mean difference: pooled SD = SE / sqrt(1/n1 + 1/n2)
sp7 <- 9.77 / sqrt(1 / dat$n1i[7] + 1 / dat$n2i[7])
dat$sd1i[7] <- sp7;  dat$sd2i[7] <- sp7

# Bias-corrected standardized mean difference (Hedges' g) and its sampling variance
dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat)
res <- rma(yi, vi, data = dat, method = "REML", slab = source)
res

# Reference: the same model on the original means and SDs of all nine studies
orig <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = orig)
res_orig <- rma(yi, vi, data = orig, method = "REML")
c(res$beta, res$tau2); c(res_orig$beta, res_orig$tau2)
```

### Python

```python
# Assembling standardized mean differences from studies that report their results in different ways
import numpy as np
import pandas as pd
import metadat
import metafor as mf

orig = pd.DataFrame(metadat.load("dat.normand1999"))   # 9 studies: n1i, m1i, sd1i (treatment), n2i, m2i, sd2i (control)
dat = orig.astype({"m1i": float, "sd1i": float, "m2i": float, "sd2i": float}).copy()

# Study 2 reports the standard error of each group mean instead of the SD: SD = SE * sqrt(n)
dat.loc[1, "sd1i"] = 1.26 * np.sqrt(dat.loc[1, "n1i"])
dat.loc[1, "sd2i"] = 0.71 * np.sqrt(dat.loc[1, "n2i"])

# Study 5 reports only the t statistic of the two-group comparison (pooled variance): d = t * sqrt(1/n1 + 1/n2).
# Writing the study as a mean difference of d with both SDs equal to 1 gives the same standardized difference.
d5 = -0.89 * np.sqrt(1 / dat.loc[4, "n1i"] + 1 / dat.loc[4, "n2i"])
dat.loc[4, ["m1i", "m2i", "sd1i", "sd2i"]] = [d5, 0.0, 1.0, 1.0]

# Study 7 reports the standard error of the mean difference: pooled SD = SE / sqrt(1/n1 + 1/n2)
sp7 = 9.77 / np.sqrt(1 / dat.loc[6, "n1i"] + 1 / dat.loc[6, "n2i"])
dat.loc[6, ["sd1i", "sd2i"]] = [sp7, sp7]

# Bias-corrected standardized mean difference (Hedges' g) and its sampling variance
def smd(x):
    return mf.escalc("SMD", m1i=x["m1i"], sd1i=x["sd1i"], n1i=x["n1i"], m2i=x["m2i"], sd2i=x["sd2i"], n2i=x["n2i"], data=x)

dat_es = smd(dat)
res = mf.rma(np.asarray(dat_es["yi"], float), np.asarray(dat_es["vi"], float), method="REML", slab=list(dat["source"]))
print(res.beta, res.se, res.tau2)

# Reference: the same model on the original means and SDs of all nine studies
orig_es = smd(orig)
res_orig = mf.rma(np.asarray(orig_es["yi"], float), np.asarray(orig_es["vi"], float), method="REML")
print(res.beta, res.tau2, res_orig.beta, res_orig.tau2)
```

### Julia

```julia
# Assembling standardized mean differences from studies that report their results in different ways
using Metafor, Metadat

orig = Metadat.dat_normand1999()        # 9 studies: n1i, m1i, sd1i (treatment), n2i, m2i, sd2i (control)
n1, n2 = Float64.(orig.n1i), Float64.(orig.n2i)
m1, m2, s1, s2 = Float64.(orig.m1i), Float64.(orig.m2i), Float64.(orig.sd1i), Float64.(orig.sd2i)
(m1o, m2o, s1o, s2o) = (copy(m1), copy(m2), copy(s1), copy(s2))   # untouched copies for the reference fit

# Study 2 reports the standard error of each group mean instead of the SD: SD = SE * sqrt(n)
s1[2] = 1.26 * sqrt(n1[2])
s2[2] = 0.71 * sqrt(n2[2])

# Study 5 reports only the t statistic of the two-group comparison (pooled variance): d = t * sqrt(1/n1 + 1/n2).
# Writing the study as a mean difference of d with both SDs equal to 1 gives the same standardized difference.
d5 = -0.89 * sqrt(1 / n1[5] + 1 / n2[5])
m1[5], m2[5], s1[5], s2[5] = d5, 0.0, 1.0, 1.0

# Study 7 reports the standard error of the mean difference: pooled SD = SE / sqrt(1/n1 + 1/n2)
sp7 = 9.77 / sqrt(1 / n1[7] + 1 / n2[7])
s1[7], s2[7] = sp7, sp7

# Bias-corrected standardized mean difference (Hedges' g) and its sampling variance
dat = escalc("SMD"; m1i = m1, sd1i = s1, n1i = n1, m2i = m2, sd2i = s2, n2i = n2)
res = rma(Float64.(dat.yi), Float64.(dat.vi); method = "REML", slab = orig.source)
println(res.beta, " ", res.se, " ", res.tau2)

# Reference: the same model on the original means and SDs of all nine studies
dat_orig = escalc("SMD"; m1i = m1o, sd1i = s1o, n1i = n1, m2i = m2o, sd2i = s2o, n2i = n2)
res_orig = rma(Float64.(dat_orig.yi), Float64.(dat_orig.vi); method = "REML")
println(res.beta, " ", res.tau2, " ", res_orig.beta, " ", res_orig.tau2)
```

These snippets run on their own once the package is installed (the metadat companion package supplies `dat.normand1999`). The scripts that produced the saved results
(`tips-assembling-data-smd.R`, `tips-assembling-data-smd.py`, `tips-assembling-data-smd.jl`) run these snippets, write the numbers to a results file and draw the figure. Python and Julia index from 0 and 1, so studies 2, 5 and 7 sit at positions 1, 4, 6 in Python and 2, 5, 7 in Julia.
Each language prints a warning that some standardized differences are unusually large; this comes from one study in the original data and is not caused by the re-expressing.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Pooled SMD (standard error) | -0.5370 (0.3087) |
| 95% confidence interval | -1.1420 to 0.0680 |
| tau2, I2 | 0.7909, 95.5 percent |
| Original data: pooled SMD, tau2 | -0.5371, 0.7908 |

### What the re-expressing recovers

For the three studies the original means and standard deviations are known, so the re-expressed versions can be compared with the exact values (R 5.3-4).

| Study | g from original means and SDs | g from the re-expressed report | Variance, original | Variance, re-expressed |
|---|---|---|---|---|
| 2 | -0.3479 | -0.3470 | 0.0645 | 0.0645 |
| 5 | -0.3840 | -0.3839 | 0.2054 | 0.2054 |
| 7 | 0.2721 | 0.2719 | 0.0603 | 0.0603 |

The largest difference in g is 0.0009 and in a sampling variance 0.0000. The differences come from rounding the typed-in values (the standard errors to two decimals, the t statistic to two decimals);
they are small next to the sampling variances themselves. The pooled SMD from the assembled data differs from the original-data value by 0.0001.

### Re-expressed studies (standardized mean difference g and variance)

| Re-expressed studies (standardized mean difference g and variance) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Hedges' g, study 2 | -0.347012 | -0.347012 | -0.347012 | 9.7e-15 | ok |
| Sampling variance, study 2 | 0.0644638 | 0.0644638 | 0.0644638 | 5.6e-17 | ok |
| Hedges' g, study 5 | -0.383896 | -0.383896 | -0.383896 | 4.4e-16 | ok |
| Sampling variance, study 5 | 0.205432 | 0.205432 | 0.205432 | 1.7e-16 | ok |
| Hedges' g, study 7 | 0.271942 | 0.271942 | 0.271942 | 3.9e-15 | ok |
| Sampling variance, study 7 | 0.0602667 | 0.0602667 | 0.0602667 | 6.2e-17 | ok |

### Random-effects model on the assembled data (REML)

| Random-effects model on the assembled data (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled SMD | -0.537011 | -0.537011 | -0.537011 | 3.8e-15 | ok |
| Standard error | 0.308665 | 0.308665 | 0.308665 | 5.9e-15 | ok |
| CI lower | -1.14198 | -1.14198 | -1.14198 | 1.6e-14 | ok |
| CI upper | 0.0679613 | 0.0679613 | 0.0679613 | 7.6e-15 | ok |
| tau2 | 0.790863 | 0.790863 | 0.790863 | 3.0e-14 | ok |
| I2 (percent) | 95.4951 | 95.4951 | 95.4951 | 1.7e-13 | ok |
| Q statistic (8 df) | 123.729 | 123.729 | 123.729 | 3.9e-12 | ok |

### Reference: original means and SDs of all nine studies

| Reference: original means and SDs of all nine studies | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled SMD | -0.537108 | -0.537108 | -0.537108 | 3.0e-15 | ok |
| Standard error | 0.308661 | 0.308661 | 0.308661 | 6.0e-15 | ok |
| tau2 | 0.790843 | 0.790843 | 0.790843 | 3.0e-14 | ok |
| I2 (percent) | 95.4949 | 95.4949 | 95.4949 | 2.0e-13 | ok |

### Figure

![Forest plot from R](forest-r.png)

![Forest plot from Python](forest-py.png)

![Forest plot from Julia](forest-jl.png)

The three forest plots show the assembled standardized mean differences, each drawn by that package's own `forest` function (code below).

```r
# Forest plot of the assembled standardized mean differences. Canvas 9 x 5.5 in at 200 dpi.
png("forest-r.png", width = 9, height = 5.5, units = "in", res = 200)
forest(res, xlim = c(-6, 4), xlab = "Standardized mean difference (Hedges' g)", mlab = "RE model",
       header = c("Study", "SMD [95% CI]"), cex = 0.8)
dev.off()
```

```python
# Forest plot of the assembled standardized mean differences. Canvas 9 x 5.5 in at 200 dpi.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.forest(res, xlim=(-6, 4), xlab="Standardized mean difference (Hedges' g)", mlab="RE model",
              header=["Study", "SMD [95% CI]"], cex=0.8, draw=False)
fig, ax = render(r["trace"], figsize=(9, 5.5)); fig.set_size_inches(9, 5.5)
fig.savefig("forest-py.png", dpi=200); plt.close(fig)
```

```julia
# Forest plot of the assembled standardized mean differences. Canvas 9 x 5.5 in at 200 dpi (Makie: 2 px per unit).
# Needs CairoMakie in the load path.
using Metafor
using Metafor: render_trace, forest_trace
r = forest_trace(res; xlim = [-6, 4], xlab = "Standardized mean difference (Hedges' g)", mlab = "RE model",
                 header = ["Study", "SMD [95% CI]"], cex = 0.8)
render_trace(hasproperty(r, :trace) ? r.trace : r.calls; file = joinpath(@__DIR__, "forest-jl.png"), size = (900, 550))
```

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 17 quantities. The largest absolute difference from R in any of them is 3.9e-12 (Random-effects model on the assembled data (REML)); no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Check the direction.** Hedges' g here is the treatment mean minus the control mean. A t statistic or a mean difference taken from a paper must be given the same sign convention before it is entered.
- **A t statistic gives only a standardized difference.** It carries no information about the raw scale, so the unit-variance trick works only because the standardized difference is all that is needed. It assumes the t statistic came from a pooled-variance test; a Welch test needs a different conversion.
- **Standard errors and standard deviations are easy to confuse.** The warning about unusually large values is a useful alarm: if a standard error was entered in place of a standard deviation, the standardized difference becomes too large.
- **Rounding.** Reported means, standard errors and t values are rounded, so the recovered effect sizes are approximations of what the raw data would give. When a study reports several routes to the same number, prefer the one with the most digits.
- **Not yet available.** None for this page: `escalc` with `measure = "SMD"` and `rma` work in all three languages.
- **Credit.** Inspired by the page "Assembling Data for a Meta-Analysis of Standardized Mean Differences" on the metafor project site (https://www.metafor-project.org/doku.php/tips:assembling_data_smd); see the original for the R version. The text, code and figures here were written for this project.
