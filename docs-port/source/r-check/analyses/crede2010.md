# Numbers checked against R: Crede et al. (2010): class attendance and grades

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Crede et al. (2010): class attendance and grades</p>
```

This page is for readers who want to see how closely the numbers of [Crede et al. (2010): class attendance and grades](../../analyses/crede2010.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Crede et al. (2010): class attendance and grades](../../analyses/crede2010.md)

```{raw} html
<p class="count-line" data-n="71" data-big="1.6e-08" data-bad="0"><strong>Values listed on this page: 71</strong> (Python beside R, in the tables below). Largest difference 1.6e-08; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Class attendance and grades in college: correlations from Crede, Roch and Kieszczynka (2010)
library(metafor)

dat <- dat.crede2010      # one row per sample: studyid, year, source, sampleid, criterion, class, ni, ri
table(dat$criterion)

# Correlations between attendance and the grade in that class, on Fisher's z scale
grade <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat, subset = criterion == "grade")
table(table(grade$studyid))          # how many samples each study contributes

# 1. Random-effects model that treats the 67 samples as independent
res <- rma(yi, vi, data = grade)
res
predict(res, transf = transf.ztor)   # back to the correlation scale

# 2. Three-level model: samples nested in studies
res3 <- rma.mv(yi, vi, random = ~ 1 | studyid/sampleid, data = grade)
res3
predict(res3, transf = transf.ztor)
icc <- res3$sigma2[1] / sum(res3$sigma2)   # share of the heterogeneity that lies between studies

# Is the study level needed? Likelihood ratio test against a model without it
res3_nostudy <- rma.mv(yi, vi, random = ~ 1 | studyid/sampleid, sigma2 = c(0, NA), data = grade)
lrt <- anova(res3, res3_nostudy)
lrt

# 3. The Hunter-Schmidt way: raw correlations, sample-size weights
raw <- escalc(measure = "COR", ri = ri, ni = ni, data = dat, subset = criterion == "grade", vtype = "AV")
res_hs <- rma(yi, vi, weights = ni, data = raw, method = "HS")
res_hs

# 4. Moderators in the three-level model: type of class, and year of the study (in decades from 2000)
grade$decade <- (grade$year - 2000) / 10
res_class <- rma.mv(yi, vi, mods = ~ class, random = ~ 1 | studyid/sampleid, data = grade)
res_year  <- rma.mv(yi, vi, mods = ~ decade, random = ~ 1 | studyid/sampleid, data = grade)
res_class
res_year

# 5. The second criterion: attendance and grade point average
gpa <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat, subset = criterion == "gpa")
res_gpa  <- rma(yi, vi, data = gpa)
res3_gpa <- rma.mv(yi, vi, random = ~ 1 | studyid/sampleid, data = gpa)
predict(res3_gpa, transf = transf.ztor)

# Figure: the 67 correlations in order, with their 95% intervals and the pooled value
ord <- order(grade$ri)
r   <- grade$ri[ord]
lo  <- tanh(grade$yi[ord] - qnorm(0.975) * sqrt(grade$vi[ord]))
hi  <- tanh(grade$yi[ord] + qnorm(0.975) * sqrt(grade$vi[ord]))
col <- ifelse(grade$class[ord] == "science", "#d95f02", "#1b6ca8")
pooled <- predict(res3, transf = transf.ztor)
png("correlations_R.png", width = 7, height = 7.5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(r, seq_along(r), xlim = c(-0.45, 1), pch = 19, col = col, cex = 0.8, las = 1,
     xlab = "Correlation between attendance and class grade", ylab = "Sample (ordered by correlation)")
rect(pooled$ci.lb, 0, pooled$ci.ub, 68, col = "grey85", border = NA)
abline(v = pooled$pred, lwd = 2); abline(v = 0, lty = 3)
segments(lo, seq_along(r), hi, seq_along(r), col = col)
points(r, seq_along(r), pch = 19, col = col, cex = 0.8)
legend("bottomright", c("non-science class", "science class", "three-level estimate"), col = c("#1b6ca8", "#d95f02", "black"),
       pch = c(19, 19, NA), lty = c(NA, NA, 1), lwd = c(NA, NA, 2), bty = "n")
dev.off()
```

## Python beside R

### Data check

| Data check | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Samples with a class grade | 67 | 67 | 0 | ok |
| Studies they come from | 54 | 54 | 0 | ok |
| Samples from science classes | 11 | 11 | 0 | ok |
| Samples with a grade point average | 30 | 30 | 0 | ok |
| Studies they come from (GPA) | 24 | 24 | 0 | ok |
| Sum of the 67 z values | 30.203 | 30.203 | 4.6e-14 | ok |
| Sum of their sampling variances | 0.731315 | 0.731315 | 2.2e-16 | ok |
| Sum of the raw-correlation variances | 0.453978 | 0.453978 | 1.1e-16 | ok |

### Model 1: samples treated as independent (REML)

| Model 1: samples treated as independent (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean z | 0.454688 | 0.454688 | 6.7e-16 | ok |
| Standard error | 0.0300436 | 0.0300436 | 3.5e-18 | ok |
| CI lower | 0.395804 | 0.395804 | 5.6e-17 | ok |
| CI upper | 0.513572 | 0.513572 | 3.3e-16 | ok |
| tau^2 | 0.0511159 | 0.0511159 | 6.9e-18 | ok |
| I^2 (percent) | 93.8306 | 93.8306 | 2.8e-14 | ok |
| Q statistic (66 df) | 1068.72 | 1068.72 | 5.2e-12 | ok |
| Mean correlation | 0.425745 | 0.425745 | 1.1e-16 | ok |
| CI lower (r) | 0.376353 | 0.376353 | 0 | ok |
| CI upper (r) | 0.472724 | 0.472724 | 6.1e-16 | ok |
| Prediction interval lower (r) | 0.00766775 | 0.00766775 | 4.4e-16 | ok |
| Prediction interval upper (r) | 0.717129 | 0.717129 | 4.4e-16 | ok |

### Model 2: samples nested in studies (REML)

| Model 2: samples nested in studies (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean z | 0.479838 | 0.479838 | 1.0e-11 | ok |
| Standard error | 0.0330541 | 0.0330541 | 2.5e-11 | ok |
| z value | 14.5167 | 14.5167 | 1.1e-08 | ok |
| CI lower | 0.415053 | 0.415053 | 3.9e-11 | ok |
| CI upper | 0.544623 | 0.544623 | 5.9e-11 | ok |
| Variance between studies | 0.0375993 | 0.0375993 | 7.8e-11 | ok |
| Variance between samples within studies | 0.0158608 | 0.0158608 | 1.1e-11 | ok |
| Share of heterogeneity between studies | 0.703315 | 0.703315 | 2.9e-10 | ok |
| Restricted log-likelihood | 1.30445 | 1.30445 | 2.3e-14 | ok |
| Mean correlation | 0.446114 | 0.446114 | 8.3e-12 | ok |
| CI lower (r) | 0.392755 | 0.392755 | 3.3e-11 | ok |
| CI upper (r) | 0.49648 | 0.49648 | 4.5e-11 | ok |
| Prediction interval lower (r) | 0.0220555 | 0.0220555 | 3.7e-10 | ok |
| Prediction interval upper (r) | 0.734126 | 0.734126 | 1.8e-10 | ok |
| Test of the study level: likelihood ratio | 5.11485 | 5.11485 | 5.6e-14 | ok |
| Test of the study level: p value | 0.0237219 | 0.0237219 | 8.0e-16 | ok |
| Model without the study level: log-likelihood | -1.25298 | -1.25298 | 5.1e-14 | ok |
| Model without the study level: sample variance | 0.051116 | 0.051116 | 6.8e-11 | ok |

### Model 3: Hunter-Schmidt (raw correlations, weights n)

| Model 3: Hunter-Schmidt (raw correlations, weights n) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean correlation | 0.441903 | 0.441903 | 4.4e-16 | ok |
| Standard error | 0.0355021 | 0.0355021 | 1.4e-17 | ok |
| CI lower | 0.37232 | 0.37232 | 2.8e-16 | ok |
| CI upper | 0.511486 | 0.511486 | 2.2e-16 | ok |
| tau^2 | 0.0207621 | 0.0207621 | 2.8e-17 | ok |
| I^2 (percent) | 90.5719 | 90.5719 | 4.3e-14 | ok |
| Q statistic (66 df) | 741.152 | 741.152 | 3.4e-13 | ok |

### Moderators in the three-level model

| Moderators in the three-level model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (non-science) | 0.473182 | 0.473182 | 3.9e-10 | ok |
| Slope: science against non-science | 0.0347613 | 0.0347613 | 4.1e-10 | ok |
| Slope: standard error | 0.0843124 | 0.0843124 | 3.4e-10 | ok |
| Slope: CI lower | -0.130488 | -0.130488 | 1.1e-09 | ok |
| Slope: CI upper | 0.200011 | 0.200011 | 2.7e-10 | ok |
| Test of the moderator (QM, 1 df) | 0.169984 | 0.169984 | 5.3e-09 | ok |
| Test of the moderator: p value | 0.680126 | 0.680126 | 4.8e-09 | ok |
| Intercept (year 2000) | 0.491935 | 0.491935 | 4.1e-11 | ok |
| Slope: per decade | 0.0439501 | 0.0439501 | 2.0e-11 | ok |
| Slope: standard error | 0.0329401 | 0.0329401 | 1.4e-10 | ok |
| Slope: CI lower | -0.0206112 | -0.0206112 | 2.8e-10 | ok |
| Slope: CI upper | 0.108511 | 0.108511 | 2.5e-10 | ok |
| Test of the moderator (QM, 1 df) | 1.78021 | 1.78021 | 1.6e-08 | ok |
| Test of the moderator: p value | 0.182123 | 0.182123 | 2.0e-09 | ok |

### Grade point average as the criterion (30 samples)

| Grade point average as the criterion (30 samples) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Two-level model: mean z | 0.372403 | 0.372403 | 1.1e-16 | ok |
| Two-level model: tau^2 | 0.0555264 | 0.0555264 | 4.9e-17 | ok |
| Two-level model: mean correlation | 0.356092 | 0.356092 | 3.3e-16 | ok |
| Three-level model: mean z | 0.361053 | 0.361053 | 5.4e-12 | ok |
| Three-level model: standard error | 0.053806 | 0.053806 | 1.1e-11 | ok |
| Three-level model: variance between studies | 0.0572197 | 0.0572197 | 6.4e-11 | ok |
| Three-level model: variance within studies | 0.00632888 | 0.00632888 | 4.2e-11 | ok |
| Three-level model: mean correlation | 0.346141 | 0.346141 | 4.8e-12 | ok |
| CI lower (r) | 0.25017 | 0.25017 | 2.5e-11 | ok |
| CI upper (r) | 0.435375 | 0.435375 | 1.2e-11 | ok |
| Prediction interval lower (r) | -0.14317 | -0.14317 | 9.2e-11 | ok |
| Prediction interval upper (r) | 0.699472 | 0.699472 | 4.2e-11 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![The 67 correlations with class grade, in order, R](../../analyses/crede2010_files/correlations_R.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 71 quantities. The largest absolute difference from R in any of them is 1.6e-08;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.
The two-level and Hunter-Schmidt fits have closed-form or one-dimensional solutions and agree to within about 1e-12. The three-level fits are found by a numerical optimiser in both R and Python, so they agree to within about 1e-8 in the estimates.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
