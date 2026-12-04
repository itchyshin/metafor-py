# Numbers checked against R: When tau^2 goes up after adding a moderator

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / When tau^2 goes up after adding a moderator</p>
```

This page is for readers who want to see how closely the numbers of [When tau^2 goes up after adding a moderator](../../notes/increasing-tau2-when-adding-moderators.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: When tau^2 goes up after adding a moderator](../../notes/increasing-tau2-when-adding-moderators.md)

```{raw} html
<p class="count-line" data-n="29" data-big="1.7e-13" data-bad="0"><strong>Values listed on this page: 29</strong> (Python beside R, in the tables below). Largest difference 1.7e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Why the residual tau^2 can go up when a moderator is added
library(metafor)
library(metadat)

# Part 1: writing-intervention trials (48 studies), grade level (1 to 4) as a moderator
dat <- dat.bangertdrowns2004
res0 <- rma(yi, vi, data = dat, method = "REML")               # no moderator: total tau^2
res1 <- rma(yi, vi, mods = ~ grade, data = dat, method = "REML") # residual tau^2 given grade

# The same two models with maximum likelihood, which also allows a likelihood ratio test
res0.ml <- rma(yi, vi, data = dat, method = "ML")
res1.ml <- rma(yi, vi, mods = ~ grade, data = dat, method = "ML")
lrt <- anova(res1.ml, res0.ml)   # full model first, reduced model second

# Omnibus (Wald) test of the moderator in the REML model
wald <- anova(res1, btt = 2)

# Part 2: eight made-up studies and a two-group moderator, where the increase is large
yi <- c(-0.37, 0.76, 0.30, -0.46, 0.07, 0.02, -0.09, 0.77)
vi <- c(0.18, 0.09, 0.04, 0.17, 0.07, 0.19, 0.14, 0.05)
x  <- rep(c(0, 1), each = 4)
toy0    <- rma(yi, vi, method = "REML")
toy1    <- rma(yi, vi, mods = ~ x, method = "REML")
toy0.ml <- rma(yi, vi, method = "ML")
toy1.ml <- rma(yi, vi, mods = ~ x, method = "ML")

# Scatter plot with the fitted line for the moderator model
png("regplot_R.png", width = 7, height = 5.5, units = "in", res = 150)
regplot(res1, mod = "grade", xlab = "Grade level", ylab = "Standardized mean difference", xlim = c(0.5, 4.5), refline = 0)
dev.off()
```

## Python beside R

### Writing-intervention trials (k = 48): without and with grade level

| Writing-intervention trials (k = 48): without and with grade level | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, REML, no moderator | 0.0499411 | 0.0499411 | 6.9e-18 | ok |
| tau^2, REML, grade | 0.0537789 | 0.0537789 | 3.5e-17 | ok |
| I^2 (percent), REML, no moderator | 58.374 | 58.374 | 1.4e-14 | ok |
| I^2 (percent), REML, grade | 59.4096 | 59.4096 | 3.6e-14 | ok |
| QE, no moderator (47 df) | 107.106 | 107.106 | 1.7e-13 | ok |
| QE, grade (46 df) | 107.087 | 107.087 | 1.4e-14 | ok |
| Slope of grade, REML | 0.0147776 | 0.0147776 | 3.1e-17 | ok |
| Standard error of the slope | 0.0377057 | 0.0377057 | 2.8e-17 | ok |
| Omnibus test QM of grade (1 df) | 0.153602 | 0.153602 | 1.6e-15 | ok |
| p value of QM | 0.695116 | 0.695116 | 1.7e-15 | ok |
| Wald test with anova(btt = 2), QM | 0.153602 | 0.153602 | 1.6e-15 | ok |
| R^2 reported for the model with grade | 0 | 0 | 0 | ok |

### The same models fitted by maximum likelihood

| The same models fitted by maximum likelihood | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, ML, no moderator | 0.0470467 | 0.0470467 | 7.6e-17 | ok |
| tau^2, ML, grade | 0.0476242 | 0.0476242 | 6.2e-17 | ok |
| Log-likelihood, no moderator | -18.2622 | -18.2622 | 2.8e-14 | ok |
| Log-likelihood, grade | -18.1925 | -18.1925 | 3.9e-14 | ok |
| Likelihood ratio test statistic (1 df) | 0.1394 | 0.1394 | 1.4e-14 | ok |
| p value of the likelihood ratio test | 0.708878 | 0.708878 | 1.4e-14 | ok |

### Eight made-up studies, two groups of four

| Eight made-up studies, two groups of four | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, REML, no moderator | 0.107949 | 0.107949 | 3.9e-16 | ok |
| tau^2, REML, group | 0.142721 | 0.142721 | 2.8e-16 | ok |
| tau^2, ML, no moderator | 0.0796267 | 0.0796267 | 1.4e-17 | ok |
| tau^2, ML, group | 0.0775494 | 0.0775494 | 1.4e-17 | ok |
| I^2 (percent), REML, no moderator | 54.7183 | 54.7183 | 5.0e-14 | ok |
| I^2 (percent), REML, group | 59.7855 | 59.7855 | 5.7e-14 | ok |
| Group difference (slope), REML | 0.104912 | 0.104912 | 0 | ok |
| Standard error of the slope | 0.350853 | 0.350853 | 1.7e-16 | ok |
| QM of the group difference | 0.0894129 | 0.0894129 | 4.2e-17 | ok |
| p value of QM | 0.764925 | 0.764925 | 2.2e-16 | ok |
| R^2 reported | 0 | 0 | 0 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Meta-regression plot drawn in R](../../notes/increasing-tau2-when-adding-moderators_files/regplot_R.png)

## Summary of the check

The tables set the R 5.3-4 value beside the Python value for 29 quantities. The largest absolute difference from R in any of them is 1.8e-13;
no quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
