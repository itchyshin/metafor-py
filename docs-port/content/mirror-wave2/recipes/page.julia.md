# Frequently needed recipes

## Description

Short answers to "how do I ...?" questions that come up in almost every meta-analysis, each as a few lines of R and Julia.
The recipes build on each other: recipe 1 creates the data used by recipes 2 to 10, and the names of the fitted models (`res`, `mr`, `by_alloc`) are reused later.
Each recipe says in one or two sentences why you would do it, shows the code, and then sets the R 5.3-4 numbers beside the Julia numbers.

The data are three sets from the metadat collection: the 13 BCG vaccine trials (`dat.bcg`, counts of tuberculosis cases), nine studies of specialist stroke care (`dat.normand1999`, means and standard deviations of the length of hospital stay) and 100 effect sizes from 17 studies on the association between recidivism and mental health (`dat.assink2016`).

Versions: R metafor 5.3-4, Julia Metafor.

## Setup

Julia

```julia
# Fifteen short recipes for common meta-analysis tasks, each a few lines
using Metafor, Metadat, DataFrames
using Metafor: forest_trace, funnel_trace, addpoly_rma, render_trace

bcg = DataFrame(Metadat.dat_bcg())   # 13 BCG vaccine trials
```

R

```r
# Fifteen short recipes for common meta-analysis tasks, each a few lines
library(metafor)   # also loads the metadat datasets
```

## 1. Compute effect sizes from 2x2 counts

Each trial reports how many people fell ill in the vaccinated and in the control group. `escalc` turns the four counts into a log risk ratio `yi` and its sampling variance `vi`. In Julia the two new columns are added to the DataFrame.

Julia

```julia
# 1. Effect sizes from 2x2 counts: log risk ratios (columns are given by name), added to the DataFrame
es = escalc("RR"; ai = :tpos, bi = :tneg, ci = :cpos, di = :cneg, data = bcg)
dat = transform(bcg, [:author, :year] => ByRow((a, y) -> "$a $y") => :label)
dat.yi, dat.vi = es.yi, es.vi
```

R

```r
# 1. Effect sizes from 2x2 counts: log risk ratios for the 13 BCG vaccine trials
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg,
              slab = paste(author, year))
```

Result (log risk ratios), value by value in R and Julia:

| Recipe 1: log risk ratios | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| yi, Aronson 1948 | -0.889311 | -0.889311 | 4.4e-16 | ok |
| vi, Aronson 1948 | 0.325585 | 0.325585 | 3.3e-16 | ok |
| yi, Ferguson & Simes 1949 | -1.58539 | -1.58539 | 6.7e-16 | ok |
| vi, Ferguson & Simes 1949 | 0.194581 | 0.194581 | 1.7e-16 | ok |
| yi, Comstock et al 1976 | -0.0173139 | -0.0173139 | 1.4e-17 | ok |
| vi, Comstock et al 1976 | 0.0714047 | 0.0714047 | 0 | ok |

## 2. Pool the studies and report a risk ratio

The model is fitted on the log scale, where the sampling distribution is close to normal, and the result is moved back to the risk ratio scale for reporting. Here the pooled risk ratio is 0.49 (95% CI 0.34 to 0.70): on average the vaccine about halves the risk.

Julia

```julia
# 2. Pool with a random-effects model and report the result as a risk ratio
res = rma(dat.yi, dat.vi; slab = dat.label)
pred = predict(res; transf = exp, digits = 3)
display(pred)
```

R

```r
# 2. Pool with a random-effects model and report the result as a risk ratio
res <- rma(yi, vi, data = dat)
pred <- predict(res, transf = exp, digits = 3)
pred
```

Result (pooled result), value by value in R and Julia:

| Recipe 2: pooled result | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 4.7e-16 | ok |
| tau^2 (REML) | 0.313243 | 0.313243 | 5.6e-17 | ok |
| I^2 (%) | 92.2214 | 92.2214 | 1.4e-14 | ok |
| Pooled risk ratio | 0.489421 | 0.489421 | 1.1e-16 | ok |
| 95% CI, lower | 0.344074 | 0.344074 | 6.1e-16 | ok |
| 95% CI, upper | 0.696166 | 0.696166 | 5.6e-16 | ok |

## 3. Give a prediction interval

The confidence interval describes the average effect. The prediction interval describes where the true effect of one new, comparable trial may lie, and it is much wider when the trials disagree. Here it runs from 0.15 to 1.55, so a new trial with no benefit at all would not be surprising. `predict` returns both intervals in one call.

Julia

```julia
# 3. Prediction interval: where the true effect of a new study is expected to fall
println(pred.pi_lb, " ", pred.pi_ub)
```

R

```r
# 3. Prediction interval: where the true effect of a new study is expected to fall
c(pred$pi.lb, pred$pi.ub)
```

Result (prediction interval), value by value in R and Julia:

| Recipe 3: prediction interval | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| 95% prediction interval, lower (risk ratio) | 0.154634 | 0.154634 | 7.8e-16 | ok |
| 95% prediction interval, upper (risk ratio) | 1.54903 | 1.54903 | 3.1e-15 | ok |

## 4. Report heterogeneity with confidence intervals

A point estimate of `tau^2` or `I^2` from 13 trials is imprecise, and the interval says how imprecise. `confint` gives Q-profile intervals: `I^2` is 92% with a 95% CI from 82% to 98%.

Julia

```julia
# 4. Confidence intervals for tau^2, tau, I^2 and H^2, as a DataFrame
het = confint(res)
het_tab = DataFrame(quantity = ["tau2", "tau", "I2", "H2"], estimate = het.random[:, 1],
                    ci_lb = het.random[:, 2], ci_ub = het.random[:, 3])
println(het_tab)
```

R

```r
# 4. Confidence intervals for tau^2, tau, I^2 and H^2
het <- confint(res)
het
```

Result (heterogeneity), value by value in R and Julia:

| Recipe 4: heterogeneity | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| tau^2: estimate | 0.313243 | 0.313243 | 5.6e-17 | ok |
| tau^2: 95% CI, lower | 0.119695 | 0.119695 | 1.2e-16 | ok |
| tau^2: 95% CI, upper | 1.11149 | 1.11149 | 6.7e-16 | ok |
| tau: estimate | 0.559681 | 0.559681 | 2.2e-16 | ok |
| tau: 95% CI, lower | 0.34597 | 0.34597 | 6.7e-16 | ok |
| tau: 95% CI, upper | 1.05427 | 1.05427 | 1.8e-15 | ok |
| I^2 (%): estimate | 92.2214 | 92.2214 | 1.4e-14 | ok |
| I^2 (%): 95% CI, lower | 81.9177 | 81.9177 | 8.5e-14 | ok |
| I^2 (%): 95% CI, upper | 97.6781 | 97.6781 | 4.3e-14 | ok |
| H^2: estimate | 12.8558 | 12.8558 | 4.3e-14 | ok |
| H^2: 95% CI, lower | 5.53028 | 5.53028 | 5.3e-15 | ok |
| H^2: 95% CI, upper | 43.068 | 43.068 | 7.1e-15 | ok |

## 5. Pool odds ratios instead of risk ratios

Only the `measure` changes. The other measures for 2x2 tables work the same way (`"RD"` for risk differences, `"AS"` for the arcsine difference, `"PETO"` for Peto's odds ratio).

Julia

```julia
# 5. Pool odds ratios instead: change the measure, keep everything else
es_or = escalc("OR"; ai = :tpos, bi = :tneg, ci = :cpos, di = :cneg, data = bcg)
res_or = rma(es_or.yi, es_or.vi)
display(predict(res_or; transf = exp, digits = 3))
```

R

```r
# 5. Pool odds ratios instead: change the measure, keep everything else
dat_or <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res_or <- rma(yi, vi, data = dat_or)
predict(res_or, transf = exp, digits = 3)
```

Result (odds ratios), value by value in R and Julia:

| Recipe 5: odds ratios | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled log odds ratio | -0.745178 | -0.745178 | 1.1e-16 | ok |
| Standard error | 0.186028 | 0.186028 | 2.8e-16 | ok |
| tau^2 (REML) | 0.337772 | 0.337772 | 3.9e-16 | ok |
| Pooled odds ratio | 0.47465 | 0.47465 | 5.6e-16 | ok |
| 95% CI, lower | 0.32963 | 0.32963 | 6.1e-16 | ok |
| 95% CI, upper | 0.683472 | 0.683472 | 6.7e-16 | ok |

## 6. Test moderators and predict at chosen values

Moderators go into `mods` as a formula. The omnibus test of the two slopes is requested with `btt` (coefficients are numbered from 1 in R and Julia, the intercept being number 1). `predict` with `newmods` gives the expected effect at chosen values: one row per scenario, one column per moderator, in the order of the formula. At latitude 20 the predicted risk ratio is 0.71, at latitude 40 it is 0.40.

Julia

```julia
# 6. Test moderators and predict at chosen values (latitude 20 and 40 degrees, year 1970)
mr = rma(dat.yi, dat.vi; mods = "~ ablat + year", data = dat)
display(anova(mr; btt = [2, 3]))
pred_mr = predict(mr; newmods = [20 1970; 40 1970], transf = exp)
display(pred_mr)
```

R

```r
# 6. Test moderators and predict at chosen values (latitude 20 and 40 degrees, year 1970)
mr <- rma(yi, vi, mods = ~ ablat + year, data = dat)
anova(mr, btt = 2:3)
pred_mr <- predict(mr, newmods = cbind(ablat = c(20, 40), year = 1970), transf = exp)
pred_mr
```

Result (moderators), value by value in R and Julia:

| Recipe 6: moderators | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Intercept | -3.54551 | -3.54551 | 3.2e-11 | ok |
| Coefficient of ablat | -0.0280113 | -0.0280113 | 8.2e-15 | ok |
| Coefficient of year | 0.00190756 | 0.00190756 | 1.6e-14 | ok |
| QM for ablat and year (2 df) | 12.2043 | 12.2043 | 9.0e-12 | ok |
| p value of QM | 0.00223811 | 0.00223811 | 1.0e-14 | ok |
| Latitude 20, year 1970: predicted risk ratio | 0.706209 | 0.706209 | 6.5e-14 | ok |
| Latitude 20, year 1970: 95% CI, lower | 0.514907 | 0.514907 | 1.5e-13 | ok |
| Latitude 20, year 1970: 95% CI, upper | 0.968585 | 0.968585 | 1.0e-13 | ok |
| Latitude 40, year 1970: predicted risk ratio | 0.403302 | 0.403302 | 2.8e-14 | ok |
| Latitude 40, year 1970: 95% CI, lower | 0.295635 | 0.295635 | 1.2e-13 | ok |
| Latitude 40, year 1970: 95% CI, upper | 0.550179 | 0.550179 | 3.1e-13 | ok |

## 7. Estimate subgroups and test whether they differ

Two questions are answered separately. Fitting the model within each subgroup gives one estimate (and one `tau^2`) per subgroup. Using the grouping variable as a moderator gives a test of whether the subgroup means differ, with one common `tau^2`. Here the test gives QM = 1.77 on 2 degrees of freedom (p = 0.41): no clear evidence that the allocation method matters. The split uses `split` in R and `groupby` with `combine` in DataFrames.

Julia

```julia
# 7. Subgroups: one estimate per allocation method (groupby and combine), and a test of whether they differ
by_alloc = Dict(key.alloc => rma(g.yi, g.vi) for (key, g) in pairs(groupby(dat, :alloc)))
sub_tab = combine(groupby(dat, :alloc)) do g
    m = rma(g.yi, g.vi)
    (k = m.k, estimate = m.beta[1], se = m.se[1], tau2 = m.tau2)
end
println(sub_tab)
sub = rma(dat.yi, dat.vi; mods = "~ alloc", data = dat)
println(sub.QM, " ", sub.QMp)
```

R

```r
# 7. Subgroups: one estimate per allocation method, and a test of whether they differ
by_alloc <- lapply(split(dat, dat$alloc), function(d) rma(yi, vi, data = d))
sapply(by_alloc, function(m) c(k = m$k, estimate = coef(m), se = m$se, tau2 = m$tau2))
sub <- rma(yi, vi, mods = ~ alloc, data = dat)
c(QM = sub$QM, p = sub$QMp)
```

Result (subgroups), value by value in R and Julia:

| Recipe 7: subgroups | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| alternate: number of trials | 2 | 2 | 0 | ok |
| alternate: pooled log risk ratio | -0.540793 | -0.540793 | 6.7e-16 | ok |
| alternate: standard error | 0.281602 | 0.281602 | 5.6e-17 | ok |
| alternate: tau^2 | 0.132577 | 0.132577 | 1.4e-16 | ok |
| random: number of trials | 7 | 7 | 0 | ok |
| random: pooled log risk ratio | -0.970964 | -0.970964 | 2.2e-16 | ok |
| random: standard error | 0.275956 | 0.275956 | 1.1e-16 | ok |
| random: tau^2 | 0.392527 | 0.392527 | 4.4e-16 | ok |
| systematic: number of trials | 4 | 4 | 0 | ok |
| systematic: pooled log risk ratio | -0.424207 | -0.424207 | 3.9e-16 | ok |
| systematic: standard error | 0.359745 | 0.359745 | 2.2e-16 | ok |
| systematic: tau^2 | 0.400346 | 0.400346 | 5.6e-17 | ok |
| QM, test of subgroup differences (2 df) | 1.76751 | 1.76751 | 4.7e-15 | ok |
| p value of QM | 0.413228 | 0.413228 | 5.6e-17 | ok |

## 8. Compare two nested models

A likelihood ratio test of fixed effects needs both models fitted by maximum likelihood (`method = "ML"`), because REML likelihoods of models with different moderators are not comparable. Adding latitude improves the fit clearly (statistic 9.96, p = 0.0016).

Julia

```julia
# 8. Compare two nested models with a likelihood ratio test (both fitted by maximum likelihood)
full = rma(dat.yi, dat.vi; mods = "~ ablat", data = dat, method = "ML")
reduced = rma(dat.yi, dat.vi; method = "ML")
lrt = anova(full, reduced)
display(lrt)
```

R

```r
# 8. Compare two nested models with a likelihood ratio test (both fitted by maximum likelihood)
full    <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML")
reduced <- rma(yi, vi, data = dat, method = "ML")
lrt <- anova(full, reduced)
lrt
```

Result (likelihood ratio test), value by value in R and Julia:

| Recipe 8: likelihood ratio test | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Likelihood ratio statistic (1 df) | 9.95882 | 9.95882 | 5.3e-15 | ok |
| p value | 0.0016008 | 0.0016008 | 5.2e-18 | ok |

## 9. Leave one study out at a time

The model is refitted 13 times, each time without one trial. If one row stands apart, the result depends on a single study. Here the pooled log risk ratio stays between -0.79 and -0.63, so no single trial drives the conclusion.

Julia

```julia
# 9. Leave one study out at a time, collected in a DataFrame
l1o = leave1out(res)
l1o_tab = DataFrame(left_out = dat.label, estimate = l1o.estimate, se = l1o.se, tau2 = l1o.tau2, I2 = l1o.I2)
println(l1o_tab)
```

R

```r
# 9. Leave one study out at a time
l1o <- leave1out(res)
l1o
```

Result (leave one out), value by value in R and Julia:

| Recipe 9: leave one out | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Pooled log risk ratio without Aronson 1948 | -0.707084 | -0.707084 | 3.3e-16 | ok |
| Pooled log risk ratio without Ferguson & Simes 1949 | -0.654031 | -0.654031 | 0 | ok |
| Pooled log risk ratio without Rosenthal et al 1960 | -0.685554 | -0.685554 | 1.1e-16 | ok |
| Pooled log risk ratio without Hart & Sutherland 1977 | -0.628409 | -0.628409 | 3.3e-16 | ok |
| Pooled log risk ratio without Frimodt-Moller et al 1973 | -0.76417 | -0.76417 | 4.4e-16 | ok |
| Pooled log risk ratio without Stein & Aronson 1953 | -0.710877 | -0.710877 | 3.3e-16 | ok |
| Pooled log risk ratio without Vandiviere et al 1973 | -0.655248 | -0.655248 | 2.2e-16 | ok |
| Pooled log risk ratio without TPT Madras 1980 | -0.794768 | -0.794768 | 1.1e-16 | ok |
| Pooled log risk ratio without Coetzee & Berjak 1968 | -0.741197 | -0.741197 | 3.3e-16 | ok |
| Pooled log risk ratio without Rosenthal et al 1961 | -0.653033 | -0.653033 | 2.2e-16 | ok |
| Pooled log risk ratio without Comstock et al 1974 | -0.757859 | -0.757859 | 1.1e-16 | ok |
| Pooled log risk ratio without Comstock & Webster 1969 | -0.759812 | -0.759812 | 0 | ok |
| Pooled log risk ratio without Comstock et al 1976 | -0.777536 | -0.777536 | 2.2e-16 | ok |
| Smallest tau^2 over the 13 fits | 0.262758 | 0.262758 | 2.8e-16 | ok |
| Largest tau^2 over the 13 fits | 0.359554 | 0.359554 | 1.7e-16 | ok |

## 10. Show the weight of each study

In a random-effects model the weights are `1 / (vi + tau^2)`, scaled to sum to 100. With large heterogeneity they are far more equal than the trial sizes suggest: the largest weight here is 10.2% and the smallest 3.8%.

Julia

```julia
# 10. Weight of each study in percent
w = weights(res)
println(DataFrame(trial = dat.label, weight = round.(w; digits = 1)))
```

R

```r
# 10. Weight of each study in percent
w <- weights(res)
round(w, 1)
```

Result (weights (%)), value by value in R and Julia:

| Recipe 10: weights (%) | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Aronson 1948 | 5.05948 | 5.05948 | 4.4e-15 | ok |
| Ferguson & Simes 1949 | 6.36468 | 6.36468 | 3.6e-15 | ok |
| Rosenthal et al 1960 | 4.43603 | 4.43603 | 8.9e-16 | ok |
| Hart & Sutherland 1977 | 9.69875 | 9.69875 | 1.8e-15 | ok |
| Frimodt-Moller et al 1973 | 8.86846 | 8.86846 | 0 | ok |
| Stein & Aronson 1953 | 10.0957 | 10.0957 | 3.4e-14 | ok |
| Vandiviere et al 1973 | 6.02718 | 6.02718 | 3.6e-15 | ok |
| TPT Madras 1980 | 10.1894 | 10.1894 | 4.8e-14 | ok |
| Coetzee & Berjak 1968 | 8.74313 | 8.74313 | 0 | ok |
| Rosenthal et al 1961 | 8.36761 | 8.36761 | 3.6e-15 | ok |
| Comstock et al 1974 | 9.92503 | 9.92503 | 3.6e-15 | ok |
| Comstock & Webster 1969 | 3.82163 | 3.82163 | 4.4e-16 | ok |
| Comstock et al 1976 | 8.40285 | 8.40285 | 3.6e-15 | ok |

## 11. Compute standardized mean differences

For two-group studies that report means, standard deviations and sample sizes. `"SMD"` is the bias-corrected standardized mean difference (Hedges' g); `"MD"` gives the raw mean difference and `"ROM"` the log ratio of means. Both languages warn that some values are larger than 2 in absolute size, which is a prompt to check that standard deviations and not standard errors were entered. In this dataset the large values are real.

Julia

```julia
# 11. Standardized mean differences from means, standard deviations and group sizes
normand = DataFrame(Metadat.dat_normand1999())
es_n = escalc("SMD"; m1i = :m1i, sd1i = :sd1i, n1i = :n1i, m2i = :m2i, sd2i = :sd2i, n2i = :n2i, data = normand)
res_n = rma(es_n.yi, es_n.vi)
```

R

```r
# 11. Standardized mean differences from means, standard deviations and group sizes
dat_n <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i,
                data = dat.normand1999)
res_n <- rma(yi, vi, data = dat_n)
```

Result (standardized mean differences), value by value in R and Julia:

| Recipe 11: standardized mean differences | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| yi, first study | -0.35517 | -0.35517 | 1.1e-16 | ok |
| yi, ninth study | 0.289556 | 0.289556 | 1.1e-16 | ok |
| Pooled standardized mean difference | -0.537108 | -0.537108 | 3.0e-15 | ok |
| Standard error | 0.308661 | 0.308661 | 5.7e-15 | ok |
| tau^2 (REML) | 0.790843 | 0.790843 | 2.9e-14 | ok |

## 12. Combine several effect sizes from the same study

When a study contributes several effect sizes from the same participants, a simple and transparent option is to combine them into one value per study, assuming a correlation among them (0.6 here; try other values as a sensitivity analysis). The alternative that keeps all rows is a multilevel model (`rma.mv` / `rma_mv`). `aggregate` works on an effect size object, so in Julia the data frame is first passed through `escalc` with `measure` `"GEN"` to mark the `yi` and `vi` columns.

Julia

```julia
# 12. Several effect sizes per study: combine them into one per study (assumed correlation 0.6)
assink = DataFrame(Metadat.dat_assink2016())
es_a = escalc("GEN"; yi = :yi, vi = :vi, data = assink)   # mark yi and vi as effect sizes and variances
agg = aggregate(es_a; cluster = assink.study, rho = 0.6)
res_agg = rma(agg.yi, agg.vi)
println(size(assink, 1), " ", length(agg.yi))   # Metafor and DataFrames both export nrow, so size() is used here
```

R

```r
# 12. Several effect sizes per study: combine them into one per study (assumed correlation 0.6)
agg <- aggregate(dat.assink2016, cluster = study, rho = 0.6)
res_agg <- rma(yi, vi, data = agg)
c(rows_before = nrow(dat.assink2016), rows_after = nrow(agg))
```

Result (aggregated effect sizes), value by value in R and Julia:

| Recipe 12: aggregated effect sizes | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Rows before | 100 | 100 | 0 | ok |
| Rows after (studies) | 17 | 17 | 0 | ok |
| Aggregated yi, study 1 | 0.162877 | 0.162877 | 3.3e-16 | ok |
| Aggregated vi, study 1 | 0.0196967 | 0.0196967 | 2.8e-17 | ok |
| Sum of the 17 aggregated yi | 5.92595 | 5.92595 | ≤ 5.3e-15 | ok |
| Sum of the 17 aggregated vi | 0.591151 | 0.591151 | ≤ 2.2e-16 | ok |
| Pooled estimate from the aggregated data | 0.284472 | 0.284472 | 3.9e-16 | ok |
| Standard error | 0.0801323 | 0.0801323 | 6.9e-17 | ok |
| tau^2 (REML) | 0.0838899 | 0.0838899 | 1.5e-16 | ok |

## 13. Reshape between one row per study and one row per group

Arm-based models and network meta-analyses want one row per group; contrast-based analyses want one row per study. `to.long` (`to_long`) and `to.wide` (`to_wide`) move between the two layouts. In Julia the result is a small R-style frame, turned into a DataFrame in one line.

Julia

```julia
# 13. Reshape: one row per study to one row per group, and back
long = to_long("RR"; ai = :tpos, bi = :tneg, ci = :cpos, di = :cneg, data = bcg)
asdf(f) = DataFrame([n => (hasproperty(c, :levels) ? c.levels[c.codes] : c) for (n, c) in zip(f.names, f.columns)])   # factor columns become their labels
println(first(asdf(long), 4))
wide = to_wide(long; study = "study", grp = "group", grpvars = ["out1", "out2"])
println(first(asdf(wide), 2))
```

R

```r
# 13. Reshape: one row per study to one row per group, and back
long <- to.long(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
head(long, 4)
wide <- to.wide(long, study = "study", grp = "group", grpvars = c("out1", "out2"))
head(wide, 2)
```

Result (reshaped tables), value by value in R and Julia:

| Recipe 13: reshaped tables | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Long table: rows | 26 | 26 | 0 | ok |
| Long table: columns | 13 | 13 | 0 | ok |
| Long table: sum of out1 (all tuberculosis cases) | 2575 | 2575 | 0 | ok |
| Wide table: rows | 13 | 13 | 0 | ok |
| Wide table: columns | 19 | 19 | 0 | ok |
| Wide table: sum of out1.2 (cases in the control groups) | 1510 | 1510 | 0 | ok |

## 14. Export a table of results

Collect what you want to report in a data frame and write it with the usual tool of the language: `write.csv` or a delimited-file writer. The file can then go into a manuscript table or a supplementary file.

Julia

```julia
# 14. Export a table of results to a CSV file (DelimitedFiles is a standard library; CSV.jl works as well)
using DelimitedFiles
tab = DataFrame(term = ["intercept", "ablat", "year"], estimate = mr.beta, se = mr.se, zval = mr.zval,
                pval = mr.pval, ci_lb = mr.ci_lb, ci_ub = mr.ci_ub)
writedlm("results_table_Julia.csv", vcat(permutedims(names(tab)), Matrix(tab)), ',')
```

R

```r
# 14. Export a table of results to a CSV file
tab <- data.frame(term = rownames(mr$beta), estimate = c(mr$beta), se = mr$se, zval = mr$zval,
                  pval = mr$pval, ci.lb = mr$ci.lb, ci.ub = mr$ci.ub)
write.csv(tab, "results_table_R.csv", row.names = FALSE)
```

Result (numbers read back from the CSV file), value by value in R and Julia:

| Recipe 14: numbers read back from the CSV file | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| estimate, intercept | -3.54551 | -3.54551 | 3.2e-11 | ok |
| standard error, intercept | 29.0959 | 29.0959 | 1.1e-11 | ok |
| p value, intercept | 0.903013 | 0.903013 | 8.5e-13 | ok |
| estimate, ablat | -0.0280113 | -0.0280113 | 8.2e-15 | ok |
| standard error, ablat | 0.010234 | 0.010234 | 3.7e-15 | ok |
| p value, ablat | 0.00619893 | 0.00619893 | 3.4e-14 | ok |
| estimate, year | 0.00190756 | 0.00190756 | 1.6e-14 | ok |
| standard error, year | 0.0146838 | 0.0146838 | 5.3e-15 | ok |
| p value, year | 0.896639 | 0.896639 | 8.4e-13 | ok |

## 15. Draw a forest plot with subgroup rows, and a funnel plot

`addpoly` adds a summary polygon for any fitted model in a row of your choice, so the subgroup estimates from recipe 7 can sit under the overall estimate. `ylim` leaves room for the extra rows. The funnel plot puts the effect size against its standard error; with 13 heterogeneous trials it should be read with care.

Julia

```julia
# 15. Forest plot with one extra row per subgroup, and a funnel plot
r = forest_trace(res; atransf = exp, at = log.([0.05, 0.25, 1, 4]), xlim = [-8, 6], ylim = [-4.5, 16],
                 header = ["Trial", "Risk ratio [95% CI]"], mlab = "All trials (random effects)",
                 xlab = "Risk ratio (log scale)", cex = 0.85)
addpoly_rma(by_alloc["random"]; row = -2.5, mlab = "Random allocation", cex = 0.85, rec = r.rec)
addpoly_rma(by_alloc["alternate"]; row = -3.5, mlab = "Alternate allocation", cex = 0.85, rec = r.rec)
render_trace(r.rec.calls; file = "forest_Julia.png", size = (900, 650))
f = funnel_trace(res; xlab = "Log risk ratio")
render_trace(f.rec.calls; file = "funnel_Julia.png", size = (700, 600))
```

R

```r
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

Forest plot, drawn in Julia:

![Forest plot of the BCG trials with two subgroup rows, drawn in Julia](forest_Julia.png)

Forest plot, drawn in R:

![Forest plot of the BCG trials with two subgroup rows, drawn in R](forest_R.png)

Funnel plot, drawn in Julia:

![Funnel plot of the BCG trials, drawn in Julia](funnel_Julia.png)

Funnel plot, drawn in R:

![Funnel plot of the BCG trials, drawn in R](funnel_R.png)

The two forest plots and the two funnel plots show the same numbers. Fonts, spacing and the size of the drawing area differ, because each language uses its own graphics system (base R graphics and CairoMakie).

## Agreement across languages

The tables above set the R 5.3-4 value beside the Julia value for 117 quantities. The largest absolute difference from R in any of them is 3.2e-11; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Julia.json`.
The largest differences (about 3e-11) are in the meta-regression with `year` as a moderator, where the intercept is large and its standard error is about 29, so the same relative accuracy gives a larger absolute difference.

## Notes

- Language idioms used above. Julia: `escalc` accepts column names as symbols (`ai = :tpos`), and the `yi` and `vi` vectors are added to the DataFrame.
- Tested differences from R that you may run into:
  - Julia: `DataFrame(es)` on the result of `escalc` raises an error (the effect size object is not a Tables.jl table), so the recipes take `es.yi` and `es.vi`.
  - Julia: `Metafor` and `DataFrames` both export a function called `nrow`, so a bare `nrow(df)` is ambiguous when both are loaded. Use `size(df, 1)` or `DataFrames.nrow(df)`.
  - Julia: `to_long` returns the count columns as floating point numbers (`4.0`), where R keeps integers. The values are the same.
  - Julia: `aggregate` needs an effect size object, as in R (where the method belongs to the `escalc` class). A plain Julia DataFrame is rejected with an error.
- Not yet available: nothing needed for these recipes is missing from the Julia version. Every call on this page was run in both languages.
- The scripts that produced the saved results (`recipes.R`, `recipes.jl`) run the display snippets (`show_recipes.R`, `show_recipes.jl`) and write the numbers to a results file. The Julia figures need CairoMakie.

## Source of the idea

Inspired by the tips and FAQ pages of the metafor project website (https://www.metafor-project.org/doku.php/tips and https://www.metafor-project.org/doku.php/faq); see the original for the R version. The selection of recipes, the text, the code and the figures here are our own.
