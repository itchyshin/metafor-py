# Cluster-robust inference for dependent effect sizes

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Cluster-robust inference for dependent effect sizes</p>
```

R functions used here: [`robust`](https://wviechtb.github.io/metafor/reference/robust.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 131 values, 9 of them above the tolerance of the check (largest difference 4.1e+00). The recorded reason is on the [details page](../r-check/analyses/cluster-robust.md).

## Description

When a study contributes several effect sizes computed from the same people, their sampling errors are correlated, but the size of that correlation is almost never reported.
A common way through has two parts. First fit a *working model* that describes the dependence as well as one can: a guessed correlation between sampling errors (built with `vcalc`)
and random effects for studies and for effect sizes within studies (`rma.mv`). Then replace the model-based standard errors with *cluster-robust* ones (`robust`), which stay valid
even when the working model is wrong, as long as the studies are independent of each other. With few studies the robust standard errors need a small-sample correction;
the `clubSandwich = TRUE` option gives the bias-reduced "CR2" estimator with Satterthwaite degrees of freedom (Pustejovsky and Tipton, 2022).

This page uses `dat.tannersmith2016` from the metadat collection: 113 correlations (on the Fisher z scale) between school motivation or attitudes and later delinquent behaviour, from 17 longitudinal studies that contribute 2 to 12 correlations each. The data set is meant for teaching, not as a current review of the topic. In Python the CR2 computations are built in, so no extra package is needed.

## Code

1. Load the data, give every effect size its own id and centre age at 14 years.
2. Build the sampling covariance matrix with `vcalc`, assuming a correlation of 0.6 between sampling errors from the same study.
3. Fit the working model with `rma.mv`: random effects for studies and for effect sizes within studies.
4. Apply `robust` three ways: CR0 (`adjust = FALSE`), CR1 (the default) and CR2 (`clubSandwich = TRUE`).
5. Fit a deliberately wrong working model (all estimates independent) and see what the robust step does to it.
6. Add moderators (sex composition of the sample, age), then test and predict from the robust fits with `anova` and `predict`.
7. Repeat the main fit with assumed correlations of 0.4 and 0.8.
8. Draw the estimate and interval from each approach.

```python
# Cluster-robust inference for dependent effect sizes (113 correlations from 17 studies: school motivation and later delinquency)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

dat = mf.load_dataset("dat.tannersmith2016")   # columns: studyid, yi, vi, sei, aget1, aget2, propmale, sexmix
dat = dat.assign(esid=np.arange(1, len(dat) + 1),   # one id per effect size
                 age=dat["aget1"] - 14)             # age at the first measurement, centred at 14 years

# Working model: sampling errors within a study correlate 0.6, plus random effects for studies and effect sizes
V = mf.vcalc(dat["vi"], dat["studyid"], obs=dat["esid"], rho=0.6)
res = mf.rma_mv(dat["yi"], V, random="~ 1 | studyid/esid", data=dat)
print(res)

# Three cluster-robust versions of the same fit
rob_cr0 = mf.robust(res, cluster="studyid", adjust=False)        # plain sandwich
rob_cr1 = mf.robust(res, cluster="studyid")                      # small-sample factor n/(n-p), t with n-p df
rob_cr2 = mf.robust(res, cluster="studyid", clubSandwich=True)   # bias-reduced, Satterthwaite df
print(rob_cr2)

# A deliberately wrong working model (all 113 estimates independent), then repaired by the robust step
naive = mf.rma(dat["yi"], dat["vi"])
naive_cr2 = mf.robust(naive, cluster=dat["studyid"], clubSandwich=True)

# Meta-regression: sex composition of the sample and age
resm = mf.rma_mv(dat["yi"], V, mods="~ sexmix + age", random="~ 1 | studyid/esid", data=dat)
resm_cr1 = mf.robust(resm, cluster="studyid")
resm_cr2 = mf.robust(resm, cluster="studyid", clubSandwich=True)
print(resm_cr2)

# Robust test of the two sexmix coefficients, and predicted averages for the three groups at age 14
wald_cr1 = mf.anova(resm_cr1, btt=[2, 3])
newmods = pd.DataFrame({"male": [0, 1, 0], "mixed": [0, 0, 1], "age": [0, 0, 0]}, index=["female", "male", "mixed"])
pred_cr1 = mf.predict(resm_cr1, newmods=newmods.to_numpy())
print(wald_cr1)
print(pred_cr1)

# The same three steps from the CR2 fit (R and Python differ here, see the results)
wald_cr2 = mf.anova(resm_cr2, btt=[2, 3])
con_cr2 = mf.anova(resm_cr2, X=[[0, 1, -1, 0]])   # male minus mixed
pred_cr2 = mf.predict(resm_cr2, newmods=newmods.to_numpy())

# How much does the assumed correlation matter?
sens = []
for rho in (0.4, 0.6, 0.8):
    Vr = mf.vcalc(dat["vi"], dat["studyid"], obs=dat["esid"], rho=rho)
    sens.append(mf.robust(mf.rma_mv(dat["yi"], Vr, random="~ 1 | studyid/esid", data=dat), cluster="studyid", clubSandwich=True))

# Figure: the average correlation (z scale) with its 95% interval under each approach
fits = {"Independence model, model-based": naive, "Independence model, CR2": naive_cr2,
        "Multilevel model, model-based": res, "Multilevel model, CR0": rob_cr0,
        "Multilevel model, CR1": rob_cr1, "Multilevel model, CR2": rob_cr2}
tab = pd.DataFrame({"est": [float(np.ravel(f.beta)[0]) for f in fits.values()],
                    "lb": [float(np.ravel(f.ci_lb)[0]) for f in fits.values()],
                    "ub": [float(np.ravel(f.ci_ub)[0]) for f in fits.values()]}, index=list(fits))
fig, ax = plt.subplots(figsize=(7.5, 4))
ypos = np.arange(len(tab))[::-1]
ax.hlines(ypos, tab["lb"], tab["ub"], color="black", lw=2)
ax.plot(tab["est"], ypos, "o", color="black")
ax.axvline(tab.loc["Multilevel model, model-based", "est"], ls=":", color="grey")
ax.set_yticks(ypos, tab.index)
ax.set_xlabel("Average effect (Fisher z) with 95% interval")
fig.savefig("intervals_Python.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

The cluster variable can be given as a column name of the data (`cluster="studyid"`) or as the column itself.

## Output

What the code above prints:

```text
Multivariate Meta-Analysis Model (k = 113; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed        factor 
sigma^2.1  0.0046  0.0676     17     no       studyid 
sigma^2.2  0.0061  0.0779    113     no  studyid/esid 

Test for Heterogeneity:
Q(df = 112) = 469.1511, p-val < .0001

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.1025  0.0237  4.3149  <.0001  0.0559  0.1490  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 113; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed        factor 
sigma^2.1  0.0046  0.0676     17     no       studyid 
sigma^2.2  0.0061  0.0779    113     no  studyid/esid 

Test for Heterogeneity:
Q(df = 112) = 469.1511, p-val < .0001

Number of estimates:   113
Number of clusters:    17
Estimates per cluster: 2-12 (mean: 6.65, median: 7)

Model Results:

estimate      se¹    tval¹     df¹    pval¹   ci.lb¹   ci.ub¹      
  0.1025  0.0237   4.3184   15.28   0.0006   0.0520   0.1529   *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) results based on cluster-robust inference (var-cov estimator: CR2,
   approx t-test and confidence interval, df: Satterthwaite approx)


Multivariate Meta-Analysis Model (k = 113; method: REML)

Variance Components:

            estim    sqrt  nlvls  fixed        factor 
sigma^2.1  0.0059  0.0770     17     no       studyid 
sigma^2.2  0.0061  0.0781    113     no  studyid/esid 

Test for Residual Heterogeneity:
QE(df = 109) = 451.0558, p-val < .0001

Number of estimates:   113
Number of clusters:    17
Estimates per cluster: 2-12 (mean: 6.65, median: 7)

Test of Moderators (coefficients 2:4):¹
F(df1 = 3, df2 = 6.38) = 0.0452, p-val = 0.9861

Model Results:

             estimate      se¹     tval¹    df¹    pval¹    ci.lb¹   ci.ub¹    
intrcpt        0.1094  0.0692    1.5817   2.97   0.2127   -0.1120   0.3308     
sexmixmale    -0.0177  0.0824   -0.2153    6.2   0.8365   -0.2179   0.1824     
sexmixmixed    0.0007  0.0733    0.0091   6.37   0.9930   -0.1763   0.1776     
age           -0.0055  0.0213   -0.2584    5.1   0.8062   -0.0598   0.0488     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

1) results based on cluster-robust inference (var-cov estimator: CR2,
   approx t/F-tests and confidence intervals, df: Satterthwaite approx)


Test of Moderators (coefficients 2:3):
F(df1 = 2, df2 = 13) = 0.0602, p-val = 0.9419


    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
1 0.1094 0.0666 -0.0345 0.2533 -0.1678 0.3866 
2 0.0917 0.0477 -0.0114 0.1948 -0.1667 0.3501 
3 0.1101 0.0244  0.0574 0.1628 -0.1326 0.3528 
```

## Results

The working model puts the average correlation at 0.1025 on the z scale (model-based standard error 0.0237), with variance 0.0046 between studies and 0.0061 within studies.
The CR2 standard error is 0.0237, almost the same, and the test uses a t distribution with 15.28 degrees of freedom instead of a normal distribution, so the interval is a little wider: 0.0520 to 0.1529.

### Cluster-robust inference for the average effect

CR0 is the plain sandwich estimator, CR1 multiplies it by n / (n - p) with n = 17 studies, and both use a t distribution with n - p degrees of freedom. CR2 adjusts each study's residuals before forming the sandwich and estimates the degrees of freedom from the data.

### Figure: Average effect and 95% interval under each approach

![Average effect and 95% interval under each approach, Python](cluster-robust_files/intervals_Python.png)

The figure is drawn with matplotlib from the fitted objects. The dotted line marks the estimate of the multilevel working model.

### CR1 version: coefficients, test of the sex composition, predicted averages

The predicted averages are for samples of girls only, boys only and mixed samples at age 14 (the rows of `newmods` are the two dummy variables and centred age).

### Follow-up steps on the CR2 fit, where R and Python differ

In R, `anova` and `predict` on a CR2 fit ask clubSandwich for a new Satterthwaite approximation for every test, contrast and predicted value. Python reuses degrees of freedom that are already stored in the fit (on this data set: for `btt` the omnibus df of the whole fit, for the contrast in `X` the df of the second coefficient, and for `newmods` the df of the intercept, one t quantile used for every row), so its statistic for the two-coefficient test, its degrees of freedom and therefore its p values and interval limits differ from R. Estimates and standard errors agree everywhere; only the reference distribution differs.

## How to read this

The model-based and robust standard errors of the average are nearly equal (0.0237 against 0.0237); when they are far apart, the working model is missing something. Treating all 113 correlations as independent gives a standard error of 0.0109, too small because dependent estimates are counted as separate evidence, and its CR2 version is 0.0170 with only 11.4 degrees of freedom. The estimate itself (0.1156) still comes from the poorer weights, so a good working model plus the robust step is better than the robust step alone. In the meta-regression the Satterthwaite degrees of freedom run from 3.0 to 6.4, far below the 13 that CR1 assumes for every coefficient.

Wolfgang Viechtbauer's reference pages for the functions used here: [`robust`](https://wviechtb.github.io/metafor/reference/robust.html).

## Not yet available

Tested in Python and R on this data set:

- `anova` on a CR2 fit runs but does not recompute the Satterthwaite approximation for the chosen coefficients or contrast, so it differs from R (table above).
- `predict` with `newmods` on a CR2 fit reuses the degrees of freedom of the intercept (2.97) for every row of `newmods`, with the same t quantile in all rows, instead of computing new ones for each predicted value. Interval limits therefore differ from R in the rows whose R degrees of freedom differ from the intercept's. That the rows differ because of this reuse was read off the stored limits, not tested by changing the code.

## Credit

Inspired by the worked analyses of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses) and its documentation of cluster-robust inference (https://wviechtb.github.io/metafor/reference/robust.html); see the original for the R version.
References: Tanner-Smith, E. E., Tipton, E., and Polanin, J. R. (2016). Handling complex meta-analytic data structures using robust variance estimates: A tutorial in R. Journal of Developmental and Life-Course Criminology, 2, 85-112.
Pustejovsky, J. E., and Tipton, E. (2022). Meta-analysis with robust variance estimation: Expanding the range of working models. Prevention Science, 23, 425-438.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
