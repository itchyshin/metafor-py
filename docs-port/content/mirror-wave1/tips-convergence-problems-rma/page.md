# Convergence problems with the rma() function

## Description

The `rma()` function estimates the between-study variance (tau^2) with an iterative search: Fisher scoring for the REML, ML and
empirical Bayes estimators, and a root finder for Paule-Mandel. An iterative search can stop without having settled, and then
`rma()` reports that the algorithm did not converge. This page shows, on a small invented data set, which controls change the search
(`tau2.init`, `stepadj`, `maxiter`, `threshold`, `tau2.max`), how the other estimators compare, how to fit the same model through the
optimiser-based `rma.mv()`, and how to look at the likelihood directly with `logLik()` and `profile()` so that you can see where the
maximum is. The same steps are run in R metafor 5.3-4, metafor for Python and metafor for Julia.

The data are 12 effect sizes with known sampling variances that were typed in for this page. They converge without trouble, so the page
cannot show a failure; it shows the tools, and what a change of starting value or step length does to a model that does converge.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the default REML random-effects model and note tau^2.
2. Refit with another starting value, a shorter step, and more iterations with a tighter threshold.
3. Estimate tau^2 with the other estimators (ML, EB, PM, DL, HE), and Paule-Mandel with a wider search interval.
4. Fit the same model with `rma.mv()` using the default optimiser and Nelder-Mead.
5. Evaluate the restricted log-likelihood at fixed values of tau^2 and draw the profile.
6. Compare the numbers across languages.

### R

```r
# Convergence of the tau^2 estimate in rma(): options, other estimators, other optimiser, likelihood values (12 invented effects)
library(metafor)

# Our own small data set: 12 effect sizes with known sampling variances (invented for this page)
yi <- c(0.41, 0.12, 0.75, -0.20, 0.33, 0.58, 0.05, 0.90, 0.27, 0.49, -0.08, 0.66)
vi <- c(0.05, 0.08, 0.04, 0.12, 0.06, 0.03, 0.10, 0.09, 0.07, 0.04, 0.11, 0.05)

# Default REML fit (Fisher scoring for tau^2)
fit <- rma(yi, vi, method = "REML")
fit

# Options that steer the iterative search
fit_init <- rma(yi, vi, method = "REML", control = list(tau2.init = 0.5))            # another starting value
fit_step <- rma(yi, vi, method = "REML", control = list(stepadj = 0.5))              # halve each update
fit_tight <- rma(yi, vi, method = "REML", control = list(maxiter = 200, threshold = 1e-8))  # more iterations, tighter stop

# Other estimators of tau^2
tau2_est <- sapply(c("ML", "EB", "PM", "DL", "HE"), function(m) rma(yi, vi, method = m)$tau2)
fit_pm <- rma(yi, vi, method = "PM", control = list(tau2.max = 50))   # wider search interval for Paule-Mandel

# Same model through the general optimiser-based function (random intercept for each effect size)
dat <- data.frame(yi = yi, vi = vi, id = seq_along(yi))
fit_mv <- rma.mv(yi, vi, random = ~ 1 | id, data = dat, method = "REML")
fit_nm <- rma.mv(yi, vi, random = ~ 1 | id, data = dat, method = "REML",
                 control = list(optimizer = "optim", optmethod = "Nelder-Mead"))

# Log-likelihood at fixed values of tau^2, and a profile over a grid
grid <- c(0, 0.01, 0.02, 0.05, 0.1)
ll_grid <- sapply(grid, function(t) logLik(rma(yi, vi, method = "REML", tau2 = t)))
prof <- profile(fit, xlim = c(0, 0.1), steps = 11, plot = FALSE)
```

### Python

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

### Julia

```julia
# Convergence of the tau^2 estimate in rma(): options, other estimators, other optimiser, likelihood values (12 invented effects)
using Metafor

# Our own small data set: 12 effect sizes with known sampling variances (invented for this page)
yi = [0.41, 0.12, 0.75, -0.20, 0.33, 0.58, 0.05, 0.90, 0.27, 0.49, -0.08, 0.66]
vi = [0.05, 0.08, 0.04, 0.12, 0.06, 0.03, 0.10, 0.09, 0.07, 0.04, 0.11, 0.05]

# Default REML fit (Fisher scoring for tau^2)
fit = rma(yi, vi; method = "REML")
println(fit.tau2, " ", fit.beta, " ", fit.se)

# Options that steer the iterative search
fit_init = rma(yi, vi; method = "REML", control = Dict(:tau2_init => 0.5))            # another starting value
fit_step = rma(yi, vi; method = "REML", control = Dict(:stepadj => 0.5))              # halve each update
fit_tight = rma(yi, vi; method = "REML", control = Dict(:maxiter => 200, :threshold => 1e-8))  # more iterations, tighter stop

# Other estimators of tau^2
tau2_est = Dict(m => rma(yi, vi; method = m).tau2 for m in ["ML", "EB", "PM", "DL", "HE"])
fit_pm = rma(yi, vi; method = "PM", control = Dict(:tau2_max => 50))   # wider search interval for Paule-Mandel

# Same model through the general optimiser-based function (random intercept for each effect size)
dat = (yi = yi, vi = vi, id = collect(1:12))
fit_mv = rma_mv(dat.yi, dat.vi; random = ["~ 1 | id"], data = dat, method = "REML")
fit_nm = rma_mv(dat.yi, dat.vi; random = ["~ 1 | id"], data = dat, method = "REML",
                control = Dict(:optimizer => "optim", :optmethod => "Nelder-Mead"))

# Log-likelihood at fixed values of tau^2, and a profile over a grid
grid = [0, 0.01, 0.02, 0.05, 0.1]
ll_grid = [Float64(logLik(rma(yi, vi; method = "REML", tau2 = t))) for t in grid]
prof = profile(fit; xlim = (0, 0.1), steps = 11)
```

These snippets run on their own once the package is installed. The scripts that produced the saved results (`tips-convergence-problems-rma.R`, `tips-convergence-problems-rma.py`,
`tips-convergence-problems-rma.jl`) run these snippets and additionally write the numbers to a results file; `fig_tips-convergence-problems-rma.R`, `.py` and `.jl` draw the profile figures.

## Results

The default REML fit gives tau^2 = 0.0159 (standard error 0.0314) and an overall mean of 0.4256
(standard error 0.0799); these are the R 5.3-4 values.

### Default REML fit and its search options

| Default REML fit and its search options | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, default (Fisher scoring) | 0.0158536 | 0.0158536 | 0.0158536 | 6.2e-17 | ok |
| Overall mean | 0.425646 | 0.425646 | 0.425646 | 3.9e-16 | ok |
| Standard error of the mean | 0.0799014 | 0.0799014 | 0.0799014 | 1.4e-17 | ok |
| Standard error of tau^2 | 0.0314206 | 0.0314206 | 0.0314206 | 2.8e-17 | ok |
| Restricted log-likelihood | -2.79635 | -2.79635 | -2.79635 | 2.2e-15 | ok |
| tau^2 with tau2.init = 0.5 | 0.0158533 | 0.0158533 | 0.0158533 | 1.4e-17 | ok |
| tau^2 with stepadj = 0.5 | 0.0158659 | 0.0158659 | 0.0158659 | 3.8e-17 | ok |
| tau^2 with maxiter = 200, threshold = 1e-8 | 0.0158511 | 0.0158511 | 0.0158511 | 2.4e-17 | ok |

The refits stop at slightly different values: tau^2 ranges over 1.5e-05 across the four fits (default and the three refits). That is the threshold at work, not a failure:
the search stops once an update is smaller than `threshold` (default 1e-5), so a different starting value or step length stops at a nearby point.

### Other estimators of tau^2

| Other estimators of tau^2 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| ML | 0.00605681 | 0.00605681 | 0.00605681 | 3.4e-17 | ok |
| EB | 0.0322109 | 0.0322109 | 0.0322109 | 4.9e-17 | ok |
| PM | 0.0321874 | 0.0321874 | 0.0321874 | 1.4e-17 | ok |
| PM with tau2.max = 50 | 0.0321978 | 0.0321978 | 0.0321978 | 2.8e-17 | ok |
| DL | 0.0256334 | 0.0256334 | 0.0256334 | 1.0e-17 | ok |
| HE | 0.0455697 | 0.0455697 | 0.0455697 | 4.9e-17 | ok |

### Optimiser-based route (rma.mv, REML)

| Optimiser-based route (rma.mv, REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma2, default optimiser | 0.0158511 | 0.0158511 | 0.0158511 | 8.1e-12 | ok |
| sigma2, Nelder-Mead | 0.0158575 | 0.0158511 | 0.0158575 | 6.4e-06 | DIFFERENCE over 1e-6 |

### Log-likelihood at fixed tau^2 and profile

| Log-likelihood at fixed tau^2 and profile | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Restricted log-likelihood at tau^2 = 0 | -2.91297 | -2.91297 | -2.91297 | 8.9e-16 | ok |
| Restricted log-likelihood at tau^2 = 0.01 | -2.80933 | -2.80933 | -2.80933 | 4.4e-16 | ok |
| Restricted log-likelihood at tau^2 = 0.02 | -2.80185 | -2.80185 | -2.80185 | 2.7e-15 | ok |
| Restricted log-likelihood at tau^2 = 0.05 | -3.04404 | -3.04404 | -3.04404 | 3.6e-15 | ok |
| Restricted log-likelihood at tau^2 = 0.1 | -3.72089 | -3.72089 | -3.72089 | 4.4e-15 | ok |
| Profile point 1 of 11 (tau^2 = 0.000): log-likelihood | -2.91297 | -2.91297 | -2.91297 | 8.9e-16 | ok |
| Profile point 4 of 11 (tau^2 = 0.030): log-likelihood | -2.85133 | -2.85133 | -2.85133 | 8.9e-16 | ok |
| Profile point 7 of 11 (tau^2 = 0.060): log-likelihood | -3.1665 | -3.1665 | -3.1665 | 4.0e-15 | ok |
| Profile point 11 of 11 (tau^2 = 0.100): log-likelihood | -3.72089 | -3.72089 | -3.72089 | 4.4e-15 | ok |

### Profile of the restricted log-likelihood

Each figure is drawn by the plot function of its own language, from the profile of tau^2 on a grid of 40 values between 0 and 0.1. The vertical
dotted line marks the REML estimate and the horizontal one the maximum of the restricted log-likelihood.

| R | Python | Julia |
|---|---|---|
| ![Profile of tau^2, R](fig-profile-R.png) | ![Profile of tau^2, Python](fig-profile-Python.png) | ![Profile of tau^2, Julia](fig-profile-Julia.png) |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 25 quantities. The largest absolute difference from R in any of them is 6.4e-06; 1 quantities differ by more than 1e-6: sigma2, Nelder-Mead (6.4e-06). The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The one disagreement above 1e-6 is the Nelder-Mead fit of `rma.mv()`. R stops at 0.0158575, which is 6.4e-06 from its own default `rma.mv()` fit (0.0158511); the
likelihood is very flat there, and a derivative-free simplex search stops early. Julia reproduces the R Nelder-Mead value to 1.0e-17. Python reaches 0.0158511, 6.4e-06 from R, the same
value as its default fit, so its simplex search stops at a different point from R's. Both are valid stopping points of a flat likelihood; the difference is in where the search ends, not in the model. The
Fisher-scoring `rma()` value (0.0158536) lies 2.5e-06 from the default `rma.mv()` value, which is again the stopping threshold.

## How to read it

- **Different stopping points are expected.** An iterative search stops when it is close enough, so changing the start or the step length moves the estimate in the last
  digits. If the estimates differ in the first or second digit, look at the likelihood instead of trusting either one.
- **A shorter step is the first thing to try.** `stepadj` below 1 shrinks each Fisher-scoring update and often removes oscillation. `maxiter` and `threshold` only matter when the search is still moving.
- **Look at the likelihood.** `logLik()` at fixed `tau2` and `profile()` show whether the likelihood has one clear maximum, a flat top, or a maximum at zero. With 12 effects here
  the profile is shallow: the log-likelihood changes by about 0.11 between tau^2 = 0 and tau^2 = 0.02.
- **Other estimators.** DL and HE are closed form and cannot fail to converge; EB and PM give values near each other here (0.0322 and 0.0322).
  Paule-Mandel needs an upper limit for its root search, which `tau2.max` sets; with 50 the result is 0.0322.
- **Changing the engine.** `rma.mv()` maximises the likelihood with a general optimiser instead of Fisher scoring, so it is a useful second opinion when `rma()` struggles.

## Not yet available

- `verbose = TRUE` prints the iteration history in R; it is not shown here because the printed text is not a number that can be compared.
- Python and Julia accept the same `control` names used on this page. The Python simplex search for Nelder-Mead stops at a different point from R's (see above); no other option on this page is missing.

## Credit

Inspired by the page "Convergence Problems with the rma() Function" on the metafor project site; see the original for the R version:
https://www.metafor-project.org/doku.php/tips:convergence_problems_rma. The code, data and figures on this page were written for this project.
