# Updates: what changed in the Python and Julia versions, by date

## Description

A dated record of what was added, fixed or checked in the Python and Julia versions of metafor, in the data packages and on the two documentation sites, newest first.
Each entry is taken from the project's working notes for that day (the list of entries with the note behind each one is kept in `entries.json` beside this page).
Where an entry says that a result agrees with R, the claim was run again for this page in R metafor 5.3-4, Python and Julia, and the measured difference is given in the entry and in the tables under "Checks run for this page".
The last section lists what is planned next.

The reference throughout is R metafor 5.3-4. The history of the R package itself is in its own news file, which both sites show on the News page.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Dated entries

### 30 November 2026

- **Python and Julia.** R's own optimiser for the default fits. The algorithm behind R's `nlminb()` is now part of both packages. It is the default for multilevel and multivariate models (`rma.mv` in R, `rma_mv` here) and for location-scale models (`rma` with `scale`), and `selmodel` accepts `optimizer = "nlminb"`. On 2,344 test problems (44 named cases and 2,300 random objective functions) both packages return the same parameters, objective value, iteration counts and messages as R's `nlminb()` on arm64 macOS. On x86-64 Linux the Julia version is identical in 2,279 of the 2,344; the remaining 65 use `exp` or `log`, which the system library rounds differently in the last digit. Re-run for this page (checks 2, 3 and 5 below): the three-level model agrees with R to 6.2e-11 and the selection model to 5.7e-11. In the location-scale model the coefficients agree to 1.4e-10, but the standard errors of the scale coefficients differ from R by up to 1.4e-03 (see the table).
- **Python and Julia.** Generalized linear mixed models (`rma.glmm` in R, `rma_glmm` here) moved closer to R. Python: 216 of 336 comparison cases now agree with R on every reported quantity to a relative 1e-4 (136 on 26 November). Julia: 260 of 339 (241 before), plus 51 cases where R stops with an error and Julia stops with the same error. These models use their own fitting code in Python and Julia, so small differences from R remain; one is measured below. Re-run for this page (check 4 below): largest difference from R 2.2e-05.
- **Julia.** Plots for `rma_glmm` fits: `forest`, `regplot` and `labbe` (odds ratios and incidence rate ratios) were added. `baujat` gives the same "method not available" message as R.
- **Python.** `gosh` now works for Mantel-Haenszel fits of incidence rate ratios and differences (it agrees with R to 1e-10 on `dat.nielweise2008`), failed subset fits are reported and not hidden, and the histogram break rules "Scott" and "FD" are available.
- **Python.** `cumul` and `leave1out`: confidence limits with 1 to 3 degrees of freedom now use a t quantile computed to full precision (the library value was off by up to 4e-11 in relative terms, enough to fail a strict comparison with R). Both functions also take the `time` argument.
- **Python.** `vif` for `rma_mv` models with a known correlation matrix: refits were wrong when the row names of the matrix were not in the order of the factor levels. Fixed, with tests against R.
- **Julia.** `anova` uses the number of digits stored in the fit, and the likelihood ratio test of two location-scale models works. `predict` for `rma_mv` accepts a single level given as text. `cooks_distance`, `dfbetas`, `rstandard`, `rstudent` and `leave1out` handle `subset` and `cluster` together as R does. `addpoly` draws prediction intervals of fits that use the Knapp-Hartung adjustment correctly.
- **Data.** The data packages (`metadat` for Python, `Metadat` for Julia) hold all 114 datasets of R metadat 1.6-0. Every value was compared with a fresh export from R. Facts that a CSV file cannot carry are now kept as well: which factors are ordered, the per-row sample sizes attached to effect sizes, row names, and the names of the `digits` settings. Re-run for this page (check 6 below): 114 datasets counted in R, Python and Julia.
- **Python and Julia.** New tests for hard `rma_mv` cases: a phylogenetic model with a nearly singular correlation matrix and a variance component at zero, and a three-outcome multivariate model with correlations near 1 and missing outcomes. Both languages agree with R 5.3-4 to about 1e-6 or better (the least exact quantity is a between-study variance in the unstructured model, at 1.1e-6 in relative terms).
- **Python and Julia.** Results that had first been checked against R metafor 5.0-1 (fit statistics, helper functions, result containers, reporting text) were checked again with 5.3-4. No case differed between the two R versions, so every earlier comparison holds for 5.3-4.
- **Sites.** 61 new pages modelled on the metafor project website, each with our own text, code and figures in R, Python and Julia: 19 analyses of published datasets, 7 plot pages, 32 tips and notes with their index, a help page and a list of frequently asked questions. A new page, "How closely we match R", collects the measured differences. An independent check re-ran three analysis pages and found every number on them equal to the re-run value.

### 29 November 2026

- **Python.** `subset` follows R's rule (rows are numbered from 1) in all six model-fitting functions. New generic functions: `head`, `tail`, `aggregate`, `cbind`, `rbind`, `points` and `simulate`. `vif` with simulation for `rma` fits, including location-scale models. Quantiles use R's default definition (type 7) everywhere.
- **Julia.** `anova` accepts lists of coefficient sets. `plot` is exported and works on fitted models and on the results of `cumul`, `influence`, `profile`, `permutest` and `gosh`. `forest` and `funnel` accept more kinds of fits, `qqnorm` works with its default envelope, and `load_dataset` returns a DataFrame. About 60 example scripts were updated for DataFrames.
- **Python and Julia.** Model formulas: for 18 test formulas, including nesting (`~ a/b`) and interactions (`~ (a + b)^2`), coefficient names, coefficients and the log-likelihood equal R in both languages.
- **Sites.** Function pages follow the order of R's help pages (arguments, details, value, references), with usage lines taken from the actual function signatures. New sections on both sites: seven analysis examples, the function map, tips, the feature table and the argument-name cheat sheet. Three of the analyses were re-run in R 5.3-4 and all 356 R numbers on the pages matched.

### 28 November 2026

- **Python and Julia.** Names settled: the Python package is `metafor` and the Julia module is `Metafor`.
- **Python.** The fit-statistic functions accept `rma_mv` fits.
- **Julia.** `df_residual` for `rma_mv` fits, R-style printing of lists, arrays, factors and named vectors, and a docstring for every one of the 220 exported names.
- **Sites.** First complete builds of both documentation sites, with one page per exported name (187 in Python, 220 in Julia) arranged in the 12 reference sections of the R package, followed by the pages "Base functions" and "Compared with R".

### 27 November 2026

- **Python and Julia.** The six work areas were merged into one package per language: effect sizes, transformations and reshaping; univariate models and their methods; plots; diagnostics, bias tests, robust variance estimation, profile likelihood, selection models and permutation tests; multilevel and multivariate models with `vcalc` and `matreg`; generalized linear mixed models, utilities and the dataset loader. At that point Python had 187 public names and Julia 205 exported names, each tested against stored results of R metafor (pinned to version 5.3-4). For example, all 137 comparison cases for `rma.mh` and `rma.peto` and their methods matched R in both languages. Re-run for this page (check 1 below): largest difference from R 4.7e-16.

### 24 November 2026

- **Python.** First steps in the Python repository: demonstrations with the BCG vaccine data and a phylogenetic model, models for dependent effect sizes with test fixtures from R, odds ratio and risk difference examples, and a first tutorial site. Reference documentation with pairwise comparisons against R followed on 25 November.

## Checks run for this page

Five models and one count, run in all three languages on 30 November 2026.

### R

```r
# Five quick checks that go with the dated entries: the same models in R, Python and Julia
library(metafor)

# 1. Random-effects model, BCG vaccine trials (log risk ratios)
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, data = dat)

# 2. Three-level model, school calendar data (effects within schools within districts)
kon <- dat.konstantopoulos2011
mv <- rma.mv(yi, vi, random = ~ 1 | district/school, data = kon)

# 3. Location-scale model: latitude as a predictor of the amount of heterogeneity
ls <- rma(yi, vi, scale = ~ ablat, data = dat)

# 4. Binomial-normal model on the 2x2 counts (unconditional model with fixed study effects)
glmm <- rma.glmm(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg, model = "UM.FS")

# 5. Selection model: a step function with one cut point at a one-sided p value of 0.025
sel <- selmodel(res, type = "stepfun", alternative = "less", steps = 0.025)

res; mv; ls; glmm; sel
```

### Python

```python
# Five quick checks that go with the dated entries: the same models in R, Python and Julia
import metadat
import metafor as mf

# 1. Random-effects model, BCG vaccine trials (log risk ratios)
bcg = metadat.load("dat.bcg", as_frame=True)
dat = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg).to_pandas()
res = mf.rma(dat["yi"], dat["vi"])

# 2. Three-level model, school calendar data (effects within schools within districts)
kon = metadat.load("dat.konstantopoulos2011", as_frame=True)
mv = mf.rma_mv(kon["yi"], kon["vi"], random="~ 1 | district/school", data=kon)

# 3. Location-scale model: latitude as a predictor of the amount of heterogeneity
ls = mf.rma(dat["yi"], dat["vi"], scale="~ ablat", data=dat)

# 4. Binomial-normal model on the 2x2 counts (unconditional model with fixed study effects)
glmm = mf.rma_glmm(measure="OR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, model="UM.FS")

# 5. Selection model: a step function with one cut point at a one-sided p value of 0.025
sel = mf.selmodel(res, type="stepfun", alternative="less", steps=0.025)

for fit in (res, mv, ls, glmm, sel):
    print(fit)
```

### Julia

```julia
# Five quick checks that go with the dated entries: the same models in R, Python and Julia
using Metafor, Metadat, DataFrames

# 1. Random-effects model, BCG vaccine trials (log risk ratios)
bcg = DataFrame(Metadat.dat_bcg())
es = escalc("RR"; ai = :tpos, bi = :tneg, ci = :cpos, di = :cneg, data = bcg)
bcg.yi, bcg.vi = es.yi, es.vi
res = rma(bcg.yi, bcg.vi)

# 2. Three-level model, school calendar data (effects within schools within districts)
kon = DataFrame(Metadat.dat_konstantopoulos2011())
mv = rma_mv(kon.yi, kon.vi; random = "~ 1 | district/school", data = kon)

# 3. Location-scale model: latitude as a predictor of the amount of heterogeneity
ls = rma(bcg.yi, bcg.vi; scale = "~ ablat", data = bcg)

# 4. Binomial-normal model on the 2x2 counts (unconditional model with fixed study effects)
glmm = rma_glmm(; measure = "OR", ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg, model = "UM.FS")

# 5. Selection model: a step function with one cut point at a one-sided p value of 0.025
sel = selmodel(res; type = "stepfun", alternative = "less", steps = 0.025)

foreach(display, (res, mv, ls, glmm, sel))
```

The scripts that produced the saved results (`updates.R`, `updates.py`, `updates.jl`) run these snippets and write the numbers to a results file.

### 1. Random-effects model, `dat.bcg`

| 1. Random-effects model, `dat.bcg` | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log risk ratio | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 0.179782 | 4.7e-16 | ok |
| tau^2 (REML) | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |

### 2. Three-level model, `dat.konstantopoulos2011`

| 2. Three-level model, `dat.konstantopoulos2011` | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate | 0.184713 | 0.184713 | 0.184713 | 4.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 0.0845559 | 3.2e-11 | ok |
| Variance between districts | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| Variance between schools within districts | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Restricted log-likelihood | -7.95872 | -7.95872 | -7.95872 | 2.7e-14 | ok |

### 3. Location-scale model, `dat.bcg`

| 3. Location-scale model, `dat.bcg` | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log risk ratio | -0.715638 | -0.715638 | -0.715638 | 2.0e-11 | ok |
| Standard error | 0.179803 | 0.179803 | 0.179803 | 3.0e-12 | ok |
| Scale intercept | -1.15359 | -1.15359 | -1.15359 | 1.4e-10 | ok |
| Scale coefficient of latitude | -0.00021841 | -0.00021841 | -0.00021841 | 4.1e-12 | ok |
| Standard error of the scale intercept | 2.37099 | 2.371 | 2.3696 | 1.4e-03 | DIFFERENCE over 1e-6 |
| Standard error of the scale coefficient of latitude | 0.0701821 | 0.0701821 | 0.0701387 | 4.3e-05 | DIFFERENCE over 1e-6 |

### 4. Binomial-normal model, `dat.bcg`

| 4. Binomial-normal model, `dat.bcg` | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled log odds ratio | -0.745023 | -0.745013 | -0.745001 | 2.2e-05 | DIFFERENCE over 1e-6 |
| Standard error | 0.175565 | 0.175562 | 0.175562 | 2.8e-06 | DIFFERENCE over 1e-6 |
| tau^2 (ML) | 0.294903 | 0.294894 | 0.294909 | 9.0e-06 | DIFFERENCE over 1e-6 |

### 5. Step-function selection model, `dat.bcg`

| 5. Step-function selection model, `dat.bcg` | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Adjusted pooled log risk ratio | -0.620562 | -0.620562 | -0.620562 | 2.0e-13 | ok |
| Standard error | 0.261325 | 0.261325 | 0.261325 | 1.6e-11 | ok |
| tau^2 (ML) | 0.291245 | 0.291245 | 0.291245 | 2.5e-14 | ok |
| Relative chance of selection for p above 0.025 | 0.63553 | 0.63553 | 0.63553 | 7.6e-13 | ok |
| Standard error of that value | 0.586619 | 0.586619 | 0.586619 | 5.7e-11 | ok |
| Likelihood ratio statistic for selection | 0.242499 | 0.242499 | 0.242499 | 1.1e-14 | ok |
| p value | 0.622407 | 0.622407 | 0.622407 | 8.0e-15 | ok |

### 6. Datasets

| 6. Datasets | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of datasets in the data package | 114 | 114 | 114 | 0 | ok |

### Agreement across languages

The tables above set the R 5.3-4 value beside the Python and Julia value for 25 quantities. The largest absolute difference from R in any of them is 1.4e-03; 5 quantities differ by more than 1e-6: Standard error of the scale intercept (1.4e-03); Standard error of the scale coefficient of latitude (4.3e-05); Pooled log odds ratio (2.2e-05); Standard error (2.8e-06); tau^2 (ML) (9.0e-06). The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

Two groups of differences are larger than the tolerance, and both are known:

- Location-scale model: the estimates agree, but the standard errors of the scale coefficients come from a numerical second derivative of the likelihood, which magnifies rounding differences. In relative terms the Python values are within 6.3e-07 of R and the Julia values within 6.2e-04.
- Binomial-normal model: Python and Julia fit this model with their own code, while R relies on the lme4 package, so the estimates agree to about five digits, not to machine precision.

## What is next

- Generalized linear mixed models: close the remaining differences from R (see the entry of 30 November and check 4 above).
- Location-scale models: bring the standard errors of the scale coefficients to the same accuracy as the estimates (check 3 above).
- Not yet available in Python and in Julia when this entry was written: the step-function selection model with monotonic constraint (`type = "stepcon"`; Python and Julia both stopped with a "not implemented" error, and R needs the additional package Rsolnp for it). Since then both packages fit it with a translation of Rsolnp, and a second person compared it with R: the main fit agrees to about 1e-8 in the log-likelihood, while the test of tau^2 for `stepcon` is decided by rounding and can differ from R (see the Limitations page). The identity link for location-scale models (`link = "identity"`), which both packages still refused when the first version of this entry was written, is available in both now and was compared with R on fresh cases by a second person.
- `load_dataset` inside the Python and Julia packages offers 110 of the 114 datasets; the other four load from the data packages (see the Datasets page). One loader for all 114 is an open item.
- Releases: neither package has been published to a package registry yet. Before that, the licence terms of the Fortran optimisation routines behind R's `nlminb()` have to be confirmed, since the translation mentioned in the entry of 30 November is based on them.
- More pages in the style of this one and of the 61 pages added on 30 November: worked analyses of selection models, location-scale models, cluster-robust inference, network meta-analysis, rare events, and phylogenetic and spatial models.

## Notes

- Counts of matching comparison cases in the entries are quoted from the working notes of that day and were not all run again for this page. What was run again is in the tables above.
- Dates are local dates of the working notes.

## Source of the idea

Inspired by the update log and the to-do list of the metafor project website (https://www.metafor-project.org/doku.php/updates and https://www.metafor-project.org/doku.php/todo); see the original for the R version. The entries here concern the Python and Julia versions only, and the text and code are our own.
