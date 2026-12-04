# Frequently asked questions

Checked against R <code>metafor</code> 5.3-4: 31 values, largest difference 2.2e-12. [Details](r-check/faq.md)

## Description

The data are the 13 BCG vaccine trials (`dat.bcg`, from the metadat collection; <code>metafor</code> for Python ships a copy, read with `load_dataset`) and a few small invented tables that are typed into the code. The computations are collected in one snippet; the answers below refer to its results.

## Questions that need no computation

**Where does the name come from?** It joins "meta-analysis" and "for R". The Python copy keeps the name because it follows the same functions.

**How do I cite it?** Please cite the original paper by Wolfgang Viechtbauer (2010, Journal of Statistical Software 36(3), 1 to 48, doi 10.18637/jss.v036.i03), because the methods and the defaults are his; the full reference is on the [Credits and links](credits-and-links.md) page. Add the version of the package you ran and the function call, since options such as the estimator of tau squared change the numbers.

**Was it validated?** Each lesson on this site links to a page under [R checks](r-check/index.md) that sets its Python numbers beside the numbers of the original package, with the size of the difference. Agreement with the original says that the copy computes what the original computes; it does not make a model appropriate for your data.

**Are there other meta-analysis packages?** Yes, there are many, for R, for Python and for other languages (the CRAN task view on meta-analysis lists the ones for R). This site does not review them.

## Which functions answer which question

| Question | Functions | Section below |
|---|---|---|
| How are I squared and H squared computed? | `rma`, `fit.I2` | I squared and H squared |
| What does R squared mean for a model with moderators? | `rma` with `mods` | R squared |
| How is the prediction interval computed? | `predict`, `test = "knha"` | Prediction intervals |
| What is the Freeman-Tukey transformation? | `escalc` with `PFT`, `IRFT` | Freeman-Tukey |
| Why do Mantel-Haenszel results differ between programs? | `rma.mh`, `add`, `to`, `drop00` | Mantel-Haenszel |
| Why not use `lm()` with weights? | `rma`, `lm` | Weighted regression |

## Runnable part

```python
# Frequently asked questions: six short computations (13 BCG trials plus small invented tables)
import numpy as np
import metafor as mf

bcg = mf.load_dataset("dat.bcg")
dat = mf.escalc("RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)   # log risk ratios
yi, vi, ablat = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float), np.asarray(bcg["ablat"], float)

# Q: how are I2 and H2 computed?  Estimate tau2, then relate it to a typical sampling variance
fit = mf.rma_uni(yi, vi, method="REML")
wi = 1 / vi
vt = (fit.k - 1) / (wi.sum() - (wi**2).sum() / wi.sum())        # "typical" within-study variance
I2_hand = 100 * fit.tau2 / (fit.tau2 + vt)
H2_hand = (fit.tau2 + vt) / vt
fit_dl = mf.rma_uni(yi, vi, method="DL")                         # with DL, I2 equals the Q-based formula
I2_q = 100 * (fit_dl.QE - (fit_dl.k - 1)) / fit_dl.QE

# Q: what does R2 mean for a model with a moderator?
fit_mod = mf.rma_uni(yi, vi, mods=ablat, method="REML")

# Q: what is the prediction interval?  Default form versus the Knapp-Hartung form
p_def = mf.predict(fit)
fit_kh = mf.rma_uni(yi, vi, method="REML", test="knha")
p_kh = mf.predict(fit_kh)

# Q: what is the Freeman-Tukey transformation?  (invented counts)
xi = np.array([3, 8, 0, 12, 5, 20.0]); ni = np.array([40, 55, 30, 60, 45, 90.0])
ti = np.array([120, 200, 95, 310, 150, 420.0])
d_pft = mf.escalc("PFT", xi=xi, ni=ni)
d_irft = mf.escalc("IRFT", xi=xi, ti=ti)

# Q: why does Mantel-Haenszel differ between programs?  Zero cells are handled by add / to / drop00
ai = np.array([0, 2, 5, 3, 0, 4.0]); bi = np.array([20, 18, 25, 30, 22, 40.0])
ci = np.array([2, 4, 8, 6, 0, 9.0]); di = np.array([18, 16, 22, 24, 20, 31.0])
mh_def = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR")
mh_noadd = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", add=0, to="none", drop00=True)
mh_all = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", add=0.5, to="all", drop00=False)

# Q: why not use a weighted lm() instead of rma()?  Same point estimate, different standard error
d_fe = mf.rma_uni(yi, vi, method="FE")
X = np.column_stack([np.ones(len(yi)), ablat]); W = np.diag(1 / vi)
b_wls = np.linalg.solve(X.T @ W @ X, X.T @ W @ yi)
res_w = yi - X @ b_wls
se_wls_fixed = np.sqrt(np.diag(np.linalg.inv(X.T @ W @ X)))                       # sampling variances taken as known
se_wls_lm = se_wls_fixed * np.sqrt(np.sum(res_w**2 / vi) / (len(yi) - 2))         # what weighted lm() reports
fit_fe_mod = mf.rma_uni(yi, vi, mods=ablat, method="FE")
```

The Python snippet runs from a clone of the repository (see Getting started); the data set is read with `load_dataset`, which returns a pandas data frame, so pandas must be installed. Two of the calls warn that some tables have no events in either arm (the double-zero table of the Mantel-Haenszel example); that is expected and is explained below.

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print("tau2, I2 by hand, H2 by hand, I2 from Q (DL):", fit.tau2, I2_hand, H2_hand, I2_q)
print(fit)
print(fit_mod)
print(p_def)
print(p_kh)
print(d_pft)
print(d_irft)
print(mh_def)
print(mh_noadd)
print(mh_all)
print("WLS coefficients, standard error taking the variances as known, standard error as lm() reports it:")
print(b_wls, se_wls_fixed, se_wls_lm)
print(d_fe)
print(fit_fe_mod)
```

What the code prints with those lines added:

```text
tau2, I2 by hand, H2 by hand, I2 from Q (DL): 0.3132433259808948 92.22138607496557 12.855760803112137 92.11734685456204

Random-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  <.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0764 (SE = 0.0591)
tau (square root of estimated tau^2 value):             0.2763
I^2 (residual heterogeneity / unaccounted variability): 68.39%
H^2 (unaccounted variability / sampling variability):   3.16
R^2 (amount of heterogeneity accounted for):            75.62%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 16.3571, p-val < .0001

Model Results:

         estimate      se     zval    pval    ci.lb    ci.ub      
intrcpt    0.2515  0.2491   1.0095  0.3127  -0.2368   0.7397      
mods      -0.0291  0.0072  -4.0444  <.0001  -0.0432  -0.0150  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.7145 0.1798 -1.0669 -0.3622 -1.8667 0.4376 


    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.7145 0.1808 -1.1084 -0.3206 -1.9960 0.5670 


      yi     vi 
1 0.2958 0.0062 
2 0.4000 0.0045 
3 0.0903 0.0082 
4 0.4697 0.0041 
5 0.3527 0.0055 
6 0.4945 0.0028 


      yi     vi 
1 0.1703 0.0021 
2 0.2061 0.0013 
3 0.0513 0.0026 
4 0.2008 0.0008 
5 0.1913 0.0017 
6 0.2209 0.0006 


Equal-Effects Model (k = 6)

I^2 (total heterogeneity / total variability):  0.00%
H^2 (total variability / sampling variability): 0.14

Test for Heterogeneity: 
Q(df = 4) = 0.5722, p-val = 0.9661

Model Results (log scale):

estimate      se     zval    pval    ci.lb    ci.ub 
 -0.9273  0.3541  -2.6185  0.0088  -1.6214  -0.2332 

Model Results (OR scale):

estimate   ci.lb   ci.ub 
  0.3956  0.1976  0.7920 

Cochran-Mantel-Haenszel Test:    CMH = 6.2118, df = 1, p-val = 0.0127
Tarone's Test for Heterogeneity: X^2 = 1.1901, df = 4, p-val = 0.8797


Equal-Effects Model (k = 6)

I^2 (total heterogeneity / total variability):  0.00%
H^2 (total variability / sampling variability): 0.11

Test for Heterogeneity: 
Q(df = 3) = 0.3261, p-val = 0.9550

Model Results (log scale):

estimate      se     zval    pval    ci.lb    ci.ub 
 -0.9273  0.3541  -2.6185  0.0088  -1.6214  -0.2332 

Model Results (OR scale):

estimate   ci.lb   ci.ub 
  0.3956  0.1976  0.7920 

Cochran-Mantel-Haenszel Test:    CMH = 6.2118, df = 1, p-val = 0.0127
Tarone's Test for Heterogeneity: X^2 = 1.1901, df = 4, p-val = 0.8797


Equal-Effects Model (k = 6)

I^2 (total heterogeneity / total variability):  0.00%
H^2 (total variability / sampling variability): 0.17

Test for Heterogeneity: 
Q(df = 5) = 0.8648, p-val = 0.9727

Model Results (log scale):

estimate      se     zval    pval    ci.lb    ci.ub 
 -0.9273  0.3541  -2.6185  0.0088  -1.6214  -0.2332 

Model Results (OR scale):

estimate   ci.lb   ci.ub 
  0.3956  0.1976  0.7920 

Cochran-Mantel-Haenszel Test:    CMH = 6.2118, df = 1, p-val = 0.0127
Tarone's Test for Heterogeneity: X^2 = 1.1901, df = 4, p-val = 0.8797

WLS coefficients, standard error taking the variances as known, standard error as lm() reports it:
[ 0.34356458 -0.02923693] [0.08104878 0.00265243] [0.13547316 0.00443354]

Fixed-Effects Model (k = 13)

I^2 (total heterogeneity / total variability):   92.12%
H^2 (total variability / sampling variability):  12.69

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se      zval    pval    ci.lb    ci.ub      
 -0.4303  0.0405  -10.6247  <.0001  -0.5097  -0.3509  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Fixed-Effects with Moderators Model (k = 13)

I^2 (residual heterogeneity / unaccounted variability): 64.21%
H^2 (unaccounted variability / sampling variability):   2.79
R^2 (amount of heterogeneity accounted for):            77.98%

Test for Residual Heterogeneity:
QE(df = 11) = 30.7331, p-val = 0.0012

Test of Moderators (coefficient 2):
QM(df = 1) = 121.4999, p-val < .0001

Model Results:

         estimate      se      zval    pval    ci.lb    ci.ub      
intrcpt    0.3436  0.0810    4.2390  <.0001   0.1847   0.5024  *** 
mods      -0.0292  0.0027  -11.0227  <.0001  -0.0344  -0.0240  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

### I squared and H squared

`I2` and `H2` are not defined by the Q test. They compare the estimated amount of heterogeneity, tau squared, with a typical sampling variance of one study: I squared is the share
tau squared / (tau squared + typical variance), and H squared is (tau squared + typical variance) / typical variance. The typical variance is computed from the weights, as in the first block of the snippet.
With the DL estimator the share equals the familiar Q-based quantity (Q - df) / Q, which is why textbook formulas and the output of a REML fit agree only when the estimator is DL. Here the REML fit
gives I squared of 92.22 percent and H squared of 12.86; the DL fit gives 92.12 percent.

### R squared

R squared in a mixed-effects meta-regression is the share of the heterogeneity (tau squared) that the moderators explain, compared with the model without moderators: 1 minus the ratio of the two values of tau squared,
truncated at 0. Here latitude brings tau squared from 0.3132 to 0.0764, an R squared of 75.6 percent. It is a rough descriptive number: with 13 studies it is imprecise, it compares two models fitted with the
same estimator, and it does not say that the moderator causes the reduction.

### Prediction intervals

The confidence interval describes where the average effect lies. The prediction interval describes where the effect of a new study from the same population would lie, so it also includes tau squared.
The default interval adds tau squared to the variance of the estimate and uses a normal reference distribution. With `test = "knha"` the Knapp-Hartung adjustment is used, which uses a t distribution and rescales the variance
of the estimate, and `predict` then gives a wider interval. For the BCG data the default prediction interval runs from -1.867 to 0.438 and the Knapp-Hartung one from -1.996 to 0.567
(log risk ratios; the interval includes 0, even though the confidence interval of the average effect does not).

### Freeman-Tukey transformation

For a count `xi` out of `ni`, the double-arcsine (Freeman-Tukey) transformation of a proportion averages the arcsine square roots of `xi / (ni + 1)` and `(xi + 1) / (ni + 1)`, and its sampling variance is 1 / (4 ni + 2), so
that the variance depends on the sample size but not on the unknown proportion. The version for rates uses the square roots of `xi / ti` and `(xi + 1) / ti`, with sampling variance 1 / (4 ti). These transformations allow
studies with 0 events, which the plain logit or log cannot handle without a correction. Results are on the transformed scale, so they need back-transformation before they are reported as a proportion or a rate.
The counts here are invented. The row for study 3 has 0 events and still gives a finite effect size. In the last row of the table, the difference column is the largest difference over all six studies, not only the study shown.

### Mantel-Haenszel and zero cells

The Mantel-Haenszel estimate of an odds ratio is a ratio of two sums over tables, so a table with a zero cell does not break it, and for these tables the estimate and its standard error do not depend on the continuity correction.
What does depend on the correction is anything that works on each table separately, such as the Q statistic for heterogeneity. Programs differ in the default for zero cells (whether half a unit is added, to which cells,
and whether tables with no events in either group are dropped), so two programs can give the same pooled estimate but different heterogeneity statistics. In <code>metafor</code> the settings are `add`, `to` and `drop00`. In this example the default log odds ratio is
-0.9273 with standard error 0.3541 under all three settings, while Q is 0.5722 by default, 0.3261 with no correction and 0.8648 when half a unit is added to every cell.

### Weighted regression is not the same as rma()

A weighted least squares fit with weights 1 / vi gives the same coefficients as the fixed-effect meta-regression. The standard errors differ, because an ordinary weighted `lm()` estimates a residual variance from the data and multiplies the covariance
matrix by it, whereas a meta-analysis treats the sampling variances as known. In the snippet the slope of latitude is -0.02924 in both; its standard error is 0.00265 when the variances are treated as known (the value of `rma`) and
0.00443 the way `lm()` would report it, 1.67 times larger because the data are more variable than the sampling variances alone would imply. A random-effects model (the default of `rma`) handles that
extra variation with tau squared instead of rescaling. The Python numbers are computed with plain matrix algebra, so they do not depend on a regression package.

## How to read this

Each answer has the numbers that the code above printed. I squared, H squared and R squared are descriptive: they say how much of the variation between studies is more than sampling error, and how much of that a moderator accounts for. A prediction interval is wider than a confidence interval because it also includes the heterogeneity between studies. With few studies all of these are imprecise, so read them as rough guides.


## Source of the idea

Inspired by the Frequently Asked Questions page of the <code>metafor</code> project; see the [original](https://www.metafor-project.org/doku.php/faq) for the R version.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
