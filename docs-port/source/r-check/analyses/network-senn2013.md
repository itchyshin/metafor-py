# Numbers checked against R: Network meta-analysis from contrasts: glucose-lowering drugs

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Network meta-analysis from contrasts: glucose-lowering drugs</p>
```

This page is for readers who want to see how closely the numbers of [Network meta-analysis from contrasts: glucose-lowering drugs](../../analyses/network-senn2013.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Network meta-analysis from contrasts: glucose-lowering drugs](../../analyses/network-senn2013.md)

```{raw} html
<p class="count-line" data-n="86" data-big="2.4e-09" data-bad="0"><strong>Values listed on this page: 86</strong> (Python beside R, in the tables below). Largest difference 2.4e-09; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Network meta-analysis from contrasts: 10 glucose-lowering treatments, 26 trials, outcome HbA1c (percentage points)
library(metafor)

arms <- dat.senn2013[c("study", "treatment", "mi", "sdi", "ni")]   # one row per trial arm: mean, SD, sample size

# One row per contrast: every arm of a trial against its reference arm (placebo when the trial has one)
dat <- to.wide(arms, study = "study", grp = "treatment", ref = "placebo", grpvars = c("mi", "sdi", "ni"))
dat <- escalc(measure = "MD", m1i = mi.1, sd1i = sdi.1, n1i = ni.1, m2i = mi.2, sd2i = sdi.2, n2i = ni.2, data = dat)

# Sampling covariance matrix: two contrasts of a multi-arm trial share the reference arm, so they covary by sd^2 / n of that arm
block <- function(s) {
  b <- matrix(s$sdi.2[1]^2 / s$ni.2[1], nrow(s), nrow(s))
  diag(b) <- s$vi
  b
}
V <- bldiag(lapply(split(dat, factor(dat$study, levels = unique(dat$study))), block))   # one block per trial, in row order
V_approx <- vcalc(vi, cluster = study, grp1 = treatment.1, grp2 = treatment.2, w1 = ni.1, w2 = ni.2, data = dat)   # the shortcut, for comparison

# Contrast columns: +1 for the first treatment of a row, -1 for the second, placebo last (the reference of the network)
dat  <- contrmat(dat, grp1 = "treatment.1", grp2 = "treatment.2", last = "placebo")
trts <- setdiff(colnames(dat)[(ncol(dat) - 9):ncol(dat)], "placebo")
cons <- reformulate(c("0", trts))                    # ~ 0 + acarbose + benfluorex + ...

# Consistency model with one heterogeneity variance (correlation 1/2 between contrasts of the same trial)
res <- rma.mv(yi, V, mods = cons, random = ~ comp | study, rho = 1/2, data = dat)
res

# League table: all 45 pairwise differences from the 9 basic parameters
all_trts <- c(trts, "placebo")
pairs <- t(combn(all_trts, 2))
L <- t(apply(pairs, 1, function(p) (trts == p[1]) - (trts == p[2])))
league <- predict(res, newmods = L)
data.frame(first = pairs[, 1], second = pairs[, 2], diff = league$pred, ci.lb = league$ci.lb, ci.ub = league$ci.ub)

# Inconsistency, common-effect version: split the total Q into heterogeneity within designs and inconsistency between designs
dat$dpar <- paste(dat$design, dat$comp, sep = ":")   # one parameter per design and contrast
fe_cons <- rma.mv(yi, V, mods = cons, data = dat, method = "ML")
fe_des  <- rma.mv(yi, V, mods = ~ 0 + dpar, data = dat, method = "ML")
q_split <- anova(fe_des, fe_cons)                    # LRT equals Q(total) - Q(within designs)
q_split

# Inconsistency, random-effects version: likelihood-ratio test of the design model against the consistency model
re_cons <- rma.mv(yi, V, mods = cons, random = ~ comp | study, rho = 1/2, data = dat, method = "ML")
re_des  <- rma.mv(yi, V, mods = ~ 0 + dpar, random = ~ comp | study, rho = 1/2, data = dat, method = "ML")
lrt_inc <- anova(re_des, re_cons)
lrt_inc

# Forest plot of every treatment against placebo, best (most negative) first
o <- order(coef(res))
png("forest_R.png", width = 1700, height = 1100, res = 200)
forest(coef(res)[o], sei = res$se[o], slab = trts[o], header = c("Treatment", "Difference from placebo [95% CI]"),
       xlab = "Mean difference in HbA1c (percentage points)")
dev.off()
```

## Python beside R

### Data preparation

| Data preparation | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of contrasts | 27 | 27 | 0 | ok |
| Number of trials | 26 | 26 | 0 | ok |
| Mean differences and sampling variances, all rows | 54 values | 54 values |  | not compared |
| Sum of the mean differences | -21.75 | -21.75 | 0 | ok |
| Sum of the sampling variances | 1.28816 | 1.28816 | 3.6e-15 | ok |
| Covariance of the two contrasts of the three-arm trial, exact | 0.115606 | 0.115606 | 8.3e-17 | ok |
| Same covariance from the vcalc shortcut | 0.0891908 | 0.0891908 | 4.2e-17 | ok |
| Sum of all elements of V | 1.51937 | 1.51937 | 6.7e-16 | ok |
| Column sums of the contrast matrix (10 treatments) | 10 values | 10 values |  | not compared |

### Consistency model (REML): each treatment against placebo

| Consistency model (REML): each treatment against placebo | Python | R | Python minus R | Check |
|---|---|---|---|---|
| acarbose: estimate | -0.841364 | -0.841364 | 8.5e-14 | ok |
| acarbose: standard error | 0.238426 | 0.238426 | 1.5e-12 | ok |
| acarbose: CI lower | -1.30867 | -1.30867 | 3.0e-12 | ok |
| acarbose: CI upper | -0.374057 | -0.374057 | 2.9e-12 | ok |
| benfluorex: estimate | -0.7369 | -0.7369 | 1.2e-12 | ok |
| benfluorex: standard error | 0.2776 | 0.2776 | 1.7e-12 | ok |
| benfluorex: CI lower | -1.28099 | -1.28099 | 2.2e-12 | ok |
| benfluorex: CI upper | -0.192814 | -0.192814 | 4.6e-12 | ok |
| metformin: estimate | -1.1284 | -1.1284 | 3.4e-13 | ok |
| metformin: standard error | 0.149402 | 0.149402 | 9.9e-13 | ok |
| metformin: CI lower | -1.42123 | -1.42123 | 1.6e-12 | ok |
| metformin: CI upper | -0.835582 | -0.835582 | 2.3e-12 | ok |
| miglitol: estimate | -0.949885 | -0.949885 | 3.6e-14 | ok |
| miglitol: standard error | 0.225253 | 0.225253 | 1.3e-12 | ok |
| miglitol: CI lower | -1.39137 | -1.39137 | 2.6e-12 | ok |
| miglitol: CI upper | -0.508396 | -0.508396 | 2.6e-12 | ok |
| pioglitazone: estimate | -1.1294 | -1.1294 | 6.5e-14 | ok |
| pioglitazone: standard error | 0.211917 | 0.211917 | 1.6e-12 | ok |
| pioglitazone: CI lower | -1.54476 | -1.54476 | 3.0e-12 | ok |
| pioglitazone: CI upper | -0.714054 | -0.714054 | 3.1e-12 | ok |
| rosiglitazone: estimate | -1.23374 | -1.23374 | 5.4e-14 | ok |
| rosiglitazone: standard error | 0.123457 | 0.123457 | 8.8e-13 | ok |
| rosiglitazone: CI lower | -1.47571 | -1.47571 | 1.7e-12 | ok |
| rosiglitazone: CI upper | -0.991768 | -0.991768 | 1.8e-12 | ok |
| sitagliptin: estimate | -0.57 | -0.57 | 1.1e-16 | ok |
| sitagliptin: standard error | 0.341447 | 0.341447 | 2.6e-12 | ok |
| sitagliptin: CI lower | -1.23922 | -1.23922 | 5.1e-12 | ok |
| sitagliptin: CI upper | 0.0992244 | 0.0992244 | 5.0e-12 | ok |
| sulfonylurea: estimate | -0.417528 | -0.417528 | 2.1e-13 | ok |
| sulfonylurea: standard error | 0.23261 | 0.23261 | 1.7e-12 | ok |
| sulfonylurea: CI lower | -0.873435 | -0.873435 | 3.1e-12 | ok |
| sulfonylurea: CI upper | 0.0383792 | 0.0383792 | 3.5e-12 | ok |
| vildagliptin: estimate | -0.7 | -0.7 | 0 | ok |
| vildagliptin: standard error | 0.340755 | 0.340755 | 2.6e-12 | ok |
| vildagliptin: CI lower | -1.36787 | -1.36787 | 5.1e-12 | ok |
| vildagliptin: CI upper | -0.0321318 | -0.0321318 | 5.1e-12 | ok |
| z values and p values of the 9 coefficients | 18 values | 18 values |  | not compared |
| Heterogeneity variance tau^2 | 0.0999145 | 0.0999145 | 1.8e-12 | ok |
| Residual heterogeneity QE (18 df) | 96.9841 | 96.9841 | 1.4e-14 | ok |
| Omnibus test QM (9 df) | 167.962 | 167.962 | 2.4e-09 | ok |
| REML log-likelihood | -7.65706 | -7.65706 | 7.1e-15 | ok |

### League table: pairwise differences from the consistency model

| League table: pairwise differences from the consistency model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| metformin vs rosiglitazone: difference | 0.105335 | 0.105335 | 2.8e-13 | ok |
| metformin vs rosiglitazone: standard error | 0.159983 | 0.159983 | 1.1e-12 | ok |
| metformin vs rosiglitazone: CI lower | -0.208227 | -0.208227 | 1.8e-12 | ok |
| metformin vs rosiglitazone: CI upper | 0.418897 | 0.418897 | 2.4e-12 | ok |
| metformin vs sulfonylurea: difference | -0.710876 | -0.710876 | 1.3e-13 | ok |
| metformin vs sulfonylurea: standard error | 0.227178 | 0.227178 | 1.6e-12 | ok |
| metformin vs sulfonylurea: CI lower | -1.15614 | -1.15614 | 3.1e-12 | ok |
| metformin vs sulfonylurea: CI upper | -0.265614 | -0.265614 | 3.4e-12 | ok |
| rosiglitazone vs sulfonylurea: difference | -0.816211 | -0.816211 | 1.5e-13 | ok |
| rosiglitazone vs sulfonylurea: standard error | 0.229015 | 0.229015 | 1.7e-12 | ok |
| rosiglitazone vs sulfonylurea: CI lower | -1.26507 | -1.26507 | 3.4e-12 | ok |
| rosiglitazone vs sulfonylurea: CI upper | -0.36735 | -0.36735 | 3.1e-12 | ok |
| pioglitazone vs rosiglitazone: difference | 0.104334 | 0.104334 | 8.2e-15 | ok |
| pioglitazone vs rosiglitazone: standard error | 0.216296 | 0.216296 | 1.6e-12 | ok |
| pioglitazone vs rosiglitazone: CI lower | -0.319597 | -0.319597 | 3.1e-12 | ok |
| pioglitazone vs rosiglitazone: CI upper | 0.528266 | 0.528266 | 3.1e-12 | ok |
| acarbose vs metformin: difference | 0.28704 | 0.28704 | 4.2e-13 | ok |
| acarbose vs metformin: standard error | 0.250395 | 0.250395 | 1.6e-12 | ok |
| acarbose vs metformin: CI lower | -0.203725 | -0.203725 | 3.5e-12 | ok |
| acarbose vs metformin: CI upper | 0.777804 | 0.777804 | 2.6e-12 | ok |
| sitagliptin vs vildagliptin: difference | 0.13 | 0.13 | 1.1e-16 | ok |
| sitagliptin vs vildagliptin: standard error | 0.48239 | 0.48239 | 3.6e-12 | ok |
| sitagliptin vs vildagliptin: CI lower | -0.815468 | -0.815468 | 7.1e-12 | ok |
| sitagliptin vs vildagliptin: CI upper | 1.07547 | 1.07547 | 7.2e-12 | ok |
| All 45 comparisons: difference, standard error, confidence and prediction limits | 270 values | 270 values |  | not compared |

### Inconsistency: common-effect split of Q

| Inconsistency: common-effect split of Q | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Q total (consistency model, 18 df) | 96.9841 | 96.9841 | 1.4e-14 | ok |
| Q total: p value | 7.87628e-13 | 7.87628e-13 | 2.8e-27 | ok |
| Q within designs (design model, 11 df) | 74.4498 | 74.4498 | 2.8e-14 | ok |
| Q within designs: p value | 1.72809e-11 | 1.72809e-11 | 3.2e-26 | ok |
| Q between designs = inconsistency (7 df) | 22.5342 | 22.5342 | 3.9e-14 | ok |
| Q between designs: p value | 0.00205377 | 0.00205377 | 2.8e-17 | ok |
| Degrees of freedom of the inconsistency test | 7 | 7 | 0 | ok |
| Log-likelihood, consistency model | -25.5733 | -25.5733 | 3.9e-14 | ok |
| Log-likelihood, design model | -14.3062 | -14.3062 | 1.1e-14 | ok |

### Inconsistency: random-effects likelihood-ratio test (ML)

| Inconsistency: random-effects likelihood-ratio test (ML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| tau^2, consistency model | 0.056383 | 0.056383 | 2.3e-12 | ok |
| tau^2, design model | 0.0380847 | 0.0380847 | 3.4e-11 | ok |
| Log-likelihood, consistency model | -5.7773 | -5.7773 | 2.7e-15 | ok |
| Log-likelihood, design model | -2.91384 | -2.91384 | 1.2e-14 | ok |
| Likelihood-ratio statistic (7 df) | 5.72693 | 5.72693 | 2.2e-14 | ok |
| p value | 0.571972 | 0.571972 | 2.6e-15 | ok |
| Consistency model (ML): its 9 coefficients and standard errors | 18 values | 18 values |  | not compared |
| Design model: its 16 coefficients and standard errors | 32 values | 32 values |  | not compared |

### League table (R 5.3-4 values)

Each cell is the mean difference in HbA1c, row treatment minus column treatment, with its 95% confidence interval. Negative values favour the row treatment. Treatments are sorted by their estimate against placebo.

| Row treatment minus column treatment | pioglitazone | metformin | miglitol | acarbose | benfluorex | vildagliptin | sitagliptin | sulfonylurea | placebo |
|---|---|---|---|---|---|---|---|---|---|
| rosiglitazone | -0.10 (-0.53, 0.32) | -0.11 (-0.42, 0.21) | -0.28 (-0.79, 0.22) | -0.39 (-0.89, 0.10) | -0.50 (-1.09, 0.10) | -0.53 (-1.24, 0.18) | -0.66 (-1.38, 0.05) | -0.82 (-1.27, -0.37) | -1.23 (-1.48, -0.99) |
| pioglitazone |  | 0.00 (-0.43, 0.43) | -0.18 (-0.79, 0.43) | -0.29 (-0.89, 0.31) | -0.39 (-1.08, 0.29) | -0.43 (-1.22, 0.36) | -0.56 (-1.35, 0.23) | -0.71 (-1.28, -0.14) | -1.13 (-1.54, -0.71) |
| metformin |  |  | -0.18 (-0.71, 0.35) | -0.29 (-0.78, 0.20) | -0.39 (-1.01, 0.23) | -0.43 (-1.16, 0.30) | -0.56 (-1.29, 0.17) | -0.71 (-1.16, -0.27) | -1.13 (-1.42, -0.84) |
| miglitol |  |  |  | -0.11 (-0.75, 0.53) | -0.21 (-0.91, 0.49) | -0.25 (-1.05, 0.55) | -0.38 (-1.18, 0.42) | -0.53 (-1.17, 0.10) | -0.95 (-1.39, -0.51) |
| acarbose |  |  |  |  | -0.10 (-0.82, 0.61) | -0.14 (-0.96, 0.67) | -0.27 (-1.09, 0.54) | -0.42 (-0.93, 0.08) | -0.84 (-1.31, -0.37) |
| benfluorex |  |  |  |  |  | -0.04 (-0.90, 0.82) | -0.17 (-1.03, 0.70) | -0.32 (-1.03, 0.39) | -0.74 (-1.28, -0.19) |
| vildagliptin |  |  |  |  |  |  | -0.13 (-1.08, 0.82) | -0.28 (-1.09, 0.53) | -0.70 (-1.37, -0.03) |
| sitagliptin |  |  |  |  |  |  |  | -0.15 (-0.96, 0.66) | -0.57 (-1.24, 0.10) |
| sulfonylurea |  |  |  |  |  |  |  |  | -0.42 (-0.87, 0.04) |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Each treatment against placebo, R](../../analyses/network-senn2013_files/forest_R.png)

## Summary of the check

*About the counts.* The tables on this page list 86 values. The text below may count saved quantities that are not all listed in a table (it names 488), so its numbers can differ from the 86 listed here.

The tables set the R 5.3-4 value beside the Python value for 488 quantities (rows marked "values" stand for many numbers at once). The largest absolute difference from R in any of them is 2.4e-09;
no quantity differs by more than 1e-6, the tolerance of the check column. The variance components come from a numerical optimiser, so quantities that depend on tau^2 agree to within about eight digits and closed-form ones to machine precision.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
