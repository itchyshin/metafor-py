# Seven ways to estimate between-trial variance, with confidence intervals for tau^2

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Seven ways to estimate between-trial variance, with confidence intervals for tau^2</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2005).

Checked against R <code>metafor</code> 5.3-4: 82 values, largest difference 7.1e-14. [Details](../r-check/analyses/p3-tau2-estimators.md)

## Description

**The question.** In a random-effects meta-analysis the between-trial variance, tau^2, has to be estimated, and there is no single agreed way to do it. `rma.uni` offers many estimators. Does the choice matter for the pooled effect? For the amount of heterogeneity we report? And how uncertain is tau^2 itself?

We use the thirteen BCG vaccine trials (`dat.bcg`, log risk ratio) and fit the same random-effects model with seven estimators:

## Code

**Step 1. Compute the log risk ratios** with `escalc`.

**Step 2. Loop over the estimators.** Only the `method` argument changes. We keep the estimate of tau^2, its standard error, the pooled effect with its interval, and I^2 and H^2.

**Step 3. Ask for confidence intervals** with `confint`. The result has one row each for tau^2, tau, I^2 and H^2, with the estimate and the lower and upper bounds.

```python
import numpy as np
import metafor as m

d = m.load_dataset("dat.bcg")
dat = m.escalc(measure="RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])

for est in ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]:
    res = m.rma(yi, vi, method=est)
    ci = np.asarray(m.confint(res).random)    # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
    print(est, "estimate", res.beta)
    print(est, "tau2", res.tau2)
    print(est, "I2", res.I2)
    print(est, "tau2 CI", ci[0])
```

## Output

What the code above prints:

```text
DL estimate [-0.71411722]
DL tau2 0.3087602628623761
DL I2 92.11734685456204
DL tau2 CI [0.30876026 0.11969531 1.11148626]
REML estimate [-0.71453235]
REML tau2 0.3132433259808948
REML I2 92.22138607496557
REML tau2 CI [0.31324333 0.11969531 1.11148626]
ML estimate [-0.71119914]
ML tau2 0.280028171049595
ML I2 91.37828473984708
ML tau2 CI [0.28002817 0.11969531 1.11148626]
PM estimate [-0.71497041]
PM tau2 0.31809371186301505
PM I2 92.33090028988478
PM tau2 CI [0.31809371 0.11969531 1.11148626]
SJ estimate [-0.71724859]
SJ tau2 0.3455157015985952
SJ I2 92.89632409554007
SJ tau2 CI [0.3455157  0.11969531 1.11148626]
HE estimate [-0.71587859]
HE tau2 0.32856385799576876
HE I2 92.5570974066271
HE tau2 CI [0.32856386 0.11969531 1.11148626]
EB estimate [-0.71496816]
EB tau2 0.31806851577130507
EB I2 92.33033936938246
EB tau2 CI [0.31806852 0.11969531 1.11148626]
```

## Results

### Estimates of tau^2 and their standard errors

| Estimator | Python |
|---|---|
| DL: tau^2 | 0.30876 |
| REML: tau^2 | 0.313243 |
| ML: tau^2 | 0.280028 |
| PM: tau^2 | 0.318094 |
| SJ: tau^2 | 0.345516 |
| HE: tau^2 | 0.328564 |
| EB: tau^2 | 0.318069 |
| DL: standard error of tau^2 | 0.22987 |
| REML: standard error of tau^2 | 0.166426 |
| ML: standard error of tau^2 | 0.144252 |
| PM: standard error of tau^2 | 0.173674 |
| SJ: standard error of tau^2 | 0.149681 |
| HE: standard error of tau^2 | 0.207087 |
| EB: standard error of tau^2 | 0.173663 |

### Pooled effect

| Estimator | Python |
|---|---|
| DL: pooled log risk ratio | -0.714117 |
| REML: pooled log risk ratio | -0.714532 |
| ML: pooled log risk ratio | -0.711199 |
| PM: pooled log risk ratio | -0.71497 |
| SJ: pooled log risk ratio | -0.717249 |
| HE: pooled log risk ratio | -0.715879 |
| EB: pooled log risk ratio | -0.714968 |
| DL: standard error | 0.178742 |
| REML: standard error | 0.179782 |
| ML: standard error | 0.171897 |
| PM: standard error | 0.180898 |
| SJ: standard error | 0.187059 |
| HE: standard error | 0.18328 |
| EB: standard error | 0.180892 |
| DL: CI lower | -1.06445 |
| REML: CI lower | -1.0669 |
| ML: CI lower | -1.04811 |
| PM: CI lower | -1.06952 |
| SJ: CI lower | -1.08388 |
| HE: CI lower | -1.0751 |
| EB: CI lower | -1.06951 |
| DL: CI upper | -0.363789 |
| REML: CI upper | -0.362167 |
| ML: CI upper | -0.374288 |
| PM: CI upper | -0.360417 |
| SJ: CI upper | -0.350619 |
| HE: CI upper | -0.356656 |
| EB: CI upper | -0.360426 |

### Confidence intervals from `confint`

| Interval bound | Python |
|---|---|
| DL: tau^2 lower | 0.119695 |
| DL: tau^2 upper | 1.11149 |
| REML: tau^2 lower | 0.119695 |
| REML: tau^2 upper | 1.11149 |
| ML: tau^2 lower | 0.119695 |
| ML: tau^2 upper | 1.11149 |
| PM: tau^2 lower | 0.119695 |
| PM: tau^2 upper | 1.11149 |
| SJ: tau^2 lower | 0.119695 |
| SJ: tau^2 upper | 1.11149 |
| HE: tau^2 lower | 0.119695 |
| HE: tau^2 upper | 1.11149 |
| EB: tau^2 lower | 0.119695 |
| EB: tau^2 upper | 1.11149 |
| DL: tau lower | 0.34597 |
| DL: tau upper | 1.05427 |
| DL: I^2 lower (%) | 81.9177 |
| DL: I^2 upper (%) | 97.6781 |
| REML: tau lower | 0.34597 |
| REML: tau upper | 1.05427 |
| REML: I^2 lower (%) | 81.9177 |
| REML: I^2 upper (%) | 97.6781 |
| SJ: tau lower | 0.34597 |
| SJ: tau upper | 1.05427 |
| SJ: I^2 lower (%) | 81.9177 |
| SJ: I^2 upper (%) | 97.6781 |

## How to read this

The estimates of tau^2 run from 0.280 (ML) to 0.346 (SJ), with REML at 0.313; ML is lowest because it does not correct for the degrees of freedom used up by estimating the mean. Across estimators the pooled log risk ratio stays between -0.717 and -0.711, a spread of 0.006 against a standard error near 0.18, so with 13 trials the average is stable whichever estimator is used. The standard errors of tau^2 differ more (0.144 to 0.230) and assume a roughly normal sampling distribution, a poor approximation with so few trials, so prefer the intervals. I^2 follows tau^2 and lies between 91.4% and 92.9%.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2005).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
