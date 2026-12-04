# Assembling data for a meta-analysis of standardized mean differences

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Assembling data for a meta-analysis of standardized mean differences</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:assembling_data_smd).

Checked against R <code>metafor</code> 5.3-4: 17 values, largest difference 3.9e-12. [Details](../r-check/notes/assembling-data-smd.md)

## Description

A meta-analysis of standardized mean differences needs, for each study, an effect size and its sampling variance. The usual route is the group means,
standard deviations and sample sizes, which `escalc` with `measure = "SMD"` turns into Hedges' g and its variance. Real reports are less tidy: a study may give
standard errors instead of standard deviations, or only a t statistic, or only the standard error of the mean difference. This page shows three such cases and how to
re-express each of them so the same `escalc` call handles every study.

The data are a modified copy of the `dat.normand1999` data set (nine studies of hospital stay, from the metadat collection). Three studies are treated as if they had been reported in the
awkward ways listed above; the numbers typed into the code were derived from the original means and standard deviations, so the page can check how well the re-expressed
version recovers the original effect sizes. No data rows are printed on this page.

## Code

1. Load the data and keep an untouched copy for the comparison.
2. Study 2 reports a standard error for each group mean: the standard deviation is the standard error times the square root of the group size.
3. Study 5 reports only a t statistic from a pooled-variance two-group comparison, with the group sizes: the standardized difference before bias correction is `t * sqrt(1/n1 + 1/n2)`. Entering it as a mean difference with both standard deviations set to 1 and the second mean set to 0 lets `escalc` apply the same bias correction and variance formula as for the other studies.
4. Study 7 reports the standard error of the mean difference: the pooled standard deviation is that standard error divided by `sqrt(1/n1 + 1/n2)`, used for both groups.
5. Compute Hedges' g and variances for all nine studies with one `escalc` call and fit the random-effects model by REML.
6. Compare with the model fitted on the original means and standard deviations.

```python
# Assembling standardized mean differences from studies that report their results in different ways
import numpy as np
import pandas as pd
import metafor as mf

orig = pd.DataFrame(mf.load_dataset("dat.normand1999"))   # 9 studies: n1i, m1i, sd1i (treatment), n2i, m2i, sd2i (control)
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

These snippets run on their own from a clone of the repository (see Getting started) (the data set `dat.normand1999` ships with the package). Python indexes from 0, so studies 2, 5 and 7 sit at positions 1, 4, 6 in Python.

## Output

What the code above prints:

```text
[-0.53701083] [0.30866491] 0.7908625644044318
[-0.53701083] 0.7908625644044318 [-0.53710826] 0.7908429210484276
```

## Results

### What the re-expressing recovers

| Study | g from original means and SDs | g from the re-expressed report | Variance, original | Variance, re-expressed |
|---|---|---|---|---|
| 2 | -0.3479 | -0.3470 | 0.0645 | 0.0645 |
| 5 | -0.3840 | -0.3839 | 0.2054 | 0.2054 |
| 7 | 0.2721 | 0.2719 | 0.0603 | 0.0603 |

The largest difference in g is 0.0009 and in a sampling variance 0.0000. The differences come from rounding the typed-in values (the standard errors to two decimals, the t statistic to two decimals);
they are small next to the sampling variances themselves. The pooled SMD from the assembled data differs from the original-data value by 0.0001.

### Re-expressed studies (standardized mean difference g and variance)

| Re-expressed studies (standardized mean difference g and variance) | Python |
|---|---|
| Hedges' g, study 2 | -0.347012 |
| Sampling variance, study 2 | 0.0644638 |
| Hedges' g, study 5 | -0.383896 |
| Sampling variance, study 5 | 0.205432 |
| Hedges' g, study 7 | 0.271942 |
| Sampling variance, study 7 | 0.0602667 |

### Random-effects model on the assembled data (REML)

| Random-effects model on the assembled data (REML) | Python |
|---|---|
| Pooled SMD | -0.537011 |
| Standard error | 0.308665 |
| CI lower | -1.14198 |
| CI upper | 0.0679613 |
| tau2 | 0.790863 |
| I2 (percent) | 95.4951 |
| Q statistic (8 df) | 123.729 |

### Reference: original means and SDs of all nine studies

| Reference: original means and SDs of all nine studies | Python |
|---|---|
| Pooled SMD | -0.537108 |
| Standard error | 0.308661 |
| tau2 | 0.790843 |
| I2 (percent) | 95.4949 |

### Figure

![Forest plot from Python](assembling-data-smd_files/forest-py.png)

The forest plot shows the assembled standardized mean differences, drawn by the `forest` function (code below).

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:assembling_data_smd).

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

```r
# Forest plot of the assembled standardized mean differences. Canvas 9 x 5.5 in at 200 dpi.
png("forest-r.png", width = 9, height = 5.5, units = "in", res = 200)
forest(res, xlim = c(-6, 4), xlab = "Standardized mean difference (Hedges' g)", mlab = "RE model",
       header = c("Study", "SMD [95% CI]"), cex = 0.8)
dev.off()
```

## How to read this

Hedges' g here is the treatment mean minus the control mean. A t statistic or a mean difference taken from a paper must be given the same sign convention before it is entered. It carries no information about the raw scale, so the unit-variance trick works only because the standardized difference is all that is needed. It assumes the t statistic came from a pooled-variance test; a Welch test needs a different conversion. The warning about unusually large values is a useful alarm: if a standard error was entered in place of a standard deviation, the standardized difference becomes too large. Reported means, standard errors and t values are rounded, so the recovered effect sizes are approximations of what the raw data would give.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
