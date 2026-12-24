# Updates: what changed in the Python version, by date

## Description

A dated record of what was added, fixed or checked in the Python version of <code>metafor</code>, in the data package and on this documentation site, newest first.
Each entry is taken from the project's notes for that day.
Where an entry says that a result agrees with R, the claim was run again for this page in R <code>metafor</code> 5.3-4 and Python, and the measured difference is given in the entry and in the tables under "Checks run for this page".
The last section lists what is planned next.

The reference throughout is R <code>metafor</code> 5.3-4. The history of the R package itself is in [its own news file](https://wviechtb.github.io/metafor/news/index.html).

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Dated entries

### 30 November 2026

- **Python.** R's own optimiser for the default fits. The algorithm behind R's `nlminb()` is now part of the package. It is the default for multilevel and multivariate models (`rma.mv` in R, `rma_mv` here) and for location-scale models (`rma` with `scale`), and `selmodel` accepts `optimizer = "nlminb"`. On 2,344 test problems (44 named cases and 2,300 random objective functions) the package returns the same parameters, objective value, iteration counts and messages as R's `nlminb()` on arm64 macOS. Re-run for this page (checks 2, 3 and 5 below): the three-level model agrees with R to 3.1e-11 and the selection model to 1.6e-11. In the location-scale model the coefficients agree to 1.3e-10, but the standard errors of the scale coefficients differ from R by up to 1.5e-06 (see the table).
- **Python.** Generalized linear mixed models (`rma.glmm` in R, `rma_glmm` here) moved closer to R: 216 of 336 comparison cases now agree with R on every reported quantity to a relative 1e-4 (136 on 26 November). These models use their own fitting code in Python, so small differences from R remain; one is measured below. Re-run for this page (check 4 below): largest difference from R 9.9e-06.
- **Python.** `gosh` now works for Mantel-Haenszel fits of incidence rate ratios and differences (it agrees with R to 1e-10 on `dat.nielweise2008`), failed subset fits are reported and not hidden, and the histogram break rules "Scott" and "FD" are available.
- **Python.** `cumul` and `leave1out`: confidence limits with 1 to 3 degrees of freedom now use a t quantile computed to full precision (the library value was off by up to 4e-11 in relative terms, enough to fail a strict comparison with R). Both functions also take the `time` argument.
- **Python.** `vif` for `rma_mv` models with a known correlation matrix: refits were wrong when the row names of the matrix were not in the order of the factor levels. Fixed, with tests against R.
- **Data.** The Python package ships 110 of the 114 datasets of the metadat collection (R metadat 1.6-0) and reads them with `load_dataset`. The checks below describe all 114 datasets of the collection; they were made with a separate Python data package named metadat, which is not part of <code>metafor</code> for Python and is not described on this site.  Every value was compared with a fresh export from R. Facts that a CSV file cannot carry are now kept as well: which factors are ordered, the per-row sample sizes attached to effect sizes, row names, and the names of the `digits` settings. Re-run for this page (check 6 below): 114 datasets counted in R and Python.
- **Python.** New tests for hard `rma_mv` cases: a phylogenetic model with a nearly singular correlation matrix and a variance component at zero, and a three-outcome multivariate model with correlations near 1 and missing outcomes. The results agree with R 5.3-4 to about 1e-6 or better (the worst case recorded is a between-study variance in the unstructured model, at 1.1e-6 in relative terms).
- **Python.** Results that had first been checked against R <code>metafor</code> 5.0-1 (fit statistics, helper functions, result containers, reporting text) were checked again with 5.3-4. No case differed between the two R versions, so every earlier comparison holds for 5.3-4.
- **Sites.** 61 new pages modelled on the <code>metafor</code> project website, each with our own text, code and figures in R and Python: 19 analyses of published datasets, 7 plot pages, 32 tips and notes with their index, a help page and a list of frequently asked questions. A new page, "How closely we match R", collects the measured differences. An independent check re-ran three analysis pages and found every number on them equal to the re-run value.

### 29 November 2026

- **Python.** `subset` follows R's rule (rows are numbered from 1) in all six model-fitting functions. New generic functions: `head`, `tail`, `aggregate`, `cbind`, `rbind`, `points` and `simulate`. `vif` with simulation for `rma` fits, including location-scale models. Quantiles use R's default definition (type 7) everywhere.
- **Python.** Model formulas: for 18 test formulas, including nesting (`~ a/b`) and interactions (`~ (a + b)^2`), coefficient names, coefficients and the log-likelihood equal R.
- **Sites.** Function pages follow the order of R's help pages (arguments, details, value, references), with usage lines taken from the actual function signatures. New sections on this site: seven analysis examples, the function map, tips, the feature table and the argument-name cheat sheet. Three of the analyses were re-run in R 5.3-4 and all 356 R numbers on the pages matched.

### 28 November 2026

- **Python.** Name settled: the Python package is `metafor`.
- **Python.** The fit-statistic functions accept `rma_mv` fits.
- **Sites.** First complete build of the documentation site, with one page per exported name (187) arranged in the 12 reference sections of the R package, followed by the pages "Base functions" and "Compared with R".

### 27 November 2026

- **Python.** The six work areas were merged into one package: effect sizes, transformations and reshaping; univariate models and their methods; plots; diagnostics, bias tests, robust variance estimation, profile likelihood, selection models and permutation tests; multilevel and multivariate models with `vcalc` and `matreg`; generalized linear mixed models, utilities and the dataset loader. At that point Python had 187 public names, tested against stored results of R <code>metafor</code> (pinned to version 5.3-4). For example, all 137 comparison cases for `rma.mh` and `rma.peto` and their methods matched R. Re-run for this page (check 1 below): largest difference from R 4.4e-16.

### 24 November 2026

- **Python.** First steps in the Python repository: demonstrations with the BCG vaccine data and a phylogenetic model, models for dependent effect sizes with test fixtures from R, odds ratio and risk difference examples, and a first tutorial site. Reference documentation with pairwise comparisons against R followed on 25 November.

## Checks run for this page

Five models and one count, run in R and Python on 30 November 2026.

```{raw} html
<div class="tabs" role="group" aria-label="Code in Python and R"><input type="radio" class="t-py" name="tabs-updates-1" id="tabs-updates-1-py" checked><label for="tabs-updates-1-py">Python</label><input type="radio" class="t-r" name="tabs-updates-1" id="tabs-updates-1-r"><label for="tabs-updates-1-r">R</label><div class="tabpanel p-py"><pre><code># Five quick checks that go with the dated entries: the same models in R and Python
import metafor as mf

# 1. Random-effects model, BCG vaccine trials (log risk ratios)
bcg = mf.load_dataset(&quot;dat.bcg&quot;)
dat = mf.escalc(measure=&quot;RR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=bcg).to_pandas()
res = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;])

# 2. Three-level model, school calendar data (effects within schools within districts)
kon = mf.load_dataset(&quot;dat.konstantopoulos2011&quot;)
mv = mf.rma_mv(kon[&quot;yi&quot;], kon[&quot;vi&quot;], random=&quot;~ 1 | district/school&quot;, data=kon)

# 3. Location-scale model: latitude as a predictor of the amount of heterogeneity
ls = mf.rma(dat[&quot;yi&quot;], dat[&quot;vi&quot;], scale=&quot;~ ablat&quot;, data=dat)

# 4. Binomial-normal model on the 2x2 counts (unconditional model with fixed study effects)
glmm = mf.rma_glmm(measure=&quot;OR&quot;, ai=&quot;tpos&quot;, bi=&quot;tneg&quot;, ci=&quot;cpos&quot;, di=&quot;cneg&quot;, data=bcg, model=&quot;UM.FS&quot;)

# 5. Selection model: a step function with one cut point at a one-sided p value of 0.025
sel = mf.selmodel(res, type=&quot;stepfun&quot;, alternative=&quot;less&quot;, steps=0.025)

for fit in (res, mv, ls, glmm, sel):
    print(fit)</code></pre></div><div class="tabpanel p-r"><pre><code># Five quick checks that go with the dated entries: the same models in R and Python
library(metafor)

# 1. Random-effects model, BCG vaccine trials (log risk ratios)
dat &lt;- escalc(measure = &quot;RR&quot;, ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res &lt;- rma(yi, vi, data = dat)

# 2. Three-level model, school calendar data (effects within schools within districts)
kon &lt;- dat.konstantopoulos2011
mv &lt;- rma.mv(yi, vi, random = ~ 1 | district/school, data = kon)

# 3. Location-scale model: latitude as a predictor of the amount of heterogeneity
ls &lt;- rma(yi, vi, scale = ~ ablat, data = dat)

# 4. Binomial-normal model on the 2x2 counts (unconditional model with fixed study effects)
glmm &lt;- rma.glmm(measure = &quot;OR&quot;, ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg, model = &quot;UM.FS&quot;)

# 5. Selection model: a step function with one cut point at a one-sided p value of 0.025
sel &lt;- selmodel(res, type = &quot;stepfun&quot;, alternative = &quot;less&quot;, steps = 0.025)

res; mv; ls; glmm; sel</code></pre></div></div>
```

The scripts that produced the saved results (`updates.R`, `updates.py`) run these snippets and write the numbers to a results file.

### 1. Random-effects model, `dat.bcg`

| 1. Random-effects model, `dat.bcg` | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| tau^2 (REML) | 0.313243 | 0.313243 | 1.7e-16 | ok |

### 2. Three-level model, `dat.konstantopoulos2011`

| 2. Three-level model, `dat.konstantopoulos2011` | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate | 0.184713 | 0.184713 | 3.0e-12 | ok |
| Standard error | 0.0845559 | 0.0845559 | 1.6e-11 | ok |
| Variance between districts | 0.0650619 | 0.0650619 | 3.1e-11 | ok |
| Variance between schools within districts | 0.0327365 | 0.0327365 | 9.8e-12 | ok |
| Restricted log-likelihood | -7.95872 | -7.95872 | 5.3e-15 | ok |

### 3. Location-scale model, `dat.bcg`

| 3. Location-scale model, `dat.bcg` | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio | -0.715638 | -0.715638 | 2.0e-11 | ok |
| Standard error | 0.179803 | 0.179803 | 9.2e-14 | ok |
| Scale intercept | -1.15359 | -1.15359 | 1.3e-10 | ok |
| Scale coefficient of latitude | -0.00021841 | -0.00021841 | 4.1e-12 | ok |
| Standard error of the scale intercept | 2.371 | 2.37099 | 1.5e-06 | DIFFERENCE over 1e-6 |
| Standard error of the scale coefficient of latitude | 0.0701821 | 0.0701821 | 4.2e-08 | ok |

### 4. Binomial-normal model, `dat.bcg`

| 4. Binomial-normal model, `dat.bcg` | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.745013 | -0.745023 | 9.9e-06 | DIFFERENCE over 1e-6 |
| Standard error | 0.175562 | 0.175565 | 2.8e-06 | DIFFERENCE over 1e-6 |
| tau^2 (ML) | 0.294894 | 0.294903 | 9.0e-06 | DIFFERENCE over 1e-6 |

### 5. Step-function selection model, `dat.bcg`

| 5. Step-function selection model, `dat.bcg` | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Adjusted pooled log risk ratio | -0.620562 | -0.620562 | 1.1e-13 | ok |
| Standard error | 0.261325 | 0.261325 | 1.6e-11 | ok |
| tau^2 (ML) | 0.291245 | 0.291245 | 2.5e-14 | ok |
| Relative chance of selection for p above 0.025 | 0.63553 | 0.63553 | 5.6e-13 | ok |
| Standard error of that value | 0.586619 | 0.586619 | 5.1e-12 | ok |
| Likelihood ratio statistic for selection | 0.242499 | 0.242499 | 3.1e-16 | ok |
| p value | 0.622407 | 0.622407 | 4.4e-16 | ok |

### 6. Datasets

| 6. Datasets | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of datasets in the metadat collection (110 of them ship with <code>metafor</code> for Python) | 114 | 114 | 0 | ok |

### Agreement across languages

The tables above set the R 5.3-4 value beside the Python value for 25 quantities. The largest absolute difference from R in any of them is 9.9e-06; 4 quantities differ by more than 1e-6: Standard error of the scale intercept (1.5e-06); Pooled log odds ratio (9.9e-06); Standard error (2.8e-06); tau^2 (ML) (9.0e-06). The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

Two groups of differences are larger than the tolerance, and both are known:

- Location-scale model: the estimates agree, but the standard errors of the scale coefficients come from a numerical second derivative of the likelihood, which magnifies rounding differences. In relative terms the Python values are within 6.3e-07 of R.
- Binomial-normal model: Python fits this model with its own code, while R relies on the lme4 package, so the estimates agree to within about five digits, not to machine precision.

## What is next

- Generalized linear mixed models: close the remaining differences from R (see the entry of 30 November and check 4 above).
- Location-scale models: bring the standard errors of the scale coefficients to the same accuracy as the estimates (check 3 above).
- Not yet available in Python when this entry was written: the step-function selection model with monotonic constraint (`type = "stepcon"`; Python stopped with a "not implemented" error, and R needs the additional package Rsolnp for it). Since then Python fits it with a translation of Rsolnp, and an independent reviewer compared it with R: the main fit agrees to about 1e-8 in the log-likelihood, while the test of tau^2 for `stepcon` is decided by rounding and can differ from R (see the Limitations page). The identity link for location-scale models (`link = "identity"`), which Python still refused when the first version of this entry was written, is available now and was compared with R on fresh cases by an independent reviewer.
- `load_dataset` inside the Python package offers 110 of the 114 datasets; the other four (`dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019`) are not shipped; the Datasets page says why and how to use one. One loader for all 114 is an open item.
- Releases: the package has not been published to a package registry yet. Before that, the licence terms of the Fortran optimisation routines behind R's `nlminb()` have to be confirmed, since the translation mentioned in the entry of 30 November is based on them.
- More pages in the style of this one and of the 61 pages added on 30 November: worked analyses of selection models, location-scale models, cluster-robust inference, network meta-analysis, rare events, and phylogenetic and spatial models.

## Notes

- Counts of matching comparison cases in the entries are quoted from the project's notes of that day and were not all run again for this page. What was run again is in the tables above.
- Dates are local dates.

## Source of the idea

Inspired by the update log and the to-do list of the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/updates and [https://www.metafor-project.org/doku.php/todo](https://www.metafor-project.org/doku.php/todo)); see the original for the R version. The entries here concern the Python version only, and the text and code are our own.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

