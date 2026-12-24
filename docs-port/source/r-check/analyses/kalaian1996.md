# Numbers checked against R: Two outcomes per study with missing outcomes: coaching for the SAT

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Two outcomes per study with missing outcomes: coaching for the SAT</p>
```

This page is for readers who want to see how closely the numbers of [Two outcomes per study with missing outcomes: coaching for the SAT](../../analyses/kalaian1996.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Two outcomes per study with missing outcomes: coaching for the SAT](../../analyses/kalaian1996.md)

```{raw} html
<p class="count-line" data-n="132" data-big="1.2e-08" data-bad="0"><strong>Values listed on this page: 132</strong> (Python beside R, in the tables below). Largest difference 1.2e-08; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Two outcomes per study, some studies with only one: coaching for the SAT
library(metafor)
library(metadat)

dat <- dat.kalaian1996                       # one row per study and outcome ("verbal" or "math")
table(table(dat$study))                      # how many studies report one outcome, how many report both

# Sampling covariance matrix: verbal and math scores of the same students correlate about 0.66
V <- vcalc(vi, cluster = study, type = outcome, data = dat, rho = 0.66)

# Bivariate random-effects model: one mean per outcome, unstructured covariance of the true effects
res <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | study, struct = "UN", data = dat)

# Is the coaching effect the same for the two outcomes? (coefficients are ordered math, verbal)
con <- anova(res, X = c(1, -1))

# Does the effect grow with the hours of coaching? Log hours, centred at 20 hours, separately for each outcome
dat$lhrs <- log(dat$hrs / 20)
res_h <- rma.mv(yi, V, mods = ~ 0 + outcome + outcome:lhrs, random = ~ outcome | study, struct = "UN", data = dat)
slopes <- anova(res_h, btt = 3:4)

# Expected effect after 10, 20 and 40 hours of coaching (rows: math 10, 20, 40, then verbal 10, 20, 40)
h <- log(c(10, 20, 40) / 20)
newX <- rbind(cbind(1, 0, h, 0), cbind(0, 1, 0, h))
pr <- predict(res_h, newmods = newX, tau2.levels = rep(c("math", "verbal"), each = 3))   # the levels pick the variance for the prediction interval

# How much do the results depend on the assumed correlation of 0.66?
sens <- lapply(c(0.3, 0.66, 0.9), function(r) {
   Vr <- vcalc(vi, cluster = study, type = outcome, data = dat, rho = r)
   rma.mv(yi, Vr, mods = ~ 0 + outcome, random = ~ outcome | study, struct = "UN", data = dat)
})

# The estimated correlation of the true effects sits at -1 (see the text): compare with a model that fixes it at 0
res_r0 <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | study, struct = "UN", rho = 0, data = dat)
lrt <- anova(res, res_r0)
```

## Python beside R

### Sampling covariance matrix V (67 x 67)

| Sampling covariance matrix V (67 x 67) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Sum of the diagonal | 5.4236 | 5.4236 | 8.9e-16 | ok |
| Sum of all elements | 7.37082 | 7.37082 | 0 | ok |
| Number of non-zero covariances (pairs) | 20 | 20 | 0 | ok |
| Studies with one outcome | 27 | 27 | 0 | ok |
| Studies with both outcomes | 20 | 20 | 0 | ok |

### Bivariate model, rho = 0.66 in V

| Bivariate model, rho = 0.66 in V | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Math: estimate | 0.13787 | 0.13787 | 7.5e-12 | ok |
| Math: standard error | 0.0433787 | 0.0433787 | 6.8e-11 | ok |
| Math: z value | 3.17829 | 3.17829 | 5.1e-09 | ok |
| Math: p value | 0.00148148 | 0.00148148 | 2.6e-11 | ok |
| Math: CI lower | 0.0528492 | 0.0528492 | 1.4e-10 | ok |
| Math: CI upper | 0.222891 | 0.222891 | 1.2e-10 | ok |
| Verbal: estimate | 0.116758 | 0.116758 | 3.9e-12 | ok |
| Verbal: standard error | 0.0337425 | 0.0337425 | 6.7e-13 | ok |
| Verbal: z value | 3.46025 | 3.46025 | 1.8e-10 | ok |
| Verbal: p value | 0.000539669 | 0.000539669 | 3.7e-13 | ok |
| Verbal: CI lower | 0.0506235 | 0.0506235 | 5.2e-12 | ok |
| Verbal: CI upper | 0.182892 | 0.182892 | 2.5e-12 | ok |
| tau2, math | 0.012154 | 0.012154 | 1.1e-10 | ok |
| tau2, verbal | 0.00257414 | 0.00257414 | 1.2e-12 | ok |
| rho (correlation of the true effects) | -1 | -1 | 5.9e-15 | ok |
| QE | 72.163 | 72.163 | 2.8e-14 | ok |
| p value of QE | 0.253174 | 0.253174 | 0 | ok |
| QM | 18.1285 | 18.1285 | 1.2e-08 | ok |
| p value of QM | 0.00011573 | 0.00011573 | 6.9e-13 | ok |
| Log-likelihood (REML) | 5.83954 | 5.83954 | 1.7e-13 | ok |
| AIC | -1.67907 | -1.67907 | 3.3e-13 | ok |

### Math minus verbal (anova with X = [1, -1])

| Math minus verbal (anova with X = [1, -1]) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Difference | 0.0211123 | 0.0211123 | 1.1e-11 | ok |
| Standard error | 0.0487792 | 0.0487792 | 7.6e-11 | ok |
| z value | 0.432815 | 0.432815 | 9.1e-10 | ok |
| p value | 0.665149 | 0.665149 | 6.6e-10 | ok |
| QM | 0.187328 | 0.187328 | 7.8e-10 | ok |

### Model with log hours (65 rows)

| Model with log hours (65 rows) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Math at 20 hours: estimate | 0.174158 | 0.174158 | 1.1e-10 | ok |
| Math at 20 hours: standard error | 0.0484639 | 0.0484639 | 6.9e-11 | ok |
| Math at 20 hours: z value | 3.59355 | 3.59355 | 2.9e-09 | ok |
| Math at 20 hours: p value | 0.000326201 | 0.000326201 | 3.7e-12 | ok |
| Math at 20 hours: CI lower | 0.0791701 | 0.0791701 | 3.0e-11 | ok |
| Math at 20 hours: CI upper | 0.269145 | 0.269145 | 2.4e-10 | ok |
| Verbal at 20 hours: estimate | 0.130722 | 0.130722 | 2.0e-11 | ok |
| Verbal at 20 hours: standard error | 0.0349958 | 0.0349958 | 8.0e-12 | ok |
| Verbal at 20 hours: z value | 3.73537 | 3.73537 | 1.4e-09 | ok |
| Verbal at 20 hours: p value | 0.000187437 | 0.000187437 | 1.1e-12 | ok |
| Verbal at 20 hours: CI lower | 0.0621319 | 0.0621319 | 3.6e-11 | ok |
| Verbal at 20 hours: CI upper | 0.199313 | 0.199313 | 4.4e-12 | ok |
| Math slope: estimate | 0.16942 | 0.16942 | 1.5e-10 | ok |
| Math slope: standard error | 0.0725434 | 0.0725434 | 7.7e-11 | ok |
| Math slope: z value | 2.33542 | 2.33542 | 4.2e-10 | ok |
| Math slope: p value | 0.0195213 | 0.0195213 | 2.2e-11 | ok |
| Math slope: CI lower | 0.0272372 | 0.0272372 | 1.3e-12 | ok |
| Math slope: CI upper | 0.311602 | 0.311602 | 3.0e-10 | ok |
| Verbal slope: estimate | 0.0489989 | 0.0489989 | 5.2e-11 | ok |
| Verbal slope: standard error | 0.0458727 | 0.0458727 | 9.1e-12 | ok |
| Verbal slope: z value | 1.06815 | 1.06815 | 1.3e-09 | ok |
| Verbal slope: p value | 0.285454 | 0.285454 | 6.0e-10 | ok |
| Verbal slope: CI lower | -0.04091 | -0.04091 | 6.9e-11 | ok |
| Verbal slope: CI upper | 0.138908 | 0.138908 | 3.4e-11 | ok |
| tau2, math | 0.015217 | 0.015217 | 1.0e-10 | ok |
| tau2, verbal | 0.00139313 | 0.00139313 | 9.3e-12 | ok |
| rho (correlation of the true effects) | -1 | -1 | 6.4e-15 | ok |
| QE | 67.9575 | 67.9575 | 0 | ok |
| p value of QE | 0.252295 | 0.252295 | 6.1e-16 | ok |
| QM | 23.6459 | 23.6459 | 9.5e-09 | ok |
| p value of QM | 9.40486e-05 | 9.40486e-05 | 4.1e-13 | ok |
| Log-likelihood (REML) | 6.24242 | 6.24242 | 1.8e-14 | ok |
| AIC | 1.51516 | 1.51516 | 4.5e-14 | ok |
| QM for the two slopes (anova, btt = 3:4) | 5.79151 | 5.79151 | 1.1e-10 | ok |
| p value for the two slopes | 0.0552573 | 0.0552573 | 3.2e-12 | ok |

### Predicted effect by hours of coaching

| Predicted effect by hours of coaching | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Math, 10 hours: prediction | 0.0567249 | 0.0567249 | 1.8e-12 | ok |
| Math, 10 hours: CI lower | -0.0567812 | -0.0567812 | 9.0e-11 | ok |
| Math, 10 hours: CI upper | 0.170231 | 0.170231 | 9.4e-11 | ok |
| Math, 10 hours: prediction interval lower | -0.210369 | -0.210369 | 7.6e-10 | ok |
| Math, 10 hours: prediction interval upper | 0.323818 | 0.323818 | 7.7e-10 | ok |
| Math, 20 hours: prediction | 0.174158 | 0.174158 | 1.1e-10 | ok |
| Math, 20 hours: CI lower | 0.0791701 | 0.0791701 | 3.0e-11 | ok |
| Math, 20 hours: CI upper | 0.269145 | 0.269145 | 2.4e-10 | ok |
| Math, 20 hours: prediction interval lower | -0.0856075 | -0.0856075 | 6.9e-10 | ok |
| Math, 20 hours: prediction interval upper | 0.433923 | 0.433923 | 9.0e-10 | ok |
| Math, 40 hours: prediction | 0.29159 | 0.29159 | 2.1e-10 | ok |
| Math, 40 hours: CI lower | 0.134787 | 0.134787 | 1.9e-11 | ok |
| Math, 40 hours: CI upper | 0.448393 | 0.448393 | 4.4e-10 | ok |
| Math, 40 hours: prediction interval lower | 0.00341945 | 0.00341945 | 5.9e-10 | ok |
| Math, 40 hours: prediction interval upper | 0.579761 | 0.579761 | 1.0e-09 | ok |
| Verbal, 10 hours: prediction | 0.096759 | 0.096759 | 1.6e-11 | ok |
| Verbal, 10 hours: CI lower | 0.0189687 | 0.0189687 | 5.1e-12 | ok |
| Verbal, 10 hours: CI upper | 0.174549 | 0.174549 | 2.6e-11 | ok |
| Verbal, 10 hours: prediction interval lower | -0.0100256 | -0.0100256 | 1.6e-10 | ok |
| Verbal, 10 hours: prediction interval upper | 0.203544 | 0.203544 | 1.9e-10 | ok |
| Verbal, 20 hours: prediction | 0.130722 | 0.130722 | 2.0e-11 | ok |
| Verbal, 20 hours: CI lower | 0.0621319 | 0.0621319 | 3.6e-11 | ok |
| Verbal, 20 hours: CI upper | 0.199313 | 0.199313 | 4.4e-12 | ok |
| Verbal, 20 hours: prediction interval lower | 0.0304414 | 0.0304414 | 2.1e-10 | ok |
| Verbal, 20 hours: prediction interval upper | 0.231004 | 0.231004 | 1.7e-10 | ok |
| Verbal, 40 hours: prediction | 0.164686 | 0.164686 | 5.6e-11 | ok |
| Verbal, 40 hours: CI lower | 0.059208 | 0.059208 | 8.3e-11 | ok |
| Verbal, 40 hours: CI upper | 0.270164 | 0.270164 | 2.9e-11 | ok |
| Verbal, 40 hours: prediction interval lower | 0.0363223 | 0.0363223 | 2.2e-10 | ok |
| Verbal, 40 hours: prediction interval upper | 0.293049 | 0.293049 | 1.1e-10 | ok |

### Correlation of the true effects fixed at 0

| Correlation of the true effects fixed at 0 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Math: estimate | 0.13973 | 0.13973 | 2.9e-12 | ok |
| Math: standard error | 0.0475868 | 0.0475868 | 1.9e-11 | ok |
| Math: z value | 2.93632 | 2.93632 | 1.2e-09 | ok |
| Math: p value | 0.00332129 | 0.00332129 | 1.3e-11 | ok |
| Math: CI lower | 0.0464618 | 0.0464618 | 4.0e-11 | ok |
| Math: CI upper | 0.232999 | 0.232999 | 3.4e-11 | ok |
| Verbal: estimate | 0.118757 | 0.118757 | 1.2e-12 | ok |
| Verbal: standard error | 0.0317444 | 0.0317444 | 3.5e-13 | ok |
| Verbal: z value | 3.74104 | 3.74104 | 7.9e-11 | ok |
| Verbal: p value | 0.000183259 | 0.000183259 | 5.7e-14 | ok |
| Verbal: CI lower | 0.0565393 | 0.0565393 | 1.9e-12 | ok |
| Verbal: CI upper | 0.180975 | 0.180975 | 5.0e-13 | ok |
| tau2, math | 0.0206443 | 0.0206443 | 3.9e-11 | ok |
| tau2, verbal | 3.17131e-13 | 3.17345e-13 | 2.1e-16 | ok |
| rho (correlation of the true effects) | 0 | 0 | 0 | ok |
| Log-likelihood (REML) | 4.98466 | 4.98466 | 1.2e-14 | ok |
| Likelihood ratio statistic against the unstructured model | 1.70975 | 1.70975 | 3.1e-13 | ok |
| p value | 0.191018 | 0.191018 | 4.5e-14 | ok |

### Sensitivity to the assumed sampling correlation

| Sensitivity to the assumed sampling correlation | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rho = 0.30: estimate, math | 0.132941 | 0.132941 | 3.5e-12 | ok |
| rho = 0.30: standard error, math | 0.0388598 | 0.0388598 | 3.7e-12 | ok |
| rho = 0.30: tau2, math | 0.00395224 | 0.00395224 | 4.3e-12 | ok |
| rho = 0.30: estimate, verbal | 0.118149 | 0.118149 | 6.9e-12 | ok |
| rho = 0.30: standard error, verbal | 0.0328691 | 0.0328691 | 7.4e-12 | ok |
| rho = 0.30: tau2, verbal | 0.000792199 | 0.000792199 | 8.8e-12 | ok |
| rho = 0.66: estimate, math | 0.13787 | 0.13787 | 7.5e-12 | ok |
| rho = 0.66: standard error, math | 0.0433787 | 0.0433787 | 6.8e-11 | ok |
| rho = 0.66: tau2, math | 0.012154 | 0.012154 | 1.1e-10 | ok |
| rho = 0.66: estimate, verbal | 0.116758 | 0.116758 | 3.9e-12 | ok |
| rho = 0.66: standard error, verbal | 0.0337425 | 0.0337425 | 6.7e-13 | ok |
| rho = 0.66: tau2, verbal | 0.00257414 | 0.00257414 | 1.2e-12 | ok |
| rho = 0.90: estimate, math | 0.142012 | 0.142012 | 2.5e-12 | ok |
| rho = 0.90: standard error, math | 0.045916 | 0.045916 | 2.9e-12 | ok |
| rho = 0.90: tau2, math | 0.0210171 | 0.0210171 | 7.0e-12 | ok |
| rho = 0.90: estimate, verbal | 0.115378 | 0.115378 | 6.6e-13 | ok |
| rho = 0.90: standard error, verbal | 0.0340481 | 0.0340481 | 2.5e-12 | ok |
| rho = 0.90: tau2, verbal | 0.00399695 | 0.00399695 | 4.6e-12 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Coaching effect against hours of coaching for the two outcomes, R](../../analyses/kalaian1996_files/fig_kalaian1996_R.png)

## Summary of the check

The tables above set the R value beside the Python value for 132 quantities. The largest absolute difference from R in any of them is 1.2e-08;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

The variance components come from a numerical optimiser and, in this example, the correlation of the true effects ends on the boundary of its range (-1).
A boundary solution is the hardest case for agreement, and Python still lands on the same values as R: the largest differences are in the test statistics (z and QM),
which divide by standard errors that depend on the variance components.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
