# Knapp-Hartung adjustment and prediction intervals

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Knapp-Hartung adjustment and prediction intervals</p>
```

R functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html), [`predict.rma`](https://wviechtb.github.io/metafor/reference/predict.rma.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 68 values, largest difference 2.9e-12. [Details](../r-check/analyses/p4-knha-prediction.md)

## Description

**The question.** With a small number of trials, the usual confidence interval for the pooled effect is too narrow: it treats the estimated tau^2 as if it were known and uses the normal distribution. The Knapp-Hartung adjustment (`test = "knha"` in `rma.uni`) rescales the standard error using the residual variability among trials and uses a t distribution with k - p degrees of freedom instead of the normal. A separate question is what to expect from a *new* trial. That is the job of the **prediction interval**, which is wider than the confidence interval because it adds the between-trial variance, tau^2.

We use the thirteen BCG vaccine trials (`dat.bcg`, log risk ratio) and ask:

## Code

**Step 1. Compute the log risk ratios** with `escalc`.

**Step 2. Fit the same model three times**, changing only `test`: `"z"` (the default), `"knha"` and `"adhoc"`. Do this once with no moderators and once with `mods` set to latitude. The method for tau^2 stays REML throughout, so tau^2 is the same in every fit and only the inference changes.

**Step 3. Call `predict`.** Without new moderator values it gives the interval for the average effect; with `newmods` it gives the interval at chosen latitudes. In each case it returns the confidence interval and the prediction interval.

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

## Output

What the code above prints:

```text
re z ci.lb [-1.06689768]
re z ci.ub [-0.36216702]
re z pi.lb [-1.86669235]
re z pi.ub [0.43762765]
lat z ci.lb [-0.23676992 -0.04320469]
lat z ci.ub [ 0.73969851 -0.01499863]
lat z pred.pi.lb [-0.9324598  -1.34987392 -1.8411888 ]
lat z pred.pi.ub [ 0.27132195 -0.18431375 -0.56604871]
re knha ci.lb [-1.10844372]
re knha ci.ub [-0.32062097]
re knha pi.lb [-1.99601697]
re knha pi.ub [0.56695227]
lat knha ci.lb [-0.3734615  -0.04715313]
lat knha ci.ub [ 0.87639009 -0.01105019]
lat knha pred.pi.lb [-1.02545415 -1.43475675 -1.94881476]
lat knha pred.pi.ub [ 0.3643163  -0.09943092 -0.45842274]
re adhoc ci.lb [-1.10844372]
re adhoc ci.ub [-0.32062097]
re adhoc pi.lb [-1.99601697]
re adhoc pi.ub [0.56695227]
lat adhoc ci.lb [-0.3734615  -0.04715313]
lat adhoc ci.ub [ 0.87639009 -0.01105019]
lat adhoc pred.pi.lb [-1.02545415 -1.43475675 -1.94881476]
lat adhoc pred.pi.ub [ 0.3643163  -0.09943092 -0.45842274]
```

## Results

### Random-effects model, no moderators

| Random-effects model, no moderators | Python |
|---|---|
| Normal (z): estimate | -0.714532 |
| Normal (z): standard error | 0.179782 |
| Normal (z): test statistic | -3.97445 |
| Normal (z): p value | 7.05427e-05 |
| Normal (z): CI lower | -1.0669 |
| Normal (z): CI upper | -0.362167 |
| Normal (z): prediction interval lower | -1.86669 |
| Normal (z): prediction interval upper | 0.437628 |
| Knapp-Hartung: estimate | -0.714532 |
| Knapp-Hartung: standard error | 0.180792 |
| Knapp-Hartung: test statistic | -3.95224 |
| Knapp-Hartung: p value | 0.00192002 |
| Knapp-Hartung: CI lower | -1.10844 |
| Knapp-Hartung: CI upper | -0.320621 |
| Knapp-Hartung: prediction interval lower | -1.99602 |
| Knapp-Hartung: prediction interval upper | 0.566952 |
| Knapp-Hartung, ad hoc: estimate | -0.714532 |
| Knapp-Hartung, ad hoc: standard error | 0.180792 |
| Knapp-Hartung, ad hoc: test statistic | -3.95224 |
| Knapp-Hartung, ad hoc: p value | 0.00192002 |
| Knapp-Hartung, ad hoc: CI lower | -1.10844 |
| Knapp-Hartung, ad hoc: CI upper | -0.320621 |
| Knapp-Hartung, ad hoc: prediction interval lower | -1.99602 |
| Knapp-Hartung, ad hoc: prediction interval upper | 0.566952 |

### Latitude model: the slope

| Latitude model | Python |
|---|---|
| Normal (z): slope of latitude | -0.0291017 |
| Normal (z): standard error of slope | 0.00719555 |
| Normal (z): test statistic of slope | -4.04439 |
| Normal (z): p value of slope | 5.24586e-05 |
| Normal (z): slope CI lower | -0.0432047 |
| Normal (z): slope CI upper | -0.0149986 |
| Normal (z): QM | 16.3571 |
| Normal (z): p value of QM | 5.24586e-05 |
| Knapp-Hartung: slope of latitude | -0.0291017 |
| Knapp-Hartung: standard error of slope | 0.00820154 |
| Knapp-Hartung: test statistic of slope | -3.54832 |
| Knapp-Hartung: p value of slope | 0.00456555 |
| Knapp-Hartung: slope CI lower | -0.0471531 |
| Knapp-Hartung: slope CI upper | -0.0110502 |
| Knapp-Hartung: QM | 12.5905 |
| Knapp-Hartung: p value of QM | 0.00456555 |
| Knapp-Hartung, ad hoc: slope of latitude | -0.0291017 |
| Knapp-Hartung, ad hoc: standard error of slope | 0.00820154 |
| Knapp-Hartung, ad hoc: test statistic of slope | -3.54832 |
| Knapp-Hartung, ad hoc: p value of slope | 0.00456555 |
| Knapp-Hartung, ad hoc: slope CI lower | -0.0471531 |
| Knapp-Hartung, ad hoc: slope CI upper | -0.0110502 |
| Knapp-Hartung, ad hoc: QM | 12.5905 |
| Knapp-Hartung, ad hoc: p value of QM | 0.00456555 |

### Latitude model: intervals at three latitudes

| Prediction from the latitude model | Python |
|---|---|
| Normal (z), latitude 20: CI lower | -0.59317 |
| Normal (z), latitude 20: CI upper | -0.0679681 |
| Normal (z), latitude 20: prediction interval lower | -0.93246 |
| Normal (z), latitude 20: prediction interval upper | 0.271322 |
| Normal (z), latitude 35: CI lower | -0.982313 |
| Normal (z), latitude 35: CI upper | -0.551875 |
| Normal (z), latitude 35: prediction interval lower | -1.34987 |
| Normal (z), latitude 35: prediction interval upper | -0.184314 |
| Normal (z), latitude 50: CI lower | -1.54004 |
| Normal (z), latitude 50: CI upper | -0.867193 |
| Normal (z), latitude 50: prediction interval lower | -1.84119 |
| Normal (z), latitude 50: prediction interval upper | -0.566049 |
| Knapp-Hartung, latitude 20: CI lower | -0.66669 |
| Knapp-Hartung, latitude 20: CI upper | 0.00555263 |
| Knapp-Hartung, latitude 20: prediction interval lower | -1.02545 |
| Knapp-Hartung, latitude 20: prediction interval upper | 0.364316 |
| Knapp-Hartung, latitude 35: CI lower | -1.04257 |
| Knapp-Hartung, latitude 35: CI upper | -0.49162 |
| Knapp-Hartung, latitude 35: prediction interval lower | -1.43476 |
| Knapp-Hartung, latitude 35: prediction interval upper | -0.0994309 |
| Knapp-Hartung, latitude 50: CI lower | -1.63423 |
| Knapp-Hartung, latitude 50: CI upper | -0.773004 |
| Knapp-Hartung, latitude 50: prediction interval lower | -1.94881 |
| Knapp-Hartung, latitude 50: prediction interval upper | -0.458423 |

## How to read this

The pooled log risk ratio is -0.715 in all three fits. The standard error rises from 0.1798 to 0.1808 with the adjustment, a small change, because the observed scatter among trials is close to what the model expects. The interval is wider mostly because of the t distribution with 12 degrees of freedom: -1.07 to -0.36 becomes -1.11 to -0.32, and the p value goes from 0.0001 to 0.0019. The conclusion (a clear benefit on average) does not change. The standard error of the latitude slope rises from 0.0072 to 0.0082 and the p value moves from 5.2e-05 to 4.6e-03. The adjustment matters most when there are few trials and the model has several coefficients.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html), [`predict.rma`](https://wviechtb.github.io/metafor/reference/predict.rma.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
