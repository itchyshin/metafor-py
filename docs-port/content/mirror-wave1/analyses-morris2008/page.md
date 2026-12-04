# Standardized mean change in pre-post studies

## Description

In a pre-post design the same participants are measured before and after an intervention, and the effect size of interest is the change in the mean divided by a
standard deviation. Morris (2008) compared several ways to do that division and recommended standardizing by the pre-test SD, which gives the effect size
`SMCR` in metafor. Its sampling variance needs the correlation between the before and after scores, and its small-sample bias is removed by multiplying
by a correction factor that depends on the degrees of freedom. The factor is available by itself as `cmicalc`.

This page works through that on seven made-up pre-post studies (they are not from any real study): `escalc` with `measure = "SMCR"`, the
correction factor from `cmicalc` checked by hand, a random-effects model, and a sensitivity analysis in which the reported correlations are replaced by one assumed value.
It is run in R metafor 5.3-4, metafor for Python and metafor for Julia. Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Enter, for each study, the number of participants, the means before and after, the SD before and the correlation between before and after scores.
2. Compute the standardized mean change with `escalc` and the measure `SMCR` (change divided by the pre-test SD, bias-corrected).
3. Compute the correction factor with `cmicalc`, in its exact and approximate forms, and confirm that the uncorrected change times the exact factor equals the `escalc` result.
4. Fit a random-effects model by REML.
5. Refit with every correlation set to 0.5, to see how much the unknown-correlation assumption matters.
6. Draw a forest plot and compare the numbers across languages.

### R

```r
# Standardized mean change for pre-post designs (SMCR), with our own small example: 7 studies
library(metafor)

dat <- data.frame(study = 1:7,
                  n      = c(20, 35, 48, 15, 62, 28, 40),                  # participants measured before and after
                  m_pre  = c(24.5, 31.2, 18.7, 42.0, 27.3, 35.8, 22.1),    # mean before
                  m_post = c(27.9, 33.0, 22.5, 47.8, 29.1, 42.0, 24.0),    # mean after
                  sd_pre = c(6.1, 7.4, 5.2, 9.8, 6.6, 8.1, 5.9),           # SD before (the standardizer)
                  ri     = c(0.62, 0.48, 0.71, 0.55, 0.66, 0.40, 0.58))    # correlation between before and after scores

# Standardized mean change using the pre-test SD, with the small-sample bias correction built in
dat <- escalc(measure = "SMCR", m1i = m_post, m2i = m_pre, sd1i = sd_pre, ni = n, ri = ri, data = dat)

# The correction factor itself: exact and approximate versions, for n - 1 degrees of freedom
J_exact  <- cmicalc(dat$n - 1)
J_approx <- cmicalc(dat$n - 1, method = "approx")

# Uncorrected standardized mean change, and the correction applied by hand
d_raw <- (dat$m_post - dat$m_pre) / dat$sd_pre
cbind(d_raw, J_exact, by_hand = J_exact * d_raw, escalc = dat$yi)

# Random-effects model
res <- rma(yi, vi, data = dat, method = "REML")
res

# Sensitivity: replace the study-specific correlations by a single assumed value of 0.5
dat5 <- escalc(measure = "SMCR", m1i = m_post, m2i = m_pre, sd1i = sd_pre, ni = n, ri = rep(0.5, 7), data = dat[1:7, 1:6])
res5 <- rma(yi, vi, data = dat5, method = "REML")
res5

# Forest plot
png("forest-r.png", width = 1000, height = 650, res = 150)
forest(res, slab = paste("Study", dat$study), xlab = "Standardized mean change", header = TRUE)
dev.off()
```

### Python

```python
# Standardized mean change for pre-post designs (SMCR), with our own small example: 7 studies
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

study = np.arange(1, 8)
n      = np.array([20, 35, 48, 15, 62, 28, 40])                      # participants measured before and after
m_pre  = np.array([24.5, 31.2, 18.7, 42.0, 27.3, 35.8, 22.1])        # mean before
m_post = np.array([27.9, 33.0, 22.5, 47.8, 29.1, 42.0, 24.0])        # mean after
sd_pre = np.array([6.1, 7.4, 5.2, 9.8, 6.6, 8.1, 5.9])               # SD before (the standardizer)
ri     = np.array([0.62, 0.48, 0.71, 0.55, 0.66, 0.40, 0.58])        # correlation between before and after scores

# Standardized mean change using the pre-test SD, with the small-sample bias correction built in
dat = mf.escalc("SMCR", m1i=m_post, m2i=m_pre, sd1i=sd_pre, ni=n, ri=ri)
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# The correction factor itself: exact and approximate versions, for n - 1 degrees of freedom
J_exact = mf.cmicalc(n - 1)
J_approx = mf.cmicalc(n - 1, method="approx")

# Uncorrected standardized mean change, and the correction applied by hand
d_raw = (m_post - m_pre) / sd_pre
print(np.column_stack([d_raw, J_exact, J_exact * d_raw, yi]))

# Random-effects model
res = mf.rma(yi, vi, method="REML", slab=[f"Study {i}" for i in study])
print(res)

# Sensitivity: replace the study-specific correlations by a single assumed value of 0.5
dat5 = mf.escalc("SMCR", m1i=m_post, m2i=m_pre, sd1i=sd_pre, ni=n, ri=np.full(7, 0.5))
res5 = mf.rma(np.asarray(dat5["yi"], float), np.asarray(dat5["vi"], float), method="REML")
print(res5)

# Forest plot
fp = mf.forest(res, xlab="Standardized mean change", header=True, draw=False)
fig, ax = render(fp["trace"], figsize=(6.7, 4.4)); fig.set_size_inches(6.7, 4.4)
fig.savefig("forest-py.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# Standardized mean change for pre-post designs (SMCR), with our own small example: 7 studies
using Metafor, CairoMakie

n      = [20, 35, 48, 15, 62, 28, 40]                      # participants measured before and after
m_pre  = [24.5, 31.2, 18.7, 42.0, 27.3, 35.8, 22.1]        # mean before
m_post = [27.9, 33.0, 22.5, 47.8, 29.1, 42.0, 24.0]        # mean after
sd_pre = [6.1, 7.4, 5.2, 9.8, 6.6, 8.1, 5.9]               # SD before (the standardizer)
ri     = [0.62, 0.48, 0.71, 0.55, 0.66, 0.40, 0.58]        # correlation between before and after scores

# Standardized mean change using the pre-test SD, with the small-sample bias correction built in
dat = escalc("SMCR"; m1i = m_post, m2i = m_pre, sd1i = sd_pre, ni = n, ri = ri)
yi, vi = dat.yi, dat.vi

# The correction factor itself: exact and approximate versions, for n - 1 degrees of freedom
J_exact = cmicalc(n .- 1)
J_approx = cmicalc(n .- 1; correct = "approx")   # the keyword is `correct` here, `method` in R and Python

# Uncorrected standardized mean change, and the correction applied by hand
d_raw = (m_post .- m_pre) ./ sd_pre
hcat(d_raw, J_exact, J_exact .* d_raw, yi)

# Random-effects model
res = rma(yi, vi; method = "REML", slab = ["Study $i" for i in 1:7])
res

# Sensitivity: replace the study-specific correlations by a single assumed value of 0.5
dat5 = escalc("SMCR"; m1i = m_post, m2i = m_pre, sd1i = sd_pre, ni = n, ri = fill(0.5, 7))
res5 = rma(dat5.yi, dat5.vi; method = "REML")
res5

# Forest plot
fp = forest_trace(res; xlab = "Standardized mean change", header = true)
Metafor.render_trace(fp.trace; file = "forest-jl.png", size = (500, 330))
```

These snippets run on their own once the package is installed. The scripts that produced the saved results (`morris2008.R`, `morris2008.py`, `morris2008.jl`) run these snippets and
additionally write the numbers to a results file; `run_all.sh` runs the three in turn.

Not yet available, or different: in Julia the option of `cmicalc` that chooses the exact or approximate factor is called `correct` (it takes `"exact"`, `"approx"`, `true` or `false`), whereas
R and Python call it `method`. The two give the same factors, as the first table shows, and no option of `cmicalc` that R offers is missing; the only difference is the name of the argument.

## Results

The pooled standardized mean change is 0.4564 (standard error 0.0875, 95% interval 0.2848 to 0.6279), so on average participants
moved by about half a pre-test SD. With every correlation set to 0.5 the pooled value is 0.4529 (standard error 0.0875). The tables set R, Python and Julia side by side.

### Effect sizes and correction factors

| Effect sizes and correction factors | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Standardized mean change yi (corrected) | 0.535032, 0.237831, 0.719035, ... (7 values) | 0.535032, 0.237831, 0.719035, ... (7 values) | 0.535032, 0.237831, 0.719035, ... (7 values) | 7.5e-15 | ok |
| Sampling variances vi | 0.0451565, 0.0305223, 0.0174689, ... (7 values) | 0.0451565, 0.0305223, 0.0174689, ... (7 values) | 0.0451565, 0.0305223, 0.0174689, ... (7 values) | 1.2e-16 | ok |
| Uncorrected change (post - pre) / SD pre | 0.557377, 0.243243, 0.730769, ... (7 values) | 0.557377, 0.243243, 0.730769, ... (7 values) | 0.557377, 0.243243, 0.730769, ... (7 values) | 5.6e-16 | ok |
| Correction factor, exact | 0.95991, 0.97775, 0.983943, ... (7 values) | 0.95991, 0.97775, 0.983943, ... (7 values) | 0.95991, 0.97775, 0.983943, ... (7 values) | 2.9e-14 | ok |
| Correction factor, approximate | 0.96, 0.977778, 0.983957, ... (7 values) | 0.96, 0.977778, 0.983957, ... (7 values) | 0.96, 0.977778, 0.983957, ... (7 values) | 4.4e-16 | ok |
| Uncorrected change times exact factor (by hand) | 0.535032, 0.237831, 0.719035, ... (7 values) | 0.535032, 0.237831, 0.719035, ... (7 values) | 0.535032, 0.237831, 0.719035, ... (7 values) | 7.5e-15 | ok |

### Random-effects model with the observed correlations (REML)

| Random-effects model with the observed correlations (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.456357 | 0.456357 | 0.456357 | 2.5e-15 | ok |
| Standard error | 0.0875475 | 0.0875475 | 0.0875475 | 6.2e-16 | ok |
| z value | 5.21268 | 5.21268 | 5.21268 | 5.9e-14 | ok |
| p value | 1.86127e-07 | 1.86127e-07 | 1.86127e-07 | 5.5e-20 | ok |
| CI lower | 0.284768 | 0.284768 | 0.284768 | 3.3e-15 | ok |
| CI upper | 0.627947 | 0.627947 | 0.627947 | 3.2e-15 | ok |
| tau^2 | 0.0239311 | 0.0239311 | 0.0239311 | 7.3e-16 | ok |
| I^2 (percent) | 47.0677 | 47.0677 | 47.0677 | 8.0e-13 | ok |
| Q statistic (6 df) | 11.1568 | 11.1568 | 11.1568 | 1.7e-13 | ok |
| Log-likelihood | 0.459825 | 0.459825 | 0.459825 | 3.7e-14 | ok |

### Sensitivity model with all correlations set to 0.5

| Sensitivity model with all correlations set to 0.5 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.452911 | 0.452911 | 0.452911 | 2.1e-15 | ok |
| Standard error | 0.0875198 | 0.0875198 | 0.0875198 | 6.4e-16 | ok |
| z value | 5.17495 | 5.17495 | 5.17495 | 5.0e-14 | ok |
| p value | 2.27968e-07 | 2.27968e-07 | 2.27968e-07 | 5.9e-20 | ok |
| CI lower | 0.281375 | 0.281375 | 0.281375 | 2.3e-15 | ok |
| CI upper | 0.624447 | 0.624447 | 0.624447 | 2.2e-15 | ok |
| tau^2 | 0.0195038 | 0.0195038 | 0.0195038 | 7.0e-16 | ok |
| I^2 (percent) | 37.4079 | 37.4079 | 37.4079 | 9.0e-13 | ok |
| Q statistic (6 df) | 9.05218 | 9.05218 | 9.05218 | 1.4e-13 | ok |
| Log-likelihood | 0.42374 | 0.42374 | 0.42374 | 3.7e-14 | ok |

### Forest plot

The same plot drawn by each language (R first, then Python, then Julia).

![Forest plot of standardized mean changes, R](forest-r.png)

![Forest plot of standardized mean changes, Python](forest-py.png)

![Forest plot of standardized mean changes, Julia](forest-jl.png)

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 26 quantities (vectors count as one quantity; the difference shown is the largest over all elements). The largest absolute difference from R in any of them is 9.0e-13, so no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to
`results_R.json`, `results_Python.json` and `results_Julia.json`. The between-study variance comes from an iterative optimiser, so it is the quantity most likely to
differ in the last digits; the closed-form quantities (effect sizes, variances and correction factors) agree to rounding error.

## How to read it

- **What is being standardized.** The change in means is divided by the SD before the intervention, a quantity the intervention has not touched. Dividing by the SD of the change scores instead gives a different effect size
  (`SMCC`) whose size depends on the before-after correlation even when nothing about the intervention changes; that is the main reason for preferring `SMCR` when a pre-test SD is reported.
- **The correction factor.** The raw ratio overstates the true effect slightly in small samples. The factor lies below one and approaches one as the sample grows: here it ranges from 0.945 (n = 15) to 0.988 (n = 62). The approximate form
  `1 - 3 / (4 df - 1)` differs from the exact gamma-function form by at most 1.7e-04 in these data. Multiplying the uncorrected change by the exact factor reproduces the `escalc` value to within 0.0e+00.
- **The correlation matters for the variance, not the estimate.** The point estimates `yi` do not use the correlation, but `vi` does, so the weights and the standard error of the pooled value do. Study-specific correlations were available here; when a study does not report one it has to be borrowed or assumed, and
  the sensitivity model shows how far the pooled value (0.4564 against 0.4529) and the heterogeneity (I^2 47.1 against 37.4 percent) move with a fixed 0.5. Report the value used.
- **Credit.** Inspired by the metafor project page on Morris (2008), https://www.metafor-project.org/doku.php/analyses:morris2008 ; see the original for the R version. The data, code, figures and text on this page were written for this project.
