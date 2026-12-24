# Numbers checked against R: Phylogenetic meta-analysis: a known correlation matrix among species

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Phylogenetic meta-analysis: a known correlation matrix among species</p>
```

This page is for readers who want to see how closely the numbers of [Phylogenetic meta-analysis: a known correlation matrix among species](../../analyses/phylogenetic-lim2014.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Phylogenetic meta-analysis: a known correlation matrix among species](../../analyses/phylogenetic-lim2014.md)

```{raw} html
<p class="count-line" data-n="69" data-big="1.6e-08" data-bad="0"><strong>Values listed on this page: 69</strong> (Python beside R, in the tables below). Largest difference 1.6e-08; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Phylogenetic meta-analysis: offspring size against offspring number, with a known correlation matrix among species
library(metafor)
library(metadat)
library(ape)

dat  <- dat.lim2014$o_o_unadj                # 170 correlations between offspring size and offspring number
tree <- dat.lim2014$o_o_unadj_tree           # topology of the species tree, without branch lengths

# Fisher's z transformed correlations and their sampling variances
dat <- escalc(measure = "ZCOR", ri = ri, ni = ni, data = dat)
dat$esid  <- seq_len(nrow(dat))              # one level per effect size
dat$phylo <- dat$species                     # a second copy of species, for the phylogenetic random effect

# Branch lengths by Grafen's method, then the correlation matrix implied by Brownian motion along the tree
tree <- compute.brlen(tree, method = "Grafen")
A <- vcv(tree, corr = TRUE)

# Three models of increasing structure
res_a <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid), data = dat)
res_s <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species), data = dat)
res_p <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species, ~ 1 | phylo), R = list(phylo = A), data = dat)

# Does the phylogenetic component improve the fit?
lrt <- anova(res_p, res_s)

# Profile likelihood intervals for the species and the phylogenetic variance
ci_s <- confint(res_p, sigma2 = 3, control = list(tol = 1e-10))
ci_p <- confint(res_p, sigma2 = 4, control = list(tol = 1e-10))

# Share of the total heterogeneity that follows the tree
h2 <- res_p$sigma2[4] / sum(res_p$sigma2)

# Pooled correlation, back-transformed from Fisher's z
pr <- predict(res_p, transf = transf.ztor)

# Rscale: a tree with every branch of length 1 is not ultrametric, so its covariance matrix is not a correlation matrix
A1 <- vcv(compute.brlen(tree, 1))
res_cor  <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species, ~ 1 | phylo), R = list(phylo = A1), Rscale = "cor",  data = dat)
res_none <- rma.mv(yi, vi, random = list(~ 1 | article, ~ 1 | esid, ~ 1 | species, ~ 1 | phylo), R = list(phylo = A1), Rscale = FALSE, data = dat)
```

## Python beside R

### Data and correlation matrix A (120 x 120)

| Data and correlation matrix A (120 x 120) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Effect sizes | 170 | 170 | 0 | ok |
| Articles | 125 | 125 | 0 | ok |
| Species | 120 | 120 | 0 | ok |
| Sum of the Fisher's z values | -18.4379 | -18.4379 | 1.1e-14 | ok |
| Sum of the sampling variances | 6.75635 | 6.75635 | 1.8e-15 | ok |
| A: number of species | 120 | 120 | 0 | ok |
| A: sum of all elements | 4840 | 4840 | 2.8e-10 | ok |
| A: sum of the diagonal | 120 | 120 | 0 | ok |
| A: element [1, 2] (a spider and a scorpion, sister tips) | 0.991597 | 0.991597 | 2.2e-16 | ok |
| A: element [1, 3] | 0.907563 | 0.907563 | 0 | ok |
| A: smallest element | 0 | 0 | 0 | ok |

### Model 1: article and effect size

| Model 1: article and effect size | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled Fisher's z | -0.115938 | -0.115938 | 1.5e-13 | ok |
| Standard error | 0.0405953 | 0.0405953 | 5.6e-13 | ok |
| z value | -2.85595 | -2.85595 | 3.5e-11 | ok |
| p value | 0.00429088 | 0.00429088 | 4.8e-13 | ok |
| CI lower | -0.195503 | -0.195503 | 1.2e-12 | ok |
| CI upper | -0.0363726 | -0.0363726 | 9.4e-13 | ok |
| sigma2, article | 0.174088 | 0.174088 | 9.3e-12 | ok |
| sigma2, effect size | 0.00907125 | 0.00907125 | 4.2e-12 | ok |
| Log-likelihood (REML) | -88.2401 | -88.2401 | 1.4e-14 | ok |
| AIC | 182.48 | 182.48 | 4.3e-13 | ok |

### Model 2: plus species

| Model 2: plus species | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled Fisher's z | -0.115938 | -0.115938 | 5.3e-11 | ok |
| Standard error | 0.0405953 | 0.0405953 | 1.7e-10 | ok |
| z value | -2.85595 | -2.85595 | 1.3e-08 | ok |
| p value | 0.00429088 | 0.00429088 | 1.8e-10 | ok |
| CI lower | -0.195503 | -0.195503 | 2.7e-10 | ok |
| CI upper | -0.0363726 | -0.0363726 | 3.8e-10 | ok |
| sigma2, article | 0.174088 | 0.174088 | 5.8e-10 | ok |
| sigma2, effect size | 0.00907124 | 0.00907123 | 2.6e-09 | ok |
| sigma2, species (not phylogenetic) | 5.89293e-10 | 5.89271e-10 | 2.2e-14 | ok |
| Log-likelihood (REML) | -88.2401 | -88.2401 | 4.0e-13 | ok |
| AIC | 184.48 | 184.48 | 6.0e-13 | ok |

### Model 3: plus phylogeny (R = A)

| Model 3: plus phylogeny (R = A) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Pooled Fisher's z | -0.156372 | -0.156372 | 4.9e-11 | ok |
| Standard error | 0.127737 | 0.127737 | 1.7e-09 | ok |
| z value | -1.22418 | -1.22418 | 1.6e-08 | ok |
| p value | 0.220885 | 0.220885 | 5.8e-09 | ok |
| CI lower | -0.406731 | -0.406731 | 3.3e-09 | ok |
| CI upper | 0.0939868 | 0.0939869 | 3.2e-09 | ok |
| sigma2, article | 0.138735 | 0.138735 | 7.1e-10 | ok |
| sigma2, effect size | 0.00925588 | 0.00925587 | 1.6e-09 | ok |
| sigma2, species (not phylogenetic) | 1.71696e-10 | 1.7e-10 | 1.7e-12 | ok |
| sigma2, phylogeny | 0.0572149 | 0.0572149 | 1.8e-09 | ok |
| Log-likelihood (REML) | -83.9187 | -83.9187 | 7.6e-11 | ok |
| AIC | 177.837 | 177.837 | 1.5e-10 | ok |
| Likelihood ratio statistic against model 2 (1 df) | 8.64292 | 8.64292 | 1.5e-10 | ok |
| p value of the likelihood ratio test | 0.00328334 | 0.00328334 | 2.8e-13 | ok |
| Share of the heterogeneity that follows the tree | 0.278817 | 0.278817 | 7.4e-09 | ok |

### Profile likelihood intervals and back-transformed result (model 3)

| Profile likelihood intervals and back-transformed result (model 3) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| sigma2 species: lower limit | 0 | 0 | 0 | ok |
| sigma2 species: upper limit | 0.039933 | 0.039933 | 2.4e-12 | ok |
| sigma2 phylogeny: lower limit | 0.00992936 | 0.00992936 | 4.7e-13 | ok |
| sigma2 phylogeny: upper limit | 0.232631 | 0.232631 | 1.7e-11 | ok |
| Pooled correlation | -0.15511 | -0.15511 | 4.8e-11 | ok |
| CI lower | -0.385694 | -0.385694 | 2.8e-09 | ok |
| CI upper | 0.0937111 | 0.0937111 | 3.2e-09 | ok |
| Prediction interval lower | -0.792773 | -0.792773 | 1.1e-09 | ok |
| Prediction interval upper | 0.64466 | 0.64466 | 1.6e-09 | ok |

### Rscale with a tree whose branches all have length 1

| Rscale with a tree whose branches all have length 1 | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Covariance matrix: sum of all elements | 49457 | 49457 | 0 | ok |
| Covariance matrix: smallest diagonal element | 3 | 3 | 0 | ok |
| Covariance matrix: largest diagonal element | 18 | 18 | 0 | ok |
| Rscale = "cor": pooled Fisher's z | -0.164262 | -0.164262 | 1.1e-09 | ok |
| Rscale = "cor": standard error | 0.113453 | 0.113453 | 2.6e-09 | ok |
| Rscale = "cor": sigma2, article | 0.133551 | 0.133551 | 2.7e-10 | ok |
| Rscale = "cor": sigma2, phylogeny | 0.0544087 | 0.0544087 | 3.2e-09 | ok |
| Rscale = "cor": log-likelihood | -85.1648 | -85.1648 | 6.9e-11 | ok |
| Rscale off: pooled Fisher's z | -0.158112 | -0.158112 | 3.8e-13 | ok |
| Rscale off: standard error | 0.0970683 | 0.0970683 | 6.3e-12 | ok |
| Rscale off: sigma2, article | 0.141494 | 0.141494 | 3.9e-12 | ok |
| Rscale off: sigma2, phylogeny | 0.00429339 | 0.00429339 | 8.3e-13 | ok |
| Rscale off: log-likelihood | -86.5162 | -86.5162 | 4.3e-14 | ok |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![Heat map of the phylogenetic correlation matrix among the 120 species, R](../../analyses/phylogenetic-lim2014_files/fig_lim2014_R.png)

## Summary of the check

The tables above set the R value beside the Python value for 69 quantities. The largest absolute difference from R in any of them is 1.6e-08;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was written by the scripts in this folder to
`results_R.json` and `results_Python.json`.

Three things are worth knowing about this agreement.

- The matrix `A` is built by ape in R and by our own helper plus `vcv_phylo` in Python. It agrees to 2.8e-10, so the helper reproduces Grafen's branch lengths.
- The species variance is estimated at zero. The optimisers stop at slightly different tiny values (around 1e-10 in both R and Python), which is why that row agrees only in absolute terms.
- The limits of the profile intervals come from a root finder. With its default tolerance R reports 0.009908 to 0.232632 for the phylogenetic variance; with the tolerance tightened to 1e-10, as on this page, it reports 0.009929 to 0.232631.
  The default is accurate to about four decimals, which is enough for reporting, but a comparison to 1e-6 needs the tighter setting in both R and Python.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
