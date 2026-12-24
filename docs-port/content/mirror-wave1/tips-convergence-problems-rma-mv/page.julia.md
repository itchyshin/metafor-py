# Convergence problems with rma.mv()

## Description

`rma.mv` estimates variance components and correlations by maximising a (restricted) likelihood with a numerical optimiser. With many parameters and few data the likelihood surface can be flat or have ridges,
and the optimiser may stop without having converged, stop at a worse point than another optimiser, or fail at the starting values. This page shows how such a problem looks and four things to try: another optimiser,
more iterations, different starting values and a simpler covariance structure. It also shows how R and Julia behave on the same problem.

The data are constructed here (46 effect sizes, 12 studies nested in 5 clusters, up to 4 outcomes per study, seed 20261130; the generating script is `make_data.R` and the file is `sim-convergence.csv`). No real data are used. Two models are fitted.
The first has three nested random effects (cluster, study within cluster, effect size within study) and converges easily. The second is an unstructured covariance matrix (`struct = "UN"`) for the 4 outcomes within studies,
that is 4 variances and 6 correlations estimated from 12 studies; this is the kind of model that gives convergence trouble.
Versions: R metafor 5.3-4, Julia Metafor.

## Steps

1. Fit the three-level model and check the estimates and the log-likelihood.
2. Fit the unstructured model with the default optimiser (`nlminb`).
3. Refit it with other optimisers, with more iterations for Nelder-Mead, and with good and impossible starting values; record whether each fit succeeded and what it gives.
4. Compare the unstructured model with two simpler structures (`HCS`, `CS`) by AIC and BIC.
5. Compare R and Julia.

### Julia

```julia
# Convergence problems in rma_mv(): compare optimizers and starting values (46 constructed effect sizes)
using Metafor, DataFrames

dat = DataFrame(read_metadat("sim-convergence"; file = "sim-convergence.csv"))   # columns: cluster, study, outcome, esid, yi, vi (simulated, seed 20261130)
dat.outcome = "o" .* string.(Int.(dat.outcome))     # outcome as a factor: o1, o2, o3, o4

# A three-level model (clusters, studies in clusters, effect sizes in studies): the easy case
fit3 = rma_mv(dat.yi, dat.vi; random = "~ 1 | cluster/study/esid", data = dat)
println(fit3.sigma2, " ", logLik(fit3))

# Does the choice of optimiser matter for the easy model? Refit it with each optimiser and keep the log-likelihood and variance components
opt3 = [
    "nlminb"     => Dict(:optimizer => "nlminb"),
    "NelderMead" => Dict(:optimizer => "optim", :optmethod => "Nelder-Mead"),
    "BFGS"       => Dict(:optimizer => "optim", :optmethod => "BFGS"),
    "LBFGSB"     => Dict(:optimizer => "optim", :optmethod => "L-BFGS-B"),
    "nlm"        => Dict(:optimizer => "nlm")]
function try_fit3(control)
    try
        m = rma_mv(dat.yi, dat.vi; random = "~ 1 | cluster/study/esid", data = dat, control = control)
        (ok = true, ll = Float64(logLik(m)), sigma2 = Float64.(m.sigma2), msg = "")
    catch e
        (ok = false, ll = NaN, sigma2 = fill(NaN, 3), msg = sprint(showerror, e))
    end
end
fits3 = [k => try_fit3(v) for (k, v) in opt3]
println([k => f.ll for (k, f) in fits3])

# A harder model: unstructured covariance matrix of 4 outcomes within studies (4 variances + 6 correlations)
fit_un = rma_mv(dat.yi, dat.vi; random = "~ outcome | study", struct_ = "UN", data = dat)
println(fit_un.tau2, " ", fit_un.rho, " ", logLik(fit_un))

# Refit under different settings; a failed fit gives the error message instead of stopping the script
function try_fit(control)
    try
        m = rma_mv(dat.yi, dat.vi; random = "~ outcome | study", struct_ = "UN", data = dat, control = control)
        (ok = true, ll = Float64(logLik(m)), tau2 = Float64.(m.tau2), rho = Float64.(m.rho), msg = "")
    catch e
        (ok = false, ll = NaN, tau2 = fill(NaN, 4), rho = fill(NaN, 6), msg = sprint(showerror, e))
    end
end
settings = [
    "nlminb"     => Dict(:optimizer => "nlminb"),
    "NelderMead" => Dict(:optimizer => "optim", :optmethod => "Nelder-Mead"),
    "BFGS"       => Dict(:optimizer => "optim", :optmethod => "BFGS"),
    "LBFGSB"     => Dict(:optimizer => "optim", :optmethod => "L-BFGS-B"),
    "nlm"        => Dict(:optimizer => "nlm"),
    "NM_maxit"   => Dict(:optimizer => "optim", :optmethod => "Nelder-Mead", :maxit => 10000),                 # more iterations for Nelder-Mead
    "bad_start"  => Dict(:optimizer => "nlminb", :tau2_init => fill(0.5, 4), :rho_init => fill(-0.5, 6)),    # impossible starting correlations
    "good_start" => Dict(:optimizer => "nlminb", :tau2_init => fill(0.1, 4), :rho_init => fill(0.5, 6))]
fits = [k => try_fit(v) for (k, v) in settings]
tab = DataFrame(setting = first.(fits), converged = [f.ok for (_, f) in fits], logLik = round.([f.ll for (_, f) in fits]; digits = 4),
                tau2_1 = round.([f.tau2[1] for (_, f) in fits]; digits = 4), message = [f.msg for (_, f) in fits])
println(tab)

# How many iterations do BFGS and Nelder-Mead need on this problem? Refit with increasing iteration limits
iter_grid = vcat([("BFGS", k) for k in (20, 30, 50, 100, 120, 200)], [("Nelder-Mead", k) for k in (500, 2000, 10000)])
iter_fits = [try_fit(Dict(:optimizer => "optim", :optmethod => m, :maxit => k)) for (m, k) in iter_grid]
println(DataFrame(method = first.(iter_grid), maxit = last.(iter_grid), converged = [f.ok for f in iter_fits],
                  logLik = round.([f.ll for f in iter_fits]; digits = 6)))

# If the full structure will not behave, compare it with simpler ones (same optimizer)
fit_hcs = rma_mv(dat.yi, dat.vi; random = "~ outcome | study", struct_ = "HCS", data = dat)
fit_cs = rma_mv(dat.yi, dat.vi; random = "~ outcome | study", struct_ = "CS", data = dat)
println(fitstats(fit_un, fit_hcs, fit_cs))
```

### R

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

The snippets run on their own once the packages are installed and `sim-convergence.csv` is in the working directory. The scripts that produced the saved results (`convergence-problems-rma-mv.R`, `convergence-problems-rma-mv.jl`) run these snippets and write
the numbers to a results file; `build_page.py` turns the results files into this page. The helper `dfround` (round the numeric columns of a data frame) is used in R to print the settings table; in Julia the columns are rounded directly.

## Results

### The easy model

The three-level model was refitted with five optimisers in each language (table below, from the scripts of this page). All fits converged, and the log-likelihoods of the five optimisers differ by at most 1.2e-06 within a language (R 5.2e-08, Julia 1.2e-06). In R metafor 5.3-4 the variance components are 0.0179 (clusters), 0.0412 (studies) and 0.0259 (effect sizes),
and the REML log-likelihood is -10.4788.

| Quantity | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| sigma2, cluster | 0.0179101 | 0.0179101 | 5.1e-12 | ok |
| sigma2, study within cluster | 0.0412157 | 0.0412157 | 9.3e-12 | ok |
| sigma2, effect size within study | 0.0258935 | 0.0258935 | 6.0e-12 | ok |
| overall mean | 0.193486 | 0.193486 | 3.8e-12 | ok |
| SE of the overall mean | 0.0927688 | 0.0927688 | 2.1e-12 | ok |
| REML log-likelihood | -10.4788 | -10.4788 | 3.4e-14 | ok |

REML log-likelihood of the three-level model under each optimiser:

| Optimiser | Julia | R |
|---|---|---|
| nlminb | -10.47878868 | -10.47878868 |
| optim, Nelder-Mead | -10.47878873 | -10.47878873 |
| optim, BFGS | -10.47878984 | -10.47878868 |
| optim, L-BFGS-B | -10.47878868 | -10.47878868 |
| nlm | -10.47878868 | -10.47878868 |

### The unstructured model with the default optimiser

The default optimiser `nlminb` converges. The log-likelihood is -7.2230. The correlations between outcomes are large and uncertain: the six estimates range from 0.36 to 0.96, which is typical when there are only 12 studies. 

| Quantity | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| tau2, outcome o1 | 0.11699 | 0.11699 | 3.9e-09 | ok |
| tau2, outcome o2 | 0.0383957 | 0.0383957 | 3.5e-09 | ok |
| tau2, outcome o3 | 0.0966969 | 0.0966969 | 4.0e-09 | ok |
| tau2, outcome o4 | 0.11231 | 0.11231 | 3.5e-09 | ok |
| correlation o1-o2 | 0.661925 | 0.661925 | 3.5e-08 | ok |
| correlation o1-o3 | 0.356772 | 0.356772 | 4.0e-08 | ok |
| correlation o1-o4 | 0.957758 | 0.957758 | 3.4e-09 | ok |
| correlation o2-o3 | 0.936398 | 0.936398 | 1.3e-09 | ok |
| correlation o2-o4 | 0.849522 | 0.849522 | 3.1e-08 | ok |
| correlation o3-o4 | 0.610351 | 0.610351 | 4.3e-08 | ok |
| overall mean | 0.22322 | 0.22322 | 2.8e-09 | ok |
| SE of the overall mean | 0.075318 | 0.075318 | 1.9e-09 | ok |
| REML log-likelihood | -7.22296 | -7.22296 | 2.8e-12 | ok |

### Other optimisers and starting values

Each row refits the unstructured model with one change. A fit that fails is reported with the error text of the package.

| Setting | Julia | R |
|---|---|---|
| nlminb (default) | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, Nelder-Mead | failed: Optimizer (optim) did not achieve convergence. | failed: Optimizer (optim) did not achieve convergence (convergence = 1). |
| optim, BFGS | failed: Optimizer (optim) did not achieve convergence. | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| optim, L-BFGS-B | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| nlm | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |
| Nelder-Mead, maxit = 10000 | fitted, log-likelihood -7.223432, tau2 for o1 0.11869 | fitted, log-likelihood -7.223432, tau2 for o1 0.11869 |
| nlminb, starting values tau2 = 0.5, rho = -0.5 | failed: Cannot take Choleski decomposition of initial 'G' matrix. | failed: Cannot take Choleski decomposition of initial 'G' matrix. |
| nlminb, starting values tau2 = 0.1, rho = 0.5 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 | fitted, log-likelihood -7.222957, tau2 for o1 0.11699 |

In R, 2 of the 8 settings failed (Nelder-Mead; impossible starting values). Nelder-Mead fails with the message that `optim` did not converge; giving it more iterations (`maxit = 10000`) makes it converge, but to a log-likelihood that is
0.000474 lower than the maximum found by the other optimisers, so the Nelder-Mead result is slightly short of the optimum. The impossible starting correlations (all equal to -0.5, which no 4 x 4 correlation matrix can have) stop the fit before the optimisation starts. Sensible starting values give the same
result as the default.

Julia failed in 3 of the 8 settings (Nelder-Mead; BFGS; impossible starting values). The fits that converged in both R and Julia agree:

| Quantity | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| nlminb (default): log-likelihood | -7.22296 | -7.22296 | 2.8e-12 | ok |
| nlminb (default): tau2 for o1 | 0.11699 | 0.11699 | 3.9e-09 | ok |
| nlminb (default): correlation o1-o2 | 0.661925 | 0.661925 | 3.5e-08 | ok |
| optim, L-BFGS-B: log-likelihood | -7.22296 | -7.22296 | 2.9e-09 | ok |
| optim, L-BFGS-B: tau2 for o1 | 0.11699 | 0.116992 | 1.7e-06 | DIFFERENCE over 1.0e-06 |
| optim, L-BFGS-B: correlation o1-o2 | 0.661922 | 0.661917 | 4.9e-06 | DIFFERENCE over 1.0e-06 |
| nlm: log-likelihood | -7.22296 | -7.22296 | 1.8e-12 | ok |
| nlm: tau2 for o1 | 0.11699 | 0.11699 | 2.4e-08 | ok |
| nlm: correlation o1-o2 | 0.661922 | 0.661922 | 4.3e-07 | ok |
| Nelder-Mead, maxit = 10000: log-likelihood | -7.22343 | -7.22343 | 7.9e-14 | ok |
| Nelder-Mead, maxit = 10000: tau2 for o1 | 0.118688 | 0.118688 | 1.4e-13 | ok |
| Nelder-Mead, maxit = 10000: correlation o1-o2 | 0.66626 | 0.66626 | 3.6e-13 | ok |
| nlminb, starting values tau2 = 0.1, rho = 0.5: log-likelihood | -7.22296 | -7.22296 | 5.8e-11 | ok |
| nlminb, starting values tau2 = 0.1, rho = 0.5: tau2 for o1 | 0.11699 | 0.11699 | 5.6e-07 | ok |
| nlminb, starting values tau2 = 0.1, rho = 0.5: correlation o1-o2 | 0.661923 | 0.661921 | 2.6e-06 | DIFFERENCE over 1.0e-06 |

The setting where Julia differs from R in whether the fit succeeded: optim, BFGS (R fitted, Julia failed).

#### Which optimiser is R's own routine?

Whether a failure seen in R is also seen elsewhere depends on how each package implements the optimiser, and this differs between the two packages.

- **Julia.** `nlminb`, Nelder-Mead, BFGS and CG are translations of R's own routines; `nlm` and L-BFGS-B are stand-ins, and Julia warns about that each time they are requested.

The table shows how the iteration limit changes the result (a fit that reaches the limit is reported as failed).

| optim method | maxit | Julia | R |
|---|---|---|---|
| BFGS | 20 | failed | failed |
| BFGS | 30 | failed | -7.222957 |
| BFGS | 50 | failed | -7.222957 |
| BFGS | 100 | failed | -7.222957 |
| BFGS | 120 | -7.222959 | -7.222957 |
| BFGS | 200 | -7.222959 | -7.222957 |
| Nelder-Mead | 500 | failed | failed |
| Nelder-Mead | 2000 | failed | failed |
| Nelder-Mead | 10000 | -7.223432 | -7.223432 |

Nelder-Mead behaves the same in R and Julia: both fail at 500 and 2000 iterations and, at 10000, stop at the same point (log-likelihood -7.223432 in R, -7.223432 in Julia), slightly short of the maximum -7.222957. BFGS does not. R converges with at most 30 iterations (it fails at 20), Julia needs more than 100 and at most 120, and stops at a log-likelihood of -7.2229588, which is 1.6e-06 below R's -7.2229573. With the default limit of 100 iterations R's BFGS therefore converges and Julia's fails. Because Julia's BFGS is a translation of the same routine as R's, the stand-in explanation does not apply here, and we do not know the cause. It may come from tiny differences in the objective function that the numerical gradient amplifies on this flat likelihood, but we did not test that, so treat it as an open difference between the two packages and not as a property of the data.

### A simpler covariance structure

When the full structure cannot be estimated reliably, a restricted structure may be enough. Here the unstructured model has the best log-likelihood (-7.2230) but uses 10 variance parameters; the heteroscedastic compound-symmetry model (`HCS`, one variance per outcome and
one common correlation) and the compound-symmetry model (`CS`, one variance and one correlation) have lower log-likelihoods (-10.0046 and -10.6944) but fewer parameters, and `CS` has the lowest AIC (27.39) and BIC (32.81).

| Quantity | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| UN: log-likelihood | -7.22296 | -7.22296 | 2.8e-12 | ok |
| UN: AIC | 36.4459 | 36.4459 | 5.7e-12 | ok |
| UN: BIC | 56.3192 | 56.3192 | 5.7e-12 | ok |
| HCS: log-likelihood | -10.0046 | -10.0046 | 4.6e-14 | ok |
| HCS: AIC | 32.0093 | 32.0093 | 9.2e-14 | ok |
| HCS: BIC | 42.8493 | 42.8493 | 7.8e-14 | ok |
| CS: log-likelihood | -10.6944 | -10.6944 | 1.8e-15 | ok |
| CS: AIC | 27.3889 | 27.3889 | 9.6e-14 | ok |
| CS: BIC | 32.8089 | 32.8089 | 5.0e-14 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Julia value for 43 quantities. The largest absolute difference from R in any of them is 4.9e-06; 3 quantities differ by more than 1e-6 (flagged in the check column). Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Julia.json`. The three differences above 1e-6 are small (at most 4.9e-06): two come from the `L-BFGS-B` fit, which is a stand-in optimiser in Julia (see below), and one is a correlation from the fit with changed starting values.

The tolerance check covers the fits that exist in both languages; the optimiser table above shows where a fit fails in one language and not in the other, which cannot be expressed as a numerical difference.

## How to read it

- **First look at the message.** `rma.mv` stops with an error (for example "did not achieve convergence", or a Choleski error for impossible starting values) or gives a warning. Do not use estimates from a fit that stopped with an error.
- **Compare optimisers.** If several optimisers reach the same log-likelihood and the same estimates, the solution is trustworthy. If they stop at different values, prefer the fit with the highest log-likelihood. Here `nlminb`, BFGS, L-BFGS-B and nlm agree in R, and the one that stopped early
  (Nelder-Mead with more iterations) has a lower log-likelihood.
- **Starting values.** `tau2.init`, `rho.init` and `sigma2.init`  set the starting values. They must describe a valid covariance matrix: correlations of -0.5 for all pairs among four outcomes do not, and the fit fails at once.
- **Simplify when the data cannot support the model.** With 12 studies the six correlations of the unstructured model are weakly determined. A structure with fewer parameters (`HCS`, `CS`, `AR`, or fixing a correlation) often fits almost as well; information criteria help to choose.
- **Rescale or check the data.** Very large or very small effect sizes or sampling variances make the likelihood badly scaled; rescaling the effect size (for example to a standardised scale) can help. Duplicate or near-duplicate rows and levels observed only once also create flat likelihoods.
- **Profile the likelihood.** A flat profile of a variance component or correlation shows that the parameter is not identified by the data (R metafor has `profile()` for this); we did not use it on this page.

### Not yet available

- **`nlm` and L-BFGS-B in Julia.** These two are stand-ins. Nelder-Mead and BFGS (and CG) are translations of R's routines, although BFGS did not behave like R's on this page (see above).
- **Control options for stand-in optimisers.** Options such as `maxit` are honoured by R and Julia for the optimisers they implement.
- **Optimisers that need R add-on packages.** `hjk`, `nmk` (dfoptim) and the others that R loads from add-on packages were not tried here.

## Credit

Inspired by the metafor project page "Convergence Problems with the rma.mv() Function" (https://www.metafor-project.org/doku.php/tips:convergence_problems_rma_mv); see the original for the R version.
The text, code and the constructed data on this page were written for this project.
