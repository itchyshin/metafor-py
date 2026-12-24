# Numbers checked against R: Cluster-robust inference for dependent effect sizes

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Cluster-robust inference for dependent effect sizes</p>
```

This page is for readers who want to see how closely the numbers of [Cluster-robust inference for dependent effect sizes](../../analyses/cluster-robust.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Cluster-robust inference for dependent effect sizes](../../analyses/cluster-robust.md)

```{raw} html
<p class="count-line" data-n="131" data-big="4.1e+00" data-bad="9"><strong>Values listed on this page: 131</strong> (Python beside R, in the tables below). Largest difference 4.1e+00; 9 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Cluster-robust inference for dependent effect sizes (113 correlations from 17 studies: school motivation and later delinquency)
library(metafor)
library(clubSandwich)   # needed by robust(..., clubSandwich = TRUE)

dat <- dat.tannersmith2016          # columns: studyid, yi, vi, sei, aget1, aget2, propmale, sexmix
dat$esid <- seq_len(nrow(dat))      # one id per effect size
dat$age  <- dat$aget1 - 14          # age at the first measurement, centred at 14 years

# Working model: sampling errors within a study correlate 0.6, plus random effects for studies and effect sizes
V   <- vcalc(vi, cluster = studyid, obs = esid, data = dat, rho = 0.6)
res <- rma.mv(yi, V, random = ~ 1 | studyid/esid, data = dat)
res

# Three cluster-robust versions of the same fit
rob_cr0 <- robust(res, cluster = studyid, adjust = FALSE)        # plain sandwich
rob_cr1 <- robust(res, cluster = studyid)                        # small-sample factor n/(n-p), t with n-p df
rob_cr2 <- robust(res, cluster = studyid, clubSandwich = TRUE)   # bias-reduced, Satterthwaite df
rob_cr2

# A deliberately wrong working model (all 113 estimates independent), then repaired by the robust step
naive     <- rma(yi, vi, data = dat)
naive_cr2 <- robust(naive, cluster = studyid, clubSandwich = TRUE)

# Meta-regression: sex composition of the sample and age
resm     <- rma.mv(yi, V, mods = ~ sexmix + age, random = ~ 1 | studyid/esid, data = dat)
resm_cr1 <- robust(resm, cluster = studyid)
resm_cr2 <- robust(resm, cluster = studyid, clubSandwich = TRUE)
resm_cr2

# Robust test of the two sexmix coefficients, and predicted averages for the three groups at age 14
wald_cr1 <- anova(resm_cr1, btt = 2:3)
newmods  <- rbind(female = c(0, 0, 0), male = c(1, 0, 0), mixed = c(0, 1, 0))
pred_cr1 <- predict(resm_cr1, newmods = newmods)
wald_cr1
pred_cr1

# The same three steps from the CR2 fit (R and Python differ here, see the results)
wald_cr2 <- anova(resm_cr2, btt = 2:3)
con_cr2  <- anova(resm_cr2, X = rbind(c(0, 1, -1, 0)))   # male minus mixed
pred_cr2 <- predict(resm_cr2, newmods = newmods)

# How much does the assumed correlation matter?
sens <- lapply(c(0.4, 0.6, 0.8), function(rho) {
  Vr <- vcalc(vi, cluster = studyid, obs = esid, data = dat, rho = rho)
  robust(rma.mv(yi, Vr, random = ~ 1 | studyid/esid, data = dat), cluster = studyid, clubSandwich = TRUE)
})

# Figure: the average correlation (z scale) with its 95% interval under each approach
fits <- list("Independence model, model-based" = naive, "Independence model, CR2" = naive_cr2,
             "Multilevel model, model-based" = res, "Multilevel model, CR0" = rob_cr0,
             "Multilevel model, CR1" = rob_cr1, "Multilevel model, CR2" = rob_cr2)
est <- sapply(fits, function(f) coef(f)); lb <- sapply(fits, function(f) f$ci.lb); ub <- sapply(fits, function(f) f$ci.ub)
png("intervals_R.png", width = 1500, height = 800, res = 200)
par(mar = c(4, 14, 1, 1))
ypos <- rev(seq_along(fits))
plot(est, ypos, xlim = range(lb, ub), pch = 19, yaxt = "n", ylab = "", xlab = "Average effect (Fisher z) with 95% interval")
segments(lb, ypos, ub, ypos, lwd = 2)
axis(2, at = ypos, labels = names(fits), las = 1, cex.axis = 0.8)
abline(v = coef(res), lty = 3)
dev.off()
```

## Python beside R

### Working model (multilevel, rho = 0.6), model-based inference

| Working model (multilevel, rho = 0.6), model-based inference | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Estimate | 0.102453 | 0.102453 | 5.4e-13 | ok |
| Standard error | 0.0237439 | 0.0237439 | 3.4e-13 | ok |
| Test statistic (z or t) | 4.31492 | 4.31492 | 8.5e-11 | ok |
| p value | 1.5966e-05 | 1.5966e-05 | 6.1e-15 | ok |
| CI lower | 0.0559158 | 0.0559158 | 1.2e-12 | ok |
| CI upper | 0.14899 | 0.14899 | 1.2e-13 | ok |
| Variance between studies (sigma^2.1) | 0.0045719 | 0.0045719 | 4.3e-13 | ok |
| Variance within studies (sigma^2.2) | 0.00607199 | 0.00607199 | 7.5e-13 | ok |
| Q statistic (112 df) | 469.151 | 469.151 | 4.5e-13 | ok |
| REML log-likelihood | 94.0894 | 94.0894 | 1.3e-13 | ok |

### Cluster-robust inference for the average effect

| Cluster-robust inference for the average effect | Python | R | Python minus R | Check |
|---|---|---|---|---|
| CR0: standard error | 0.0230026 | 0.0230026 | 3.1e-13 | ok |
| CR0: t value | 4.45396 | 4.45396 | 8.3e-11 | ok |
| CR0: degrees of freedom | 16 | 16 | 0 | ok |
| CR0: p value | 0.000399884 | 0.000399884 | 6.9e-14 | ok |
| CR0: CI lower | 0.0536895 | 0.0536895 | 1.2e-12 | ok |
| CR0: CI upper | 0.151216 | 0.151216 | 1.1e-13 | ok |
| CR1: standard error | 0.0237106 | 0.0237106 | 3.1e-13 | ok |
| CR1: t value | 4.32098 | 4.32098 | 8.0e-11 | ok |
| CR1: degrees of freedom | 16 | 16 | 0 | ok |
| CR1: p value | 0.000527112 | 0.000527112 | 8.8e-14 | ok |
| CR1: CI lower | 0.0521887 | 0.0521887 | 1.2e-12 | ok |
| CR1: CI upper | 0.152717 | 0.152717 | 1.3e-13 | ok |
| CR2: standard error | 0.0237248 | 0.0237248 | 3.2e-13 | ok |
| CR2: t value | 4.31838 | 4.31838 | 8.2e-11 | ok |
| CR2: degrees of freedom | 15.2757 | 15.2757 | 7.5e-11 | ok |
| CR2: p value | 0.000585365 | 0.000585365 | 9.1e-14 | ok |
| CR2: CI lower | 0.0519639 | 0.0519639 | 1.2e-12 | ok |
| CR2: CI upper | 0.152942 | 0.152942 | 1.3e-13 | ok |
| CR2: prediction interval, lower | -0.122833 | -0.122833 | 2.6e-12 | ok |
| CR2: prediction interval, upper | 0.327738 | 0.327738 | 3.6e-12 | ok |

### Independence working model, before and after the robust step

| Independence working model, before and after the robust step | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Model-based: estimate | 0.115634 | 0.115634 | 2.8e-16 | ok |
| Model-based: standard error | 0.0108972 | 0.0108972 | 3.1e-17 | ok |
| Model-based: test statistic (z or t) | 10.6114 | 10.6114 | 3.7e-14 | ok |
| Model-based: p value | 2.63732e-26 | 2.63732e-26 | 1.7e-39 | ok |
| Model-based: CI lower | 0.0942762 | 0.0942762 | 4.2e-17 | ok |
| Model-based: CI upper | 0.136992 | 0.136992 | 2.8e-16 | ok |
| Model-based: tau^2 | 0.00758993 | 0.00758993 | 1.1e-17 | ok |
| CR2: standard error | 0.0169815 | 0.0169815 | 4.5e-17 | ok |
| CR2: t value | 6.80943 | 6.80943 | 8.9e-16 | ok |
| CR2: degrees of freedom | 11.3633 | 11.3633 | 2.7e-14 | ok |
| CR2: p value | 2.47652e-05 | 2.47652e-05 | 1.2e-19 | ok |
| CR2: CI lower | 0.0784035 | 0.0784035 | 1.1e-13 | ok |
| CR2: CI upper | 0.152865 | 0.152865 | 1.1e-13 | ok |

### Meta-regression with CR2 standard errors and Satterthwaite degrees of freedom

| Meta-regression with CR2 standard errors and Satterthwaite degrees of freedom | Python | R | Python minus R | Check |
|---|---|---|---|---|
| intercept (female samples, age 14): estimate | 0.109425 | 0.109425 | 6.6e-13 | ok |
| intercept (female samples, age 14): model-based standard error | 0.0533576 | 0.0533576 | 4.3e-12 | ok |
| intercept (female samples, age 14): CR2 standard error | 0.0691797 | 0.0691797 | 1.8e-12 | ok |
| intercept (female samples, age 14): degrees of freedom | 2.97055 | 2.97055 | 2.8e-11 | ok |
| intercept (female samples, age 14): p value | 0.212741 | 0.212741 | 1.2e-11 | ok |
| intercept (female samples, age 14): CI lower | -0.111976 | -0.111976 | 7.6e-12 | ok |
| intercept (female samples, age 14): CI upper | 0.330825 | 0.330825 | 6.3e-12 | ok |
| male samples: estimate | -0.0177462 | -0.0177462 | 8.6e-13 | ok |
| male samples: model-based standard error | 0.0673795 | 0.0673795 | 5.6e-12 | ok |
| male samples: CR2 standard error | 0.0824371 | 0.0824371 | 1.3e-12 | ok |
| male samples: degrees of freedom | 6.19929 | 6.19929 | 9.8e-11 | ok |
| male samples: p value | 0.836465 | 0.836465 | 1.0e-11 | ok |
| male samples: CI lower | -0.217901 | -0.217901 | 3.0e-12 | ok |
| male samples: CI upper | 0.182409 | 0.182409 | 4.7e-12 | ok |
| mixed samples: estimate | 0.000669275 | 0.000669275 | 1.3e-12 | ok |
| mixed samples: model-based standard error | 0.0678485 | 0.0678485 | 5.3e-12 | ok |
| mixed samples: CR2 standard error | 0.0733483 | 0.0733483 | 1.6e-12 | ok |
| mixed samples: degrees of freedom | 6.37257 | 6.37257 | 2.8e-11 | ok |
| mixed samples: p value | 0.992999 | 0.992999 | 1.3e-11 | ok |
| mixed samples: CI lower | -0.176294 | -0.176294 | 2.7e-12 | ok |
| mixed samples: CI upper | 0.177633 | 0.177633 | 5.2e-12 | ok |
| age (per year): estimate | -0.00549023 | -0.00549023 | 1.5e-13 | ok |
| age (per year): model-based standard error | 0.0107009 | 0.0107009 | 4.9e-13 | ok |
| age (per year): CR2 standard error | 0.0212506 | 0.0212506 | 7.9e-13 | ok |
| age (per year): degrees of freedom | 5.1004 | 5.1004 | 9.0e-11 | ok |
| age (per year): p value | 0.806235 | 0.806235 | 1.2e-11 | ok |
| age (per year): CI lower | -0.0597949 | -0.0597949 | 2.1e-12 | ok |
| age (per year): CI upper | 0.0488144 | 0.0488144 | 2.5e-12 | ok |
| Omnibus test of all three moderators: F | 0.0452121 | 0.0452121 | 3.5e-12 | ok |
| Omnibus test: denominator df | 6.38125 | 6.38125 | 7.3e-11 | ok |
| Omnibus test: p value | 0.986068 | 0.986068 | 1.6e-12 | ok |

### CR1 version: coefficients, test of the sex composition, predicted averages

| CR1 version: coefficients, test of the sex composition, predicted averages | Python | R | Python minus R | Check |
|---|---|---|---|---|
| intercept (female samples, age 14): CR1 standard error | 0.0666119 | 0.0666119 | 1.5e-12 | ok |
| intercept (female samples, age 14): p value (13 df) | 0.124396 | 0.124396 | 9.7e-12 | ok |
| male samples: CR1 standard error | 0.081704 | 0.081704 | 9.1e-13 | ok |
| male samples: p value (13 df) | 0.831423 | 0.831423 | 9.9e-12 | ok |
| mixed samples: CR1 standard error | 0.0709745 | 0.0709745 | 1.2e-12 | ok |
| mixed samples: p value (13 df) | 0.992619 | 0.992619 | 1.4e-11 | ok |
| age (per year): CR1 standard error | 0.021026 | 0.021026 | 8.7e-13 | ok |
| age (per year): p value (13 df) | 0.798093 | 0.798093 | 1.4e-11 | ok |
| Test of the two sex composition coefficients: F | 0.0601535 | 0.0601535 | 3.4e-12 | ok |
| Test: denominator df | 13 | 13 | 0 | ok |
| Test: p value | 0.941881 | 0.941881 | 3.1e-12 | ok |
| Predicted average, female | 0.109425 | 0.109425 | 6.6e-13 | ok |
| Predicted average, female: standard error | 0.0666119 | 0.0666119 | 1.5e-12 | ok |
| Predicted average, female: CI lower | -0.0344814 | -0.0344814 | 4.0e-12 | ok |
| Predicted average, female: CI upper | 0.253331 | 0.253331 | 2.7e-12 | ok |
| Predicted average, male | 0.0916786 | 0.0916786 | 2.1e-13 | ok |
| Predicted average, male: standard error | 0.0477234 | 0.0477234 | 5.7e-13 | ok |
| Predicted average, male: CI lower | -0.0114214 | -0.0114214 | 1.4e-12 | ok |
| Predicted average, male: CI upper | 0.194779 | 0.194779 | 9.4e-13 | ok |
| Predicted average, mixed | 0.110094 | 0.110094 | 6.1e-13 | ok |
| Predicted average, mixed: standard error | 0.0244031 | 0.0244031 | 4.2e-13 | ok |
| Predicted average, mixed: CI lower | 0.0573745 | 0.0573745 | 1.5e-12 | ok |
| Predicted average, mixed: CI upper | 0.162814 | 0.162814 | 2.5e-13 | ok |

### Sensitivity to the assumed correlation (CR2)

| Sensitivity to the assumed correlation (CR2) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rho = 0.4: estimate | 0.102577 | 0.102577 | 2.8e-12 | ok |
| rho = 0.4: CR2 standard error | 0.0232864 | 0.0232864 | 1.5e-12 | ok |
| rho = 0.4: degrees of freedom | 15.5642 | 15.5642 | 1.5e-10 | ok |
| rho = 0.4: variance between studies | 0.0053138 | 0.0053138 | 1.3e-12 | ok |
| rho = 0.4: variance within studies | 0.00490368 | 0.00490368 | 3.9e-12 | ok |
| rho = 0.6: estimate | 0.102453 | 0.102453 | 5.4e-13 | ok |
| rho = 0.6: CR2 standard error | 0.0237248 | 0.0237248 | 3.2e-13 | ok |
| rho = 0.6: degrees of freedom | 15.2757 | 15.2757 | 7.5e-11 | ok |
| rho = 0.6: variance between studies | 0.0045719 | 0.0045719 | 4.3e-13 | ok |
| rho = 0.6: variance within studies | 0.00607199 | 0.00607199 | 7.5e-13 | ok |
| rho = 0.8: estimate | 0.102299 | 0.102299 | 6.5e-13 | ok |
| rho = 0.8: CR2 standard error | 0.0240849 | 0.0240849 | 8.8e-13 | ok |
| rho = 0.8: degrees of freedom | 14.8788 | 14.8788 | 1.5e-08 | ok |
| rho = 0.8: variance between studies | 0.00380959 | 0.00380959 | 5.0e-11 | ok |
| rho = 0.8: variance within studies | 0.00731596 | 0.00731596 | 3.4e-12 | ok |

### Follow-up steps on the CR2 fit, where R and Python differ

| Follow-up steps on the CR2 fit, where R and Python differ | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Test of the two sex composition coefficients: F | 0.0643266 | 0.0569299 | 7.4e-03 | DIFFERENCE over 1e-6 |
| Test: denominator df | 6.38125 | 7.69668 | 1.3e+00 | DIFFERENCE over 1e-6 |
| Test: p value | 0.938299 | 0.945054 | 6.8e-03 | DIFFERENCE over 1e-6 |
| Contrast male minus mixed: estimate | -0.0184155 | -0.0184155 | 4.1e-13 | ok |
| Contrast: standard error | 0.0518705 | 0.0518705 | 6.3e-13 | ok |
| Contrast: degrees of freedom | 6.19929 | 10.3446 | 4.1e+00 | DIFFERENCE over 1e-6 |
| Contrast: p value | 0.734336 | 0.7297 | 4.6e-03 | DIFFERENCE over 1e-6 |
| Predicted average, female | 0.109425 | 0.109425 | 6.6e-13 | ok |
| Predicted average, female: standard error | 0.0691797 | 0.0691797 | 1.8e-12 | ok |
| Predicted average, female: CI lower | -0.111976 | -0.111976 | 7.6e-12 | ok |
| Predicted average, female: CI upper | 0.330825 | 0.330825 | 6.3e-12 | ok |
| Predicted average, male | 0.0916786 | 0.0916786 | 2.1e-13 | ok |
| Predicted average, male: standard error | 0.0458771 | 0.0458771 | 4.8e-13 | ok |
| Predicted average, male: CI lower | -0.055145 | -0.0272982 | 2.8e-02 | DIFFERENCE over 1e-6 |
| Predicted average, male: CI upper | 0.238502 | 0.210655 | 2.8e-02 | DIFFERENCE over 1e-6 |
| Predicted average, mixed | 0.110094 | 0.110094 | 6.1e-13 | ok |
| Predicted average, mixed: standard error | 0.023467 | 0.023467 | 4.0e-13 | ok |
| Predicted average, mixed: CI lower | 0.034991 | 0.0522663 | 1.7e-02 | DIFFERENCE over 1e-6 |
| Predicted average, mixed: CI upper | 0.185197 | 0.167922 | 1.7e-02 | DIFFERENCE over 1e-6 |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Average effect and 95% interval under each approach, R](../../analyses/cluster-robust_files/intervals_R.png)

## Summary of the check

*About the counts.* The tables on this page list 131 values. The text below may count saved quantities that are not all listed in a table (it names 19, 112), so its numbers can differ from the 131 listed here.

Leaving the last table aside, the tables set the R 5.3-4 value beside the Python value for 112 quantities. The largest absolute difference from R in any of them is 1.5e-08;
no quantity differs by more than 1e-6, the tolerance of the check column. The last table has 19 quantities, of which 9 differ from R by more than 1e-6 (largest difference 4.1e+00); the reason is given under the table.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
