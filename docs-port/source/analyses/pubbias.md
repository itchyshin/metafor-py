# Is the pooled effect inflated by publication bias?

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Is the pooled effect inflated by publication bias?</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:funnel_plot_variations).

Checked against R <code>metafor</code> 5.3-4: 71 values, 1 of them above the tolerance of the check (largest difference 1.3e-06). The recorded reason is on the [details page](../r-check/analyses/pubbias.md).

## Description

**The question.** Studies with small samples and unimpressive results are less likely to be published. If that happens, the studies we can find overestimate the effect, and a funnel plot of effect size against precision looks lopsided. How strong is the evidence of such a pattern here, and how much would the pooled effect change if we allowed for it?

We use the 37 studies of `dat.hackshaw1998` (lung cancer in non-smoking women and exposure to a partner's smoking; the effect size is the log odds ratio, already stored as `yi` with its sampling variance `vi`). The page covers five tools:

## Code

**Step 1. Fit the random-effects model** with the default REML estimator. Every tool below starts from this fit.

**Step 2. Draw funnel plots.** Three variants: the standard error on the vertical axis with contours for p = 0.10, 0.05 and 0.01; the same plot after trim and fill (added studies drawn in light grey); and the precision (inverse standard error) on the vertical axis.

**Step 3. Test for asymmetry.** Regression tests with the standard error and with the sampling variance as predictor, a classical weighted regression with a t test, and the rank correlation test.

**Step 4. Trim and fill** with two estimators of the number of missing studies, `L0` (the default) and `R0`.

**Step 5. Fail-safe N and the test of excess significance.**

**Step 6. Selection models.** A step function with one cutpoint at p = 0.025 (one-sided), and three smooth selection functions: negative exponential, half-normal and logistic. The estimated selection function of the negative exponential model is drawn with `plot` (R) and `plot_selmodel` (Python).

```python
import numpy as np
import metafor as m

d = m.load_dataset("dat.hackshaw1998")
yi, vi = np.asarray(d["yi"]), np.asarray(d["vi"])
res = m.rma(yi, vi)                                  # random-effects model, REML
print("random-effects fit", res.beta, res.se, res.tau2)

# regression tests for funnel plot asymmetry
rt = m.regtest(res, predictor="sei")
print("regtest sei", rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
rt = m.regtest(res, predictor="vi")
print("regtest vi", rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
rt = m.regtest(res, model="lm")                      # classical weighted regression, t test
print("regtest lm", rt.zval, rt.pval, rt.ddf, rt.est, rt.ci_lb, rt.ci_ub)

# rank correlation test
rk = m.ranktest(res)
print("ranktest", rk.tau, rk.pval)

# trim and fill
tf = m.trimfill(res)                                 # estimator "L0" is the default
print("trimfill L0", tf.k0, tf.se_k0, tf.beta, tf.ci_lb, tf.ci_ub)
tf = m.trimfill(res, estimator="R0")
print("trimfill R0", tf.k0, tf.se_k0, tf.beta, tf.ci_lb, tf.ci_ub)

# fail-safe N
for ty in ["Rosenthal", "Orwin", "Rosenberg", "General"]:
    fs = m.fsn(yi, vi, type=ty)
    print("fsn", ty, fs.fsnum)

# test of excess significance
te = m.tes(res)
print("tes", te.O, te.E, te.OEratio, te.X2, te.pval, te.theta_lim)

# selection models
sm = m.selmodel(res, type="stepfun", steps=[0.025])
print("selmodel stepfun", sm.beta, sm.tau2, sm.delta[1], sm.se_delta[1], sm.LRT, sm.LRTp)
for ty in ["negexp", "halfnorm", "logistic"]:
    sm = m.selmodel(res, type=ty)
    print("selmodel", ty, sm.beta, sm.tau2, sm.delta, sm.se_delta, sm.LRT, sm.LRTp)
```

### Code for the figures (Steps 2 and 6)

```python
res = m.rma(yi, vi)
tf = m.trimfill(res)
m.funnel(res, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.funnel(tf, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.funnel(res, yaxis="seinv", level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.plot_selmodel(m.selmodel(res, type="negexp"))
```

In Python the calls are made with `draw=False` and the recorded drawing is rendered to an image with `metafor.plot_render.render`. The scripts hold the exact code, including the image sizes.

## Results

### Funnel plots

Standard error axis with significance contours:

![Funnel plot, Python](img/funnel-contour-py.png)

After trim and fill (the added studies are light grey circles with a black outline):

![Trim and fill funnel, Python](img/funnel-trimfill-py.png)

Precision axis:

![Funnel plot, precision axis, Python](img/funnel-precision-py.png)

The plots mark a reference line at zero, not the pooled estimate.

Selection function of the negative exponential model (relative likelihood that a study is reported, against its one-sided p-value):

![Selection function, Python](img/selmodel-negexp-py.png)

The observed p-values are marked as a rug along the bottom axis.

### The random-effects model

| Quantity | Python |
|---|---|
| Pooled log odds ratio | 0.21889 |
| standard error | 0.0493958 |
| tau^2 | 0.0223952 |
| I^2 (%) | 29.57 |

### Tests for funnel plot asymmetry

| Test | Python |
|---|---|
| regression on standard error: test statistic | 2.10551 |
| regression on standard error: p-value | 0.0352472 |
| regression on standard error: limit estimate (effect at standard error zero) | 0.0216097 |
| regression on standard error: limit estimate, CI lower | -0.177442 |
| regression on standard error: limit estimate, CI upper | 0.220661 |
| regression on sampling variance: test statistic | 1.83961 |
| regression on sampling variance: p-value | 0.0658259 |
| regression on sampling variance: limit estimate (effect at standard error zero) | 0.140547 |
| regression on sampling variance: limit estimate, CI lower | 0.0194981 |
| regression on sampling variance: limit estimate, CI upper | 0.261596 |
| weighted regression (t test): test statistic | 2.38241 |
| weighted regression (t test): p-value | 0.0227642 |
| weighted regression (t test): limit estimate (effect at standard error zero) | 0.00503732 |
| weighted regression (t test): limit estimate, CI lower | -0.169354 |
| weighted regression (t test): limit estimate, CI upper | 0.179428 |
| rank correlation: Kendall's tau | 0.144144 |
| rank correlation: p-value | 0.215688 |

### Trim and fill

| Estimator and quantity | Python |
|---|---|
| L0: missing studies (k0) | 7 |
| L0: standard error of k0 | 4.03994 |
| L0: adjusted log odds ratio | 0.174471 |
| L0: CI lower | 0.0795467 |
| L0: CI upper | 0.269396 |
| L0: tau^2 after filling | 0.0244557 |
| R0: missing studies (k0) | 7 |
| R0: standard error of k0 | 4 |
| R0: adjusted log odds ratio | 0.174471 |
| R0: CI lower | 0.0795467 |
| R0: CI upper | 0.269396 |
| R0: tau^2 after filling | 0.0244557 |

### Fail-safe N and test of excess significance

| Quantity | Python |
|---|---|
| fail-safe N, Rosenthal | 393 |
| fail-safe N, Orwin | 37 |
| fail-safe N, Rosenberg | 202 |
| fail-safe N, General | 112 |
| excess significance: observed significant | 7 |
| excess significance: expected significant | 7.02442 |
| excess significance: observed / expected | 0.996524 |
| excess significance: chi-square | 0.000104776 |
| excess significance: p-value | 0.504084 |
| excess significance: limit estimate (effect size at which this test's p-value is 0.10) | 0.102834 |

### Selection models

| Model and quantity | Python |
|---|---|
| stepfun: adjusted log odds ratio | 0.194402 |
| stepfun: standard error | 0.0797835 |
| stepfun: tau^2 | 0.0166226 |
| stepfun: selection parameter (delta) | 0.764395 |
| stepfun: standard error of delta | 0.598938 |
| stepfun: likelihood ratio test | 0.117053 |
| stepfun: p-value | 0.732253 |
| negexp: adjusted log odds ratio | 0.00488639 |
| negexp: standard error | 0.155763 |
| negexp: tau^2 | 0.0262173 |
| negexp: selection parameter (delta) | 2.77678 |
| negexp: standard error of delta | 1.54162 |
| negexp: likelihood ratio test | 4.1277 |
| negexp: p-value | 0.0421866 |
| halfnorm: adjusted log odds ratio | 0.101111 |
| halfnorm: standard error | 0.117468 |
| halfnorm: tau^2 | 0.032102 |
| halfnorm: selection parameter (delta) | 2.02868 |
| halfnorm: standard error of delta | 1.41262 |
| halfnorm: likelihood ratio test | 2.53366 |
| halfnorm: p-value | 0.111441 |
| logistic: adjusted log odds ratio | 0.0323878 |
| logistic: standard error | 0.15022 |
| logistic: tau^2 | 0.0291904 |
| logistic: selection parameter (delta) | 3.19687 |
| logistic: standard error of delta | 1.54013 |
| logistic: likelihood ratio test | 3.6887 |
| logistic: p-value | 0.0547823 |

## How to read this

The pooled log odds ratio is 0.219 (95% interval 0.122 to 0.316). The plots draw a reference line at zero, not at the pooled value, so picture a vertical line at 0.22: several small, imprecise studies lie to the right of it and few lie to the left, which is where trim and fill adds its studies. A funnel plot is a visual hint, not a test. Regression on the standard error gives z = 2.11, p = 0.035; on the sampling variance p = 0.066; the weighted regression with a t test p = 0.023; the rank correlation test has Kendall's tau = 0.14, p = 0.22. Two are under 0.05, one is just over it, and the rank test is well over (it has little power with 37 studies). Treat this as borderline evidence of a small-study effect, and do not decide by which p-value crosses 0.05.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:funnel_plot_variations).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
