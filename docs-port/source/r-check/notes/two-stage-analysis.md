# Numbers checked against R: Two-stage analysis versus linear mixed-effects models

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Two-stage analysis versus linear mixed-effects models</p>
```

This page is for readers who want to see how closely the numbers of [Two-stage analysis versus linear mixed-effects models](../../notes/two-stage-analysis.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Two-stage analysis versus linear mixed-effects models](../../notes/two-stage-analysis.md)

```{raw} html
<p class="count-line" data-n="25" data-big="2.0e-05" data-bad="5"><strong>Values listed on this page: 25</strong> (Python beside R, in the tables below). Largest difference 2.0e-05; 5 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Two-stage analysis versus a linear mixed-effects model for longitudinal data (simulated growth data)
library(metafor)
library(nlme)

growth <- read.csv("growth.csv")       # columns: subject, age (years since baseline, 0 to 6), y; 24 subjects, 4 occasions each

# One-stage approach: random intercept and random slope per subject, REML
fit_lme <- lme(fixed = y ~ age, data = growth, random = ~ 1 + age | subject, method = "REML")
summary(fit_lme)

# Stage 1: one least-squares line per subject (split the data, fit each piece)
ids <- unique(growth$subject)
pieces <- split(growth, factor(growth$subject, levels = ids))
line_fits <- lapply(pieces, function(d) lm(y ~ age, data = d))
est <- unlist(lapply(line_fits, coef), use.names = FALSE)    # intercept, slope, intercept, slope, ...
Vs <- bldiag(lapply(line_fits, vcov))                        # 48 x 48 block-diagonal sampling covariance matrix
long <- data.frame(id = rep(ids, each = 2), term = rep(c("intercept", "slope"), times = length(ids)), est = est)

# Stage 2: multivariate meta-analysis of the 48 coefficients
# (coefficient type as the only moderator, no common intercept, unstructured covariance of the true coefficients)
fit_ts <- rma.mv(yi = est, V = Vs, mods = ~ 0 + term, random = ~ term | id, struct = "UN", data = long, method = "REML")
fit_ts

# Residual SD as seen from stage 1: root of the average within-subject residual variance
sqrt(mean(sapply(line_fits, sigma)^2))

# Figure: subject profiles, with the average line from each approach
png("two-stage_R.png", width = 7, height = 4.5, units = "in", res = 200)
plot(range(growth$age), range(growth$y), type = "n", xlab = "Time (years since baseline)", ylab = "Outcome (mm)")
for (d in pieces) lines(d$age, d$y, col = "grey70")
abline(coef = fixef(fit_lme), lwd = 3, col = "black")
abline(coef = coef(fit_ts), lwd = 3, lty = 2, col = "firebrick")
legend("topleft", c("Subjects", "Mixed-effects model", "Two-stage analysis"), col = c("grey70", "black", "firebrick"), lty = c(1, 1, 2), lwd = c(1, 3, 3), bty = "n")
dev.off()
```

## Python beside R

### One-stage mixed-effects model (REML)

| One-stage mixed-effects model (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Average intercept | 22.0575 | 22.0575 | 2.8e-14 | ok |
| Average slope | 0.556688 | 0.556688 | 1.4e-15 | ok |
| SE of the intercept | 0.442141 | 0.442138 | 3.0e-06 | DIFFERENCE over 1e-6 |
| SE of the slope | 0.0878931 | 0.087893 | 4.3e-08 | ok |
| SD of the subject intercepts | 1.80458 | 1.80456 | 2.0e-05 | DIFFERENCE over 1e-6 |
| SD of the subject slopes | 0.287902 | 0.2879 | 1.6e-06 | DIFFERENCE over 1e-6 |
| Correlation of intercepts and slopes | 0.285335 | 0.285346 | 1.1e-05 | DIFFERENCE over 1e-6 |
| Residual SD | 1.4319 | 1.43191 | 5.0e-06 | DIFFERENCE over 1e-6 |

### Stage 1: separate regressions

| Stage 1: separate regressions | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of subjects | 24 | 24 | 0 | ok |
| Dimension of the block-diagonal V | 48 | 48 | 0 | ok |
| Sum of all elements of V | 22.1439 | 22.1439 | 0 | ok |
| V[1, 1], variance of the first intercept | 2.17876 | 2.17876 | 4.9e-15 | ok |
| V[1, 2], covariance within subject 1 | -0.466877 | -0.466877 | 1.1e-15 | ok |
| Subject 1: intercept | 25.868 | 25.868 | 3.6e-15 | ok |
| Subject 1: slope | 0.6115 | 0.6115 | 1.3e-15 | ok |
| Residual SD, root of the mean within-subject variance | 1.43191 | 1.43191 | 1.8e-15 | ok |

### Stage 2: multivariate meta-analysis (REML, struct UN)

| Stage 2: multivariate meta-analysis (REML, struct UN) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of coefficients (k) | 48 | 48 | 0 | ok |
| Average intercept | 22.0487 | 22.0487 | 7.7e-12 | ok |
| Average slope | 0.566273 | 0.566273 | 9.6e-13 | ok |
| SE of the intercept | 0.420979 | 0.420979 | 4.0e-11 | ok |
| SE of the slope | 0.100018 | 0.100018 | 1.9e-11 | ok |
| SD of the true intercepts | 1.7978 | 1.7978 | 2.1e-10 | ok |
| SD of the true slopes | 0.410931 | 0.410931 | 1.1e-10 | ok |
| Correlation of true intercepts and slopes | -0.0956294 | -0.0956294 | 9.8e-11 | ok |
| Log-likelihood | -64.5046 | -64.5046 | 2.8e-14 | ok |

### One approach against the other (R values)

| Quantity (R values) | Mixed-effects model | Two-stage analysis | Two-stage minus mixed |
|---|---|---|---|
| Average intercept | 22.0575 | 22.0487 | -0.0088 |
| Average slope | 0.5567 | 0.5663 | +0.0096 |
| SE of the intercept | 0.4421 | 0.4210 | -0.0212 |
| SE of the slope | 0.0879 | 0.1000 | +0.0121 |
| SD of the intercepts | 1.8046 | 1.7978 | -0.0068 |
| SD of the slopes | 0.2879 | 0.4109 | +0.1230 |
| Correlation | 0.2853 | -0.0956 | -0.3810 |
| Residual SD | 1.43191 | 1.43191 | +0.00000 |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Subject profiles with the two average lines, drawn in R](../../notes/two-stage-analysis_files/two-stage_R.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 25 quantities. The largest absolute difference from R in any of them is 2.0e-05; 5 of them differ by more than the tolerance of 1e-6.
The differences are not spread evenly. Everything computed in closed form (stage 1 regressions, V, the coefficients) and the stage 2 fits by `rma.mv()` agree to 2.1e-10 or better. The
mixed-effects block carries all the larger differences, up to 2.0e-05: the variance components of a mixed model are found by a numerical optimiser, and nlme and statsmodels stop at slightly different
points, so SDs, the correlation and the standard errors agree to within about four or five decimal places, not to six. The average intercept and slope agree to rounding error because the design is balanced (the same four time points for every subject), in which case the fixed effects do not depend on the variance components.
The tolerance in the check column is 1e-6 for every row. All values were produced by the scripts in this folder.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
