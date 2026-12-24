# When tau^2 goes up after adding a moderator

## Description

In a meta-regression the estimate of tau^2 is the leftover, residual heterogeneity after the moderators have been accounted for. People often expect that adding a
moderator can only lower it, and are surprised, sometimes alarmed, when it goes up. This page shows that this can happen with perfectly ordinary data, explains why it is not a
bug, and gives the numbers that tell you what the moderator did. We use two examples: 48 trials of writing-to-learn interventions with school grade level as the moderator
(data set `dat.bangertdrowns2004` from the companion data package; rows not shown) and a table of eight invented studies written out in the scripts, where the effect is easy to see.

We run everything in R metafor 5.3-4, metafor for Python and metafor for Julia and check that the three agree.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the random-effects model without moderator and the meta-regression with the moderator, both by REML, and compare tau^2.
2. Fit the same two models by maximum likelihood and compare them with a likelihood ratio test (full model first, reduced model second).
3. Test the moderator with an omnibus Wald test (`anova` with `btt`); read the pseudo-R^2.
4. Repeat with the eight-study example, where tau^2 rises a lot under REML.
5. Plot the meta-regression.

### R

```r
# Why the residual tau^2 can go up when a moderator is added
library(metafor)
library(metadat)

# Part 1: writing-intervention trials (48 studies), grade level (1 to 4) as a moderator
dat <- dat.bangertdrowns2004
res0 <- rma(yi, vi, data = dat, method = "REML")               # no moderator: total tau^2
res1 <- rma(yi, vi, mods = ~ grade, data = dat, method = "REML") # residual tau^2 given grade

# The same two models with maximum likelihood, which also allows a likelihood ratio test
res0.ml <- rma(yi, vi, data = dat, method = "ML")
res1.ml <- rma(yi, vi, mods = ~ grade, data = dat, method = "ML")
lrt <- anova(res1.ml, res0.ml)   # full model first, reduced model second

# Omnibus (Wald) test of the moderator in the REML model
wald <- anova(res1, btt = 2)

# Part 2: eight made-up studies and a two-group moderator, where the increase is large
yi <- c(-0.37, 0.76, 0.30, -0.46, 0.07, 0.02, -0.09, 0.77)
vi <- c(0.18, 0.09, 0.04, 0.17, 0.07, 0.19, 0.14, 0.05)
x  <- rep(c(0, 1), each = 4)
toy0    <- rma(yi, vi, method = "REML")
toy1    <- rma(yi, vi, mods = ~ x, method = "REML")
toy0.ml <- rma(yi, vi, method = "ML")
toy1.ml <- rma(yi, vi, mods = ~ x, method = "ML")

# Scatter plot with the fitted line for the moderator model
png("regplot_R.png", width = 7, height = 5.5, units = "in", res = 150)
regplot(res1, mod = "grade", xlab = "Grade level", ylab = "Standardized mean difference", xlim = c(0.5, 4.5), refline = 0)
dev.off()
```

### Python

```python
# Why the residual tau^2 can go up when a moderator is added
import numpy as np
import metadat
import metafor as mf

# Part 1: writing-intervention trials (48 studies), grade level (1 to 4) as a moderator
d = metadat.load("dat.bangertdrowns2004", as_frame=True)
yi, vi = d["yi"].to_numpy(float), d["vi"].to_numpy(float)
grade = d["grade"].to_numpy(float)
res0 = mf.rma(yi, vi, method="REML")                    # no moderator: total tau^2
res1 = mf.rma(yi, vi, mods=grade, method="REML")        # residual tau^2 given grade

# The same two models with maximum likelihood, which also allows a likelihood ratio test
res0_ml = mf.rma(yi, vi, method="ML")
res1_ml = mf.rma(yi, vi, mods=grade, method="ML")
lrt = mf.anova(res1_ml, res0_ml)                        # full model first, reduced model second

# Omnibus (Wald) test of the moderator in the REML model (coefficient 2; the intercept is coefficient 1)
wald = mf.anova(res1, btt=[2])

# Part 2: eight made-up studies and a two-group moderator, where the increase is large
yi2 = np.array([-0.37, 0.76, 0.30, -0.46, 0.07, 0.02, -0.09, 0.77])
vi2 = np.array([0.18, 0.09, 0.04, 0.17, 0.07, 0.19, 0.14, 0.05])
x = np.repeat([0.0, 1.0], 4)
toy0    = mf.rma(yi2, vi2, method="REML")
toy1    = mf.rma(yi2, vi2, mods=x, method="REML")
toy0_ml = mf.rma(yi2, vi2, method="ML")
toy1_ml = mf.rma(yi2, vi2, mods=x, method="ML")

# Scatter plot with the fitted line for the moderator model
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from metafor.plot_render import render
r = mf.regplot(res1, mod=2, xlab="Grade level", ylab="Standardized mean difference", xlim=(0.5, 4.5), refline=0, draw=False)
fig, ax = render(r["trace"], figsize=(7, 5.5)); fig.set_size_inches(7, 5.5)
fig.savefig("regplot_Python.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# Why the residual tau^2 can go up when a moderator is added
using Metafor, Metadat

# Part 1: writing-intervention trials (48 studies), grade level (1 to 4) as a moderator
d = Metadat.dat_bangertdrowns2004()
yi, vi, grade = Float64.(d.yi), Float64.(d.vi), Float64.(d.grade)
res0 = rma(yi, vi; method = "REML")                       # no moderator: total tau^2
res1 = rma(yi, vi; mods = grade, method = "REML")         # residual tau^2 given grade

# The same two models with maximum likelihood, which also allows a likelihood ratio test
res0_ml = rma(yi, vi; method = "ML")
res1_ml = rma(yi, vi; mods = grade, method = "ML")
lrt = anova(res1_ml, res0_ml)                             # full model first, reduced model second

# Omnibus (Wald) test of the moderator in the REML model (coefficient 2; the intercept is coefficient 1)
wald = anova(res1; btt = [2])

# Part 2: eight made-up studies and a two-group moderator, where the increase is large
yi2 = [-0.37, 0.76, 0.30, -0.46, 0.07, 0.02, -0.09, 0.77]
vi2 = [0.18, 0.09, 0.04, 0.17, 0.07, 0.19, 0.14, 0.05]
x   = repeat([0.0, 1.0], inner = 4)
toy0    = rma(yi2, vi2; method = "REML")
toy1    = rma(yi2, vi2; mods = x, method = "REML")
toy0_ml = rma(yi2, vi2; method = "ML")
toy1_ml = rma(yi2, vi2; mods = x, method = "ML")

# Scatter plot with the fitted line for the moderator model
using CairoMakie
using Metafor: render_trace
r = regplot(res1; mod = 2, xlab = "Grade level", ylab = "Standardized mean difference", xlim = (0.5, 4.5), refline = 0, draw = false)
render_trace(hasproperty(r, :trace) ? r.trace : r.calls; file = "regplot_Julia.png", size = (700, 550))
```

The moderator is called by position in the two Wald tests: coefficient 1 is the intercept and coefficient 2 is grade (or the group indicator). The scripts that produced the saved results
(`tau2.R`, `tau2.py`, `tau2.jl`) run these snippets and write the numbers to the results files.

## Results

R 5.3-4 first, then the three languages side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| tau^2 by REML, trials without and with grade | 0.0499 and 0.0538 |
| tau^2 by ML, trials without and with grade | 0.0470 and 0.0476 |
| Omnibus test of grade, QM (p value) | 0.1536 (0.6951) |
| tau^2 by REML, eight studies without and with group | 0.1079 and 0.1427 |
| tau^2 by ML, eight studies without and with group | 0.0796 and 0.0775 |

### Writing-intervention trials (k = 48): without and with grade level

| Writing-intervention trials (k = 48): without and with grade level | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, REML, no moderator | 0.0499411 | 0.0499411 | 0.0499411 | 6.9e-18 | ok |
| tau^2, REML, grade | 0.0537789 | 0.0537789 | 0.0537789 | 3.5e-17 | ok |
| I^2 (percent), REML, no moderator | 58.374 | 58.374 | 58.374 | 2.1e-14 | ok |
| I^2 (percent), REML, grade | 59.4096 | 59.4096 | 59.4096 | 3.6e-14 | ok |
| QE, no moderator (47 df) | 107.106 | 107.106 | 107.106 | 1.8e-13 | ok |
| QE, grade (46 df) | 107.087 | 107.087 | 107.087 | 1.4e-14 | ok |
| Slope of grade, REML | 0.0147776 | 0.0147776 | 0.0147776 | 5.4e-17 | ok |
| Standard error of the slope | 0.0377057 | 0.0377057 | 0.0377057 | 2.8e-17 | ok |
| Omnibus test QM of grade (1 df) | 0.153602 | 0.153602 | 0.153602 | 1.6e-15 | ok |
| p value of QM | 0.695116 | 0.695116 | 0.695116 | 1.7e-15 | ok |
| Wald test with anova(btt = 2), QM | 0.153602 | 0.153602 | 0.153602 | 1.6e-15 | ok |
| R^2 reported for the model with grade | 0 | 0 | 0 | 0 | ok |

### The same models fitted by maximum likelihood

| The same models fitted by maximum likelihood | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, ML, no moderator | 0.0470467 | 0.0470467 | 0.0470467 | 8.3e-17 | ok |
| tau^2, ML, grade | 0.0476242 | 0.0476242 | 0.0476242 | 6.2e-17 | ok |
| Log-likelihood, no moderator | -18.2622 | -18.2622 | -18.2622 | 2.8e-14 | ok |
| Log-likelihood, grade | -18.1925 | -18.1925 | -18.1925 | 3.9e-14 | ok |
| Likelihood ratio test statistic (1 df) | 0.1394 | 0.1394 | 0.1394 | 4.3e-14 | ok |
| p value of the likelihood ratio test | 0.708878 | 0.708878 | 0.708878 | 4.2e-14 | ok |

### Eight made-up studies, two groups of four

| Eight made-up studies, two groups of four | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, REML, no moderator | 0.107949 | 0.107949 | 0.107949 | 4.3e-16 | ok |
| tau^2, REML, group | 0.142721 | 0.142721 | 0.142721 | 3.6e-16 | ok |
| tau^2, ML, no moderator | 0.0796267 | 0.0796267 | 0.0796267 | 1.4e-17 | ok |
| tau^2, ML, group | 0.0775494 | 0.0775494 | 0.0775494 | 1.4e-17 | ok |
| I^2 (percent), REML, no moderator | 54.7183 | 54.7183 | 54.7183 | 5.0e-14 | ok |
| I^2 (percent), REML, group | 59.7855 | 59.7855 | 59.7855 | 5.7e-14 | ok |
| Group difference (slope), REML | 0.104912 | 0.104912 | 0.104912 | 2.2e-16 | ok |
| Standard error of the slope | 0.350853 | 0.350853 | 0.350853 | 2.8e-16 | ok |
| QM of the group difference | 0.0894129 | 0.0894129 | 0.0894129 | 4.2e-16 | ok |
| p value of QM | 0.764925 | 0.764925 | 0.764925 | 4.4e-16 | ok |
| R^2 reported | 0 | 0 | 0 | 0 | ok |

### Plot of the meta-regression

Grade level against the standardized mean difference, with the fitted line and its confidence band, in the three packages. Circle area follows the study weight. The line is almost flat.

| R | Python | Julia |
|---|---|---|
| ![Meta-regression plot drawn in R](regplot_R.png) | ![Meta-regression plot drawn in Python](regplot_Python.png) | ![Meta-regression plot drawn in Julia](regplot_Julia.png) |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 29 quantities. The largest absolute difference from R in any of them is 1.8e-13;
no quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder.

## How to read it

- **What the two numbers mean.** tau^2 without a moderator is the total variance of the true effects around one common mean. With a moderator it is the variance of the true effects around the
  regression line. If the moderator explains something real, the second is smaller. If it explains nothing, both are estimates of the same quantity, each with its own sampling error, so the second can be larger.
- **The trials.** With grade as the moderator, tau^2 by REML moves from 0.0499 to 0.0538, an increase. The slope of grade is 0.0148 per grade
  (standard error 0.0377), the omnibus test gives p = 0.6951, and the likelihood ratio test gives p = 0.7089. The moderator explains nothing detectable, and the small rise in tau^2 is noise around an unchanged value.
  The ML fits show the same small rise (0.0470 to 0.0476).
- **The made-up example.** Eight studies in two groups: REML tau^2 rises from 0.1079 to 0.1427, while ML tau^2 slightly falls (0.0796 to 0.0775). The group difference is 0.1049
  with p = 0.7649. With only eight studies, one extra coefficient is enough to change the REML estimate noticeably, in either direction. The two estimation methods can move in opposite directions.
- **R^2 is truncated at zero.** metafor reports the proportional reduction in tau^2 and sets a negative value to 0, so the printed R^2 of 0 hides the fact that tau^2 actually rose. Look at the two tau^2 values, not only at R^2.
- **I^2 can rise too**, for the same reason: it is computed from tau^2 and the typical sampling variance of the model being fitted.
- **What to do.** Do not drop a moderator you planned in advance because tau^2 rose; report the moderator test, its size and uncertainty, and the two tau^2 values. Use the likelihood ratio test (both models by ML) or the omnibus Wald test
  to judge whether the moderator matters, and be careful with R^2 when k is small.

## Not yet available

Nothing needed for this page is missing from the Python or Julia copies. The comparison of the two ML fits uses `anova(full, reduced)` in all three, with the full model first.

## Credit

Inspired by the "Increasing Value of tau2 When Adding Moderators" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:increasing_tau2_when_adding_moderators; see the original for the R version. The text, code, made-up data and figures on this page were written for this project.
