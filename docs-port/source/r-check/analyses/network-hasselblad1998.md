# Numbers checked against R: Network meta-analysis from arm-level counts: smoking cessation

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Network meta-analysis from arm-level counts: smoking cessation</p>
```

This page is for readers who want to see how closely the numbers of [Network meta-analysis from arm-level counts: smoking cessation](../../analyses/network-hasselblad1998.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Network meta-analysis from arm-level counts: smoking cessation](../../analyses/network-hasselblad1998.md)

```{raw} html
<p class="count-line" data-n="68" data-big="7.0e-10" data-bad="0"><strong>Values listed on this page: 68</strong> (Python beside R, in the tables below). Largest difference 7.0e-10; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Network meta-analysis from arm-level counts: 4 smoking cessation strategies, 24 trials, outcome = number who quit
library(metafor)

arms <- dat.hasselblad1998[c("study", "trt", "xi", "ni")]   # one row per trial arm: quitters xi out of ni
arms <- escalc(measure = "PLO", xi = xi, ni = ni, data = arms)   # log odds of quitting per arm (adds 1/2 to an arm with 0 events)

# Route 1, arm-based: a fixed intercept for every trial, treatment effects against no contact,
# and a random effect per arm with correlation 1/2 within a trial
arms$sid <- sprintf("s%02d", arms$study)
others <- c("self_help", "ind_counseling", "grp_counseling")
for (t in others) arms[[t]] <- as.numeric(arms$trt == t)
res_arm <- rma.mv(yi, vi, mods = ~ 0 + sid + self_help + ind_counseling + grp_counseling,
                  random = ~ trt | study, rho = 1/2, data = arms)
tail(coef(summary(res_arm)), 3)

# Route 2, contrast-based: one row per contrast against the reference arm of the trial (no contact when present)
dat <- to.wide(arms[c("study", "trt", "xi", "ni", "yi", "vi")], study = "study", grp = "trt", ref = "no_contact",
               grpvars = c("xi", "ni", "yi", "vi"))
dat$lor  <- dat$yi.1 - dat$yi.2      # log odds ratio
dat$vlor <- dat$vi.1 + dat$vi.2      # its sampling variance

# Sampling covariance matrix: contrasts of a multi-arm trial share the reference arm and covary by its variance
block <- function(s) {
  b <- matrix(s$vi.2[1], nrow(s), nrow(s))
  diag(b) <- s$vlor
  b
}
V <- bldiag(lapply(split(dat, factor(dat$study, levels = unique(dat$study))), block))   # one block per trial, in row order

# Contrast columns (+1 first treatment, -1 second), no contact last, then the consistency model
dat  <- contrmat(dat, grp1 = "trt.1", grp2 = "trt.2", last = "no_contact")
trts <- setdiff(colnames(dat)[(ncol(dat) - 3):ncol(dat)], "no_contact")
cons <- reformulate(c("0", trts))
res  <- rma.mv(lor, V, mods = cons, random = ~ comp | study, rho = 1/2, data = dat)
res

# League table as odds ratios: all 6 pairwise comparisons
all_trts <- c(trts, "no_contact")
pairs <- t(combn(all_trts, 2))
L <- t(apply(pairs, 1, function(p) (trts == p[1]) - (trts == p[2])))
league <- predict(res, newmods = L, transf = exp)
data.frame(first = pairs[, 1], second = pairs[, 2], OR = league$pred, ci.lb = league$ci.lb, ci.ub = league$ci.ub)

# Inconsistency: design model (one parameter per design and contrast) against the consistency model
dat$dpar <- paste(dat$design, dat$comp, sep = ":")
fe_cons <- rma.mv(lor, V, mods = cons, data = dat, method = "ML")
fe_des  <- rma.mv(lor, V, mods = ~ 0 + dpar, data = dat, method = "ML")
q_split <- anova(fe_des, fe_cons)                    # common-effect version: LRT equals Q(total) - Q(within designs)
re_cons <- rma.mv(lor, V, mods = cons, random = ~ comp | study, rho = 1/2, data = dat, method = "ML")
re_des  <- rma.mv(lor, V, mods = ~ 0 + dpar, random = ~ comp | study, rho = 1/2, data = dat, method = "ML")
lrt_inc <- anova(re_des, re_cons)                    # random-effects version
q_split
lrt_inc

# Back to one row per group: to.long() rebuilds group rows from the contrast table (useful when data arrive as 2x2 tables)
long <- to.long(measure = "OR", ai = xi.1, n1i = ni.1, ci = xi.2, n2i = ni.2, data = dat[c("study", "comp", "xi.1", "ni.1", "xi.2", "ni.2")])
head(long, 4)

# Figure: the network (line width = number of trials making that comparison, point size = number of arms)
edges <- as.data.frame(table(first = dat$trt.1, second = dat$trt.2), stringsAsFactors = FALSE)
edges <- edges[edges$Freq > 0, ]
ang <- 2 * pi * (seq_along(all_trts) - 1) / length(all_trts) + pi / 4
pos <- cbind(x = cos(ang), y = sin(ang)); rownames(pos) <- all_trts
png("network_R.png", width = 1200, height = 1100, res = 200)
par(mar = c(1, 1, 1, 1))
plot(pos, type = "n", xlim = c(-1.6, 1.6), ylim = c(-1.4, 1.4), axes = FALSE, xlab = "", ylab = "", asp = 1)
segments(pos[edges$first, "x"], pos[edges$first, "y"], pos[edges$second, "x"], pos[edges$second, "y"], lwd = edges$Freq, col = "grey50")
points(pos, pch = 21, bg = "steelblue", cex = sqrt(as.numeric(table(arms$trt)[all_trts])))
text(pos[, "x"] * 1.25, pos[, "y"] * 1.22, all_trts)
dev.off()
```

## Python beside R

### Data preparation

| Data preparation | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of arms | 50 | 50 | 0 | ok |
| Number of trials | 24 | 24 | 0 | ok |
| Number of contrasts | 26 | 26 | 0 | ok |
| Log odds and sampling variances of all arms | 100 values | 100 values |  | not compared |
| Log odds ratios and sampling variances of all contrasts | 52 values | 52 values |  | not compared |
| Covariance of the two contrasts of trial 2 (three arms) | 0.118745 | 0.118745 | 3.6e-16 | ok |
| Sum of all elements of V | 10.0864 | 10.0864 | 3.7e-14 | ok |
| Column sums of the contrast matrix (4 treatments) | 4 values | 4 values |  | not compared |
| Number of contrast rows for each of the 6 pairs of treatments | 6 values | 6 values |  | not compared |

### Two routes to the same model (REML): log odds ratios against no contact

| Two routes to the same model (REML): log odds ratios against no contact | Python | R | Python minus R | Check |
|---|---|---|---|---|
| group counselling, arm-based: estimate | 0.867078 | 0.867078 | 5.5e-11 | ok |
| group counselling, contrast-based: estimate | 0.867078 | 0.867078 | 9.9e-12 | ok |
| group counselling, arm-based: standard error | 0.371867 | 0.371867 | 6.4e-11 | ok |
| group counselling, contrast-based: standard error | 0.371867 | 0.371867 | 1.1e-11 | ok |
| group counselling, arm-based: CI lower | 0.138233 | 0.138233 | 7.0e-11 | ok |
| group counselling, contrast-based: CI lower | 0.138233 | 0.138233 | 1.2e-11 | ok |
| group counselling, arm-based: CI upper | 1.59592 | 1.59592 | 1.8e-10 | ok |
| group counselling, contrast-based: CI upper | 1.59592 | 1.59592 | 3.2e-11 | ok |
| individual counselling, arm-based: estimate | 0.707996 | 0.707996 | 4.1e-11 | ok |
| individual counselling, contrast-based: estimate | 0.707995 | 0.707995 | 7.3e-12 | ok |
| individual counselling, arm-based: standard error | 0.19511 | 0.19511 | 3.9e-11 | ok |
| individual counselling, contrast-based: standard error | 0.19511 | 0.19511 | 6.9e-12 | ok |
| individual counselling, arm-based: CI lower | 0.325587 | 0.325587 | 3.5e-11 | ok |
| individual counselling, contrast-based: CI lower | 0.325587 | 0.325587 | 6.2e-12 | ok |
| individual counselling, arm-based: CI upper | 1.0904 | 1.0904 | 1.2e-10 | ok |
| individual counselling, contrast-based: CI upper | 1.0904 | 1.0904 | 2.1e-11 | ok |
| self-help, arm-based: estimate | 0.396477 | 0.396477 | 3.3e-11 | ok |
| self-help, contrast-based: estimate | 0.396476 | 0.396476 | 5.8e-12 | ok |
| self-help, arm-based: standard error | 0.328402 | 0.328402 | 6.4e-11 | ok |
| self-help, contrast-based: standard error | 0.328401 | 0.328401 | 1.1e-11 | ok |
| self-help, arm-based: CI lower | -0.247179 | -0.247179 | 9.2e-11 | ok |
| self-help, contrast-based: CI lower | -0.247178 | -0.247178 | 1.6e-11 | ok |
| self-help, arm-based: CI upper | 1.04013 | 1.04013 | 1.6e-10 | ok |
| self-help, contrast-based: CI upper | 1.04013 | 1.04013 | 2.8e-11 | ok |
| tau^2, arm-based | 0.449376 | 0.449376 | 2.2e-10 | ok |
| tau^2, contrast-based | 0.449375 | 0.449375 | 4.0e-11 | ok |
| Number of fixed effects, arm-based (24 trial intercepts + 3) | 27 | 27 | 0 | ok |
| Number of fixed effects, contrast-based | 3 | 3 | 0 | ok |
| Arm-based: the 24 trial intercepts | 24 values | 24 values |  | not compared |
| Contrast-based: residual heterogeneity QE (23 df) | 202.493 | 202.493 | 4.0e-13 | ok |
| Contrast-based: omnibus test QM (3 df) | 14.4057 | 14.4057 | 7.0e-10 | ok |
| Contrast-based: p value of QM | 0.00240187 | 0.00240187 | 7.8e-13 | ok |
| Contrast-based: REML log-likelihood | -29.4405 | -29.4405 | 3.6e-14 | ok |

### League table: odds ratios for all pairs

| League table: odds ratios for all pairs | Python | R | Python minus R | Check |
|---|---|---|---|---|
| group counselling against individual counselling: odds ratio | 1.17243 | 1.17243 | 3.0e-12 | ok |
| group counselling against individual counselling: CI lower | 0.586865 | 0.586865 | 1.1e-11 | ok |
| group counselling against individual counselling: CI upper | 2.34228 | 2.34228 | 5.5e-11 | ok |
| group counselling against self-help: odds ratio | 1.60096 | 1.60096 | 6.5e-12 | ok |
| group counselling against self-help: CI lower | 0.723568 | 0.723568 | 1.5e-11 | ok |
| group counselling against self-help: CI upper | 3.54225 | 3.54225 | 1.0e-10 | ok |
| group counselling against no contact: odds ratio | 2.37995 | 2.37995 | 2.4e-11 | ok |
| group counselling against no contact: CI lower | 1.14824 | 1.14824 | 1.4e-11 | ok |
| group counselling against no contact: CI upper | 4.93288 | 4.93288 | 1.6e-10 | ok |
| individual counselling against self-help: odds ratio | 1.3655 | 1.3655 | 2.0e-12 | ok |
| individual counselling against self-help: CI lower | 0.702843 | 0.702843 | 1.5e-11 | ok |
| individual counselling against self-help: CI upper | 2.65291 | 2.65291 | 6.4e-11 | ok |
| individual counselling against no contact: odds ratio | 2.02992 | 2.02992 | 1.5e-11 | ok |
| individual counselling against no contact: CI lower | 1.38484 | 1.38484 | 8.5e-12 | ok |
| individual counselling against no contact: CI upper | 2.97547 | 2.97547 | 6.2e-11 | ok |
| self-help against no contact: odds ratio | 1.48658 | 1.48658 | 8.7e-12 | ok |
| self-help against no contact: CI lower | 0.781002 | 0.781002 | 1.3e-11 | ok |
| self-help against no contact: CI upper | 2.82959 | 2.82959 | 8.0e-11 | ok |
| Prediction limits of the 6 odds ratios | 12 values | 12 values |  | not compared |

### Inconsistency: design model against consistency model

| Inconsistency: design model against consistency model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Common effect: Q total (23 df) | 202.493 | 202.493 | 4.0e-13 | ok |
| Common effect: Q within designs (16 df) | 187.312 | 187.312 | 1.4e-13 | ok |
| Common effect: Q between designs = inconsistency (7 df) | 15.1809 | 15.1809 | 5.0e-14 | ok |
| Common effect: p value | 0.0337495 | 0.0337495 | 4.2e-16 | ok |
| Random effects (ML): tau^2, consistency model | 0.375797 | 0.375797 | 1.3e-11 | ok |
| Random effects (ML): tau^2, design model | 0.30105 | 0.30105 | 1.2e-11 | ok |
| Random effects (ML): log-likelihood, consistency model | -31.4638 | -31.4638 | 2.5e-14 | ok |
| Random effects (ML): log-likelihood, design model | -28.2435 | -28.2435 | 3.2e-14 | ok |
| Random effects (ML): likelihood-ratio statistic (7 df) | 6.44054 | 6.44054 | 2.7e-15 | ok |
| Random effects (ML): p value | 0.489351 | 0.489351 | 0 | ok |
| Design model (ML): its 10 coefficients and standard errors | 20 values | 20 values |  | not compared |

### Back to group rows with to.long

| Back to group rows with to.long | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of rows (2 per contrast) | 52 | 52 | 0 | ok |
| Sum of events (out1) | 2102 | 2102 | 0 | ok |
| Sum of non-events (out2) | 14856 | 14856 | 0 | ok |
| First 6 rows: events and non-events | 12 values | 12 values |  | not compared |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![The network of comparisons, R](../../analyses/network-hasselblad1998_files/network_R.png)

## Summary of the check

*About the counts.* The tables on this page list 68 values. The text below may count saved quantities that are not all listed in a table (it names 298), so its numbers can differ from the 68 listed here.

The tables set the R 5.3-4 value beside the Python value for 298 quantities (rows marked "values" stand for many numbers at once). The largest absolute difference from R in any of them is 7.0e-10;
no quantity differs by more than 1e-6, the tolerance of the check column.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
