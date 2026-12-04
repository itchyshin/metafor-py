# Assembling data for a meta-analysis of odds ratios

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Assembling data for a meta-analysis of odds ratios</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:assembling_data_or).

Checked against R <code>metafor</code> 5.3-4: 21 values, largest difference 2.0e-13. [Details](../r-check/notes/assembling-data-or.md)

## Description

Studies rarely report their results in one uniform way. For a meta-analysis of odds ratios, some papers give the four cell counts of
the 2x2 table, while others report only an odds ratio and its 95% confidence interval. Both kinds can go into the same model once
every study is expressed as a log odds ratio with a sampling variance. This page shows how to assemble such a mixed data set:
`escalc` turns the counts into log odds ratios and variances, `conv.wald` turns a published estimate and confidence interval into
a log odds ratio and variance, and the two parts are stacked and passed to `rma`. `predict` with `transf = exp` then returns the result on the odds ratio scale.

To keep the example honest, the data are a modified copy of the BCG vaccine trials (`dat.bcg`, 13 trials, from the metadat collection).
Three trials (3, 6 and 10) are treated as if only their odds ratio and 95% confidence interval, rounded to two decimals as in a journal table,
were available. Because the counts are in fact known, the page can also show how much the rounding costs. The reported values typed into the code are
derived from the counts of those three trials; no data rows are printed on this page.

## Code

1. Load the data and mark the trials that are known only through an odds ratio and confidence interval.
2. Trials with counts: `escalc` with `measure = "OR"` gives `yi` (log odds ratio) and `vi` (its sampling variance).
3. Trials with a published odds ratio and CI: `conv.wald` with the log transformation gives `yi` and `vi`. The standard error is recovered from the width of the interval on the log scale, assuming a Wald-type interval at the stated level (95 percent by default).
4. Stack the two sets of `yi` and `vi`, keeping labels, and fit the random-effects model by REML.
5. Back-transform the pooled estimate and the prediction interval with `predict(..., transf = exp)`.
6. For comparison, refit with all 13 trials entered from their counts.

```python
# Assembling log odds ratios from two kinds of reports: 2x2 counts and a published OR with its 95% CI
import numpy as np
import pandas as pd
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.bcg"))     # 13 trials, counts tpos, tneg, cpos, cneg
dat["slab"] = dat["author"] + ", " + dat["year"].astype(str)

# Pretend trials 3, 6 and 10 are known only through a published OR and 95% CI (rounded to 2 decimals)
only_or = pd.DataFrame({"trial": [3, 6, 10],
                        "or":    [0.25, 0.38, 0.25],
                        "lb":    [0.07, 0.32, 0.14],
                        "ub":    [0.91, 0.47, 0.42]})

# Part 1: trials with counts -> log odds ratio and sampling variance
d1 = dat[~dat["trial"].isin(only_or["trial"])]
dat1 = mf.escalc("OR", ai=d1["tpos"], bi=d1["tneg"], ci=d1["cpos"], di=d1["cneg"], data=d1)

# Part 2: trials with OR and CI -> log odds ratio and variance (Wald-type conversion on the log scale)
dat2 = mf.conv_wald(out=only_or["or"], ci_lb=only_or["lb"], ci_ub=only_or["ub"], data=only_or, transf=np.log)

# Combine and fit the random-effects model
yi = np.concatenate([np.asarray(dat1["yi"], float), np.asarray(dat2["yi"], float)])
vi = np.concatenate([np.asarray(dat1["vi"], float), np.asarray(dat2["vi"], float)])
slab = list(d1["slab"]) + [s + " (OR, CI)" for s in dat.set_index("trial").loc[only_or["trial"], "slab"]]
res = mf.rma(yi, vi, method="REML", slab=slab)
print(res.beta, res.se, res.tau2)

# Pooled odds ratio and prediction interval on the odds ratio scale
pr = mf.predict(res, transf=np.exp)
print(pr.pred, pr.ci_lb, pr.ci_ub, pr.pi_lb, pr.pi_ub)

# Reference: the same model when all 13 trials are entered from their counts
full = mf.escalc("OR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)
res_full = mf.rma(np.asarray(full["yi"], float), np.asarray(full["vi"], float), method="REML")
print(res.beta, res.tau2, res_full.beta, res_full.tau2)
```

These snippets run on their own from a clone of the repository (see Getting started) (the data set `dat.bcg` ships with the package).

One small point about the inputs.

## Output

What the code above prints:

```text
[-0.74454563] [0.18568523] 0.3361345938197377
[0.47495005] [0.33005961] [0.68344488] [0.14403005] [1.56618396]
[-0.74454563] 0.3361345938197377 [-0.74517777] 0.3377720450772513
```

## Results

### What the conversion recovers

| Trial | Log OR from counts | Log OR from published OR and CI | Variance from counts | Variance from published OR and CI |
|---|---|---|---|---|
| 3 | -1.3863 | -1.3863 | 0.4334 | 0.4282 |
| 6 | -0.9581 | -0.9676 | 0.0099 | 0.0096 |
| 10 | -1.4012 | -1.3863 | 0.0754 | 0.0785 |

The largest difference in a log odds ratio is 0.0149 and in a sampling variance 0.0053: rounding the odds ratio and its limits to two decimals loses some precision,
which matters most when the odds ratio and its limits are small numbers, because one rounding step is then a large relative change. The pooled log odds ratio from the assembled data differs from the all-counts reference by 0.0006.

### Converted trials (OR and CI to log OR)

| Converted trials (OR and CI to log OR) | Python |
|---|---|
| Log odds ratio, trial 3 | -1.38629 |
| Sampling variance, trial 3 | 0.428155 |
| Log odds ratio, trial 6 | -0.967584 |
| Sampling variance, trial 6 | 0.00961694 |
| Log odds ratio, trial 10 | -1.38629 |
| Sampling variance, trial 10 | 0.0785476 |

### Random-effects model on the assembled data (REML)

| Random-effects model on the assembled data (REML) | Python |
|---|---|
| Pooled log odds ratio | -0.744546 |
| Standard error | 0.185685 |
| CI lower | -1.10848 |
| CI upper | -0.380609 |
| tau2 | 0.336135 |
| I2 (percent) | 92.0744 |
| Q statistic | 164.19 |

### Reference: all 13 trials entered from counts

| Reference: all 13 trials entered from counts | Python |
|---|---|
| Pooled log odds ratio | -0.745178 |
| Standard error | 0.186028 |
| tau2 | 0.337772 |

### Figure

![Forest plot from Python](assembling-data-or_files/forest-py.png)

The forest plot shows the assembled data on the odds ratio scale, produced by the `forest` function (code below; the three trials entered as odds ratio and CI are marked in the labels).

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:assembling_data_or).

```python
# Forest plot of the assembled data (odds ratio scale). Canvas 9 x 6 in at 200 dpi.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 2]), xlim=(-9, 5), xlab="Odds ratio", mlab="RE model",
              header=["Trial", "Odds ratio [95% CI]"], cex=0.8, draw=False)
fig, ax = render(r["trace"], figsize=(9, 6)); fig.set_size_inches(9, 6)
fig.savefig("forest-py.png", dpi=200); plt.close(fig)
```

```r
# Forest plot of the assembled data (odds ratio scale). Canvas 9 x 6 in at 200 dpi.
png("forest-r.png", width = 9, height = 6, units = "in", res = 200)
forest(res, atransf = exp, at = log(c(0.05, 0.25, 1, 2)), xlim = c(-9, 5), xlab = "Odds ratio", mlab = "RE model",
       header = c("Trial", "Odds ratio [95% CI]"), cex = 0.8)
dev.off()
```

## How to read this

Entering the three trials as published odds ratios with confidence intervals recovers the log odds ratio to within 0.0149 and the sampling variance to within 0.0053 of the version computed from counts. The only source of the difference is the rounding of the published values. The random-effects model on the assembled data gives a pooled log odds ratio of -0.7445 (standard error 0.1857, tau squared 0.3361), which is 0.0006 from the fit that uses all 13 trials as counts (-0.7452). Prefer counts when a paper gives them, and use the converted values only when it does not.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
