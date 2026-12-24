# Numbers checked against R: Models with multiple factors and their interactions

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Models with multiple factors and their interactions</p>
```

This page is for readers who want to see how closely the numbers of [Models with multiple factors and their interactions](../../notes/multiple-factors-interactions.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Models with multiple factors and their interactions](../../notes/multiple-factors-interactions.md)

```{raw} html
<p class="count-line" data-n="80" data-big="8.5e-14" data-bad="0"><strong>Values listed on this page: 80</strong> (Python beside R, in the tables below). Largest difference 8.5e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Two factors and their interaction in a meta-regression: the teacher-expectancy trials
library(metafor)
dat <- dat.raudenbush1985
dat$contact <- ifelse(dat$weeks >= 3, "long", "short")   # prior contact: three weeks or more, or less
dat$cell <- paste(dat$contact, dat$tester, sep = "/")      # the four combinations of the two factors

table(dat$contact, dat$tester)                             # every combination is observed

# Main effects only, and main effects plus the interaction (REML)
res_add <- rma(yi, vi, mods = ~ contact + tester, data = dat, method = "REML")
res_int <- rma(yi, vi, mods = ~ contact * tester, data = dat, method = "REML")
res_int

# Is the interaction needed? Wald test of its coefficient, and a likelihood ratio test (needs ML)
anova(res_int, btt = 4)
anova(rma(yi, vi, mods = ~ contact * tester, data = dat, method = "ML"),
      rma(yi, vi, mods = ~ contact + tester, data = dat, method = "ML"))

# Cell means: one coefficient per combination of the factors
res_cell <- rma(yi, vi, mods = ~ 0 + cell, data = dat, method = "REML")
res_cell

# All pairwise comparisons of the four cells, with Holm adjustment
X <- pairmat(res_cell, btt = 1:4)
anova(res_cell, X = X, adjust = "holm")

# Predicted effect in each combination from the interaction model (columns: short, blind, short x blind)
predict(res_int, newmods = rbind(c(0, 0, 0), c(0, 1, 0), c(1, 0, 0), c(1, 1, 1)))

# A factor crossed with a continuous moderator: separate slopes of weeks for each tester type
res_wt <- rma(yi, vi, mods = ~ weeks * tester, data = dat, method = "REML")
res_wt
```

## Python beside R

### Number of trials in each combination

| Number of trials in each combination | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Contact / tester: long/aware | 6 | 6 | 0 | ok |
| Contact / tester: long/blind | 2 | 2 | 0 | ok |
| Contact / tester: short/aware | 4 | 4 | 0 | ok |
| Contact / tester: short/blind | 7 | 7 | 0 | ok |

### Interaction model (REML): contact * tester

| Interaction model (REML): contact * tester | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept (long contact, aware tester): estimate | -0.0845731 | -0.0845731 | 1.2e-16 | ok |
| Intercept (long contact, aware tester): standard error | 0.0730271 | 0.0730271 | 1.4e-17 | ok |
| Intercept (long contact, aware tester): p value | 0.246821 | 0.246821 | 2.8e-16 | ok |
| Short minus long contact, aware testers: estimate | 0.329944 | 0.329944 | 9.4e-16 | ok |
| Short minus long contact, aware testers: standard error | 0.118958 | 0.118958 | 4.2e-17 | ok |
| Short minus long contact, aware testers: p value | 0.00554381 | 0.00554381 | 4.3e-17 | ok |
| Blind minus aware testers, long contact: estimate | 0.0508605 | 0.0508605 | 2.9e-16 | ok |
| Blind minus aware testers, long contact: standard error | 0.133157 | 0.133157 | 1.4e-16 | ok |
| Blind minus aware testers, long contact: p value | 0.702492 | 0.702492 | 1.3e-15 | ok |
| Interaction coefficient: estimate | -0.0789867 | -0.0789867 | 4.9e-16 | ok |
| Interaction coefficient: standard error | 0.185273 | 0.185273 | 3.6e-16 | ok |
| Interaction coefficient: p value | 0.66987 | 0.66987 | 1.6e-15 | ok |
| Residual tau^2 | 0.0082651 | 0.0082651 | 5.2e-18 | ok |
| QE (15 df) | 22.4624 | 22.4624 | 4.3e-14 | ok |
| QM (3 df) | 11.6191 | 11.6191 | 4.6e-14 | ok |
| p value of QM | 0.00880881 | 0.00880881 | 2.9e-17 | ok |
| R^2 | 56.0982 | 56.0982 | 1.4e-14 | ok |

### Main effects only, and tests of the interaction

| Main effects only, and tests of the interaction | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Additive model: residual tau^2 | 0.00551856 | 0.00551856 | 1.4e-17 | ok |
| Additive model: QM (2 df) | 11.9105 | 11.9105 | 4.1e-14 | ok |
| Additive model: R^2 | 70.687 | 70.687 | 8.5e-14 | ok |
| Wald test of the interaction (REML): QM | 0.181754 | 0.181754 | 2.2e-15 | ok |
| Wald test of the interaction (REML): p value | 0.66987 | 0.66987 | 1.6e-15 | ok |
| Likelihood ratio test, ML fits: LRT | 0.366794 | 0.366794 | 1.1e-16 | ok |
| Likelihood ratio test, ML fits: p value | 0.544757 | 0.544757 | 2.2e-16 | ok |

### Cell means model (REML): one coefficient per combination

| Cell means model (REML): one coefficient per combination | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Mean, long/aware: estimate | -0.0845731 | -0.0845731 | 2.8e-17 | ok |
| Mean, long/aware: standard error | 0.0730271 | 0.0730271 | 0 | ok |
| Mean, long/blind: estimate | -0.0337125 | -0.0337125 | 6.9e-18 | ok |
| Mean, long/blind: standard error | 0.111346 | 0.111346 | 2.5e-16 | ok |
| Mean, short/aware: estimate | 0.245371 | 0.245371 | 0 | ok |
| Mean, short/aware: standard error | 0.0939047 | 0.0939047 | 5.6e-17 | ok |
| Mean, short/blind: estimate | 0.217244 | 0.217244 | 2.8e-16 | ok |
| Mean, short/blind: standard error | 0.0881878 | 0.0881878 | 4.2e-17 | ok |
| Residual tau^2 | 0.0082651 | 0.0082651 | 0 | ok |
| QE (15 df) | 22.4624 | 22.4624 | 3.6e-14 | ok |

### Pairwise comparisons of the four cells (Holm-adjusted p values)

| Pairwise comparisons of the four cells (Holm-adjusted p values) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| long/blind - long/aware: estimate | 0.0508605 | 0.0508605 | 4.2e-17 | ok |
| long/blind - long/aware: standard error | 0.133157 | 0.133157 | 1.1e-16 | ok |
| long/blind - long/aware: adjusted p value | 1 | 1 | 0 | ok |
| short/aware - long/aware: estimate | 0.329944 | 0.329944 | 2.2e-16 | ok |
| short/aware - long/aware: standard error | 0.118958 | 0.118958 | 5.6e-17 | ok |
| short/aware - long/aware: adjusted p value | 0.0332629 | 0.0332629 | 4.9e-17 | ok |
| short/blind - long/aware: estimate | 0.301817 | 0.301817 | 5.6e-17 | ok |
| short/blind - long/aware: standard error | 0.114499 | 0.114499 | 4.0e-16 | ok |
| short/blind - long/aware: adjusted p value | 0.0419472 | 0.0419472 | 8.3e-17 | ok |
| short/aware - long/blind: estimate | 0.279083 | 0.279083 | 3.9e-16 | ok |
| short/aware - long/blind: standard error | 0.145657 | 0.145657 | 5.0e-16 | ok |
| short/aware - long/blind: adjusted p value | 0.221446 | 0.221446 | 3.9e-16 | ok |
| short/blind - long/blind: estimate | 0.250957 | 0.250957 | 1.1e-16 | ok |
| short/blind - long/blind: standard error | 0.142039 | 0.142039 | 8.3e-17 | ok |
| short/blind - long/blind: adjusted p value | 0.231774 | 0.231774 | 2.8e-16 | ok |
| short/blind - short/aware: estimate | -0.0281262 | -0.0281262 | 1.4e-17 | ok |
| short/blind - short/aware: standard error | 0.128822 | 0.128822 | 1.1e-16 | ok |
| short/blind - short/aware: adjusted p value | 1 | 1 | 0 | ok |

### Predicted effect in each combination (interaction model)

| Predicted effect in each combination (interaction model) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| long/aware: predicted effect | -0.0845731 | -0.0845731 | 1.2e-16 | ok |
| long/aware: standard error | 0.0730271 | 0.0730271 | 1.4e-17 | ok |
| long/blind: predicted effect | -0.0337125 | -0.0337125 | 2.7e-16 | ok |
| long/blind: standard error | 0.111346 | 0.111346 | 2.2e-16 | ok |
| short/aware: predicted effect | 0.245371 | 0.245371 | 1.1e-16 | ok |
| short/aware: standard error | 0.0939047 | 0.0939047 | 4.2e-17 | ok |
| short/blind: predicted effect | 0.217244 | 0.217244 | 4.2e-16 | ok |
| short/blind: standard error | 0.0881878 | 0.0881878 | 2.8e-17 | ok |

### Weeks of contact crossed with tester type

| Weeks of contact crossed with tester type | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept: estimate | 0.189724 | 0.189724 | 3.9e-16 | ok |
| Intercept: standard error | 0.0979504 | 0.0979504 | 4.2e-17 | ok |
| Intercept: p value | 0.0527531 | 0.0527531 | 0 | ok |
| Slope of weeks for aware testers: estimate | -0.0160288 | -0.0160288 | 6.9e-18 | ok |
| Slope of weeks for aware testers: standard error | 0.00775206 | 0.00775206 | 2.6e-18 | ok |
| Slope of weeks for aware testers: p value | 0.0386699 | 0.0386699 | 4.9e-17 | ok |
| Blind minus aware testers at 0 weeks: estimate | 0.0435128 | 0.0435128 | 1.5e-16 | ok |
| Blind minus aware testers at 0 weeks: standard error | 0.143698 | 0.143698 | 4.2e-16 | ok |
| Blind minus aware testers at 0 weeks: p value | 0.762036 | 0.762036 | 1.6e-15 | ok |
| Difference in slopes (interaction): estimate | -0.00151604 | -0.00151604 | 9.5e-18 | ok |
| Difference in slopes (interaction): standard error | 0.0149314 | 0.0149314 | 1.4e-17 | ok |
| Difference in slopes (interaction): p value | 0.919127 | 0.919127 | 2.2e-16 | ok |
| Residual tau^2 | 0.020296 | 0.020296 | 3.8e-17 | ok |
| QM (3 df) | 7.01017 | 7.01017 | 8.9e-16 | ok |
| p value of QM | 0.0715743 | 0.0715743 | 9.7e-17 | ok |
| R^2 | 0 | 0 | 0 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 80 quantities. The largest absolute difference from R in any of them is 8.5e-14; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
