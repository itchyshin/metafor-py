# Network meta-analysis from contrasts: glucose-lowering drugs

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Network meta-analysis from contrasts: glucose-lowering drugs</p>
```

R functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 86 values, largest difference 2.4e-09. [Details](../r-check/analyses/network-senn2013.md)

## Description

A network meta-analysis compares more than two treatments at once. Trials that compare A with B and trials that compare B with C together say something about A against C, even if no trial
compared them directly. The contrast-based form of the model needs three things: one row per comparison within a trial, a sampling covariance matrix that knows which rows share a trial arm,
and a design matrix with +1 and -1 marking the two treatments of each row (`contrmat`). The model is then an ordinary `rma.mv` meta-regression without an intercept, with one coefficient
per treatment against a common reference.

This page uses `dat.senn2013` from the metadat collection: 26 trials of 10 treatments (9 drugs and placebo) in people with type 2 diabetes, with the change in HbA1c (in percentage points; lower is better) as the outcome. One trial has three arms, so there are 27 contrasts and 15 different designs (sets of treatments compared within a trial). The page builds the contrasts from the arm-level means, fits the consistency model, derives all pairwise comparisons from it, and asks in two ways whether direct and indirect evidence agree.

## Code

1. Load the arm-level data (columns `study`, `treatment`, `mi`, `sdi`, `ni`).
2. Reshape to one row per contrast with `to.wide` (placebo as the reference arm where a trial has one) and compute mean differences with `escalc`.
3. Build the sampling covariance matrix `V` block by block with `bldiag`: within the three-arm trial the two contrasts share the reference arm, and their covariance is the squared SD of that arm divided by its sample size.
4. Add the contrast columns with `contrmat`, placebo last.
5. Fit the consistency model with `rma.mv`: no intercept, one coefficient per drug, a random effect for each contrast within a trial with correlation 1/2.
6. Get every pairwise comparison with `predict` and a matrix of differences between coefficients.
7. Check consistency: compare the consistency model with a design model that gives each design its own parameters, first without and then with heterogeneity (`anova`).
8. Draw the estimates against placebo with `forest`.

```python
# Network meta-analysis from contrasts: 10 glucose-lowering treatments, 26 trials, outcome HbA1c (percentage points)
from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

arms = mf.load_dataset("dat.senn2013")[["study", "treatment", "mi", "sdi", "ni"]]   # one row per trial arm: mean, SD, sample size

# One row per contrast: every arm of a trial against its reference arm (placebo when the trial has one)
wide = mf.to_wide(arms, study="study", grp="treatment", ref="placebo", grpvars=["mi", "sdi", "ni"])
dat = pd.DataFrame(wide.to_dict())
es = mf.escalc(measure="MD", m1i=dat["mi.1"], sd1i=dat["sdi.1"], n1i=dat["ni.1"], m2i=dat["mi.2"], sd2i=dat["sdi.2"], n2i=dat["ni.2"])
dat = dat.assign(yi=np.asarray(es["yi"]), vi=np.asarray(es["vi"]))

# Sampling covariance matrix: two contrasts of a multi-arm trial share the reference arm, so they covary by sd^2 / n of that arm
def block(s):
    b = np.full((len(s), len(s)), s["sdi.2"].iloc[0] ** 2 / s["ni.2"].iloc[0])
    np.fill_diagonal(b, s["vi"])
    return b

V = mf.bldiag(*[block(s) for _, s in dat.groupby("study", sort=False)])   # one block per trial, in row order
V_approx = mf.vcalc(dat["vi"], dat["study"], grp1=dat["treatment.1"], grp2=dat["treatment.2"],
                    w1=dat["ni.1"], w2=dat["ni.2"])                        # the shortcut, for comparison

# Contrast columns: +1 for the first treatment of a row, -1 for the second, placebo last (the reference of the network)
X = mf.contrmat(dat, grp1="treatment.1", grp2="treatment.2", last="placebo", append=False)
X = pd.DataFrame(np.asarray(X), columns=X.dimnames[1], index=dat.index)
dat = dat.join(X)
trts = [t for t in X.columns if t != "placebo"]
cons = "~ 0 + " + " + ".join(trts)                   # ~ 0 + acarbose + benfluorex + ...

# Consistency model with one heterogeneity variance (correlation 1/2 between contrasts of the same trial)
res = mf.rma_mv(dat["yi"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat)
print(res)

# League table: all 45 pairwise differences from the 9 basic parameters
pairs = list(combinations(trts + ["placebo"], 2))
L = np.array([[(t == a) - (t == b) for t in trts] for a, b in pairs], dtype=float)
league = mf.predict(res, newmods=L)
league_tab = pd.DataFrame(pairs, columns=["first", "second"]).assign(
    diff=np.ravel(league.pred), ci_lb=np.ravel(league.ci_lb), ci_ub=np.ravel(league.ci_ub))
print(league_tab.round(3).to_string())

# Inconsistency, common-effect version: split the total Q into heterogeneity within designs and inconsistency between designs
dat["dpar"] = dat["design"] + ":" + dat["comp"]      # one parameter per design and contrast
fe_cons = mf.rma_mv(dat["yi"], V, mods=cons, data=dat, method="ML")
fe_des = mf.rma_mv(dat["yi"], V, mods="~ 0 + dpar", data=dat, method="ML")
q_split = mf.anova(fe_des, fe_cons)                  # LRT equals Q(total) - Q(within designs)
print(q_split)

# Inconsistency, random-effects version: likelihood-ratio test of the design model against the consistency model
re_cons = mf.rma_mv(dat["yi"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat, method="ML")
re_des = mf.rma_mv(dat["yi"], V, mods="~ 0 + dpar", random="~ comp | study", rho=0.5, data=dat, method="ML")
lrt_inc = mf.anova(re_des, re_cons)
print(lrt_inc)

# Forest plot of every treatment against placebo, best (most negative) first
est = pd.DataFrame({"beta": np.ravel(res.beta), "se": np.ravel(res.se)}, index=trts).sort_values("beta")
fig = plt.figure(figsize=(8.5, 5.5))
mf.forest(est["beta"].to_numpy(), sei=est["se"].to_numpy(), slab=list(est.index),
          header=["Treatment", "Difference from placebo [95% CI]"], xlab="Mean difference in HbA1c (percentage points)")
plt.savefig("forest_Python.png", dpi=200, bbox_inches="tight")
plt.close("all")
```

In Python `to_wide` and `contrmat` return the package's own small table and matrix types; the snippet turns them into a pandas DataFrame straight away and carries on with the usual Python idioms.

## Output

What the code above prints:

```text
Multivariate Meta-Analysis Model (k = 27; method: REML)

Variance Components:

outer factor: study (nlvls = 26)
inner factor: comp  (nlvls = 14)

            estim    sqrt  fixed 
tau^2      0.0999  0.3161     no 
rho        0.5000            yes 

Test for Residual Heterogeneity:
QE(df = 18) = 96.9841, p-val < .0001

Test of Moderators (coefficients 1:9):
QM(df = 9) = 167.9616, p-val < .0001

Model Results:

               estimate      se     zval    pval    ci.lb    ci.ub      
acarbose        -0.8414  0.2384  -3.5288  0.0004  -1.3087  -0.3741  *** 
benfluorex      -0.7369  0.2776  -2.6545  0.0079  -1.2810  -0.1928   ** 
metformin       -1.1284  0.1494  -7.5528  <.0001  -1.4212  -0.8356  *** 
miglitol        -0.9499  0.2253  -4.2170  <.0001  -1.3914  -0.5084  *** 
pioglitazone    -1.1294  0.2119  -5.3295  <.0001  -1.5448  -0.7141  *** 
rosiglitazone   -1.2337  0.1235  -9.9933  <.0001  -1.4757  -0.9918  *** 
sitagliptin     -0.5700  0.3414  -1.6694  0.0950  -1.2392   0.0992    . 
sulfonylurea    -0.4175  0.2326  -1.7950  0.0727  -0.8734   0.0384    . 
vildagliptin    -0.7000  0.3408  -2.0543  0.0400  -1.3679  -0.0321    * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

            first         second   diff  ci_lb  ci_ub
0        acarbose     benfluorex -0.104 -0.822  0.613
1        acarbose      metformin  0.287 -0.204  0.778
2        acarbose       miglitol  0.109 -0.534  0.751
3        acarbose   pioglitazone  0.288 -0.311  0.887
4        acarbose  rosiglitazone  0.392 -0.103  0.887
5        acarbose    sitagliptin -0.271 -1.088  0.545
6        acarbose   sulfonylurea -0.424 -0.927  0.080
7        acarbose   vildagliptin -0.141 -0.956  0.674
8        acarbose        placebo -0.841 -1.309 -0.374
9      benfluorex      metformin  0.392 -0.226  1.009
10     benfluorex       miglitol  0.213 -0.488  0.914
11     benfluorex   pioglitazone  0.393 -0.292  1.077
12     benfluorex  rosiglitazone  0.497 -0.099  1.092
13     benfluorex    sitagliptin -0.167 -1.029  0.696
14     benfluorex   sulfonylurea -0.319 -1.029  0.390
15     benfluorex   vildagliptin -0.037 -0.898  0.825
16     benfluorex        placebo -0.737 -1.281 -0.193
17      metformin       miglitol -0.179 -0.708  0.351
18      metformin   pioglitazone  0.001 -0.425  0.427
19      metformin  rosiglitazone  0.105 -0.208  0.419
20      metformin    sitagliptin -0.558 -1.289  0.172
21      metformin   sulfonylurea -0.711 -1.156 -0.266
22      metformin   vildagliptin -0.428 -1.158  0.301
23      metformin        placebo -1.128 -1.421 -0.836
24       miglitol   pioglitazone  0.180 -0.427  0.786
25       miglitol  rosiglitazone  0.284 -0.220  0.787
26       miglitol    sitagliptin -0.380 -1.182  0.422
27       miglitol   sulfonylurea -0.532 -1.167  0.102
28       miglitol   vildagliptin -0.250 -1.050  0.551
29       miglitol        placebo -0.950 -1.391 -0.508
30   pioglitazone  rosiglitazone  0.104 -0.320  0.528
31   pioglitazone    sitagliptin -0.559 -1.347  0.228
32   pioglitazone   sulfonylurea -0.712 -1.283 -0.141
33   pioglitazone   vildagliptin -0.429 -1.216  0.357
34   pioglitazone        placebo -1.129 -1.545 -0.714
35  rosiglitazone    sitagliptin -0.664 -1.375  0.048
36  rosiglitazone   sulfonylurea -0.816 -1.265 -0.367
37  rosiglitazone   vildagliptin -0.534 -1.244  0.177
38  rosiglitazone        placebo -1.234 -1.476 -0.992
39    sitagliptin   sulfonylurea -0.152 -0.962  0.657
40    sitagliptin   vildagliptin  0.130 -0.815  1.075
41    sitagliptin        placebo -0.570 -1.239  0.099
42   sulfonylurea   vildagliptin  0.282 -0.526  1.091
43   sulfonylurea        placebo -0.418 -0.873  0.038
44   vildagliptin        placebo -0.700 -1.368 -0.032

        df     AIC     BIC     AICc   logLik     LRT   pval      QE 
Full    16 60.6124 81.3458 115.0124 -14.3062                74.4498 
Reduced  9 69.1466 80.8092  79.7349 -25.5733 22.5342 0.0021 96.9841 


        df     AIC     BIC     AICc  logLik    LRT   pval      QE 
Full    17 39.8277 61.8569 107.8277 -2.9138               74.4498 
Reduced 10 31.5546 44.5130  45.3046 -5.7773 5.7269 0.5720 96.9841 
```

## Results

Every drug lowers HbA1c compared with placebo. The largest average reduction is for rosiglitazone (-1.23 percentage points, 95% interval -1.48 to -0.99),
followed closely by pioglitazone (-1.13). The heterogeneity variance is 0.0999 (a standard deviation of 0.32 percentage points between trials of the same comparison).

### Data preparation

| Data preparation | Python |
|---|---|
| Number of contrasts | 27 |
| Number of trials | 26 |
| Mean differences and sampling variances, all rows | 54 values |
| Sum of the mean differences | -21.75 |
| Sum of the sampling variances | 1.28816 |
| Covariance of the two contrasts of the three-arm trial, exact | 0.115606 |
| Same covariance from the vcalc shortcut | 0.0891908 |
| Sum of all elements of V | 1.51937 |
| Column sums of the contrast matrix (10 treatments) | 10 values |

### Figure: Each treatment against placebo

![Each treatment against placebo, Python](network-senn2013_files/forest_Python.png)

The figure is drawn by the `forest` function from the nine coefficients and their standard errors, sorted from the largest to the smallest reduction.

### Inconsistency: common-effect split of Q

The design model has 16 parameters: one for each of the 14 two-arm designs and two for the three-arm design. The consistency model explains the same 27 contrasts with 9, so the comparison has 7 degrees of freedom.
With known sampling variances and no heterogeneity, the likelihood-ratio statistic that `anova` reports equals the difference between the two Q statistics (96.98 - 74.45 = 22.53).


## How to read this

With placebo as the reference, the difference between two drugs is the difference of their coefficients, and `predict` with a row of +1 and -1 gives its standard error from the full covariance matrix. Among the 45 comparisons, 10 have an interval that excludes zero, of which only 3 compare two active drugs. The intervals of the first few drugs overlap almost completely (rosiglitazone against pioglitazone: -0.10 (-0.53, 0.32)). Sitagliptin and vildagliptin each rest on one trial. Its two contrasts share the placebo arm, with covariance 0.1156. The `vcalc` shortcut with `grp1`, `grp2`, `w1` and `w2` gives 0.0892, because it works out the correlation of the two contrasts from the sample sizes alone; for mean differences with unequal SDs the exact value is easy to compute and is used here.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Not yet available

Treatment rankings such as P-scores or SUCRA are not part of <code>metafor</code> in R or in Python.

## Credit

Inspired by the worked analyses of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses) and the documentation of this data set (https://wviechtb.github.io/metadat/reference/dat.senn2013.html); see the original for the R version.
References: Senn, S., Gavini, F., Magrez, D., and Scheen, A. (2013). Issues in performing a network meta-analysis. Statistical Methods in Medical Research, 22, 169-189.
Higgins, J. P. T., Jackson, D., Barrett, J. K., Lu, G., Ades, A. E., and White, I. R. (2012). Consistency and inconsistency in network meta-analysis: Concepts and models for multi-arm studies. Research Synthesis Methods, 3, 98-110.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
