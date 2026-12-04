# The random-effects Mantel-Haenszel method

## Description

Review software that follows the Cochrane conventions offers, for binary outcomes, an analysis labelled as a random-effects
Mantel-Haenszel method. The name suggests a random-effects version of the Mantel-Haenszel estimator. It is something simpler:
an ordinary inverse-variance random-effects model in which the heterogeneity variance tau2 comes from the DerSimonian-Laird
formula, with one change. The Q statistic that enters the formula measures the spread of the study estimates around the
Mantel-Haenszel pooled estimate, not around the inverse-variance pooled estimate. Everything after that step (the weights,
the pooled estimate, its standard error and interval) is the standard random-effects calculation.

This page rebuilds that calculation step by step with `escalc`, `rma`, `rma.mh` and `predict`, so that the result of such
software can be reproduced and understood. The data are five invented two-arm trials with a binary outcome (events and
group sizes typed into the scripts); they do not come from any published review. The effect size is the log risk ratio.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute the log risk ratio and its sampling variance for each trial with `escalc`.
2. Fit the usual random-effects model with the DerSimonian-Laird estimator, as the reference point.
3. Fit the Mantel-Haenszel model with `rma.mh` and take its Q statistic; recompute it by hand to see what it is.
4. Insert that Q into the DerSimonian-Laird formula, tau2 = max(0, (Q - (k - 1)) / C), where C = sum(w) - sum(w^2) / sum(w) and w = 1 / v.
5. Refit the random-effects model with tau2 fixed at this value and back-transform the result to a risk ratio with `predict`.
6. Compare R, Python and Julia.

### R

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

### Python

```python
# The "random-effects Mantel-Haenszel" calculation, step by step (five invented trials)
import numpy as np
import metafor as mf

# Invented counts: events and group sizes in the treated and the control arm
trial = [f"Trial {i}" for i in range(1, 6)]
ai = np.array([12, 30, 8, 45, 5.0]);   n1i = np.array([120, 250, 95, 400, 60.0])
ci = np.array([22, 34, 21, 52, 14.0]); n2i = np.array([118, 245, 98, 410, 62.0])

# Log risk ratios and their sampling variances
dat = mf.escalc("RR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, slab=trial)
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# 1. Usual random-effects model with the DerSimonian-Laird estimate of tau^2
res_dl  = mf.rma(yi, vi, method="DL", slab=trial)
pred_dl = mf.predict(res_dl, transf=np.exp)

# 2. Mantel-Haenszel pooled risk ratio (a common-effect method) and its heterogeneity statistic
res_mh = mf.rma_mh(ai=ai, n1i=n1i, ci=ci, n2i=n2i, measure="RR")
Q_mh   = float(res_mh.QE)

# The same statistic by hand: inverse-variance weighted squared distances from the MH estimate
wi = 1 / vi
k  = len(yi)
Q_hand = np.sum(wi * (yi - res_mh.beta[0]) ** 2)

# 3. Put that Q into the DerSimonian-Laird formula
C       = np.sum(wi) - np.sum(wi ** 2) / np.sum(wi)
tau2_mh = max(0.0, (Q_mh - (k - 1)) / C)

# 4. Random-effects model with tau^2 fixed at that value
res_remh  = mf.rma(yi, vi, tau2=tau2_mh, slab=trial)
pred_remh = mf.predict(res_remh, transf=np.exp)

# Forest plot of the final model
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.forest(res_remh, atransf=np.exp, at=np.log([0.1, 0.25, 0.5, 1, 2]), xlab="Risk ratio (log scale)",
              header=["Trial", "Risk ratio [95% CI]"], mlab="Random effects, tau^2 from the MH-based Q", draw=False)
fig, ax = render(r["trace"], figsize=(8, 4.5)); fig.set_size_inches(8, 4.5)
fig.savefig("forest_Python.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# The "random-effects Mantel-Haenszel" calculation, step by step (five invented trials)
using Metafor
using Metafor: forest_trace, render_trace

# Invented counts: events and group sizes in the treated and the control arm
trial = ["Trial $i" for i in 1:5]
ai = [12, 30, 8, 45, 5.0];   n1i = [120, 250, 95, 400, 60.0]
ci = [22, 34, 21, 52, 14.0]; n2i = [118, 245, 98, 410, 62.0]

# Log risk ratios and their sampling variances
dat = escalc("RR"; ai = ai, n1i = n1i, ci = ci, n2i = n2i, slab = trial)
yi = Float64.(dat.yi); vi = Float64.(dat.vi)

# 1. Usual random-effects model with the DerSimonian-Laird estimate of tau^2
res_dl  = rma(yi, vi; method = "DL", slab = trial)
pred_dl = predict(res_dl; transf = exp)

# 2. Mantel-Haenszel pooled risk ratio (a common-effect method) and its heterogeneity statistic
res_mh = rma_mh(ai = ai, n1i = n1i, ci = ci, n2i = n2i, measure = "RR")
Q_mh   = res_mh.QE

# The same statistic by hand: inverse-variance weighted squared distances from the MH estimate
wi = 1 ./ vi
k  = length(yi)
Q_hand = sum(wi .* (yi .- res_mh.beta[1]) .^ 2)

# 3. Put that Q into the DerSimonian-Laird formula
C       = sum(wi) - sum(wi .^ 2) / sum(wi)
tau2_mh = max(0.0, (Q_mh - (k - 1)) / C)

# 4. Random-effects model with tau^2 fixed at that value
res_remh  = rma(yi, vi; tau2 = tau2_mh, slab = trial)
pred_remh = predict(res_remh; transf = exp)

# Forest plot of the final model
r = forest_trace(res_remh; atransf = exp, at = log.([0.1, 0.25, 0.5, 1, 2]), xlab = "Risk ratio (log scale)",
                 header = ["Trial", "Risk ratio [95% CI]"], mlab = "Random effects, tau^2 from the MH-based Q")
render_trace(r.trace; file = "forest_Julia.png", size = (800, 450))
```

The snippets run on their own once the packages are installed (the Julia figure needs CairoMakie). The scripts that produced the
saved results (`remh.R`, `remh.py`, `remh.jl`) run these snippets and write the numbers to a results file; `build_page.py` turns
the three results files into this page.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | Usual DL model | tau2 from the MH-based Q |
|---|---|---|
| Q statistic used | 6.8632 | 6.8789 |
| tau2 | 0.0614 | 0.0617 |
| Pooled risk ratio | 0.6556 | 0.6554 |
| 95% confidence interval | 0.4652 to 0.9240 | 0.4648 to 0.9242 |
| 95% prediction interval | 0.3618 to 1.1882 | 0.3612 to 1.1894 |

The Mantel-Haenszel pooled risk ratio itself, a common-effect estimate, is 0.7051 (0.5550 to 0.8957).

### Effect sizes

| Effect sizes | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| log risk ratios (5 trials) | -0.622943, -0.145366, -0.93399, ... (5 values) | -0.622943, -0.145366, -0.93399, ... (5 values) | -0.622943, -0.145366, -0.93399, ... (5 values) | 3.9e-16 | ok |
| sampling variances | 0.11198, 0.0546635, 0.151889, ... (5 values) | 0.11198, 0.0546635, 0.151889, ... (5 values) | 0.11198, 0.0546635, 0.151889, ... (5 values) | 2.5e-16 | ok |

### Usual DerSimonian-Laird model

| Usual DerSimonian-Laird model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Q statistic (around the inverse-variance estimate) | 6.86318 | 6.86318 | 6.86318 | 8.9e-16 | ok |
| I2 (%) | 41.718 | 41.718 | 41.718 | 5.7e-14 | ok |
| tau2 | 0.0613831 | 0.0613831 | 0.0613831 | 6.9e-18 | ok |
| pooled log risk ratio | -0.422181 | -0.422181 | -0.422181 | 6.1e-16 | ok |
| standard error | 0.175083 | 0.175083 | 0.175083 | 2.2e-16 | ok |
| pooled risk ratio | 0.655615 | 0.655615 | 0.655615 | 0 | ok |
| risk ratio, CI lower | 0.465177 | 0.465177 | 0.465177 | 5.6e-16 | ok |
| risk ratio, CI upper | 0.924016 | 0.924016 | 0.924016 | 1.3e-15 | ok |
| risk ratio, prediction interval lower | 0.361755 | 0.361755 | 0.361755 | 5.0e-16 | ok |
| risk ratio, prediction interval upper | 1.18818 | 1.18818 | 1.18818 | 3.8e-15 | ok |

### Mantel-Haenszel step

| Mantel-Haenszel step | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| MH pooled log risk ratio | -0.349407 | -0.349407 | -0.349407 | 2.2e-16 | ok |
| standard error | 0.1221 | 0.1221 | 0.1221 | 4.0e-16 | ok |
| MH pooled risk ratio | 0.705106 | 0.705106 | 0.705106 | 3.3e-16 | ok |
| risk ratio, CI lower | 0.555038 | 0.555038 | 0.555038 | 3.3e-16 | ok |
| risk ratio, CI upper | 0.895749 | 0.895749 | 0.895749 | 3.3e-16 | ok |
| Q statistic from rma.mh (around the MH estimate) | 6.8789 | 6.8789 | 6.8789 | 4.4e-15 | ok |
| the same Q computed by hand | 6.8789 | 6.8789 | 6.8789 | 4.4e-15 | ok |
| C, the scaling constant of the DL formula | 46.6445 | 46.6445 | 46.6445 | 4.3e-14 | ok |
| tau2 from the MH-based Q | 0.0617202 | 0.0617202 | 0.0617202 | 2.1e-17 | ok |

### Random-effects model with tau2 fixed at the MH-based value

| Random-effects model with tau2 fixed | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 (fixed) | 0.0617202 | 0.0617202 | 0.0617202 | 2.1e-17 | ok |
| pooled log risk ratio | -0.422467 | -0.422467 | -0.422467 | 3.3e-16 | ok |
| standard error | 0.175304 | 0.175304 | 0.175304 | 3.9e-16 | ok |
| pooled risk ratio | 0.655428 | 0.655428 | 0.655428 | 4.4e-16 | ok |
| risk ratio, CI lower | 0.464843 | 0.464843 | 0.464843 | 3.9e-16 | ok |
| risk ratio, CI upper | 0.924153 | 0.924153 | 0.924153 | 1.3e-15 | ok |
| risk ratio, prediction interval lower | 0.361168 | 0.361168 | 0.361168 | 3.9e-16 | ok |
| risk ratio, prediction interval upper | 1.18943 | 1.18943 | 1.18943 | 1.3e-15 | ok |

### Forest plot

The forest plot shows the five trials and the summary of the final model, drawn by the `forest` function of each package.

| R | Python | Julia |
|---|---|---|
| ![Forest plot drawn in R](forest_R.png) | ![Forest plot drawn in Python](forest_Python.png) | ![Forest plot drawn in Julia](forest_Julia.png) |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 29 quantities (a vector counts as one quantity, and the difference shown is the largest over its elements). The largest absolute difference from R is 5.7e-14. No quantity differs by more than 1e-6, the tolerance of the check column. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.
All quantities on this page are closed-form calculations (no iterative estimation is involved once tau2 is fixed), so the agreement is at the level of rounding error.

## How to read it

- **What changes.** Only the Q statistic. Around the inverse-variance estimate it is 6.8632; around the Mantel-Haenszel estimate it is 6.8789.
  The inverse-variance estimate is the value that makes this weighted sum of squares as small as possible, so the Q around any other value, the Mantel-Haenszel
  estimate included, can only be equal or larger. The tau2 from the MH-based Q is therefore never smaller than the usual DerSimonian-Laird value.
- **How much it matters here.** tau2 moves from 0.0614 to 0.0617, and the pooled risk ratio from 0.6556 to 0.6554.
  The intervals differ in the third or fourth decimal. With trials of this size the two analyses tell the same story; the gap grows when the Mantel-Haenszel
  and inverse-variance estimates are far apart, which happens with sparse data.
- **Q by hand.** The row "the same Q computed by hand" confirms what `rma.mh` returns as its heterogeneity statistic for the risk ratio: the sum of
  inverse-variance weighted squared distances of the log risk ratios from the Mantel-Haenszel estimate.
- **What the name does not deliver.** The Mantel-Haenszel estimator is valued because it behaves well when events are rare, without relying on
  large-sample variances for each study. The final model on this page weights studies by inverse variances like any other random-effects model, so that advantage is not
  inherited. If the data are sparse, a model built for sparse data (for example `rma.glmm`) is the better tool.
- **Fixing tau2.** Passing `tau2` to `rma` skips estimation and treats the value as known. The printed estimator name is then not meaningful; the model is
  defined by the supplied value.
- **Zero cells.** None of the invented trials has a zero cell. With zero cells, the continuity correction is controlled by the `add` and `to` arguments, and `rma.mh`
  has separate settings for the individual study estimates and for the pooled Mantel-Haenszel estimate, so check them before comparing with other software.

## Not yet available

Nothing needed for this page is missing in Python or Julia.

## Credit

Inspired by the "random-effects Mantel-Haenszel method" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:random_effects_mh_method; see the original for the R version. The text, code, data and figures on this page were written for this project.
