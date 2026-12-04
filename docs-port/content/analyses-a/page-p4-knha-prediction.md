# Knapp-Hartung adjustment and prediction intervals

## Description

**The question.** With a small number of trials, the usual confidence interval for the pooled effect is too narrow: it treats the estimated tau^2 as if it were known and uses the normal distribution. The Knapp-Hartung adjustment (`test = "knha"` in `rma.uni`) rescales the standard error using the residual variability among trials and uses a t distribution with k - p degrees of freedom instead of the normal. A separate question is what to expect from a *new* trial. That is the job of the **prediction interval**, which is wider than the confidence interval because it adds the between-trial variance, tau^2.

We use the thirteen BCG vaccine trials (`dat.bcg`, log risk ratio) and ask:

1. How much does the Knapp-Hartung adjustment change the interval and the test, for the model with no moderators and for the model with latitude?
2. What is the prediction interval for a new trial, with and without the adjustment?
3. What does `test = "adhoc"` do? It applies the same adjustment but never lets it shrink the standard error below the usual one.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the log risk ratios** with `escalc`.

**Step 2. Fit the same model three times**, changing only `test`: `"z"` (the default), `"knha"` and `"adhoc"`. Do this once with no moderators and once with `mods` set to latitude. The method for tau^2 stays REML throughout, so tau^2 is the same in every fit and only the inference changes.

**Step 3. Call `predict`.** Without new moderator values it gives the interval for the average effect; with `newmods` it gives the interval at chosen latitudes. In each case it returns the confidence interval and the prediction interval.

### R

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

for (tst in c("z", "knha", "adhoc")) {
  res <- rma(yi, vi, data = dat, method = "REML", test = tst)                  # random effects
  rg  <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML", test = tst)  # latitude
  p1  <- predict(res)
  p2  <- predict(rg, newmods = c(20, 35, 50))
  cat("re", tst, "ci.lb", res$ci.lb, "\n")
  cat("re", tst, "ci.ub", res$ci.ub, "\n")
  cat("re", tst, "pi.lb", p1$pi.lb, "\n")
  cat("re", tst, "pi.ub", p1$pi.ub, "\n")
  cat("lat", tst, "ci.lb", rg$ci.lb, "\n")
  cat("lat", tst, "ci.ub", rg$ci.ub, "\n")
  cat("lat", tst, "pred.pi.lb", p2$pi.lb, "\n")
  cat("lat", tst, "pred.pi.ub", p2$pi.ub, "\n")
}
```

### Python

```python
import numpy as np
import metafor as m

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
ablat = np.asarray(d["ablat"], float)
newlat = np.array([20.0, 35.0, 50.0]).reshape(-1, 1)

for tst in ["z", "knha", "adhoc"]:
    res = m.rma(yi, vi, method="REML", test=tst)               # random effects
    rg = m.rma(yi, vi, mods=ablat, method="REML", test=tst)    # latitude
    p1 = m.predict(res)
    p2 = m.predict(rg, newmods=newlat)
    print("re", tst, "ci.lb", res.ci_lb)
    print("re", tst, "ci.ub", res.ci_ub)
    print("re", tst, "pi.lb", p1.pi_lb)
    print("re", tst, "pi.ub", p1.pi_ub)
    print("lat", tst, "ci.lb", rg.ci_lb)
    print("lat", tst, "ci.ub", rg.ci_ub)
    print("lat", tst, "pred.pi.lb", p2.pi_lb)
    print("lat", tst, "pred.pi.ub", p2.pi_ub)
```

### Julia

```julia
using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)
ablat = reshape(Float64.(d.ablat), :, 1)
newlat = reshape([20.0, 35.0, 50.0], :, 1)

for tst in ["z", "knha", "adhoc"]
    res = rma(dat.yi, dat.vi; method = "REML", test = tst)                # random effects
    rg = rma(dat.yi, dat.vi; mods = ablat, method = "REML", test = tst)   # latitude
    p1 = predict(res)
    p2 = predict(rg; newmods = newlat)
    println("re ", tst, " ci.lb ", res.ci_lb)
    println("re ", tst, " ci.ub ", res.ci_ub)
    println("re ", tst, " pi.lb ", p1.pi_lb)
    println("re ", tst, " pi.ub ", p1.pi_ub)
    println("lat ", tst, " ci.lb ", rg.ci_lb)
    println("lat ", tst, " ci.ub ", rg.ci_ub)
    println("lat ", tst, " pred.pi.lb ", p2.pi_lb)
    println("lat ", tst, " pred.pi.ub ", p2.pi_ub)
end
```

## Results

### Random-effects model, no moderators

| Random-effects model, no moderators | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Normal (z): estimate | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Normal (z): standard error | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| Normal (z): test statistic | -3.97445 | -3.97445 | -3.97445 | 4.4e-15 | ok |
| Normal (z): p value | 7.05427e-05 | 7.05427e-05 | 7.05427e-05 | 2.2e-19 | ok |
| Normal (z): CI lower | -1.0669 | -1.0669 | -1.0669 | 3.8e-15 | ok |
| Normal (z): CI upper | -0.362167 | -0.362167 | -0.362167 | 1.3e-15 | ok |
| Normal (z): prediction interval lower | -1.86669 | -1.86669 | -1.86669 | 2.0e-15 | ok |
| Normal (z): prediction interval upper | 0.437628 | 0.437628 | 0.437628 | 2.6e-15 | ok |
| Knapp-Hartung: estimate | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Knapp-Hartung: standard error | 0.180792 | 0.180792 | 0.180792 | 4.2e-16 | ok |
| Knapp-Hartung: test statistic | -3.95224 | -3.95224 | -3.95224 | 3.6e-15 | ok |
| Knapp-Hartung: p value | 0.00192002 | 0.00192002 | 0.00192002 | 6.5e-18 | ok |
| Knapp-Hartung: CI lower | -1.10844 | -1.10844 | -1.10844 | 6.9e-13 | ok |
| Knapp-Hartung: CI upper | -0.320621 | -0.320621 | -0.320621 | 6.9e-13 | ok |
| Knapp-Hartung: prediction interval lower | -1.99602 | -1.99602 | -1.99602 | 2.2e-12 | ok |
| Knapp-Hartung: prediction interval upper | 0.566952 | 0.566952 | 0.566952 | 2.2e-12 | ok |
| Knapp-Hartung, ad hoc: estimate | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Knapp-Hartung, ad hoc: standard error | 0.180792 | 0.180792 | 0.180792 | 4.2e-16 | ok |
| Knapp-Hartung, ad hoc: test statistic | -3.95224 | -3.95224 | -3.95224 | 3.6e-15 | ok |
| Knapp-Hartung, ad hoc: p value | 0.00192002 | 0.00192002 | 0.00192002 | 6.5e-18 | ok |
| Knapp-Hartung, ad hoc: CI lower | -1.10844 | -1.10844 | -1.10844 | 6.9e-13 | ok |
| Knapp-Hartung, ad hoc: CI upper | -0.320621 | -0.320621 | -0.320621 | 6.9e-13 | ok |
| Knapp-Hartung, ad hoc: prediction interval lower | -1.99602 | -1.99602 | -1.99602 | 2.2e-12 | ok |
| Knapp-Hartung, ad hoc: prediction interval upper | 0.566952 | 0.566952 | 0.566952 | 2.2e-12 | ok |

### Latitude model: the slope

| Latitude model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Normal (z): slope of latitude | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| Normal (z): standard error of slope | 0.00719555 | 0.00719555 | 0.00719555 | 5.2e-18 | ok |
| Normal (z): test statistic of slope | -4.04439 | -4.04439 | -4.04439 | 1.1e-14 | ok |
| Normal (z): p value of slope | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.7e-18 | ok |
| Normal (z): slope CI lower | -0.0432047 | -0.0432047 | -0.0432047 | 9.7e-17 | ok |
| Normal (z): slope CI upper | -0.0149986 | -0.0149986 | -0.0149986 | 2.3e-17 | ok |
| Normal (z): QM | 16.3571 | 16.3571 | 16.3571 | 5.3e-14 | ok |
| Normal (z): p value of QM | 5.24586e-05 | 5.24586e-05 | 5.24586e-05 | 2.4e-18 | ok |
| Knapp-Hartung: slope of latitude | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| Knapp-Hartung: standard error of slope | 0.00820154 | 0.00820154 | 0.00820154 | 3.5e-18 | ok |
| Knapp-Hartung: test statistic of slope | -3.54832 | -3.54832 | -3.54832 | 1.0e-14 | ok |
| Knapp-Hartung: p value of slope | 0.00456555 | 0.00456555 | 0.00456555 | 9.2e-17 | ok |
| Knapp-Hartung: slope CI lower | -0.0471531 | -0.0471531 | -0.0471531 | 7.1e-14 | ok |
| Knapp-Hartung: slope CI upper | -0.0110502 | -0.0110502 | -0.0110502 | 7.1e-14 | ok |
| Knapp-Hartung: QM | 12.5905 | 12.5905 | 12.5905 | 5.3e-14 | ok |
| Knapp-Hartung: p value of QM | 0.00456555 | 0.00456555 | 0.00456555 | 9.2e-17 | ok |
| Knapp-Hartung, ad hoc: slope of latitude | -0.0291017 | -0.0291017 | -0.0291017 | 1.1e-16 | ok |
| Knapp-Hartung, ad hoc: standard error of slope | 0.00820154 | 0.00820154 | 0.00820154 | 3.5e-18 | ok |
| Knapp-Hartung, ad hoc: test statistic of slope | -3.54832 | -3.54832 | -3.54832 | 1.0e-14 | ok |
| Knapp-Hartung, ad hoc: p value of slope | 0.00456555 | 0.00456555 | 0.00456555 | 9.2e-17 | ok |
| Knapp-Hartung, ad hoc: slope CI lower | -0.0471531 | -0.0471531 | -0.0471531 | 7.1e-14 | ok |
| Knapp-Hartung, ad hoc: slope CI upper | -0.0110502 | -0.0110502 | -0.0110502 | 7.1e-14 | ok |
| Knapp-Hartung, ad hoc: QM | 12.5905 | 12.5905 | 12.5905 | 5.3e-14 | ok |
| Knapp-Hartung, ad hoc: p value of QM | 0.00456555 | 0.00456555 | 0.00456555 | 9.2e-17 | ok |

### Latitude model: intervals at three latitudes

| Prediction from the latitude model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Normal (z), latitude 20: CI lower | -0.59317 | -0.59317 | -0.59317 | 7.8e-16 | ok |
| Normal (z), latitude 20: CI upper | -0.0679681 | -0.0679681 | -0.0679681 | 1.6e-15 | ok |
| Normal (z), latitude 20: prediction interval lower | -0.93246 | -0.93246 | -0.93246 | 8.9e-16 | ok |
| Normal (z), latitude 20: prediction interval upper | 0.271322 | 0.271322 | 0.271322 | 3.0e-15 | ok |
| Normal (z), latitude 35: CI lower | -0.982313 | -0.982313 | -0.982313 | 8.9e-16 | ok |
| Normal (z), latitude 35: CI upper | -0.551875 | -0.551875 | -0.551875 | 7.8e-16 | ok |
| Normal (z), latitude 35: prediction interval lower | -1.34987 | -1.34987 | -1.34987 | 5.3e-15 | ok |
| Normal (z), latitude 35: prediction interval upper | -0.184314 | -0.184314 | -0.184314 | 1.7e-15 | ok |
| Normal (z), latitude 50: CI lower | -1.54004 | -1.54004 | -1.54004 | 5.6e-15 | ok |
| Normal (z), latitude 50: CI upper | -0.867193 | -0.867193 | -0.867193 | 1.0e-15 | ok |
| Normal (z), latitude 50: prediction interval lower | -1.84119 | -1.84119 | -1.84119 | 4.7e-15 | ok |
| Normal (z), latitude 50: prediction interval upper | -0.566049 | -0.566049 | -0.566049 | 6.7e-16 | ok |
| Knapp-Hartung, latitude 20: CI lower | -0.66669 | -0.66669 | -0.66669 | 1.3e-12 | ok |
| Knapp-Hartung, latitude 20: CI upper | 0.00555263 | 0.00555263 | 0.00555263 | 1.3e-12 | ok |
| Knapp-Hartung, latitude 20: prediction interval lower | -1.02545 | -1.02545 | -1.02545 | 2.7e-12 | ok |
| Knapp-Hartung, latitude 20: prediction interval upper | 0.364316 | 0.364316 | 0.364316 | 2.7e-12 | ok |
| Knapp-Hartung, latitude 35: CI lower | -1.04257 | -1.04257 | -1.04257 | 1.1e-12 | ok |
| Knapp-Hartung, latitude 35: CI upper | -0.49162 | -0.49162 | -0.49162 | 1.1e-12 | ok |
| Knapp-Hartung, latitude 35: prediction interval lower | -1.43476 | -1.43476 | -1.43476 | 2.6e-12 | ok |
| Knapp-Hartung, latitude 35: prediction interval upper | -0.0994309 | -0.0994309 | -0.0994309 | 2.6e-12 | ok |
| Knapp-Hartung, latitude 50: CI lower | -1.63423 | -1.63423 | -1.63423 | 1.7e-12 | ok |
| Knapp-Hartung, latitude 50: CI upper | -0.773004 | -0.773004 | -0.773004 | 1.7e-12 | ok |
| Knapp-Hartung, latitude 50: prediction interval lower | -1.94881 | -1.94881 | -1.94881 | 2.9e-12 | ok |
| Knapp-Hartung, latitude 50: prediction interval upper | -0.458423 | -0.458423 | -0.458423 | 2.9e-12 | ok |

## Compared with R

All 186 numbers saved for this page agree across the three languages; the largest absolute difference from R is 2.9e-12. No value differs by more than 1e-6. This covers the normal and the t-based tests, the confidence intervals, and the prediction intervals under both distributions.

## How to read it

- **Same estimate, different uncertainty.** The pooled log risk ratio is -0.715 in all three fits. The standard error rises from 0.1798 to 0.1808 with the adjustment, a small change, because the observed scatter among trials is close to what the model expects. The interval is wider mostly because of the t distribution with 12 degrees of freedom: -1.07 to -0.36 becomes -1.11 to -0.32, and the p value goes from 0.0001 to 0.0019. The conclusion (a clear benefit on average) does not change.
- **The adjustment matters more in the meta-regression.** The standard error of the latitude slope rises from 0.0072 to 0.0082 and the p value moves from 5.2e-05 to 4.6e-03. The adjustment matters most when there are few trials and the model has several coefficients. The slope stays clearly negative, but its interval is now about 1.3 times as wide as the normal-theory one.
- **`"adhoc"` equals `"knha"` here.** The adjustment factor was above 1 in both models, so truncating it at 1 changes nothing. The two differ only when the data are *less* variable than the model predicts, in which case `"knha"` would shrink the interval and `"adhoc"` would not.
- **Confidence interval versus prediction interval.** For the average effect the confidence interval is -1.11 to -0.32 but the prediction interval, which also contains tau^2, is -2.00 to 0.57. In words: we are fairly sure the average effect is protective, but a new trial run somewhere else could well show no effect (the interval reaches above zero).
- **At a given latitude** the prediction interval is narrower because latitude has explained part of the heterogeneity. With the adjustment, the interval at latitude 50 is -1.95 to -0.46, wholly below zero, while at latitude 20 it is -1.03 to 0.36, which includes zero.
- **A note on how the prediction interval is built.** With the adjustment, the prediction interval uses a t distribution; without it, the normal. All three languages follow the same rule, which is why the numbers agree.
- **Practical advice.** With fewer than about 20 trials, use `test = "knha"` (or `"adhoc"` if you prefer the conservative version) and report a prediction interval next to the confidence interval.
