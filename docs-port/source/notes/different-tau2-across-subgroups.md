# Letting tau^2 differ across subgroups

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Letting tau^2 differ across subgroups</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:different_tau2_across_subgroups).

Checked against R <code>metafor</code> 5.3-4: 70 values, 4 of them above the tolerance of the check (largest difference 5.0e-03). The recorded reason is on the [details page](../r-check/notes/different-tau2-across-subgroups.md).

## Description

A random-effects meta-regression with a categorical moderator assumes that the between-study variance (tau^2) is the same in every subgroup. When that is doubtful, the model can give each subgroup its own tau^2. This page does that for the grade level in the `dat.bangertdrowns2004` data (48 studies of writing-to-learn interventions in four school levels) in four equivalent ways: separate random-effects models per grade, one `rma.mv()` model with a diagonal random-effects structure (`struct = "DIAG"`), a location-scale model that puts the grade on the log of tau^2, and its permutation test. It then tests whether the heterogeneity differs across grades with a likelihood ratio test and a permutation test, which are better behaved than a Wald test on variance estimates (variance components have skewed sampling distributions).

## Code

1. Fit the meta-regression with one common tau^2.
2. Fit a random-effects model separately in each grade.
3. Fit one `rma.mv()` model with a diagonal structure over the grades, and predict the four subgroup means.
4. Test one tau^2 against four by a likelihood ratio test.
5. Fit location-scale models with the grade on the scale part (log link) and test the scale coefficients by the Wald test and by permutation.

```python
# Letting tau^2 differ across subgroups (dat.bangertdrowns2004, grade level as the subgroup, 48 studies)
import numpy as np
import metafor as mf

d = dict(mf.load_dataset("dat.bangertdrowns2004"))

# One tau^2 for all grades: meta-regression with grade as a factor
fit_common = mf.rma("yi", "vi", mods="~ factor(grade)", data=d, method="REML")

# A separate random-effects model in each grade gives a separate tau^2 per grade
fit_sub = [mf.rma("yi", "vi", data=d, subset=(d["grade"] == g), method="REML") for g in (1, 2, 3, 4)]

# The same thing in one model: a diagonal random-effects structure, one variance per grade
fit_diag = mf.rma_mv("yi", "vi", mods="~ 0 + factor(grade)", random="~ grade | id", struct="DIAG", data=d, method="REML")
pred = mf.predict(fit_diag, newmods=np.eye(4))     # subgroup means

# Likelihood ratio test of "one tau^2" against "a tau^2 per grade"
fit_one = mf.rma_mv("yi", "vi", mods="~ 0 + factor(grade)", random="~ 1 | id", data=d, method="REML")
lrt = mf.anova(fit_one, fit_diag)

# Location-scale model: tau^2 modelled by grade (log link), once without and once with an intercept
fit_ls = mf.rma("yi", "vi", mods="~ 0 + factor(grade)", scale="~ 0 + factor(grade)", data=d, method="REML")
fit_lsd = mf.rma("yi", "vi", mods="~ factor(grade)", scale="~ factor(grade)", data=d, method="REML")
tau2_by_grade = np.exp(fit_ls.alpha)               # tau^2 in each grade

# Permutation test (200 permutations, fixed seed) for the scale coefficients
fit_perm = mf.permutest(fit_lsd, iter=200, seed=1)
```

The data come from the metadat collection; no rows are shown here. These snippets run on their own from a clone of the repository (see Getting started).

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(fit_common)
for g, f in zip((1, 2, 3, 4), fit_sub):
    print("grade", g, "k =", f.k, "tau2 =", f.tau2)
print(fit_diag)
print(pred)
print(lrt)
print("tau2 by grade (location-scale model):", tau2_by_grade)
print(fit_perm)
```

What the code prints with those lines added:

```text
Mixed-Effects Model (k = 48; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0539 (SE = 0.0216)
tau (square root of estimated tau^2 value):             0.2322
I^2 (residual heterogeneity / unaccounted variability): 59.15%
H^2 (unaccounted variability / sampling variability):   2.45
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 44) = 102.0036, p-val < .0001

Test of Moderators (coefficients 2:4):
QM(df = 3) = 5.9748, p-val = 0.1128

Model Results:

                estimate      se     zval    pval    ci.lb    ci.ub     
intrcpt           0.2639  0.0898   2.9393  0.0033   0.0879   0.4399  ** 
factor(grade)2   -0.3727  0.1705  -2.1856  0.0288  -0.7069  -0.0385   * 
factor(grade)3    0.0248  0.1364   0.1821  0.8555  -0.2425   0.2922     
factor(grade)4   -0.0155  0.1160  -0.1338  0.8935  -0.2429   0.2118     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

grade 1 k = 11 tau2 = 0.04117509064845165
grade 2 k = 6 tau2 = 0.04208495924289779
grade 3 k = 10 tau2 = 0.11501147203964793
grade 4 k = 21 tau2 = 0.043375074505311674

Multivariate Meta-Analysis Model (k = 48; method: REML)

Variance Components:

outer factor: id    (nlvls = 48)
inner factor: grade (nlvls = 4)

            estim    sqrt  k.lvl  fixed  level 
tau^2.1    0.0412  0.2029     11     no      1 
tau^2.2    0.0421  0.2051      6     no      2 
tau^2.3    0.1150  0.3391     10     no      3 
tau^2.4    0.0434  0.2083     21     no      4 

Test for Residual Heterogeneity:
QE(df = 44) = 102.0036, p-val < .0001

Test of Moderators (coefficients 1:4):
QM(df = 4) = 28.0921, p-val < .0001

Model Results:

                estimate      se     zval    pval    ci.lb   ci.ub      
factor(grade)1    0.2571  0.0823   3.1245  0.0018   0.0958  0.4184   ** 
factor(grade)2   -0.0998  0.1367  -0.7302  0.4653  -0.3678  0.1682      
factor(grade)3    0.3111  0.1300   2.3931  0.0167   0.0563  0.5660    * 
factor(grade)4    0.2409  0.0694   3.4741  0.0005   0.1050  0.3769  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

<ListRma pred, se, ci_lb, ci_ub, pi_lb, pi_ub, cr_lb, cr_ub, tau2_level, slab, digits, method, transf, pred_type, pi_dist, pi_se>

        df     AIC     BIC    AICc   logLik    LRT   pval       QE 
Full     8 47.0912 61.3647 51.2055 -15.5456               102.0036 
Reduced  5 42.2069 51.1278 43.7858 -16.1034 1.1157 0.7733 102.0036 

tau2 by grade (location-scale model): [0.04117552 0.04208403 0.11501077 0.04337434]
<permutest.rma.ls pval=[0.22  0.085 0.725 0.94 ] pval_alpha=[0.015 0.81  0.185 0.905]>
```

## Results

Grade 3 is about 2.8 times the smallest, but it rests on 10 studies and has a large standard error (0.079). The likelihood ratio test of one tau^2 against four gives 1.116 on 3 df, p = 0.7733: no evidence that the heterogeneity differs by grade.

### One model with a diagonal structure (rma.mv, struct DIAG)

The four means and four variances equal those of the separate fits (the restricted likelihood of the joint model is the sum of the per-grade restricted likelihoods), apart from the
precision of the optimiser. The figure draws the four means with their intervals, drawn with the forest function.

![Subgroup means by grade, Python](different-tau2-across-subgroups_files/fig-forest-Python.png)

The R version of this note, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/tips:different_tau2_across_subgroups).

### Location-scale model (log link)

| Location-scale model (log link) | Python |
|---|---|
| alpha (log tau^2), grade 1 | -3.18991 |
| alpha (log tau^2), grade 2 | -3.16809 |
| alpha (log tau^2), grade 3 | -2.16273 |
| alpha (log tau^2), grade 4 | -3.13789 |
| tau^2 = exp(alpha), grade 1 | 0.0411755 |
| tau^2 = exp(alpha), grade 2 | 0.042084 |
| tau^2 = exp(alpha), grade 3 | 0.115011 |
| tau^2 = exp(alpha), grade 4 | 0.0433743 |
| Log-likelihood | -15.5456 |
| Scale coefficient 2 (log ratio of tau^2 to grade 1): estimate | 0.0218325 |
| Scale coefficient 3 (log ratio of tau^2 to grade 1): estimate | 1.02718 |
| Scale coefficient 4 (log ratio of tau^2 to grade 1): estimate | 0.0520254 |
| Scale coefficient 2: standard error | 1.70653 |
| Scale coefficient 3: standard error | 1.05727 |
| Scale coefficient 4: standard error | 1.07033 |
| Scale coefficient 2: Wald p value | 0.989793 |
| Scale coefficient 3: Wald p value | 0.331278 |
| Scale coefficient 4: Wald p value | 0.961233 |
| Wald test of all scale differences, QS (3 df) | 1.21946 |
| p value of QS | 0.748341 |

With the intercept coding, the scale coefficients are log ratios of each grade's tau^2 to the tau^2 of grade 1, so the Wald p values test "same tau^2 as grade 1". The first scale coefficient (the intercept) is not a comparison and is not tabulated.


## How to read this

Fitted separately, grades 1 to 3 have tau squared of 0.0412, 0.0421 and 0.1150 (grade 2 has only 6 studies), while the common model gives 0.0539 for all 48 studies. The likelihood ratio test of one tau squared against four is 1.116 on 3 degrees of freedom (p = 0.773), and the permutation test gives p = 0.580. There is no evidence that the heterogeneity differs between grades. The group means also differ only weakly (QM p = 0.113).


## Not yet available

- The location-scale model with an identity link (`link = "identity"`) was not available in Python when this page was written; it is available now (compared with R on fresh cases). Only the log link is used on this page. In R the identity link is a second parameterisation of the same variances.
- On this page the grade is passed to the `random` formula of `rma_mv()` as a plain numeric column rather than with `factor()`, so the order of the tau^2 vector is the same as in R. `factor()` inside the formula is accepted (a test with `~ 1 | factor(g)` and `~ factor(g) | st` ran).
- The `update()` shortcut for refitting a model is not used here; each model is refitted explicitly.

## Credit

Inspired by the page "Allowing tau2 to Differ Across Subgroups" on the <code>metafor</code> project site; see the original for the R version:
[https://www.metafor-project.org/doku.php/tips:different_tau2_across_subgroups](https://www.metafor-project.org/doku.php/tips:different_tau2_across_subgroups). The code and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
