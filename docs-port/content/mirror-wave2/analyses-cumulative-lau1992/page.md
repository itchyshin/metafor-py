# Cumulative meta-analysis over time

## Description

A cumulative meta-analysis asks how the pooled answer would have looked at each point in time. You line the studies up (usually by
publication year), pool the first one, then the first two, then the first three, and so on, and watch whether the estimate settles and when the
confidence interval first leaves the line of no effect. This page does that for 33 randomised trials of intravenous streptokinase given after a
myocardial infarction, and compares it with leave-one-out, which answers a different question (how much does any single trial matter?).
The trials were reported between 1959 and 1988; Lau and colleagues (1992) used them to argue that cumulating the evidence would have revealed the benefit
years before the large trials of the late 1980s.

The data are the `dat.lau1992` data set of the metadat package (the Python and Julia data packages hold the same table). Each row is one trial:
`ai` and `n1i` are the deaths and the number of patients given streptokinase, `ci` and `n2i` the deaths and patients in the control group, and
`year` the publication year. The first rows show the structure:

| trial | year | ai | n1i | ci | n2i |
|---|---|---|---|---|---|
| Fletcher | 1959 | 1 | 12 | 4 | 11 |
| Dewar | 1963 | 4 | 21 | 7 | 21 |
| European 1 | 1969 | 20 | 83 | 15 | 84 |

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Turn each 2 x 2 table into a log risk ratio and its sampling variance with `escalc` (`measure = "RR"`). Trial names are kept as labels.
2. Fit a random-effects model (REML) to all 33 trials. `cumul` takes this fitted model and re-fits it on growing subsets.
3. Call `cumul` with `order` set to the publication year. Several trials share a year, so a second call adds them together (`collapse`) and
   back-transforms the result to a risk ratio (`transf = exp`).
4. Call `cumul` again with the trials ordered by sampling variance (the most precise trials first). This is not a time order, but it shows how much the
   answer depends on which trials come first.
5. Run `leave1out` for the contrast: 33 fits, each with one trial removed.
6. Draw the cumulative forest plot, then a plain line plot of the pooled risk ratio against year, built with each language's own plotting tools.

### R

```r
# Cumulative meta-analysis of 33 trials of intravenous streptokinase after myocardial infarction
library(metafor)
library(metadat)

# Log risk ratios of death (treatment versus control)
dat <- escalc(measure = "RR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat.lau1992, slab = trial)

# Random-effects model (REML) on all 33 trials
res <- rma(yi, vi, data = dat)

# Add the trials one at a time in order of publication year
cu <- cumul(res, order = year)

# Same, but trials from the same year enter together, and the answer shown as a risk ratio
cu_year <- cumul(res, order = year, collapse = TRUE, transf = exp)

# Largest trials first (smallest sampling variance first)
cu_prec <- cumul(res, order = vi)

# Leave-one-out for comparison
l1 <- leave1out(res)
```

### Python

```python
# Cumulative meta-analysis of 33 trials of intravenous streptokinase after myocardial infarction
import numpy as np
import pandas as pd
import metadat
import metafor as mf

d = pd.DataFrame(metadat.load("dat.lau1992"))

# Log risk ratios of death (treatment versus control)
dat = mf.escalc("RR", ai=d["ai"], n1i=d["n1i"], ci=d["ci"], n2i=d["n2i"], data=d)

# Random-effects model (REML) on all 33 trials
res = mf.rma(dat["yi"], dat["vi"], slab=d["trial"])

# Add the trials one at a time in order of publication year
cu = mf.cumul(res, order=d["year"].to_numpy())

# Same, but trials from the same year enter together, and the answer shown as a risk ratio
cu_year = mf.cumul(res, order=d["year"].to_numpy(), collapse=True, transf=np.exp)

# Largest trials first (smallest sampling variance first)
cu_prec = mf.cumul(res, order=np.asarray(dat["vi"]))

# Leave-one-out for comparison
l1 = mf.leave1out(res)
```

### Julia

```julia
# Cumulative meta-analysis of 33 trials of intravenous streptokinase after myocardial infarction
using Metafor, Metadat

d = Metadat.dat_lau1992()

# Log risk ratios of death (treatment versus control)
dat = escalc("RR"; ai = d.ai, n1i = d.n1i, ci = d.ci, n2i = d.n2i, data = d)

# Random-effects model (REML) on all 33 trials
res = rma(dat.yi, dat.vi; slab = d.trial)

# Add the trials one at a time in order of publication year
cu = cumul(res; order = d.year)

# Same, but trials from the same year enter together, and the answer shown as a risk ratio
cu_year = cumul(res; order = d.year, collapse = true, transf = exp)

# Largest trials first (smallest sampling variance first)
cu_prec = cumul(res; order = dat.vi)

# Leave-one-out for comparison
l1 = leave1out(res)
```

The scripts that produced the saved results (`cumulative-lau1992.R`, `cumulative-lau1992.py`, `cumulative-lau1992.jl`) run these snippets and additionally
write the numbers to `results_*.json`.

Idioms differ a little. In Python the data stay a pandas data frame and the ordering variable is passed as a NumPy array (`d["year"].to_numpy()`). In Julia
the data are a `DataFrame`, columns are used as `d.year`, and a back-transformation is given as the function `exp` itself. In R `order = year` is looked up
in the model data by name.

## Results

The summary shows R 5.3-4 values. The tables after it set R, Python and Julia side by side. For the four multi-step tables each row is one reported
column; the value printed is the one at the last step, and the difference column is the largest over every step.

| Quantity | R metafor 5.3-4 |
|---|---|
| All 33 trials: pooled risk ratio (log estimate, standard error) | 0.795 (-0.2299, 0.0324) |
| All 33 trials: tau2, I2 | 0.0008, 2.0 percent |
| First step at which the upper confidence limit of the log risk ratio is below 0 and stays there | after trial 19 (European 3) |
| Largest leave-one-out risk ratio (trial omitted) | 0.801 (Austrian) |
| Smallest leave-one-out risk ratio (trial omitted) | 0.784 (N Ger Collab) |

### Random-effects model on all 33 trials (REML)

| Random-effects model on all 33 trials (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate (log risk ratio) | -0.229916 | -0.229916 | -0.229916 | 2.8e-16 | ok |
| Standard error | 0.0324351 | 0.0324351 | 0.0324351 | 6.9e-17 | ok |
| tau2 | 0.000790133 | 0.000790133 | 0.000790133 | 8.3e-18 | ok |
| I2 (percent) | 2.04567 | 2.04567 | 2.04567 | 2.0e-14 | ok |
| H2 | 1.02088 | 1.02088 | 1.02088 | 3.8e-15 | ok |
| QE | 38.4942 | 38.4942 | 38.4942 | 5.7e-14 | ok |
| p value of QE | 0.19914 | 0.19914 | 0.19914 | 1.7e-15 | ok |

### cumul(): trials added in year order

| cumul(): trials added in year order | R (last step) | Python (last step) | Julia (last step) | Largest difference over all steps | Check |
|---|---|---|---|---|---|
| Number of trials included (k) | 33 | 33 | 33 | 0 | ok |
| Estimate (log risk ratio) | -0.229916 | -0.229916 | -0.229916 | 6.7e-16 | ok |
| Standard error | 0.0324351 | 0.0324351 | 0.0324351 | 4.2e-15 | ok |
| z value | -7.0885 | -7.0885 | -7.0885 | 9.8e-15 | ok |
| p value | 1.35572e-12 | 1.35572e-12 | 1.35572e-12 | 4.7e-16 | ok |
| CI lower | -0.293488 | -0.293488 | -0.293488 | 9.3e-15 | ok |
| CI upper | -0.166345 | -0.166345 | -0.166345 | 5.3e-15 | ok |
| Q | 38.4942 | 38.4942 | 38.4942 | 5.7e-14 | ok |
| p value of Q | 0.19914 | 0.19914 | 0.19914 | 1.7e-15 | ok |
| tau2 | 0.000790133 | 0.000790133 | 0.000790133 | 3.9e-16 | ok |
| I2 (percent) | 2.04567 | 2.04567 | 2.04567 | 7.5e-14 | ok |
| H2 | 1.02088 | 1.02088 | 1.02088 | 5.6e-15 | ok |
| Order of trials (labels) | 33 labels | same as R: True | same as R: True | not numeric | ok |

### cumul(): same year together (collapse), shown as risk ratio (transf = exp)

| cumul(): same year together (collapse), shown as risk ratio (transf = exp) | R (last step) | Python (last step) | Julia (last step) | Largest difference over all steps | Check |
|---|---|---|---|---|---|
| Number of trials included (k) | 33 | 33 | 33 | 0 | ok |
| Estimate (log risk ratio) | 0.7946 | 0.7946 | 0.7946 | 5.6e-16 | ok |
| z value | -7.0885 | -7.0885 | -7.0885 | 9.8e-15 | ok |
| p value | 1.35572e-12 | 1.35572e-12 | 1.35572e-12 | 4.7e-16 | ok |
| CI lower | 0.745658 | 0.745658 | 0.745658 | 1.5e-15 | ok |
| CI upper | 0.846754 | 0.846754 | 0.846754 | 1.0e-14 | ok |
| Q | 38.4942 | 38.4942 | 38.4942 | 5.7e-14 | ok |
| p value of Q | 0.19914 | 0.19914 | 0.19914 | 1.7e-15 | ok |
| tau2 | 0.000790133 | 0.000790133 | 0.000790133 | 3.9e-16 | ok |
| I2 (percent) | 2.04567 | 2.04567 | 2.04567 | 7.3e-14 | ok |
| H2 | 1.02088 | 1.02088 | 1.02088 | 4.9e-15 | ok |
| Order of trials (labels) | 13 labels | same as R: True | same as R: True | not numeric | ok |

### cumul(): largest trials first (order by sampling variance)

| cumul(): largest trials first (order by sampling variance) | R (last step) | Python (last step) | Julia (last step) | Largest difference over all steps | Check |
|---|---|---|---|---|---|
| Number of trials included (k) | 33 | 33 | 33 | 0 | ok |
| Estimate (log risk ratio) | -0.229916 | -0.229916 | -0.229916 | 6.4e-16 | ok |
| Standard error | 0.0324351 | 0.0324351 | 0.0324351 | 6.9e-17 | ok |
| z value | -7.0885 | -7.0885 | -7.0885 | 1.4e-14 | ok |
| p value | 1.35572e-12 | 1.35572e-12 | 1.35572e-12 | 2.2e-19 | ok |
| CI lower | -0.293488 | -0.293488 | -0.293488 | 9.4e-16 | ok |
| CI upper | -0.166345 | -0.166345 | -0.166345 | 7.8e-16 | ok |
| Q | 38.4942 | 38.4942 | 38.4942 | 7.1e-14 | ok |
| p value of Q | 0.19914 | 0.19914 | 0.19914 | 3.2e-15 | ok |
| tau2 | 0.000790133 | 0.000790133 | 0.000790133 | 1.2e-17 | ok |
| I2 (percent) | 2.04567 | 2.04567 | 2.04567 | 7.1e-14 | ok |
| H2 | 1.02088 | 1.02088 | 1.02088 | 4.7e-15 | ok |
| Order of trials (labels) | 33 labels | same as R: True | same as R: True | not numeric | ok |

### leave1out(): drop each trial in turn

| leave1out(): drop each trial in turn | R (last step) | Python (last step) | Julia (last step) | Largest difference over all steps | Check |
|---|---|---|---|---|---|
| Estimate (log risk ratio) | -0.227954 | -0.227954 | -0.227954 | 5.6e-16 | ok |
| Standard error | 0.0324896 | 0.0324896 | 0.0324896 | 9.0e-17 | ok |
| z value | -7.0162 | -7.0162 | -7.0162 | 2.0e-14 | ok |
| p value | 2.27981e-12 | 2.27981e-12 | 2.27981e-12 | 3.8e-19 | ok |
| CI lower | -0.291632 | -0.291632 | -0.291632 | 6.7e-16 | ok |
| CI upper | -0.164275 | -0.164275 | -0.164275 | 7.5e-16 | ok |
| Q | 36.2992 | 36.2992 | 36.2992 | 9.2e-14 | ok |
| p value of Q | 0.235231 | 0.235231 | 0.235231 | 2.3e-15 | ok |
| tau2 | 0.000797365 | 0.000797365 | 0.000797365 | 2.9e-17 | ok |
| I2 (percent) | 2.12418 | 2.12418 | 2.12418 | 7.1e-14 | ok |
| H2 | 1.0217 | 1.0217 | 1.0217 | 4.9e-15 | ok |
| Order of trials (labels) | 33 labels | same as R: True | same as R: True | not numeric | ok |

### The cumulative path by year (R values)

| Year | Trials so far | Cumulative risk ratio | 95% CI | tau2 | I2 (percent) |
|---|---|---|---|---|---|
| 1959 | 1 | 0.229 | 0.030 to 1.750 | 0.0000 | 0.0 |
| 1963 | 2 | 0.469 | 0.182 to 1.208 | 0.0000 | 0.0 |
| 1969 | 3 | 0.774 | 0.317 to 1.887 | 0.3121 | 50.6 |
| 1971 | 6 | 0.892 | 0.654 to 1.216 | 0.0471 | 33.4 |
| 1973 | 8 | 0.801 | 0.615 to 1.043 | 0.0496 | 37.5 |
| 1974 | 9 | 0.836 | 0.637 to 1.097 | 0.0614 | 40.2 |
| 1975 | 11 | 0.850 | 0.671 to 1.078 | 0.0430 | 29.9 |
| 1976 | 13 | 0.863 | 0.706 to 1.055 | 0.0273 | 21.9 |
| 1977 | 18 | 0.843 | 0.710 to 1.001 | 0.0359 | 30.6 |
| 1979 | 19 | 0.826 | 0.701 to 0.973 | 0.0342 | 29.7 |
| 1986 | 26 | 0.819 | 0.733 to 0.915 | 0.0093 | 14.0 |
| 1987 | 29 | 0.808 | 0.723 to 0.904 | 0.0108 | 14.6 |
| 1988 | 33 | 0.795 | 0.746 to 0.847 | 0.0008 | 2.0 |

### Figures

The first figure is the cumulative forest plot drawn by each language's own `forest` for a `cumul` result: the first row is the first trial alone,
and every later row is the pooled estimate after adding that trial. The second is a plain line plot of the estimate after each publication year
with its 95% band, written for this page with base graphics (R), matplotlib (Python) and CairoMakie (Julia).

**R**

![Cumulative forest plot of the streptokinase trials, R](fig1_cumulative-lau1992_R.png)

**Python**

![Cumulative forest plot of the streptokinase trials, Python](fig1_cumulative-lau1992_Python.png)

**Julia**

![Cumulative forest plot of the streptokinase trials, Julia](fig1_cumulative-lau1992_Julia.png)

**R**

![Cumulative risk ratio by publication year, R](fig2_cumulative-lau1992_R.png)

**Python**

![Cumulative risk ratio by publication year, Python](fig2_cumulative-lau1992_Python.png)

**Julia**

![Cumulative risk ratio by publication year, Julia](fig2_cumulative-lau1992_Julia.png)

## Compared with R

The tables above set the R value beside the Python and Julia value for 53 columns or quantities. The largest absolute difference from R in any of them, over all
steps, is 9.2e-14; no quantity differs by more than 1e-6, and the order in which the trials are added is identical in the three languages
(this includes the trials that tie on year, which enter in the order of the data). The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **The pooled answer.** All 33 trials together give a risk ratio of 0.79 with I2 of 2 percent, so there is very little heterogeneity left for the random-effects model to absorb.
- **When the evidence became clear.** With the trials added in year order, the upper limit of the cumulative interval falls below 0 on the log scale (a risk ratio below 1)
  for the first time after trial 14 (Austrian) and stays below it from trial 19 (European 3) on. From 1971 on the point estimate stays between 0.79 and 0.89 (the year table above), while the interval keeps narrowing; the
  1979 row (19 trials) is the first year whose interval lies wholly below 1 and stays there, seven years before the 1986 to 1988 trials. This is the argument of cumulative meta-analysis.
- **Caution.** A cumulative analysis is a description of the past, not a stopping rule. Each step re-tests the same accumulating data, and no multiplicity correction is made here.
  The confidence intervals are the ordinary pooled ones.
- **Order matters, and ordering by precision shows it.** Adding the biggest trials first starts at a risk ratio of 0.77 (trial ISIS-2) and ends, by construction, at the same
  0.795 as the year order. Only the path differs.
- **Leave-one-out is not cumulative.** Dropping a single trial moves the pooled risk ratio only between 0.784 and 0.801, so no single trial drives the result.
  Leave-one-out looks for influential studies; cumulative analysis looks at how evidence builds up.
- **Not yet available.** Nothing needed for this page was missing: `cumul` with `order`, `collapse` and `transf`, `leave1out`, and the cumulative forest plot all ran in R, Python and Julia
  and agree. One Julia detail: `cumul` stores the entry `slab.null` as true, so `forest(cu)` on its own labels the rows "Study 1" to "Study 33" even though `cu.slab` holds the trial names. The Julia figure
  therefore runs `cu["slab.null"] = false` (plain indexing on the result, no internal functions) before `forest(cu; ...)`, which then draws the trial names as R does. Tested: setting `cu["slab_null"]` with an underscore is accepted but has no effect on the labels, and `merge(cu, ...)` raises a `MethodError` (`cu.slab_null` reads the flag without raising). The drop of labels is therefore a property of the stored flag, not of the names themselves.

This page follows the idea of the Lau et al. (1992) cumulative meta-analysis of the streptokinase trials. The code, text and figures on this page were written for this project.
