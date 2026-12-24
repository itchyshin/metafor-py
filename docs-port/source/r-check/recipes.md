# Numbers checked against R: Frequently needed recipes

```{raw} html
<p class="crumb"><a href="index.html">R checks</a> / Frequently needed recipes</p>
```

This page is for readers who want to see how closely the numbers of [Frequently needed recipes](../recipes.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Frequently needed recipes](../recipes.md)

```{raw} html
<p class="count-line" data-n="115" data-big="4.8e-11" data-bad="0"><strong>Values listed on this page: 115</strong> (Python beside R, in the tables below). Largest difference 4.8e-11; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Fifteen short recipes for common meta-analysis tasks, each a few lines
library(metafor)   # also loads the metadat datasets

# 1. Effect sizes from 2x2 counts: log risk ratios for the 13 BCG vaccine trials
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg,
              slab = paste(author, year))

# 2. Pool with a random-effects model and report the result as a risk ratio
res <- rma(yi, vi, data = dat)
pred <- predict(res, transf = exp, digits = 3)
pred

# 3. Prediction interval: where the true effect of a new study is expected to fall
c(pred$pi.lb, pred$pi.ub)

# 4. Confidence intervals for tau^2, tau, I^2 and H^2
het <- confint(res)
het

# 5. Pool odds ratios instead: change the measure, keep everything else
dat_or <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res_or <- rma(yi, vi, data = dat_or)
predict(res_or, transf = exp, digits = 3)

# 6. Test moderators and predict at chosen values (latitude 20 and 40 degrees, year 1970)
mr <- rma(yi, vi, mods = ~ ablat + year, data = dat)
anova(mr, btt = 2:3)
pred_mr <- predict(mr, newmods = cbind(ablat = c(20, 40), year = 1970), transf = exp)
pred_mr

# 7. Subgroups: one estimate per allocation method, and a test of whether they differ
by_alloc <- lapply(split(dat, dat$alloc), function(d) rma(yi, vi, data = d))
sapply(by_alloc, function(m) c(k = m$k, estimate = coef(m), se = m$se, tau2 = m$tau2))
sub <- rma(yi, vi, mods = ~ alloc, data = dat)
c(QM = sub$QM, p = sub$QMp)

# 8. Compare two nested models with a likelihood ratio test (both fitted by maximum likelihood)
full    <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML")
reduced <- rma(yi, vi, data = dat, method = "ML")
lrt <- anova(full, reduced)
lrt

# 9. Leave one study out at a time
l1o <- leave1out(res)
l1o

# 10. Weight of each study in percent
w <- weights(res)
round(w, 1)

# 11. Standardized mean differences from means, standard deviations and group sizes
dat_n <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i,
                data = dat.normand1999)
res_n <- rma(yi, vi, data = dat_n)

# 12. Several effect sizes per study: combine them into one per study (assumed correlation 0.6)
agg <- aggregate(dat.assink2016, cluster = study, rho = 0.6)
res_agg <- rma(yi, vi, data = agg)
c(rows_before = nrow(dat.assink2016), rows_after = nrow(agg))

# 13. Reshape: one row per study to one row per group, and back
long <- to.long(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
head(long, 4)
wide <- to.wide(long, study = "study", grp = "group", grpvars = c("out1", "out2"))
head(wide, 2)

# 14. Export a table of results to a CSV file
tab <- data.frame(term = rownames(mr$beta), estimate = c(mr$beta), se = mr$se, zval = mr$zval,
                  pval = mr$pval, ci.lb = mr$ci.lb, ci.ub = mr$ci.ub)
write.csv(tab, "results_table_R.csv", row.names = FALSE)

# 15. Forest plot with one extra row per subgroup, and a funnel plot
png("forest_R.png", width = 9, height = 6.5, units = "in", res = 150)
forest(res, atransf = exp, at = log(c(0.05, 0.25, 1, 4)), xlim = c(-8, 6), ylim = c(-4.5, 16),
       header = c("Trial", "Risk ratio [95% CI]"), mlab = "All trials (random effects)",
       xlab = "Risk ratio (log scale)", cex = 0.85)
addpoly(by_alloc$random, row = -2.5, mlab = "Random allocation", cex = 0.85)
addpoly(by_alloc$alternate, row = -3.5, mlab = "Alternate allocation", cex = 0.85)
dev.off()
png("funnel_R.png", width = 7, height = 6, units = "in", res = 150)
funnel(res, xlab = "Log risk ratio")
dev.off()
```

## Python beside R

| Recipe 1: log risk ratios | Python | R | Python minus R | Check |
|---|---|---|---|---|
| yi, Aronson 1948 | -0.889311 | -0.889311 | 4.4e-16 | ok |
| vi, Aronson 1948 | 0.325585 | 0.325585 | 3.3e-16 | ok |
| yi, Ferguson & Simes 1949 | -1.58539 | -1.58539 | 6.7e-16 | ok |
| vi, Ferguson & Simes 1949 | 0.194581 | 0.194581 | 1.7e-16 | ok |
| yi, Comstock et al 1976 | -0.0173139 | -0.0173139 | 1.4e-17 | ok |
| vi, Comstock et al 1976 | 0.0714047 | 0.0714047 | 0 | ok |

| Recipe 2: pooled result | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| tau^2 (REML) | 0.313243 | 0.313243 | 1.7e-16 | ok |
| I^2 (%) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| Pooled risk ratio | 0.489421 | 0.489421 | 1.7e-16 | ok |
| 95% CI, lower | 0.344074 | 0.344074 | 3.3e-16 | ok |
| 95% CI, upper | 0.696166 | 0.696166 | 0 | ok |

| Recipe 3: prediction interval | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 95% prediction interval, lower (risk ratio) | 0.154634 | 0.154634 | 3.1e-16 | ok |
| 95% prediction interval, upper (risk ratio) | 1.54903 | 1.54903 | 1.6e-15 | ok |

| Recipe 4: heterogeneity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2: estimate | 0.313243 | 0.313243 | 1.7e-16 | ok |
| tau^2: 95% CI, lower | 0.119695 | 0.119695 | 2.1e-16 | ok |
| tau^2: 95% CI, upper | 1.11149 | 1.11149 | 0 | ok |
| tau: estimate | 0.559681 | 0.559681 | 3.3e-16 | ok |
| tau: 95% CI, lower | 0.34597 | 0.34597 | 7.8e-16 | ok |
| tau: 95% CI, upper | 1.05427 | 1.05427 | 2.0e-15 | ok |
| I^2 (%): estimate | 92.2214 | 92.2214 | 2.8e-14 | ok |
| I^2 (%): 95% CI, lower | 81.9177 | 81.9177 | 7.1e-14 | ok |
| I^2 (%): 95% CI, upper | 97.6781 | 97.6781 | 2.8e-14 | ok |
| H^2: estimate | 12.8558 | 12.8558 | 3.7e-14 | ok |
| H^2: 95% CI, lower | 5.53028 | 5.53028 | 8.0e-15 | ok |
| H^2: 95% CI, upper | 43.068 | 43.068 | 1.4e-14 | ok |

| Recipe 5: odds ratios | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.745178 | -0.745178 | 3.3e-16 | ok |
| Standard error | 0.186028 | 0.186028 | 3.1e-16 | ok |
| tau^2 (REML) | 0.337772 | 0.337772 | 2.8e-16 | ok |
| Pooled odds ratio | 0.47465 | 0.47465 | 6.7e-16 | ok |
| 95% CI, lower | 0.32963 | 0.32963 | 2.8e-16 | ok |
| 95% CI, upper | 0.683472 | 0.683472 | 2.2e-16 | ok |

| Recipe 6: moderators | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | -3.54551 | -3.54551 | 4.8e-11 | ok |
| Coefficient of ablat | -0.0280113 | -0.0280113 | 1.4e-14 | ok |
| Coefficient of year | 0.00190756 | 0.00190756 | 2.6e-14 | ok |
| QM for ablat and year (2 df) | 12.2043 | 12.2043 | 4.0e-11 | ok |
| p value of QM | 0.00223811 | 0.00223811 | 4.4e-14 | ok |
| Latitude 20, year 1970: predicted risk ratio | 0.706209 | 0.706209 | 2.9e-12 | ok |
| Latitude 20, year 1970: 95% CI, lower | 0.514907 | 0.514907 | 1.9e-12 | ok |
| Latitude 20, year 1970: 95% CI, upper | 0.968585 | 0.968585 | 4.3e-12 | ok |
| Latitude 40, year 1970: predicted risk ratio | 0.403302 | 0.403302 | 1.7e-12 | ok |
| Latitude 40, year 1970: 95% CI, lower | 0.295635 | 0.295635 | 1.4e-12 | ok |
| Latitude 40, year 1970: 95% CI, upper | 0.550179 | 0.550179 | 2.2e-12 | ok |

| Recipe 7: subgroups | Python | R | Python minus R | Check |
|---|---|---|---|---|
| alternate: number of trials | 2 | 2 | 0 | ok |
| alternate: pooled log risk ratio | -0.540793 | -0.540793 | 6.7e-16 | ok |
| alternate: standard error | 0.281602 | 0.281602 | 5.6e-17 | ok |
| alternate: tau^2 | 0.132577 | 0.132577 | 1.4e-16 | ok |
| random: number of trials | 7 | 7 | 0 | ok |
| random: pooled log risk ratio | -0.970964 | -0.970964 | 0 | ok |
| random: standard error | 0.275956 | 0.275956 | 1.1e-16 | ok |
| random: tau^2 | 0.392527 | 0.392527 | 5.0e-16 | ok |
| systematic: number of trials | 4 | 4 | 0 | ok |
| systematic: pooled log risk ratio | -0.424207 | -0.424207 | 3.3e-16 | ok |
| systematic: standard error | 0.359745 | 0.359745 | 2.2e-16 | ok |
| systematic: tau^2 | 0.400346 | 0.400346 | 5.6e-17 | ok |
| QM, test of subgroup differences (2 df) | 1.76751 | 1.76751 | 2.9e-15 | ok |
| p value of QM | 0.413228 | 0.413228 | 2.8e-16 | ok |

| Recipe 8: likelihood ratio test | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Likelihood ratio statistic (1 df) | 9.95882 | 9.95882 | 5.3e-15 | ok |
| p value | 0.0016008 | 0.0016008 | 5.9e-18 | ok |

| Recipe 9: leave one out | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio without Aronson 1948 | -0.707084 | -0.707084 | 5.6e-16 | ok |
| Pooled log risk ratio without Ferguson & Simes 1949 | -0.654031 | -0.654031 | 2.2e-16 | ok |
| Pooled log risk ratio without Rosenthal et al 1960 | -0.685554 | -0.685554 | 2.2e-16 | ok |
| Pooled log risk ratio without Hart & Sutherland 1977 | -0.628409 | -0.628409 | 3.3e-16 | ok |
| Pooled log risk ratio without Frimodt-Moller et al 1973 | -0.76417 | -0.76417 | 3.3e-16 | ok |
| Pooled log risk ratio without Stein & Aronson 1953 | -0.710877 | -0.710877 | 3.3e-16 | ok |
| Pooled log risk ratio without Vandiviere et al 1973 | -0.655248 | -0.655248 | 2.2e-16 | ok |
| Pooled log risk ratio without TPT Madras 1980 | -0.794768 | -0.794768 | 1.1e-16 | ok |
| Pooled log risk ratio without Coetzee & Berjak 1968 | -0.741197 | -0.741197 | 2.2e-16 | ok |
| Pooled log risk ratio without Rosenthal et al 1961 | -0.653033 | -0.653033 | 1.1e-16 | ok |
| Pooled log risk ratio without Comstock et al 1974 | -0.757859 | -0.757859 | 3.3e-16 | ok |
| Pooled log risk ratio without Comstock & Webster 1969 | -0.759812 | -0.759812 | 2.2e-16 | ok |
| Pooled log risk ratio without Comstock et al 1976 | -0.777536 | -0.777536 | 2.2e-16 | ok |
| Smallest tau^2 over the 13 fits | 0.262758 | 0.262758 | 1.1e-16 | ok |
| Largest tau^2 over the 13 fits | 0.359554 | 0.359554 | 2.8e-16 | ok |

| Recipe 10: weights (%) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Aronson 1948 | 5.05948 | 5.05948 | 3.6e-15 | ok |
| Ferguson & Simes 1949 | 6.36468 | 6.36468 | 4.4e-15 | ok |
| Rosenthal et al 1960 | 4.43603 | 4.43603 | 8.9e-16 | ok |
| Hart & Sutherland 1977 | 9.69875 | 9.69875 | 3.6e-15 | ok |
| Frimodt-Moller et al 1973 | 8.86846 | 8.86846 | 1.8e-15 | ok |
| Stein & Aronson 1953 | 10.0957 | 10.0957 | 3.6e-14 | ok |
| Vandiviere et al 1973 | 6.02718 | 6.02718 | 2.7e-15 | ok |
| TPT Madras 1980 | 10.1894 | 10.1894 | 4.8e-14 | ok |
| Coetzee & Berjak 1968 | 8.74313 | 8.74313 | 0 | ok |
| Rosenthal et al 1961 | 8.36761 | 8.36761 | 5.3e-15 | ok |
| Comstock et al 1974 | 9.92503 | 9.92503 | 1.8e-15 | ok |
| Comstock & Webster 1969 | 3.82163 | 3.82163 | 1.8e-15 | ok |
| Comstock et al 1976 | 8.40285 | 8.40285 | 3.6e-15 | ok |

| Recipe 11: standardized mean differences | Python | R | Python minus R | Check |
|---|---|---|---|---|
| yi, first study | -0.35517 | -0.35517 | 1.1e-16 | ok |
| yi, ninth study | 0.289556 | 0.289556 | 1.1e-16 | ok |
| Pooled standardized mean difference | -0.537108 | -0.537108 | 2.9e-15 | ok |
| Standard error | 0.308661 | 0.308661 | 6.0e-15 | ok |
| tau^2 (REML) | 0.790843 | 0.790843 | 3.0e-14 | ok |

| Recipe 12: aggregated effect sizes | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Rows before | 100 | 100 | 0 | ok |
| Rows after (studies) | 17 | 17 | 0 | ok |
| Aggregated yi, study 1 | 0.162877 | 0.162877 | 4.4e-16 | ok |
| Aggregated vi, study 1 | 0.0196967 | 0.0196967 | 2.4e-17 | ok |
| Sum of the 17 aggregated yi | 5.92595 | 5.92595 | ≤ 5.3e-15 | ok |
| Sum of the 17 aggregated vi | 0.591151 | 0.591151 | ≤ 2.2e-16 | ok |
| Pooled estimate from the aggregated data | 0.284472 | 0.284472 | 3.3e-16 | ok |
| Standard error | 0.0801323 | 0.0801323 | 4.2e-17 | ok |
| tau^2 (REML) | 0.0838899 | 0.0838899 | 8.3e-17 | ok |

| Recipe 13: reshaped tables | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Long table: rows | 26 | 26 | 0 | ok |
| Long table: columns | 13 | 13 | 0 | ok |
| Long table: sum of out1 (all tuberculosis cases) | 2575 | 2575 | 0 | ok |
| Wide table: rows | 13 | 13 | 0 | ok |
| Wide table: columns | 19 | 19 | 0 | ok |
| Wide table: sum of out1.2 (cases in the control groups) | 1510 | 1510 | 0 | ok |

| Recipe 14: numbers read back from the CSV file | Python | R | Python minus R | Check |
|---|---|---|---|---|
| estimate, intercept | -3.54551 | -3.54551 | 4.8e-11 | ok |
| standard error, intercept | 29.0959 | 29.0959 | 4.5e-11 | ok |
| p value, intercept | 0.903013 | 0.903013 | 1.2e-12 | ok |
| estimate, ablat | -0.0280113 | -0.0280113 | 1.4e-14 | ok |
| standard error, ablat | 0.010234 | 0.010234 | 1.7e-14 | ok |
| p value, ablat | 0.00619893 | 0.00619893 | 1.1e-13 | ok |
| estimate, year | 0.00190756 | 0.00190756 | 2.6e-14 | ok |
| standard error, year | 0.0146838 | 0.0146838 | 2.3e-14 | ok |
| p value, year | 0.896639 | 0.896639 | 1.3e-12 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Forest plot of the BCG trials with two subgroup rows, drawn in R](../recipes_files/forest_R.png)

![Funnel plot of the BCG trials, drawn in R](../recipes_files/funnel_R.png)

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
