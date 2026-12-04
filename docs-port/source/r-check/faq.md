# Numbers checked against R: Frequently asked questions

```{raw} html
<p class="crumb"><a href="index.html">R checks</a> / Frequently asked questions</p>
```

This page is for readers who want to see how closely the numbers of [Frequently asked questions](../faq.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Frequently asked questions](../faq.md)

```{raw} html
<p class="count-line" data-n="31" data-big="2.2e-12" data-bad="0"><strong>Values listed on this page: 31</strong> (Python beside R, in the tables below). Largest difference 2.2e-12; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### I squared and H squared

| I squared and H squared (13 BCG trials, log risk ratio) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau squared (REML) | 0.313243 | 0.313243 | 1.7e-16 | ok |
| Typical sampling variance | 0.0264212 | 0.0264212 | 3.1e-17 | ok |
| I squared, from the fit (percent) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| I squared, by hand (percent) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| H squared, from the fit | 12.8558 | 12.8558 | 3.7e-14 | ok |
| H squared, by hand | 12.8558 | 12.8558 | 3.7e-14 | ok |
| I squared, DL estimator (percent) | 92.1173 | 92.1173 | 4.3e-14 | ok |
| I squared from Q, (Q - df) / Q (percent) | 92.1173 | 92.1173 | 4.3e-14 | ok |

### R squared

| R squared for the latitude moderator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| R squared (percent) | 75.6245 | 75.6245 | 1.4e-14 | ok |
| tau squared with latitude | 0.0763547 | 0.0763547 | 1.4e-17 | ok |
| tau squared without moderator | 0.313243 | 0.313243 | 1.7e-16 | ok |

### Prediction intervals

| Prediction interval, default and Knapp-Hartung form | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled estimate | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Confidence interval, lower | -1.0669 | -1.0669 | 2.9e-15 | ok |
| Confidence interval, upper | -0.362167 | -0.362167 | 5.0e-16 | ok |
| Prediction interval, lower | -1.86669 | -1.86669 | 1.1e-15 | ok |
| Prediction interval, upper | 0.437628 | 0.437628 | 4.4e-16 | ok |
| Knapp-Hartung confidence interval, lower | -1.10844 | -1.10844 | 6.9e-13 | ok |
| Knapp-Hartung confidence interval, upper | -0.320621 | -0.320621 | 6.9e-13 | ok |
| Knapp-Hartung prediction interval, lower | -1.99602 | -1.99602 | 2.2e-12 | ok |
| Knapp-Hartung prediction interval, upper | 0.566952 | 0.566952 | 2.2e-12 | ok |

### Freeman-Tukey transformation

| Freeman-Tukey transformations (6 invented counts) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Proportion, effect size, study 1 (3 of 40) | 0.295788 | 0.295788 | 3.9e-16 | ok |
| Proportion, effect size, study 3 (0 of 30) | 0.0902926 | 0.0902926 | ≤ 3.9e-16 | ok |
| Proportion, sampling variance, study 1 | 0.00617284 | 0.00617284 | ≤ 5.2e-18 | ok |
| Rate, effect size, study 1 (3 events, 120 person-time) | 0.170344 | 0.170344 | ≤ 4.7e-16 | ok |
| Rate, effect size, study 6 (20 events, 420 person-time) | 0.220912 | 0.220912 | ≤ 4.7e-16 | ok |
| Rate, sampling variance, study 1 | 0.00208333 | 0.00208333 | 3.5e-18 | ok |

### Mantel-Haenszel and zero cells

| Mantel-Haenszel, odds ratio, 6 invented 2 x 2 tables with zero cells | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Default (add 1/2 to zero tables), log odds ratio | -0.927291 | -0.927291 | 1.1e-16 | ok |
| Default, standard error | 0.354135 | 0.354135 | 1.7e-16 | ok |
| Default, Q statistic | 0.572204 | 0.572204 | 3.3e-16 | ok |
| No correction, drop double-zero tables: Q statistic | 0.326117 | 0.326117 | 3.3e-16 | ok |
| Add 1/2 to all cells of every table: Q statistic | 0.864767 | 0.864767 | 0 | ok |
| No correction: log odds ratio | -0.927291 | -0.927291 | 1.1e-16 | ok |
| Add 1/2 to all cells: log odds ratio | -0.927291 | -0.927291 | 1.1e-16 | ok |

### Weighted regression is not the same as rma()

| Weighted regression by hand against rma() with moderator latitude (fixed-effect) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.343565 | 0.343565 | 5.6e-16 | ok |
| Slope of latitude | -0.0292369 | -0.0292369 | ≤ 5.6e-16 | ok |
| Standard error of the slope, sampling variances known | 0.00265243 | 0.00265243 | ≤ 2.8e-17 | ok |
| Standard error of the slope, as weighted lm() reports it | 0.00443354 | 0.00443354 | ≤ 4.7e-16 | ok |
| Standard error of the intercept, as weighted lm() reports it | 0.135473 | 0.135473 | 4.4e-16 | ok |
| Slope from rma(), fixed-effect | -0.0292369 | -0.0292369 | ≤ 6.7e-16 | ok |
| Standard error of the slope from rma(), fixed-effect | 0.00265243 | 0.00265243 | ≤ 2.8e-17 | ok |

## Summary of the check

*About the counts.* The tables on this page list 31 values. The text below may count saved quantities that are not all listed in a table (it names 24, 41), so its numbers can differ from the 31 listed here.

The tables above set the R 5.3-4 value beside the Python value for 41 quantities (the last Freeman-Tukey row stands for 24 values). The largest absolute difference from R is 2.2e-12;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
