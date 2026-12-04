# BCG vaccine trials: a random-effects model and meta-regression on latitude and year

## Description

**The question.** Thirteen trials compared tuberculosis cases among vaccinated children with cases among unvaccinated controls (the data set `dat.bcg`, which ships with the R package and with both translations). Does the vaccine lower the risk of tuberculosis on average? Do the trials agree with each other? If not, does the distance of the trial site from the equator, or the year of the trial, explain why?

The outcome is the log risk ratio, where a negative value means fewer cases among the vaccinated. We fit three models, all with the `rma.uni` family of functions:

1. a random-effects model with no moderators (REML estimate of the between-trial variance, tau^2);
2. a mixed-effects meta-regression with absolute latitude (`ablat`) as the one moderator;
3. a mixed-effects meta-regression with latitude and publication year (`year`) together.

The results come from R metafor 5.3-4, the Python version and the Julia version. Every number in the tables below was produced by running the same calls as the three snippets shown on this page.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the effect sizes.** `escalc` turns the four cell counts of each trial (vaccinated and control, with and without tuberculosis) into a log risk ratio `yi` and its sampling variance `vi`.

**Step 2. Fit the random-effects model.** With no moderators the model estimates one average log risk ratio and one tau^2.

**Step 3. Add moderators.** Giving `mods` turns the model into a meta-regression. The coefficient on latitude is the change in the log risk ratio for each extra degree of latitude. Note that `year` is on its raw scale (about 1900 to 1980), so the intercept of the third model is the predicted effect at latitude 0 in year 0, which has no real meaning. The slopes are what matter; centring `year` would give a useful intercept without changing the slopes.

**Step 4. Predict.** `predict` with new values of latitude gives the model's average effect at those latitudes, a confidence interval for that average, and a prediction interval for the effect in a new trial.

### R

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

res0 <- rma(yi, vi, data = dat, method = "REML")                  # no moderators
res1 <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")  # latitude
res2 <- rma(yi, vi, mods = ~ ablat + year, data = dat, method = "REML")

pr <- predict(res1, newmods = c(20, 35, 50))

cat("re estimate", res0$beta, "\n")
cat("re tau2", res0$tau2, "\n")
cat("re I2", res0$I2, "\n")
cat("lat estimate", res1$beta, "\n")
cat("lat se", res1$se, "\n")
cat("lat QM", res1$QM, "\n")
cat("latyear estimate", res2$beta, "\n")
cat("pred estimate", pr$pred, "\n")
cat("pred pi.lb", pr$pi.lb, "\n")
cat("pred pi.ub", pr$pi.ub, "\n")
```

### Python

```python
import numpy as np
import metafor as m

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
ablat, year = np.asarray(d["ablat"], float), np.asarray(d["year"], float)

res0 = m.rma(yi, vi, method="REML")                                # no moderators
res1 = m.rma(yi, vi, mods=ablat, method="REML")                    # latitude
res2 = m.rma(yi, vi, mods=np.column_stack([ablat, year]), method="REML")

pr = m.predict(res1, newmods=np.array([[20.0], [35.0], [50.0]]))

print("re estimate", res0.beta)
print("re tau2", res0.tau2)
print("re I2", res0.I2)
print("lat estimate", res1.beta)
print("lat se", res1.se)
print("lat QM", res1.QM)
print("latyear estimate", res2.beta)
print("pred estimate", pr.pred)
print("pred pi.lb", pr.pi_lb)
print("pred pi.ub", pr.pi_ub)
```

### Julia

```julia
using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
yi, vi = dat.yi, dat.vi

res0 = rma(yi, vi; method = "REML")                                          # no moderators
res1 = rma(yi, vi; mods = reshape(Float64.(d.ablat), :, 1), method = "REML") # latitude
res2 = rma(yi, vi; mods = hcat(Float64.(d.ablat), Float64.(d.year)), method = "REML")

pr = predict(res1; newmods = reshape([20.0, 35.0, 50.0], :, 1))

println("re estimate ", res0.beta)
println("re tau2 ", res0.tau2)
println("re I2 ", res0.I2)
println("lat estimate ", res1.beta)
println("lat se ", res1.se)
println("lat QM ", res1.QM)
println("latyear estimate ", res2.beta)
println("pred estimate ", pr.pred)
println("pred pi.lb ", pr.pi_lb)
println("pred pi.ub ", pr.pi_ub)
```

Each snippet loads the data, computes the effect sizes, fits the models and prints the headline numbers, so it can be pasted into a fresh session and run as it is.

## Results

### Random-effects model (k = 13)

| Random-effects model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept (log risk ratio) | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| standard error | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| z value | -3.97445 | -3.97445 | -3.97445 | 4.4e-15 | ok |
| p value | 7.05427e-05 | 7.05427e-05 | 7.05427e-05 | 2.2e-19 | ok |
| CI lower | -1.0669 | -1.0669 | -1.0669 | 3.8e-15 | ok |
| CI upper | -0.362167 | -0.362167 | -0.362167 | 1.3e-15 | ok |
| tau^2 | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| standard error of tau^2 | 0.166426 | 0.166426 | 0.166426 | 1.7e-16 | ok |
| I^2 (%) | 92.2214 | 92.2214 | 92.2214 | 2.8e-14 | ok |
| H^2 | 12.8558 | 12.8558 | 12.8558 | 4.3e-14 | ok |
| Q (df = 12) | 152.233 | 152.233 | 152.233 | 2.8e-13 | ok |
| p value of Q | 1.99676e-26 | 1.99676e-26 | 1.99676e-26 | 2.5e-40 | ok |

### Meta-regression on latitude

| Latitude model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.251464 | 0.251464 | 0.251464 | 3.2e-15 | ok |
| Slope of latitude | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| standard error of intercept | 0.249104 | 0.249104 | 0.249104 | 3.3e-16 | ok |
| standard error of slope | 0.00719555 | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| z value of slope | -4.04439 | -4.04439 | -4.04439 | 1.1e-14 | ok |
| p value of slope | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.7e-18 | ok |
| CI lower of slope | -0.0432047 | -0.0432047 | -0.0432047 | 9.7e-17 | ok |
| CI upper of slope | -0.0149986 | -0.0149986 | -0.0149986 | 2.3e-17 | ok |
| tau^2 (residual) | 0.0763547 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| I^2 (%) (residual) | 68.3931 | 68.3931 | 68.3931 | 4.3e-14 | ok |
| H^2 | 3.16387 | 3.16387 | 3.16387 | 4.4e-15 | ok |
| Q (df = 11) | 30.7331 | 30.7331 | 30.7331 | 1.7e-13 | ok |
| p value of Q | 0.00121429 | 0.00121429 | 0.00121429 | 5.3e-17 | ok |
| QM (df = 1) | 16.3571 | 16.3571 | 16.3571 | 5.3e-14 | ok |
| p value of QM | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.4e-18 | ok |
| R^2 (%) | 75.6245 | 75.6245 | 75.6245 | 1.4e-14 | ok |

### Meta-regression on latitude and year

| Latitude and year model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | -3.54551 | -3.54551 | -3.54551 | 4.8e-11 | ok |
| Slope of latitude | -0.0280113 | -0.0280113 | -0.0280113 | 1.4e-14 | ok |
| Slope of year | 0.00190756 | 0.00190756 | 0.00190756 | 2.6e-14 | ok |
| standard error of intercept | 29.0959 | 29.0959 | 29.0959 | 4.5e-11 | ok |
| standard error of latitude slope | 0.010234 | 0.010234 | 0.010234 | 1.7e-14 | ok |
| standard error of year slope | 0.0146838 | 0.0146838 | 0.0146838 | 2.3e-14 | ok |
| p value of latitude slope | 0.00619893 | 0.00619893 | 0.00619893 | 1.1e-13 | ok |
| p value of year slope | 0.896639 | 0.896639 | 0.896639 | 1.3e-12 | ok |
| tau^2 (residual) | 0.110787 | 0.110787 | 0.110787 | 4.6e-13 | ok |
| I^2 (%) (residual) | 71.9778 | 71.9778 | 71.9778 | 2.5e-10 | ok |
| Q (df = 10) | 28.3251 | 28.3251 | 28.3251 | 8.3e-10 | ok |
| QM (df = 2) | 12.2043 | 12.2043 | 12.2043 | 4.0e-11 | ok |
| p value of QM | 0.00223811 | 0.00223811 | 0.00223811 | 4.4e-14 | ok |
| R^2 (%) | 64.6322 | 64.6322 | 64.6322 | 1.5e-10 | ok |

### Predicted log risk ratio at three latitudes (latitude model)

| Prediction from the latitude model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Latitude 20: predicted log risk ratio | -0.330569 | -0.330569 | -0.330569 | 9.4e-16 | ok |
| Latitude 20: CI lower | -0.59317 | -0.59317 | -0.59317 | 7.8e-16 | ok |
| Latitude 20: CI upper | -0.0679681 | -0.0679681 | -0.0679681 | 1.6e-15 | ok |
| Latitude 20: prediction interval lower | -0.93246 | -0.93246 | -0.93246 | 8.9e-16 | ok |
| Latitude 20: prediction interval upper | 0.271322 | 0.271322 | 0.271322 | 3.0e-15 | ok |
| Latitude 35: predicted log risk ratio | -0.767094 | -0.767094 | -0.767094 | 1.2e-15 | ok |
| Latitude 35: CI lower | -0.982313 | -0.982313 | -0.982313 | 8.9e-16 | ok |
| Latitude 35: CI upper | -0.551875 | -0.551875 | -0.551875 | 7.8e-16 | ok |
| Latitude 35: prediction interval lower | -1.34987 | -1.34987 | -1.34987 | 5.3e-15 | ok |
| Latitude 35: prediction interval upper | -0.184314 | -0.184314 | -0.184314 | 1.7e-15 | ok |
| Latitude 50: predicted log risk ratio | -1.20362 | -1.20362 | -1.20362 | 3.8e-15 | ok |
| Latitude 50: CI lower | -1.54004 | -1.54004 | -1.54004 | 5.6e-15 | ok |
| Latitude 50: CI upper | -0.867193 | -0.867193 | -0.867193 | 1.0e-15 | ok |
| Latitude 50: prediction interval lower | -1.84119 | -1.84119 | -1.84119 | 4.7e-15 | ok |
| Latitude 50: prediction interval upper | -0.566049 | -0.566049 | -0.566049 | 6.7e-16 | ok |

## Compared with R

Across every number saved for this page (87 values, including the ones not shown above), the largest absolute difference from R is 8.3e-10 in the Python and Julia versions taken together. No value differs from R by more than 1e-6. The "Check" column in each table marks any single row over 1e-6 (0 rows flagged out of the rows shown). The slightly larger differences (around 1e-10) in the latitude-and-year model come from the numerical search for tau^2 stopping at a slightly different point; they are far below anything that matters.

## How to read it

- **Average effect.** The pooled log risk ratio is -0.715, which is a risk ratio of 0.49: on average the vaccinated group had about 51% fewer cases. The confidence interval excludes zero (p = 7.1e-05).
- **The trials disagree.** tau^2 is 0.31 and I^2 is 92%: nearly all of the variation between trials is real differences in effect, not sampling noise. The Q test (QE = 152.2, 12 degrees of freedom) agrees. A single average hides this, which is why we look for moderators.
- **Latitude explains much of it.** The slope of latitude is -0.0291 per degree (p = 5.2e-05). Each extra 10 degrees of latitude lowers the log risk ratio by about 0.29, so the vaccine works better in trials farther from the equator. The residual tau^2 drops from 0.31 to 0.076, and R^2 is 76%: latitude accounts for about three quarters of the between-trial variance. Some heterogeneity remains (QE = 30.7, p = 0.0012).
- **Year adds little.** With latitude already in the model, the year slope is 0.0019 with a p value of 0.90; the confidence interval spans zero by a wide margin, and R^2 does not rise (it is 65%, lower than 76%). With only 13 trials, a model with two moderators is also fragile, so we would not claim anything about year from these data.
- **Predictions.** At latitude 20 the model expects a log risk ratio of -0.33 (risk ratio 0.72); at latitude 50 it expects -1.20 (risk ratio 0.30). The prediction interval at latitude 20 runs from -0.93 to 0.27, so a new trial there could still show no benefit, while at latitude 50 the whole interval is below zero.
- **Caution.** Latitude is a property of the trial site, not of the children, and it is tangled up with other differences between sites. The slope describes a pattern across trials; it does not prove that latitude itself changes how well the vaccine works.

