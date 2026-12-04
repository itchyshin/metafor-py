# Numbers checked against R: Letting tau^2 differ across subgroups

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Letting tau^2 differ across subgroups</p>
```

This page is for readers who want to see how closely the numbers of [Letting tau^2 differ across subgroups](../../notes/different-tau2-across-subgroups.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Letting tau^2 differ across subgroups](../../notes/different-tau2-across-subgroups.md)

```{raw} html
<p class="count-line" data-n="70" data-big="5.0e-03" data-bad="4"><strong>Values listed on this page: 70</strong> (Python beside R, in the tables below). Largest difference 5.0e-03; 4 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Letting tau^2 differ across subgroups (dat.bangertdrowns2004, grade level as the subgroup, 48 studies)
library(metafor)
dat <- dat.bangertdrowns2004

# One tau^2 for all grades: meta-regression with grade as a factor
fit_common <- rma(yi, vi, mods = ~ factor(grade), data = dat, method = "REML")

# A separate random-effects model in each grade gives a separate tau^2 per grade
fit_sub <- lapply(1:4, function(g) rma(yi, vi, data = dat, subset = grade == g, method = "REML"))

# The same thing in one model: a diagonal random-effects structure, one variance per grade
fit_diag <- rma.mv(yi, vi, mods = ~ 0 + factor(grade), random = ~ factor(grade) | id, struct = "DIAG", data = dat, method = "REML")
fit_diag
predict(fit_diag, newmods = diag(4))     # subgroup means

# Likelihood ratio test of "one tau^2" against "a tau^2 per grade"
fit_one <- rma.mv(yi, vi, mods = ~ 0 + factor(grade), random = ~ 1 | id, data = dat, method = "REML")
anova(fit_one, fit_diag)

# Location-scale model: tau^2 modelled by grade (log link), once without and once with an intercept
fit_ls <- rma(yi, vi, mods = ~ 0 + factor(grade), scale = ~ 0 + factor(grade), data = dat, method = "REML")
fit_lsd <- rma(yi, vi, mods = ~ factor(grade), scale = ~ factor(grade), data = dat, method = "REML")
exp(coef(fit_ls, type = "alpha"))        # tau^2 in each grade

# Permutation test (200 permutations, fixed seed) for the scale coefficients
fit_perm <- permutest(fit_lsd, iter = 200, seed = 1)
```

## Python beside R

### One tau^2 for all grades (meta-regression)

| One tau^2 for all grades (meta-regression) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2 (common) | 0.0539392 | 0.0539392 | 1.4e-17 | ok |
| QE (44 df) | 102.004 | 102.004 | 3.4e-13 | ok |
| QM (3 df) | 5.97478 | 5.97478 | 1.4e-14 | ok |
| p value of QM | 0.112844 | 0.112844 | 6.9e-16 | ok |
| Coefficient 1 | 0.263905 | 0.263905 | 7.2e-16 | ok |
| Coefficient 2 | -0.372693 | -0.372693 | 1.7e-16 | ok |
| Coefficient 3 | 0.0248467 | 0.0248467 | 3.0e-16 | ok |
| Coefficient 4 | -0.0155272 | -0.0155272 | 3.6e-16 | ok |

### A separate random-effects model in each grade

| A separate random-effects model in each grade | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of studies, grade 1 | 11 | 11 | 0 | ok |
| Number of studies, grade 2 | 6 | 6 | 0 | ok |
| Number of studies, grade 3 | 10 | 10 | 0 | ok |
| Number of studies, grade 4 | 21 | 21 | 0 | ok |
| Mean effect, grade 1 | 0.257086 | 0.257086 | 1.1e-16 | ok |
| Mean effect, grade 2 | -0.0998463 | -0.0998463 | 2.8e-17 | ok |
| Mean effect, grade 3 | 0.31115 | 0.31115 | 2.8e-16 | ok |
| Mean effect, grade 4 | 0.240949 | 0.240949 | 1.7e-16 | ok |
| tau^2, grade 1 | 0.0411751 | 0.0411751 | 4.9e-17 | ok |
| tau^2, grade 2 | 0.042085 | 0.042085 | 6.9e-18 | ok |
| tau^2, grade 3 | 0.115011 | 0.115011 | 6.9e-17 | ok |
| tau^2, grade 4 | 0.0433751 | 0.0433751 | 2.8e-17 | ok |
| Standard error of tau^2, grade 1 | 0.0318697 | 0.0318697 | 2.8e-17 | ok |
| Standard error of tau^2, grade 2 | 0.0687884 | 0.0687884 | 1.4e-17 | ok |
| Standard error of tau^2, grade 3 | 0.0790314 | 0.0790314 | 4.2e-17 | ok |
| Standard error of tau^2, grade 4 | 0.0297391 | 0.0297391 | 1.7e-17 | ok |

### One model with a diagonal structure (rma.mv, struct DIAG)

| One model with a diagonal structure (rma.mv, struct DIAG) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, grade 1 | 0.0411755 | 0.0411755 | 3.3e-13 | ok |
| tau^2, grade 2 | 0.0420843 | 0.0420843 | 2.5e-12 | ok |
| tau^2, grade 3 | 0.115011 | 0.115011 | 5.1e-12 | ok |
| tau^2, grade 4 | 0.0433744 | 0.0433744 | 5.6e-12 | ok |
| Mean effect, grade 1 | 0.257086 | 0.257086 | 2.0e-13 | ok |
| Mean effect, grade 2 | -0.0998457 | -0.0998457 | 2.1e-12 | ok |
| Mean effect, grade 3 | 0.31115 | 0.31115 | 1.2e-12 | ok |
| Mean effect, grade 4 | 0.240949 | 0.240949 | 4.4e-12 | ok |
| Log-likelihood (REML) | -15.5456 | -15.5456 | 2.7e-14 | ok |
| Standard error of the mean, grade 1 (predict) | 0.0822805 | 0.0822805 | 2.0e-13 | ok |
| Standard error of the mean, grade 2 (predict) | 0.136739 | 0.136739 | 1.8e-12 | ok |
| Standard error of the mean, grade 3 (predict) | 0.130021 | 0.130021 | 2.0e-12 | ok |
| Standard error of the mean, grade 4 (predict) | 0.0693551 | 0.0693551 | 2.3e-12 | ok |
| 95% CI lower bound, grade 1 (predict) | 0.095819 | 0.095819 | 1.9e-13 | ok |
| 95% CI lower bound, grade 2 (predict) | -0.36785 | -0.36785 | 5.6e-12 | ok |
| 95% CI lower bound, grade 3 (predict) | 0.0563138 | 0.0563138 | 2.7e-12 | ok |
| 95% CI lower bound, grade 4 (predict) | 0.105015 | 0.105015 | 5.6e-14 | ok |

### Likelihood ratio test: one tau^2 against one per grade

| Likelihood ratio test: one tau^2 against one per grade | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma2 in the one-variance model | 0.0539388 | 0.0539388 | 8.2e-12 | ok |
| Log-likelihood, one variance | -16.1034 | -16.1034 | 2.1e-14 | ok |
| Log-likelihood, four variances | -15.5456 | -15.5456 | 2.7e-14 | ok |
| LRT statistic (3 df) | 1.11565 | 1.11565 | 1.4e-14 | ok |
| LRT p value | 0.773297 | 0.773297 | 2.6e-15 | ok |

### Location-scale model (log link)

| Location-scale model (log link) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alpha (log tau^2), grade 1 | -3.18991 | -3.18991 | 2.4e-10 | ok |
| alpha (log tau^2), grade 2 | -3.16809 | -3.16809 | 3.5e-10 | ok |
| alpha (log tau^2), grade 3 | -2.16273 | -2.16273 | 4.1e-11 | ok |
| alpha (log tau^2), grade 4 | -3.13789 | -3.13789 | 7.4e-10 | ok |
| tau^2 = exp(alpha), grade 1 | 0.0411755 | 0.0411755 | 9.9e-12 | ok |
| tau^2 = exp(alpha), grade 2 | 0.042084 | 0.042084 | 1.5e-11 | ok |
| tau^2 = exp(alpha), grade 3 | 0.115011 | 0.115011 | 4.7e-12 | ok |
| tau^2 = exp(alpha), grade 4 | 0.0433743 | 0.0433743 | 3.2e-11 | ok |
| Log-likelihood | -15.5456 | -15.5456 | 0 | ok |
| Scale coefficient 2 (log ratio of tau^2 to grade 1): estimate | 0.0218325 | 0.0218325 | 1.2e-10 | ok |
| Scale coefficient 3 (log ratio of tau^2 to grade 1): estimate | 1.02718 | 1.02718 | 2.5e-10 | ok |
| Scale coefficient 4 (log ratio of tau^2 to grade 1): estimate | 0.0520254 | 0.0520254 | 1.5e-10 | ok |
| Scale coefficient 2: standard error | 1.70653 | 1.70646 | 6.5e-05 | DIFFERENCE over 1e-6 |
| Scale coefficient 3: standard error | 1.05727 | 1.05727 | 4.7e-07 | ok |
| Scale coefficient 4: standard error | 1.07033 | 1.07034 | 1.2e-05 | DIFFERENCE over 1e-6 |
| Scale coefficient 2: Wald p value | 0.989793 | 0.989792 | 3.9e-07 | ok |
| Scale coefficient 3: Wald p value | 0.331278 | 0.331279 | 2.2e-07 | ok |
| Scale coefficient 4: Wald p value | 0.961233 | 0.961233 | 4.3e-07 | ok |
| Wald test of all scale differences, QS (3 df) | 1.21946 | 1.21946 | 7.5e-08 | ok |
| p value of QS | 0.748341 | 0.748341 | 1.8e-08 | ok |

### Permutation test of the scale coefficients (200 permutations, seed 1)

| Permutation test of the scale coefficients (200 permutations, seed 1) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Permutation p value, scale coefficient 2 | 0.81 | 0.805 | 5.0e-03 | DIFFERENCE over 1e-6 |
| Permutation p value, scale coefficient 3 | 0.185 | 0.185 | 0 | ok |
| Permutation p value, scale coefficient 4 | 0.905 | 0.9 | 5.0e-03 | DIFFERENCE over 1e-6 |
| Permutation p value of QS | 0.58 | 0.58 | 0 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Subgroup means by grade, R](../../notes/different-tau2-across-subgroups_files/fig-forest-R.png)

## Summary of the check

*About the counts.* The tables on this page list 70 values. The text below may count saved quantities that are not all listed in a table (it names 6, 70), so its numbers can differ from the 70 listed here.

The tables above set the R 5.3-4 value beside the Python value for 70 quantities. The largest absolute difference from R in any of them is 5.0e-03; 6 quantities differ by more than 1e-6: Scale coefficient 2: standard error (1.3e-04); Scale coefficient 3: standard error (3.3e-06); Scale coefficient 4: standard error (1.2e-05); Scale coefficient 3: Wald p value (1.5e-06); Permutation p value, scale coefficient 2 (5.0e-03); Permutation p value, scale coefficient 4 (5.0e-03). The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

Where the models are fitted by an optimiser (`rma.mv()` and the location-scale model), Python and R stop at slightly different points, so the variance estimates agree less tightly than
the closed-form quantities (the means of the separate fits, which use the same Fisher-scoring algorithm, agree to rounding error). The permutation p values are multiples of 1/200 and depend on the random permutations and on a refit for each; the permutation
test uses R's own random-number generator in Python (same seed), so any difference in a permutation p value comes from the refits, not from different permutations.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
