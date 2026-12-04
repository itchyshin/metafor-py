# Confidence intervals for R2 in a meta-regression

## Description

In a mixed-effects meta-regression, `rma` reports R2: the percentage by which the moderators reduce the among-study variance (tau^2) compared with the model
without moderators. It is a point estimate only, and no standard error or confidence interval is given. R2 is hard to give an interval for. It is
truncated at zero, it is a ratio of two estimated variances, and with a few dozen studies the variances are imprecise, so the usual normal-theory interval is not
appropriate. A common remedy is the bootstrap: resample whole studies with replacement, refit both models, recompute R2, and read an interval off the distribution of the
resampled values. This page does that with plain loops in R, Python and Julia, with no bootstrap package: the resampling is a few lines and the 95% intervals (percentile, basic and BCa) are computed by the formulas
shown in the code.

The data are the studies in `dat.bangertdrowns2004` (writing-to-learn interventions, standardised mean differences) from the metadat companion packages, restricted to the 44 studies with complete
values for the two moderators used: `length` (number of weeks of the intervention) and `meta` (whether the intervention included metacognitive prompts). The data rows are not printed here.

A bootstrap needs random numbers, and R, Python and Julia do not share a random number generator. To make the three languages comparable, the resample indices are drawn once in R
(`make_indices.R`, seed 20261130, 2000 resamples of 44 studies) and written to `boot-indices.csv`; all three languages read that file. Each language then refits the models on exactly the same resamples, so the bootstrap
distributions can be compared resample by resample.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Keep the studies with complete data and fit the random-effects model with and without the two moderators; R2 comes from the fit with moderators.
2. Read the 2000 sets of resample indices and recompute R2 for each (study-level case bootstrap).
3. Compute the percentile, basic and BCa intervals; the BCa acceleration comes from a leave-one-out jackknife of R2.
4. Draw the distribution of the bootstrap R2 with the estimate and the intervals marked.
5. Compare the three languages.

### R

```r
# Bootstrap confidence intervals for R2 in a meta-regression (study-level case resampling)
library(metafor)
library(metadat)

dat <- dat.bangertdrowns2004
dat <- dat[complete.cases(dat[, c("yi", "vi", "length", "meta")]), ]   # 44 studies with all variables
k <- nrow(dat)

# Full-data fit: R2 is the percent reduction in tau^2 relative to the model without moderators
fit0 <- rma(yi, vi, data = dat, method = "REML")
fit1 <- rma(yi, vi, mods = ~ length + meta, data = dat, method = "REML")
c(tau2_re = fit0$tau2, tau2_mod = fit1$tau2, R2 = fit1$R2)

# R2 of the same model for any set of rows (NA if the fit fails)
r2_of <- function(rows) {
  fit <- try(suppressWarnings(rma(yi, vi, mods = ~ length + meta, data = dat[rows, ], method = "REML")), silent = TRUE)
  if (inherits(fit, "try-error")) NA_real_ else fit$R2
}

# Case bootstrap: whole studies are resampled; the indices are read from a shared file so every language uses the same resamples
idx <- as.matrix(read.csv("boot-indices.csv", header = FALSE))
boot <- apply(idx, 1, r2_of)
est <- fit1$R2
boot_ok <- boot[!is.na(boot)]

# Percentile, basic and BCa intervals (95%)
alpha <- c(0.025, 0.975)
ci_pct <- quantile(boot_ok, alpha, type = 7, names = FALSE)
ci_basic <- 2 * est - rev(ci_pct)
# BCa: bias correction from the share of resamples below the estimate, acceleration from a leave-one-out jackknife
z0 <- qnorm(mean(boot_ok < est))
jack <- sapply(seq_len(k), function(i) r2_of(setdiff(seq_len(k), i)))
L <- (k - 1) * (est - jack)
acc <- sum(L^3) / (6 * sum(L^2)^1.5)
zq <- qnorm(alpha)
adj <- pnorm(z0 + (z0 + zq) / (1 - acc * (z0 + zq)))
ci_bca <- quantile(boot_ok, adj, type = 7, names = FALSE)
rbind(percentile = ci_pct, basic = ci_basic, bca = ci_bca)
c(mean = mean(boot_ok), sd = sd(boot_ok), share_zero = mean(boot_ok == 0), failed = sum(is.na(boot)))

# Figure: distribution of the bootstrap R2 with the three intervals marked
png("ci-for-r2-R.png", width = 1600, height = 1100, res = 200)
hist(boot_ok, breaks = seq(0, ceiling(max(boot_ok) / 5) * 5, by = 2.5), col = "grey85", border = "white",
     main = "Bootstrap distribution of R2", xlab = "R2 (percent)", ylab = "Number of resamples")
abline(v = est, lwd = 2)
abline(v = ci_pct, lty = 2, col = "firebrick", lwd = 2)
abline(v = ci_bca, lty = 3, col = "steelblue", lwd = 2)
legend("topright", c("Estimate", "Percentile 95%", "BCa 95%"), lty = c(1, 2, 3), lwd = 2, col = c("black", "firebrick", "steelblue"), bty = "n")
dev.off()
```

### Python

```python
# Bootstrap confidence intervals for R2 in a meta-regression (study-level case resampling)
import numpy as np
from scipy.stats import norm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
import metadat

d = metadat.load("dat.bangertdrowns2004")
cols = {c: np.asarray(d[c], dtype=float) for c in ("yi", "vi", "length", "meta")}
ok = np.all([~np.isnan(v) for v in cols.values()], axis=0)           # 44 studies with all variables
yi, vi = cols["yi"][ok], cols["vi"][ok]
X = np.column_stack([cols["length"][ok], cols["meta"][ok]])
k = len(yi)

# Full-data fit: R2 is the percent reduction in tau^2 relative to the model without moderators
fit0 = mf.rma_uni(yi, vi, method="REML")
fit1 = mf.rma_uni(yi, vi, mods=X, method="REML")
print(fit0.tau2, fit1.tau2, fit1.R2)

# R2 of the same model for any set of rows (NaN if the fit fails)
def r2_of(rows):
    try:
        return float(mf.rma_uni(yi[rows], vi[rows], mods=X[rows], method="REML").R2)
    except Exception:
        return np.nan

# Case bootstrap: whole studies are resampled; the indices are read from a shared file so every language uses the same resamples
idx = np.loadtxt("boot-indices.csv", delimiter=",", dtype=int) - 1     # file is 1-based
boot = np.array([r2_of(row) for row in idx])
est = float(fit1.R2)
boot_ok = boot[~np.isnan(boot)]

# Percentile, basic and BCa intervals (95%)
alpha = np.array([0.025, 0.975])
ci_pct = np.quantile(boot_ok, alpha)                                   # linear interpolation = R type 7
ci_basic = 2 * est - ci_pct[::-1]
# BCa: bias correction from the share of resamples below the estimate, acceleration from a leave-one-out jackknife
z0 = norm.ppf(np.mean(boot_ok < est))
jack = np.array([r2_of(np.delete(np.arange(k), i)) for i in range(k)])
L = (k - 1) * (est - jack)
acc = np.sum(L**3) / (6 * np.sum(L**2) ** 1.5)
zq = norm.ppf(alpha)
adj = norm.cdf(z0 + (z0 + zq) / (1 - acc * (z0 + zq)))
ci_bca = np.quantile(boot_ok, adj)
print(ci_pct, ci_basic, ci_bca)
print(boot_ok.mean(), boot_ok.std(ddof=1), np.mean(boot_ok == 0), np.isnan(boot).sum())

# Figure: distribution of the bootstrap R2 with the three intervals marked
fig, ax = plt.subplots(figsize=(8, 5.5), dpi=200)
ax.hist(boot_ok, bins=np.arange(0, np.ceil(boot_ok.max() / 5) * 5 + 0.1, 2.5), color="0.85", edgecolor="white")
ax.axvline(est, color="black", lw=2, label="Estimate")
for v in ci_pct:
    ax.axvline(v, color="firebrick", ls="--", lw=2, label="Percentile 95%" if v == ci_pct[0] else None)
for v in ci_bca:
    ax.axvline(v, color="steelblue", ls=":", lw=2, label="BCa 95%" if v == ci_bca[0] else None)
ax.set(title="Bootstrap distribution of R2", xlabel="R2 (percent)", ylabel="Number of resamples")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("ci-for-r2-Python.png")
```

### Julia

```julia
# Bootstrap confidence intervals for R2 in a meta-regression (study-level case resampling)
using Metafor, Metadat, Statistics, Distributions, DelimitedFiles
using CairoMakie

d = Metadat.dat_bangertdrowns2004()
cols = (yi = d.yi, vi = d.vi, length = d.length, meta = d.meta)
ok = [all(!ismissing(c[i]) && !isnan(c[i]) for c in values(cols)) for i in eachindex(d.yi)]   # 44 studies with all variables
yi, vi = Float64.(d.yi[ok]), Float64.(d.vi[ok])
X = hcat(Float64.(d.length[ok]), Float64.(d.meta[ok]))
k = length(yi)

# Full-data fit: R2 is the percent reduction in tau^2 relative to the model without moderators
fit0 = rma_uni(yi, vi; method = "REML")
fit1 = rma_uni(yi, vi; mods = X, method = "REML")
println(fit0.tau2, " ", fit1.tau2, " ", fit1.R2)

# R2 of the same model for any set of rows (NaN if the fit fails)
function r2_of(rows)
    try
        return Float64(rma_uni(yi[rows], vi[rows]; mods = X[rows, :], method = "REML").R2)
    catch
        return NaN
    end
end

# Case bootstrap: whole studies are resampled; the indices are read from a shared file so every language uses the same resamples
idx = Int.(readdlm("boot-indices.csv", ','))                      # 1-based, one resample per row
boot = [r2_of(idx[b, :]) for b in axes(idx, 1)]
est = Float64(fit1.R2)
boot_ok = filter(!isnan, boot)

# Percentile, basic and BCa intervals (95%)
alpha = [0.025, 0.975]
ci_pct = quantile(boot_ok, alpha)                                  # default quantile = R type 7
ci_basic = 2 * est .- reverse(ci_pct)
# BCa: bias correction from the share of resamples below the estimate, acceleration from a leave-one-out jackknife
nrm = Normal()
z0 = quantile(nrm, mean(boot_ok .< est))
jack = [r2_of(setdiff(1:k, i)) for i in 1:k]
L = (k - 1) .* (est .- jack)
acc = sum(L .^ 3) / (6 * sum(L .^ 2)^1.5)
zq = quantile.(Ref(nrm), alpha)
adj = cdf.(Ref(nrm), z0 .+ (z0 .+ zq) ./ (1 .- acc .* (z0 .+ zq)))
ci_bca = quantile(boot_ok, adj)
println(ci_pct, " ", ci_basic, " ", ci_bca)
println(mean(boot_ok), " ", std(boot_ok), " ", mean(boot_ok .== 0), " ", count(isnan, boot))

# Figure: distribution of the bootstrap R2 with the three intervals marked
fig = Figure(size = (800, 550))
ax = Axis(fig[1, 1]; title = "Bootstrap distribution of R2", xlabel = "R2 (percent)", ylabel = "Number of resamples")
hist!(ax, boot_ok; bins = 0:2.5:(ceil(maximum(boot_ok) / 5) * 5), color = (:gray, 0.4), strokecolor = :white, strokewidth = 1)
vlines!(ax, [est]; color = :black, linewidth = 2, label = "Estimate")
vlines!(ax, ci_pct; color = :firebrick, linestyle = :dash, linewidth = 2, label = "Percentile 95%")
vlines!(ax, ci_bca; color = :steelblue, linestyle = :dot, linewidth = 2, label = "BCa 95%")
axislegend(ax; position = :rt, framevisible = false, merge = true, unique = true)
save("ci-for-r2-Julia.png", fig; px_per_unit = 2)
```

These snippets run on their own once the packages are installed and the file `boot-indices.csv` is in the working directory. The scripts that produced the saved results
(`ci-for-r2.R`, `ci-for-r2.py`, `ci-for-r2.jl`) run these snippets and additionally write the numbers to a results file.

## Results

With the two moderators the estimated R2 is 11.5 percent (tau^2 falls from 0.0467 to 0.0413). The interval is very wide: the percentile interval runs from 0.0 to 69.6 percent,
and the BCa interval from 0.0 to 52.7 percent. About 22 percent of the resamples give R2 = 0, because in those resamples the moderators do not reduce the variance at all.
The mean of the bootstrap R2 (21.1) is far above the estimate (11.5), a sign of upward bias from the truncation at zero.

### Full-data fit (44 studies)

| Full-data fit (44 studies) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Among-study variance, no moderators | 0.0466754 | 0.0466754 | 0.0466754 | 4.2e-17 | ok |
| Residual among-study variance, with moderators | 0.0413234 | 0.0413234 | 0.0413234 | 1.4e-17 | ok |
| R2 (percent) | 11.4666 | 11.4666 | 11.4666 | 1.0e-13 | ok |
| Omnibus test QM (2 df) | 7.26412 | 7.26412 | 7.26412 | 1.4e-14 | ok |
| p value of QM | 0.0264616 | 0.0264616 | 0.0264616 | 9.0e-17 | ok |
| Coefficient: Intercept | 0.0274432 | 0.0274432 | 0.0274432 | 3.3e-16 | ok |
| Standard error: Intercept | 0.0835807 | 0.0835807 | 0.0835807 | 2.8e-17 | ok |
| Coefficient: length | 0.0111547 | 0.0111547 | 0.0111547 | 2.4e-17 | ok |
| Standard error: length | 0.00742564 | 0.00742564 | 0.00742564 | 1.7e-18 | ok |
| Coefficient: meta | 0.16849 | 0.16849 | 0.16849 | 1.9e-16 | ok |
| Standard error: meta | 0.0963624 | 0.0963624 | 0.0963624 | 5.6e-17 | ok |

### Bootstrap summaries (2000 resamples)

| Bootstrap summaries (2000 resamples) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean of the bootstrap R2 | 21.0567 | 21.0567 | 21.0567 | 2.5e-13 | ok |
| Standard deviation | 20.1447 | 20.1447 | 20.1447 | 6.6e-13 | ok |
| Share of resamples with R2 = 0 | 0.216 | 0.216 | 0.216 | 0 | ok |
| Failed fits | 0 | 0 | 0 | 0 | ok |

### 95% intervals for R2 (percent)

| 95% intervals for R2 (percent) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Percentile: lower | 0 | 0 | 0 | 0 | ok |
| Percentile: upper | 69.5653 | 69.5653 | 69.5653 | 2.8e-14 | ok |
| Basic: lower | -46.6321 | -46.6321 | -46.6321 | 1.4e-13 | ok |
| Basic: upper | 22.9331 | 22.9331 | 22.9331 | 1.1e-13 | ok |
| BCa: lower | 0 | 0 | 0 | 0 | ok |
| BCa: upper | 52.6764 | 52.6764 | 52.6764 | 1.1e-13 | ok |
| BCa bias correction z0 | -0.243007 | -0.243007 | -0.243007 | 2.5e-16 | ok |
| BCa acceleration | -0.0144823 | -0.0144823 | -0.0144823 | 1.4e-15 | ok |

### Figure

The three figures show the same bootstrap distribution, drawn by R, Python (matplotlib) and Julia (CairoMakie). The solid line is the estimate, dashed lines are the percentile limits and dotted lines the BCa limits.

![Bootstrap distribution of R2, drawn in R](ci-for-r2-R.png)

![Bootstrap distribution of R2, drawn in Python](ci-for-r2-Python.png)

![Bootstrap distribution of R2, drawn in Julia](ci-for-r2-Julia.png)

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 23 quantities; the largest absolute difference from R in any of them is 6.6e-13, and none differs by more than 1e-6.
Resample by resample, the largest absolute difference between R2 values from the 2000 refits is 3.5e-10 (Python against R) and 4.4e-10 (Julia against R), and over the 44 leave-one-out refits it is 1.6e-13 and 1.6e-13.
No fit failed in any language. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **The interval is honest about how little is known.** With 44 studies and two moderators, R2 could be anywhere from zero to well over half. A point estimate of 11 percent should not be read as a precise share of heterogeneity explained.
- **Percentile versus basic.** The percentile interval cannot go below zero, which is where the estimate is bounded. The basic interval reflects the bootstrap distribution around the estimate and its lower limit is -46.6 percent, an impossible value; report it truncated at zero or prefer the percentile or BCa interval.
- **BCa.** The bias correction z0 is -0.24: only 40 percent of the resamples lie below the estimate, so the bootstrap distribution sits above it. The acceleration is close to zero (-0.014). The BCa interval therefore differs from the percentile interval mainly in its upper end (52.7 versus 69.6).
  Intervals built on a distribution with a point mass at zero deserve cautious reading in any case.
- **What a case bootstrap assumes.** Studies are treated as exchangeable draws from a population of studies. It does not use the known sampling variances to generate new effect sizes, so it is not a parametric bootstrap, and it is not a substitute for a larger evidence base.
- **Why a shared index file.** The point of the file is only to make the three languages comparable on this page. In your own analysis, simply draw the indices in the language you use.
- **Differences from the interval method of the R boot package.** This page computes the BCa limits with the same formulas but takes the quantiles of the resampled values by linear interpolation (the default of R's `quantile`), not by the interpolation on the normal scale that the boot package applies; results can differ a little in the last digits.

## Not yet available

Nothing needed here is missing in Python or Julia. The R `boot` package itself has no counterpart used on this page; the resampling and interval formulas are written out in the code.

## Source

Inspired by the page "Confidence intervals for R2 in meta-regression models" on the metafor project website (https://www.metafor-project.org/doku.php/tips:ci_for_r2); see the original for the R version. This page is written independently, with its own text, code, model and figures.
