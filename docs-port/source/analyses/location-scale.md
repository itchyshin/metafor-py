# Location-scale models: predictors of heterogeneity

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Location-scale models: predictors of heterogeneity</p>
```

R functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 104 values, 2 of them above the tolerance of the check (largest difference 1.0e-03). The recorded reason is on the [details page](../r-check/analyses/location-scale.md).

## Description

A meta-regression asks whether a study characteristic predicts the size of the effect. A location-scale model asks a second question as well:
does a study characteristic predict how much the true effects differ from each other? The model has two parts.

- **Location**: the mean of the true effects, `mu_i = x_i' beta`, exactly as in a meta-regression.
- **Scale**: the heterogeneity variance, `log(tau^2_i) = z_i' alpha`. The log link keeps every `tau^2_i` positive. A positive coefficient means more heterogeneity as the predictor rises;
  `exp(alpha)` is the factor by which `tau^2` changes for a one-unit increase.

## Code

1. Fit the usual random-effects model, then the same model with `scale = ~ 1`. The single scale coefficient is `log(tau^2)`.
2. Add the logarithm of the sample size to the scale part.
3. Test the predictor: a likelihood ratio test with `anova` (both models are REML fits with the same location part, so the comparison is valid), and the Wald-type test `QS` that the fit reports.
4. Turn the coefficients into `tau^2` values at chosen sample sizes with `predict(..., newscale = ..., transf = exp)`.
5. Check the Wald-type results against profile likelihood intervals (`confint`, `profile`) and a permutation test (`permutest`).
6. Put predictors in both parts: prompts for the mean; log sample size and prompts for the heterogeneity. Test the two scale slopes jointly with `anova(..., att = 2:3)`.
7. Refit with maximum likelihood and with t and F tests (`test = "knha"`).

The figures are drawn with base R graphics and matplotlib from the numbers that `predict` and `profile` return.

```python
# Location-scale models: predictors of the amount of heterogeneity (48 studies of writing-to-learn interventions)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from scipy.stats import chi2
import metafor as mf

dat = pd.DataFrame(mf.load_dataset("dat.bangertdrowns2004"))   # yi = standardized mean difference, vi = sampling variance, ni = sample size, meta = 0/1, ...
dat = dat.assign(logn=np.log(dat["ni"]))

# The usual random-effects model: one tau^2 for all studies
res0 = mf.rma("yi", "vi", data=dat)
print(res0)

# The same model written as a location-scale model: log(tau^2) = alpha
res1 = mf.rma("yi", "vi", scale="~ 1", data=dat)
print(res1)
print(np.exp(res1.alpha))          # equals tau^2 of the usual model

# Scale part with a predictor: log(tau^2) = alpha1 + alpha2 * log(n)
res2 = mf.rma("yi", "vi", scale="~ logn", data=dat)
print(res2)

# Does the predictor improve the model? Likelihood ratio test, and the Wald-type test from the fit
lrt = mf.anova(res2, res1)
print(lrt)
print(pd.Series({"QS": float(res2.QS), "p": float(res2.QSp)}))

# tau^2 implied by the model at chosen sample sizes (exp undoes the log link)
sizes = np.array([25, 50, 100, 200, 400])
tau2_at = mf.predict(res2, newscale=np.log(sizes), transf=np.exp)
print(tau2_at)

# Profile likelihood: intervals for the scale coefficients and the profile of the slope
ci_a1 = mf.confint(res2, alpha=1)
ci_a2 = mf.confint(res2, alpha=2)
prof = mf.profile(res2, alpha=2, plot=False, progbar=False)

# Permutation test (1000 random permutations; the seed makes the run repeatable)
perm = mf.permutest(res2, iter=1000, seed=1234)
print(perm)

# Predictors in both parts: metacognitive prompts (meta) for the mean, log(n) and meta for the heterogeneity
res3 = mf.rma("yi", "vi", mods="~ meta", scale="~ logn + meta", data=dat)
print(res3)
wald3 = mf.anova(res3, att=[2, 3])                                   # joint test of the two scale slopes
tau2_meta = mf.predict(res3, newscale=np.column_stack([np.log([100, 100]), [0, 1]]), transf=np.exp)   # tau^2 at n = 100, without and with prompts
mean_meta = mf.predict(res3, newmods=[0, 1])                         # mean effect without and with prompts

# Other settings: maximum likelihood, and t and F tests
res2_ml = mf.rma("yi", "vi", scale="~ logn", data=dat, method="ML")
res2_knha = mf.rma("yi", "vi", scale="~ logn", data=dat, test="knha")

# Figure 1: tau^2 as a function of sample size, with a 95% band and the observed sample sizes
grid = np.geomspace(16, 550, 100)
band = mf.predict(res2, newscale=np.log(grid), transf=np.exp)
fig, ax = plt.subplots(figsize=(7, 4.8))
ax.fill_between(grid, np.ravel(band.ci_lb), np.ravel(band.ci_ub), color="0.85", lw=0)
ax.plot(grid, np.ravel(band.pred), color="black", lw=2, label="location-scale model")
ax.axhline(float(res0.tau2), color="black", ls="--", lw=1, label="usual model (one value)")
ax.plot(dat["ni"], np.full(len(dat), 0.002), "|", color="black", ms=10)
ax.set(xscale="log", yscale="log", ylim=(0.002, 1), xlabel="Sample size of the study (log scale)", ylabel=r"Estimated $\tau^2$ (log scale)")
ax.set_xticks([20, 50, 100, 200, 500], labels=["20", "50", "100", "200", "500"])
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("tau2_by_n_Python.png", dpi=200)
plt.close(fig)

# Figure 2: profile likelihood of the slope for log(n)
est, lb, ub = np.asarray(ci_a2.random, float)[0]
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(prof["alpha"], prof["ll"], "o-", color="black")
ax.axhline(float(mf.logLik(res2)) - chi2.ppf(0.95, df=1) / 2, ls="--", color="black", lw=1)
ax.axvline(est, color="black", lw=1)
for bound in (lb, ub):
    ax.axvline(bound, color="black", ls=":", lw=1)
ax.set(xlabel="Slope of log(n) in the scale part", ylabel="Restricted log-likelihood")
fig.tight_layout()
fig.savefig("profile_alpha_Python.png", dpi=200)
plt.close(fig)
```

## Output

What the code above prints:

```text
Random-Effects Model (k = 48; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0499 (SE = 0.0197)
tau (square root of estimated tau^2 value):      0.2235
I^2 (total heterogeneity / total variability):   58.37%
H^2 (total variability / sampling variability):  2.40

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2219  0.0460  4.8209  <.0001  0.1317  0.3122  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Location-Scale Model (k = 48; tau^2 estimator: REML)

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val < .0001

Model Results (Location):

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2219  0.0460  4.8210  <.0001  0.1317  0.3122  *** 

Model Results (Scale):

estimate      se     zval    pval    ci.lb    ci.ub      
 -2.9970  0.4603  -6.5107  <.0001  -3.8992  -2.0948  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

[0.04993863]

Location-Scale Model (k = 48; tau^2 estimator: REML)

Test for Heterogeneity:
Q(df = 47) = 107.1061, p-val < .0001

Model Results (Location):

estimate      se    zval    pval   ci.lb   ci.ub      
  0.1708  0.0412  4.1445  <.0001  0.0900  0.2515  *** 

Test of Scale Coefficients (coefficient 2):
QM(df = 1) = 3.3488, p-val = 0.0673

Model Results (Scale):

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt    1.5141  2.3582   0.6421  0.5208  -3.1078  6.1361    
logn      -0.9659  0.5278  -1.8300  0.0673  -2.0003  0.0686  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


        df     AIC     BIC    AICc   logLik    LRT   pval       QE 
Full     3 39.8610 45.4114 40.4191 -16.9305               107.1061 
Reduced  2 40.9886 44.6889 41.2613 -18.4943 3.1276 0.0770 107.1061 

QS    3.348796
p     0.067254
dtype: float64

    pred  ci.lb  ci.ub 
1 0.2029 0.0483 0.8524 
2 0.1039 0.0424 0.2548 
3 0.0532 0.0249 0.1138 
4 0.0272 0.0084 0.0882 
5 0.0139 0.0023 0.0836 

<permutest.rma.ls pval=0.001 pval_alpha=[0.76076076 0.05605606]>

Location-Scale Model (k = 46; tau^2 estimator: REML)

Test for Residual Heterogeneity:
QE(df = 44) = 94.2474, p-val < .0001

Test of Location Coefficients (coefficient 2):
QM(df = 1) = 3.8077, p-val = 0.0510

Model Results (Location):

         estimate      se    zval    pval    ci.lb   ci.ub    
intrcpt    0.0890  0.0416  2.1381  0.0325   0.0074  0.1706  * 
meta       0.1757  0.0900  1.9513  0.0510  -0.0008  0.3521  . 

Test of Scale Coefficients (coefficients 2:3):
QM(df = 2) = 5.1236, p-val = 0.0772

Model Results (Scale):

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt    0.7295  3.1902   0.2287  0.8191  -5.5232  6.9822    
logn      -1.0524  0.6815  -1.5441  0.1226  -2.3882  0.2834    
meta       1.8439  1.0596   1.7401  0.0818  -0.2329  3.9207  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

The usual model gives a mean effect of 0.222 and one heterogeneity variance, tau^2 = 0.0499. With the log of the sample size in the scale part, the slope is -0.966
(standard error 0.528): the estimated tau^2 falls from 0.203 for a study of 25 participants to 0.053 for 100 and 0.014 for 400. The evidence for this trend is weak.
The Wald-type test gives p = 0.067, the likelihood ratio test p = 0.077, the permutation test p = 0.056, and the profile likelihood interval for the slope
(-2.18 to 0.12) includes zero. The mean effect drops to 0.171, because the model now treats large studies as more consistent and gives them more weight.

### Profile likelihood and permutation test for the scale part

| Profile likelihood and permutation test for the scale part | Python |
|---|---|
| Scale intercept: profile CI lower | -3.67051 |
| Scale intercept: profile CI upper | 6.5433 |
| Scale slope: profile CI lower | -2.17704 |
| Scale slope: profile CI upper | 0.119595 |
| Log-likelihood with the slope fixed at -2.325 | -19.2025 |
| Log-likelihood with the slope fixed at -1.610 | -17.5942 |
| Log-likelihood with the slope fixed at -0.894 | -16.9397 |
| Log-likelihood with the slope fixed at -0.179 | -18.0048 |
| Log-likelihood with the slope fixed at 0.394 | -19.7145 |
| Permutation p value: mean effect | 0.001 |
| Permutation p value: scale intercept | 0.76 |
| Permutation p value: scale slope | 0.056 |
| Permutation p value: test of the scale slope (QS) | 0.056 |

### Figure: Estimated tau^2 against sample size

![Estimated tau^2 against sample size, Python](location-scale_files/tau2_by_n_Python.png)

The line is the tau^2 implied by the location-scale model, the grey band its 95% interval, and the dashed line the single tau^2 of the usual model. The ticks mark the sample sizes of the 48 studies.

### Figure: Profile likelihood of the scale slope

![Profile likelihood of the scale slope, Python](location-scale_files/profile_alpha_Python.png)

The solid vertical line is the estimate, the dotted lines are the 95% profile likelihood limits, and the dashed line is the log-likelihood at which the limits are read off.

## How to read this

With `log(tau^2) = a1 + a2 * log(n)`, tau^2 is proportional to `n` raised to the power `a2`. The estimate, -0.97, is close to -1, the value at which tau^2 is inversely proportional to the sample size, as the sampling variance already is. Small studies would then be more variable in their true effects as well as in their sampling error. The interval is wide (-2.18 to 0.12), so this is a suggestion. The weight of a study is `1 / (v_i + tau^2_i)`. Under the usual model every study gets the same tau^2 added; under the location-scale model large studies get a smaller one and so relatively more weight.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html).

## Not yet available

Three of the options listed as not implemented in the table (`link = "identity"`, `optbeta` and `randhet`) have been added to Python since; the text below says what was checked afterwards. The table is the record of the run that made this page and was not re-run.

| Option | Python |
|---|---|
| a transformation inside the formula, `scale = ~ log(ni)` | runs |
| `link = "identity"` (tau^2 linear in the predictors) | not implemented when run (available since) |
| `optbeta = TRUE` (undocumented R option) | not implemented when run (available since) |
| `randhet = TRUE` (undocumented R option) | not implemented when run (available since) |

- **`link = "identity"`** raised a "not implemented" error in Python when this page was run. It is available now (with the default optimiser `nlminb`; another optimiser still raises a not-implemented error). An independent reviewer compared it with R on 28 fresh cases: equal to R, including R's own message "Error when trying to invert the Hessian." and the missing standard errors that go with it. R fits it for these data but reports no standard errors for the scale part.
- **`optbeta = TRUE`** was not available in either package when this page was run; it is now (checked against fresh R cases as for the identity link). It is an undocumented option of the R function; in R it changed the standard error of the mean effect here and left the scale coefficients as they were.
- **`randhet = TRUE`** was not available in either package when this page was run; it is now (checked against fresh R cases as for the identity link). It is also undocumented in R, where it switched the fit to maximum likelihood and added a variance parameter (printed as omega^2, estimated at zero here).
- **Permutation p values** follow R except in permutations where the permuted fit has a near-singular Hessian, as measured above: Python then returns no test statistic for that permutation.

Everything else on this page, including `predict` with `newscale`, `confint` and `profile` for the scale coefficients, `anova` with `att`, and transformations inside formulas, runs in R and in Python.

## Credit

Inspired by the location-scale model examples of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/metafor and the `rma` help page, https://wviechtb.github.io/metafor/reference/rma.uni.html); see the original for the R version. References: Viechtbauer, W. and Lopez-Lopez, J. A. (2022). Location-scale models for meta-analysis. Research Synthesis Methods, 13, 697-715.
Bangert-Drowns, R. L., Hurley, M. M. and Wilkinson, B. (2004). The effects of school-based writing-to-learn interventions on academic achievement: a meta-analysis. Review of Educational Research, 74, 29-58.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
