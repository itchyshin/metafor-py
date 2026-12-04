# Convergence problems with the rma() function

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Convergence problems with the rma() function</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:convergence_problems_rma).

Checked against R <code>metafor</code> 5.3-4: 25 values, 1 of them above the tolerance of the check (largest difference 6.4e-06). The recorded reason is on the [details page](../r-check/notes/convergence-problems-rma.md).

## Description

The `rma()` function estimates the between-study variance (tau^2) with an iterative search: Fisher scoring for the REML, ML and empirical Bayes estimators, and a root finder for Paule-Mandel. An iterative search can stop without having settled, and then `rma()` reports that the algorithm did not converge. This page shows, on a small invented data set, which controls change the search (`tau2.init`, `stepadj`, `maxiter`, `threshold`, `tau2.max`), how the other estimators compare, how to fit the same model through the optimiser-based `rma.mv()`, and how to look at the likelihood directly with `logLik()` and `profile()` so that you can see where the maximum is.

The data are 12 effect sizes with known sampling variances that were typed in for this page. They converge without trouble, so the page
cannot show a failure; it shows the tools, and what a change of starting value or step length does to a model that does converge.

## Code

1. Fit the default REML random-effects model and note tau^2.
2. Refit with another starting value, a shorter step, and more iterations with a tighter threshold.
3. Estimate tau^2 with the other estimators (ML, EB, PM, DL, HE), and Paule-Mandel with a wider search interval.
4. Fit the same model with `rma.mv()` using the default optimiser and Nelder-Mead.
5. Evaluate the restricted log-likelihood at fixed values of tau^2 and draw the profile.

```python
# Convergence of the tau^2 estimate in rma(): options, other estimators, other optimiser, likelihood values (12 invented effects)
import metafor as mf

# Our own small data set: 12 effect sizes with known sampling variances (invented for this page)
yi = [0.41, 0.12, 0.75, -0.20, 0.33, 0.58, 0.05, 0.90, 0.27, 0.49, -0.08, 0.66]
vi = [0.05, 0.08, 0.04, 0.12, 0.06, 0.03, 0.10, 0.09, 0.07, 0.04, 0.11, 0.05]

# Default REML fit (Fisher scoring for tau^2)
fit = mf.rma(yi, vi, method="REML")
print(fit.tau2, fit.beta, fit.se)

# Options that steer the iterative search
fit_init = mf.rma(yi, vi, method="REML", control={"tau2_init": 0.5})            # another starting value
fit_step = mf.rma(yi, vi, method="REML", control={"stepadj": 0.5})              # halve each update
fit_tight = mf.rma(yi, vi, method="REML", control={"maxiter": 200, "threshold": 1e-8})  # more iterations, tighter stop

# Other estimators of tau^2
tau2_est = {m: mf.rma(yi, vi, method=m).tau2 for m in ["ML", "EB", "PM", "DL", "HE"]}
fit_pm = mf.rma(yi, vi, method="PM", control={"tau2_max": 50})   # wider search interval for Paule-Mandel

# Same model through the general optimiser-based function (random intercept for each effect size)
dat = {"yi": yi, "vi": vi, "id": list(range(1, 13))}
fit_mv = mf.rma_mv("yi", "vi", random="~ 1 | id", data=dat, method="REML")
fit_nm = mf.rma_mv("yi", "vi", random="~ 1 | id", data=dat, method="REML",
                   control={"optimizer": "optim", "optmethod": "Nelder-Mead"})

# Log-likelihood at fixed values of tau^2, and a profile over a grid
grid = [0, 0.01, 0.02, 0.05, 0.1]
ll_grid = [float(mf.logLik(mf.rma(yi, vi, method="REML", tau2=t))) for t in grid]
prof = mf.profile(fit, xlim=(0, 0.1), steps=11, progbar=False)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
0.01585357209710625 [0.42564615] [0.07990144]
```

## Results

### Default REML fit and its search options

The refits stop at slightly different values: tau^2 ranges over 1.5e-05 across the four fits (default and the three refits). That is the threshold at work, not a failure:
the search stops once an update is smaller than `threshold` (default 1e-5), so a different starting value or step length stops at a nearby point.

### Other estimators of tau^2

| Other estimators of tau^2 | Python |
|---|---|
| ML | 0.00605681 |
| EB | 0.0322109 |
| PM | 0.0321874 |
| PM with tau2.max = 50 | 0.0321978 |
| DL | 0.0256334 |
| HE | 0.0455697 |

### Log-likelihood at fixed tau^2 and profile

| Log-likelihood at fixed tau^2 and profile | Python |
|---|---|
| Restricted log-likelihood at tau^2 = 0 | -2.91297 |
| Restricted log-likelihood at tau^2 = 0.01 | -2.80933 |
| Restricted log-likelihood at tau^2 = 0.02 | -2.80185 |
| Restricted log-likelihood at tau^2 = 0.05 | -3.04404 |
| Restricted log-likelihood at tau^2 = 0.1 | -3.72089 |
| Profile point 1 of 11 (tau^2 = 0.000): log-likelihood | -2.91297 |
| Profile point 4 of 11 (tau^2 = 0.030): log-likelihood | -2.85133 |
| Profile point 7 of 11 (tau^2 = 0.060): log-likelihood | -3.1665 |
| Profile point 11 of 11 (tau^2 = 0.100): log-likelihood | -3.72089 |

### Profile of the restricted log-likelihood

The figure is drawn by the plot function, from the profile of tau^2 on a grid of 40 values between 0 and 0.1. The vertical
dotted line marks the REML estimate and the horizontal one the maximum of the restricted log-likelihood.

![Profile of tau^2, Python](convergence-problems-rma_files/fig-profile-Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:convergence_problems_rma).

## How to read this

The four fits of tau squared by REML (default and three refits) differ by only 1.5e-05, because the search stops as soon as an update is smaller than the threshold. A difference in the fifth decimal place is therefore not a failure, and the printed tau squared is 0.0159. If estimates differ in the first or second digit, look at the likelihood instead. With 12 effects the profile of the restricted log-likelihood is shallow: it changes by about 0.11 between tau squared 0 and 0.02.


## Not yet available

- `verbose = TRUE` prints the iteration history in R; it is not shown here because the printed text is not a number that can be compared.
- Python accepts the same `control` names used on this page. The Python simplex search for Nelder-Mead stops at a different point from R's (see above); no other option on this page is missing.

## Credit

Inspired by the page "Convergence Problems with the rma() Function" on the <code>metafor</code> project site; see the original for the R version:
[https://www.metafor-project.org/doku.php/tips:convergence_problems_rma](https://www.metafor-project.org/doku.php/tips:convergence_problems_rma). The code, data and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
