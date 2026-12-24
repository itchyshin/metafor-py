# Standard errors of transformed estimates: the delta method

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Standard errors of transformed estimates: the delta method</p>
```

R functions used here: [`deltamethod`](https://wviechtb.github.io/metafor/reference/deltamethod.html) (R has no separate tip on this).

Checked against R <code>metafor</code> 5.3-4: 59 values, 4 of them above the tolerance of the check (largest difference 5.2e-05). The recorded reason is on the [details page](../r-check/notes/deltamethod.md).

## Description

A model gives its estimates on a scale that is convenient for estimation: log risk ratios, Fisher z values, logits. Readers want them on the scale they understand. For a pooled estimate alone, the easy way is to transform the estimate and the two ends of its confidence interval; `predict(transf = exp)` does exactly this. That route gives no standard error on the new scale, and it cannot handle a quantity that mixes several coefficients, such as the predicted effect at a given latitude or the point at which a regression line crosses zero.

The delta method fills the gap. It approximates the variance of a smooth function of the coefficients from the gradient of that function and the covariance matrix of the coefficients. In <code>metafor</code> it is `deltamethod()`: give it a fitted model (or a coefficient vector and its covariance matrix) and a function, and it returns the transformed values with standard errors, z values, p values, confidence intervals and the full covariance matrix of the transformed values.

## Code

1. Compute the log risk ratios and fit two models: an intercept-only random-effects model and one with absolute latitude as a moderator.
2. Part A. Take the average risk ratio, exp(b), from the intercept-only model. Compare the delta-method standard error and interval with the standard error you get by hand (exp(b) times the standard error of b) and with the interval from `predict(transf = exp)`.
3. Part B. Predict the risk ratio at an absolute latitude of 30 from the two-coefficient model, exp(b1 + 30 b2). Compare first-order and second-order variances with `predict`.
4. Part C. Return several quantities from one function, to get their joint covariance matrix, and estimate the latitude at which the regression line for the log risk ratio crosses zero, -b1/b2: a ratio of coefficients, where the first-order approximation is known to be rough.
5. Pass a coefficient vector and its covariance matrix instead of a model.
6. Part D. Evaluate a whole curve at ten latitudes in one call and draw the delta-method band next to the interval obtained by transforming the log-scale interval.

The R call you would normally write is left as a comment. This is explained again in the section on what is not yet available.

```python
# Standard errors of transformed estimates: the delta method, BCG vaccine trials
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

raw = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)
ablat = np.asarray(raw["ablat"], float)
res0 = mf.rma(yi, vi)                            # random-effects model, log risk ratios
res1 = mf.rma(yi, vi, mods=ablat)                # the same with absolute latitude as moderator

## A. Average risk ratio from the intercept-only model: exp(b)
dm_a = mf.deltamethod(res0, fun=lambda b: np.exp(b))
pr_a = mf.predict(res0, transf=np.exp)           # interval transformed from the log scale
by_hand = np.exp(mf.coef(res0)) * res0.se        # by hand: exp(b) * se(b)

## B. Predicted risk ratio at an absolute latitude of 30 degrees
fun_b = lambda b: np.exp(b[0] + 30 * b[1])
dm_b1 = mf.deltamethod(res1, fun=fun_b)
dm_b2 = mf.deltamethod(res1, fun=fun_b, order=2)
pr_b = mf.predict(res1, newmods=[30], transf=np.exp)

## C. Several transformed quantities at once, and a ratio of coefficients
dm_c = mf.deltamethod(res1, fun=lambda b: np.array([np.exp(b[0] + 20 * b[1]), np.exp(b[0] + 40 * b[1]), np.exp(20 * b[1])]))
fun_d = lambda b: -b[0] / b[1]                   # latitude where the log risk ratio is zero
dm_d1 = mf.deltamethod(res1, fun=fun_d)
dm_d2 = mf.deltamethod(res1, fun=fun_d, order=2)

## The plain-vector interface gives the same answer as passing the model. coef() returns a named
## vector that deltamethod() would take for a model, so convert it to an array first.
dm_v = mf.deltamethod(np.asarray(mf.coef(res1), float), vcov=mf.vcov(res1), fun=fun_b)

## D. A whole curve over a latitude grid; band from the delta method versus the transformed interval
grid = np.arange(10, 56, 5, dtype=float)
dm_g = mf.deltamethod(res1, fun=lambda b: np.exp(b[0] + grid * b[1]))
pr_g = mf.predict(res1, newmods=grid, transf=np.exp)

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.fill_between(grid, dm_g.tab["ci_lb"], dm_g.tab["ci_ub"], color="#4C78A8", alpha=0.35, label="Delta-method band")
ax.plot(grid, pr_g.ci_lb, "k--", lw=1, label="Transformed interval")
ax.plot(grid, pr_g.ci_ub, "k--", lw=1)
ax.plot(grid, dm_g.tab["coef"], "k", lw=2, label="Estimate")
ax.axhline(1, color="grey")
ax.set(xlabel="Absolute latitude", ylabel="Risk ratio", ylim=(0.1, 2.4))
ax.legend(frameon=False, loc="upper right")
fig.tight_layout(); fig.savefig("deltamethod-band_Python.png", dpi=200); plt.close(fig)
```

A function that returns an array (Part C and D) gives several transformed values at once.

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(dm_a)
print("predict() on the exp scale:", pr_a.pred, pr_a.ci_lb, pr_a.ci_ub, " by hand:", by_hand)
print(dm_b1)
print(dm_b2)
print(pr_b)
print(dm_c)
print(dm_d1)
print(dm_d2)
print(dm_v)
```

What the code prints with those lines added:

```text
estimate      se    zval    pval   ci.lb   ci.ub      
  0.4894  0.0880  5.5623  <.0001  0.3170  0.6619  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

predict() on the exp scale: [0.48942094] [0.34407429] [0.69616608]  by hand: [0.08798885]

estimate      se    zval    pval   ci.lb   ci.ub      
  0.5371  0.0574  9.3521  <.0001  0.4245  0.6497  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


estimate      se    zval    pval   ci.lb   ci.ub      
  0.5371  0.0576  9.3255  <.0001  0.4242  0.6500  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.5371 0.4355 0.6623 0.3005 0.9600 


   estimate      se    zval    pval   ci.lb   ci.ub      
1    0.7185  0.0963  7.4637  <.0001  0.5298  0.9072  *** 
2    0.4015  0.0496  8.0923  <.0001  0.3042  0.4987  *** 
3    0.5588  0.0804  6.9487  <.0001  0.4012  0.7164  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


estimate      se    zval    pval    ci.lb    ci.ub    
  8.6409  6.6911  1.2914  0.1966  -4.4735  21.7552    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


estimate      se    zval    pval    ci.lb    ci.ub    
  8.6409  7.0304  1.2291  0.2190  -5.1384  22.4202    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


estimate      se    zval    pval   ci.lb   ci.ub      
  0.5371  0.0574  9.3521  <.0001  0.4245  0.6497  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

Part A. The average risk ratio is 0.4894. The delta-method standard error is 0.0880 and the delta interval is 0.3170 to 0.6619; the interval that `predict(transf = exp)` returns is 0.3441 to 0.6962. The two intervals differ because the delta interval is symmetric around the estimate on the risk ratio scale, while the transformed interval is symmetric on the log scale and therefore skewed on the ratio scale. By hand, exp(b) times se(b) gives the same standard error as the delta method, which is the first-order formula for a single coefficient.

### A. Average risk ratio, exp(b), from the intercept-only model

Part B. At latitude 30 the predicted risk ratio is 0.5371, with a first-order standard error of 0.0574 (interval 0.4245 to 0.6497); the second-order standard error is 0.0576. `predict` gives the interval 0.4355 to 0.6623. The function is smooth and the coefficients are estimated well enough that the second-order term barely matters here.

### B. Predicted risk ratio at absolute latitude 30

Part C. Standard errors of the three risk-ratio quantities are 0.0963, 0.0496 and 0.0804. The latitude at which the fitted log risk ratio is zero is 8.64 degrees, with a first-order standard error of 6.69 (interval -4.5 to 21.8) and a second-order standard error of 7.03 (interval -5.1 to 22.4). The interval is very wide because the slope is only about four standard errors from zero, so the ratio -b1/b2 is poorly determined.

### C. Three transformed quantities at once, and the latitude with no effect

Part D. At latitude 10 the delta-method band has width 0.703 and the transformed interval 0.719; at latitude 55 the widths are 0.205 and 0.210. The two bands are close but not the same: the delta band is symmetric around the estimate on the risk ratio scale, while the transformed interval is skewed upwards, and it can never go below zero.

### D. Curve over ten latitudes (10 to 55): delta-method band and transformed interval

| D. Curve over ten latitudes (10 to 55): delta-method band and transformed interval | Python |
|---|---|
| Estimate at latitude 10 | 0.96122 |
| Delta-method standard error at latitude 10 | 0.179376 |
| Delta-method CI lower at latitude 10 | 0.609649 |
| Delta-method CI upper at latitude 10 | 1.31279 |
| Transformed CI lower at latitude 10 | 0.666772 |
| Transformed CI upper at latitude 10 | 1.3857 |
| Estimate at latitude 30 | 0.537092 |
| Delta-method standard error at latitude 30 | 0.0574298 |
| Delta-method CI lower at latitude 30 | 0.424532 |
| Delta-method CI upper at latitude 30 | 0.649653 |
| Transformed CI lower at latitude 30 | 0.435544 |
| Transformed CI upper at latitude 30 | 0.662316 |
| Estimate at latitude 55 | 0.259467 |
| Delta-method standard error at latitude 55 | 0.0521798 |
| Delta-method CI lower at latitude 55 | 0.157196 |
| Delta-method CI upper at latitude 55 | 0.361737 |
| Transformed CI lower at latitude 55 | 0.174945 |
| Transformed CI upper at latitude 55 | 0.384823 |

![Risk ratio against latitude with the delta-method band, Python](deltamethod_files/deltamethod-band_Python.png)

Part E. Passing the coefficient vector and covariance matrix gives the same standard error at latitude 30 as passing the model (largest difference 0e+00 in Python). In Python the vector has to be converted with `np.asarray()` first, see the section on what is not yet available.

## How to read this

The variance is J V J', with J the gradient (one row per transformed value) and V the covariance matrix of the coefficients. For one coefficient it reduces to the familiar rule: the standard error of exp(b) is exp(b) times the standard error of b. Adding a curvature term, half the trace of H V H V for the Hessian H, matters when the function bends strongly over the range of plausible coefficients. It changed the standard error at latitude 30 from 0.0574 to 0.0576 and the one of the zero crossing from 6.69 to 7.03. A delta interval is estimate plus or minus 1.96 standard errors on the new scale. Prefer the transformed interval from `predict` when the transformation is monotone and only one coefficient is involved, since it respects the range of the new scale; use the delta method when several coefficients enter, or when you need the covariance between the transformed values.

Wolfgang Viechtbauer's reference pages for the functions used here: [`deltamethod`](https://wviechtb.github.io/metafor/reference/deltamethod.html).

## Not yet available

- **R side, this machine:** R's own `deltamethod()` was called for real (`probe_R.R`, output in `probe_R.txt`) and stopped with "Please install the 'calculus' package to use this function", both when given the model and when given a coefficient vector with its covariance matrix. The R numbers on this page therefore come from the hand-made function shown above, which uses the same formula with `numDeriv` derivatives. The page does not show R's own output, and we did not install `calculus`.
- **Python:** `deltamethod(coef(res), vcov(res), fun)` fails with "Cannot extract coefficients via coef() from 'x'", because the named vector returned by `coef()` is treated as a model object. Converting with `np.asarray(coef(res), float)` works. For R we could only test the start of the path: `coef()` gives a named numeric vector and <code>metafor</code>'s internal vector check accepts it, but the full call stops at the missing `calculus` package, so whether R accepts it end to end is untested. The Python test is in `probe_Python.py`.
- Nothing else needed for this page is missing in Python: `coef()`, `vcov()` and `se()` on the result, second-order variances and vector-valued functions all run there (tested). None of this is tested in R, for the reason above.

## Credit

Inspired by the documentation of `deltamethod()` in the <code>metafor</code> package (function manual: https://wviechtb.github.io/metafor/reference/deltamethod.html); see it for the R version. Data: the BCG vaccine trials of Colditz et al. (1994).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
