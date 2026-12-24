# Frequently needed recipes

Checked against R <code>metafor</code> 5.3-4: 115 values, largest difference 4.8e-11. [Details](r-check/recipes.md)

## Description

The recipes build on each other: recipe 1 creates the data used by recipes 2 to 10, and the names of the fitted models (`res`, `mr`, `by_alloc`) are reused later.

The data are three sets from the metadat collection: the 13 BCG vaccine trials (`dat.bcg`, counts of tuberculosis cases), nine studies of specialist stroke care (`dat.normand1999`, means and standard deviations of the length of hospital stay) and 100 effect sizes from 17 studies on the association between recidivism and mental health (`dat.assink2016`).

## Setup

```python
# Fifteen short recipes for common meta-analysis tasks, each a few lines
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

bcg = mf.load_dataset("dat.bcg")   # a pandas DataFrame, 13 BCG vaccine trials
```

## 1. Compute effect sizes from 2x2 counts

Each trial reports how many people fell ill in the vaccinated and in the control group. `escalc` turns the four counts into a log risk ratio `yi` and its sampling variance `vi`. In Python the result is converted to a pandas DataFrame with `.to_pandas()`.

```python
# 1. Effect sizes from 2x2 counts: log risk ratios (columns are given by name)
dat = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg).to_pandas()
dat["label"] = dat["author"] + " " + dat["year"].astype(str)
```

| Recipe 1: log risk ratios | Python |
|---|---|
| yi, Aronson 1948 | -0.889311 |
| vi, Aronson 1948 | 0.325585 |
| yi, Ferguson & Simes 1949 | -1.58539 |
| vi, Ferguson & Simes 1949 | 0.194581 |
| yi, Comstock et al 1976 | -0.0173139 |
| vi, Comstock et al 1976 | 0.0714047 |

## 2. Pool the studies and report a risk ratio

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

The model is fitted on the log scale, where the sampling distribution is close to normal, and the result is moved back to the risk ratio scale for reporting. Here the pooled risk ratio is 0.49 (95% CI 0.34 to 0.70): on average the vaccine about halves the risk.

```python
# 2. Pool with a random-effects model and report the result as a risk ratio
res = mf.rma(dat["yi"], dat["vi"], slab=dat["label"].tolist())
pred = mf.predict(res, transf=np.exp, digits=3)
print(pred)
```

| Recipe 2: pooled result | Python |
|---|---|
| Pooled log risk ratio | -0.714532 |
| Standard error | 0.179782 |
| tau^2 (REML) | 0.313243 |
| I^2 (%) | 92.2214 |
| Pooled risk ratio | 0.489421 |
| 95% CI, lower | 0.344074 |
| 95% CI, upper | 0.696166 |

## 3. Give a prediction interval

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

The confidence interval describes the average effect. The prediction interval describes where the true effect of one new, comparable trial may lie, and it is much wider when the trials disagree. Here it runs from 0.15 to 1.55, so a new trial with no benefit at all would not be surprising. `predict` returns both intervals in one call.

```python
# 3. Prediction interval: where the true effect of a new study is expected to fall
print(pred.pi_lb, pred.pi_ub)
```

| Recipe 3: prediction interval | Python |
|---|---|
| 95% prediction interval, lower (risk ratio) | 0.154634 |
| 95% prediction interval, upper (risk ratio) | 1.54903 |

## 4. Report heterogeneity with confidence intervals

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

A point estimate of `tau^2` or `I^2` from 13 trials is imprecise, and the interval says how imprecise. `confint` gives Q-profile intervals: `I^2` is 92% with a 95% CI from 82% to 98%.

```python
# 4. Confidence intervals for tau^2, tau, I^2 and H^2, as a labelled DataFrame
het = mf.confint(res)
het_tab = pd.DataFrame(het.random, index=["tau2", "tau", "I2", "H2"], columns=["estimate", "ci_lb", "ci_ub"])
print(het_tab)
```

| Recipe 4: heterogeneity | Python |
|---|---|
| tau^2: estimate | 0.313243 |
| tau^2: 95% CI, lower | 0.119695 |
| tau^2: 95% CI, upper | 1.11149 |
| tau: estimate | 0.559681 |
| tau: 95% CI, lower | 0.34597 |
| tau: 95% CI, upper | 1.05427 |
| I^2 (%): estimate | 92.2214 |
| I^2 (%): 95% CI, lower | 81.9177 |
| I^2 (%): 95% CI, upper | 97.6781 |
| H^2: estimate | 12.8558 |
| H^2: 95% CI, lower | 5.53028 |
| H^2: 95% CI, upper | 43.068 |

## 5. Pool odds ratios instead of risk ratios

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

Only the `measure` changes. The other measures for 2x2 tables work the same way (`"RD"` for risk differences, `"AS"` for the arcsine difference, `"PETO"` for Peto's odds ratio).

```python
# 5. Pool odds ratios instead: change the measure, keep everything else
dat_or = mf.escalc(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg).to_pandas()
res_or = mf.rma(dat_or["yi"], dat_or["vi"])
print(mf.predict(res_or, transf=np.exp, digits=3))
```

| Recipe 5: odds ratios | Python |
|---|---|
| Pooled log odds ratio | -0.745178 |
| Standard error | 0.186028 |
| tau^2 (REML) | 0.337772 |
| Pooled odds ratio | 0.47465 |
| 95% CI, lower | 0.32963 |
| 95% CI, upper | 0.683472 |

## 6. Test moderators and predict at chosen values

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

Moderators go into `mods` as a formula. `predict` with `newmods` gives the expected effect at chosen values: one row per scenario, one column per moderator, in the order of the formula. At latitude 20 the predicted risk ratio is 0.71, at latitude 40 it is 0.40.

```python
# 6. Test moderators and predict at chosen values (latitude 20 and 40 degrees, year 1970)
mr = mf.rma(dat["yi"], dat["vi"], mods="~ ablat + year", data=dat)
print(mf.anova(mr, btt=[2, 3]))                      # coefficients are numbered from 1, as in R
new = pd.DataFrame({"ablat": [20, 40], "year": [1970, 1970]})
pred_mr = mf.predict(mr, newmods=new.to_numpy(), transf=np.exp)
print(pred_mr)
```

| Recipe 6: moderators | Python |
|---|---|
| Intercept | -3.54551 |
| Coefficient of ablat | -0.0280113 |
| Coefficient of year | 0.00190756 |
| QM for ablat and year (2 df) | 12.2043 |
| p value of QM | 0.00223811 |
| Latitude 20, year 1970: predicted risk ratio | 0.706209 |
| Latitude 20, year 1970: 95% CI, lower | 0.514907 |
| Latitude 20, year 1970: 95% CI, upper | 0.968585 |
| Latitude 40, year 1970: predicted risk ratio | 0.403302 |
| Latitude 40, year 1970: 95% CI, lower | 0.295635 |
| Latitude 40, year 1970: 95% CI, upper | 0.550179 |

## 7. Estimate subgroups and test whether they differ

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

Two questions are answered separately. Fitting the model within each subgroup gives one estimate (and one `tau^2`) per subgroup. Using the grouping variable as a moderator gives a test of whether the subgroup means differ, with one common `tau^2`. Here the test gives QM = 1.77 on 2 degrees of freedom (p = 0.41): no clear evidence that the allocation method matters.

```python
# 7. Subgroups: one estimate per allocation method (groupby), and a test of whether they differ
by_alloc = {name: mf.rma(d["yi"], d["vi"]) for name, d in dat.groupby("alloc", observed=True)}
print(pd.DataFrame({name: {"k": m.k, "estimate": m.beta[0], "se": m.se[0], "tau2": m.tau2} for name, m in by_alloc.items()}))
sub = mf.rma(dat["yi"], dat["vi"], mods="~ alloc", data=dat)
print(sub.QM, sub.QMp)
```

| Recipe 7: subgroups | Python |
|---|---|
| alternate: number of trials | 2 |
| alternate: pooled log risk ratio | -0.540793 |
| alternate: standard error | 0.281602 |
| alternate: tau^2 | 0.132577 |
| random: number of trials | 7 |
| random: pooled log risk ratio | -0.970964 |
| random: standard error | 0.275956 |
| random: tau^2 | 0.392527 |
| systematic: number of trials | 4 |
| systematic: pooled log risk ratio | -0.424207 |
| systematic: standard error | 0.359745 |
| systematic: tau^2 | 0.400346 |
| QM, test of subgroup differences (2 df) | 1.76751 |
| p value of QM | 0.413228 |

## 8. Compare two nested models

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

A likelihood ratio test of fixed effects needs both models fitted by maximum likelihood (`method = "ML"`), because REML likelihoods of models with different moderators are not comparable. Adding latitude improves the fit clearly (statistic 9.96, p = 0.0016).

```python
# 8. Compare two nested models with a likelihood ratio test (both fitted by maximum likelihood)
full = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML")
reduced = mf.rma(dat["yi"], dat["vi"], method="ML")
lrt = mf.anova(full, reduced)
print(lrt)
```

| Recipe 8: likelihood ratio test | Python |
|---|---|
| Likelihood ratio statistic (1 df) | 9.95882 |
| p value | 0.0016008 |

## 9. Leave one study out at a time

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

The model is refitted 13 times, each time without one trial. If one row stands apart, the result depends on a single study. Here the pooled log risk ratio stays between -0.79 and -0.63, so no single trial drives the conclusion.

```python
# 9. Leave one study out at a time, collected in a DataFrame
l1o = mf.leave1out(res)
l1o_tab = pd.DataFrame({"estimate": l1o.estimate, "se": l1o.se, "tau2": l1o.tau2, "I2": l1o.I2}, index=dat["label"])
print(l1o_tab.round(4))
```

| Recipe 9: leave one out | Python |
|---|---|
| Pooled log risk ratio without Aronson 1948 | -0.707084 |
| Pooled log risk ratio without Ferguson & Simes 1949 | -0.654031 |
| Pooled log risk ratio without Rosenthal et al 1960 | -0.685554 |
| Pooled log risk ratio without Hart & Sutherland 1977 | -0.628409 |
| Pooled log risk ratio without Frimodt-Moller et al 1973 | -0.76417 |
| Pooled log risk ratio without Stein & Aronson 1953 | -0.710877 |
| Pooled log risk ratio without Vandiviere et al 1973 | -0.655248 |
| Pooled log risk ratio without TPT Madras 1980 | -0.794768 |
| Pooled log risk ratio without Coetzee & Berjak 1968 | -0.741197 |
| Pooled log risk ratio without Rosenthal et al 1961 | -0.653033 |
| Pooled log risk ratio without Comstock et al 1974 | -0.757859 |
| Pooled log risk ratio without Comstock & Webster 1969 | -0.759812 |
| Pooled log risk ratio without Comstock et al 1976 | -0.777536 |
| Smallest tau^2 over the 13 fits | 0.262758 |
| Largest tau^2 over the 13 fits | 0.359554 |

## 10. Show the weight of each study

*Uses the data frame `dat` built in recipe 1: run recipe 1 first.*

In a random-effects model the weights are `1 / (vi + tau^2)`, scaled to sum to 100. With large heterogeneity they are far more equal than the trial sizes suggest: the largest weight here is 10.2% and the smallest 3.8%.

```python
# 10. Weight of each study in percent, as a labelled Series
w = pd.Series(mf.weights(res), index=dat["label"])
print(w.round(1))
```

| Recipe 10: weights (%) | Python |
|---|---|
| Aronson 1948 | 5.05948 |
| Ferguson & Simes 1949 | 6.36468 |
| Rosenthal et al 1960 | 4.43603 |
| Hart & Sutherland 1977 | 9.69875 |
| Frimodt-Moller et al 1973 | 8.86846 |
| Stein & Aronson 1953 | 10.0957 |
| Vandiviere et al 1973 | 6.02718 |
| TPT Madras 1980 | 10.1894 |
| Coetzee & Berjak 1968 | 8.74313 |
| Rosenthal et al 1961 | 8.36761 |
| Comstock et al 1974 | 9.92503 |
| Comstock & Webster 1969 | 3.82163 |
| Comstock et al 1976 | 8.40285 |

## 11. Compute standardized mean differences

For two-group studies that report means, standard deviations and sample sizes. `"SMD"` is the bias-corrected standardized mean difference (Hedges' g); `"MD"` gives the raw mean difference and `"ROM"` the log ratio of means. Both languages warn that some values are larger than 2 in absolute size, which is a prompt to check that standard deviations and not standard errors were entered. In this dataset the large values are real.

```python
# 11. Standardized mean differences from means, standard deviations and group sizes
normand = mf.load_dataset("dat.normand1999")
dat_n = mf.escalc(measure="SMD", m1i="m1i", sd1i="sd1i", n1i="n1i", m2i="m2i", sd2i="sd2i", n2i="n2i",
                  data=normand).to_pandas()
res_n = mf.rma(dat_n["yi"], dat_n["vi"])
```

| Recipe 11: standardized mean differences | Python |
|---|---|
| yi, first study | -0.35517 |
| yi, ninth study | 0.289556 |
| Pooled standardized mean difference | -0.537108 |
| Standard error | 0.308661 |
| tau^2 (REML) | 0.790843 |

## 12. Combine several effect sizes from the same study

When a study contributes several effect sizes from the same participants, a simple and transparent option is to combine them into one value per study, assuming a correlation among them (0.6 here; try other values as a sensitivity analysis). The alternative that keeps all rows is a multilevel model (`rma.mv` / `rma_mv`). `aggregate` works on an effect size object, so in Python the data frame is first passed through `escalc` with `measure` `"GEN"` to mark the `yi` and `vi` columns.

```python
# 12. Several effect sizes per study: combine them into one per study (assumed correlation 0.6)
assink = mf.load_dataset("dat.assink2016")
es = mf.escalc(measure="GEN", yi="yi", vi="vi", data=assink)    # mark yi and vi as effect sizes and variances
agg = mf.aggregate(es, cluster=assink["study"], rho=0.6).to_pandas()
res_agg = mf.rma(agg["yi"], agg["vi"])
print(len(assink), len(agg))
```

| Recipe 12: aggregated effect sizes | Python |
|---|---|
| Rows before | 100 |
| Rows after (studies) | 17 |
| Aggregated yi, study 1 | 0.162877 |
| Aggregated vi, study 1 | 0.0196967 |
| Sum of the 17 aggregated yi | 5.92595 |
| Sum of the 17 aggregated vi | 0.591151 |
| Pooled estimate from the aggregated data | 0.284472 |
| Standard error | 0.0801323 |
| tau^2 (REML) | 0.0838899 |

## 13. Reshape between one row per study and one row per group

Arm-based models and network meta-analyses want one row per group; contrast-based analyses want one row per study. `to.long` (`to_long`) and `to.wide` (`to_wide`) move between the two layouts. In Python the result is a small R-style frame, turned into a pandas DataFrame in one line.

```python
# 13. Reshape: one row per study to one row per group, and back
long = mf.to_long(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
print(pd.DataFrame(long.to_dict()).head(4))
wide = pd.DataFrame(mf.to_wide(long, study="study", grp="group", grpvars=["out1", "out2"]).to_dict())
print(wide.head(2))
```

| Recipe 13: reshaped tables | Python |
|---|---|
| Long table: rows | 26 |
| Long table: columns | 13 |
| Long table: sum of out1 (all tuberculosis cases) | 2575 |
| Wide table: rows | 13 |
| Wide table: columns | 19 |
| Wide table: sum of out1.2 (cases in the control groups) | 1510 |

## 14. Export a table of results

Collect what you want to report in a data frame and write it with the usual tool of the language: `write.csv` or `DataFrame.to_csv`. The file can then go into a manuscript table or a supplementary file.

```python
# 14. Export a table of results to a CSV file
tab = pd.DataFrame({"term": ["intercept", "ablat", "year"], "estimate": mr.beta, "se": mr.se, "zval": mr.zval,
                    "pval": mr.pval, "ci_lb": mr.ci_lb, "ci_ub": mr.ci_ub})
tab.to_csv("results_table_Python.csv", index=False)
```

| Recipe 14: numbers read back from the CSV file | Python |
|---|---|
| estimate, intercept | -3.54551 |
| standard error, intercept | 29.0959 |
| p value, intercept | 0.903013 |
| estimate, ablat | -0.0280113 |
| standard error, ablat | 0.010234 |
| p value, ablat | 0.00619893 |
| estimate, year | 0.00190756 |
| standard error, year | 0.0146838 |
| p value, year | 0.896639 |

## 15. Draw a forest plot with subgroup rows, and a funnel plot

`addpoly` adds a summary polygon for any fitted model in a row of your choice, so the subgroup estimates from recipe 7 can sit under the overall estimate. `ylim` leaves room for the extra rows. The funnel plot puts the effect size against its standard error; with 13 heterogeneous trials it should be read with care.

```python
# 15. Forest plot with one extra row per subgroup, and a funnel plot
r = mf.forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-8, 6), ylim=(-4.5, 16),
              header=["Trial", "Risk ratio [95% CI]"], mlab="All trials (random effects)",
              xlab="Risk ratio (log scale)", cex=0.85, draw=False)
mf.addpoly(by_alloc["random"], row=-2.5, mlab="Random allocation", cex=0.85)
mf.addpoly(by_alloc["alternate"], row=-3.5, mlab="Alternate allocation", cex=0.85)
fig, ax = render(r["trace"], figsize=(9, 6.5))
fig.savefig("forest_Python.png", dpi=150)
plt.close(fig)
f = mf.funnel(res, xlab="Log risk ratio", draw=False)
fig, ax = render(f["trace"], figsize=(7, 6))
fig.savefig("funnel_Python.png", dpi=150)
plt.close(fig)
```

![Forest plot of the BCG trials with two subgroup rows, drawn in Python](recipes_files/forest_Python.png)

![Funnel plot of the BCG trials, drawn in Python](recipes_files/funnel_Python.png)

## Output

What the code above prints:

```text
   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4894 0.3441 0.6962 0.1546 1.5490 

[0.15463429] [1.54902802]
       estimate      ci_lb      ci_ub
tau2   0.313243   0.119695   1.111486
tau    0.559681   0.345970   1.054270
I2    92.221386  81.917723  97.678090
H2    12.855761   5.530277  43.067984

   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4746 0.3296 0.6835 0.1435 1.5696 


Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022


    pred  ci.lb  ci.ub  pi.lb  pi.ub 
1 0.7062 0.5149 0.9686 0.3421 1.4579 
2 0.4033 0.2956 0.5502 0.1958 0.8306 

          alternate    random  systematic
k          2.000000  7.000000    4.000000
estimate  -0.540793 -0.970964   -0.424207
se         0.281602  0.275956    0.359745
tau2       0.132577  0.392527    0.400346
1.767513041772993 0.41322769394331027

        df     AIC     BIC    AICc   logLik    LRT   pval       QE  tau^2 
Full     3 21.3713 23.0662 24.0380  -7.6857                30.7331 0.0344 
Reduced  2 29.3302 30.4601 30.5302 -12.6651 9.9588 0.0016 152.2330 0.2800 
             R^2 
Full             
Reduced 87.7302% 

                           estimate      se    tau2       I2
label                                                       
Aronson 1948                -0.7071  0.1900  0.3362  93.2259
Ferguson & Simes 1949       -0.6540  0.1807  0.2926  92.2540
Rosenthal et al 1960        -0.6856  0.1857  0.3207  92.9354
Hart & Sutherland 1977      -0.6284  0.1766  0.2628  90.4125
Frimodt-Moller et al 1973   -0.7642  0.1918  0.3278  92.7634
Stein & Aronson 1953        -0.7109  0.2003  0.3596  90.9118
Vandiviere et al 1973       -0.6552  0.1805  0.2930  92.2777
TPT Madras 1980             -0.7948  0.1799  0.2732  87.0314
Coetzee & Berjak 1968       -0.7412  0.1967  0.3495  93.2133
Rosenthal et al 1961        -0.6530  0.1843  0.2987  92.2322
Comstock et al 1974         -0.7579  0.1958  0.3405  91.8110
Comstock & Webster 1969     -0.7598  0.1821  0.3082  92.6782
Comstock et al 1976         -0.7775  0.1855  0.3037  92.3444
label
Aronson 1948                  5.1
Ferguson & Simes 1949         6.4
Rosenthal et al 1960          4.4
Hart & Sutherland 1977        9.7
Frimodt-Moller et al 1973     8.9
Stein & Aronson 1953         10.1
Vandiviere et al 1973         6.0
TPT Madras 1980              10.2
Coetzee & Berjak 1968         8.7
Rosenthal et al 1961          8.4
Comstock et al 1974           9.9
Comstock & Webster 1969       3.8
Comstock et al 1976           8.4
dtype: float64
100 17
   trial            author  ...  out1   out2
0      1           Aronson  ...   4.0  119.0
1      1           Aronson  ...  11.0  128.0
2      2  Ferguson & Simes  ...   6.0  300.0
3      2  Ferguson & Simes  ...  29.0  274.0

[4 rows x 13 columns]
   trial            author  year  tpos  ...  out2.2  id comp design
0      1           Aronson  1948     4  ...   128.0   1  1-2    1-2
1      2  Ferguson & Simes  1949     6  ...   274.0   2  1-2    1-2

[2 rows x 19 columns]
```

## How to read this

Each recipe is a short piece of code that you can copy, with what it prints under Output. Recipe 1 creates the data that recipes 2 to 10 use, so run them in order. Most recipes use the BCG vaccine trials, where the effect size is a log risk ratio unless the recipe says otherwise. Read each printed table as the result of the call just above it.


## Notes

- Things to watch in Python:
  - Python: `aggregate` needs an effect size object, as in R (where the method belongs to the `escalc` class). A plain pandas DataFrame is rejected with an error.
  - Python: pass the frame that `to_long` returned straight to `to_wide` and convert to pandas afterwards. A pandas DataFrame built from the `to_dict()` output of `to_long` was rejected by `to_wide` in our test, because its factor columns are not plain values.

## Source of the idea

Inspired by the tips and FAQ pages of the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/tips and [https://www.metafor-project.org/doku.php/faq](https://www.metafor-project.org/doku.php/faq)); see the original for the R version. The selection of recipes, the text, the code and the figures here are our own.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
