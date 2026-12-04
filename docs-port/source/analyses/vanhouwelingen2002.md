# From one effect size per trial to a bivariate model of the two arms

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / From one effect size per trial to a bivariate model of the two arms</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:vanhouwelingen2002).

Checked against R <code>metafor</code> 5.3-4: 62 values, largest difference 5.2e-07. [Details](../r-check/analyses/vanhouwelingen2002.md)

## Description

A meta-analysis of a treatment usually pools one number per trial, such as a log odds ratio. van Houwelingen, Arends and
Stijnen (2002, Statistics in Medicine, 21, 589 to 624) lay out a sequence of models that goes further. It starts with the equal-effects and the random-effects
model for the log odds ratio. It then treats the two arms of each trial as a pair of outcomes, the log odds of the event
in the control arm and in the treated arm, with their own between-trial variances and a correlation. That bivariate model
answers a question the univariate model cannot: how does the outcome in the treated arm depend on the baseline risk in
the control arm? Finally a trial-level covariate is added, first to the univariate and then to the bivariate model.

This page follows that sequence with the 13 trials of the BCG vaccine against tuberculosis, `dat.colditz1994` in the
metadat collection: for each trial the number of vaccinated and unvaccinated people with and without tuberculosis,
and the absolute latitude of the study site.

## Code

1. Compute the log odds ratio of each trial with `escalc` and fit the equal-effects and the random-effects model (maximum likelihood) with `rma`.
2. Get a profile likelihood interval for tau^2 with `confint`, and the pooled odds ratio with a prediction interval with `predict`.
3. Reshape the data to two rows per trial with `to.long` and compute the log odds of tuberculosis in each arm (`measure = "PLO"`).
4. Fit the bivariate model with `rma.mv`: one mean per arm, and an unstructured 2 x 2 between-trial covariance matrix (`random = ~ arm | study`, `struct = "UN"`).
5. Use `matreg` on the estimated covariance matrix to get the regression line of the vaccinated-arm log odds on the control-arm log odds.
6. Add latitude: a meta-regression of the log odds ratio (`rma` with `mods = ~ ablat`, with and without the Knapp and Hartung adjustment), and the bivariate model with a latitude slope for each arm.
7. Fit the binomial counterpart of the random-effects model with `rma.glmm`.

```python
# From a univariate to a bivariate random-effects model (13 BCG vaccine trials)
import numpy as np
import pandas as pd
import metafor as mf

## Part 1: log odds ratios
raw = mf.load_dataset("dat.colditz1994")
tabs = dict(ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])
dat = mf.escalc(measure="OR", data=raw, **tabs)
ee = mf.rma(dat["yi"], dat["vi"], method="EE")   # equal effects
ml = mf.rma(dat["yi"], dat["vi"], method="ML")   # random effects, maximum likelihood
ci_tau2 = mf.confint(ml, type="PL")              # profile likelihood interval for tau^2
pred = mf.predict(ml, transf=np.exp)             # pooled odds ratio with prediction interval

## Part 2: the two arms as a bivariate outcome
tl = mf.to_long(measure="OR", data=raw, **tabs)                                # two rows per trial
long = pd.DataFrame({"study": tl["study"].values.astype(int), "group": tl["group"].values.astype(int),
                     "out1": tl["out1"], "out2": tl["out2"], "ablat": tl["ablat"]})
long["arm"] = np.where(long["group"] == 1, "vaccinated", "control")
long = mf.escalc(measure="PLO", xi=long["out1"], mi=long["out2"], data=long)   # log odds of tuberculosis per arm
biv = mf.rma_mv(long["yi"], long["vi"], mods="~ 0 + arm", random="~ arm | study", struct="UN", data=long, method="ML")

# Regression of the vaccinated-arm log odds on the control-arm log odds, from the estimated covariance matrix
line = mf.matreg(y=2, x=[1], R=biv.G, cov=True, means=biv.beta, n=biv.g_levels_comb_k)

# Difference between the arms (the pooled log odds ratio implied by the bivariate model)
arm_diff = mf.predict(biv, newmods=[-1, 1])

## Part 3: latitude as a moderator
reg = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML")
reg_knha = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML", test="knha")
biv_reg = mf.rma_mv(long["yi"], long["vi"], mods="~ 0 + arm + arm:ablat", random="~ arm | study", struct="UN",
                    data=long, method="ML")

## Part 4: the same idea with binomial likelihoods (random study intercepts, random treatment effect)
glmm = mf.rma_glmm(measure="OR", model="UM.RS", nAGQ=1, **tabs)
```

These snippets run on their own from a clone of the repository (see Getting started).

The long data set has this structure (first three rows of the columns used; `group` 1 is the vaccinated arm, `out1` the
number with tuberculosis, `out2` the number without):

| study | group | out1 | out2 | ablat | arm |
|---|---|---|---|---|---|
| 1 | 1 | 4 | 119 | 44 | vaccinated |
| 1 | 2 | 11 | 128 | 44 | control |
| 2 | 1 | 6 | 300 | 55 | vaccinated |

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(ee)
print(ml)
print(ci_tau2)
print(pred)
print(biv)
print(line)
print(arm_diff)
print(reg)
print(reg_knha)
print(biv_reg)
print(glmm)
```

What the code prints with those lines added:

```text
Equal-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):   92.65%
H^2 (total variability / sampling variability):  13.60

Test for Heterogeneity:
Q(df = 12) = 163.1649, p-val < .0001

Model Results:

estimate      se      zval    pval    ci.lb    ci.ub      
 -0.4361  0.0423  -10.3190  <.0001  -0.5190  -0.3533  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of total heterogeneity): 0.3025 (SE = 0.1549)
tau (square root of estimated tau^2 value):      0.5500
I^2 (total heterogeneity / total variability):   91.23%
H^2 (total variability / sampling variability):  11.40

Test for Heterogeneity:
Q(df = 12) = 163.1649, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7420  0.1780  -4.1694  <.0001  -1.0907  -0.3932  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


       estimate   ci.lb   ci.ub 
tau^2    0.3025  0.1151  0.8937 
tau      0.5500  0.3393  0.9454 
I^2(%)  91.2283 79.8303 96.8485 
H^2     11.4003  4.9579 31.7310 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4762 0.3360 0.6749 0.1534 1.4784 


Multivariate Meta-Analysis Model (k = 26; method: ML)

Variance Components:

outer factor: study (nlvls = 13)
inner factor: arm   (nlvls = 2)

            estim    sqrt  k.lvl  fixed       level 
tau^2.1    2.4073  1.5516     13     no     control 
tau^2.2    1.4314  1.1964     13     no  vaccinated 

            rho.cntr  rho.vccn    cntr  vccn 
control            1                 -    13 
vaccinated    0.9467         1      no     - 

Test for Residual Heterogeneity:
QE(df = 24) = 5270.3863, p-val < .0001

Test of Moderators (coefficients 1:2):
QM(df = 2) = 292.4633, p-val < .0001

Model Results:

               estimate      se      zval    pval    ci.lb    ci.ub      
armcontrol      -4.0960  0.4347   -9.4226  <.0001  -4.9480  -3.2440  *** 
armvaccinated   -4.8337  0.3396  -14.2329  <.0001  -5.4994  -4.1681  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt   -1.8437  0.3265  -5.6477  11  0.0001  -2.5623  -1.1252  *** 
x1         0.7300  0.0749   9.7467  11  <.0001   0.5651   0.8948  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

<ListRma pred, se, ci_lb, ci_ub, pi_lb, pi_ub, cr_lb, cr_ub, tau2_level, slab, digits, method, transf, pred_type, pi_dist, pi_se>

Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.0040 (SE = 0.0086)
tau (square root of estimated tau^2 value):             0.0634
I^2 (residual heterogeneity / unaccounted variability): 9.71%
H^2 (unaccounted variability / sampling variability):   1.11
R^2 (amount of heterogeneity accounted for):            98.67%

Test for Residual Heterogeneity:
QE(df = 11) = 25.0954, p-val = 0.0088

Test of Moderators (coefficient 2):
QM(df = 1) = 94.0098, p-val < .0001

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.3710  0.1061   3.4963  0.0005   0.1630   0.5789  *** 
ablat     -0.0327  0.0034  -9.6959  <.0001  -0.0393  -0.0261  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: ML)

tau^2 (estimated amount of residual heterogeneity):     0.0040 (SE = 0.0086)
tau (square root of estimated tau^2 value):             0.0634
I^2 (residual heterogeneity / unaccounted variability): 9.71%
H^2 (unaccounted variability / sampling variability):   1.11
R^2 (amount of heterogeneity accounted for):            98.67%

Test for Residual Heterogeneity:
QE(df = 11) = 25.0954, p-val = 0.0088

Test of Moderators (coefficient 2):
F(df1 = 1, df2 = 11) = 44.5282, p-val < .0001

Model Results:

         estimate      se     tval  df    pval    ci.lb    ci.ub      
intrcpt    0.3710  0.1542   2.4062  11  0.0348   0.0316   0.7103    * 
ablat     -0.0327  0.0049  -6.6729  11  <.0001  -0.0435  -0.0219  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 26; method: ML)

Variance Components:

outer factor: study (nlvls = 13)
inner factor: arm   (nlvls = 2)

            estim    sqrt  k.lvl  fixed       level 
tau^2.1    1.1819  1.0872     13     no     control 
tau^2.2    1.2262  1.1073     13     no  vaccinated 

            rho.cntr  rho.vccn    cntr  vccn 
control            1                 -    13 
vaccinated    1.0000         1      no     - 

Test for Residual Heterogeneity:
QE(df = 22) = 2862.6396, p-val < .0001

Test of Moderators (coefficients 1:4):
QM(df = 4) = 426.2408, p-val < .0001

Model Results:

                     estimate      se     zval    pval    ci.lb    ci.ub      
armcontrol            -6.5087  0.7936  -8.2018  <.0001  -8.0640  -4.9533  *** 
armvaccinated         -6.1171  0.8090  -7.5609  <.0001  -7.7028  -4.5314  *** 
armcontrol:ablat       0.0725  0.0219   3.3057  0.0009   0.0295   0.1154  *** 
armvaccinated:ablat    0.0391  0.0224   1.7471  0.0806  -0.0048   0.0830    . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 13; tau^2 estimator: ML)
Model Type: Unconditional Model with Random Study Effects

tau^2 (estimated amount of total heterogeneity): 0.3198
tau (square root of estimated tau^2 value):      0.5655
I^2 (total heterogeneity / total variability):   91.67%
H^2 (total variability / sampling variability):  12.00

sigma^2 (estimated amount of study level variability): 1.8616
sigma (square root of estimated sigma^2 value):        1.3644

Tests for Heterogeneity:
Wld(df = 12) = 161.1955, p-val < .0001
LRT(df = 12) = 174.1317, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7616  0.1815  -4.1969  <.0001  -1.1172  -0.4059  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

### Regression of the vaccinated arm on the control arm

`matreg` takes the estimated 2 x 2 covariance matrix of the true log odds, the two estimated means and the number of trials,
and returns the regression line that this covariance matrix implies. The inference treats the matrix as if it were a sample covariance matrix of 13 observed pairs,
so the standard errors are approximate.

### Binomial likelihood

`rma.glmm` with `model = "UM.RS"` is the one-step version of the same idea: binomial counts in each arm, a random intercept
for each trial and a random treatment effect. The Laplace approximation is used (`nAGQ = 1`).

### Figures

The L'Abbe plot shows the two arms against each other, one circle per trial, sized by precision. The solid line marks equal
log odds in both arms and the dashed line the pooled log odds ratio. The second figure shows the log odds ratio against latitude with
the fitted meta-regression line and its confidence band.

R:

```r
# Two figures for the BCG trials: arm against arm (L'Abbe plot) and log odds ratio against latitude.
# Writes fig_labbe_r.png and fig_regplot_r.png.
library(metafor)

fit <- rma(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994, method = "ML")
png("fig_labbe_r.png", width = 8, height = 8, units = "in", res = 150)
labbe(fit, grid = TRUE, xlab = "Log odds of tuberculosis, control arm", ylab = "Log odds of tuberculosis, vaccinated arm")
dev.off()

dat <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994)
reg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML")
png("fig_regplot_r.png", width = 9, height = 7, units = "in", res = 150)
regplot(reg, xlab = "Absolute latitude (degrees)", ylab = "Log odds ratio", refline = 0)
dev.off()
```

Python:

```python
# Two figures for the BCG trials: arm against arm (L'Abbe plot) and log odds ratio against latitude.
# Writes fig_labbe_py.png and fig_regplot_py.png.
import matplotlib
matplotlib.use("Agg")
import metafor as mf
from metafor.plot_render import render

raw = mf.load_dataset("dat.colditz1994")
tabs = dict(ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])

def save(plot, file, size):
    fig, ax = render(plot["trace"], figsize=size)
    fig.set_size_inches(*size)
    fig.savefig(file, dpi=150)

fit = mf.rma(measure="OR", method="ML", **tabs)
save(mf.labbe(fit, grid=True, xlab="Log odds of tuberculosis, control arm", ylab="Log odds of tuberculosis, vaccinated arm",
              draw=False), "fig_labbe_py.png", (8, 8))

dat = mf.escalc(measure="OR", data=raw, **tabs)
reg = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML")
save(mf.regplot(reg, xlab="Absolute latitude (degrees)", ylab="Log odds ratio", refline=0, draw=False),
     "fig_regplot_py.png", (9, 7))
```

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:vanhouwelingen2002).

![Python: L'Abbe plot of the two arms](vanhouwelingen2002_files/fig_labbe_py.png)

![Python: log odds ratio against latitude](vanhouwelingen2002_files/fig_regplot_py.png)

## How to read this

The Q statistic is 163.2 on 12 degrees of freedom. The random-effects estimate (-0.74) is far from the equal-effects estimate (-0.44), because the equal-effects model lets the largest trials dominate. The pooled odds ratio is 0.48 with a confidence interval that excludes 1, but the prediction interval for a new trial runs from 0.15 to 1.48 and includes 1. With 13 trials the profile likelihood interval for tau^2 runs from 0.12 to 0.89. The difference of the two arm means is -0.7378 (standard error 0.1797), close to the univariate random-effects estimate of -0.7420 (standard error 0.1780). They are not identical because the bivariate model estimates three between-trial parameters jointly from both arms, while the univariate model estimates one from the differences alone.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:vanhouwelingen2002).

## Not yet available

- In Python, `to_long` returns its own table type with factor columns; the snippet copies the needed columns into a pandas data frame.
- In Python, `labbe` works on an `rma` fit that was built from the 2x2 counts with `measure=`; it stops with a message asking for `measure` when the fit was built from `yi` and `vi` alone. The confidence and prediction bands (the `ci` and `pi` arguments) draw for such a fit; both were run for this page.
- The nonparametric mixture analysis of the 2002 paper (fitted with the R package CAMAN on the <code>metafor</code> project page) is not covered here; it is not a <code>metafor</code> function. A grid-based version is shown on the van Houwelingen et al. (1993) page.

## Credit

Inspired by the van Houwelingen et al. (2002) page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/analyses:vanhouwelingen2002); see the original for the R version. The code, the figures and the text on this page were written for this project. The models are those of van Houwelingen, Arends and Stijnen (2002), Statistics in Medicine, 21, 589 to 624.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
