# Numbers checked against R: Multilevel model: schools nested in districts

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Multilevel model: schools nested in districts</p>
```

This page is for readers who want to see how closely the numbers of [Multilevel model: schools nested in districts](../../analyses/multilevel.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Multilevel model: schools nested in districts](../../analyses/multilevel.md)

```{raw} html
<p class="count-line" data-n="41" data-big="2.0e-09" data-bad="0"><strong>Values listed on this page: 41</strong> (Python beside R, in the tables below). Largest difference 2.0e-09; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### Two-level random-effects model (REML)

| Two-level random-effects model (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.127932 | 0.127932 | 2.8e-16 | ok |
| Standard error of intercept | 0.0438703 | 0.0438703 | 6.9e-18 | ok |
| CI lower (intercept) | 0.0419479 | 0.0419479 | 6.9e-17 | ok |
| CI upper (intercept) | 0.213916 | 0.213916 | 3.1e-16 | ok |
| Variance between studies (tau^2) | 0.0884385 | 0.0884385 | 8.3e-17 | ok |
| Q statistic | 578.864 | 578.864 | 4.5e-13 | ok |
| Log-likelihood | -16.8455 | -16.8455 | 2.1e-14 | ok |
| AIC | 37.691 | 37.691 | 4.3e-14 | ok |
| BIC | 41.7057 | 41.7057 | 9.9e-14 | ok |

### Three-level model, REML

| Three-level model, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.184713 | 0.184713 | 1.8e-10 | ok |
| Standard error of intercept | 0.0845559 | 0.0845559 | 9.2e-10 | ok |
| CI lower (intercept) | 0.0189866 | 0.0189866 | 1.6e-09 | ok |
| CI upper (intercept) | 0.35044 | 0.35044 | 2.0e-09 | ok |
| Variance between districts | 0.0650619 | 0.0650619 | 1.8e-09 | ok |
| Variance between schools within districts | 0.0327365 | 0.0327365 | 5.7e-10 | ok |
| Q statistic | 578.864 | 578.864 | 3.4e-13 | ok |
| Log-likelihood | -7.95872 | -7.95872 | 1.2e-14 | ok |
| AIC | 21.9174 | 21.9174 | 1.4e-14 | ok |
| BIC | 27.9394 | 27.9394 | 2.8e-14 | ok |

### Three-level model, ML

| Three-level model, ML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.184455 | 0.184455 | 5.4e-11 | ok |
| Standard error of intercept | 0.0804817 | 0.0804817 | 6.0e-10 | ok |
| CI lower (intercept) | 0.0267142 | 0.0267142 | 1.2e-09 | ok |
| CI upper (intercept) | 0.342197 | 0.342197 | 1.1e-09 | ok |
| Variance between districts | 0.0577384 | 0.0577384 | 9.6e-10 | ok |
| Variance between schools within districts | 0.0328648 | 0.0328648 | 3.7e-10 | ok |
| Q statistic | 578.864 | 578.864 | 3.4e-13 | ok |
| Log-likelihood | -8.39494 | -8.39494 | 1.6e-14 | ok |
| AIC | 22.7899 | 22.7899 | 5.3e-14 | ok |
| BIC | 28.8659 | 28.8659 | 3.6e-15 | ok |

### Three-level model, REML, with study year

| Three-level model, REML, with study year | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.106353 | 0.106353 | 1.4e-10 | ok |
| Slope of study year (per year) | 0.00531182 | 0.00531182 | 9.6e-12 | ok |
| Standard error of intercept | 0.165138 | 0.165138 | 6.6e-10 | ok |
| Standard error of year slope | 0.00943579 | 0.00943579 | 3.8e-11 | ok |
| CI lower (intercept) | -0.217312 | -0.217312 | 1.4e-09 | ok |
| CI upper (intercept) | 0.430018 | 0.430018 | 1.1e-09 | ok |
| Variance between districts | 0.0722656 | 0.0722656 | 6.6e-10 | ok |
| Variance between schools within districts | 0.0326502 | 0.0326502 | 8.7e-11 | ok |
| Q statistic | 550.26 | 550.26 | 5.7e-13 | ok |
| Log-likelihood | -7.24047 | -7.24047 | 3.6e-14 | ok |
| AIC | 22.4809 | 22.4809 | 3.2e-14 | ok |
| BIC | 30.4369 | 30.4369 | 3.2e-14 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 41 quantities. The largest absolute difference from R
in any of them is 2.0e-09; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json` and `results_Python.json`.

The three-level fits agree a little less tightly than closed-form methods because the variance components come from a numerical
optimiser: the largest difference in a variance component is 1.8e-09 for Python. The log-likelihood agrees to
about 1e-14, so the likelihood is nearly flat near its peak and the small gaps reflect where each optimiser stopped, not a different model.
No convergence warning was raised in R or Python.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
