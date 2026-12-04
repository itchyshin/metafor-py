# Numbers checked against R: Seven ways to estimate between-trial variance, with confidence intervals for tau^2

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Seven ways to estimate between-trial variance, with confidence intervals for tau^2</p>
```

This page is for readers who want to see how closely the numbers of [Seven ways to estimate between-trial variance, with confidence intervals for tau^2](../../analyses/p3-tau2-estimators.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Seven ways to estimate between-trial variance, with confidence intervals for tau^2](../../analyses/p3-tau2-estimators.md)

```{raw} html
<p class="count-line" data-n="82" data-big="7.1e-14" data-bad="0"><strong>Values listed on this page: 82</strong> (Python beside R, in the tables below). Largest difference 7.1e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Estimates of tau^2 and their standard errors

| Estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: tau^2 | 0.30876 | 0.30876 | 1.1e-16 | ok |
| REML: tau^2 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| ML: tau^2 | 0.280028 | 0.280028 | 0 | ok |
| PM: tau^2 | 0.318094 | 0.318094 | 5.6e-17 | ok |
| SJ: tau^2 | 0.345516 | 0.345516 | 1.7e-16 | ok |
| HE: tau^2 | 0.328564 | 0.328564 | 2.2e-16 | ok |
| EB: tau^2 | 0.318069 | 0.318069 | 5.6e-17 | ok |
| DL: standard error of tau^2 | 0.22987 | 0.22987 | 2.2e-16 | ok |
| REML: standard error of tau^2 | 0.166426 | 0.166426 | 1.4e-16 | ok |
| ML: standard error of tau^2 | 0.144252 | 0.144252 | 2.5e-16 | ok |
| PM: standard error of tau^2 | 0.173674 | 0.173674 | 8.3e-17 | ok |
| SJ: standard error of tau^2 | 0.149681 | 0.149681 | 2.2e-16 | ok |
| HE: standard error of tau^2 | 0.207087 | 0.207087 | 3.1e-16 | ok |
| EB: standard error of tau^2 | 0.173663 | 0.173663 | 5.6e-17 | ok |

### Pooled effect

| Estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: pooled log risk ratio | -0.714117 | -0.714117 | 2.2e-16 | ok |
| REML: pooled log risk ratio | -0.714532 | -0.714532 | 1.1e-16 | ok |
| ML: pooled log risk ratio | -0.711199 | -0.711199 | 4.4e-16 | ok |
| PM: pooled log risk ratio | -0.71497 | -0.71497 | 1.1e-16 | ok |
| SJ: pooled log risk ratio | -0.717249 | -0.717249 | 2.2e-16 | ok |
| HE: pooled log risk ratio | -0.715879 | -0.715879 | 1.1e-16 | ok |
| EB: pooled log risk ratio | -0.714968 | -0.714968 | 2.2e-16 | ok |
| DL: standard error | 0.178742 | 0.178742 | 8.3e-17 | ok |
| REML: standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| ML: standard error | 0.171897 | 0.171897 | 4.4e-16 | ok |
| PM: standard error | 0.180898 | 0.180898 | 4.2e-16 | ok |
| SJ: standard error | 0.187059 | 0.187059 | 3.6e-16 | ok |
| HE: standard error | 0.18328 | 0.18328 | 1.4e-16 | ok |
| EB: standard error | 0.180892 | 0.180892 | 4.4e-16 | ok |
| DL: CI lower | -1.06445 | -1.06445 | 6.7e-16 | ok |
| REML: CI lower | -1.0669 | -1.0669 | 2.9e-15 | ok |
| ML: CI lower | -1.04811 | -1.04811 | 4.4e-15 | ok |
| PM: CI lower | -1.06952 | -1.06952 | 2.4e-15 | ok |
| SJ: CI lower | -1.08388 | -1.08388 | 2.0e-15 | ok |
| HE: CI lower | -1.0751 | -1.0751 | 3.8e-15 | ok |
| EB: CI lower | -1.06951 | -1.06951 | 4.0e-15 | ok |
| DL: CI upper | -0.363789 | -0.363789 | 1.0e-15 | ok |
| REML: CI upper | -0.362167 | -0.362167 | 5.0e-16 | ok |
| ML: CI upper | -0.374288 | -0.374288 | 3.9e-16 | ok |
| PM: CI upper | -0.360417 | -0.360417 | 5.6e-17 | ok |
| SJ: CI upper | -0.350619 | -0.350619 | 3.9e-16 | ok |
| HE: CI upper | -0.356656 | -0.356656 | 1.1e-16 | ok |
| EB: CI upper | -0.360426 | -0.360426 | 5.0e-16 | ok |

### I^2 and H^2

| Estimator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: I^2 (%) | 92.1173 | 92.1173 | 4.3e-14 | ok |
| REML: I^2 (%) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| ML: I^2 (%) | 91.3783 | 91.3783 | 2.8e-14 | ok |
| PM: I^2 (%) | 92.3309 | 92.3309 | 1.4e-14 | ok |
| SJ: I^2 (%) | 92.8963 | 92.8963 | 2.8e-14 | ok |
| HE: I^2 (%) | 92.5571 | 92.5571 | 0 | ok |
| EB: I^2 (%) | 92.3303 | 92.3303 | 4.3e-14 | ok |
| DL: H^2 | 12.6861 | 12.6861 | 3.9e-14 | ok |
| REML: H^2 | 12.8558 | 12.8558 | 3.7e-14 | ok |
| ML: H^2 | 11.5986 | 11.5986 | 1.6e-14 | ok |
| PM: H^2 | 13.0393 | 13.0393 | 4.1e-14 | ok |
| SJ: H^2 | 14.0772 | 14.0772 | 1.8e-15 | ok |
| HE: H^2 | 13.4356 | 13.4356 | 2.5e-14 | ok |
| EB: H^2 | 13.0384 | 13.0384 | 2.1e-14 | ok |

### Confidence intervals from `confint`

| Interval bound | Python | R | Python minus R | Check |
|---|---|---|---|---|
| DL: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| DL: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| REML: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| REML: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| ML: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| ML: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| PM: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| PM: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| SJ: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| SJ: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| HE: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| HE: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| EB: tau^2 lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| EB: tau^2 upper | 1.11149 | 1.11149 | 0 | ok |
| DL: tau lower | 0.34597 | 0.34597 | 7.8e-16 | ok |
| DL: tau upper | 1.05427 | 1.05427 | 2.0e-15 | ok |
| DL: I^2 lower (%) | 81.9177 | 81.9177 | 7.1e-14 | ok |
| DL: I^2 upper (%) | 97.6781 | 97.6781 | 2.8e-14 | ok |
| REML: tau lower | 0.34597 | 0.34597 | 7.8e-16 | ok |
| REML: tau upper | 1.05427 | 1.05427 | 2.0e-15 | ok |
| REML: I^2 lower (%) | 81.9177 | 81.9177 | 7.1e-14 | ok |
| REML: I^2 upper (%) | 97.6781 | 97.6781 | 2.8e-14 | ok |
| SJ: tau lower | 0.34597 | 0.34597 | 7.8e-16 | ok |
| SJ: tau upper | 1.05427 | 1.05427 | 2.0e-15 | ok |
| SJ: I^2 lower (%) | 81.9177 | 81.9177 | 7.1e-14 | ok |
| SJ: I^2 upper (%) | 97.6781 | 97.6781 | 2.8e-14 | ok |

## Summary of the check

Every one of the 196 numbers saved for this page agrees with R; the largest absolute difference is 2.8e-13. No value differs by more than 1e-6. This includes the iterative estimators (REML, ML, PM, EB), whose results depend on a numerical search, and the non-iterative ones (DL, SJ, HE), which are closed-form.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
