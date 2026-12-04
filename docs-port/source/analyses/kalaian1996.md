# Two outcomes per study with missing outcomes: coaching for the SAT

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Two outcomes per study with missing outcomes: coaching for the SAT</p>
```

R functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 132 values, largest difference 1.2e-08. [Details](../r-check/analyses/kalaian1996.md)

## Description

Coaching programmes for the Scholastic Aptitude Test (SAT) have been evaluated in many studies. Some studies report the effect of
coaching on the verbal part of the test, some on the math part, and some on both. Two effects measured on the same students are not
independent, and a study that reports only one of them still tells us something about the other when the two true effects are correlated.
A bivariate random-effects model uses all of this at once: it estimates one average effect per outcome, lets the true effects of the two
outcomes vary and correlate across studies, and takes the correlation of the sampling errors within a study as known.
Kalaian and Raudenbush (1996) proposed a multivariate mixed linear model for exactly this situation; this page is an independent worked example written for this project.

The data are the `dat.kalaian1996` data set of the metadat package (47 studies, 67 effect sizes; <code>metafor</code> for Python ships the same data). There is one row per study and outcome: 27 studies contribute one row and 20 studies contribute two.
`yi` is the standardized mean difference between coached and uncoached students, `vi` its sampling variance, `outcome` is `verbal` or `math`,
and `hrs` is the length of the coaching in hours (missing in two rows). The first rows:

## Code

1. Load the data and count how many studies have one row and how many have two.
2. Build the sampling covariance matrix with `vcalc`: rows of the same `study` with different `outcome` get a sampling correlation of 0.66, the correlation between the verbal and math scores of the test. Studies with one outcome just keep their variance.
3. Fit the bivariate model with `rma.mv`: no intercept and `outcome` as moderator (one mean per outcome), random effects `~ outcome | study` with an unstructured (`UN`) covariance matrix.
4. Test whether the two means differ with `anova` and a contrast.
5. Add the logarithm of the coaching hours, centred at 20 hours, with a separate slope for each outcome, test the two slopes, and use `predict` for 10, 20 and 40 hours, with prediction intervals.
6. Refit with other assumed sampling correlations (0.3 and 0.9), and with the correlation of the true effects fixed at 0, to see what the conclusions depend on.

```python
# Two outcomes per study, some studies with only one: coaching for the SAT
import numpy as np
import pandas as pd
import metafor as mf

dat = mf.load_dataset("dat.kalaian1996")   # one row per study and outcome ("verbal" or "math")
print(dat.groupby("study").size().value_counts())      # how many studies report one outcome, how many report both

# Sampling covariance matrix: verbal and math scores of the same students correlate about 0.66
V = mf.vcalc(dat["vi"], dat["study"], type=dat["outcome"], rho=0.66)

# Bivariate random-effects model: one mean per outcome, unstructured covariance of the true effects
res = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome", random="~ outcome | study", struct="UN", data=dat)

# Is the coaching effect the same for the two outcomes? (coefficients are ordered math, verbal)
con = mf.anova(res, X=[1, -1])

# Does the effect grow with the hours of coaching? Log hours, centred at 20 hours, separately for each outcome
dat = dat.assign(lhrs=np.log(dat["hrs"] / 20))
res_h = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome + outcome:lhrs", random="~ outcome | study", struct="UN", data=dat)
slopes = mf.anova(res_h, btt=[3, 4])

# Expected effect after 10, 20 and 40 hours of coaching (rows: math 10, 20, 40, then verbal 10, 20, 40)
h = np.log(np.array([10, 20, 40]) / 20)
one, zero = np.ones(3), np.zeros(3)
newX = np.vstack([np.column_stack([one, zero, h, zero]), np.column_stack([zero, one, zero, h])])
pr = mf.predict(res_h, newmods=newX, tau2_levels=["math"] * 3 + ["verbal"] * 3)   # the levels pick the variance for the prediction interval

# How much do the results depend on the assumed correlation of 0.66?
sens = [mf.rma_mv(dat["yi"], mf.vcalc(dat["vi"], dat["study"], type=dat["outcome"], rho=r), mods="~ 0 + outcome",
                  random="~ outcome | study", struct="UN", data=dat) for r in (0.3, 0.66, 0.9)]

# The estimated correlation of the true effects sits at -1 (see the text): compare with a model that fixes it at 0
res_r0 = mf.rma_mv(dat["yi"], V, mods="~ 0 + outcome", random="~ outcome | study", struct="UN", rho=0, data=dat)
lrt = mf.anova(res, res_r0)
```

## Output

What the code above prints:

```text
1    27
2    20
Name: count, dtype: int64
```

## Results

### Bivariate model, rho = 0.66 in V

| Bivariate model, rho = 0.66 in V | Python |
|---|---|
| Math: estimate | 0.13787 |
| Math: standard error | 0.0433787 |
| Math: z value | 3.17829 |
| Math: p value | 0.00148148 |
| Math: CI lower | 0.0528492 |
| Math: CI upper | 0.222891 |
| Verbal: estimate | 0.116758 |
| Verbal: standard error | 0.0337425 |
| Verbal: z value | 3.46025 |
| Verbal: p value | 0.000539669 |
| Verbal: CI lower | 0.0506235 |
| Verbal: CI upper | 0.182892 |
| tau2, math | 0.012154 |
| tau2, verbal | 0.00257414 |
| rho (correlation of the true effects) | -1 |
| QE | 72.163 |
| p value of QE | 0.253174 |
| QM | 18.1285 |
| p value of QM | 0.00011573 |
| Log-likelihood (REML) | 5.83954 |
| AIC | -1.67907 |

### Math minus verbal (anova with X = [1, -1])

| Math minus verbal (anova with X = [1, -1]) | Python |
|---|---|
| Difference | 0.0211123 |
| Standard error | 0.0487792 |
| z value | 0.432815 |
| p value | 0.665149 |
| QM | 0.187328 |

### Model with log hours (65 rows)

| Model with log hours (65 rows) | Python |
|---|---|
| Math at 20 hours: estimate | 0.174158 |
| Math at 20 hours: standard error | 0.0484639 |
| Math at 20 hours: z value | 3.59355 |
| Math at 20 hours: p value | 0.000326201 |
| Math at 20 hours: CI lower | 0.0791701 |
| Math at 20 hours: CI upper | 0.269145 |
| Verbal at 20 hours: estimate | 0.130722 |
| Verbal at 20 hours: standard error | 0.0349958 |
| Verbal at 20 hours: z value | 3.73537 |
| Verbal at 20 hours: p value | 0.000187437 |
| Verbal at 20 hours: CI lower | 0.0621319 |
| Verbal at 20 hours: CI upper | 0.199313 |
| Math slope: estimate | 0.16942 |
| Math slope: standard error | 0.0725434 |
| Math slope: z value | 2.33542 |
| Math slope: p value | 0.0195213 |
| Math slope: CI lower | 0.0272372 |
| Math slope: CI upper | 0.311602 |
| Verbal slope: estimate | 0.0489989 |
| Verbal slope: standard error | 0.0458727 |
| Verbal slope: z value | 1.06815 |
| Verbal slope: p value | 0.285454 |
| Verbal slope: CI lower | -0.04091 |
| Verbal slope: CI upper | 0.138908 |
| tau2, math | 0.015217 |
| tau2, verbal | 0.00139313 |
| rho (correlation of the true effects) | -1 |
| QE | 67.9575 |
| p value of QE | 0.252295 |
| QM | 23.6459 |
| p value of QM | 9.40486e-05 |
| Log-likelihood (REML) | 6.24242 |
| AIC | 1.51516 |
| QM for the two slopes (anova, btt = 3:4) | 5.79151 |
| p value for the two slopes | 0.0552573 |

### Predicted effect by hours of coaching

| Predicted effect by hours of coaching | Python |
|---|---|
| Math, 10 hours: prediction | 0.0567249 |
| Math, 10 hours: CI lower | -0.0567812 |
| Math, 10 hours: CI upper | 0.170231 |
| Math, 10 hours: prediction interval lower | -0.210369 |
| Math, 10 hours: prediction interval upper | 0.323818 |
| Math, 20 hours: prediction | 0.174158 |
| Math, 20 hours: CI lower | 0.0791701 |
| Math, 20 hours: CI upper | 0.269145 |
| Math, 20 hours: prediction interval lower | -0.0856075 |
| Math, 20 hours: prediction interval upper | 0.433923 |
| Math, 40 hours: prediction | 0.29159 |
| Math, 40 hours: CI lower | 0.134787 |
| Math, 40 hours: CI upper | 0.448393 |
| Math, 40 hours: prediction interval lower | 0.00341945 |
| Math, 40 hours: prediction interval upper | 0.579761 |
| Verbal, 10 hours: prediction | 0.096759 |
| Verbal, 10 hours: CI lower | 0.0189687 |
| Verbal, 10 hours: CI upper | 0.174549 |
| Verbal, 10 hours: prediction interval lower | -0.0100256 |
| Verbal, 10 hours: prediction interval upper | 0.203544 |
| Verbal, 20 hours: prediction | 0.130722 |
| Verbal, 20 hours: CI lower | 0.0621319 |
| Verbal, 20 hours: CI upper | 0.199313 |
| Verbal, 20 hours: prediction interval lower | 0.0304414 |
| Verbal, 20 hours: prediction interval upper | 0.231004 |
| Verbal, 40 hours: prediction | 0.164686 |
| Verbal, 40 hours: CI lower | 0.059208 |
| Verbal, 40 hours: CI upper | 0.270164 |
| Verbal, 40 hours: prediction interval lower | 0.0363223 |
| Verbal, 40 hours: prediction interval upper | 0.293049 |

### Correlation of the true effects fixed at 0

| Correlation of the true effects fixed at 0 | Python |
|---|---|
| Math: estimate | 0.13973 |
| Math: standard error | 0.0475868 |
| Math: z value | 2.93632 |
| Math: p value | 0.00332129 |
| Math: CI lower | 0.0464618 |
| Math: CI upper | 0.232999 |
| Verbal: estimate | 0.118757 |
| Verbal: standard error | 0.0317444 |
| Verbal: z value | 3.74104 |
| Verbal: p value | 0.000183259 |
| Verbal: CI lower | 0.0565393 |
| Verbal: CI upper | 0.180975 |
| tau2, math | 0.0206443 |
| tau2, verbal | 3.17131e-13 |
| rho (correlation of the true effects) | 0 |
| Log-likelihood (REML) | 4.98466 |
| Likelihood ratio statistic against the unstructured model | 1.70975 |
| p value | 0.191018 |

### Sensitivity to the assumed sampling correlation

| Sensitivity to the assumed sampling correlation | Python |
|---|---|
| rho = 0.30: estimate, math | 0.132941 |
| rho = 0.30: standard error, math | 0.0388598 |
| rho = 0.30: tau2, math | 0.00395224 |
| rho = 0.30: estimate, verbal | 0.118149 |
| rho = 0.30: standard error, verbal | 0.0328691 |
| rho = 0.30: tau2, verbal | 0.000792199 |
| rho = 0.66: estimate, math | 0.13787 |
| rho = 0.66: standard error, math | 0.0433787 |
| rho = 0.66: tau2, math | 0.012154 |
| rho = 0.66: estimate, verbal | 0.116758 |
| rho = 0.66: standard error, verbal | 0.0337425 |
| rho = 0.66: tau2, verbal | 0.00257414 |
| rho = 0.90: estimate, math | 0.142012 |
| rho = 0.90: standard error, math | 0.045916 |
| rho = 0.90: tau2, math | 0.0210171 |
| rho = 0.90: estimate, verbal | 0.115378 |
| rho = 0.90: standard error, verbal | 0.0340481 |
| rho = 0.90: tau2, verbal | 0.00399695 |

### Figure

The figure is drawn with matplotlib: the observed effects
against the hours of coaching, with larger symbols for more precise estimates, and the fitted line with its 95% confidence band for each outcome from the model with log hours.

![Coaching effect against hours of coaching for the two outcomes, Python](kalaian1996_files/fig_kalaian1996_Python.png)

## How to read this

Coaching raises the math score by about 0.14 and the verbal score by about 0.12 standard deviations on average. Both intervals exclude zero, and the difference between the two (0.021, p = 0.67) is well within chance. The residual Q test is not significant (QE = 72.2 on 65 degrees of freedom, p = 0.25) and the two between-study variances are small (0.0122 and 0.0026). With small variances and only 20 studies that report both outcomes, the correlation of the true effects is barely identified and the estimate runs to the edge of its range. Fixing it at 0 changes the log-likelihood by less than one unit (likelihood ratio statistic 1.71, p = 0.19), and the two average effects stay close (0.140 and 0.119). Report the means, not the correlation.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
