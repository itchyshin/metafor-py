# Numbers checked against R: Confidence intervals for the between-study variance

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Confidence intervals for the between-study variance</p>
```

This page is for readers who want to see how closely the numbers of [Confidence intervals for the between-study variance](../../analyses/viechtbauer2007a.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Confidence intervals for the between-study variance](../../analyses/viechtbauer2007a.md)

```{raw} html
<p class="count-line" data-n="82" data-big="1.4e-11" data-bad="0"><strong>Values listed on this page: 82</strong> (Python beside R, in the tables below). Largest difference 1.4e-11; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Model fit

| REML fit (k = 9) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 | 0.300796 | 0.300796 | 6.7e-16 | ok |
| Pooled log odds ratio | -0.518103 | -0.518103 | 6.7e-16 | ok |
| Standard error | 0.223636 | 0.223636 | 8.3e-17 | ok |
| Q statistic (8 df) | 27.2649 | 27.2649 | 7.1e-15 | ok |
| p value of the Q test | 0.000636236 | 0.000636236 | 1.3e-18 | ok |
| I2 (%) | 75.9238 | 75.9238 | 4.3e-14 | ok |
| H2 | 4.15347 | 4.15347 | 2.7e-15 | ok |
| REML log-likelihood | -8.98858 | -8.98858 | 3.6e-15 | ok |

### Interval estimates

| Q-profile interval, REML fit | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 estimate | 0.300796 | 0.300796 | 6.7e-16 | ok |
| tau2 lower | 0.0723132 | 0.0723132 | 9.7e-17 | ok |
| tau2 upper | 2.20273 | 2.20273 | 2.7e-15 | ok |
| tau lower | 0.268911 | 0.268911 | 2.8e-16 | ok |
| tau upper | 1.48416 | 1.48416 | 2.2e-15 | ok |
| I2 lower (%) | 43.1209 | 43.1209 | 2.8e-14 | ok |
| I2 upper (%) | 95.8494 | 95.8494 | 1.4e-14 | ok |
| H2 lower | 1.75812 | 1.75812 | 2.2e-16 | ok |
| H2 upper | 24.0929 | 24.0929 | 1.4e-14 | ok |

| Profile likelihood interval, REML fit | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 estimate | 0.300796 | 0.300796 | 6.7e-16 | ok |
| tau2 lower | 0.042741 | 0.042741 | 0 | ok |
| tau2 upper | 1.47466 | 1.47466 | 4.7e-15 | ok |
| tau lower | 0.206739 | 0.206739 | 4.4e-16 | ok |
| tau upper | 1.21436 | 1.21436 | 4.0e-15 | ok |
| I2 lower (%) | 30.9434 | 30.9434 | 2.8e-14 | ok |
| I2 upper (%) | 93.9247 | 93.9247 | 0 | ok |
| H2 lower | 1.44809 | 1.44809 | 4.0e-15 | ok |
| H2 upper | 16.46 | 16.46 | 4.3e-14 | ok |

| Profile likelihood interval, ML fit | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 estimate | 0.238566 | 0.238566 | 3.1e-16 | ok |
| tau2 lower | 0.0265565 | 0.0265565 | 7.6e-17 | ok |
| tau2 upper | 1.13075 | 1.13075 | 3.6e-15 | ok |
| tau lower | 0.162962 | 0.162962 | 4.2e-16 | ok |
| tau upper | 1.06337 | 1.06337 | 4.2e-15 | ok |
| I2 lower (%) | 21.778 | 21.778 | 7.1e-15 | ok |
| I2 upper (%) | 92.2206 | 92.2206 | 2.8e-14 | ok |
| H2 lower | 1.27841 | 1.27841 | 2.7e-15 | ok |
| H2 upper | 12.8545 | 12.8545 | 5.3e-14 | ok |

| Q-profile interval, DL fit | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 estimate | 0.229699 | 0.229699 | 0 | ok |
| tau2 lower | 0.0723132 | 0.0723132 | 9.7e-17 | ok |
| tau2 upper | 2.20273 | 2.20273 | 2.7e-15 | ok |
| tau lower | 0.268911 | 0.268911 | 2.8e-16 | ok |
| tau upper | 1.48416 | 1.48416 | 2.2e-15 | ok |
| I2 lower (%) | 43.1209 | 43.1209 | 2.8e-14 | ok |
| I2 upper (%) | 95.8494 | 95.8494 | 1.4e-14 | ok |
| H2 lower | 1.75812 | 1.75812 | 2.2e-16 | ok |
| H2 upper | 24.0929 | 24.0929 | 1.4e-14 | ok |

| rma.mv: profile likelihood interval for sigma2 (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma2 estimate | 0.300794 | 0.300794 | 1.4e-11 | ok |
| sigma2 lower | 0.042741 | 0.042741 | 3.2e-14 | ok |
| sigma2 upper | 1.47467 | 1.47467 | 0 | ok |
| sigma lower | 0.206739 | 0.206739 | 7.7e-14 | ok |
| sigma upper | 1.21436 | 1.21436 | 2.4e-15 | ok |
| sigma2 from the fit | 0.300794 | 0.300794 | 1.4e-11 | ok |

### Profile of the log-likelihood

| Grid of tau2 values used | Python | R | Python minus R | Check |
|---|---|---|---|---|
| First grid value | 0.05 | 0.05 | 0 | ok |
| Last grid value | 2 | 2 | 0 | ok |

| Profile of the REML log-likelihood (rma) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau2 = 0.0500 | -10.697 | -10.697 | 3.9e-14 | ok |
| tau2 = 0.2273 | -9.04629 | -9.04629 | 1.8e-15 | ok |
| tau2 = 0.4045 | -9.05599 | -9.05599 | 0 | ok |
| tau2 = 0.5818 | -9.32603 | -9.32603 | 1.8e-15 | ok |
| tau2 = 0.7591 | -9.65314 | -9.65314 | 3.6e-15 | ok |
| tau2 = 0.9364 | -9.98525 | -9.98525 | 1.8e-15 | ok |
| tau2 = 1.1136 | -10.3062 | -10.3062 | 2.1e-14 | ok |
| tau2 = 1.2909 | -10.6112 | -10.6112 | 5.3e-15 | ok |
| tau2 = 1.4682 | -10.8991 | -10.8991 | 3.6e-14 | ok |
| tau2 = 1.6455 | -11.1706 | -11.1706 | 5.3e-15 | ok |
| tau2 = 1.8227 | -11.4268 | -11.4268 | 2.1e-14 | ok |
| tau2 = 2.0000 | -11.6688 | -11.6688 | 8.9e-15 | ok |

| Profile of the REML log-likelihood (rma.mv) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma2 = 0.0500 | -10.697 | -10.697 | 4.1e-14 | ok |
| sigma2 = 0.2273 | -9.04629 | -9.04629 | 1.8e-15 | ok |
| sigma2 = 0.4045 | -9.05599 | -9.05599 | 0 | ok |
| sigma2 = 0.5818 | -9.32603 | -9.32603 | 1.8e-15 | ok |
| sigma2 = 0.7591 | -9.65314 | -9.65314 | 3.6e-15 | ok |
| sigma2 = 0.9364 | -9.98525 | -9.98525 | 1.8e-15 | ok |
| sigma2 = 1.1136 | -10.3062 | -10.3062 | 2.1e-14 | ok |
| sigma2 = 1.2909 | -10.6112 | -10.6112 | 5.3e-15 | ok |
| sigma2 = 1.4682 | -10.8991 | -10.8991 | 3.6e-14 | ok |
| sigma2 = 1.6455 | -11.1706 | -11.1706 | 5.3e-15 | ok |
| sigma2 = 1.8227 | -11.4268 | -11.4268 | 2.1e-14 | ok |
| sigma2 = 2.0000 | -11.6688 | -11.6688 | 8.9e-15 | ok |

### Parametric bootstrap

| Parametric bootstrap of tau2 (DL, 500 replicates) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean of tau2* | 0.239214 | 0.239214 | 2.2e-16 | ok |
| 2.5th percentile | 0 | 0 | 0 | ok |
| 97.5th percentile | 0.712662 | 0.712662 | 7.8e-16 | ok |
| Share of replicates with tau2* = 0 | 0.042 | 0.042 | 0 | ok |
| Standard deviation of tau2* | 0.207068 | 0.207068 | 2.2e-16 | ok |
| Number of replicates | 500 | 500 | 0 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R profile plot](../../analyses/viechtbauer2007a_files/profile-R.png)

## Summary of the check

The tables above set Python beside R for 82 quantities. The largest absolute difference from R is 1.4e-11 (row: sigma2 estimate); no quantity differs by more than 1e-6.
The tolerance for the check column is 1e-6. The intervals, the profile and the bootstrap rest on
optimisers or root finders (the Q-profile and profile likelihood limits are found by a numerical search), so they agree less tightly than closed-form quantities. Within R itself,
`rma` and `rma.mv` give tau2 values that differ in the sixth decimal for the same model (0.3007958 and 0.3007942), because they use different optimisers.
Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
