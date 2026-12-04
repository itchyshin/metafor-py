# Equal-effects or random-effects? Standardised mean differences in nine trials

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Equal-effects or random-effects? Standardised mean differences in nine trials</p>
```

R write-up on the same data: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:normand1999).

Checked against R <code>metafor</code> 5.3-4: 28 values, largest difference 3.1e-12. [Details](../r-check/analyses/p2-ee-vs-re-smd.md)

## Description

**The question.** The data set `dat.normand1999` holds nine trials that compared the length of hospital stay (in days) for patients treated in specialist stroke units with patients on conventional wards. Each trial reports a mean, a standard deviation and a sample size per group. Because the trials measure the same thing on the same scale, the raw mean difference would also work; here we use the standardised mean difference (Hedges' g, `measure = "SMD"`) to show the calculation that applies when scales differ.

Two models answer different questions:

## Code

**Step 1. Compute the effect sizes** with `escalc` and `measure = "SMD"`. Each trial gives a standardised difference `yi` (stroke unit minus conventional care, so negative means a shorter stay) and its variance `vi`. That warning is generic: it asks you to check that standard errors were not entered as standard deviations. Here one trial has a standardised difference of about -2.3 (the others lie between about -1.9 and 0.3), so the warning is triggered by one large effect. We keep all nine trials.

**Step 2. Fit `method = "EE"`** (equal effects) and **`method = "REML"`** (random effects). Both use the same `yi` and `vi`.

**Step 3. Compare weights.** Under equal effects each trial is weighted by 1/`vi`; under random effects by 1/(`vi` + tau^2).

**Step 4. Look at the prediction interval** of the random-effects model, the range in which the true effect of a new trial would fall.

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

## Output

What the code above prints:

```text
ee estimate [-0.41061142]
ee se [0.06160275]
ee QE 123.72927435972191
re estimate [-0.53710826]
re se [0.30866149]
re tau2 0.7908429210484276
re I2 95.4949371131196
weights ee_min 1.8472659475944986
weights ee_max 29.047020606852648
weights re_min 9.562801605528696
weights re_max 11.85110288791132
pred pi.lb [-2.38209434]
pred pi.ub [1.30787783]
```

## Results

| Model results | Python |
|---|---|
| Equal-effects: estimate | -0.410611 |
| Equal-effects: standard error | 0.0616028 |
| Equal-effects: z value | -6.66547 |
| Equal-effects: p value | 2.63816e-11 |
| Equal-effects: CI lower | -0.531351 |
| Equal-effects: CI upper | -0.289872 |
| Equal-effects: tau^2 | 0 |
| Equal-effects: I^2 (%) | 93.5343 |
| Equal-effects: H^2 | 15.4662 |
| Equal-effects: Q (df = 8) | 123.729 |
| Equal-effects: p value of Q | 5.62251e-23 |
| Random-effects (REML): estimate | -0.537108 |
| Random-effects (REML): standard error | 0.308661 |
| Random-effects (REML): z value | -1.74012 |
| Random-effects (REML): p value | 0.0818378 |
| Random-effects (REML): CI lower | -1.14207 |
| Random-effects (REML): CI upper | 0.0678571 |
| Random-effects (REML): tau^2 | 0.790843 |
| Random-effects (REML): I^2 (%) | 95.4949 |
| Random-effects (REML): H^2 | 22.1972 |
| Random-effects (REML): Q (df = 8) | 123.729 |
| Random-effects (REML): p value of Q | 5.62251e-23 |

## How to read this

Both models report the same Q statistic, QE = 123.7 on 8 degrees of freedom (p < 1e-20). The trials differ far more than sampling error allows (I^2 is 94% in the equal-effects fit and 95% under REML, because I^2 is computed with a different "typical variance" once tau^2 is in the model). So the assumption of one common effect does not hold. The equal-effects estimate is -0.411 (standard error 0.062); the random-effects estimate is -0.537 (standard error 0.309). The random-effects standard error is about 5 times larger because it now includes tau^2 = 0.79. The equal-effects interval (-0.53 to -0.29) excludes zero; the random-effects interval (-1.14 to 0.07) does not (p = 0.082).

Wolfgang Viechtbauer's write-up on the same data: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:normand1999).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
