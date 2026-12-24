# Letting tau^2 differ across subgroups

## Description

A random-effects meta-regression with a categorical moderator assumes that the between-study variance (tau^2) is the same in every subgroup. When
that is doubtful, the model can give each subgroup its own tau^2. This page does that for the grade level in the `dat.bangertdrowns2004` data (48
studies of writing-to-learn interventions in four school levels) in four equivalent ways: separate random-effects models per grade, one `rma.mv()` model
with a diagonal random-effects structure (`struct = "DIAG"`), a location-scale model that puts the grade on the log of tau^2, and its permutation test. It
then tests whether the heterogeneity differs across grades with a likelihood ratio test and a permutation test, which are better behaved than a Wald test on
variance estimates (variance components have skewed sampling distributions). The same steps are run in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the meta-regression with one common tau^2.
2. Fit a random-effects model separately in each grade.
3. Fit one `rma.mv()` model with a diagonal structure over the grades, and predict the four subgroup means.
4. Test one tau^2 against four by a likelihood ratio test.
5. Fit location-scale models with the grade on the scale part (log link) and test the scale coefficients by the Wald test and by permutation.
6. Compare the numbers across languages.

### R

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

### Python

```python
# Letting tau^2 differ across subgroups (dat.bangertdrowns2004, grade level as the subgroup, 48 studies)
import numpy as np
import metadat
import metafor as mf

d = dict(metadat.load("dat.bangertdrowns2004"))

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

### Julia

```julia
# Letting tau^2 differ across subgroups (dat.bangertdrowns2004, grade level as the subgroup, 48 studies)
using Metafor, Metadat, LinearAlgebra

d = dat_bangertdrowns2004()
dat = (yi = d.yi, vi = d.vi, id = d.id, grade = d.grade)

# One tau^2 for all grades: meta-regression with grade as a factor
fit_common = rma(dat.yi, dat.vi; mods = "~ factor(grade)", data = dat, method = "REML")

# A separate random-effects model in each grade gives a separate tau^2 per grade
fit_sub = [rma(dat.yi, dat.vi; data = dat, subset = (dat.grade .== g), method = "REML") for g in 1:4]

# The same thing in one model: a diagonal random-effects structure, one variance per grade
fit_diag = rma_mv(dat.yi, dat.vi; mods = "~ 0 + factor(grade)", random = ["~ grade | id"], struct_ = "DIAG", data = dat, method = "REML")
pred = predict(fit_diag; newmods = Matrix{Float64}(I, 4, 4))     # subgroup means

# Likelihood ratio test of "one tau^2" against "a tau^2 per grade"
fit_one = rma_mv(dat.yi, dat.vi; mods = "~ 0 + factor(grade)", random = ["~ 1 | id"], data = dat, method = "REML")
lrt = anova(fit_one, fit_diag)

# Location-scale model: tau^2 modelled by grade (log link), once without and once with an intercept
fit_ls = rma(dat.yi, dat.vi; mods = "~ 0 + factor(grade)", scale = "~ 0 + factor(grade)", data = dat, method = "REML")
fit_lsd = rma(dat.yi, dat.vi; mods = "~ factor(grade)", scale = "~ factor(grade)", data = dat, method = "REML")
tau2_by_grade = exp.(fit_ls.alpha)                 # tau^2 in each grade

# Permutation test (200 permutations, fixed seed) for the scale coefficients
fit_perm = permutest(fit_lsd; iter = 200, seed = 1)
```

The data come from the metadat packages; no rows are shown here. These snippets run on their own once the package and the data package are installed. The scripts
that produced the saved results (`tips-different-tau2-across-subgroups.R`, `tips-different-tau2-across-subgroups.py`, `tips-different-tau2-across-subgroups.jl`) run these snippets and additionally write the numbers to a results file; `fig_tips-different-tau2-across-subgroups.R`, `.py` and `.jl` draw the figure.

## Results

The estimated tau^2 is 0.0412 (grade 1), 0.0421 (grade 2), 0.1150 (grade 3) and 0.0434 (grade 4), against 0.0539 when one value is
shared (R metafor 5.3-4 values). Grade 3 is about 2.8 times the smallest, but it rests on 10 studies and has a large standard error (0.079).
The likelihood ratio test of one tau^2 against four gives 1.116 on 3 df, p = 0.7733: no evidence that the heterogeneity differs by grade.

### One tau^2 for all grades (meta-regression)

| One tau^2 for all grades (meta-regression) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2 (common) | 0.0539392 | 0.0539392 | 0.0539392 | 1.4e-17 | ok |
| QE (44 df) | 102.004 | 102.004 | 102.004 | 3.6e-13 | ok |
| QM (3 df) | 5.97478 | 5.97478 | 5.97478 | 1.4e-14 | ok |
| p value of QM | 0.112844 | 0.112844 | 0.112844 | 6.9e-16 | ok |
| Coefficient 1 | 0.263905 | 0.263905 | 0.263905 | 7.2e-16 | ok |
| Coefficient 2 | -0.372693 | -0.372693 | -0.372693 | 5.6e-16 | ok |
| Coefficient 3 | 0.0248467 | 0.0248467 | 0.0248467 | 6.1e-16 | ok |
| Coefficient 4 | -0.0155272 | -0.0155272 | -0.0155272 | 5.5e-16 | ok |

### A separate random-effects model in each grade

| A separate random-effects model in each grade | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of studies, grade 1 | 11 | 11 | 11 | 0 | ok |
| Number of studies, grade 2 | 6 | 6 | 6 | 0 | ok |
| Number of studies, grade 3 | 10 | 10 | 10 | 0 | ok |
| Number of studies, grade 4 | 21 | 21 | 21 | 0 | ok |
| Mean effect, grade 1 | 0.257086 | 0.257086 | 0.257086 | 1.1e-16 | ok |
| Mean effect, grade 2 | -0.0998463 | -0.0998463 | -0.0998463 | 2.8e-17 | ok |
| Mean effect, grade 3 | 0.31115 | 0.31115 | 0.31115 | 3.9e-16 | ok |
| Mean effect, grade 4 | 0.240949 | 0.240949 | 0.240949 | 1.9e-16 | ok |
| tau^2, grade 1 | 0.0411751 | 0.0411751 | 0.0411751 | 4.9e-17 | ok |
| tau^2, grade 2 | 0.042085 | 0.042085 | 0.042085 | 1.4e-17 | ok |
| tau^2, grade 3 | 0.115011 | 0.115011 | 0.115011 | 6.9e-17 | ok |
| tau^2, grade 4 | 0.0433751 | 0.0433751 | 0.0433751 | 2.8e-17 | ok |
| Standard error of tau^2, grade 1 | 0.0318697 | 0.0318697 | 0.0318697 | 2.8e-17 | ok |
| Standard error of tau^2, grade 2 | 0.0687884 | 0.0687884 | 0.0687884 | 1.4e-17 | ok |
| Standard error of tau^2, grade 3 | 0.0790314 | 0.0790314 | 0.0790314 | 4.2e-17 | ok |
| Standard error of tau^2, grade 4 | 0.0297391 | 0.0297391 | 0.0297391 | 1.7e-17 | ok |

### One model with a diagonal structure (rma.mv, struct DIAG)

| One model with a diagonal structure (rma.mv, struct DIAG) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, grade 1 | 0.0411755 | 0.0411755 | 0.0411755 | 3.4e-12 | ok |
| tau^2, grade 2 | 0.0420843 | 0.0420843 | 0.0420843 | 3.8e-12 | ok |
| tau^2, grade 3 | 0.115011 | 0.115011 | 0.115011 | 1.3e-11 | ok |
| tau^2, grade 4 | 0.0433744 | 0.0433744 | 0.0433744 | 6.6e-12 | ok |
| Mean effect, grade 1 | 0.257086 | 0.257086 | 0.257086 | 2.1e-12 | ok |
| Mean effect, grade 2 | -0.0998457 | -0.0998457 | -0.0998457 | 3.2e-12 | ok |
| Mean effect, grade 3 | 0.31115 | 0.31115 | 0.31115 | 3.0e-12 | ok |
| Mean effect, grade 4 | 0.240949 | 0.240949 | 0.240949 | 5.2e-12 | ok |
| Log-likelihood (REML) | -15.5456 | -15.5456 | -15.5456 | 2.8e-14 | ok |
| Standard error of the mean, grade 1 (predict) | 0.0822805 | 0.0822805 | 0.0822805 | 2.1e-12 | ok |
| Standard error of the mean, grade 2 (predict) | 0.136739 | 0.136739 | 0.136739 | 2.8e-12 | ok |
| Standard error of the mean, grade 3 (predict) | 0.130021 | 0.130021 | 0.130021 | 5.0e-12 | ok |
| Standard error of the mean, grade 4 (predict) | 0.0693551 | 0.0693551 | 0.0693551 | 2.7e-12 | ok |
| 95% CI lower bound, grade 1 (predict) | 0.095819 | 0.095819 | 0.095819 | 2.0e-12 | ok |
| 95% CI lower bound, grade 2 (predict) | -0.36785 | -0.36785 | -0.36785 | 8.7e-12 | ok |
| 95% CI lower bound, grade 3 (predict) | 0.0563138 | 0.0563138 | 0.0563138 | 6.9e-12 | ok |
| 95% CI lower bound, grade 4 (predict) | 0.105015 | 0.105015 | 0.105015 | 6.7e-14 | ok |

The four means and four variances equal those of the separate fits (the restricted likelihood of the joint model is the sum of the per-grade restricted likelihoods), apart from the
precision of the optimiser. The figure draws the four means with their intervals, each language with its own forest function.

| R | Python | Julia |
|---|---|---|
| ![Subgroup means by grade, R](fig-forest-R.png) | ![Subgroup means by grade, Python](fig-forest-Python.png) | ![Subgroup means by grade, Julia](fig-forest-Julia.png) |

### Likelihood ratio test: one tau^2 against one per grade

| Likelihood ratio test: one tau^2 against one per grade | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma2 in the one-variance model | 0.0539388 | 0.0539388 | 0.0539388 | 8.2e-12 | ok |
| Log-likelihood, one variance | -16.1034 | -16.1034 | -16.1034 | 2.1e-14 | ok |
| Log-likelihood, four variances | -15.5456 | -15.5456 | -15.5456 | 2.8e-14 | ok |
| LRT statistic (3 df) | 1.11565 | 1.11565 | 1.11565 | 3.8e-14 | ok |
| LRT p value | 0.773297 | 0.773297 | 0.773297 | 8.4e-15 | ok |

### Location-scale model (log link)

| Location-scale model (log link) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| alpha (log tau^2), grade 1 | -3.18991 | -3.18991 | -3.18991 | 2.4e-10 | ok |
| alpha (log tau^2), grade 2 | -3.16809 | -3.16809 | -3.16809 | 3.5e-10 | ok |
| alpha (log tau^2), grade 3 | -2.16273 | -2.16273 | -2.16273 | 1.3e-10 | ok |
| alpha (log tau^2), grade 4 | -3.13789 | -3.13789 | -3.13789 | 7.4e-10 | ok |
| tau^2 = exp(alpha), grade 1 | 0.0411755 | 0.0411755 | 0.0411755 | 9.9e-12 | ok |
| tau^2 = exp(alpha), grade 2 | 0.042084 | 0.042084 | 0.042084 | 1.5e-11 | ok |
| tau^2 = exp(alpha), grade 3 | 0.115011 | 0.115011 | 0.115011 | 1.5e-11 | ok |
| tau^2 = exp(alpha), grade 4 | 0.0433743 | 0.0433743 | 0.0433743 | 3.2e-11 | ok |
| Log-likelihood | -15.5456 | -15.5456 | -15.5456 | 1.1e-14 | ok |
| Scale coefficient 2 (log ratio of tau^2 to grade 1): estimate | 0.0218325 | 0.0218325 | 0.0218325 | 5.1e-10 | ok |
| Scale coefficient 3 (log ratio of tau^2 to grade 1): estimate | 1.02718 | 1.02718 | 1.02718 | 3.8e-10 | ok |
| Scale coefficient 4 (log ratio of tau^2 to grade 1): estimate | 0.0520254 | 0.0520254 | 0.0520254 | 3.8e-10 | ok |
| Scale coefficient 2: standard error | 1.70646 | 1.70653 | 1.70659 | 1.3e-04 | DIFFERENCE over 1e-6 |
| Scale coefficient 3: standard error | 1.05727 | 1.05727 | 1.05727 | 3.3e-06 | DIFFERENCE over 1e-6 |
| Scale coefficient 4: standard error | 1.07034 | 1.07033 | 1.07033 | 1.2e-05 | DIFFERENCE over 1e-6 |
| Scale coefficient 2: Wald p value | 0.989792 | 0.989793 | 0.989793 | 7.7e-07 | ok |
| Scale coefficient 3: Wald p value | 0.331279 | 0.331278 | 0.33128 | 1.5e-06 | DIFFERENCE over 1e-6 |
| Scale coefficient 4: Wald p value | 0.961233 | 0.961233 | 0.961233 | 4.3e-07 | ok |
| Wald test of all scale differences, QS (3 df) | 1.21946 | 1.21946 | 1.21946 | 1.0e-07 | ok |
| p value of QS | 0.748341 | 0.748341 | 0.748341 | 2.5e-08 | ok |

With the intercept coding, the scale coefficients are log ratios of each grade's tau^2 to the tau^2 of grade 1, so the Wald p values test "same tau^2 as grade 1". The first scale coefficient (the intercept) is not a comparison and is not tabulated.

### Permutation test of the scale coefficients (200 permutations, seed 1)

| Permutation test of the scale coefficients (200 permutations, seed 1) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Permutation p value, scale coefficient 2 | 0.805 | 0.81 | 0.805 | 5.0e-03 | DIFFERENCE over 1e-6 |
| Permutation p value, scale coefficient 3 | 0.185 | 0.185 | 0.185 | 0 | ok |
| Permutation p value, scale coefficient 4 | 0.9 | 0.905 | 0.9 | 5.0e-03 | DIFFERENCE over 1e-6 |
| Permutation p value of QS | 0.58 | 0.58 | 0.58 | 0 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 70 quantities. The largest absolute difference from R in any of them is 5.0e-03; 6 quantities differ by more than 1e-6: Scale coefficient 2: standard error (1.3e-04); Scale coefficient 3: standard error (3.3e-06); Scale coefficient 4: standard error (1.2e-05); Scale coefficient 3: Wald p value (1.5e-06); Permutation p value, scale coefficient 2 (5.0e-03); Permutation p value, scale coefficient 4 (5.0e-03). The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

Where the models are fitted by an optimiser (`rma.mv()` and the location-scale model), the language implementations stop at slightly different points, so the variance estimates agree less tightly than
the closed-form quantities (the means of the separate fits, which use the same Fisher-scoring algorithm, agree to rounding error). The permutation p values are multiples of 1/200 and depend on the random permutations and on a refit for each; the permutation
test uses R's own random-number generator in Python and Julia (same seed), so any difference in a permutation p value comes from the refits, not from different permutations.

## How to read it

- **What the model assumes.** A common tau^2 says that studies in every grade vary around their grade mean by the same amount. Separate variances relax that, at the cost of estimating three more parameters from 6 to 21 studies per grade.
- **Four routes, one model.** Separate fits, the diagonal `rma.mv()` model, and the location-scale model with one scale coefficient per grade all describe the same likelihood: the means, the variances and the log-likelihood agree across them.
- **Testing heterogeneity differences.** Use the likelihood ratio test or the permutation test rather than a Wald test on the variance estimates; here none shows a difference (LRT p = 0.773, permutation p for the overall scale test 0.580).
- **Caution with small groups.** Grade 2 has 6 studies; its mean (-0.100) and variance rest on very little data, and the group means themselves differ only weakly (QM p = 0.113).

## Not yet available

- The location-scale model with an identity link (`link = "identity"`) was not available in Python or Julia when this page was written; it is available in both now (compared with R on fresh cases). Only the log link is used on this page. In R the identity link is a second parameterisation of the same variances.
- `factor()` inside the `random` formula of `rma_mv()` was not accepted by Julia when this page was written, so the grade is passed as a plain numeric column here. Both packages accept it now (a test with `~ 1 | factor(g)` and `~ factor(g) | st` ran in Python, and Julia has accepted it and sorted text levels as R does since its thirteenth fix round). This page keeps the numeric grade, so the order of the tau^2 vector is the same as in R either way.
- The `update()` shortcut for refitting a model is not used here; each model is refitted explicitly.

## Credit

Inspired by the page "Allowing tau2 to Differ Across Subgroups" on the metafor project site; see the original for the R version:
https://www.metafor-project.org/doku.php/tips:different_tau2_across_subgroups. The code and figures on this page were written for this project.
