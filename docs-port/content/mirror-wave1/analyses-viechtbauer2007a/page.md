# Confidence intervals for the between-study variance

## Description

The between-study variance tau2 is estimated with considerable uncertainty when a meta-analysis has only a handful of studies,
yet most reports give a point estimate alone. This page shows three ways to get an interval for tau2 in metafor. The Q-profile method
(Viechtbauer, 2007, Statistics in Medicine) finds the values of tau2 for which the generalised Q statistic equals the relevant chi-square quantiles; the
profile likelihood method collects the values of tau2 that a likelihood ratio test does not reject; a parametric bootstrap simulates new data sets from the
fitted model and takes percentiles of the re-estimated tau2. A Wald interval is not offered for tau2 because its sampling distribution is skewed and bounded at zero.

The data are nine trials of corticosteroid treatment before preterm birth, from the `dat.collins1985b` data set of the metadat package (the companion
packages metadat for Python and Metadat.jl for Julia hold the same data), analysed as log odds ratios of preterm birth.

The original wiki page uses the R package boot for the bootstrap. There is no direct equivalent that all three languages share, so the bootstrap here is written
out in a few lines in each language, uses the DerSimonian-Laird estimator (closed form, so every resample gives an estimate), and reads the standard normal draws
from a file (`boot-normals.csv`, written by `make_data.R`) so that R, Python and Julia resample identical numbers and the results can be compared.
The profile and interval functions are metafor's own in all three languages.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute log odds ratios and sampling variances with `escalc`.
2. Fit the random-effects model by REML and read the Q-profile interval from `confint` (the default) and the profile likelihood interval from `confint(type = "PL")`.
3. Repeat for ML (profile likelihood) and DL (Q-profile).
4. Fit the same model as a multilevel model with one random intercept per trial (`rma.mv`) and get its profile likelihood interval.
5. Profile the REML log-likelihood on a fixed grid of tau2 values and draw the profile plot.
6. Run the parametric bootstrap from a file of fixed normal draws.
7. Compare the numbers across languages.

### R

```r
# Confidence intervals for the between-study variance: Q-profile, profile likelihood and a parametric bootstrap
library(metafor)

# Log odds ratios for preterm birth, corticosteroid trials (nine trials)
dat <- escalc(measure = "OR", ai = pre.xti, n1i = pre.nti, ci = pre.xci, n2i = pre.nci, data = dat.collins1985b)

res <- rma(yi, vi, data = dat, method = "REML")
res

# Q-profile interval (the default) and profile likelihood interval for tau^2 from the REML fit
ci_qp <- confint(res)
ci_pl <- confint(res, type = "PL")
ci_qp; ci_pl

# Profile likelihood interval after ML estimation, and the Q-profile interval from the DerSimonian-Laird fit
res_ml <- rma(yi, vi, data = dat, method = "ML")
ci_ml_pl <- confint(res_ml, type = "PL")
res_dl <- rma(yi, vi, data = dat, method = "DL")
ci_dl <- confint(res_dl)

# The same random-effects model as a multilevel model with one random intercept per trial
res_mv <- rma.mv(yi, vi, random = ~ 1 | id, data = dat)
ci_mv <- confint(res_mv)
ci_mv

# Profile of the restricted log-likelihood over tau^2 (and sigma^2 in the multilevel fit) on a fixed grid
prof <- profile(res, xlim = c(0.05, 2), steps = 12, plot = FALSE)
prof_mv <- profile(res_mv, sigma2 = 1, xlim = c(0.05, 2), steps = 12, plot = FALSE)
png("profile-R.png", width = 700, height = 520, res = 110)
profile(res, xlim = c(0.05, 2), steps = 40)
dev.off()

# Parametric bootstrap of tau^2: simulate y* ~ N(mu, vi + tau^2) from the DerSimonian-Laird fit, refit with DL, collect tau^2*.
# (DL is closed-form, so every bootstrap sample gives an estimate; an iterative estimator can fail to converge in some samples.)
# The 500 x 9 standard normal draws are read from a file so that every language resamples the same numbers.
Z <- as.matrix(read.csv("boot-normals.csv", header = FALSE))
mu <- as.numeric(coef(res_dl)); tau2 <- res_dl$tau2
tau2_boot <- apply(Z, 1, function(z) suppressWarnings(rma(mu + sqrt(dat$vi + tau2) * z, dat$vi, method = "DL")$tau2))
quantile(tau2_boot, c(0.025, 0.975))   # percentile interval
mean(tau2_boot); mean(tau2_boot == 0)
```

### Python

```python
# Confidence intervals for the between-study variance: Q-profile, profile likelihood and a parametric bootstrap
import numpy as np
import pandas as pd
import metadat
import metafor as mf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Log odds ratios for preterm birth, corticosteroid trials (nine trials)
d = pd.DataFrame(metadat.load("dat.collins1985b"))
dat = mf.escalc("OR", ai=d["pre.xti"], n1i=d["pre.nti"], ci=d["pre.xci"], n2i=d["pre.nci"], data=d)
d["yi"], d["vi"] = np.asarray(dat["yi"]), np.asarray(dat["vi"])
yi, vi = d["yi"].to_numpy(), d["vi"].to_numpy()

res = mf.rma_uni(yi, vi, method="REML")
print(res)

# Q-profile interval (the default) and profile likelihood interval for tau^2 from the REML fit
ci_qp = mf.confint(res)
ci_pl = mf.confint(res, type="PL")
print(ci_qp); print(ci_pl)

# Profile likelihood interval after ML estimation, and the Q-profile interval from the DerSimonian-Laird fit
res_ml = mf.rma_uni(yi, vi, method="ML")
ci_ml_pl = mf.confint(res_ml, type="PL")
res_dl = mf.rma_uni(yi, vi, method="DL")
ci_dl = mf.confint(res_dl)

# The same random-effects model as a multilevel model with one random intercept per trial
res_mv = mf.rma_mv(d["yi"], d["vi"], random="~ 1 | id", data=d)
ci_mv = mf.confint(res_mv)
print(ci_mv)

# Profile of the restricted log-likelihood over tau^2 (and sigma^2 in the multilevel fit) on a fixed grid
prof = mf.profile(res, xlim=(0.05, 2), steps=12)
prof_mv = mf.profile(res_mv, sigma2=1, xlim=(0.05, 2), steps=12)
plt.figure(figsize=(7, 5.2))
mf.plot_profile(mf.profile(res, xlim=(0.05, 2), steps=40))
plt.savefig("profile-Python.png", dpi=110)

# Parametric bootstrap of tau^2: simulate y* ~ N(mu, vi + tau^2) from the DerSimonian-Laird fit, refit with DL, collect tau^2*.
# (DL is closed-form, so every bootstrap sample gives an estimate; an iterative estimator can fail to converge in some samples.)
# The 500 x 9 standard normal draws are read from a file so that every language resamples the same numbers.
Z = np.loadtxt("boot-normals.csv", delimiter=",")
mu, tau2 = float(res_dl.beta[0]), float(res_dl.tau2)
tau2_boot = np.array([mf.rma_uni(mu + np.sqrt(vi + tau2) * z, vi, method="DL").tau2 for z in Z])
print(np.quantile(tau2_boot, [0.025, 0.975]))   # percentile interval
print(tau2_boot.mean(), np.mean(tau2_boot == 0))
```

### Julia

```julia
# Confidence intervals for the between-study variance: Q-profile, profile likelihood and a parametric bootstrap
using Metafor, Metadat, CairoMakie, DelimitedFiles, Statistics

# Log odds ratios for preterm birth, corticosteroid trials (nine trials)
d = Metadat.dat_collins1985b()
dat = escalc("OR"; ai = d.var"pre.xti", n1i = d.var"pre.nti", ci = d.var"pre.xci", n2i = d.var"pre.nci")
yi, vi = Float64.(dat.yi), Float64.(dat.vi)

res = rma_uni(yi, vi; method = "REML")
display(res)

# Q-profile interval (the default) and profile likelihood interval for tau^2 from the REML fit
ci_qp = confint(res)
ci_pl = confint(res; type = "PL")
display(ci_qp); display(ci_pl)

# Profile likelihood interval after ML estimation, and the Q-profile interval from the DerSimonian-Laird fit
res_ml = rma_uni(yi, vi; method = "ML")
ci_ml_pl = confint(res_ml; type = "PL")
res_dl = rma_uni(yi, vi; method = "DL")
ci_dl = confint(res_dl)

# The same random-effects model as a multilevel model with one random intercept per trial
mvdat = (yi = yi, vi = vi, id = collect(d.id))
res_mv = rma_mv(yi, vi; random = ["~ 1 | id"], data = mvdat)
ci_mv = confint(res_mv)
display(ci_mv)

# Profile of the restricted log-likelihood over tau^2 (and sigma^2 in the multilevel fit) on a fixed grid
prof = profile(res; xlim = (0.05, 2), steps = 12)
prof_mv = profile(res_mv; sigma2 = 1, xlim = (0.05, 2), steps = 12)
plot_profile(profile(res; xlim = (0.05, 2), steps = 40); draw = true, file = "profile-Julia.png")

# Parametric bootstrap of tau^2: simulate y* ~ N(mu, vi + tau^2) from the DerSimonian-Laird fit, refit with DL, collect tau^2*.
# (DL is closed-form, so every bootstrap sample gives an estimate; an iterative estimator can fail to converge in some samples.)
# The 500 x 9 standard normal draws are read from a file so that every language resamples the same numbers.
Z = readdlm("boot-normals.csv", ',')
mu, tau2 = Float64(res_dl.beta[1]), Float64(res_dl.tau2)
tau2_boot = [Float64(rma_uni(mu .+ sqrt.(vi .+ tau2) .* Z[b, :], vi; method = "DL").tau2) for b in 1:size(Z, 1)]
println(quantile(tau2_boot, [0.025, 0.975]))   # percentile interval
println(mean(tau2_boot), " ", mean(tau2_boot .== 0))
```

These snippets run on their own once the package and the data package are installed and `boot-normals.csv` is in the working directory. The scripts that produced
the saved results (`analyses-viechtbauer2007a.R`, `analyses-viechtbauer2007a.py`, `analyses-viechtbauer2007a.jl`) run these snippets and additionally write the numbers to a results file.

## Results

The summary shows the R 5.3-4 values. The tables after it set R, Python and Julia side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| tau2 (REML) | 0.3008 |
| Q-profile 95% interval for tau2 | 0.0723 to 2.2027 |
| Profile likelihood 95% interval for tau2 (REML) | 0.0427 to 1.4747 |
| Profile likelihood 95% interval for tau2 (ML) | 0.0266 to 1.1308 |
| Q-profile interval, DL estimate 0.2297 | 0.0723 to 2.2027 |
| Parametric bootstrap percentile interval (DL) | 0.0000 to 0.7127 |
| I2 from the Q-profile interval | 43.1% to 95.8% |

### Model fit

| REML fit (k = 9) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 | 0.300796 | 0.300796 | 0.300796 | 6.7e-16 | ok |
| Pooled log odds ratio | -0.518103 | -0.518103 | -0.518103 | 6.7e-16 | ok |
| Standard error | 0.223636 | 0.223636 | 0.223636 | 8.3e-17 | ok |
| Q statistic (8 df) | 27.2649 | 27.2649 | 27.2649 | 7.1e-15 | ok |
| p value of the Q test | 0.000636236 | 0.000636236 | 0.000636236 | 1.3e-18 | ok |
| I2 (%) | 75.9238 | 75.9238 | 75.9238 | 4.3e-14 | ok |
| H2 | 4.15347 | 4.15347 | 4.15347 | 2.7e-15 | ok |
| REML log-likelihood | -8.98858 | -8.98858 | -8.98858 | 3.6e-15 | ok |

### Interval estimates

| Q-profile interval, REML fit | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 estimate | 0.300796 | 0.300796 | 0.300796 | 6.7e-16 | ok |
| tau2 lower | 0.0723132 | 0.0723132 | 0.0723132 | 1.1e-16 | ok |
| tau2 upper | 2.20273 | 2.20273 | 2.20273 | 3.6e-15 | ok |
| tau lower | 0.268911 | 0.268911 | 0.268911 | 3.3e-16 | ok |
| tau upper | 1.48416 | 1.48416 | 1.48416 | 2.4e-15 | ok |
| I2 lower (%) | 43.1209 | 43.1209 | 43.1209 | 3.6e-14 | ok |
| I2 upper (%) | 95.8494 | 95.8494 | 95.8494 | 1.4e-14 | ok |
| H2 lower | 1.75812 | 1.75812 | 1.75812 | 2.2e-16 | ok |
| H2 upper | 24.0929 | 24.0929 | 24.0929 | 1.4e-14 | ok |

| Profile likelihood interval, REML fit | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 estimate | 0.300796 | 0.300796 | 0.300796 | 6.7e-16 | ok |
| tau2 lower | 0.042741 | 0.042741 | 0.042741 | 6.2e-17 | ok |
| tau2 upper | 1.47466 | 1.47466 | 1.47466 | 5.6e-15 | ok |
| tau lower | 0.206739 | 0.206739 | 0.206739 | 4.4e-16 | ok |
| tau upper | 1.21436 | 1.21436 | 1.21436 | 4.4e-15 | ok |
| I2 lower (%) | 30.9434 | 30.9434 | 30.9434 | 6.0e-14 | ok |
| I2 upper (%) | 93.9247 | 93.9247 | 93.9247 | 0 | ok |
| H2 lower | 1.44809 | 1.44809 | 1.44809 | 4.4e-15 | ok |
| H2 upper | 16.46 | 16.46 | 16.46 | 5.3e-14 | ok |

| Profile likelihood interval, ML fit | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 estimate | 0.238566 | 0.238566 | 0.238566 | 3.1e-16 | ok |
| tau2 lower | 0.0265565 | 0.0265565 | 0.0265565 | 9.0e-17 | ok |
| tau2 upper | 1.13075 | 1.13075 | 1.13075 | 3.6e-15 | ok |
| tau lower | 0.162962 | 0.162962 | 0.162962 | 4.2e-16 | ok |
| tau upper | 1.06337 | 1.06337 | 1.06337 | 4.7e-15 | ok |
| I2 lower (%) | 21.778 | 21.778 | 21.778 | 9.9e-14 | ok |
| I2 upper (%) | 92.2206 | 92.2206 | 92.2206 | 2.8e-14 | ok |
| H2 lower | 1.27841 | 1.27841 | 1.27841 | 2.7e-15 | ok |
| H2 upper | 12.8545 | 12.8545 | 12.8545 | 5.3e-14 | ok |

| Q-profile interval, DL fit | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 estimate | 0.229699 | 0.229699 | 0.229699 | 2.8e-17 | ok |
| tau2 lower | 0.0723132 | 0.0723132 | 0.0723132 | 1.1e-16 | ok |
| tau2 upper | 2.20273 | 2.20273 | 2.20273 | 3.6e-15 | ok |
| tau lower | 0.268911 | 0.268911 | 0.268911 | 3.3e-16 | ok |
| tau upper | 1.48416 | 1.48416 | 1.48416 | 2.4e-15 | ok |
| I2 lower (%) | 43.1209 | 43.1209 | 43.1209 | 3.6e-14 | ok |
| I2 upper (%) | 95.8494 | 95.8494 | 95.8494 | 1.4e-14 | ok |
| H2 lower | 1.75812 | 1.75812 | 1.75812 | 2.2e-16 | ok |
| H2 upper | 24.0929 | 24.0929 | 24.0929 | 1.4e-14 | ok |

| rma.mv: profile likelihood interval for sigma2 (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma2 estimate | 0.300794 | 0.300794 | 0.300794 | 1.4e-11 | ok |
| sigma2 lower | 0.042741 | 0.042741 | 0.042741 | 3.2e-14 | ok |
| sigma2 upper | 1.47467 | 1.47467 | 1.47467 | 2.7e-15 | ok |
| sigma lower | 0.206739 | 0.206739 | 0.206739 | 7.7e-14 | ok |
| sigma upper | 1.21436 | 1.21436 | 1.21436 | 3.6e-15 | ok |
| sigma2 from the fit | 0.300794 | 0.300794 | 0.300794 | 1.4e-11 | ok |

### Profile of the log-likelihood

The grid runs from tau2 = 0.05 to 2 in 12 steps and is the same in all three languages.

| Grid of tau2 values used | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| First grid value | 0.05 | 0.05 | 0.05 | 0 | ok |
| Last grid value | 2 | 2 | 2 | 0 | ok |

| Profile of the REML log-likelihood (rma) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau2 = 0.0500 | -10.697 | -10.697 | -10.697 | 3.9e-14 | ok |
| tau2 = 0.2273 | -9.04629 | -9.04629 | -9.04629 | 1.8e-15 | ok |
| tau2 = 0.4045 | -9.05599 | -9.05599 | -9.05599 | 0 | ok |
| tau2 = 0.5818 | -9.32603 | -9.32603 | -9.32603 | 1.8e-15 | ok |
| tau2 = 0.7591 | -9.65314 | -9.65314 | -9.65314 | 3.6e-15 | ok |
| tau2 = 0.9364 | -9.98525 | -9.98525 | -9.98525 | 3.6e-15 | ok |
| tau2 = 1.1136 | -10.3062 | -10.3062 | -10.3062 | 2.1e-14 | ok |
| tau2 = 1.2909 | -10.6112 | -10.6112 | -10.6112 | 5.3e-15 | ok |
| tau2 = 1.4682 | -10.8991 | -10.8991 | -10.8991 | 3.6e-14 | ok |
| tau2 = 1.6455 | -11.1706 | -11.1706 | -11.1706 | 5.3e-15 | ok |
| tau2 = 1.8227 | -11.4268 | -11.4268 | -11.4268 | 2.1e-14 | ok |
| tau2 = 2.0000 | -11.6688 | -11.6688 | -11.6688 | 8.9e-15 | ok |

| Profile of the REML log-likelihood (rma.mv) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma2 = 0.0500 | -10.697 | -10.697 | -10.697 | 4.1e-14 | ok |
| sigma2 = 0.2273 | -9.04629 | -9.04629 | -9.04629 | 1.8e-15 | ok |
| sigma2 = 0.4045 | -9.05599 | -9.05599 | -9.05599 | 0 | ok |
| sigma2 = 0.5818 | -9.32603 | -9.32603 | -9.32603 | 1.8e-15 | ok |
| sigma2 = 0.7591 | -9.65314 | -9.65314 | -9.65314 | 3.6e-15 | ok |
| sigma2 = 0.9364 | -9.98525 | -9.98525 | -9.98525 | 3.6e-15 | ok |
| sigma2 = 1.1136 | -10.3062 | -10.3062 | -10.3062 | 2.1e-14 | ok |
| sigma2 = 1.2909 | -10.6112 | -10.6112 | -10.6112 | 5.3e-15 | ok |
| sigma2 = 1.4682 | -10.8991 | -10.8991 | -10.8991 | 3.6e-14 | ok |
| sigma2 = 1.6455 | -11.1706 | -11.1706 | -11.1706 | 5.3e-15 | ok |
| sigma2 = 1.8227 | -11.4268 | -11.4268 | -11.4268 | 2.1e-14 | ok |
| sigma2 = 2.0000 | -11.6688 | -11.6688 | -11.6688 | 8.9e-15 | ok |

### Parametric bootstrap

| Parametric bootstrap of tau2 (DL, 500 replicates) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean of tau2* | 0.239214 | 0.239214 | 0.239214 | 2.2e-16 | ok |
| 2.5th percentile | 0 | 0 | 0 | 0 | ok |
| 97.5th percentile | 0.712662 | 0.712662 | 0.712662 | 1.0e-15 | ok |
| Share of replicates with tau2* = 0 | 0.042 | 0.042 | 0.042 | 0 | ok |
| Standard deviation of tau2* | 0.207068 | 0.207068 | 0.207068 | 2.2e-16 | ok |
| Number of replicates | 500 | 500 | 500 | 0 | ok |

### Figures

The profile of the REML log-likelihood for tau2 from each language's `profile` plot (40 grid points).

![R profile plot](profile-R.png)
![Python profile plot](profile-Python.png)
![Julia profile plot](profile-Julia.png)

## Compared with R

The tables above set R beside Python and Julia for 82 quantities. The largest absolute difference from R is 1.4e-11 (row: sigma2 estimate); no quantity differs by more than 1e-6.
The tolerance for the check column is 1e-6. The intervals, the profile and the bootstrap rest on
optimisers or root finders (the Q-profile and profile likelihood limits are found by a numerical search), so they agree less tightly than closed-form quantities. Within R itself,
`rma` and `rma.mv` give tau2 values that differ in the sixth decimal for the same model (0.3007958 and 0.3007942), because they use different optimisers.
Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **The intervals are wide and skewed.** The REML estimate of tau2 is 0.301, and the Q-profile interval runs from 0.072 to 2.203: the upper limit is about
  7 times the estimate. With nine trials the data fit a wide range of heterogeneity. In terms of I2 the Q-profile interval is 43% to 96%.
- **Q-profile and profile likelihood differ.** The profile likelihood interval (0.043 to 1.475) is shorter than the Q-profile interval on these data, and it
  depends on a large-sample approximation, which is rough for nine trials. The Q-profile interval rests on an exact distributional result when the effect sizes are normal with known variances.
- **The Q-profile interval does not depend on the point estimator.** The DL fit gives the same interval as the REML fit; only the point estimate inside it changes (0.230 against 0.301).
- **Heterogeneity is not in doubt, its size is.** The Q test (Q = 27.26 on 8 degrees of freedom) rejects homogeneity, and both intervals exclude zero.
- **Bootstrap.** The percentile interval for the DL-based bootstrap is 0.000 to 0.713; 4.2 percent of the resamples gave tau2 = 0 (the estimate is truncated at zero),
  which pins the lower limit at 0. The bootstrap upper limit is far below the Q-profile one. This page does not evaluate coverage, so it does not say which interval is right;
  the point is how to run the bootstrap and that it need not agree with the likelihood-based intervals when k is small.
- **The multilevel fit.** `rma.mv` with `random = ~ 1 | id` is the same model, and its profile likelihood interval for sigma2 matches the one from `confint(res, type = "PL")` of the `rma` fit.
- **Profile plot.** The profile curve is the REML log-likelihood as a function of tau2 with the other parameters at their best values; the interval limits are where it falls by half a chi-square quantile below its maximum.
- **Credit.** Inspired by Viechtbauer (2007), "Confidence intervals for the amount of heterogeneity in meta-analysis", Statistics in Medicine, 26(1), 37-52; see the original wiki page at https://www.metafor-project.org/doku.php/analyses:viechtbauer2007a for the R version. The code, the bootstrap and the text on this page were written for this project.
