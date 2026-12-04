# Frequently asked questions

## Description

Questions that come up often when people start with metafor, answered in short form and, where a number is involved, computed in R metafor 5.3-4, metafor for Python and metafor for
Julia. The data are the 13 BCG vaccine trials (`dat.bcg`, from the metadat packages) and a few small invented tables that are typed into the code. The computations are
collected in one snippet per language; the answers below refer to its results.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Questions that need no computation

**Where does the name come from?** It joins "meta-analysis" and "for R". The Python and Julia copies keep the name because they follow the same functions.

**How do I cite it?** Cite the R package, because the methods and the defaults are those of R metafor: Viechtbauer (2010), Conducting meta-analyses in R with the metafor package,
Journal of Statistical Software 36(3), 1 to 48, doi 10.18637/jss.v036.i03. In R `citation("metafor")` prints the current reference. Add the version of the package you ran (for these pages R 5.3-4 and the Python or Julia copy
that matches it) and the function call, since options such as the estimator of tau squared change the numbers.

**Was it validated?** For the Python and Julia copies the test is agreement with R metafor 5.3-4: the same inputs are run in all three and the outputs are compared to a tolerance. The tables on this page are a small
example of that check. Agreement with R says that the copy computes what R computes; it does not make a model appropriate for your data.

**Are there other meta-analysis packages?** Yes, many, in R (the CRAN task view on meta-analysis lists them) and some in Python and Julia. This site does not review them.

## Which functions answer which question

| Question | Functions | Section below |
|---|---|---|
| How are I squared and H squared computed? | `rma`, `fit.I2` | I squared and H squared |
| What does R squared mean for a model with moderators? | `rma` with `mods` | R squared |
| How is the prediction interval computed? | `predict`, `test = "knha"` | Prediction intervals |
| What is the Freeman-Tukey transformation? | `escalc` with `PFT`, `IRFT` | Freeman-Tukey |
| Why do Mantel-Haenszel results differ between programs? | `rma.mh`, `add`, `to`, `drop00` | Mantel-Haenszel |
| Why not use `lm()` with weights? | `rma`, `lm` | Weighted regression |

## Runnable part

### R

```r
# Frequently asked questions: six short computations (13 BCG trials plus small invented tables)
library(metafor)

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)   # log risk ratios

# Q: how are I2 and H2 computed?  Estimate tau2, then relate it to a typical sampling variance
fit <- rma(yi, vi, data = dat, method = "REML")
wi <- 1 / fit$vi
vt <- (fit$k - 1) / (sum(wi) - sum(wi^2) / sum(wi))        # "typical" within-study variance
I2_hand <- 100 * fit$tau2 / (fit$tau2 + vt)
H2_hand <- (fit$tau2 + vt) / vt
fit_dl <- rma(yi, vi, data = dat, method = "DL")             # with DL, I2 equals the Q-based formula
I2_q <- 100 * (fit_dl$QE - (fit_dl$k - 1)) / fit_dl$QE

# Q: what does R2 mean for a model with a moderator?
fit_mod <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")

# Q: what is the prediction interval?  Default form versus the Knapp-Hartung form
p_def <- predict(fit)
fit_kh <- rma(yi, vi, data = dat, method = "REML", test = "knha")
p_kh <- predict(fit_kh)

# Q: what is the Freeman-Tukey transformation?  (invented counts)
xi <- c(3, 8, 0, 12, 5, 20); ni <- c(40, 55, 30, 60, 45, 90)
ti <- c(120, 200, 95, 310, 150, 420)
d_pft <- escalc(measure = "PFT", xi = xi, ni = ni)
d_irft <- escalc(measure = "IRFT", xi = xi, ti = ti)

# Q: why does Mantel-Haenszel differ between programs?  Zero cells are handled by add / to / drop00
ai <- c(0, 2, 5, 3, 0, 4); bi <- c(20, 18, 25, 30, 22, 40)
ci <- c(2, 4, 8, 6, 0, 9); di <- c(18, 16, 22, 24, 20, 31)
mh_def <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR")
mh_noadd <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", add = 0, to = "none", drop00 = TRUE)
mh_all <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", add = 1/2, to = "all", drop00 = FALSE)

# Q: why not use a weighted lm() instead of rma()?  Same point estimate, different standard error
d_fe <- rma(yi, vi, data = dat, method = "FE")
X <- cbind(1, dat$ablat); W <- diag(1 / dat$vi)
b_wls <- solve(t(X) %*% W %*% X, t(X) %*% W %*% dat$yi)
res_w <- dat$yi - X %*% b_wls
se_wls_fixed <- sqrt(diag(solve(t(X) %*% W %*% X)))                              # sampling variances taken as known
se_wls_lm <- se_wls_fixed * sqrt(sum(res_w^2 / dat$vi) / (nrow(dat) - 2))        # what weighted lm() reports
fit_fe_mod <- rma(yi, vi, mods = ~ ablat, data = dat, method = "FE")
```

### Python

```python
# Frequently asked questions: six short computations (13 BCG trials plus small invented tables)
import numpy as np
import metadat
import metafor as mf

bcg = metadat.load("dat.bcg")
dat = mf.escalc("RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)   # log risk ratios
yi, vi, ablat = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float), np.asarray(bcg["ablat"], float)

# Q: how are I2 and H2 computed?  Estimate tau2, then relate it to a typical sampling variance
fit = mf.rma_uni(yi, vi, method="REML")
wi = 1 / vi
vt = (fit.k - 1) / (wi.sum() - (wi**2).sum() / wi.sum())        # "typical" within-study variance
I2_hand = 100 * fit.tau2 / (fit.tau2 + vt)
H2_hand = (fit.tau2 + vt) / vt
fit_dl = mf.rma_uni(yi, vi, method="DL")                         # with DL, I2 equals the Q-based formula
I2_q = 100 * (fit_dl.QE - (fit_dl.k - 1)) / fit_dl.QE

# Q: what does R2 mean for a model with a moderator?
fit_mod = mf.rma_uni(yi, vi, mods=ablat, method="REML")

# Q: what is the prediction interval?  Default form versus the Knapp-Hartung form
p_def = mf.predict(fit)
fit_kh = mf.rma_uni(yi, vi, method="REML", test="knha")
p_kh = mf.predict(fit_kh)

# Q: what is the Freeman-Tukey transformation?  (invented counts)
xi = np.array([3, 8, 0, 12, 5, 20.0]); ni = np.array([40, 55, 30, 60, 45, 90.0])
ti = np.array([120, 200, 95, 310, 150, 420.0])
d_pft = mf.escalc("PFT", xi=xi, ni=ni)
d_irft = mf.escalc("IRFT", xi=xi, ti=ti)

# Q: why does Mantel-Haenszel differ between programs?  Zero cells are handled by add / to / drop00
ai = np.array([0, 2, 5, 3, 0, 4.0]); bi = np.array([20, 18, 25, 30, 22, 40.0])
ci = np.array([2, 4, 8, 6, 0, 9.0]); di = np.array([18, 16, 22, 24, 20, 31.0])
mh_def = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR")
mh_noadd = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", add=0, to="none", drop00=True)
mh_all = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", add=0.5, to="all", drop00=False)

# Q: why not use a weighted lm() instead of rma()?  Same point estimate, different standard error
d_fe = mf.rma_uni(yi, vi, method="FE")
X = np.column_stack([np.ones(len(yi)), ablat]); W = np.diag(1 / vi)
b_wls = np.linalg.solve(X.T @ W @ X, X.T @ W @ yi)
res_w = yi - X @ b_wls
se_wls_fixed = np.sqrt(np.diag(np.linalg.inv(X.T @ W @ X)))                       # sampling variances taken as known
se_wls_lm = se_wls_fixed * np.sqrt(np.sum(res_w**2 / vi) / (len(yi) - 2))         # what weighted lm() reports
fit_fe_mod = mf.rma_uni(yi, vi, mods=ablat, method="FE")
```

### Julia

```julia
# Frequently asked questions: six short computations (13 BCG trials plus small invented tables)
using Metafor, Metadat, LinearAlgebra

bcg = Metadat.dat_bcg()
dat = escalc("RR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg)   # log risk ratios
yi, vi, ablat = dat.yi, dat.vi, Float64.(bcg.ablat)

# Q: how are I2 and H2 computed?  Estimate tau2, then relate it to a typical sampling variance
fit = rma_uni(yi, vi; method = "REML")
wi = 1 ./ vi
vt = (fit.k - 1) / (sum(wi) - sum(wi .^ 2) / sum(wi))          # "typical" within-study variance
I2_hand = 100 * fit.tau2 / (fit.tau2 + vt)
H2_hand = (fit.tau2 + vt) / vt
fit_dl = rma_uni(yi, vi; method = "DL")                          # with DL, I2 equals the Q-based formula
I2_q = 100 * (fit_dl.QE - (fit_dl.k - 1)) / fit_dl.QE

# Q: what does R2 mean for a model with a moderator?
fit_mod = rma_uni(yi, vi; mods = reshape(ablat, :, 1), method = "REML")

# Q: what is the prediction interval?  Default form versus the Knapp-Hartung form
p_def = predict(fit)
fit_kh = rma_uni(yi, vi; method = "REML", test = "knha")
p_kh = predict(fit_kh)

# Q: what is the Freeman-Tukey transformation?  (invented counts)
xi = [3, 8, 0, 12, 5, 20.0]; ni = [40, 55, 30, 60, 45, 90.0]
ti = [120, 200, 95, 310, 150, 420.0]
d_pft = escalc("PFT"; xi = xi, ni = ni)
d_irft = escalc("IRFT"; xi = xi, ti = ti)

# Q: why does Mantel-Haenszel differ between programs?  Zero cells are handled by add / to / drop00
ai = [0, 2, 5, 3, 0, 4.0]; bi = [20, 18, 25, 30, 22, 40.0]
ci = [2, 4, 8, 6, 0, 9.0]; di = [18, 16, 22, 24, 20, 31.0]
mh_def = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR")
mh_noadd = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", add = 0, to = "none", drop00 = true)
mh_all = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", add = 0.5, to = "all", drop00 = false)

# Q: why not use a weighted lm() instead of rma()?  Same point estimate, different standard error
d_fe = rma_uni(yi, vi; method = "FE")
X = hcat(ones(length(yi)), ablat); W = Diagonal(1 ./ vi)
b_wls = (X' * W * X) \ (X' * W * yi)
res_w = yi - X * b_wls
se_wls_fixed = sqrt.(diag(inv(X' * W * X)))                                      # sampling variances taken as known
se_wls_lm = se_wls_fixed * sqrt(sum(res_w .^ 2 ./ vi) / (length(yi) - 2))        # what weighted lm() reports
fit_fe_mod = rma_uni(yi, vi; mods = reshape(ablat, :, 1), method = "FE")
```

These snippets run on their own once the packages are installed (R: metafor and metadat; Python: metafor and the companion metadat package; Julia: Metafor and Metadat).
The scripts `faq.R`, `faq.py` and `faq.jl` run them and write the numbers to the results files. Two of the calls warn that some tables have no events in either arm (the double-zero table
of the Mantel-Haenszel example); that is expected and is explained below.

## Results

### I squared and H squared

`I2` and `H2` are not defined by the Q test. They compare the estimated amount of heterogeneity, tau squared, with a typical sampling variance of one study: I squared is the share
tau squared / (tau squared + typical variance), and H squared is (tau squared + typical variance) / typical variance. The typical variance is computed from the weights, as in the first block of the snippet.
With the DL estimator the share equals the familiar Q-based quantity (Q - df) / Q, which is why textbook formulas and the output of a REML fit agree only when the estimator is DL. Here the REML fit
gives I squared of 92.22 percent and H squared of 12.86; the DL fit gives 92.12 percent.

| I squared and H squared (13 BCG trials, log risk ratio) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau squared (REML) | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| Typical sampling variance | 0.0264212 | 0.0264212 | 0.0264212 | 3.5e-17 | ok |
| I squared, from the fit (percent) | 92.2214 | 92.2214 | 92.2214 | 2.8e-14 | ok |
| I squared, by hand (percent) | 92.2214 | 92.2214 | 92.2214 | 4.3e-14 | ok |
| H squared, from the fit | 12.8558 | 12.8558 | 12.8558 | 4.3e-14 | ok |
| H squared, by hand | 12.8558 | 12.8558 | 12.8558 | 4.1e-14 | ok |
| I squared, DL estimator (percent) | 92.1173 | 92.1173 | 92.1173 | 5.7e-14 | ok |
| I squared from Q, (Q - df) / Q (percent) | 92.1173 | 92.1173 | 92.1173 | 5.7e-14 | ok |

### R squared

R squared in a mixed-effects meta-regression is the share of the heterogeneity (tau squared) that the moderators explain, compared with the model without moderators: 1 minus the ratio of the two values of tau squared,
truncated at 0. Here latitude brings tau squared from 0.3132 to 0.0764, an R squared of 75.6 percent. It is a rough descriptive number: with 13 studies it is imprecise, it compares two models fitted with the
same estimator, and it does not say that the moderator causes the reduction.

| R squared for the latitude moderator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| R squared (percent) | 75.6245 | 75.6245 | 75.6245 | 1.4e-14 | ok |
| tau squared with latitude | 0.0763547 | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| tau squared without moderator | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |

### Prediction intervals

The confidence interval describes where the average effect lies. The prediction interval describes where the effect of a new study from the same population would lie, so it also includes tau squared.
The default interval adds tau squared to the variance of the estimate and uses a normal reference distribution. With `test = "knha"` the Knapp-Hartung adjustment is used, which uses a t distribution and rescales the variance
of the estimate, and `predict` then gives a wider interval. For the BCG data the default prediction interval runs from -1.867 to 0.438 and the Knapp-Hartung one from -1.996 to 0.567
(log risk ratios; the interval includes 0, even though the confidence interval of the average effect does not).

| Prediction interval, default and Knapp-Hartung form | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate | -0.714532 | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Confidence interval, lower | -1.0669 | -1.0669 | -1.0669 | 3.8e-15 | ok |
| Confidence interval, upper | -0.362167 | -0.362167 | -0.362167 | 1.3e-15 | ok |
| Prediction interval, lower | -1.86669 | -1.86669 | -1.86669 | 2.0e-15 | ok |
| Prediction interval, upper | 0.437628 | 0.437628 | 0.437628 | 2.6e-15 | ok |
| Knapp-Hartung confidence interval, lower | -1.10844 | -1.10844 | -1.10844 | 6.9e-13 | ok |
| Knapp-Hartung confidence interval, upper | -0.320621 | -0.320621 | -0.320621 | 6.9e-13 | ok |
| Knapp-Hartung prediction interval, lower | -1.99602 | -1.99602 | -1.99602 | 2.2e-12 | ok |
| Knapp-Hartung prediction interval, upper | 0.566952 | 0.566952 | 0.566952 | 2.2e-12 | ok |

### Freeman-Tukey transformation

For a count `xi` out of `ni`, the double-arcsine (Freeman-Tukey) transformation of a proportion averages the arcsine square roots of `xi / (ni + 1)` and `(xi + 1) / (ni + 1)`, and its sampling variance is 1 / (4 ni + 2), so
that the variance depends on the sample size but not on the unknown proportion. The version for rates uses the square roots of `xi / ti` and `(xi + 1) / ti`, with sampling variance 1 / (4 ti). These transformations allow
studies with 0 events, which the plain logit or log cannot handle without a correction. Results are on the transformed scale, so they need back-transformation before they are reported as a proportion or a rate.
The counts here are invented. The row for study 3 has 0 events and still gives a finite effect size. In the last row of the table, the difference column is the largest difference over all six studies, not only the study shown.

| Freeman-Tukey transformations (6 invented counts) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Proportion, effect size, study 1 (3 of 40) | 0.295788 | 0.295788 | 0.295788 | 3.9e-16 | ok |
| Proportion, effect size, study 3 (0 of 30) | 0.0902926 | 0.0902926 | 0.0902926 | 3.9e-16 | ok |
| Proportion, sampling variance, study 1 | 0.00617284 | 0.00617284 | 0.00617284 | 5.2e-18 | ok |
| Rate, effect size, study 1 (3 events, 120 person-time) | 0.170344 | 0.170344 | 0.170344 | 4.7e-16 | ok |
| Rate, effect size, study 6 (20 events, 420 person-time) | 0.220912 | 0.220912 | 0.220912 | 4.7e-16 | ok |
| Rate, sampling variance, study 1 | 0.00208333 | 0.00208333 | 0.00208333 | 3.5e-18 | ok |

### Mantel-Haenszel and zero cells

The Mantel-Haenszel estimate of an odds ratio is a ratio of two sums over tables, so a table with a zero cell does not break it, and for these tables the estimate and its standard error do not depend on the continuity correction.
What does depend on the correction is anything that works on each table separately, such as the Q statistic for heterogeneity. Programs differ in the default for zero cells (whether half a unit is added, to which cells,
and whether tables with no events in either group are dropped), so two programs can give the same pooled estimate but different heterogeneity statistics. In metafor the settings are `add`, `to` and `drop00`. In this example the default log odds ratio is
-0.9273 with standard error 0.3541 under all three settings, while Q is 0.5722 by default, 0.3261 with no correction and 0.8648 when half a unit is added to every cell.

| Mantel-Haenszel, odds ratio, 6 invented 2 x 2 tables with zero cells | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Default (add 1/2 to zero tables), log odds ratio | -0.927291 | -0.927291 | -0.927291 | 1.1e-16 | ok |
| Default, standard error | 0.354135 | 0.354135 | 0.354135 | 1.7e-16 | ok |
| Default, Q statistic | 0.572204 | 0.572204 | 0.572204 | 3.3e-16 | ok |
| No correction, drop double-zero tables: Q statistic | 0.326117 | 0.326117 | 0.326117 | 3.3e-16 | ok |
| Add 1/2 to all cells of every table: Q statistic | 0.864767 | 0.864767 | 0.864767 | 0 | ok |
| No correction: log odds ratio | -0.927291 | -0.927291 | -0.927291 | 1.1e-16 | ok |
| Add 1/2 to all cells: log odds ratio | -0.927291 | -0.927291 | -0.927291 | 1.1e-16 | ok |

### Weighted regression is not the same as rma()

A weighted least squares fit with weights 1 / vi gives the same coefficients as the fixed-effect meta-regression. The standard errors differ, because an ordinary weighted `lm()` estimates a residual variance from the data and multiplies the covariance
matrix by it, whereas a meta-analysis treats the sampling variances as known. In the snippet the slope of latitude is -0.02924 in both; its standard error is 0.00265 when the variances are treated as known (the value of `rma`) and
0.00443 the way `lm()` would report it, 1.67 times larger because the data are more variable than the sampling variances alone would imply. A random-effects model (the default of `rma`) handles that
extra variation with tau squared instead of rescaling. The Python and Julia numbers are computed with plain matrix algebra, so they do not depend on a regression package.

| Weighted regression by hand against rma() with moderator latitude (fixed-effect) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.343565 | 0.343565 | 0.343565 | 5.6e-16 | ok |
| Slope of latitude | -0.0292369 | -0.0292369 | -0.0292369 | 5.6e-16 | ok |
| Standard error of the slope, sampling variances known | 0.00265243 | 0.00265243 | 0.00265243 | 2.8e-17 | ok |
| Standard error of the slope, as weighted lm() reports it | 0.00443354 | 0.00443354 | 0.00443354 | 4.7e-16 | ok |
| Standard error of the intercept, as weighted lm() reports it | 0.135473 | 0.135473 | 0.135473 | 4.7e-16 | ok |
| Slope from rma(), fixed-effect | -0.0292369 | -0.0292369 | -0.0292369 | 6.7e-16 | ok |
| Standard error of the slope from rma(), fixed-effect | 0.00265243 | 0.00265243 | 0.00265243 | 2.8e-17 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 41 quantities (the last Freeman-Tukey row stands for 24 values). The largest absolute difference from R is 2.2e-12;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder.

## Not yet available

No option that these examples need is missing from the Python or Julia copy. The R-only part of the original discussion, using `lme()` and `lmer()` for meta-analytic models, is not repeated here, because the models
those functions fit are reached in Python and Julia through `rma.mv` (see the tips on comparing `rma` with linear mixed-effects functions).

---

Inspired by the Frequently Asked Questions page of the metafor project; see the [original](https://www.metafor-project.org/doku.php/faq) for the R version.
