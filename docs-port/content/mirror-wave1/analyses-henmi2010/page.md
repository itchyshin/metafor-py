# Henmi and Copas (2010): a confidence interval that allows for the estimated weights

## Description

The usual confidence interval of a random-effects meta-analysis treats the weights as known. They are not: each weight is
`1 / (vi + tau^2)`, and both the sampling variances `vi` and the heterogeneity variance `tau^2` are estimates. With few studies, or with
a lot of heterogeneity, the usual interval is then too narrow and covers the true mean less often than the nominal 95 percent. Henmi
and Copas (2010, Statistics in Medicine) proposed an interval that accounts for this. In metafor it is the function `hc`, which takes
a fitted `rma` model. It centres the interval on the fixed-effect estimate and takes the DerSimonian-Laird estimate of `tau^2` for the
width.

This page uses 16 trials of stimulation of the P6 acupuncture point against postoperative nausea (`dat.lee2004` from the metadat
companion packages; the effect size is the log odds ratio, and a negative value favours the treatment). It fits the usual model, applies `hc`, and compares the two intervals
in R metafor 5.3-4, metafor for Python and metafor for Julia. A second comparison uses only the first 8 trials, where the difference matters more.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the trials and compute log odds ratios with `escalc`.
2. Fit the usual random-effects model by REML.
3. Apply `hc` to the fitted model; repeat on the odds ratio scale with `transf = exp`.
4. Fit the fixed-effect and DerSimonian-Laird models to see where the Henmi-Copas estimate and width come from.
5. Repeat the comparison on the first 8 trials.
6. Draw a forest plot of the trials with the usual summary.

### R

```r
# Henmi and Copas confidence interval for a random-effects meta-analysis (16 trials of P6 acupuncture point stimulation)
library(metafor)

# Log odds ratios of postoperative nausea, treated versus control
dat <- escalc(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.lee2004,
              slab = paste(study, year))

# Usual random-effects model (REML) and the Henmi-Copas interval
res <- rma(yi, vi, data = dat, method = "REML")
res
hc_res <- hc(res)
hc_res

# On the odds ratio scale
hc(res, transf = exp)

# The same comparison when the usual model uses the DerSimonian-Laird estimate of tau^2
res_dl <- rma(yi, vi, data = dat, method = "DL")
hc_dl <- hc(res_dl)

# The fixed-effect estimate (weights 1/vi), for comparison with the centre of the Henmi-Copas interval
res_fe <- rma(yi, vi, data = dat, method = "FE")

# Fewer studies: the first 8 trials only
res8 <- rma(yi, vi, data = dat[1:8, ])
hc8 <- hc(res8)

# Forest plot of the 16 trials with the usual random-effects summary
png("forest_R.png", width = 8, height = 5.5, units = "in", res = 200)
forest(res, atransf = exp, at = log(c(0.05, 0.25, 1, 4)), xlim = c(-8, 5), alim = log(c(0.05, 6)),
       xlab = "Odds ratio (log scale)", header = c("Trial", "Odds ratio [95% CI]"), mlab = "Random effects (REML)")
dev.off()
```

### Python

```python
# Henmi and Copas confidence interval for a random-effects meta-analysis (16 trials of P6 acupuncture point stimulation)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset("dat.lee2004")   # columns: id, study, year, ai, n1i, ci, n2i

# Log odds ratios of postoperative nausea, treated versus control
dat = mf.escalc(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
slab = [f"{s} {int(y)}" for s, y in zip(dat["study"], dat["year"])]
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# Usual random-effects model (REML) and the Henmi-Copas interval
res = mf.rma(yi, vi, method="REML", slab=slab)
print(res)
hc_res = mf.hc(res)
print(hc_res)

# On the odds ratio scale
print(mf.hc(res, transf=np.exp))

# The same comparison when the usual model uses the DerSimonian-Laird estimate of tau^2
res_dl = mf.rma(yi, vi, method="DL")
hc_dl = mf.hc(res_dl)

# The fixed-effect estimate (weights 1/vi), for comparison with the centre of the Henmi-Copas interval
res_fe = mf.rma(yi, vi, method="FE")

# Fewer studies: the first 8 trials only
res8 = mf.rma(yi[:8], vi[:8])
hc8 = mf.hc(res8)

# Forest plot of the 16 trials with the usual random-effects summary
r = mf.forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-8, 5), alim=np.log([0.05, 6]),
              xlab="Odds ratio (log scale)", header=["Trial", "Odds ratio [95% CI]"], mlab="Random effects (REML)", draw=False)
fig, ax = render(r["trace"], figsize=(8, 5.5)); fig.set_size_inches(8, 5.5)
fig.savefig("forest_Python.png", dpi=200); plt.close(fig)
```

### Julia

```julia
# Henmi and Copas confidence interval for a random-effects meta-analysis (16 trials of P6 acupuncture point stimulation)
using Metafor
using Metafor: forest_trace, render_trace

dat = load_dataset("dat.lee2004")   # columns: id, study, year, ai, n1i, ci, n2i

# Log odds ratios of postoperative nausea, treated versus control
dat = escalc("OR"; ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, data = dat)
slab = string.(dat.study, " ", Int.(dat.year))

# Usual random-effects model (REML) and the Henmi-Copas interval
res = rma(dat.yi, dat.vi; method = "REML", slab = slab)
res
hc_res = hc(res)
hc_res

# On the odds ratio scale
hc(res; transf = exp)

# The same comparison when the usual model uses the DerSimonian-Laird estimate of tau^2
res_dl = rma(dat.yi, dat.vi; method = "DL")
hc_dl = hc(res_dl)

# The fixed-effect estimate (weights 1/vi), for comparison with the centre of the Henmi-Copas interval
res_fe = rma(dat.yi, dat.vi; method = "FE")

# Fewer studies: the first 8 trials only
res8 = rma(dat.yi[1:8], dat.vi[1:8])
hc8 = hc(res8)

# Forest plot of the 16 trials with the usual random-effects summary
fr = forest_trace(res; atransf = exp, at = log.([0.05, 0.25, 1, 4]), xlim = [-8, 5], alim = log.([0.05, 6]),
                 xlab = "Odds ratio (log scale)", header = ["Trial", "Odds ratio [95% CI]"], mlab = "Random effects (REML)")
render_trace(fr.trace; file = "forest_Julia.png", size = (800, 550))
```

The scripts that produced the saved results (`henmi2010.R`, `henmi2010.py`, `henmi2010.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## Results

The usual REML model gives a log odds ratio of -0.6820 (standard error 0.2013, 95% interval -1.0766 to -0.2874),
that is an odds ratio of 0.506 (0.341 to 0.750). The Henmi-Copas result is -0.5145 (standard error 0.2178, interval -0.9994 to -0.0295),
an odds ratio of 0.598 (0.368 to 0.971). The Henmi-Copas interval is 23 percent wider than the usual one and its
upper limit comes close to zero (an odds ratio of 0.97), so the conclusion is less secure than the usual interval suggests.

### Usual random-effects model, REML (16 trials)

| Usual random-effects model, REML (16 trials) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate (log odds ratio) | -0.682016 | -0.682016 | -0.682016 | 2.2e-16 | ok |
| Standard error | 0.201322 | 0.201322 | 0.201322 | 2.8e-17 | ok |
| z value | -3.38769 | -3.38769 | -3.38769 | 8.9e-16 | ok |
| p value | 0.000704838 | 0.000704838 | 0.000704838 | 3.5e-18 | ok |
| CI lower | -1.0766 | -1.0766 | -1.0766 | 1.3e-15 | ok |
| CI upper | -0.287433 | -0.287433 | -0.287433 | 3.9e-16 | ok |
| tau^2 | 0.352603 | 0.352603 | 0.352603 | 5.6e-16 | ok |
| I^2 (percent) | 62.346 | 62.346 | 62.346 | 2.8e-14 | ok |
| Q statistic (15 df) | 38.4231 | 38.4231 | 38.4231 | 3.6e-14 | ok |

### Henmi-Copas interval, from the REML model (16 trials)

| Henmi-Copas interval, from the REML model (16 trials) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -0.51446 | -0.51446 | -0.51446 | 4.4e-16 | ok |
| Standard error | 0.217794 | 0.217794 | 0.217794 | 4.4e-16 | ok |
| CI lower | -0.999383 | -0.999383 | -0.999383 | 2.2e-16 | ok |
| CI upper | -0.0295373 | -0.0295373 | -0.0295373 | 2.0e-16 | ok |
| tau^2 (DerSimonian-Laird) | 0.332538 | 0.332538 | 0.332538 | 2.2e-16 | ok |
| Odds ratio scale, estimate | 0.597823 | 0.597823 | 0.597823 | 2.2e-16 | ok |
| Odds ratio scale, CI lower | 0.368106 | 0.368106 | 0.368106 | 5.6e-17 | ok |
| Odds ratio scale, CI upper | 0.970895 | 0.970895 | 0.970895 | 4.4e-16 | ok |

### Other fits used for comparison (16 trials)

| Other fits used for comparison (16 trials) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Fixed-effect estimate | -0.51446 | -0.51446 | -0.51446 | 6.7e-16 | ok |
| Fixed-effect standard error | 0.11276 | 0.11276 | 0.11276 | 8.3e-17 | ok |
| DL model: estimate | -0.678724 | -0.678724 | -0.678724 | 1.1e-16 | ok |
| DL model: standard error | 0.197774 | 0.197774 | 0.197774 | 4.7e-16 | ok |
| DL model: CI lower | -1.06635 | -1.06635 | -1.06635 | 4.4e-15 | ok |
| DL model: CI upper | -0.291095 | -0.291095 | -0.291095 | 1.2e-15 | ok |
| Henmi-Copas from the DL model: CI lower | -0.999383 | -0.999383 | -0.999383 | 2.2e-16 | ok |
| Henmi-Copas from the DL model: CI upper | -0.0295373 | -0.0295373 | -0.0295373 | 2.0e-16 | ok |

### First 8 trials only

| First 8 trials only | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Usual REML model: estimate | -0.391686 | -0.391686 | -0.391686 | 1.7e-16 | ok |
| Usual REML model: CI lower | -0.837847 | -0.837847 | -0.837847 | 1.6e-15 | ok |
| Usual REML model: CI upper | 0.0544754 | 0.0544754 | 0.0544754 | 1.2e-15 | ok |
| Usual REML model: tau^2 | 0.183604 | 0.183604 | 0.183604 | 7.2e-16 | ok |
| Henmi-Copas: estimate | -0.307808 | -0.307808 | -0.307808 | 2.8e-16 | ok |
| Henmi-Copas: CI lower | -0.888633 | -0.888633 | -0.888633 | 4.4e-16 | ok |
| Henmi-Copas: CI upper | 0.273016 | 0.273016 | 0.273016 | 3.3e-16 | ok |
| Henmi-Copas: tau^2 | 0.184262 | 0.184262 | 0.184262 | 3.1e-16 | ok |

![Forest plot of the 16 trials, R](forest_R.png)

![Forest plot of the 16 trials, Python](forest_Python.png)

![Forest plot of the 16 trials, Julia](forest_Julia.png)

The three forest plots are drawn by the plot function of each package; they show the trial estimates and the usual random-effects summary on the odds ratio scale.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 33 quantities. The largest absolute difference from R in any of them is 3.6e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.

## How to read it

- **Where the centre comes from.** The Henmi-Copas estimate (-0.5145) equals the fixed-effect estimate (-0.5145) and is not the random-effects estimate (-0.6820). It is therefore not the same point
  as the centre of the usual interval, so the two intervals are shifted as well as differently wide.
- **Where the width comes from.** The standard error of the Henmi-Copas interval (0.2178) is far larger than the fixed-effect one (0.1128) because it carries the between-trial variance, and it is also larger than the usual random-effects
  standard error (0.2013) because it allows for the uncertainty in the weights.
- **The estimator of tau^2.** `hc` uses the DerSimonian-Laird estimate (0.3325) whatever estimator the model passed in was fitted with, so the Henmi-Copas lines for the REML and DL fits are identical
  (-0.9994 to -0.0295 in both).
- **Few studies.** On the first 8 trials the usual REML interval is -0.838 to 0.054 and the Henmi-Copas interval is -0.889 to 0.273; the ratio of widths is
  1.30, against 1.23 with all 16 trials. This is one data set, so it illustrates the direction of the effect and does not measure coverage.
- **When to use it.** It is a sensitivity analysis next to the usual interval, most useful when the number of studies is small. It is available only for models without moderators.

## Not yet available

Nothing needed for this page is missing in either package.

## Credit

Inspired by the Henmi and Copas (2010) analysis page of the metafor project (https://www.metafor-project.org/doku.php/analyses:henmi2010); see the original for the R version. Reference: Henmi, M. and Copas, J. B. (2010). Confidence intervals for random effects meta-analysis and robustness to publication bias. Statistics in Medicine, 29, 2969-2983.
