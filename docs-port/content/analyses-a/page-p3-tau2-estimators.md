# Seven ways to estimate between-trial variance, with confidence intervals for tau^2

## Description

**The question.** In a random-effects meta-analysis the between-trial variance, tau^2, has to be estimated, and there is no single agreed way to do it. `rma.uni` offers many estimators. Does the choice matter for the pooled effect? For the amount of heterogeneity we report? And how uncertain is tau^2 itself?

We use the thirteen BCG vaccine trials (`dat.bcg`, log risk ratio) and fit the same random-effects model with seven estimators:

| Code | Estimator |
|---|---|
| `DL` | DerSimonian-Laird |
| `REML` | restricted maximum likelihood (the default) |
| `ML` | maximum likelihood |
| `PM` | Paule-Mandel |
| `SJ` | Sidik-Jonkman |
| `HE` | Hedges |
| `EB` | empirical Bayes |

For each fit we also ask `confint` for confidence intervals for tau^2, tau, I^2 and H^2.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Compute the log risk ratios** with `escalc`.

**Step 2. Loop over the estimators.** Only the `method` argument changes. We keep the estimate of tau^2, its standard error, the pooled effect with its interval, and I^2 and H^2.

**Step 3. Ask for confidence intervals** with `confint`. The result has one row each for tau^2, tau, I^2 and H^2, with the estimate and the lower and upper bounds.

### R

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

for (est in c("DL", "REML", "ML", "PM", "SJ", "HE", "EB")) {
  res <- rma(yi, vi, data = dat, method = est)
  ci  <- confint(res)$random    # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
  cat(est, "estimate", res$beta, "\n")
  cat(est, "tau2", res$tau2, "\n")
  cat(est, "I2", res$I2, "\n")
  cat(est, "tau2 CI", ci[1, ], "\n")
}
```

### Python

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

### Julia

```julia
using Metafor

d = load_dataset("dat.bcg")
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg, data = d)

for est in ["DL", "REML", "ML", "PM", "SJ", "HE", "EB"]
    res = rma(dat.yi, dat.vi; method = est)
    ci = confint(res).random              # rows: tau^2, tau, I^2, H^2; columns: estimate, lower, upper
    println(est, " estimate ", res.beta)
    println(est, " tau2 ", res.tau2)
    println(est, " I2 ", res.I2)
    println(est, " tau2 CI ", ci[1, :])
end
```

## Results

### Estimates of tau^2 and their standard errors

| Estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: tau^2 | 0.30876 | 0.30876 | 0.30876 | 1.7e-16 | ok |
| REML: tau^2 | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| ML: tau^2 | 0.280028 | 0.280028 | 0.280028 | 0.0e+00 | ok |
| PM: tau^2 | 0.318094 | 0.318094 | 0.318094 | 2.2e-16 | ok |
| SJ: tau^2 | 0.345516 | 0.345516 | 0.345516 | 1.7e-16 | ok |
| HE: tau^2 | 0.328564 | 0.328564 | 0.328564 | 2.2e-16 | ok |
| EB: tau^2 | 0.318069 | 0.318069 | 0.318069 | 5.6e-17 | ok |
| DL: standard error of tau^2 | 0.22987 | 0.22987 | 0.22987 | 2.2e-16 | ok |
| REML: standard error of tau^2 | 0.166426 | 0.166426 | 0.166426 | 1.7e-16 | ok |
| ML: standard error of tau^2 | 0.144252 | 0.144252 | 0.144252 | 2.5e-16 | ok |
| PM: standard error of tau^2 | 0.173674 | 0.173674 | 0.173674 | 1.7e-16 | ok |
| SJ: standard error of tau^2 | 0.149681 | 0.149681 | 0.149681 | 2.2e-16 | ok |
| HE: standard error of tau^2 | 0.207087 | 0.207087 | 0.207087 | 3.1e-16 | ok |
| EB: standard error of tau^2 | 0.173663 | 0.173663 | 0.173663 | 5.6e-17 | ok |

### Pooled effect

| Estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: pooled log risk ratio | -0.714117 | -0.714117 | -0.714117 | 2.2e-16 | ok |
| REML: pooled log risk ratio | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| ML: pooled log risk ratio | -0.711199 | -0.711199 | -0.711199 | 4.4e-16 | ok |
| PM: pooled log risk ratio | -0.71497 | -0.71497 | -0.71497 | 1.1e-16 | ok |
| SJ: pooled log risk ratio | -0.717249 | -0.717249 | -0.717249 | 2.2e-16 | ok |
| HE: pooled log risk ratio | -0.715879 | -0.715879 | -0.715879 | 2.2e-16 | ok |
| EB: pooled log risk ratio | -0.714968 | -0.714968 | -0.714968 | 5.6e-16 | ok |
| DL: standard error | 0.178742 | 0.178742 | 0.178742 | 1.1e-16 | ok |
| REML: standard error | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| ML: standard error | 0.171897 | 0.171897 | 0.171897 | 4.4e-16 | ok |
| PM: standard error | 0.180898 | 0.180898 | 0.180898 | 4.7e-16 | ok |
| SJ: standard error | 0.187059 | 0.187059 | 0.187059 | 3.9e-16 | ok |
| HE: standard error | 0.18328 | 0.18328 | 0.18328 | 1.7e-16 | ok |
| EB: standard error | 0.180892 | 0.180892 | 0.180892 | 4.7e-16 | ok |
| DL: CI lower | -1.06445 | -1.06445 | -1.06445 | 1.6e-15 | ok |
| REML: CI lower | -1.0669 | -1.0669 | -1.0669 | 3.8e-15 | ok |
| ML: CI lower | -1.04811 | -1.04811 | -1.04811 | 5.3e-15 | ok |
| PM: CI lower | -1.06952 | -1.06952 | -1.06952 | 2.4e-15 | ok |
| SJ: CI lower | -1.08388 | -1.08388 | -1.08388 | 2.0e-15 | ok |
| HE: CI lower | -1.0751 | -1.0751 | -1.0751 | 4.7e-15 | ok |
| EB: CI lower | -1.06951 | -1.06951 | -1.06951 | 4.0e-15 | ok |
| DL: CI upper | -0.363789 | -0.363789 | -0.363789 | 1.7e-15 | ok |
| REML: CI upper | -0.362167 | -0.362167 | -0.362167 | 1.3e-15 | ok |
| ML: CI upper | -0.374288 | -0.374288 | -0.374288 | 1.2e-15 | ok |
| PM: CI upper | -0.360417 | -0.360417 | -0.360417 | 7.8e-16 | ok |
| SJ: CI upper | -0.350619 | -0.350619 | -0.350619 | 1.2e-15 | ok |
| HE: CI upper | -0.356656 | -0.356656 | -0.356656 | 9.4e-16 | ok |
| EB: CI upper | -0.360426 | -0.360426 | -0.360426 | 1.1e-15 | ok |

### I^2 and H^2

| Estimator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: I^2 (%) | 92.1173 | 92.1173 | 92.1173 | 5.7e-14 | ok |
| REML: I^2 (%) | 92.2214 | 92.2214 | 92.2214 | 2.8e-14 | ok |
| ML: I^2 (%) | 91.3783 | 91.3783 | 91.3783 | 2.8e-14 | ok |
| PM: I^2 (%) | 92.3309 | 92.3309 | 92.3309 | 1.4e-14 | ok |
| SJ: I^2 (%) | 92.8963 | 92.8963 | 92.8963 | 2.8e-14 | ok |
| HE: I^2 (%) | 92.5571 | 92.5571 | 92.5571 | 0.0e+00 | ok |
| EB: I^2 (%) | 92.3303 | 92.3303 | 92.3303 | 4.3e-14 | ok |
| DL: H^2 | 12.6861 | 12.6861 | 12.6861 | 4.1e-14 | ok |
| REML: H^2 | 12.8558 | 12.8558 | 12.8558 | 4.3e-14 | ok |
| ML: H^2 | 11.5986 | 11.5986 | 11.5986 | 1.6e-14 | ok |
| PM: H^2 | 13.0393 | 13.0393 | 13.0393 | 4.8e-14 | ok |
| SJ: H^2 | 14.0772 | 14.0772 | 14.0772 | 3.6e-15 | ok |
| HE: H^2 | 13.4356 | 13.4356 | 13.4356 | 2.5e-14 | ok |
| EB: H^2 | 13.0384 | 13.0384 | 13.0384 | 2.1e-14 | ok |

### Confidence intervals from `confint`

| Interval bound | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| DL: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| REML: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| REML: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| ML: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| ML: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| PM: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| PM: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| SJ: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| SJ: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| HE: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| HE: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| EB: tau^2 lower | 0.119695 | 0.119695 | 0.119695 | 2.1e-16 | ok |
| EB: tau^2 upper | 1.11149 | 1.11149 | 1.11149 | 6.7e-16 | ok |
| DL: tau lower | 0.34597 | 0.34597 | 0.34597 | 7.8e-16 | ok |
| DL: tau upper | 1.05427 | 1.05427 | 1.05427 | 2.0e-15 | ok |
| DL: I^2 lower (%) | 81.9177 | 81.9177 | 81.9177 | 8.5e-14 | ok |
| DL: I^2 upper (%) | 97.6781 | 97.6781 | 97.6781 | 4.3e-14 | ok |
| REML: tau lower | 0.34597 | 0.34597 | 0.34597 | 7.8e-16 | ok |
| REML: tau upper | 1.05427 | 1.05427 | 1.05427 | 2.0e-15 | ok |
| REML: I^2 lower (%) | 81.9177 | 81.9177 | 81.9177 | 8.5e-14 | ok |
| REML: I^2 upper (%) | 97.6781 | 97.6781 | 97.6781 | 4.3e-14 | ok |
| SJ: tau lower | 0.34597 | 0.34597 | 0.34597 | 7.8e-16 | ok |
| SJ: tau upper | 1.05427 | 1.05427 | 1.05427 | 2.0e-15 | ok |
| SJ: I^2 lower (%) | 81.9177 | 81.9177 | 81.9177 | 8.5e-14 | ok |
| SJ: I^2 upper (%) | 97.6781 | 97.6781 | 97.6781 | 4.3e-14 | ok |

## Compared with R

Every one of the 196 numbers saved for this page agrees with R; the largest absolute difference is 2.8e-13. No value differs by more than 1e-6. This includes the iterative estimators (REML, ML, PM, EB), whose results depend on a numerical search, and the non-iterative ones (DL, SJ, HE), which are closed-form.

## How to read it

- **The point estimates of tau^2 differ, but not by much here.** They run from 0.280 (ML) to 0.346 (SJ), with REML at 0.313. ML is lowest because it does not correct for the degrees of freedom used up by estimating the mean, so it tends to be too small when there are few trials; SJ is highest. PM and EB are almost identical here.
- **The pooled effect hardly moves.** Across estimators the pooled log risk ratio stays between -0.717 and -0.711, a spread of 0.006, against a standard error near 0.18. The estimator choice changes the weights a little, but with 13 trials the average is stable.
- **The standard errors of tau^2 differ more** (from 0.144 to 0.230) because each estimator has its own formula for its sampling variance. These standard errors assume a roughly normal sampling distribution for tau^2, which is a poor approximation with so few trials, so prefer the intervals below.
- **I^2 follows tau^2** and lies between 91.4% and 92.9%. Whatever the estimator, most of the variability among trials is heterogeneity.
- **The confidence interval for tau^2 is wide and lopsided:** about 0.12 to 1.11 around an estimate of 0.31. In this output `confint` gives the same bounds whichever estimator was used for the fit, so the interval does not depend on that choice. Every estimate falls inside it. Bounds for tau, I^2 and H^2 are transformations of the same interval. The practical message is that tau^2 is only roughly known (a factor of about 9 from the lower to the upper bound) and that the choice among these estimators is a smaller source of uncertainty than the sampling error in tau^2 itself.
- **A sensible default.** REML is the default and is a good general choice; report which estimator you used. If your conclusion changes with the estimator, say so.
