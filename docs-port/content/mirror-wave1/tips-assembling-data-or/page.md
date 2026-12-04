# Assembling data for a meta-analysis of odds ratios

## Description

Studies rarely report their results in one uniform way. For a meta-analysis of odds ratios, some papers give the four cell counts of
the 2x2 table, while others report only an odds ratio and its 95% confidence interval. Both kinds can go into the same model once
every study is expressed as a log odds ratio with a sampling variance. This page shows how to assemble such a mixed data set:
`escalc` turns the counts into log odds ratios and variances, `conv.wald` turns a published estimate and confidence interval into
a log odds ratio and variance, and the two parts are stacked and passed to `rma`. `predict` with `transf = exp` then returns the result on the odds ratio scale.

To keep the example honest, the data are a modified copy of the BCG vaccine trials (`dat.bcg`, 13 trials, from the metadat companion packages).
Three trials (3, 6 and 10) are treated as if only their odds ratio and 95% confidence interval, rounded to two decimals as in a journal table,
were available. Because the counts are in fact known, the page can also show how much the rounding costs. The reported values typed into the code are
derived from the counts of those three trials; no data rows are printed on this page.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data and mark the trials that are known only through an odds ratio and confidence interval.
2. Trials with counts: `escalc` with `measure = "OR"` gives `yi` (log odds ratio) and `vi` (its sampling variance).
3. Trials with a published odds ratio and CI: `conv.wald` with the log transformation gives `yi` and `vi`. The standard error is recovered from the width of the interval on the log scale, assuming a Wald-type interval at the stated level (95 percent by default).
4. Stack the two sets of `yi` and `vi`, keeping labels, and fit the random-effects model by REML.
5. Back-transform the pooled estimate and the prediction interval with `predict(..., transf = exp)`.
6. For comparison, refit with all 13 trials entered from their counts.

### R

```r
# Assembling log odds ratios from two kinds of reports: 2x2 counts and a published OR with its 95% CI
library(metafor)

dat <- dat.bcg                                   # 13 trials, counts tpos, tneg, cpos, cneg
dat$slab <- paste0(dat$author, ", ", dat$year)

# Pretend trials 3, 6 and 10 are known only through a published OR and 95% CI (rounded to 2 decimals)
only_or <- data.frame(trial = c(3, 6, 10),
                      or    = c(0.25, 0.38, 0.25),
                      lb    = c(0.07, 0.32, 0.14),
                      ub    = c(0.91, 0.47, 0.42))

# Part 1: trials with counts -> log odds ratio and sampling variance
dat1 <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg,
               data = dat[!dat$trial %in% only_or$trial, ])

# Part 2: trials with OR and CI -> log odds ratio and variance (Wald-type conversion on the log scale)
dat2 <- conv.wald(out = or, ci.lb = lb, ci.ub = ub, data = only_or, transf = log)

# Combine and fit the random-effects model
yi   <- c(dat1$yi, dat2$yi)
vi   <- c(dat1$vi, dat2$vi)
slab <- c(dat1$slab, paste0(dat$slab[match(only_or$trial, dat$trial)], " (OR, CI)"))
res  <- rma(yi, vi, method = "REML", slab = slab)
res

# Pooled odds ratio and prediction interval on the odds ratio scale
predict(res, transf = exp)

# Reference: the same model when all 13 trials are entered from their counts
res_full <- rma(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, method = "REML")
c(res$beta, res$tau2); c(res_full$beta, res_full$tau2)
```

### Python

```python
# Assembling log odds ratios from two kinds of reports: 2x2 counts and a published OR with its 95% CI
import numpy as np
import pandas as pd
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.bcg"))     # 13 trials, counts tpos, tneg, cpos, cneg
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

### Julia

```julia
# Assembling log odds ratios from two kinds of reports: 2x2 counts and a published OR with its 95% CI
using Metafor, Metadat

dat = Metadat.dat_bcg()                          # 13 trials, counts tpos, tneg, cpos, cneg
slab_all = string.(dat.author, ", ", dat.year)

# Pretend trials 3, 6 and 10 are known only through a published OR and 95% CI (rounded to 2 decimals)
only_trial = [3, 6, 10]
only_or = (or = [0.25, 0.38, 0.25], lb = [0.07, 0.32, 0.14], ub = [0.91, 0.47, 0.42])

# Part 1: trials with counts -> log odds ratio and sampling variance
keep = .!(dat.trial .∈ Ref(only_trial))
dat1 = escalc("OR"; ai = dat.tpos[keep], bi = dat.tneg[keep], ci = dat.cpos[keep], di = dat.cneg[keep])

# Part 2: trials with OR and CI -> log odds ratio and variance (Wald-type conversion on the log scale)
dat2 = conv_wald(out = only_or.or, ci_lb = only_or.lb, ci_ub = only_or.ub, transf = log)

# Combine and fit the random-effects model
# conv_wald returns a small table object; Metafor.getcol picks a column by name
yi = Float64.(vcat(dat1.yi, Metafor.getcol(dat2, "yi")))
vi = Float64.(vcat(dat1.vi, Metafor.getcol(dat2, "vi")))
slab = vcat(slab_all[keep], slab_all[only_trial] .* " (OR, CI)")
res = rma(yi, vi; method = "REML", slab = slab)
println(res.beta, " ", res.se, " ", res.tau2)

# Pooled odds ratio and prediction interval on the odds ratio scale
pr = predict(res; transf = exp)
println(pr.pred, " ", pr.ci_lb, " ", pr.ci_ub, " ", pr.pi_lb, " ", pr.pi_ub)

# Reference: the same model when all 13 trials are entered from their counts
full = escalc("OR"; ai = dat.tpos, bi = dat.tneg, ci = dat.cpos, di = dat.cneg)
res_full = rma(Float64.(full.yi), Float64.(full.vi); method = "REML")
println(res.beta, " ", res.tau2, " ", res_full.beta, " ", res_full.tau2)
```

These snippets run on their own once the package is installed (the metadat companion package supplies `dat.bcg`). The scripts that produced the saved results
(`tips-assembling-data-or.R`, `tips-assembling-data-or.py`, `tips-assembling-data-or.jl`) run these snippets, write the numbers to a results file and draw the figure.

Two small differences between the languages. In Python and R, `conv_wald` can take its inputs from a data frame; in Julia it takes plain vectors, and the result
is a small table object whose columns are read with `Metafor.getcol(x, "yi")`. In Julia and Python the transformation is passed as a function (`log`, `np.log`), as in R.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Pooled log odds ratio (standard error) | -0.7445 (0.1857) |
| Pooled odds ratio, 95% confidence interval | 0.4750 (0.3301 to 0.6834) |
| 95% prediction interval for the odds ratio | 0.1440 to 1.5662 |
| tau2, I2 | 0.3361, 92.1 percent |
| Same model, all 13 trials from counts: pooled log odds ratio | -0.7452 |
| Same model, all 13 trials from counts: tau2 | 0.3378 |

### What the conversion recovers

For the three trials the counts are known, so the conversion from a rounded odds ratio and interval can be compared with the exact value (R 5.3-4).

| Trial | Log OR from counts | Log OR from published OR and CI | Variance from counts | Variance from published OR and CI |
|---|---|---|---|---|
| 3 | -1.3863 | -1.3863 | 0.4334 | 0.4282 |
| 6 | -0.9581 | -0.9676 | 0.0099 | 0.0096 |
| 10 | -1.4012 | -1.3863 | 0.0754 | 0.0785 |

The largest difference in a log odds ratio is 0.0149 and in a sampling variance 0.0053: rounding the odds ratio and its limits to two decimals loses some precision,
which matters most when the odds ratio and its limits are small numbers, because one rounding step is then a large relative change. The pooled log odds ratio from the assembled data differs from the all-counts reference by 0.0006.

### Converted trials (OR and CI to log OR)

| Converted trials (OR and CI to log OR) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Log odds ratio, trial 3 | -1.38629 | -1.38629 | -1.38629 | 6.7e-16 | ok |
| Sampling variance, trial 3 | 0.428155 | 0.428155 | 0.428155 | 2.1e-15 | ok |
| Log odds ratio, trial 6 | -0.967584 | -0.967584 | -0.967584 | 4.4e-16 | ok |
| Sampling variance, trial 6 | 0.00961694 | 0.00961694 | 0.00961694 | 5.0e-17 | ok |
| Log odds ratio, trial 10 | -1.38629 | -1.38629 | -1.38629 | 6.7e-16 | ok |
| Sampling variance, trial 10 | 0.0785476 | 0.0785476 | 0.0785476 | 4.2e-16 | ok |

### Random-effects model on the assembled data (REML)

| Random-effects model on the assembled data (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log odds ratio | -0.744546 | -0.744546 | -0.744546 | 6.7e-16 | ok |
| Standard error | 0.185685 | 0.185685 | 0.185685 | 2.5e-16 | ok |
| CI lower | -1.10848 | -1.10848 | -1.10848 | 4.9e-15 | ok |
| CI upper | -0.380609 | -0.380609 | -0.380609 | 7.2e-16 | ok |
| tau2 | 0.336135 | 0.336135 | 0.336135 | 2.8e-16 | ok |
| I2 (percent) | 92.0744 | 92.0744 | 92.0744 | 4.3e-14 | ok |
| Q statistic | 164.19 | 164.19 | 164.19 | 4.5e-13 | ok |

### Back-transformed to the odds ratio scale

| Back-transformed to the odds ratio scale | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled odds ratio | 0.47495 | 0.47495 | 0.47495 | 4.4e-16 | ok |
| CI lower | 0.33006 | 0.33006 | 0.33006 | 4.4e-16 | ok |
| CI upper | 0.683445 | 0.683445 | 0.683445 | 4.4e-16 | ok |
| Prediction interval lower | 0.14403 | 0.14403 | 0.14403 | 6.7e-16 | ok |
| Prediction interval upper | 1.56618 | 1.56618 | 1.56618 | 9.1e-15 | ok |

### Reference: all 13 trials entered from counts

| Reference: all 13 trials entered from counts | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log odds ratio | -0.745178 | -0.745178 | -0.745178 | 3.3e-16 | ok |
| Standard error | 0.186028 | 0.186028 | 0.186028 | 3.1e-16 | ok |
| tau2 | 0.337772 | 0.337772 | 0.337772 | 3.9e-16 | ok |

### Figure

![Forest plot from R](forest-r.png)

![Forest plot from Python](forest-py.png)

![Forest plot from Julia](forest-jl.png)

The three forest plots show the assembled data on the odds ratio scale, produced by each package's own `forest` function (code below; the three trials entered as odds ratio and CI are marked in the labels).

```r
# Forest plot of the assembled data (odds ratio scale). Canvas 9 x 6 in at 200 dpi.
png("forest-r.png", width = 9, height = 6, units = "in", res = 200)
forest(res, atransf = exp, at = log(c(0.05, 0.25, 1, 2)), xlim = c(-9, 5), xlab = "Odds ratio", mlab = "RE model",
       header = c("Trial", "Odds ratio [95% CI]"), cex = 0.8)
dev.off()
```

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

```julia
# Forest plot of the assembled data (odds ratio scale). Canvas 9 x 6 in at 200 dpi (Makie: 2 px per unit).
# Needs CairoMakie in the load path.
using Metafor
using Metafor: render_trace, forest_trace
r = forest_trace(res; atransf = exp, at = log.([0.05, 0.25, 1, 2]), xlim = [-9, 5], xlab = "Odds ratio", mlab = "RE model",
                 header = ["Trial", "Odds ratio [95% CI]"], cex = 0.8)
render_trace(hasproperty(r, :trace) ? r.trace : r.calls; file = joinpath(@__DIR__, "forest-jl.png"), size = (900, 600))
```

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 21 quantities. The largest absolute difference from R in any of them is 4.5e-13 (Random-effects model on the assembled data (REML)); no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Two routes to the same scale.** Counts give an exact log odds ratio and variance. A published odds ratio with a CI gives an approximation that is only as good as the reported precision. If the paper also reports the counts, use them.
- **Why the log scale.** The conversion is done on the log scale because a Wald interval is symmetric there. Back-transforming the pooled estimate and its limits with `exp` is the usual way to report an odds ratio; the prediction interval is back-transformed the same way.
- **Zero cells.** `escalc` handles zero cells with its `add` and `to` arguments, which a published odds ratio cannot. A study that reports only an odds ratio has already had that decision made for you, and you will not know how.
- **Mixing sources.** The assembled model treats all 13 trials alike. Check that the converted trials use the same effect size definition (treatment against control, same direction) and the same confidence level as assumed.
- **Not yet available.** None for this page: every function used here works in all three languages.
- **Credit.** Inspired by the page "Assembling Data for a Meta-Analysis of (Log) Odds Ratios" on the metafor project site (https://www.metafor-project.org/doku.php/tips:assembling_data_or); see the original for the R version. The text, code and figures here were written for this project.
