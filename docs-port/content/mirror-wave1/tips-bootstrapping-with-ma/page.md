# Bootstrapping with meta-analytic models

## Description

The confidence intervals that `rma` reports rest on large-sample approximations. With few studies, or for a variance component such as tau2 whose
sampling distribution is skewed and bounded at zero, a bootstrap gives another view of the uncertainty. This page shows two ways to bootstrap a random-effects model
fitted by REML, using only the package's own `rma` inside a loop and no bootstrap library:

- **Case resampling (nonparametric).** Draw whole studies with replacement, refit the model, and keep the overall mean and tau2 from each resample. Data: the 48 studies of `dat.bangertdrowns2004` (standardized mean differences with sampling variances).
- **Parametric bootstrap.** Simulate new effect sizes from the fitted model, `mu + sqrt(tau2 + vi) * z` with `z` standard normal and the observed sampling variances `vi` kept, then refit. Data: the 9 trials of `dat.collins1985b`, analysed as log odds ratios for the pre outcome (`pre.xti`, `pre.xci` events out of `pre.nti`, `pre.nci`).

Both data sets come from the metadat companion packages. In R the usual tool for the loop is the `boot` package; it has no counterpart here, so the page writes the loop by hand. To make the three languages comparable,
the random numbers are drawn once in R (`make_data.R`, seed 20261130, 500 replicates) and saved to `boot_idx.csv` (the resampled study numbers) and `boot_z.csv` (the normal draws). R, Python and Julia then read the same files, so
each language bootstraps exactly the same resamples and the replicate-by-replicate results can be compared.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Define a helper that fits a REML random-effects model and returns the overall mean and tau2, or missing values if the fit fails to converge.
2. Case resampling: fit the model once, then for each of the 500 rows of `boot_idx.csv` refit the model on the resampled studies.
3. Summarise the replicates: percentile limits (2.5% and 97.5%), the bootstrap standard error of the mean, and the share of replicates that failed.
4. Compare with the model-based intervals: the Wald interval for the mean and the Q-profile interval for tau2 from `confint`.
5. Parametric bootstrap: fit the model, build each replicate from a row of `boot_z.csv` as `mu + sqrt(tau2 + vi) * z`, refit, and summarise in the same way.

### R

```r
# Bootstrapping a random-effects model: case resampling of studies and a parametric bootstrap
library(metafor)
B <- 500   # number of bootstrap replicates; the resamples come from files so that all languages use the same ones

fit1 <- function(y, v) {                      # REML fit; NA if the fit fails
  fit <- try(suppressWarnings(rma(y, v, method = "REML")), silent = TRUE)
  if (inherits(fit, "try-error")) c(NA, NA) else c(fit$beta[1], fit$tau2)
}

## A. Nonparametric bootstrap: resample whole studies with replacement (dat.bangertdrowns2004, 48 studies)
dat <- dat.bangertdrowns2004
res <- rma(yi, vi, data = dat, method = "REML")
idx <- as.matrix(read.csv("boot_idx.csv", header = FALSE))          # B x 48 resampled study numbers
boot_np <- t(sapply(1:B, function(b) fit1(dat$yi[idx[b, ]], dat$vi[idx[b, ]])))
colnames(boot_np) <- c("mu", "tau2")

apply(boot_np, 2, quantile, probs = c(0.025, 0.975), na.rm = TRUE)  # percentile intervals
c(boot_se = sd(boot_np[, "mu"], na.rm = TRUE), model_se = res$se)   # bootstrap vs model-based standard error
confint(res)$random["tau^2", ]                                      # Q-profile interval for tau2, for comparison

## B. Parametric bootstrap: simulate effects from the fitted model, keeping the observed sampling variances (dat.collins1985b)
dat2 <- escalc(measure = "OR", ai = pre.xti, bi = pre.nti - pre.xti, ci = pre.xci, di = pre.nci - pre.xci, data = dat.collins1985b)
res2 <- rma(yi, vi, data = dat2, method = "REML")
z <- as.matrix(read.csv("boot_z.csv", header = FALSE))              # B x 9 standard normal draws
boot_p <- t(sapply(1:B, function(b) fit1(res2$beta[1] + sqrt(res2$tau2 + dat2$vi) * z[b, ], dat2$vi)))
colnames(boot_p) <- c("mu", "tau2")

apply(boot_p, 2, quantile, probs = c(0.025, 0.975), na.rm = TRUE)
confint(res2)$random["tau^2", ]
```

### Python

```python
# Bootstrapping a random-effects model: case resampling of studies and a parametric bootstrap
import warnings
import numpy as np
import pandas as pd
import metadat
import metafor as mf

B = 500   # number of bootstrap replicates; the resamples come from files so that all languages use the same ones

def fit1(y, v):                               # REML fit; NaN if the fit fails
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = mf.rma(y, v, method="REML")
        return [float(fit.beta[0]), float(fit.tau2)]
    except Exception:
        return [np.nan, np.nan]

# A. Nonparametric bootstrap: resample whole studies with replacement (dat.bangertdrowns2004, 48 studies)
dat = pd.DataFrame(metadat.load("dat.bangertdrowns2004"))
yi, vi = dat["yi"].to_numpy(float), dat["vi"].to_numpy(float)
res = mf.rma(yi, vi, method="REML")
idx = np.loadtxt("boot_idx.csv", delimiter=",", dtype=int) - 1      # B x 48 resampled study numbers (0-based here)
boot_np = np.array([fit1(yi[idx[b]], vi[idx[b]]) for b in range(B)])

print(np.nanpercentile(boot_np, [2.5, 97.5], axis=0))               # percentile intervals
print(np.nanstd(boot_np[:, 0], ddof=1), res.se)                     # bootstrap vs model-based standard error
print(mf.confint(res).random[0])                                    # Q-profile interval for tau2, for comparison

# B. Parametric bootstrap: simulate effects from the fitted model, keeping the observed sampling variances (dat.collins1985b)
c = pd.DataFrame(metadat.load("dat.collins1985b"))
dat2 = mf.escalc("OR", ai=c["pre.xti"], bi=c["pre.nti"] - c["pre.xti"], ci=c["pre.xci"], di=c["pre.nci"] - c["pre.xci"], data=c)
yi2, vi2 = np.asarray(dat2["yi"], float), np.asarray(dat2["vi"], float)
res2 = mf.rma(yi2, vi2, method="REML")
z = np.loadtxt("boot_z.csv", delimiter=",")                         # B x 9 standard normal draws
boot_p = np.array([fit1(res2.beta[0] + np.sqrt(res2.tau2 + vi2) * z[b], vi2) for b in range(B)])

print(np.nanpercentile(boot_p, [2.5, 97.5], axis=0))
print(mf.confint(res2).random[0])
```

### Julia

```julia
# Bootstrapping a random-effects model: case resampling of studies and a parametric bootstrap
using Metafor, Metadat
using DelimitedFiles, Statistics

B = 500   # number of bootstrap replicates; the resamples come from files so that all languages use the same ones

function fit1(y, v)                           # REML fit; NaN if the fit fails
    try
        fit = rma(y, v; method = "REML")
        return [Float64(fit.beta[1]), Float64(fit.tau2)]
    catch
        return [NaN, NaN]
    end
end
okcol(M, j) = filter(!isnan, M[:, j])

# A. Nonparametric bootstrap: resample whole studies with replacement (dat.bangertdrowns2004, 48 studies)
dat = Metadat.dat_bangertdrowns2004()
yi, vi = Float64.(dat.yi), Float64.(dat.vi)
res = rma(yi, vi; method = "REML")
idx = Int.(readdlm("boot_idx.csv", ','))                            # B x 48 resampled study numbers
boot_np = reduce(hcat, [fit1(yi[idx[b, :]], vi[idx[b, :]]) for b in 1:B])'

println([quantile(okcol(boot_np, j), [0.025, 0.975]) for j in 1:2])  # percentile intervals
println(std(okcol(boot_np, 1)), " ", res.se)                         # bootstrap vs model-based standard error
println(confint(res).random[1, :])                                   # Q-profile interval for tau2, for comparison

# B. Parametric bootstrap: simulate effects from the fitted model, keeping the observed sampling variances (dat.collins1985b)
c = Metadat.dat_collins1985b()
dat2 = escalc("OR"; ai = c.var"pre.xti", bi = c.var"pre.nti" .- c.var"pre.xti", ci = c.var"pre.xci", di = c.var"pre.nci" .- c.var"pre.xci")
yi2, vi2 = Float64.(dat2.yi), Float64.(dat2.vi)
res2 = rma(yi2, vi2; method = "REML")
z = readdlm("boot_z.csv", ',')                                       # B x 9 standard normal draws
boot_p = reduce(hcat, [fit1(res2.beta[1] .+ sqrt.(res2.tau2 .+ vi2) .* z[b, :], vi2) for b in 1:B])'

println([quantile(okcol(boot_p, j), [0.025, 0.975]) for j in 1:2])
println(confint(res2).random[1, :])
```

These snippets run on their own once the package and the two data files are in the working directory. The scripts that produced the saved results
(`tips-bootstrapping-with-ma.R`, `tips-bootstrapping-with-ma.py`, `tips-bootstrapping-with-ma.jl`) run these snippets, write the numbers (including every replicate) to a results file and draw the figure.
The REML fits in the loop are run with warnings silenced and with a fit that fails counted as a missing replicate.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | Case resampling (bangertdrowns2004) | Parametric (collins1985b) |
|---|---|---|
| Studies | 48 | 9 |
| Overall mean, REML | 0.2219 | -0.5181 |
| Model-based standard error | 0.0460 | 0.2236 |
| Bootstrap standard error of the mean | 0.0538 | 0.2226 |
| Wald 95% interval for the mean | 0.1317 to 0.3122 | -0.9564 to -0.0798 |
| Percentile 95% interval for the mean | 0.1196 to 0.3319 | -0.9239 to -0.0791 |
| tau2, REML | 0.0499 | 0.3008 |
| Q-profile 95% interval for tau2 | 0.0274 to 0.1525 | 0.0723 to 2.2027 |
| Percentile 95% interval for tau2 | 0.0068 to 0.1082 | 0.0000 to 0.7746 |
| Replicates that failed to converge | 0 of 500 | 1 of 500 |

### A. Case resampling, 48 studies (dat.bangertdrowns2004): model fitted to the original data

| A. Case resampling, 48 studies (dat.bangertdrowns2004): model fitted to the original data | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Overall mean | 0.22193 | 0.22193 | 0.22193 | 2.8e-17 | ok |
| Standard error | 0.0460345 | 0.0460345 | 0.0460345 | 4.9e-17 | ok |
| tau2 | 0.0499411 | 0.0499411 | 0.0499411 | 6.9e-18 | ok |
| CI lower (Wald) | 0.131704 | 0.131704 | 0.131704 | 1.4e-16 | ok |
| CI upper (Wald) | 0.312156 | 0.312156 | 0.312156 | 1.1e-16 | ok |
| tau2, Q-profile CI lower | 0.0274119 | 0.0274119 | 0.0274119 | 5.6e-17 | ok |
| tau2, Q-profile CI upper | 0.152521 | 0.152521 | 0.152521 | 2.8e-16 | ok |

### A. Case resampling, 48 studies (dat.bangertdrowns2004): bootstrap summaries (500 replicates)

| A. Case resampling, 48 studies (dat.bangertdrowns2004): bootstrap summaries (500 replicates) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Replicates that converged | 500 | 500 | 500 | 0 | ok |
| Bootstrap mean of overall mean | 0.219636 | 0.219636 | 0.219636 | 0 | ok |
| Bootstrap SD of overall mean | 0.0537589 | 0.0537589 | 0.0537589 | 1.4e-17 | ok |
| Percentile limit, 2.5%, overall mean | 0.11959 | 0.11959 | 0.11959 | 6.9e-17 | ok |
| Percentile limit, 97.5%, overall mean | 0.331921 | 0.331921 | 0.331921 | 1.7e-16 | ok |
| Bootstrap mean of tau2 | 0.0503415 | 0.0503415 | 0.0503415 | 6.9e-18 | ok |
| Bootstrap SD of tau2 | 0.0260974 | 0.0260974 | 0.0260974 | 3.5e-18 | ok |
| Percentile limit, 2.5%, tau2 | 0.00675404 | 0.00675404 | 0.00675404 | 1.6e-17 | ok |
| Percentile limit, 97.5%, tau2 | 0.108157 | 0.108157 | 0.108157 | 2.1e-16 | ok |

### A. Case resampling, 48 studies (dat.bangertdrowns2004): replicate by replicate (largest absolute difference from R over the 500 replicates)

| Quantity | Largest difference from R, Python | Largest difference from R, Julia | Check |
|---|---|---|---|
| Overall mean in each replicate | 6.7e-16 | 6.7e-16 | ok |
| tau2 in each replicate | 4.0e-16 | 4.7e-16 | ok |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): model fitted to the original data

| B. Parametric bootstrap, 9 studies (dat.collins1985b): model fitted to the original data | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Overall mean | -0.518103 | -0.518103 | -0.518103 | 6.7e-16 | ok |
| Standard error | 0.223636 | 0.223636 | 0.223636 | 8.3e-17 | ok |
| tau2 | 0.300796 | 0.300796 | 0.300796 | 6.7e-16 | ok |
| CI lower (Wald) | -0.956422 | -0.956422 | -0.956422 | 1.6e-15 | ok |
| CI upper (Wald) | -0.0797842 | -0.0797842 | -0.0797842 | 1.3e-15 | ok |
| tau2, Q-profile CI lower | 0.0723132 | 0.0723132 | 0.0723132 | 1.1e-16 | ok |
| tau2, Q-profile CI upper | 2.20273 | 2.20273 | 2.20273 | 3.6e-15 | ok |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): bootstrap summaries (500 replicates)

| B. Parametric bootstrap, 9 studies (dat.collins1985b): bootstrap summaries (500 replicates) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Replicates that converged | 499 | 499 | 499 | 0 | ok |
| Bootstrap mean of overall mean | -0.522803 | -0.522803 | -0.522803 | 2.2e-16 | ok |
| Bootstrap SD of overall mean | 0.222587 | 0.222587 | 0.222587 | 5.6e-17 | ok |
| Percentile limit, 2.5%, overall mean | -0.923889 | -0.923889 | -0.923889 | 4.4e-16 | ok |
| Percentile limit, 97.5%, overall mean | -0.0791286 | -0.0791286 | -0.0791286 | 1.8e-16 | ok |
| Bootstrap mean of tau2 | 0.284548 | 0.284548 | 0.284548 | 1.1e-16 | ok |
| Bootstrap SD of tau2 | 0.207838 | 0.207838 | 0.207838 | 1.1e-16 | ok |
| Percentile limit, 2.5%, tau2 | 6.97491e-07 | 6.97491e-07 | 6.97491e-07 | 5.1e-17 | ok |
| Percentile limit, 97.5%, tau2 | 0.774596 | 0.774596 | 0.774596 | 6.7e-16 | ok |

### B. Parametric bootstrap, 9 studies (dat.collins1985b): replicate by replicate (largest absolute difference from R over the 500 replicates)

| Quantity | Largest difference from R, Python | Largest difference from R, Julia | Check |
|---|---|---|---|
| Overall mean in each replicate | 4.7e-15 | 4.7e-15 | ok |
| tau2 in each replicate | 3.6e-15 | 3.1e-15 | ok |

### Figure

![Bootstrap distributions from R](hist-r.png)

![Bootstrap distributions from Python](hist-py.png)

![Bootstrap distributions from Julia](hist-jl.png)

Each figure is drawn in its own language from its own bootstrap replicates (case resampling): the overall mean on the left, tau2 on the right, with the full-data estimate as the vertical line. Code:

```r
# Histograms of the case-resampling bootstrap distributions (R base graphics). Canvas 9 x 4 in at 200 dpi.
png("hist-r.png", width = 9, height = 4, units = "in", res = 200)
par(mfrow = c(1, 2), mar = c(4.5, 4, 2, 1))
hist(boot_np[, "mu"], breaks = 25, col = "grey80", border = "white", main = "Overall mean", xlab = "Bootstrap estimate")
abline(v = res$beta[1], lwd = 2)
hist(boot_np[, "tau2"], breaks = 25, col = "grey80", border = "white", main = "Between-study variance (tau2)", xlab = "Bootstrap estimate")
abline(v = res$tau2, lwd = 2)
dev.off()
```

```python
# Histograms of the case-resampling bootstrap distributions (matplotlib). Canvas 9 x 4 in at 200 dpi.
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 2, figsize=(9, 4))
for ax, j, title, est in ((axs[0], 0, "Overall mean", res.beta[0]), (axs[1], 1, "Between-study variance (tau2)", res.tau2)):
    ax.hist(boot_np[~np.isnan(boot_np[:, j]), j], bins=25, color="0.8", edgecolor="white")
    ax.axvline(est, color="black", lw=2); ax.set_title(title); ax.set_xlabel("Bootstrap estimate")
fig.tight_layout(); fig.savefig("hist-py.png", dpi=200); plt.close(fig)
```

```julia
# Histograms of the case-resampling bootstrap distributions (CairoMakie). Canvas 9 x 4 in (Makie: 2 px per unit, 900 x 400 units = 1800 x 800 px).
# Needs CairoMakie in the load path.
using CairoMakie
fig = Figure(size = (900, 400))
for (j, title, est) in ((1, "Overall mean", res.beta[1]), (2, "Between-study variance (tau2)", res.tau2))
    ax = Axis(fig[1, j]; title = title, xlabel = "Bootstrap estimate")
    hist!(ax, okcol(boot_np, j); bins = 25, color = (:gray, 0.5), strokecolor = :white, strokewidth = 1)
    vlines!(ax, [est]; color = :black, linewidth = 2)
end
save(joinpath(@__DIR__, "hist-jl.png"), fig)
```

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 40 quantities. The largest absolute difference from R in any of them is 4.7e-15; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6.
Because all three languages read the same resamples, the individual replicates agree as well, not only the summaries; the same replicate failed to converge in all three languages in the parametric part. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.
The percentile limits use linear interpolation between order statistics, which is the default of `quantile` in R and Julia and of `numpy.percentile`; other definitions would shift them slightly.

## How to read it

- **What a bootstrap interval tells you.** For the mean in the case-resampling part, the percentile interval and the Wald interval are of similar width, with a bootstrap standard error of 0.0538 against a model-based 0.0460. A bootstrap is not a cure for few studies: with 9 studies, resampling noise and the boundary at tau2 = 0 are both large.
- **tau2 is bounded at zero.** In the parametric part 3.8 percent of the replicates give a tau2 below 0.0001, so the lower percentile limit sits at the boundary, while the Q-profile interval reflects the likelihood-based view. The two answer slightly different questions, and they need not agree; here the percentile interval is also much narrower at the top.
- **Case resampling and the data.** Resampling studies keeps each study's sampling variance attached to its effect. It makes no assumption about the shape of the random-effects distribution, but it can give a replicate with the same study repeated several times, which can make tau2 estimates unstable.
- **Parametric bootstrap and the model.** It trusts the fitted model, including normal random effects and known sampling variances. Its answer is only as good as those assumptions.
- **Failed fits.** 1 of the 500 parametric replicates did not converge (Fisher scoring in R; replicate number 97 in all three languages) and are left out of the summaries. In practice you could try another optimiser or step adjustment for such replicates instead of dropping them, and report how many were dropped.
- **How many replicates.** 500 is enough for a first look at a mean or a standard error; percentile limits and tau2 are usually worth more (1000 or more) in real work. The fits here are quick, so raising `B` only needs new files from `make_data.R`.
- **Not yet available.** None for this page: `rma` and `confint` work in all three languages. The R `boot` package has no Python or Julia counterpart used here; the loops above replace it, and the resampling indices are shared through files rather than a language-specific random number generator.
- **Credit.** Inspired by the page "Bootstrapping with Meta-Analytic Models" on the metafor project site (https://www.metafor-project.org/doku.php/tips:bootstrapping_with_ma); see the original for the R version. The text, code and figures here were written for this project.
