# Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators</p>
```

R functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 39 values, largest difference 9.3e-13. [Details](../r-check/analyses/lipsey2001.md)

## Description

The wiki entry that carries this name is an old page that says it is outdated and points to a newer version. This page is a current replacement for the topic the name stands for: the analysis workflow
taught in Lipsey and Wilson's textbook *Practical Meta-Analysis* (2001) for studies that compare two groups on a continuous outcome. The workflow is: convert each study to a standardised mean difference with the
small-sample correction (Hedges' g); combine the studies with a random-effects model whose between-study variance is estimated by the method of moments; judge heterogeneity with the Q statistic; and explain heterogeneity with
moderators, either a categorical moderator (the textbook's "analogue to the ANOVA") or a continuous one (a weighted regression). In <code>metafor</code> all of it is `escalc` followed by `rma`, with the `mods` argument for the moderators.

The data are invented for this page: ten two-group studies with a post-test mean, standard deviation and sample size per group, a setting (school or clinic) and the hours of treatment. The file `studies.csv` and the script `make_data.R` that wrote it are in this folder; no real data are used.

## Code

1. Read the ten studies.
2. Compute Hedges' g and its sampling variance with `escalc(measure = "SMD")`.
3. Fit the random-effects model with the method-of-moments (`DL`) and REML estimators of the between-study variance.
4. Test the categorical moderator setting; get the mean effect in each setting.
5. Test the continuous moderator hours.
6. Draw a forest plot.

```python
# Random-effects meta-analysis of standardised mean differences with a categorical and a continuous moderator (ten invented studies)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.read_csv("studies.csv")   # columns: study, setting, hours, n1i, m1i, sd1i, n2i, m2i, sd2i (invented data)

# Standardised mean difference (bias-corrected, Hedges' g) from the group summaries
d = mf.escalc(measure="SMD", m1i=dat["m1i"], sd1i=dat["sd1i"], n1i=dat["n1i"], m2i=dat["m2i"], sd2i=dat["sd2i"], n2i=dat["n2i"], data=dat)
dat = pd.DataFrame({"study": dat["study"], "setting": dat["setting"], "hours": dat["hours"],
                    "yi": np.asarray(d["yi"], float), "vi": np.asarray(d["vi"], float)})

# Overall effect: method-of-moments (DerSimonian-Laird) and REML estimates of the between-study variance
res_dl = mf.rma(dat["yi"], dat["vi"], method="DL")
res_reml = mf.rma(dat["yi"], dat["vi"], method="REML", slab=list(dat["study"]))
print(res_reml)

# Categorical moderator (the "analogue to the ANOVA"): test of the moderator and the mean effect in each setting
res_set = mf.rma(dat["yi"], dat["vi"], mods="~ setting", data=dat)
res_mean = mf.rma(dat["yi"], dat["vi"], mods="~ setting - 1", data=dat)
print(res_set)
print(res_mean.beta, res_mean.se)

# Continuous moderator (a weighted regression on the hours of treatment)
res_hrs = mf.rma(dat["yi"], dat["vi"], mods="~ hours", data=dat)
print(res_hrs)

# Forest plot of the ten studies with the REML summary
r = mf.forest(res_reml, header=True, xlab="Standardised mean difference", mlab="Random effects (REML)", draw=False)
fig, ax = render(r["trace"], figsize=(7, 4.5)); fig.set_size_inches(7, 4.5)
fig.savefig("forest_Python.png", dpi=200); plt.close(fig)
```

## Output

What the code above prints:

```text
Random-Effects Model (k = 10; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0240 (SE = 0.0373)
tau (square root of estimated tau^2 value):      0.1549
I^2 (total heterogeneity / total variability):   30.28%
H^2 (total variability / sampling variability):  1.43

Test for Heterogeneity:
Q(df = 9) = 12.2033, p-val = 0.2021

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub     
  0.2867  0.0895  3.2035  0.0014  0.1113  0.4622  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Mixed-Effects Model (k = 10; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0 (SE = 0.0269)
tau (square root of estimated tau^2 value):             0
I^2 (residual heterogeneity / unaccounted variability): 0.00%
H^2 (unaccounted variability / sampling variability):   1.00
R^2 (amount of heterogeneity accounted for):            100.00%

Test for Residual Heterogeneity:
QE(df = 8) = 6.4797, p-val = 0.5937

Test of Moderators (coefficient 2):
QM(df = 1) = 5.7235, p-val = 0.0167

Model Results:

               estimate      se    zval    pval    ci.lb   ci.ub    
intrcpt          0.0976  0.1124  0.8680  0.3854  -0.1227  0.3178    
settingschool    0.3573  0.1493  2.3924  0.0167   0.0646  0.6499  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

[0.09755281 0.45481344] [0.1123859 0.0983339]

Mixed-Effects Model (k = 10; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0 (SE = 0.0275)
tau (square root of estimated tau^2 value):             0
I^2 (residual heterogeneity / unaccounted variability): 0.00%
H^2 (unaccounted variability / sampling variability):   1.00
R^2 (amount of heterogeneity accounted for):            100.00%

Test for Residual Heterogeneity:
QE(df = 8) = 7.1207, p-val = 0.5237

Test of Moderators (coefficient 2):
QM(df = 1) = 5.0825, p-val = 0.0242

Model Results:

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt   -0.1000  0.1922  -0.5202  0.6029  -0.4767  0.2767    
hours      0.0228  0.0101   2.2544  0.0242   0.0030  0.0426  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## Results

With the method-of-moments estimator the average effect is 0.2884 (standard error 0.0870, interval 0.1180 to 0.4588); with REML it is 0.2867 (standard error 0.0895).
The studies are only mildly heterogeneous: Q = 12.20 on 9 degrees of freedom (p = 0.202), I^2 = 30 percent. In this invented data set the mean effect is
0.455 in schools and 0.098 in clinics; the difference of 0.357 is tested by QM = 5.72 (p = 0.017).

### Figure: Forest plot of the ten studies

![Forest plot of the ten studies, Python](lipsey2001_files/forest_Python.png)

The forest plot is drawn by the plot function and shows the random-effects summary of the ten studies.

## How to read this

The method-of-moments estimate of tau^2 (0.0197) and the REML estimate (0.0240) differ a little, and so do the pooled effects and their standard errors. Report the estimator used. The Q statistic does not depend on it (12.2033 for both). The moderator test QM compares the settings, and QE is the heterogeneity left within them. With the intercept removed (`~ setting - 1`) the coefficients are the group means directly, but the QM test of that model is a test that both means are zero, not a test of the difference; use the model with the intercept for the difference. After either moderator the between-study variance is estimated as 0.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html).

## Not yet available

Nothing needed for this page is missing in either package.

## Credit

Inspired by the Lipsey and Wilson (2001) analysis entry of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses:lipsey2001, an outdated notice); see the original for the R version. Reference: Lipsey, M. W. and Wilson, D. B. (2001). Practical Meta-Analysis. Sage.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
