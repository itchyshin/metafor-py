# Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals

## Description

Thirteen trials of the BCG vaccine against tuberculosis do not all find the same effect. A meta-analysis has to say how much they differ,
how sure we are about that amount, and what it means for the next trial. These are different questions and they have different statistics:

- **Q** tests whether the trials differ more than sampling error alone would produce.
- **tau^2** is the variance of the true effects among the trials, in squared units of the effect size; its square root **tau** is their standard deviation, in the units of the effect size.
- **I^2** and **H^2** compare that variation with the sampling variation of a typical trial. They have no unit and are easy to quote,
  but each one is a function of tau^2 and of the size of the trials.
- **Confidence intervals** for tau^2, tau, I^2 and H^2 show how little a set of 13 trials can say about the amount of heterogeneity.
- A **prediction interval** turns the heterogeneity into a statement about where the true effect of a new trial is likely to lie.

The page fits the random-effects model to the log risk ratios of `dat.bcg` (in R it comes with the metadat package, which metafor loads; the Python and Julia packages include it), reads off each statistic,
computes two kinds of confidence interval for tau^2 (Q-profile and profile likelihood), builds the prediction interval, and finally asks how much
heterogeneity is left once latitude is used as a moderator. Python and Julia can do every step shown; nothing was left out.

Versions: R metafor 5.3-4, Python metafor 5.3.4.dev0, Julia Metafor 0.1.0 (development versions of both translations).

## Steps

1. Compute the log risk ratio and its sampling variance of each trial with `escalc`.
2. Fit the equal-effects model (`method = "EE"`). Its heterogeneity statistic Q, with k - 1 = 12 degrees of freedom, is the test for heterogeneity.
3. Fit the random-effects model with REML, the default estimator of tau^2, and read tau^2, tau, I^2 and H^2. Fit three other estimators
   (DerSimonian-Laird, maximum likelihood, Paule-Mandel) to see how much the estimator matters.
4. Call `confint` for the confidence intervals. The default is the Q-profile method; `type = "PL"` gives the profile-likelihood interval.
   The interval for I^2 and H^2 comes from the interval for tau^2 by the same formulas that turn tau^2 into I^2 and H^2.
5. Compute I^2 once by hand, from tau^2 and the typical sampling variance, to see what it measures.
6. Call `predict` for the prediction interval of a new trial.
7. Add latitude as a moderator and repeat: residual heterogeneity, R^2 and prediction intervals at three latitudes.

### R

```r
# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
library(metafor)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee <- rma(yi, vi, data = dat, method = "EE")
ee

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res <- rma(yi, vi, data = dat, method = "REML")
res

# other estimators of tau^2, for comparison
dl <- rma(yi, vi, data = dat, method = "DL")
ml <- rma(yi, vi, data = dat, method = "ML")
pm <- rma(yi, vi, data = dat, method = "PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp <- confint(res)
ci_pl <- confint(res, type = "PL")
ci_qp
ci_pl

# I^2 by hand: tau^2 against the typical sampling variance
wi <- 1 / dat$vi
vt <- (res$k - 1) * sum(wi) / (sum(wi)^2 - sum(wi^2))
100 * res$tau2 / (res$tau2 + vt)

# 95% prediction interval for the true effect in a new trial
pred <- predict(res)
pred

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")
rg
confint(rg)
pred_lat <- predict(rg, newmods = c(20, 35, 50))
pred_lat
```

### Python

```python
# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
import numpy as np
import metafor as mf

d = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee = mf.rma_uni(yi, vi, method="EE")
print(ee)

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res = mf.rma_uni(yi, vi, method="REML")
print(res)

# other estimators of tau^2, for comparison
dl = mf.rma_uni(yi, vi, method="DL")
ml = mf.rma_uni(yi, vi, method="ML")
pm = mf.rma_uni(yi, vi, method="PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp = mf.confint(res)
ci_pl = mf.confint(res, type="PL")
print(ci_qp)
print(ci_pl)

# I^2 by hand: tau^2 against the typical sampling variance
wi = 1 / vi
vt = (res.k - 1) * wi.sum() / (wi.sum() ** 2 - (wi ** 2).sum())
print(100 * res.tau2 / (res.tau2 + vt))

# 95% prediction interval for the true effect in a new trial
pred = mf.predict(res)
print(pred)

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg = mf.rma_uni(yi, vi, mods=np.asarray(d["ablat"], float), method="REML")
print(rg)
print(mf.confint(rg))
pred_lat = mf.predict(rg, newmods=np.array([20.0, 35.0, 50.0]).reshape(-1, 1))
print(pred_lat)
```

### Julia

```julia
# Heterogeneity in 13 BCG vaccine trials: Q, tau^2, I^2, H^2, intervals
using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
yi, vi = dat.yi, dat.vi

# Q test: fit the equal-effects model; Q(df = 12) is printed with its p-value
ee = rma_uni(yi, vi; method = "EE")
display(ee)

# tau^2, I^2 and H^2 from a random-effects model, here with REML
res = rma_uni(yi, vi; method = "REML")
display(res)

# other estimators of tau^2, for comparison
dl = rma_uni(yi, vi; method = "DL")
ml = rma_uni(yi, vi; method = "ML")
pm = rma_uni(yi, vi; method = "PM")

# 95% confidence intervals for tau^2, tau, I^2 and H^2: Q-profile (default) and profile likelihood
ci_qp = confint(res)
ci_pl = confint(res; type = "PL")
display(ci_qp)
display(ci_pl)

# I^2 by hand: tau^2 against the typical sampling variance
wi = 1 ./ vi
vt = (res.k - 1) * sum(wi) / (sum(wi)^2 - sum(wi .^ 2))
println(100 * res.tau2 / (res.tau2 + vt))

# 95% prediction interval for the true effect in a new trial
pred = predict(res)
display(pred)

# heterogeneity left over after latitude (a moderator), and predictions at three latitudes
rg = rma_uni(yi, vi; mods = reshape(Float64.(d.ablat), :, 1), method = "REML")
display(rg)
display(confint(rg))
pred_lat = predict(rg; newmods = reshape([20.0, 35.0, 50.0], :, 1))
display(pred_lat)
```

These snippets run on their own once the package is installed (in Python and Julia, with the package on the path). The scripts that
produced the saved results (`heterogeneity.R`, `heterogeneity.py`, `heterogeneity.jl`) fit the same models and additionally write the numbers
to a results file; they also compute the prediction interval by hand, which needs a normal quantile (`scipy` in Python, `Distributions` in Julia).

## Results

Effects are log risk ratios (negative means fewer cases among the vaccinated). The summary table shows the R 5.3-4 values; the tables after
it set R, Python and Julia side by side.

| Statistic | Estimate | 95% interval (Q-profile for tau^2, tau, I^2, H^2; see the tag otherwise) | 95% interval (profile likelihood) | What it says |
|---|---|---|---|---|
| Q (df = 12) | 152.23 (p < 0.0001) | | | The trials differ by more than chance. |
| tau^2 | 0.3132 | 0.1197 to 1.1115 | 0.1152 to 0.9647 | Variance of the true log risk ratios. |
| tau | 0.5597 | 0.3460 to 1.0543 | 0.3395 to 0.9822 | Standard deviation of the true log risk ratios. |
| I^2 | 92.2% | 81.9% to 97.7% | 81.3% to 97.3% | Estimated share of the total variance (tau^2 plus a typical trial's sampling variance) that is true variation. |
| H^2 | 12.86 | 5.53 to 43.07 | 5.36 to 37.51 | Total variability divided by sampling variability. |
| Pooled log risk ratio | -0.7145 | -1.0669 to -0.3622 (Wald-type confidence interval) | | Average true effect. |
| Prediction interval | | -1.8667 to 0.4376 (normal-based prediction interval) | | Where a new trial's true effect is likely to be. |

### Q test

| Q test (equal-effects model) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Q | 152.233 | 152.233 | 152.233 | 2.8e-13 | ok |
| Degrees of freedom | 12 | 12 | 12 | 0 | ok |
| p value | 1.99676e-26 | 1.99676e-26 | 1.99676e-26 | 2.5e-40 | ok |

### Four estimators of tau^2

| Estimators of tau^2 | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DerSimonian-Laird: tau^2 | 0.30876 | 0.30876 | 0.30876 | 1.7e-16 | ok |
| DerSimonian-Laird: tau | 0.555662 | 0.555662 | 0.555662 | 3.3e-16 | ok |
| DerSimonian-Laird: I^2 (%) | 92.1173 | 92.1173 | 92.1173 | 5.7e-14 | ok |
| DerSimonian-Laird: H^2 | 12.6861 | 12.6861 | 12.6861 | 4.1e-14 | ok |
| DerSimonian-Laird: standard error of tau^2 | 0.22987 | 0.22987 | 0.22987 | 2.2e-16 | ok |
| DerSimonian-Laird: pooled log risk ratio | -0.714117 | -0.714117 | -0.714117 | 2.2e-16 | ok |
| DerSimonian-Laird: standard error of the pooled log risk ratio | 0.178742 | 0.178742 | 0.178742 | 1.1e-16 | ok |
| REML: tau^2 | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| REML: tau | 0.559681 | 0.559681 | 0.559681 | 3.3e-16 | ok |
| REML: I^2 (%) | 92.2214 | 92.2214 | 92.2214 | 2.8e-14 | ok |
| REML: H^2 | 12.8558 | 12.8558 | 12.8558 | 4.3e-14 | ok |
| REML: standard error of tau^2 | 0.166426 | 0.166426 | 0.166426 | 1.7e-16 | ok |
| REML: pooled log risk ratio | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| REML: standard error of the pooled log risk ratio | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| ML: tau^2 | 0.280028 | 0.280028 | 0.280028 | 0 | ok |
| ML: tau | 0.529177 | 0.529177 | 0.529177 | 3.3e-16 | ok |
| ML: I^2 (%) | 91.3783 | 91.3783 | 91.3783 | 2.8e-14 | ok |
| ML: H^2 | 11.5986 | 11.5986 | 11.5986 | 1.6e-14 | ok |
| ML: standard error of tau^2 | 0.144252 | 0.144252 | 0.144252 | 2.5e-16 | ok |
| ML: pooled log risk ratio | -0.711199 | -0.711199 | -0.711199 | 4.4e-16 | ok |
| ML: standard error of the pooled log risk ratio | 0.171897 | 0.171897 | 0.171897 | 4.4e-16 | ok |
| Paule-Mandel: tau^2 | 0.318094 | 0.318094 | 0.318094 | 2.2e-16 | ok |
| Paule-Mandel: tau | 0.563998 | 0.563998 | 0.563998 | 4.4e-16 | ok |
| Paule-Mandel: I^2 (%) | 92.3309 | 92.3309 | 92.3309 | 1.4e-14 | ok |
| Paule-Mandel: H^2 | 13.0393 | 13.0393 | 13.0393 | 4.8e-14 | ok |
| Paule-Mandel: standard error of tau^2 | 0.173674 | 0.173674 | 0.173674 | 1.7e-16 | ok |
| Paule-Mandel: pooled log risk ratio | -0.71497 | -0.71497 | -0.71497 | 1.1e-16 | ok |
| Paule-Mandel: standard error of the pooled log risk ratio | 0.180898 | 0.180898 | 0.180898 | 4.7e-16 | ok |

### Confidence intervals for tau^2, tau, I^2 and H^2

| Confidence intervals (REML fit; last eight rows from the DerSimonian-Laird fit) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Q-profile: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| Q-profile: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| Q-profile: tau lower | 0.34597 | 0.34597 | 0.34597 | 7.8e-16 | ok |
| Q-profile: tau upper | 1.05427 | 1.05427 | 1.05427 | 2.0e-15 | ok |
| Q-profile: I^2 (%) lower | 81.9177 | 81.9177 | 81.9177 | 8.5e-14 | ok |
| Q-profile: I^2 (%) upper | 97.6781 | 97.6781 | 97.6781 | 4.3e-14 | ok |
| Q-profile: H^2 lower | 5.53028 | 5.53028 | 5.53028 | 8.0e-15 | ok |
| Q-profile: H^2 upper | 43.068 | 43.068 | 43.068 | 1.4e-14 | ok |
| Profile likelihood: tau^2 lower | 0.115239 | 0.115239 | 0.115239 | 1.7e-16 | ok |
| Profile likelihood: tau^2 upper | 0.964666 | 0.964666 | 0.964666 | 1.2e-15 | ok |
| Profile likelihood: tau lower | 0.339469 | 0.339469 | 0.339469 | 3.3e-16 | ok |
| Profile likelihood: tau upper | 0.982174 | 0.982174 | 0.982174 | 1.1e-16 | ok |
| Profile likelihood: I^2 (%) lower | 81.3489 | 81.3489 | 81.3489 | 1.4e-14 | ok |
| Profile likelihood: I^2 (%) upper | 97.3341 | 97.3341 | 97.3341 | 2.8e-14 | ok |
| Profile likelihood: H^2 lower | 5.36163 | 5.36163 | 5.36163 | 8.9e-16 | ok |
| Profile likelihood: H^2 upper | 37.5111 | 37.5111 | 37.5111 | 2.1e-14 | ok |
| Q-profile, DerSimonian-Laird fit: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| Q-profile, DerSimonian-Laird fit: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| Q-profile, DerSimonian-Laird fit: tau lower | 0.34597 | 0.34597 | 0.34597 | 7.8e-16 | ok |
| Q-profile, DerSimonian-Laird fit: tau upper | 1.05427 | 1.05427 | 1.05427 | 2.0e-15 | ok |
| Q-profile, DerSimonian-Laird fit: I^2 (%) lower | 81.9177 | 81.9177 | 81.9177 | 8.5e-14 | ok |
| Q-profile, DerSimonian-Laird fit: I^2 (%) upper | 97.6781 | 97.6781 | 97.6781 | 4.3e-14 | ok |
| Q-profile, DerSimonian-Laird fit: H^2 lower | 5.53028 | 5.53028 | 5.53028 | 8.0e-15 | ok |
| Q-profile, DerSimonian-Laird fit: H^2 upper | 43.068 | 43.068 | 43.068 | 1.4e-14 | ok |

### I^2 by hand and the prediction interval

| I^2 and the prediction interval, REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Typical sampling variance | 0.0264212 | 0.0264212 | 0.0264212 | 3.5e-17 | ok |
| I^2 by hand (%) | 92.2214 | 92.2214 | 92.2214 | 4.3e-14 | ok |
| H^2 by hand | 12.8558 | 12.8558 | 12.8558 | 4.1e-14 | ok |
| Prediction interval by hand: lower | -1.86669 | -1.86669 | -1.86669 | 1.3e-15 | ok |
| Prediction interval by hand: upper | 0.437628 | 0.437628 | 0.437628 | 2.7e-15 | ok |
| predict: Pooled estimate | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| predict: Standard error | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| predict: Confidence interval lower | -1.0669 | -1.0669 | -1.0669 | 3.8e-15 | ok |
| predict: Confidence interval upper | -0.362167 | -0.362167 | -0.362167 | 1.3e-15 | ok |
| predict: Prediction interval lower | -1.86669 | -1.86669 | -1.86669 | 2.0e-15 | ok |
| predict: Prediction interval upper | 0.437628 | 0.437628 | 0.437628 | 2.6e-15 | ok |

### Heterogeneity left after latitude

| Latitude as a moderator, REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Residual Q (QE) | 30.7331 | 30.7331 | 30.7331 | 1.7e-13 | ok |
| Degrees of freedom | 11 | 11 | 11 | 0 | ok |
| p value of QE | 0.00121429 | 0.00121429 | 0.00121429 | 5.3e-17 | ok |
| Test of moderators (QM) | 16.3571 | 16.3571 | 16.3571 | 5.3e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.4e-18 | ok |
| tau^2 | 0.0763547 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| Standard error of tau^2 | 0.059051 | 0.059051 | 0.059051 | 2.1e-17 | ok |
| tau | 0.276324 | 0.276324 | 0.276324 | 4.4e-16 | ok |
| I^2 (%) | 68.3931 | 68.3931 | 68.3931 | 4.3e-14 | ok |
| H^2 | 3.16387 | 3.16387 | 3.16387 | 4.4e-15 | ok |
| R^2 (%) | 75.6245 | 75.6245 | 75.6245 | 1.4e-14 | ok |
| Q-profile tau^2 lower | 0.0166878 | 0.0166878 | 0.0166878 | 2.2e-16 | ok |
| Q-profile tau^2 upper | 0.784864 | 0.784864 | 0.784864 | 3.2e-15 | ok |
| Q-profile I^2 (%) lower | 32.108 | 32.108 | 32.108 | 3.6e-13 | ok |
| Q-profile I^2 (%) upper | 95.6976 | 95.6976 | 95.6976 | 4.3e-14 | ok |
| Latitude 20: confidence interval lower | -0.59317 | -0.59317 | -0.59317 | 7.8e-16 | ok |
| Latitude 20: confidence interval upper | -0.0679681 | -0.0679681 | -0.0679681 | 1.6e-15 | ok |
| Latitude 20: prediction interval lower | -0.93246 | -0.93246 | -0.93246 | 8.9e-16 | ok |
| Latitude 20: prediction interval upper | 0.271322 | 0.271322 | 0.271322 | 3.0e-15 | ok |
| Latitude 35: confidence interval lower | -0.982313 | -0.982313 | -0.982313 | 8.9e-16 | ok |
| Latitude 35: confidence interval upper | -0.551875 | -0.551875 | -0.551875 | 7.8e-16 | ok |
| Latitude 35: prediction interval lower | -1.34987 | -1.34987 | -1.34987 | 5.3e-15 | ok |
| Latitude 35: prediction interval upper | -0.184314 | -0.184314 | -0.184314 | 1.7e-15 | ok |
| Latitude 50: confidence interval lower | -1.54004 | -1.54004 | -1.54004 | 5.6e-15 | ok |
| Latitude 50: confidence interval upper | -0.867193 | -0.867193 | -0.867193 | 1.0e-15 | ok |
| Latitude 50: prediction interval lower | -1.84119 | -1.84119 | -1.84119 | 4.7e-15 | ok |
| Latitude 50: prediction interval upper | -0.566049 | -0.566049 | -0.566049 | 6.7e-16 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 93 quantities. The largest absolute difference from R
in any of them is 3.6e-13; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`. The largest difference per table:

| Table | Quantities | Largest difference from R | Check |
|---|---|---|---|
| Q test (equal-effects model) | 3 | 2.8e-13 | ok |
| Estimators of tau^2 | 28 | 5.7e-14 | ok |
| Confidence intervals (REML fit; last eight rows from the DerSimonian-Laird fit) | 24 | 8.5e-14 | ok |
| I^2 and the prediction interval, REML | 11 | 4.3e-14 | ok |
| Latitude as a moderator, REML | 27 | 3.6e-13 | ok |

For a very small value an absolute difference says little: the Q-test p value is about 2.0e-26, and its largest relative difference from R is 1e-14.

## How to read it

- **Q says that the trials differ, not by how much.** Q = 152.2 on 12 degrees of freedom, p < 0.0001, so chance alone does not explain the
  spread. Q is the same whichever estimator of tau^2 is used. It grows with the number of trials and with their size, so a significant Q in a large
  meta-analysis can describe a trivial spread, and a non-significant Q in a small one is weak evidence of homogeneity.
- **tau is the quantity to think in.** tau = 0.56 is a standard deviation on the log risk ratio scale. Taken at face value, true risk ratios
  vary by a factor of about 1.8 (that is exp(tau)) for a one-standard-deviation step either side of the average. Of the four
  statistics, only tau is in the units of the effect size; tau^2 is in squared units, and I^2 and H^2 have no unit.
- **I^2 is a ratio, not a measure of spread.** I^2 = 92.2% means that true variation makes up an estimated 92% of the total, where the total is tau^2 plus the
  sampling variance of a typical trial; the rest is sampling error. The typical sampling variance of a trial here is only 0.026, much smaller than tau^2 = 0.313, so almost all of the variability is
  true. If the same tau^2 were seen with smaller trials, I^2 would be lower; with larger ones, higher. The by-hand step shows the formula,
  I^2 = 100 x tau^2 / (tau^2 + typical sampling variance), and gives the same 92.22%. H^2 is the same information on another scale:
  H^2 = (tau^2 + typical sampling variance) / typical sampling variance = 12.86, so I^2 = 100 x (H^2 - 1) / H^2.
- **The estimator matters a little.** tau^2 is 0.309 (DerSimonian-Laird), 0.313 (REML), 0.280 (ML) and 0.318 (Paule-Mandel),
  so I^2 runs from 91.4% to 92.3%. The conclusion (large heterogeneity) is the same; the digits are not interchangeable between papers
  that used different estimators. The pooled estimate barely moves.
- **The confidence intervals are wide, and that is the finding.** With 13 trials the 95% Q-profile interval for tau^2 runs from 0.12 to 1.11,
  and the one for I^2 from 82% to 98%. A single I^2 quoted without an interval looks more certain than it is.
  The lower limit is far from zero, which agrees with the Q test.
- **Two kinds of interval.** The Q-profile interval inverts the Q statistic computed with weights that depend on tau^2. It does not depend on which estimator was used
  for tau^2: the DerSimonian-Laird fit gives the same limits (0.1197 to 1.1115), only the point estimate differs.
  The profile-likelihood interval uses the likelihood of the REML model and relies on large-sample theory. Here its upper limit is smaller
  (0.96 against 1.11). The Q-profile interval is the default in `confint` and the one usually preferred when the number of trials is small;
  the profile-likelihood interval is a useful second look. The profile curve itself can be drawn with `profile()`; that was not run here.
- **The confidence interval answers a different question from the prediction interval.** The pooled log risk ratio is -0.71 with confidence interval
  -1.07 to -0.36: the average effect is protective (risk ratio 0.49, interval 0.34 to 0.70). The prediction interval adds tau^2 and runs from
  -1.87 to 0.44 (risk ratio 0.15 to 1.55). It includes zero (a risk ratio of 1): a new trial, in a new setting, could show no benefit or even harm.
  This is the clearest way to communicate what heterogeneity of this size means. It assumes normally distributed true effects and treats tau^2 as
  known, so with 13 trials it is approximate; the page [Knapp-Hartung adjustment and prediction intervals](p4-knha-prediction.html) shows the version with a t distribution.
- **Heterogeneity can be explained, partly.** With latitude in the model, tau^2 falls from 0.313 to 0.076 (R^2 = 76%) and I^2 from 92% to 68%. The
  residual Q = 30.7 on 11 degrees of freedom is still significant (p = 0.0012), so heterogeneity remains, and its
  interval is still wide (0.017 to 0.785 for tau^2). Prediction intervals at fixed latitude are narrower: at latitude 35 it is
  -1.35 to -0.18, wholly below zero, and at latitude 50 it is -1.84 to -0.57, while at latitude 20 it is
  -0.93 to 0.27 and includes zero. Note that R^2 is itself imprecise with 13 trials, and that a moderator found in a meta-regression is an
  observational association across trials.
- **In a model with moderators the same labels mean residual heterogeneity.** tau^2, I^2 and H^2 then describe what is left after the moderators, and
  the Q statistic becomes the test for residual heterogeneity (QE).
- **Agreement across languages.** Every step ran in R, Python and Julia and gave the same numbers to rounding error, including the Q-profile and
  profile-likelihood limits, which are found by numerical search.
