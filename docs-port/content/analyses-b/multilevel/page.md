# Multilevel model: schools nested in districts

## Description

Effect sizes often come in clusters. In this classic data set, 56 studies of the effect of modified school calendars on
student achievement come from 11 school districts. Studies in the same district resemble each other more than studies in
different districts, so treating all 56 as independent understates the uncertainty. A three-level model separates three
sources of variation: sampling error within each study (known, supplied through the sampling variances), differences
between studies within a district, and differences between districts.

In `rma.mv` / `rma_mv` this is written `random = ~ 1 | district/school`, which adds a random intercept for each district and a
random intercept for each school (study) nested in it. Data set: `dat.konstantopoulos2011`.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the ordinary random-effects model with `rma` as a baseline, ignoring the districts.
2. Fit the three-level model by restricted maximum likelihood (REML), the default.
3. Refit by maximum likelihood (ML), which is needed when models with different fixed effects are compared by likelihood ratio.
4. Add the study year (centred at 1976) as a moderator.
5. Compare the intercepts, the two variance components, the log-likelihoods and the information criteria across languages.

### R

```r
# Three-level model: schools nested in districts (56 studies, 11 districts)
library(metafor)

dat <- dat.konstantopoulos2011
dat$yearc <- dat$year - 1976   # study year, centred at 1976

# Baseline: ordinary random-effects model that ignores the districts
uni_reml <- rma(yi, vi, data = dat)

# Three-level model: random intercepts for districts and for schools within districts
mv_reml <- rma.mv(yi, vi, random = ~ 1 | district/school, data = dat)
mv_ml   <- rma.mv(yi, vi, random = ~ 1 | district/school, data = dat, method = "ML")

# Add the study year as a moderator
mv_reml_year <- rma.mv(yi, vi, mods = ~ yearc, random = ~ 1 | district/school, data = dat)

mv_reml
mv_reml$sigma2   # variance between districts, then between schools within districts
```

### Python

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

### Julia

```julia
# Three-level model: schools nested in districts (56 studies, 11 districts)
using Metafor

dat = load_dataset("dat.konstantopoulos2011")
dat.yearc = dat.year .- 1976   # study year, centred at 1976
yi, vi = dat.yi, dat.vi

# Baseline: ordinary random-effects model that ignores the districts
uni_reml = rma_uni(yi, vi; data = dat)

# Three-level model: random intercepts for districts and for schools within districts
mv_reml = rma_mv(yi, vi; random = "~ 1 | district/school", data = dat)
mv_ml = rma_mv(yi, vi; random = "~ 1 | district/school", data = dat, method = "ML")

# Add the study year as a moderator
mv_reml_year = rma_mv(yi, vi; mods = "~ yearc", random = "~ 1 | district/school", data = dat)

println(mv_reml.beta, " ", mv_reml.se)
println(mv_reml.sigma2)   # variance between districts, then between schools within districts
```

These snippets run on their own once the package is installed (in Python and Julia, with the package on the path). The scripts that
produced the saved results (`multilevel.R`, `multilevel.py`, `multilevel.jl`) fit the same models and additionally write the numbers to a results file.

## Results

The summary table shows the R 5.3-4 values. For the model with study year, the intercept is the average effect in 1976.

| Model | Intercept (standard error) | Variance between districts | Variance between schools within districts | Log-likelihood | AIC |
|---|---|---|---|---|---|
| Two-level random-effects model (REML) | 0.1279 (0.0439) | not modelled | 0.0884 (single study-level variance) | -16.845 | 37.691 |
| Three-level model, REML | 0.1847 (0.0846) | 0.0651 | 0.0327 | -7.959 | 21.917 |
| Three-level model, ML | 0.1845 (0.0805) | 0.0577 | 0.0329 | -8.395 | 22.790 |
| Three-level model, REML, with study year | 0.1064 (0.1651) | 0.0723 | 0.0327 | -7.240 | 22.481 |

### Two-level random-effects model (REML)

| Two-level random-effects model (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.127932 | 0.127932 | 0.127932 | 3.3e-16 | ok |
| Standard error of intercept | 0.0438703 | 0.0438703 | 0.0438703 | 3.5e-17 | ok |
| CI lower (intercept) | 0.0419479 | 0.0419479 | 0.0419479 | 2.8e-16 | ok |
| CI upper (intercept) | 0.213916 | 0.213916 | 0.213916 | 3.9e-16 | ok |
| Variance between studies (tau^2) | 0.0884385 | 0.0884385 | 0.0884385 | 8.3e-17 | ok |
| Q statistic | 578.864 | 578.864 | 578.864 | 4.5e-13 | ok |
| Log-likelihood | -16.8455 | -16.8455 | -16.8455 | 2.8e-14 | ok |
| AIC | 37.691 | 37.691 | 37.691 | 5.7e-14 | ok |
| BIC | 41.7057 | 41.7057 | 41.7057 | 1.1e-13 | ok |

### Three-level model, REML

| Three-level model, REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.184713 | 0.184713 | 0.184713 | 1.8e-10 | ok |
| Standard error of intercept | 0.0845559 | 0.0845559 | 0.0845559 | 9.2e-10 | ok |
| CI lower (intercept) | 0.0189866 | 0.0189866 | 0.0189866 | 1.6e-09 | ok |
| CI upper (intercept) | 0.35044 | 0.35044 | 0.35044 | 2.0e-09 | ok |
| Variance between districts | 0.0650619 | 0.0650619 | 0.0650619 | 1.8e-09 | ok |
| Variance between schools within districts | 0.0327365 | 0.0327365 | 0.0327365 | 5.7e-10 | ok |
| Q statistic | 578.864 | 578.864 | 578.864 | 3.4e-13 | ok |
| Log-likelihood | -7.95872 | -7.95872 | -7.95872 | 1.2e-14 | ok |
| AIC | 21.9174 | 21.9174 | 21.9174 | 6.4e-14 | ok |
| BIC | 27.9394 | 27.9394 | 27.9394 | 7.8e-14 | ok |

### Three-level model, ML

| Three-level model, ML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.184455 | 0.184455 | 0.184455 | 5.4e-11 | ok |
| Standard error of intercept | 0.0804817 | 0.0804817 | 0.0804817 | 6.0e-10 | ok |
| CI lower (intercept) | 0.0267142 | 0.0267142 | 0.0267142 | 1.2e-09 | ok |
| CI upper (intercept) | 0.342197 | 0.342197 | 0.342197 | 1.1e-09 | ok |
| Variance between districts | 0.0577384 | 0.0577384 | 0.0577384 | 9.6e-10 | ok |
| Variance between schools within districts | 0.0328648 | 0.0328648 | 0.0328648 | 3.7e-10 | ok |
| Q statistic | 578.864 | 578.864 | 578.864 | 3.4e-13 | ok |
| Log-likelihood | -8.39494 | -8.39494 | -8.39494 | 2.0e-14 | ok |
| AIC | 22.7899 | 22.7899 | 22.7899 | 6.0e-14 | ok |
| BIC | 28.8659 | 28.8659 | 28.8659 | 1.1e-14 | ok |

### Three-level model, REML, with study year

| Three-level model, REML, with study year | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.106353 | 0.106353 | 0.106353 | 1.4e-10 | ok |
| Slope of study year (per year) | 0.00531182 | 0.00531182 | 0.00531182 | 9.6e-12 | ok |
| Standard error of intercept | 0.165138 | 0.165138 | 0.165138 | 6.6e-10 | ok |
| Standard error of year slope | 0.00943579 | 0.00943579 | 0.00943579 | 3.8e-11 | ok |
| CI lower (intercept) | -0.217312 | -0.217312 | -0.217312 | 1.4e-09 | ok |
| CI upper (intercept) | 0.430018 | 0.430018 | 0.430018 | 1.1e-09 | ok |
| Variance between districts | 0.0722656 | 0.0722656 | 0.0722656 | 6.6e-10 | ok |
| Variance between schools within districts | 0.0326502 | 0.0326502 | 0.0326502 | 8.7e-11 | ok |
| Q statistic | 550.26 | 550.26 | 550.26 | 5.7e-13 | ok |
| Log-likelihood | -7.24047 | -7.24047 | -7.24047 | 4.6e-14 | ok |
| AIC | 22.4809 | 22.4809 | 22.4809 | 5.3e-14 | ok |
| BIC | 30.4369 | 30.4369 | 30.4369 | 5.3e-14 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 41 quantities. The largest absolute difference from R
in any of them is 2.0e-09; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The three-level fits agree a little less tightly than closed-form methods because the variance components come from a numerical
optimiser: the largest difference in a variance component is 1.8e-09 for Python and 1.8e-09 for Julia. The log-likelihood agrees to
about 1e-14, so the likelihood is nearly flat near its peak and the small gaps reflect where each optimiser stopped, not a different model.
No convergence warning was raised in any language.

## How to read it

- **Ignoring the clusters understates the uncertainty.** The two-level model gives an average effect of 0.128 with standard error
  0.044. Once districts are modelled, the average is 0.185 with standard error 0.085, about twice as large. Fifty-six studies
  from eleven districts carry less independent information than fifty-six unrelated studies, and the wider standard error says so.
- **Where the variation sits.** The variance between districts is 0.065 and the variance between schools within a district is
  0.033. About 67 percent of the unexplained variance is between districts, so which district a study comes from
  matters more than which study within the district.
- **REML and ML.** The ML fit gives a smaller district variance (0.058 against 0.065). That is expected: ML does not allow for
  the fixed effect being estimated, so it tends to give variances that are a little too small. Use REML for the estimates and ML only
  when comparing models that differ in their fixed effects.
- **Study year.** The year slope is 0.0053 per year (standard error 0.0094), so there is no clear
  trend over time. Adding it changes the variance components only a little (0.072 and 0.033).
- **The intercept in the year model** is the average effect in 1976, the year chosen as the centre. Centring makes the intercept
  interpretable and keeps it from being an extrapolation to year 0.
- **Information criteria.** AIC and BIC are only comparable between models fitted by the same method to the same data; here the REML
  models with and without year have different fixed effects, so compare them with ML if you need to choose between them.
