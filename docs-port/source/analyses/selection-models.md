# Selection models: step functions and smooth weight functions

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Selection models: step functions and smooth weight functions</p>
```

R functions used here: [`selmodel`](https://wviechtb.github.io/metafor/reference/selmodel.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 168 values, largest difference 1.1e-09. [Details](../r-check/analyses/selection-models.md)

## Description

A meta-analysis can only use the studies that were written up and found. If studies with significant results are more likely to be published, the mean
of the published effects overstates the true mean. A selection model describes this process directly. It combines the usual random-effects model with a
weight function `w(p)` that gives the relative chance that a study with one-sided p value `p` ends up in the data. The model is fitted by maximum
likelihood, and it returns a mean effect and a heterogeneity variance adjusted for the estimated selection, together with a test of whether any selection is needed at all.

Two families of weight functions are common:

## Code

1. Fit the random-effects model by maximum likelihood (`method = "ML"`). Selection models are compared with this model by likelihood ratio tests, so it has to be an ML fit.
2. Fit step functions with one, two and three cutpoints (`type = "stepfun"`, `steps = ...`). Test the second cutpoint with `anova`. With `decreasing = TRUE` the weights are not allowed to rise as `p` rises.
3. For the one-cutpoint model, get profile likelihood intervals for the weight and for tau^2 with `confint`, and look at the profile with `profile`.
4. Fit the five smooth weight functions and collect all models in one table.
6. For the second data set, fix the weights at values that stand for moderate and for severe selection (`delta = ...`) and see how far the mean moves.

In Python the data are pandas tables and the model table is a `DataFrame` built from a dictionary of fits.

```python
# Selection models for publication bias: step functions and smooth weight functions
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import chi2
import metafor as mf

# Part 1. 81 effects from studies of whether the colour red makes a person look more attractive
dat = pd.DataFrame(mf.load_dataset("dat.lehmann2018"))   # yi = standardized mean difference, vi = its sampling variance
res = mf.rma("yi", "vi", data=dat, method="ML")       # selection models are fitted by maximum likelihood
print(res)

# Step functions: studies with a one-sided p value above a cutpoint are less likely to be published
sel1 = mf.selmodel(res, type="stepfun", steps=0.025)            # one cutpoint
sel2 = mf.selmodel(res, type="stepfun", steps=[0.025, 0.5])     # two cutpoints
print(sel1)
print(sel2)
print(mf.anova(sel1, sel2))               # does the second cutpoint improve the fit?

# Profile likelihood for the relative weight of the non-significant studies in the one-cutpoint model
ci_delta = mf.confint(sel1, delta=2)
ci_tau2 = mf.confint(sel1, tau2=True)
prof = mf.profile(sel1, delta=2, xlim=(0.1, 2), steps=20, plot=False, progbar=False)

# The same step model with the weights forced to fall as p rises
sel3 = mf.selmodel(res, type="stepfun", steps=[0.025, 0.10, 0.5])
sel3d = mf.selmodel(res, type="stepfun", steps=[0.025, 0.10, 0.5], decreasing=True)

# Smooth weight functions: the weight changes gradually with the p value
types = ["beta", "halfnorm", "negexp", "logistic", "power"]
smooth = {type_: mf.selmodel(res, type=type_) for type_ in types}
print(smooth["halfnorm"])

# One table for all models
models = {"none": res, "step1": sel1, "step2": sel2, **smooth}
tab = pd.DataFrame({
    "estimate": {name: float(m.beta[0]) for name, m in models.items()},
    "ci_lb": {name: float(m.ci_lb[0]) for name, m in models.items()},
    "ci_ub": {name: float(m.ci_ub[0]) for name, m in models.items()},
    "tau2": {name: float(m.tau2) for name, m in models.items()},
    "AIC": {name: float(mf.AIC(m)) for name, m in models.items()},
    "LRT_pval": {name: getattr(m, "LRTp", np.nan) for name, m in models.items()},
})
print(tab.round(4))

# Estimated selection functions (plot_selmodel returns the curve; here they are drawn together)
shown = {"step (0.025, 0.5)": sel2, "half-normal": smooth["halfnorm"], "negative exponential": smooth["negexp"],
         "logistic": smooth["logistic"], "power": smooth["power"]}
curves = {label: mf.plot_selmodel(m, draw=False) for label, m in shown.items()}
fig, ax = plt.subplots(figsize=(7.5, 5))
for (label, cv), colour in zip(curves.items(), ["black", "#1b6ca8", "#d95f02", "#2a9d5c", "#9b59b6"]):
    ax.plot(cv["xs"], cv["ys"], color=colour, lw=2, label=label, drawstyle="steps-post" if label.startswith("step") else "default")
ax.plot(sel1.pvals, np.zeros(len(sel1.pvals)), "|", color="black", ms=10)
ax.set(xlim=(0, 1), ylim=(0, 1.05), xlabel="One-sided p value", ylabel="Relative likelihood of selection")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("selection_functions_Python.png", dpi=200)
plt.close(fig)

# Profile likelihood of the weight parameter, with the 95% cut-off line
est, lb, ub = np.asarray(ci_delta.random, float)[0]
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(prof["delta"], prof["ll"], "o-", color="black")
ax.axhline(float(mf.logLik(sel1)) - chi2.ppf(0.95, df=1) / 2, ls="--", color="black", lw=1)
ax.axvline(est, color="black", lw=1)
for bound in (lb, ub):
    ax.axvline(bound, color="black", ls=":", lw=1)
ax.set(xlabel="Relative weight of studies with p > 0.025", ylabel="Log-likelihood")
fig.tight_layout()
fig.savefig("profile_delta_Python.png", dpi=200)
plt.close(fig)

# Part 2. Sensitivity analysis with fixed weights: 23 trials of practice facilitation
bas = pd.DataFrame(mf.load_dataset("dat.baskerville2012"))
res_b = mf.rma("smd", sei="se", data=bas, method="ML")
steps = [0.05, 0.10, 0.50, 1]
moderate = mf.selmodel(res_b, type="stepfun", steps=steps, delta=[1, 0.9, 0.7, 0.5])
severe = mf.selmodel(res_b, type="stepfun", steps=steps, delta=[1, 0.7, 0.5, 0.3])
print(moderate)
print(severe)
sel_b = mf.selmodel(res_b, type="stepfun", steps=0.025)   # an estimated weight, for comparison
```

The scripts `option_tests.R` and `option_tests.py` try the options listed under "Not yet available" and write `option_tests_R.json` and `option_tests_Python.json`.

## Output

What the code above prints:

```text
Random-Effects Model (k = 81; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.1009 (SE = 0.0245)
tau (square root of estimated tau^2 value):      0.3176
I^2 (total heterogeneity / total variability):   81.54%
H^2 (total variability / sampling variability):  5.42

Test for Heterogeneity:
Q(df = 80) = 246.9683, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2069  0.0448  4.6175  <.0001  0.1191  0.2947  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 81; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0811 (SE = 0.0261)
tau (square root of estimated tau^2 value):      0.2848

Test for Heterogeneity:
LRT(df = 1) = 37.3674, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.1328  0.0655  2.0267  0.0427  0.0044  0.2612  * 

Test for Selection Model Parameters:
LRT(df = 1) = 1.7646, p-val = 0.1840

Selection Model Results:

                     k  estimate      se     zval    pval   ci.lb   ci.ub    
0     < p <= 0.025  25    1.0000     ---      ---     ---     ---     ---    
0.025 < p <= 1      56    0.5485  0.2495  -1.8097  0.0703  0.0594  1.0375  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 81; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0842 (SE = 0.0278)
tau (square root of estimated tau^2 value):      0.2902

Test for Heterogeneity:
LRT(df = 1) = 38.2351, p-val < .0001

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.0725  0.0900  0.8053  0.4206  -0.1040  0.2490    

Test for Selection Model Parameters:
LRT(df = 2) = 2.7182, p-val = 0.2569

Selection Model Results:

                     k  estimate      se     zval    pval   ci.lb   ci.ub     
0     < p <= 0.025  25    1.0000     ---      ---     ---     ---     ---     
0.025 < p <= 0.5    33    0.5022  0.2337  -2.1299  0.0332  0.0442  0.9603   * 
0.5   < p <= 1      23    0.3410  0.2292  -2.8757  0.0040  0.0000  0.7901  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


        df     AIC      BIC    AICc   logLik    LRT   pval QE  tau^2     R^2 
Full     4 95.9751 105.5529 96.5014 -43.9876               NA 0.0842         
Reduced  3 94.9287 102.1121 95.2404 -44.4644 0.9536 0.3288 NA 0.0811 0.0000% 


Random-Effects Model (k = 81; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.1289 (SE = 0.0457)
tau (square root of estimated tau^2 value):      0.3590

Test for Heterogeneity:
LRT(df = 1) = 68.1216, p-val < .0001

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.0848  0.0776  1.0929  0.2745  -0.0673  0.2368    

Test for Selection Model Parameters:
LRT(df = 1) = 1.6521, p-val = 0.1987

Selection Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  1.0289  0.4934  2.0852  0.0371  0.0618  1.9960  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

          estimate   ci_lb   ci_ub    tau2      AIC  LRT_pval
none        0.2069  0.1191  0.2947  0.1009  94.6933       NaN
step1       0.1328  0.0044  0.2612  0.0811  94.9287    0.1840
step2       0.0725 -0.1040  0.2490  0.0842  95.9751    0.2569
beta        0.5257 -0.2279  1.2792  0.5355  76.0628    0.0000
halfnorm    0.0848 -0.0673  0.2368  0.1289  95.0412    0.1987
negexp      0.1118 -0.1236  0.3472  0.1108  95.8573    0.3605
logistic    0.0993 -0.1417  0.3403  0.1147  95.6795    0.3140
power      -0.2579 -0.8122  0.2965  0.2623  86.8603    0.0017

Random-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0166 (SE = 0.0260)
tau (square root of estimated tau^2 value):      0.1289

Test for Heterogeneity:
LRT(df = 1) = 0.6500, p-val = 0.4201

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.5173  0.0689  7.5109  <.0001  0.3823  0.6523  *** 

Test for Selection Model Parameters:
LRT(df = 0) = 3.4836, p-val = NA

Selection Model Results:

                   k  estimate   se  zval  pval  ci.lb  ci.ub   
0    < p <= 0.05  18    1.0000  ---   ---   ---    ---    ---   
0.05 < p <= 0.1    2    0.9000  ---   ---   ---    ---    ---   
0.1  < p <= 0.5    3    0.7000  ---   ---   ---    ---    ---   
0.5  < p <= 1      0    0.5000  ---   ---   ---    ---    ---   

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 23; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.0162 (SE = 0.0276)
tau (square root of estimated tau^2 value):      0.1272

Test for Heterogeneity:
LRT(df = 1) = 0.5434, p-val = 0.4610

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.4820  0.0693  6.9582  <.0001  0.3462  0.6177  *** 

Test for Selection Model Parameters:
LRT(df = 0) = 6.0629, p-val = NA

Selection Model Results:

                   k  estimate   se  zval  pval  ci.lb  ci.ub   
0    < p <= 0.05  18    1.0000  ---   ---   ---    ---    ---   
0.05 < p <= 0.1    2    0.7000  ---   ---   ---    ---    ---   
0.1  < p <= 0.5    3    0.5000  ---   ---   ---    ---    ---   
0.5  < p <= 1      0    0.3000  ---   ---   ---    ---    ---   

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

Without selection the mean effect of red is 0.207 (95% interval 0.119 to 0.295). The step, half-normal, negative exponential and logistic selection models all pull it towards zero:
0.133 with one cutpoint, 0.073 with two, and 0.085, 0.112 and 0.099 for the half-normal, negative exponential and logistic functions. The power and beta functions do not behave like this, as described below.
In the one-cutpoint model a non-significant result is estimated to be 0.55 times as likely to be in the data as a significant one, but the profile likelihood interval
for that weight runs from 0.22 to 1.33 and includes 1, and the likelihood ratio test of the weight gives p = 0.18. So the data are compatible
with a good deal of selection and also with none.

### Profile likelihood for the one-cutpoint model

| Profile likelihood for the one-cutpoint model | Python |
|---|---|
| Weight of studies with p > 0.025: estimate | 0.548454 |
| Weight of studies with p > 0.025: CI lower | 0.222243 |
| Weight of studies with p > 0.025: CI upper | 1.32834 |
| tau^2: estimate | 0.0811283 |
| tau^2: CI lower | 0.0406534 |
| tau^2: CI upper | 0.14764 |
| Log-likelihood with the weight fixed at 0.1 | -51.1165 |
| Log-likelihood with the weight fixed at 0.5 | -44.485 |
| Log-likelihood with the weight fixed at 1 | -45.3467 |
| Log-likelihood with the weight fixed at 1.5 | -46.952 |
| Log-likelihood with the weight fixed at 2 | -48.5848 |

### Estimated relative likelihood of selection at chosen p values

| Estimated relative likelihood of selection at chosen p values | Python |
|---|---|
| Step (0.025, 0.5), p near 0.025 | 1 |
| Step (0.025, 0.5), p near 0.1 | 0.50223 |
| Step (0.025, 0.5), p near 0.5 | 0.50223 |
| Step (0.025, 0.5), p near 1 | 0.341002 |
| Half-normal, p near 0.025 | 0.999356 |
| Half-normal, p near 0.1 | 0.989743 |
| Half-normal, p near 0.5 | 0.772798 |
| Half-normal, p near 1 | 0.357404 |
| Negative exponential, p near 0.025 | 0.98155 |
| Negative exponential, p near 0.1 | 0.928219 |
| Negative exponential, p near 0.5 | 0.689053 |
| Negative exponential, p near 1 | 0.475148 |
| Logistic, p near 0.025 | 0.983659 |
| Logistic, p near 0.1 | 0.934725 |
| Logistic, p near 0.5 | 0.68432 |
| Logistic, p near 1 | 0.426294 |
| Power, p near 0.025 | 0.985176 |
| Power, p near 0.1 | 0.939753 |
| Power, p near 0.5 | 0.66437 |
| Power, p near 1 | 0.00113382 |

### Figure: Estimated selection functions

![Estimated selection functions, Python](selection-models_files/selection_functions_Python.png)

Each curve is the estimated chance of selection relative to a study with a p value near zero. The ticks at the bottom are the observed one-sided p values. The beta function is left out of the figure: with both parameters above 1 its weight is zero at p = 0, so it has no reference point at the left edge.

### Figure: Profile likelihood of the weight in the one-cutpoint model

![Profile likelihood of the weight in the one-cutpoint model, Python](selection-models_files/profile_delta_Python.png)

The solid vertical line is the estimate, the dotted lines are the 95% profile likelihood limits, and the dashed line is the log-likelihood at which the limits are read off.

## How to read this

The step, half-normal, negative exponential and logistic selection functions all lower the pooled mean, to between 0.07 and 0.13, and none of the tests of selection is significant (p = 0.18, 0.26, 0.20, 0.36 and 0.31). A selection model is best read as a sensitivity analysis: how much could the conclusion change under a plausible selection process? Extra cutpoints do not help, because the second does not improve the fit (p = 0.33) and each further weight rests on fewer studies. The power function gives a negative mean (-0.26, interval -0.81 to 0.30) with a much larger tau^2 (0.26), and the beta function a mean of 0.53 (interval -0.23 to 1.28), so the answer depends on the shape assumed for the selection.

Wolfgang Viechtbauer's reference pages for the functions used here: [`selmodel`](https://wviechtb.github.io/metafor/reference/selmodel.html).

## Not yet available

| Option | Python |
|---|---|
| `type = "stepcon"` (step function with constrained weights) | not implemented when this page was run (fits now; see the update below) |
| optimizer "BFGS" (the default) | runs |
| optimizer "Nelder-Mead" | runs |
| optimizer "nlminb" | runs |
| optimizer "nlm" | not implemented |
| optimizer "bobyqa" | not implemented |
| optimizer "ucminf" | not implemented |
| optimizer "nloptr" | not implemented |
| plot with `ci = "wald"` | runs |
| plot with a bootstrap interval, seed 1234 | runs |
| plot with a bootstrap interval, R-style draws passed as `dsim` | not tested |

- **Optimisers.** Python offers "BFGS" (the default), "Nelder-Mead" and "nlminb", and the R check page of this lesson holds the comparison with R. The R options "nlm", "bobyqa" and "nloptr" are not available in Python. In R, "ucminf" did not converge on this model.

Everything else on this page runs in R and in Python.

## Credit

Inspired by the selection model examples of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/metafor and the `selmodel` help page, https://wviechtb.github.io/metafor/reference/selmodel.html); see the original for the R version. References: Hedges, L. V. (1992). Modeling publication selection effects in meta-analysis. Statistical Science, 7, 246-255.
Vevea, J. L. and Hedges, L. V. (1995). A general linear model for estimating effect size in the presence of publication bias. Psychometrika, 60, 419-435.
Vevea, J. L. and Woods, C. M. (2005). Publication bias in research synthesis: sensitivity analysis using a priori weight functions. Psychological Methods, 10, 428-443.
Preston, C., Ashby, D. and Smyth, R. (2004). Adjusting for publication bias: modelling the selection process. Journal of Evaluation in Clinical Practice, 10, 313-322.
Citkowicz, M. and Vevea, J. L. (2017). A parsimonious weight function for modeling publication bias. Psychological Methods, 22, 28-41.
Lehmann, G. K., Elliot, A. J. and Calin-Jageman, R. J. (2018). Meta-analysis of the effect of red on perceived attractiveness. Evolutionary Psychology, 16(4).
Baskerville, N. B., Liddy, C. and Hogg, W. (2012). Systematic review and meta-analysis of practice facilitation within primary care settings. Annals of Family Medicine, 10, 63-74.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
