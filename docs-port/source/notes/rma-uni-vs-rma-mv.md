# A comparison of rma() and rma.mv()

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / A comparison of rma() and rma.mv()</p>
```

R functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html), [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate tip on this).

Checked against R <code>metafor</code> 5.3-4: 81 values, largest difference 1.4e-09. [Details](../r-check/notes/rma-uni-vs-rma-mv.md)

## Description

`rma()` fits the standard meta-analytic models (equal-effects, random-effects and mixed-effects meta-regression) with one heterogeneity parameter, tau^2. `rma.mv()` fits the much wider family of multilevel and multivariate models. The two overlap: a standard random-effects model can be written as a model for the effect sizes with one random effect per study, and `rma.mv()` then has to return the same answer. This page checks that overlap on the BCG vaccine trials (13 trials, log odds ratios) and points out where the two functions legitimately differ: the heterogeneity estimator (a dedicated routine against a general optimiser), the available tests, and what each function reports.

The data come from `dat.bcg` (Python: `load_dataset("dat.bcg")`). Log risk ratios and their sampling variances are computed with `escalc`. The rows are not shown here.

## Code

1. Fit the equal-effects model with `rma(method = "FE")` and with `rma.mv()` without random effects.
2. Fit the random-effects model by REML with `rma()` and with `rma.mv()` using a random intercept for each trial (`random = ~ 1 | trial`); then the same by ML.
3. Fit a meta-regression on absolute latitude both ways.
4. Compare the tests available: z tests, t tests with k - p degrees of freedom, and the Knapp and Hartung adjustment (`test = "knha"`), which both functions accept.
5. Compare the log-likelihood and AIC.

```python
# The same meta-analysis with rma() and with rma_mv(): the BCG vaccine trials (log odds ratios)
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.bcg")
dat = mf.escalc(measure="OR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)
dat["study"] = np.arange(1, len(dat) + 1)   # one random effect per trial
y, v = dat["yi"], dat["vi"]

# 1. Equal-effects model: no random effects in rma_mv
fe_uni = mf.rma(y, v, data=dat, method="FE")
fe_mv  = mf.rma_mv(y, v, data=dat)

# 2. Random-effects model: tau^2 in rma() is sigma^2 of a trial-level random effect in rma_mv()
re_uni = mf.rma(y, v, data=dat, method="REML")
re_mv  = mf.rma_mv(y, v, random="~ 1 | study", data=dat, method="REML")

# 3. Same, estimated by maximum likelihood
ml_uni = mf.rma(y, v, data=dat, method="ML")
ml_mv  = mf.rma_mv(y, v, random="~ 1 | study", data=dat, method="ML")

# 4. Meta-regression on absolute latitude
mr_uni = mf.rma(y, v, mods="~ ablat", data=dat, method="REML")
mr_mv  = mf.rma_mv(y, v, mods="~ ablat", random="~ 1 | study", data=dat, method="REML")

# 5. Tests: z (default), t with k - p degrees of freedom, and the Knapp and Hartung adjustment
t_mv    = mf.rma_mv(y, v, random="~ 1 | study", data=dat, test="t")
knha    = mf.rma(y, v, data=dat, test="knha")
knha_mv = mf.rma_mv(y, v, random="~ 1 | study", data=dat, test="knha")
knha_mr = mf.rma(y, v, mods="~ ablat", data=dat, test="knha")
knha_mr_mv = mf.rma_mv(y, v, mods="~ ablat", random="~ 1 | study", data=dat, test="knha")

# 6. Log-likelihood and information criteria
ll_uni = mf.logLik(re_uni); ll_mv = mf.logLik(re_mv)
print(re_mv)
```

## Output

What the code above prints:

```text
Multivariate Meta-Analysis Model (k = 13; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed  factor 
sigma^2    0.3378  0.5812     13     no   study 

Test for Heterogeneity:
Q(df = 12) = 163.1649, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7452  0.1860  -4.0057  <.0001  -1.1098  -0.3806  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

### The two functions give the same model

The random-effects estimate of the mean log risk ratio is -0.7452 with `rma()` and -0.7452 with `rma.mv()` (REML), and the heterogeneity is 0.3378 (tau^2) and 0.3378 (the variance of the trial random effect).

| Equal-effects model | Python |
|---|---|
| rma(): estimate | -0.436139 |
| rma.mv(): estimate | -0.436139 |
| rma(): standard error | 0.0422655 |
| rma.mv(): standard error | 0.0422655 |
| rma(): p value | 5.77962e-25 |
| rma.mv(): p value | 5.77962e-25 |
| rma(): QE | 163.165 |
| rma.mv(): QE | 163.165 |

| Meta-regression on absolute latitude (REML) | Python |
|---|---|
| rma(): intercept | 0.301034 |
| rma.mv(): intercept | 0.301045 |
| rma(): intercept standard error | 0.214649 |
| rma.mv(): intercept standard error | 0.214628 |
| rma(): intercept p value | 0.16078 |
| rma.mv(): intercept p value | 0.160725 |
| rma(): slope | -0.0315336 |
| rma.mv(): slope | -0.0315338 |
| rma(): slope standard error | 0.00627637 |
| rma.mv(): slope standard error | 0.0062758 |
| rma(): slope p value | 5.05589e-07 |
| rma.mv(): slope p value | 5.04308e-07 |
| rma(): residual tau^2 | 0.0504467 |
| rma.mv(): residual sigma^2 | 0.0504331 |
| rma(): QM | 25.2424 |
| rma.mv(): QM | 25.2473 |
| rma(): QE | 25.0954 |
| rma.mv(): QE | 25.0954 |

### Tests and intervals

`rma.mv()` defaults to z tests; `test = "t"` gives t tests with k - p degrees of freedom (12 here), which widens the interval to (-1.1505, -0.3399) but leaves the standard error unchanged (0.1860). The Knapp and Hartung adjustment goes further: it rescales the variance of the estimate, so the standard error changes to 0.1867 and the interval to (-1.1520, -0.3383) with `rma(test = "knha")`. In the meta-regression the adjusted standard errors of the two functions also match, and the t reference distribution uses k - p = 11 degrees of freedom.

| Tests and confidence intervals for the mean (random-effects, REML) | Python |
|---|---|
| rma.mv() with test = "z": standard error | 0.186028 |
| rma.mv() with test = "z": p value | 6.18263e-05 |
| rma.mv() with test = "z": lower confidence bound | -1.10979 |
| rma.mv() with test = "t": p value | 0.00174363 |
| rma.mv() with test = "t": lower confidence bound | -1.1505 |
| rma.mv() with test = "t": upper confidence bound | -0.339858 |
| rma.mv() with test = "t": degrees of freedom | 12 |
| rma() with test = "knha": standard error | 0.186726 |
| rma() with test = "knha": p value | 0.00179127 |
| rma() with test = "knha": lower confidence bound | -1.15202 |
| rma() with test = "knha": upper confidence bound | -0.338336 |
| rma() with test = "knha": degrees of freedom | 12 |
| rma.mv() with test = "knha": standard error | 0.186726 |
| rma.mv() with test = "knha": p value | 0.00179127 |
| rma.mv() with test = "knha": lower confidence bound | -1.15202 |
| rma.mv() with test = "knha": upper confidence bound | -0.338336 |
| rma.mv() with test = "knha": degrees of freedom | 12 |

| Knapp and Hartung adjustment in the meta-regression on absolute latitude | Python |
|---|---|
| rma(): intercept standard error | 0.257092 |
| rma.mv(): intercept standard error | 0.257077 |
| rma(): intercept p value | 0.266372 |
| rma.mv(): intercept p value | 0.26633 |
| rma(): slope standard error | 0.00751743 |
| rma.mv(): slope standard error | 0.00751704 |
| rma(): slope p value | 0.00149884 |
| rma.mv(): slope p value | 0.00149822 |
| rma(): degrees of freedom | 11 |
| rma.mv(): degrees of freedom | 11 |
| rma(): QM (F-scaled) | 17.5958 |
| rma.mv(): QM (F-scaled) | 17.5978 |

### Likelihood

The REML log-likelihood is -12.5757 in both functions, so models fitted by the two can be compared with the same information criteria (AIC 29.151).

| Likelihood-based quantities (REML fits) | Python |
|---|---|
| rma(): log-likelihood | -12.5757 |
| rma.mv(): log-likelihood | -12.5757 |
| rma(): AIC | 29.1513 |
| rma.mv(): AIC | 29.1513 |

## How to read this

For these data rma() and rma_mv() fit the same model: the mean log risk ratio is -0.7452 and the heterogeneity 0.3378 in both, and the REML log-likelihood is -12.5757. With t tests, rma_mv widens the interval to (-1.1505, -0.3399) and leaves the standard error at 0.1860. The Knapp and Hartung adjustment changes the standard error to 0.1867. Because the log-likelihoods agree, models from the two functions can be compared with the same information criteria.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html), [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Reproducibility

All values on this page come from one run of each script.

## Credit

Inspired by the "A Comparison of rma.uni() and rma.mv()" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:rma.uni_vs_rma.mv](https://www.metafor-project.org/doku.php/tips:rma.uni_vs_rma.mv); see the original for the R version. The text, code and examples on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
