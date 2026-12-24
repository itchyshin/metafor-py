# Is the pooled effect inflated by publication bias?

## Description

**The question.** Studies with small samples and unimpressive results are less likely to be published. If that happens, the studies we can find overestimate the effect, and a funnel plot of effect size against precision looks lopsided. How strong is the evidence of such a pattern here, and how much would the pooled effect change if we allowed for it?

We use the 37 studies of `dat.hackshaw1998` (lung cancer in non-smoking women and exposure to a partner's smoking; the effect size is the log odds ratio, already stored as `yi` with its sampling variance `vi`). The page covers five tools:

| Tool | What it does | Function |
|---|---|---|
| Funnel plot | Effect size against standard error (or precision), with a reference line (here at zero) and significance contours | `funnel` |
| Regression and rank tests | Test whether effect size is related to standard error or sampling variance (regression), or to the ranks (Kendall's tau) | `regtest`, `ranktest` |
| Trim and fill | Estimates how many studies are missing on one side, adds them, and re-estimates the pooled effect | `trimfill` |
| Fail-safe N and excess significance | How many null results would overturn the finding; whether there are more significant studies than their power predicts | `fsn`, `tes` |
| Selection models | Model the chance that a study is reported as a function of its p-value, and estimate the effect allowing for that | `selmodel` |

Versions: R metafor 5.3-4, Python metafor 5.3.4.dev0, Julia Metafor 0.1.0 (development versions of both translations).

## Steps

**Step 1. Fit the random-effects model** with the default REML estimator. Every tool below starts from this fit. The selection models refit it by maximum likelihood (in all three languages), so their tau^2 values are maximum likelihood estimates and differ from the REML tau^2.

**Step 2. Draw funnel plots.** Three variants: the standard error on the vertical axis with contours for p = 0.10, 0.05 and 0.01; the same plot after trim and fill (added studies drawn in light grey); and the precision (inverse standard error) on the vertical axis.

**Step 3. Test for asymmetry.** Regression tests with the standard error and with the sampling variance as predictor, a classical weighted regression with a t test, and the rank correlation test.

**Step 4. Trim and fill** with two estimators of the number of missing studies, `L0` (the default) and `R0`.

**Step 5. Fail-safe N and the test of excess significance.**

**Step 6. Selection models.** A step function with one cutpoint at p = 0.025 (one-sided), and three smooth selection functions: negative exponential, half-normal and logistic. The estimated selection function of the negative exponential model is drawn with `plot` (R) and `plot_selmodel` (Python and Julia).

### R

```r
library(metafor)
options(digits = 10)

dat <- dat.hackshaw1998
res <- rma(yi, vi, data = dat)                       # random-effects model, REML
cat("random-effects fit", res$beta, res$se, res$tau2, "\n")

# regression tests for funnel plot asymmetry
rt <- regtest(res, predictor = "sei")
cat("regtest sei", rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub, "\n")
rt <- regtest(res, predictor = "vi")
cat("regtest vi", rt$zval, rt$pval, rt$est, rt$ci.lb, rt$ci.ub, "\n")
rt <- regtest(res, model = "lm")                     # classical weighted regression, t test
cat("regtest lm", rt$zval, rt$pval, rt$ddf, rt$est, rt$ci.lb, rt$ci.ub, "\n")

# rank correlation test
rk <- ranktest(res)
cat("ranktest", rk$tau, rk$pval, "\n")

# trim and fill
tf <- trimfill(res)                                  # estimator "L0" is the default
cat("trimfill L0", tf$k0, tf$se.k0, tf$beta, tf$ci.lb, tf$ci.ub, "\n")
tf <- trimfill(res, estimator = "R0")
cat("trimfill R0", tf$k0, tf$se.k0, tf$beta, tf$ci.lb, tf$ci.ub, "\n")

# fail-safe N
for (ty in c("Rosenthal", "Orwin", "Rosenberg", "General")) {
  fs <- fsn(yi, vi, data = dat, type = ty)
  cat("fsn", ty, fs$fsnum, "\n")
}

# test of excess significance
te <- tes(res)
cat("tes", te$O, te$E, te$OEratio, te$X2, te$pval, te$theta.lim, "\n")

# selection models
sm <- selmodel(res, type = "stepfun", steps = 0.025)
cat("selmodel stepfun", sm$beta, sm$tau2, sm$delta[2], sm$se.delta[2], sm$LRT, sm$LRTp, "\n")
for (ty in c("negexp", "halfnorm", "logistic")) {
  sm <- selmodel(res, type = ty)
  cat("selmodel", ty, sm$beta, sm$tau2, sm$delta, sm$se.delta, sm$LRT, sm$LRTp, "\n")
}
```

### Python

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

### Julia

```julia
using Metafor

d = load_dataset("dat.hackshaw1998")
res = rma(d.yi, d.vi)                                # random-effects model, REML
println("random-effects fit ", res.beta, " ", res.se, " ", res.tau2)

# regression tests for funnel plot asymmetry
rt = regtest(res; predictor = "sei")
println("regtest sei ", rt.zval, " ", rt.pval, " ", rt.est, " ", rt.ci_lb, " ", rt.ci_ub)
rt = regtest(res; predictor = "vi")
println("regtest vi ", rt.zval, " ", rt.pval, " ", rt.est, " ", rt.ci_lb, " ", rt.ci_ub)
rt = regtest(res; model = "lm")                      # classical weighted regression, t test
println("regtest lm ", rt.zval, " ", rt.pval, " ", rt.ddf, " ", rt.est, " ", rt.ci_lb, " ", rt.ci_ub)

# rank correlation test
rk = ranktest(res)
println("ranktest ", rk.tau, " ", rk.pval)

# trim and fill
tf = trimfill(res)                                   # estimator "L0" is the default
println("trimfill L0 ", tf.k0, " ", tf.se_k0, " ", tf.beta, " ", tf.ci_lb, " ", tf.ci_ub)
tf = trimfill(res; estimator = "R0")
println("trimfill R0 ", tf.k0, " ", tf.se_k0, " ", tf.beta, " ", tf.ci_lb, " ", tf.ci_ub)

# fail-safe N
for ty in ["Rosenthal", "Orwin", "Rosenberg", "General"]
    fs = fsn(d.yi; vi = d.vi, type = ty)
    println("fsn ", ty, " ", fs.fsnum)
end

# test of excess significance
te = tes(res)
println("tes ", te.O, " ", te.E, " ", te.OEratio, " ", te.X2, " ", te.pval, " ", te.theta_lim)

# selection models
sm = selmodel(res; type = "stepfun", steps = [0.025])
println("selmodel stepfun ", sm.beta, " ", sm.tau2, " ", sm.delta[2], " ", sm.se_delta[2], " ", sm.LRT, " ", sm.LRTp)
for ty in ["negexp", "halfnorm", "logistic"]
    s = selmodel(res; type = ty)
    println("selmodel ", ty, " ", s.beta, " ", s.tau2, " ", s.delta, " ", s.se_delta, " ", s.LRT, " ", s.LRTp)
end
```

### Code for the figures (Steps 2 and 6)

The figures below came from the following calls, run in each language (the scripts `figures-r.R`, `figures-py.py` and `figures-jl.jl` also save them as images).

```r
res <- rma(yi, vi, data = dat.hackshaw1998)
tf <- trimfill(res)
funnel(res, level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
funnel(tf,  level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
funnel(res, yaxis = "seinv", level = c(90, 95, 99), shade = c("white", "gray55", "gray75"), refline = 0, xlab = "Log odds ratio")
plot(selmodel(res, type = "negexp"))
```

```python
res = m.rma(yi, vi)
tf = m.trimfill(res)
m.funnel(res, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.funnel(tf, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.funnel(res, yaxis="seinv", level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab="Log odds ratio")
m.plot_selmodel(m.selmodel(res, type="negexp"))
```

```julia
using Metafor, CairoMakie                             # CairoMakie writes the image files
using Metafor: funnel_trace, render_trace             # not exported
res = rma(d.yi, d.vi)
tf = trimfill(res)
shade = ["white", "gray55", "gray75"]
render_trace(funnel_trace(res; level = [90, 95, 99], shade = shade, refline = 0, xlab = "Log odds ratio"); file = "funnel-contour.png")
render_trace(funnel_trace(tf; level = [90, 95, 99], shade = shade, refline = 0, xlab = "Log odds ratio"); file = "funnel-trimfill.png")
render_trace(funnel_trace(res; yaxis = "seinv", level = [90, 95, 99], shade = shade, refline = 0, xlab = "Log odds ratio"); file = "funnel-precision.png")
render_trace(plot_selmodel(selmodel(res; type = "negexp"); draw = false).trace; file = "selmodel-negexp.png")
```

In Python the calls are made with `draw=False` and the recorded drawing is rendered to an image with `metafor.plot_render.render`; in Julia the plain `funnel(res)` was not used for the figures, because the drawing is made by recording the call with `funnel_trace` and rendering it, as shown. The scripts hold the exact code, including the image sizes.

## Results

### Funnel plots

Standard error axis with significance contours (R, Python, Julia):

| R | Python | Julia |
|---|---|---|
| ![Funnel plot, R](img/funnel-contour-r.png) | ![Funnel plot, Python](img/funnel-contour-py.png) | ![Funnel plot, Julia](img/funnel-contour-jl.png) |

After trim and fill (R and Python draw the added studies as light grey circles with a black outline; Julia draws them as solid black circles, the same as the observed studies, so in the Julia figure they cannot be told apart; see "What Python and Julia cannot do yet" below):

| R | Python | Julia |
|---|---|---|
| ![Trim and fill funnel, R](img/funnel-trimfill-r.png) | ![Trim and fill funnel, Python](img/funnel-trimfill-py.png) | ![Trim and fill funnel, Julia](img/funnel-trimfill-jl.png) |

Precision axis:

| R | Python | Julia |
|---|---|---|
| ![Funnel plot, precision axis, R](img/funnel-precision-r.png) | ![Funnel plot, precision axis, Python](img/funnel-precision-py.png) | ![Funnel plot, precision axis, Julia](img/funnel-precision-jl.png) |

The positions of the points and the contour lines agree across languages. Small cosmetic differences remain: the shading outside the outermost contour is a lighter grey in Python and Julia than in R, and axis tick labels differ slightly. Figures are judged by eye; no numbers were extracted from them. The plots mark a reference line at zero, not the pooled estimate.

Selection function of the negative exponential model (relative likelihood that a study is reported, against its one-sided p-value):

| R | Python | Julia |
|---|---|---|
| ![Selection function, R](img/selmodel-negexp-r.png) | ![Selection function, Python](img/selmodel-negexp-py.png) | ![Selection function, Julia](img/selmodel-negexp-jl.png) |

The three curves agree. R and Python mark the observed p-values as a rug along the bottom axis; the Julia figure has no rug (see below).

### The random-effects model

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log odds ratio | 0.21889 | 0.21889 | 0.21889 | 1.7e-16 | ok |
| standard error | 0.0493958 | 0.0493958 | 0.0493958 | 7.6e-17 | ok |
| tau^2 | 0.0223952 | 0.0223952 | 0.0223952 | 8.0e-17 | ok |
| I^2 (%) | 29.57 | 29.57 | 29.57 | 3.6e-14 | ok |

### Tests for funnel plot asymmetry

| Test | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| regression on standard error: test statistic | 2.10551 | 2.10551 | 2.10551 | 4.9e-15 | ok |
| regression on standard error: p-value | 0.0352472 | 0.0352472 | 0.0352472 | 2.0e-16 | ok |
| regression on standard error: limit estimate (effect at standard error zero) | 0.0216097 | 0.0216097 | 0.0216097 | 1.7e-16 | ok |
| regression on standard error: limit estimate, CI lower | -0.177442 | -0.177442 | -0.177442 | 3.6e-16 | ok |
| regression on standard error: limit estimate, CI upper | 0.220661 | 0.220661 | 0.220661 | 7.5e-16 | ok |
| regression on sampling variance: test statistic | 1.83961 | 1.83961 | 1.83961 | 2.7e-15 | ok |
| regression on sampling variance: p-value | 0.0658259 | 0.0658259 | 0.0658259 | 4.0e-16 | ok |
| regression on sampling variance: limit estimate (effect at standard error zero) | 0.140547 | 0.140547 | 0.140547 | 1.9e-16 | ok |
| regression on sampling variance: limit estimate, CI lower | 0.0194981 | 0.0194981 | 0.0194981 | 3.9e-16 | ok |
| regression on sampling variance: limit estimate, CI upper | 0.261596 | 0.261596 | 0.261596 | 5.0e-16 | ok |
| weighted regression (t test): test statistic | 2.38241 | 2.38241 | 2.38241 | 4.4e-15 | ok |
| weighted regression (t test): p-value | 0.0227642 | 0.0227642 | 0.0227642 | 2.1e-17 | ok |
| weighted regression (t test): limit estimate (effect at standard error zero) | 0.00503732 | 0.00503732 | 0.00503732 | 1.1e-16 | ok |
| weighted regression (t test): limit estimate, CI lower | -0.169354 | -0.169354 | -0.169354 | 5.6e-17 | ok |
| weighted regression (t test): limit estimate, CI upper | 0.179428 | 0.179428 | 0.179428 | 1.7e-16 | ok |
| rank correlation: Kendall's tau | 0.144144 | 0.144144 | 0.144144 | 1.4e-16 | ok |
| rank correlation: p-value | 0.215688 | 0.215688 | 0.215688 | 2.3e-15 | ok |

### Trim and fill

| Estimator and quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| L0: missing studies (k0) | 7 | 7 | 7 | 0.0e+00 | ok |
| L0: standard error of k0 | 4.03994 | 4.03994 | 4.03994 | 4.4e-15 | ok |
| L0: adjusted log odds ratio | 0.174471 | 0.174471 | 0.174471 | 1.4e-16 | ok |
| L0: CI lower | 0.0795467 | 0.0795467 | 0.0795467 | 2.5e-16 | ok |
| L0: CI upper | 0.269396 | 0.269396 | 0.269396 | 2.2e-16 | ok |
| L0: tau^2 after filling | 0.0244557 | 0.0244557 | 0.0244557 | 3.5e-17 | ok |
| R0: missing studies (k0) | 7 | 7 | 7 | 0.0e+00 | ok |
| R0: standard error of k0 | 4 | 4 | 4 | 0.0e+00 | ok |
| R0: adjusted log odds ratio | 0.174471 | 0.174471 | 0.174471 | 1.4e-16 | ok |
| R0: CI lower | 0.0795467 | 0.0795467 | 0.0795467 | 2.5e-16 | ok |
| R0: CI upper | 0.269396 | 0.269396 | 0.269396 | 2.2e-16 | ok |
| R0: tau^2 after filling | 0.0244557 | 0.0244557 | 0.0244557 | 3.5e-17 | ok |

### Fail-safe N and test of excess significance

| Quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| fail-safe N, Rosenthal | 393 | 393 | 393 | 0.0e+00 | ok |
| fail-safe N, Orwin | 37 | 37 | 37 | 0.0e+00 | ok |
| fail-safe N, Rosenberg | 202 | 202 | 202 | 0.0e+00 | ok |
| fail-safe N, General | 112 | 112 | 112 | 0.0e+00 | ok |
| excess significance: observed significant | 7 | 7 | 7 | 0.0e+00 | ok |
| excess significance: expected significant | 7.02442 | 7.02442 | 7.02442 | 4.0e-14 | ok |
| excess significance: observed / expected | 0.996524 | 0.996524 | 0.996524 | 5.4e-15 | ok |
| excess significance: chi-square | 0.000104776 | 0.000104776 | 0.000104776 | 3.0e-16 | ok |
| excess significance: p-value | 0.504084 | 0.504084 | 0.504084 | 5.7e-15 | ok |
| excess significance: limit estimate (effect size at which this test's p-value is 0.10) | 0.102834 | 0.102834 | 0.102834 | 1.8e-15 | ok |

### Selection models

| Model and quantity | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| stepfun: adjusted log odds ratio | 0.194402 | 0.194402 | 0.194402 | 6.4e-11 | ok |
| stepfun: standard error | 0.0797835 | 0.0797835 | 0.0797835 | 1.2e-11 | ok |
| stepfun: tau^2 | 0.0166226 | 0.0166226 | 0.0166226 | 1.2e-13 | ok |
| stepfun: selection parameter (delta) | 0.764395 | 0.764395 | 0.764395 | 4.7e-12 | ok |
| stepfun: standard error of delta | 0.598938 | 0.598938 | 0.598938 | 3.7e-10 | ok |
| stepfun: likelihood ratio test | 0.117053 | 0.117053 | 0.117053 | 2.8e-14 | ok |
| stepfun: p-value | 0.732253 | 0.732253 | 0.732253 | 3.2e-14 | ok |
| negexp: adjusted log odds ratio | 0.00488639 | 0.00488639 | 0.00488639 | 6.9e-13 | ok |
| negexp: standard error | 0.155763 | 0.155763 | 0.155763 | 1.6e-07 | ok |
| negexp: tau^2 | 0.0262173 | 0.0262173 | 0.0262173 | 1.3e-14 | ok |
| negexp: selection parameter (delta) | 2.77678 | 2.77678 | 2.77678 | 3.1e-12 | ok |
| negexp: standard error of delta | 1.54162 | 1.54162 | 1.54162 | 1.3e-06 | differs by 1.3e-06 (see Compared with R) |
| negexp: likelihood ratio test | 4.1277 | 4.1277 | 4.1277 | 3.6e-15 | ok |
| negexp: p-value | 0.0421866 | 0.0421866 | 0.0421866 | 1.6e-16 | ok |
| halfnorm: adjusted log odds ratio | 0.101111 | 0.101111 | 0.101111 | 4.1e-13 | ok |
| halfnorm: standard error | 0.117468 | 0.117468 | 0.117468 | 3.2e-10 | ok |
| halfnorm: tau^2 | 0.032102 | 0.032102 | 0.032102 | 7.8e-14 | ok |
| halfnorm: selection parameter (delta) | 2.02868 | 2.02868 | 2.02868 | 8.3e-12 | ok |
| halfnorm: standard error of delta | 1.41262 | 1.41262 | 1.41262 | 3.0e-09 | ok |
| halfnorm: likelihood ratio test | 2.53366 | 2.53366 | 2.53366 | 1.6e-14 | ok |
| halfnorm: p-value | 0.111441 | 0.111441 | 0.111441 | 1.2e-15 | ok |
| logistic: adjusted log odds ratio | 0.0323878 | 0.0323878 | 0.0323878 | 1.1e-10 | ok |
| logistic: standard error | 0.15022 | 0.15022 | 0.15022 | 2.4e-09 | ok |
| logistic: tau^2 | 0.0291904 | 0.0291904 | 0.0291904 | 8.3e-14 | ok |
| logistic: selection parameter (delta) | 3.19687 | 3.19687 | 3.19687 | 7.2e-11 | ok |
| logistic: standard error of delta | 1.54013 | 1.54013 | 1.54013 | 1.9e-08 | ok |
| logistic: likelihood ratio test | 3.6887 | 3.6887 | 3.6887 | 1.0e-14 | ok |
| logistic: p-value | 0.0547823 | 0.0547823 | 0.0547823 | 3.7e-16 | ok |

## Compared with R

All 141 numbers saved for this page were compared with R (values that do not exist in any of the three languages, such as R^2 for a model without moderators, are left out); the largest absolute difference is 1.3e-06. These differ by more than 1e-6: standard error of delta, negative exponential model (Python, 1.3e-06), standard error of delta, negative exponential model (Julia, 1.3e-06). Every other number agrees with R to 1.6e-07 or better. Largest absolute difference by step:

| Step | Numbers compared | Largest absolute difference, Python | Largest absolute difference, Julia | Quantity with the largest difference |
|---|---:|---|---|---|
| Pooled model | 15 | 3.6e-14 | 4.3e-14 | Q of the random-effects model |
| Regression tests | 16 | 4.9e-15 | 4.0e-15 | test statistic of the regression on the standard error |
| Rank test | 2 | 2.3e-15 | 7.5e-16 | p-value of the rank correlation test |
| Trim and fill | 62 | 3.9e-14 | 5.0e-14 | Q after trim and fill (L0) |
| Fail-safe N | 7 | 1.2e-20 | 2.9e-20 | p-value of the general fail-safe N |
| Excess significance | 6 | 9.8e-15 | 4.0e-14 | expected number of significant studies |
| Selection models | 33 | 1.3e-06 | 1.3e-06 | standard error of delta, negative exponential model |

The selection model standard errors come from a numerical Hessian, which is why they agree to fewer digits than the point estimates.

### What Python and Julia cannot do yet

- **Julia, trim-and-fill funnel plot.** The added studies are drawn as solid black circles instead of light grey ones, so they cannot be told apart from the observed studies. The positions are right.
- **Julia, selection function plot.** `plot_selmodel` records the rug of observed p-values, but `render_trace` does not draw it, so the Julia figure lacks the rug.
- **Julia, fail-safe N.** The positional form `fsn(d.yi, d.vi; type = ...)` fails with a method error because the data set columns are vectors that allow missing values (`Vector{Union{Missing, Float64}}`). The keyword form `fsn(d.yi; vi = d.vi, type = ...)`, used on this page, works.

## How to read it

- **The funnel plot is lopsided, but not dramatically.** The pooled log odds ratio is 0.219 (95% interval 0.122 to 0.316). The plots draw a reference line at zero, not at the pooled value, so picture a vertical line at 0.22: several small, imprecise studies lie to the right of it and few lie to the left, which is where trim and fill adds its studies. A funnel plot is a visual hint, not a test.
- **The asymmetry tests lean towards asymmetry, mildly, and do not agree with each other.** Regression on the standard error gives z = 2.11, p = 0.035; on the sampling variance p = 0.066; the weighted regression with a t test p = 0.023; the rank correlation test has Kendall's tau = 0.14, p = 0.22. Two are under 0.05, one is just over it, and the rank test is well over (it has little power with 37 studies). Treat this as borderline evidence of a small-study effect, and do not decide by which p-value crosses 0.05.
- **The limit estimate says how much the asymmetry could matter, but it is imprecise.** It is the predicted effect for a study with a standard error of zero. Here it is 0.022, much lower than the pooled 0.219, but its interval (-0.18 to 0.22) is wide and its upper end reaches the pooled value, so the limit estimate is lower, but the data do not show that it is far lower. With the sampling variance as predictor the limit estimate is 0.141. The two differ a lot, which shows how sensitive an extrapolation to "infinite precision" is to the chosen form; the standard error version is known to be biased downward when the true effect is not zero, and the sampling variance version less so.
- **Asymmetry is not proof of publication bias.** Heterogeneity (tau^2 is 0.022, I^2 is 30%), differences in study design between small and large studies, and chance can all tilt a funnel plot.
- **Trim and fill suggests 7 missing studies on the left** (standard error 4.0); the `R0` estimator gives the same count. Adding them moves the pooled log odds ratio from 0.219 to 0.174 (interval 0.080 to 0.269). The effect shrinks by about 20% and stays clearly above zero. Use trim and fill as a sensitivity check, not as a corrected estimate: it assumes the asymmetry is entirely due to selection.
- **Fail-safe N is large (393 by Rosenthal's method) but says little.** It counts null studies needed to bring the combined p-value above 0.05, ignores heterogeneity and the size of the effect, and does not test for bias. The other versions range from 37 to 202. Prefer the other tools.
- **The test of excess significance finds no excess, but that is weak evidence.** 7 studies are significant and 7.0 are expected from their power at the pooled effect (p = 0.50). The test has little power when, as here, most studies have low power, and the power is computed at the pooled estimate, which would itself be too large if results had been selected; both make the test conservative. Finding no excess does not show that there was no selection. The table also gives this test's own limit estimate (0.103), which is not the regression's limit estimate above: it is the true effect size at which the test would have p = 0.10, so the observed number of significant studies would count as an excess (at that level) only if the true effect were below about 0.10.
- **The selection models give a wide range of answers.** The step function with one cutpoint gives an adjusted log odds ratio of 0.194 and no evidence of selection (p = 0.73). The negative exponential model gives borderline evidence of selection: the likelihood ratio test has p = 0.042, but the Wald test of the same parameter has p = 0.072, and the parameter is tested at the edge of its allowed range (delta = 0), where neither p-value is exact. Its adjusted effect is 0.005, close to zero, but with a wide interval (-0.30 to 0.31) that also includes the pooled value; the half-normal and logistic models give 0.101 and 0.032, with p = 0.11 and 0.055. With 37 studies these models carry little information about the selection process, so the adjusted values show how far the estimate could move, not where it truly lies.
- **Bottom line.** Every adjustment points the same way (lower). The step function model, which finds no evidence of selection, lowers the estimate by about 11%, trim and fill by about 20%, and the negative exponential selection model removes nearly all of it. A fair report says the evidence of bias is borderline and that the conclusion that the effect is positive is not robust to the stronger selection scenarios.
