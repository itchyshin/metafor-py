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

## Output

What the code above prints:

```text
random-effects fit [0.21888977] [0.04939579] 0.02239517493128792
regtest sei 2.1055070024313447 0.035247198423027495 0.021609667878164235 -0.17744167387677065 0.22066100963309912
regtest vi 1.839607373815951 0.0658259010168085 0.14054684231394285 0.0194981323718494 0.2615955522560363
regtest lm 2.3824144166025643 0.02276419970340669 35 0.005037323075463597 -0.16935367122428294 0.17942831737521012
ranktest 0.14414414414414414 0.2156881246696123
trimfill L0 7 4.039937260046916 [0.17447117] [0.07954674] [0.2693956]
trimfill R0 7 4.0 [0.17447117] [0.07954674] [0.2693956]
fsn Rosenthal 393.0
fsn Orwin 37.0
fsn Rosenberg 202.0
fsn General 112.0
tes 7 7.0244184718049105 0.9965237731916282 0.00010477572921915179 0.5040835025207542 0.10283370342677209
selmodel stepfun [0.19440154] 0.016622629712481487 0.7643952430312769 0.5989381987525157 0.11705272748246287 0.7322532918273605
selmodel negexp [0.00488639] 0.026217277234634243 [2.77677842] [1.54162094] 4.127702396899533 0.0421865910856211
selmodel halfnorm [0.10111117] 0.032101963477261984 [2.02868338] [1.41262153] 2.5336618708308087 0.11144132599183898
selmodel logistic [0.03238775] 0.029190412710735837 [3.19686912] [1.54012655] 3.6886984682368933 0.05478234869617624
```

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


## How to read this

The pooled log odds ratio is 0.219 (95% interval 0.122 to 0.316). The plots draw a reference line at zero, not at the pooled value, so picture a vertical line at 0.22: several small, imprecise studies lie to the right of it and few lie to the left, which is where trim and fill adds its studies. A funnel plot is a visual hint, not a test. Regression on the standard error gives z = 2.11, p = 0.035; on the sampling variance p = 0.066; the weighted regression with a t test p = 0.023; the rank correlation test has Kendall's tau = 0.14, p = 0.22. Two are under 0.05, one is just over it, and the rank test is well over (it has little power with 37 studies). Treat this as borderline evidence of a small-study effect, and do not decide by which p-value crosses 0.05.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:funnel_plot_variations).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
