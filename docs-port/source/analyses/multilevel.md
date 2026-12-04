# Multilevel model: schools nested in districts

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Multilevel model: schools nested in districts</p>
```

R write-up on the same data: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011).

Checked against R <code>metafor</code> 5.3-4: 41 values, largest difference 2.0e-09. [Details](../r-check/analyses/multilevel.md)

## Description

Effect sizes often come in clusters. In this classic data set, 56 studies of the effect of modified school calendars on
student achievement come from 11 school districts. Studies in the same district resemble each other more than studies in
different districts, so treating all 56 as independent understates the uncertainty. A three-level model separates three
sources of variation: sampling error within each study (known, supplied through the sampling variances), differences
between studies within a district, and differences between districts.

In `rma.mv` / `rma_mv` this is written `random = ~ 1 | district/school`, which adds a random intercept for each district and a
random intercept for each school (study) nested in it. Data set: `dat.konstantopoulos2011`.

## Code

1. Fit the ordinary random-effects model with `rma` as a baseline, ignoring the districts.
2. Fit the three-level model by restricted maximum likelihood (REML), the default.
3. Refit by maximum likelihood (ML), which is needed when models with different fixed effects are compared by likelihood ratio.
4. Add the study year (centred at 1976) as a moderator.

```python
# Three-level model: schools nested in districts (56 studies, 11 districts)
import metafor as mf

dat = mf.load_dataset("dat.konstantopoulos2011")
dat["yearc"] = dat["year"] - 1976   # study year, centred at 1976
yi, vi = dat["yi"], dat["vi"]

# Baseline: ordinary random-effects model that ignores the districts
uni_reml = mf.rma_uni(yi, vi, data=dat)

# Three-level model: random intercepts for districts and for schools within districts
mv_reml = mf.rma_mv(yi, vi, random="~ 1 | district/school", data=dat)
mv_ml = mf.rma_mv(yi, vi, random="~ 1 | district/school", data=dat, method="ML")

# Add the study year as a moderator
mv_reml_year = mf.rma_mv(yi, vi, mods="~ yearc", random="~ 1 | district/school", data=dat)

print(mv_reml.beta, mv_reml.se)
print(mv_reml.sigma2)   # variance between districts, then between schools within districts
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
[0.18471316] [0.08455592]
[0.06506194 0.03273652]
```

## Results

For the model with study year, the intercept is the average effect in 1976.

### Two-level random-effects model (REML)

| Two-level random-effects model (REML) | Python |
|---|---|
| Intercept | 0.127932 |
| Standard error of intercept | 0.0438703 |
| CI lower (intercept) | 0.0419479 |
| CI upper (intercept) | 0.213916 |
| Variance between studies (tau^2) | 0.0884385 |
| Q statistic | 578.864 |
| Log-likelihood | -16.8455 |
| AIC | 37.691 |
| BIC | 41.7057 |

### Three-level model, REML

| Three-level model, REML | Python |
|---|---|
| Intercept | 0.184713 |
| Standard error of intercept | 0.0845559 |
| CI lower (intercept) | 0.0189866 |
| CI upper (intercept) | 0.35044 |
| Variance between districts | 0.0650619 |
| Variance between schools within districts | 0.0327365 |
| Q statistic | 578.864 |
| Log-likelihood | -7.95872 |
| AIC | 21.9174 |
| BIC | 27.9394 |

### Three-level model, ML

| Three-level model, ML | Python |
|---|---|
| Intercept | 0.184455 |
| Standard error of intercept | 0.0804817 |
| CI lower (intercept) | 0.0267142 |
| CI upper (intercept) | 0.342197 |
| Variance between districts | 0.0577384 |
| Variance between schools within districts | 0.0328648 |
| Q statistic | 578.864 |
| Log-likelihood | -8.39494 |
| AIC | 22.7899 |
| BIC | 28.8659 |

### Three-level model, REML, with study year

| Three-level model, REML, with study year | Python |
|---|---|
| Intercept | 0.106353 |
| Slope of study year (per year) | 0.00531182 |
| Standard error of intercept | 0.165138 |
| Standard error of year slope | 0.00943579 |
| CI lower (intercept) | -0.217312 |
| CI upper (intercept) | 0.430018 |
| Variance between districts | 0.0722656 |
| Variance between schools within districts | 0.0326502 |
| Q statistic | 550.26 |
| Log-likelihood | -7.24047 |
| AIC | 22.4809 |
| BIC | 30.4369 |

## How to read this

The two-level model gives an average effect of 0.128 with standard error 0.044. Once districts are modelled, the average is 0.185 with standard error 0.085, about twice as large. Fifty-six studies from eleven districts carry less independent information than fifty-six unrelated studies, and the wider standard error says so. The variance between districts is 0.065 and the variance between schools within a district is 0.033. About 67 percent of the unexplained variance is between districts, so which district a study comes from matters more than which study within the district. The ML fit gives a smaller district variance (0.058 against 0.065).

Wolfgang Viechtbauer's write-up on the same data: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:konstantopoulos2011).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
