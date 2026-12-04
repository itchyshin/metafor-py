# Numbers checked against R: Convergence problems with rma.mv()

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Convergence problems with rma.mv()</p>
```

This page is for readers who want to see how closely the numbers of [Convergence problems with rma.mv()](../../notes/convergence-problems-rma-mv.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Convergence problems with rma.mv()](../../notes/convergence-problems-rma-mv.md)

```{raw} html
<p class="count-line" data-n="43" data-big="4.3e-03" data-bad="11"><strong>Values listed on this page: 43</strong> (Python beside R, in the tables below). Largest difference 4.3e-03; 11 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Convergence problems in rma.mv(): compare optimizers and starting values (46 constructed effect sizes)
library(metafor)

dat <- read.csv("sim-convergence.csv")   # columns: cluster, study, outcome, esid, yi, vi (simulated, seed 20261130)
dat$outcome <- paste0("o", dat$outcome)   # outcome as a factor: o1, o2, o3, o4

# A three-level model (clusters, studies in clusters, effect sizes in studies): the easy case
fit3 <- rma.mv(yi, vi, random = ~ 1 | cluster/study/esid, data = dat)
fit3$sigma2; logLik(fit3)

# Does the choice of optimiser matter for the easy model? Refit it with each optimiser and keep the log-likelihood and variance components
opt3 <- list(
  nlminb     = list(optimizer = "nlminb"),
  NelderMead = list(optimizer = "optim", optmethod = "Nelder-Mead"),
  BFGS       = list(optimizer = "optim", optmethod = "BFGS"),
  LBFGSB     = list(optimizer = "optim", optmethod = "L-BFGS-B"),
  nlm        = list(optimizer = "nlm"))
fits3 <- lapply(opt3, function(ctl) tryCatch({
  m <- rma.mv(yi, vi, random = ~ 1 | cluster/study/esid, data = dat, control = ctl)
  list(ok = TRUE, ll = as.numeric(logLik(m)), sigma2 = m$sigma2, msg = "")
}, error = function(e) list(ok = FALSE, ll = NA_real_, sigma2 = rep(NA_real_, 3), msg = conditionMessage(e))))
sapply(fits3, `[[`, "ll")

# A harder model: unstructured covariance matrix of 4 outcomes within studies (4 variances + 6 correlations)
fit_un <- rma.mv(yi, vi, random = ~ outcome | study, struct = "UN", data = dat)
fit_un$tau2; fit_un$rho; logLik(fit_un)

# Refit under different settings; a failed fit gives the error message instead of stopping the script
try_fit <- function(control) {
  tryCatch({
    m <- rma.mv(yi, vi, random = ~ outcome | study, struct = "UN", data = dat, control = control)
    list(ok = TRUE, ll = as.numeric(logLik(m)), tau2 = m$tau2, rho = m$rho, msg = "")
  }, error = function(e) list(ok = FALSE, ll = NA_real_, tau2 = rep(NA_real_, 4), rho = rep(NA_real_, 6), msg = conditionMessage(e)))
}
settings <- list(
  nlminb      = list(optimizer = "nlminb"),
  NelderMead  = list(optimizer = "optim", optmethod = "Nelder-Mead"),
  BFGS        = list(optimizer = "optim", optmethod = "BFGS"),
  LBFGSB      = list(optimizer = "optim", optmethod = "L-BFGS-B"),
  nlm         = list(optimizer = "nlm"),
  NM_maxit    = list(optimizer = "optim", optmethod = "Nelder-Mead", maxit = 10000),    # more iterations for Nelder-Mead
  bad_start   = list(optimizer = "nlminb", tau2.init = rep(0.5, 4), rho.init = rep(-0.5, 6)),  # impossible starting correlations
  good_start  = list(optimizer = "nlminb", tau2.init = rep(0.1, 4), rho.init = rep(0.5, 6)))
fits <- lapply(settings, try_fit)
tab <- data.frame(setting = names(fits), converged = sapply(fits, `[[`, "ok"), logLik = sapply(fits, `[[`, "ll"),
                  tau2_1 = sapply(fits, function(f) f$tau2[1]), message = sapply(fits, `[[`, "msg"))
dfround(tab, 4)

# How many iterations do BFGS and Nelder-Mead need on this problem? Refit with increasing iteration limits
iter_grid <- rbind(data.frame(method = "BFGS", maxit = c(20, 30, 50, 100, 120, 200)),
                   data.frame(method = "Nelder-Mead", maxit = c(500, 2000, 10000)))
iter_fits <- Map(function(m, k) try_fit(list(optimizer = "optim", optmethod = m, maxit = k)), iter_grid$method, iter_grid$maxit)
iter_grid$converged <- sapply(iter_fits, `[[`, "ok")
iter_grid$logLik <- sapply(iter_fits, `[[`, "ll")
dfround(iter_grid, 6)

# If the full structure will not behave, compare it with simpler ones (same optimizer)
fit_hcs <- rma.mv(yi, vi, random = ~ outcome | study, struct = "HCS", data = dat)
fit_cs  <- rma.mv(yi, vi, random = ~ outcome | study, struct = "CS", data = dat)
fitstats(fit_un, fit_hcs, fit_cs)
```

## Python beside R

### The easy model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma2, cluster | 0.0179101 | 0.0179101 | 2.8e-12 | ok |
| sigma2, study within cluster | 0.0412157 | 0.0412157 | 2.6e-12 | ok |
| sigma2, effect size within study | 0.0258935 | 0.0258935 | 5.8e-12 | ok |
| overall mean | 0.193486 | 0.193486 | 9.2e-13 | ok |
| SE of the overall mean | 0.0927688 | 0.0927688 | 3.5e-12 | ok |
| REML log-likelihood | -10.4788 | -10.4788 | 3.4e-14 | ok |

| Optimiser | Python | R |
|---|---|---|
| nlminb | -10.47878868 | -10.47878868 |
| optim, Nelder-Mead | -10.47878868 | -10.47878873 |
| optim, BFGS | -10.47878868 | -10.47878868 |
| optim, L-BFGS-B | -10.47878868 | -10.47878868 |
| nlm | -10.47878868 | -10.47878868 |

### The unstructured model with the default optimiser

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2, outcome o1 | 0.11699 | 0.11699 | 3.1e-07 | ok |
| tau2, outcome o2 | 0.038396 | 0.0383957 | 3.4e-07 | ok |
| tau2, outcome o3 | 0.0966972 | 0.0966969 | 3.2e-07 | ok |
| tau2, outcome o4 | 0.112311 | 0.11231 | 2.5e-07 | ok |
| correlation o1-o2 | 0.661922 | 0.661925 | 3.6e-06 | DIFFERENCE over 1.0e-06 |
| correlation o1-o3 | 0.356769 | 0.356772 | 2.9e-06 | DIFFERENCE over 1.0e-06 |
| correlation o1-o4 | 0.957758 | 0.957758 | 3.9e-07 | ok |
| correlation o2-o3 | 0.936399 | 0.936398 | 5.9e-07 | ok |
| correlation o2-o4 | 0.849519 | 0.849522 | 3.3e-06 | DIFFERENCE over 1.0e-06 |
| correlation o3-o4 | 0.610348 | 0.610351 | 3.6e-06 | DIFFERENCE over 1.0e-06 |
| overall mean | 0.22322 | 0.22322 | 4.5e-07 | ok |
| SE of the overall mean | 0.0753182 | 0.075318 | 1.2e-07 | ok |
| REML log-likelihood | -7.22296 | -7.22296 | 2.8e-10 | ok |

### Other optimisers and starting values

| Setting | Python | R |
|---|---|---|
| nlminb (default) | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, Nelder-Mead | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | failed: Optimizer (optim) did not achieve convergence (convergence = 1). |
| optim, BFGS | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, L-BFGS-B | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| nlm | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| Nelder-Mead, maxit = 10000 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.223432, tau2 for o1 0.11869 |
| nlminb, starting values tau2 = 0.5, rho = -0.5 | failed: Cannot take Choleski decomposition of initial 'G' matrix. | failed: Cannot take Choleski decomposition of initial 'G' matrix. |
| nlminb, starting values tau2 = 0.1, rho = 0.5 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| nlminb (default): log-likelihood | -7.22296 | -7.22296 | 2.8e-10 | ok |
| nlminb (default): tau2 for o1 | 0.11699 | 0.11699 | 3.1e-07 | ok |
| nlminb (default): correlation o1-o2 | 0.661922 | 0.661925 | 3.6e-06 | DIFFERENCE over 1.0e-06 |
| optim, L-BFGS-B: log-likelihood | -7.22296 | -7.22296 | 2.9e-09 | ok |
| optim, L-BFGS-B: tau2 for o1 | 0.11699 | 0.116992 | 1.7e-06 | DIFFERENCE over 1.0e-06 |
| optim, L-BFGS-B: correlation o1-o2 | 0.661922 | 0.661917 | 4.9e-06 | DIFFERENCE over 1.0e-06 |
| nlm: log-likelihood | -7.22296 | -7.22296 | 1.8e-12 | ok |
| nlm: tau2 for o1 | 0.11699 | 0.11699 | 2.4e-08 | ok |
| nlm: correlation o1-o2 | 0.661922 | 0.661922 | 4.3e-07 | ok |
| Nelder-Mead, maxit = 10000: log-likelihood | -7.22296 | -7.22343 | 4.7e-04 | DIFFERENCE over 1.0e-06 |
| Nelder-Mead, maxit = 10000: tau2 for o1 | 0.11699 | 0.118688 | 1.7e-03 | DIFFERENCE over 1.0e-06 |
| Nelder-Mead, maxit = 10000: correlation o1-o2 | 0.661922 | 0.66626 | 4.3e-03 | DIFFERENCE over 1.0e-06 |
| nlminb, starting values tau2 = 0.1, rho = 0.5: log-likelihood | -7.22296 | -7.22296 | 5.9e-12 | ok |
| nlminb, starting values tau2 = 0.1, rho = 0.5: tau2 for o1 | 0.11699 | 0.11699 | 3.2e-07 | ok |
| nlminb, starting values tau2 = 0.1, rho = 0.5: correlation o1-o2 | 0.661924 | 0.661921 | 2.9e-06 | DIFFERENCE over 1.0e-06 |

#### Which optimiser is R's own routine?

| optim method | maxit | Python | R |
|---|---|---|---|
| BFGS | 20 | -7.222957 | failed |
| BFGS | 30 | -7.222957 | -7.222957 |
| BFGS | 50 | -7.222957 | -7.222957 |
| BFGS | 100 | -7.222957 | -7.222957 |
| BFGS | 120 | -7.222957 | -7.222957 |
| BFGS | 200 | -7.222957 | -7.222957 |
| Nelder-Mead | 500 | -7.222957 | failed |
| Nelder-Mead | 2000 | -7.222957 | failed |
| Nelder-Mead | 10000 | -7.222957 | -7.223432 |

### A simpler covariance structure

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| UN: log-likelihood | -7.22296 | -7.22296 | 2.8e-10 | ok |
| UN: AIC | 36.4459 | 36.4459 | 5.5e-10 | ok |
| UN: BIC | 56.3192 | 56.3192 | 5.5e-10 | ok |
| HCS: log-likelihood | -10.0046 | -10.0046 | 3.6e-14 | ok |
| HCS: AIC | 32.0093 | 32.0093 | 7.1e-14 | ok |
| HCS: BIC | 42.8493 | 42.8493 | 5.0e-14 | ok |
| CS: log-likelihood | -10.6944 | -10.6944 | 2.5e-14 | ok |
| CS: AIC | 27.3889 | 27.3889 | 5.0e-14 | ok |
| CS: BIC | 32.8089 | 32.8089 | 7.1e-15 | ok |

## Summary of the check

*About the counts.* The tables on this page list 43 values. The text below may count saved quantities that are not all listed in a table (it names 11, 43), so its numbers can differ from the 43 listed here.

The tables above set the R 5.3-4 value beside the Python value for 43 quantities. The largest absolute difference from R in any of them is 4.3e-03 (for: Nelder-Mead, maxit = 10000: correlation o1-o2); 11 quantities differ by more than 1e-6 (flagged in the check column). Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`. The differences above 1e-6 are all in correlations or in the Nelder-Mead fit that stopped early: on this flat likelihood the correlation o1-o2 differs by up to 4e-6 between Python and R already for the default `nlminb` fit (the log-likelihood agrees to about 1e-9), and the Nelder-Mead fit with `maxit = 10000` stops at a different point in Python (which reaches the optimum) than in R (which stops slightly short of it).

The tolerance check covers the fits that exist in both languages; the optimiser table above shows where a fit fails in one language and not in the other, which cannot be expressed as a numerical difference.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
