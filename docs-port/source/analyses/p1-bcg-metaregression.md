# BCG vaccine trials: a random-effects model and meta-regression on latitude and year

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / BCG vaccine trials: a random-effects model and meta-regression on latitude and year</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1995).

Checked against R <code>metafor</code> 5.3-4: 57 values, largest difference 8.3e-10. [Details](../r-check/analyses/p1-bcg-metaregression.md)

## Description

Does the vaccine lower the risk of tuberculosis on average? Do the trials agree with each other? If not, does the distance of the trial site from the equator, or the year of the trial, explain why?

The outcome is the log risk ratio, where a negative value means fewer cases among the vaccinated. We fit three models, all with the `rma.uni` family of functions:

## Code

**Step 1. Compute the effect sizes.** `escalc` turns the four cell counts of each trial (vaccinated and control, with and without tuberculosis) into a log risk ratio `yi` and its sampling variance `vi`.

**Step 2. Fit the random-effects model.** With no moderators the model estimates one average log risk ratio and one tau^2.

**Step 3. Add moderators.** Giving `mods` turns the model into a meta-regression. The coefficient on latitude is the change in the log risk ratio for each extra degree of latitude. Note that `year` is on its raw scale (about 1900 to 1980), so the intercept of the third model is the predicted effect at latitude 0 in year 0, which has no real meaning. The slopes are what matter; centring `year` would give a useful intercept without changing the slopes.

**Step 4. Predict.** `predict` with new values of latitude gives the model's average effect at those latitudes, a confidence interval for that average, and a prediction interval for the effect in a new trial.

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

Each snippet loads the data, computes the effect sizes, fits the models and prints the headline numbers, so it can be pasted into a fresh session and run as it is.

## Output

What the code above prints:

```text
re estimate [-0.71453235]
re tau2 0.3132433259808948
re I2 92.22138607496557
lat estimate [ 0.25146429 -0.02910166]
lat se [0.24910367 0.00719555]
lat QM 16.35712557215937
latyear estimate [-3.54550508e+00 -2.80112752e-02  1.90755660e-03]
pred estimate [-0.33056892 -0.76709384 -1.20361875]
pred pi.lb [-0.9324598  -1.34987392 -1.8411888 ]
pred pi.ub [ 0.27132195 -0.18431375 -0.56604871]
```

## Results

### Random-effects model (k = 13)

| Random-effects model | Python |
|---|---|
| Intercept (log risk ratio) | -0.714532 |
| standard error | 0.179782 |
| z value | -3.97445 |
| p value | 7.05427e-05 |
| CI lower | -1.0669 |
| CI upper | -0.362167 |
| tau^2 | 0.313243 |
| standard error of tau^2 | 0.166426 |
| I^2 (%) | 92.2214 |
| H^2 | 12.8558 |
| Q (df = 12) | 152.233 |
| p value of Q | 1.99676e-26 |

### Meta-regression on latitude

| Latitude model | Python |
|---|---|
| Intercept | 0.251464 |
| Slope of latitude | -0.0291017 |
| standard error of intercept | 0.249104 |
| standard error of slope | 0.00719555 |
| z value of slope | -4.04439 |
| p value of slope | 5.24586e-05 |
| CI lower of slope | -0.0432047 |
| CI upper of slope | -0.0149986 |
| tau^2 (residual) | 0.0763547 |
| I^2 (%) (residual) | 68.3931 |
| H^2 | 3.16387 |
| Q (df = 11) | 30.7331 |
| p value of Q | 0.00121429 |
| QM (df = 1) | 16.3571 |
| p value of QM | 5.24586e-05 |
| R^2 (%) | 75.6245 |

### Meta-regression on latitude and year

| Latitude and year model | Python |
|---|---|
| Intercept | -3.54551 |
| Slope of latitude | -0.0280113 |
| Slope of year | 0.00190756 |
| standard error of intercept | 29.0959 |
| standard error of latitude slope | 0.010234 |
| standard error of year slope | 0.0146838 |
| p value of latitude slope | 0.00619893 |
| p value of year slope | 0.896639 |
| tau^2 (residual) | 0.110787 |
| I^2 (%) (residual) | 71.9778 |
| Q (df = 10) | 28.3251 |
| QM (df = 2) | 12.2043 |
| p value of QM | 0.00223811 |
| R^2 (%) | 64.6322 |

### Predicted log risk ratio at three latitudes (latitude model)

| Prediction from the latitude model | Python |
|---|---|
| Latitude 20: predicted log risk ratio | -0.330569 |
| Latitude 20: CI lower | -0.59317 |
| Latitude 20: CI upper | -0.0679681 |
| Latitude 20: prediction interval lower | -0.93246 |
| Latitude 20: prediction interval upper | 0.271322 |
| Latitude 35: predicted log risk ratio | -0.767094 |
| Latitude 35: CI lower | -0.982313 |
| Latitude 35: CI upper | -0.551875 |
| Latitude 35: prediction interval lower | -1.34987 |
| Latitude 35: prediction interval upper | -0.184314 |
| Latitude 50: predicted log risk ratio | -1.20362 |
| Latitude 50: CI lower | -1.54004 |
| Latitude 50: CI upper | -0.867193 |
| Latitude 50: prediction interval lower | -1.84119 |
| Latitude 50: prediction interval upper | -0.566049 |

## How to read this

The pooled log risk ratio is -0.715, which is a risk ratio of 0.49: on average the vaccinated group had about 51% fewer cases. The confidence interval excludes zero (p = 7.1e-05). tau^2 is 0.31 and I^2 is 92%: nearly all of the variation between trials is real differences in effect, not sampling noise. A single average hides this, which is why we look for moderators. The slope of latitude is -0.0291 per degree (p = 5.2e-05). Each extra 10 degrees of latitude lowers the log risk ratio by about 0.29, so the vaccine works better in trials farther from the equator. Some heterogeneity remains (QE = 30.7, p = 0.0012).

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1995).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
