# Equal-effects or random-effects? Standardised mean differences in nine trials

## Description

**The question.** The data set `dat.normand1999` holds nine trials that compared the length of hospital stay (in days) for patients treated in specialist stroke units with patients on conventional wards. Each trial reports a mean, a standard deviation and a sample size per group. Because the trials measure the same thing on the same scale, the raw mean difference would also work; here we use the standardised mean difference (Hedges' g, `measure = "SMD"`) to show the calculation that applies when scales differ.

Two models answer different questions:

- the **equal-effects model** asks: is there one common true effect, and what is it?
- the **random-effects model** asks: the true effect varies from trial to trial; what is its average, and how much does it vary?

We fit both to the same effect sizes and compare what changes: the estimate, its standard error, the weights each trial receives, and what we can say about a future trial.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the effect sizes** with `escalc` and `measure = "SMD"`. Each trial gives a standardised difference `yi` (stroke unit minus conventional care, so negative means a shorter stay) and its variance `vi`. All three languages print a warning that some standardised differences exceed 2 in absolute value. That warning is generic: it asks you to check that standard errors were not entered as standard deviations. Here one trial has a standardised difference of about -2.3 (the others lie between about -1.9 and 0.3), so the warning is triggered by one large effect. We keep all nine trials.

**Step 2. Fit `method = "EE"`** (equal effects) and **`method = "REML"`** (random effects). Both use the same `yi` and `vi`.

**Step 3. Compare weights.** Under equal effects each trial is weighted by 1/`vi`; under random effects by 1/(`vi` + tau^2). We compute the percentage weights ourselves in each language from `vi` and the fitted tau^2, so the comparison does not depend on how a package stores weights.

**Step 4. Look at the prediction interval** of the random-effects model, the range in which the true effect of a new trial would fall.

### R

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)

ee <- rma(yi, vi, data = dat, method = "EE")      # equal-effects model
re <- rma(yi, vi, data = dat, method = "REML")    # random-effects model

# percentage weight each study receives under the two models
wpct <- function(v) 100 * (1 / v) / sum(1 / v)
w_ee <- wpct(dat$vi)
w_re <- wpct(dat$vi + re$tau2)

pr <- predict(re)

cat("ee estimate", ee$beta, "\n")
cat("ee se", ee$se, "\n")
cat("ee QE", ee$QE, "\n")
cat("re estimate", re$beta, "\n")
cat("re se", re$se, "\n")
cat("re tau2", re$tau2, "\n")
cat("re I2", re$I2, "\n")
cat("weights ee_min", min(w_ee), "\n")
cat("weights ee_max", max(w_ee), "\n")
cat("weights re_min", min(w_re), "\n")
cat("weights re_max", max(w_re), "\n")
cat("pred pi.lb", pr$pi.lb, "\n")
cat("pred pi.ub", pr$pi.ub, "\n")
```

### Python

```python
import numpy as np
import metafor as m

d = m.load_dataset("dat.normand1999")
dat = m.escalc(measure="SMD", m1i=d["m1i"], sd1i=d["sd1i"], n1i=d["n1i"],
               m2i=d["m2i"], sd2i=d["sd2i"], n2i=d["n2i"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

ee = m.rma(yi, vi, method="EE")      # equal-effects model
re = m.rma(yi, vi, method="REML")    # random-effects model

# percentage weight each study receives under the two models
wpct = lambda v: 100 * (1 / v) / np.sum(1 / v)
w_ee = wpct(vi)
w_re = wpct(vi + re.tau2)

pr = m.predict(re)

print("ee estimate", ee.beta)
print("ee se", ee.se)
print("ee QE", ee.QE)
print("re estimate", re.beta)
print("re se", re.se)
print("re tau2", re.tau2)
print("re I2", re.I2)
print("weights ee_min", w_ee.min())
print("weights ee_max", w_ee.max())
print("weights re_min", w_re.min())
print("weights re_max", w_re.max())
print("pred pi.lb", pr.pi_lb)
print("pred pi.ub", pr.pi_ub)
```

### Julia

```julia
using Metafor

d = load_dataset("dat.normand1999")
dat = escalc("SMD"; m1i = d.m1i, sd1i = d.sd1i, n1i = d.n1i,
             m2i = d.m2i, sd2i = d.sd2i, n2i = d.n2i, data = d)
yi, vi = dat.yi, dat.vi

ee = rma(yi, vi; method = "EE")      # equal-effects model
re = rma(yi, vi; method = "REML")    # random-effects model

# percentage weight each study receives under the two models
wpct(v) = 100 .* (1 ./ v) ./ sum(1 ./ v)
w_ee = wpct(vi)
w_re = wpct(vi .+ re.tau2)

pr = predict(re)

println("ee estimate ", ee.beta)
println("ee se ", ee.se)
println("ee QE ", ee.QE)
println("re estimate ", re.beta)
println("re se ", re.se)
println("re tau2 ", re.tau2)
println("re I2 ", re.I2)
println("weights ee_min ", minimum(w_ee))
println("weights ee_max ", maximum(w_ee))
println("weights re_min ", minimum(w_re))
println("weights re_max ", maximum(w_re))
println("pred pi.lb ", pr.pi_lb)
println("pred pi.ub ", pr.pi_ub)
```

## Results

| Model results | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Equal-effects: estimate | -0.410611 | -0.410611 | -0.410611 | 1.0e-14 | ok |
| Equal-effects: standard error | 0.0616028 | 0.0616028 | 0.0616028 | 1.4e-17 | ok |
| Equal-effects: z value | -6.66547 | -6.66547 | -6.66547 | 1.6e-13 | ok |
| Equal-effects: p value | 2.63816e-11 | 2.63816e-11 | 2.63816e-11 | 3.0e-23 | ok |
| Equal-effects: CI lower | -0.531351 | -0.531351 | -0.531351 | 1.0e-14 | ok |
| Equal-effects: CI upper | -0.289872 | -0.289872 | -0.289872 | 1.1e-14 | ok |
| Equal-effects: tau^2 | 0 | 0 | 0 | 0.0e+00 | ok |
| Equal-effects: I^2 (%) | 93.5343 | 93.5343 | 93.5343 | 2.1e-13 | ok |
| Equal-effects: H^2 | 15.4662 | 15.4662 | 15.4662 | 4.6e-13 | ok |
| Equal-effects: Q (df = 8) | 123.729 | 123.729 | 123.729 | 3.1e-12 | ok |
| Equal-effects: p value of Q | 5.62251e-23 | 5.62251e-23 | 5.62251e-23 | 9.3e-35 | ok |
| Random-effects (REML): estimate | -0.537108 | -0.537108 | -0.537108 | 3.0e-15 | ok |
| Random-effects (REML): standard error | 0.308661 | 0.308661 | 0.308661 | 6.0e-15 | ok |
| Random-effects (REML): z value | -1.74012 | -1.74012 | -1.74012 | 2.3e-14 | ok |
| Random-effects (REML): p value | 0.0818378 | 0.0818378 | 0.0818378 | 3.8e-15 | ok |
| Random-effects (REML): CI lower | -1.14207 | -1.14207 | -1.14207 | 1.8e-14 | ok |
| Random-effects (REML): CI upper | 0.0678571 | 0.0678571 | 0.0678571 | 7.6e-15 | ok |
| Random-effects (REML): tau^2 | 0.790843 | 0.790843 | 0.790843 | 3.0e-14 | ok |
| Random-effects (REML): I^2 (%) | 95.4949 | 95.4949 | 95.4949 | 2.0e-13 | ok |
| Random-effects (REML): H^2 | 22.1972 | 22.1972 | 22.1972 | 8.4e-13 | ok |
| Random-effects (REML): Q (df = 8) | 123.729 | 123.729 | 123.729 | 3.1e-12 | ok |
| Random-effects (REML): p value of Q | 5.62251e-23 | 5.62251e-23 | 5.62251e-23 | 9.3e-35 | ok |

| Weights and prediction interval | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Equal-effects: smallest weight (%) | 1.84727 | 1.84727 | 1.84727 | 1.3e-15 | ok |
| Equal-effects: largest weight (%) | 29.047 | 29.047 | 29.047 | 5.3e-14 | ok |
| Random-effects: smallest weight (%) | 9.5628 | 9.5628 | 9.5628 | 4.4e-14 | ok |
| Random-effects: largest weight (%) | 11.8511 | 11.8511 | 11.8511 | 2.1e-14 | ok |
| Random-effects: prediction interval lower | -2.38209 | -2.38209 | -2.38209 | 3.7e-14 | ok |
| Random-effects: prediction interval upper | 1.30788 | 1.30788 | 1.30788 | 3.5e-14 | ok |

## Compared with R

All 41 numbers saved for this page agree across the three languages; the largest absolute difference from R is 3.1e-12. No value differs by more than 1e-6. Quantities that do not exist for the equal-effects model (R^2, the standard error of tau^2) are `NA` in R and are also missing in the translations.

## How to read it

- **Same heterogeneity test, different answers.** Both models report the same Q statistic, QE = 123.7 on 8 degrees of freedom (p < 1e-20). The trials differ far more than sampling error allows (I^2 is 94% in the equal-effects fit and 95% under REML, because I^2 is computed with a different "typical variance" once tau^2 is in the model). So the assumption of one common effect does not hold.
- **The estimates differ.** The equal-effects estimate is -0.411 (standard error 0.062); the random-effects estimate is -0.537 (standard error 0.309). The random-effects standard error is about 5 times larger because it now includes tau^2 = 0.79. The equal-effects interval (-0.53 to -0.29) excludes zero; the random-effects interval (-1.14 to 0.07) does not (p = 0.082). The conclusion about "an effect" flips with the choice of model, which is why the choice should rest on what you believe about the trials, not on which gives the smaller p value.
- **Weights.** Under equal effects the largest trial carries 29% of the weight and the smallest 1.8%. Under random effects the weights are nearly even (9.6% to 11.9%), because tau^2 is large compared with the sampling variances and so swamps the differences in precision between trials.
- **What a new trial might show.** The prediction interval runs from -2.38 to 1.31. It is far wider than the confidence interval and includes zero and positive values: the average is estimated with some precision, but the effect in any one setting is not.
- **When is equal-effects reasonable?** When the trials are close replicates (same protocol, same population) or when you only want a statement about these particular trials. With a Q test as clear as this one, the random-effects model is the better description for these nine trials.
