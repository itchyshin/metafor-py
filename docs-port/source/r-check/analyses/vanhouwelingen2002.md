# Numbers checked against R: From one effect size per trial to a bivariate model of the two arms

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / From one effect size per trial to a bivariate model of the two arms</p>
```

This page is for readers who want to see how closely the numbers of [From one effect size per trial to a bivariate model of the two arms](../../analyses/vanhouwelingen2002.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: From one effect size per trial to a bivariate model of the two arms](../../analyses/vanhouwelingen2002.md)

```{raw} html
<p class="count-line" data-n="62" data-big="5.2e-07" data-bad="0"><strong>Values listed on this page: 62</strong> (Python beside R, in the tables below). Largest difference 5.2e-07; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# From a univariate to a bivariate random-effects model (13 BCG vaccine trials)
library(metafor)

## Part 1: log odds ratios
dat <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994)
ee <- rma(yi, vi, data = dat, method = "EE")   # equal effects
ml <- rma(yi, vi, data = dat, method = "ML")   # random effects, maximum likelihood
ci_tau2 <- confint(ml, type = "PL")            # profile likelihood interval for tau^2
pred <- predict(ml, transf = exp)              # pooled odds ratio with prediction interval

## Part 2: the two arms as a bivariate outcome
long <- to.long(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994)
long$arm <- ifelse(long$group == 1, "vaccinated", "control")
long <- escalc(measure = "PLO", xi = out1, mi = out2, data = long)             # log odds of tuberculosis per arm
biv <- rma.mv(yi, vi, mods = ~ 0 + arm, random = ~ arm | study, struct = "UN", data = long, method = "ML")

# Regression of the vaccinated-arm log odds on the control-arm log odds, from the estimated covariance matrix
line <- matreg(y = 2, x = 1, R = biv$G, cov = TRUE, means = coef(biv), n = biv$g.levels.comb.k)

# Difference between the arms (the pooled log odds ratio implied by the bivariate model)
arm_diff <- predict(biv, newmods = c(-1, 1))

## Part 3: latitude as a moderator
reg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML")
reg_knha <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML", test = "knha")
biv_reg <- rma.mv(yi, vi, mods = ~ 0 + arm + arm:ablat, random = ~ arm | study, struct = "UN", data = long, method = "ML")

## Part 4: the same idea with binomial likelihoods (random study intercepts, random treatment effect)
glmm <- rma.glmm(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994, model = "UM.RS", nAGQ = 1)
```

## Python beside R

### Univariate models for the log odds ratio

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Equal effects: estimate | -0.436139 | -0.436139 | 1.1e-16 | ok |
| Equal effects: standard error | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| Random effects (ML): estimate | -0.741967 | -0.741967 | 6.7e-16 | ok |
| Random effects (ML): standard error | 0.177953 | 0.177953 | 2.5e-16 | ok |
| Random effects (ML): CI lower | -1.09075 | -1.09075 | 1.3e-15 | ok |
| Random effects (ML): CI upper | -0.393185 | -0.393185 | 8.9e-16 | ok |
| tau^2 (ML) | 0.302457 | 0.302457 | 1.1e-16 | ok |
| tau^2: profile likelihood CI lower | 0.115103 | 0.115103 | 3.3e-16 | ok |
| tau^2: profile likelihood CI upper | 0.893707 | 0.893707 | 7.8e-16 | ok |
| Log-likelihood (ML) | -13.0728 | -13.0728 | 4.1e-14 | ok |
| Q statistic | 163.165 | 163.165 | 2.0e-13 | ok |
| Pooled odds ratio | 0.476176 | 0.476176 | 1.1e-16 | ok |
| Odds ratio: CI lower | 0.335965 | 0.335965 | 3.3e-16 | ok |
| Odds ratio: CI upper | 0.674904 | 0.674904 | 5.6e-16 | ok |
| Odds ratio: prediction interval lower | 0.153371 | 0.153371 | 2.8e-17 | ok |
| Odds ratio: prediction interval upper | 1.4784 | 1.4784 | 6.7e-16 | ok |

### Bivariate model for the two arms

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean log odds, control arm: estimate | -4.09597 | -4.09597 | 4.8e-12 | ok |
| Mean log odds, control arm: standard error | 0.434698 | 0.434698 | 2.0e-10 | ok |
| Mean log odds, vaccinated arm: estimate | -4.83374 | -4.83374 | 9.9e-12 | ok |
| Mean log odds, vaccinated arm: standard error | 0.339617 | 0.339617 | 1.8e-10 | ok |
| Between-trial variance, control arm | 2.40733 | 2.40733 | 2.3e-09 | ok |
| Between-trial variance, vaccinated arm | 1.43137 | 1.43137 | 1.5e-09 | ok |
| Between-trial correlation of the two arms | 0.946691 | 0.946691 | 6.1e-11 | ok |
| Log-likelihood | -33.0879 | -33.0879 | 7.1e-15 | ok |
| Difference of the two means (log odds ratio) | -0.737769 | -0.737769 | 1.5e-11 | ok |
| Difference: standard error | 0.179739 | 0.179739 | 9.3e-12 | ok |
| Difference: CI lower | -1.09005 | -1.09005 | 3.5e-12 | ok |
| Difference: CI upper | -0.385488 | -0.385488 | 3.3e-11 | ok |

### Regression of the vaccinated arm on the control arm

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | -1.84373 | -1.84373 | 3.9e-10 | ok |
| Intercept: standard error | 0.326458 | 0.326458 | 1.4e-10 | ok |
| Slope | 0.729989 | 0.729989 | 9.1e-11 | ok |
| Slope: standard error | 0.0748962 | 0.0748962 | 3.7e-11 | ok |
| Slope: CI lower | 0.565144 | 0.565144 | 1.7e-10 | ok |
| Slope: CI upper | 0.894834 | 0.894834 | 9.6e-12 | ok |

### Latitude in the univariate model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.370954 | 0.370954 | 5.0e-16 | ok |
| Slope per degree | -0.0327207 | -0.0327207 | 6.9e-18 | ok |
| Intercept: standard error (z test) | 0.1061 | 0.1061 | 3.9e-16 | ok |
| Slope: standard error (z test) | 0.00337471 | 0.00337471 | 8.7e-19 | ok |
| Slope: p value (z test) | 3.13967e-22 | 3.13967e-22 | 1.3e-35 | ok |
| Intercept: standard error (Knapp-Hartung) | 0.154164 | 0.154164 | 1.7e-16 | ok |
| Slope: standard error (Knapp-Hartung) | 0.00490349 | 0.00490349 | 4.3e-18 | ok |
| Slope: p value (Knapp-Hartung) | 3.50121e-05 | 3.50121e-05 | 1.6e-19 | ok |
| Residual tau^2 (ML) | 0.00402531 | 0.00402531 | 2.6e-17 | ok |
| Log-likelihood | -6.96343 | -6.96343 | 4.4e-15 | ok |

### Latitude in the bivariate model

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept, control arm: estimate | -6.50866 | -6.50866 | 7.4e-11 | ok |
| Intercept, control arm: standard error | 0.793564 | 0.793564 | 2.1e-09 | ok |
| Intercept, vaccinated arm: estimate | -6.11712 | -6.11712 | 7.9e-11 | ok |
| Intercept, vaccinated arm: standard error | 0.809043 | 0.809043 | 2.1e-09 | ok |
| Slope per degree, control arm: estimate | 0.0724632 | 0.0724632 | 1.3e-12 | ok |
| Slope per degree, control arm: standard error | 0.0219207 | 0.0219207 | 5.7e-11 | ok |
| Slope per degree, vaccinated arm: estimate | 0.0391337 | 0.0391337 | 1.2e-12 | ok |
| Slope per degree, vaccinated arm: standard error | 0.0223996 | 0.0223996 | 5.9e-11 | ok |
| Between-trial variance, control arm | 1.18192 | 1.18192 | 6.3e-09 | ok |
| Between-trial variance, vaccinated arm | 1.22618 | 1.22618 | 6.6e-09 | ok |
| Between-trial correlation of the two arms | 1 | 1 | 0 | ok |
| Log-likelihood | -26.7264 | -26.7264 | 6.0e-14 | ok |

### Binomial likelihood

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate (log odds ratio) | -0.761584 | -0.761584 | 2.2e-09 | ok |
| Standard error | 0.181465 | 0.181465 | 2.6e-07 | ok |
| CI lower | -1.11725 | -1.11725 | 5.2e-07 | ok |
| CI upper | -0.40592 | -0.40592 | 5.1e-07 | ok |
| tau^2 | 0.319835 | 0.319835 | 1.3e-08 | ok |
| Log-likelihood | -126.296 | -126.296 | 2.2e-11 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R: L'Abbe plot of the two arms](../../analyses/vanhouwelingen2002_files/fig_labbe_r.png)

![R: log odds ratio against latitude](../../analyses/vanhouwelingen2002_files/fig_regplot_r.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 62 quantities. 62 of them agree with R to within 1e-6. The largest difference is 8.0e-07.

The models fitted by a numerical optimiser (the two `rma.mv` models and the `rma.glmm` model) agree a little less tightly
than the closed-form quantities, but all stay within the 1e-6 check for these data. In the bivariate model with latitude the
estimated correlation sits on the boundary at 1 in R and in Python.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
