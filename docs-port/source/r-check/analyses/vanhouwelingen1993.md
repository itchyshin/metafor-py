# Numbers checked against R: Odds ratios from 2x2 tables: the exact conditional likelihood

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Odds ratios from 2x2 tables: the exact conditional likelihood</p>
```

This page is for readers who want to see how closely the numbers of [Odds ratios from 2x2 tables: the exact conditional likelihood](../../analyses/vanhouwelingen1993.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Odds ratios from 2x2 tables: the exact conditional likelihood](../../analyses/vanhouwelingen1993.md)

```{raw} html
<p class="count-line" data-n="61" data-big="3.7e-04" data-bad="10"><strong>Values listed on this page: 61</strong> (Python beside R, in the tables below). Largest difference 3.7e-04; 10 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Exact conditional likelihood for odds ratios from 2x2 tables (H2 blocker trials, outcome: persistent or recurrent bleeding)
library(metafor)

dat <- dat.collins1985a
dat <- dat[!is.na(dat$b.xti) & !is.na(dat$b.xci), ]   # trials that report the bleeding outcome

# Usual two-step analysis: log odds ratios with normal sampling errors
dat <- escalc(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat)
nn_ee <- rma(yi, vi, data = dat, method = "EE")
nn_ml <- rma(yi, vi, data = dat, method = "ML")

# Mantel-Haenszel pooled odds ratio
mh <- rma.mh(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat)

# Exact conditional likelihood (noncentral hypergeometric), one common odds ratio
el_ee <- rma.glmm(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat,
                  model = "CM.EL", method = "EE", control = list(dnchgcalc = "dnoncenhypergeom"))

# Exact conditional likelihood with normally distributed true log odds ratios
el_ml <- rma.glmm(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat,
                  model = "CM.EL", method = "ML", control = list(dnchgcalc = "dnoncenhypergeom"))
predict(el_ml, transf = exp)

# Nonparametric alternative to the normal distribution: a discrete mixture on a fixed grid of log odds ratios.
# Own code: conditional likelihood of each table at each grid point, then EM updates of the grid weights only.
condlik <- function(a, n1, c, n2, theta) {
   m <- a + c
   s <- max(0, m - n2):min(n1, m)                    # possible numbers of events in the treated arm
   lw <- lchoose(n1, s) + lchoose(n2, m - s) + s * theta
   exp(lw[s == a] - max(lw)) / sum(exp(lw - max(lw)))
}
grid <- seq(-3, 3, by = 0.05)
L <- sapply(grid, function(theta) mapply(condlik, dat$b.xti, dat$nti, dat$b.xci, dat$nci, theta))   # trials x grid points
w <- rep(1 / length(grid), length(grid))
for (iter in 1:5000) w <- w * colMeans(L / drop(L %*% w))
mix_ll   <- sum(log(L %*% w))
mix_mean <- sum(w * grid)
mix_var  <- sum(w * (grid - mix_mean)^2)
ll_common <- sum(log(mapply(condlik, dat$b.xti, dat$nti, dat$b.xci, dat$nci, coef(el_ee))))          # check against el_ee
```

## Python beside R

### Two-step analysis and Mantel-Haenszel

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Normal model, equal effects: estimate (log odds ratio) | -0.104749 | -0.104749 | 2.2e-16 | ok |
| Normal model, equal effects: standard error | 0.102532 | 0.102532 | 3.7e-16 | ok |
| Normal model, equal effects: CI lower | -0.305708 | -0.305708 | 4.4e-16 | ok |
| Normal model, equal effects: CI upper | 0.0962096 | 0.0962096 | 1.2e-16 | ok |
| Normal model, equal effects: odds ratio | 0.90055 | 0.90055 | 2.2e-16 | ok |
| Normal model, equal effects: tau^2 | 0 | 0 | 0 | ok |
| Normal model, equal effects: log-likelihood | -29.8085 | -29.8085 | 1.8e-14 | ok |
| Normal model, equal effects: trials used | 25 | 25 | 0 | ok |
| Normal model, random effects (ML): estimate (log odds ratio) | -0.135031 | -0.135031 | 2.8e-16 | ok |
| Normal model, random effects (ML): standard error | 0.118689 | 0.118689 | 2.4e-16 | ok |
| Normal model, random effects (ML): CI lower | -0.367657 | -0.367657 | 5.6e-16 | ok |
| Normal model, random effects (ML): CI upper | 0.0975946 | 0.0975946 | 5.6e-17 | ok |
| Normal model, random effects (ML): odds ratio | 0.873689 | 0.873689 | 1.1e-16 | ok |
| Normal model, random effects (ML): tau^2 | 0.0463352 | 0.0463352 | 5.6e-17 | ok |
| Normal model, random effects (ML): log-likelihood | -29.6848 | -29.6848 | 5.3e-14 | ok |
| Normal model, random effects (ML): trials used | 25 | 25 | 0 | ok |
| Mantel-Haenszel: estimate (log odds ratio) | -0.121113 | -0.121113 | 4.2e-17 | ok |
| Mantel-Haenszel: standard error | 0.0993563 | 0.0993563 | 0 | ok |
| Mantel-Haenszel: CI lower | -0.315848 | -0.315848 | 5.6e-17 | ok |
| Mantel-Haenszel: CI upper | 0.0736215 | 0.0736215 | 1.4e-17 | ok |
| Mantel-Haenszel: odds ratio | 0.885934 | 0.885934 | 3.3e-16 | ok |
| Mantel-Haenszel: tau^2 | 0 | 0 | 0 | ok |
| Mantel-Haenszel: log-likelihood | -28.1905 | -28.1905 | 3.2e-14 | ok |
| Mantel-Haenszel: trials used | 25 | 25 | 0 | ok |

### Exact conditional likelihood

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Common odds ratio: estimate (log odds ratio) | -0.121589 | -0.121587 | 1.6e-06 | DIFFERENCE over 1e-6 |
| Common odds ratio: standard error | 0.0995579 | 0.0993723 | 1.9e-04 | DIFFERENCE over 1e-6 |
| Common odds ratio: CI lower | -0.316719 | -0.316353 | 3.7e-04 | DIFFERENCE over 1e-6 |
| Common odds ratio: CI upper | 0.0735408 | 0.0731786 | 3.6e-04 | DIFFERENCE over 1e-6 |
| Common odds ratio: odds ratio | 0.885512 | 0.885514 | 1.4e-06 | DIFFERENCE over 1e-6 |
| Common odds ratio: tau^2 | 0 | 0 | 0 | ok |
| Common odds ratio: log-likelihood | -53.6789 | -53.6789 | 1.3e-10 | ok |
| Common odds ratio: trials used | 24 | 24 | 0 | ok |
| Normal random effects (ML): estimate (log odds ratio) | -0.174406 | -0.174407 | 4.6e-07 | ok |
| Normal random effects (ML): standard error | 0.136459 | 0.13637 | 8.9e-05 | DIFFERENCE over 1e-6 |
| Normal random effects (ML): CI lower | -0.441861 | -0.441688 | 1.7e-04 | DIFFERENCE over 1e-6 |
| Normal random effects (ML): CI upper | 0.0930485 | 0.0928743 | 1.7e-04 | DIFFERENCE over 1e-6 |
| Normal random effects (ML): odds ratio | 0.839956 | 0.839955 | 3.8e-07 | ok |
| Normal random effects (ML): tau^2 | 0.11921 | 0.11921 | 8.9e-07 | ok |
| Normal random effects (ML): log-likelihood | -52.9901 | -52.9901 | 1.3e-09 | ok |
| Normal random effects (ML): trials used | 24 | 24 | 0 | ok |
| Normal random effects (ML): prediction interval lower (odds ratio) | 0.405736 | 0.40576 | 2.5e-05 | DIFFERENCE over 1e-6 |
| Normal random effects (ML): prediction interval upper (odds ratio) | 1.73888 | 1.73877 | 1.1e-04 | DIFFERENCE over 1e-6 |

### A mixture in place of the normal distribution

| Quantity | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Log-likelihood at the common odds ratio, recomputed | -53.6789 | -53.6789 | 1.3e-10 | ok |
| Mixture log-likelihood | -51.7675 | -51.7675 | 2.8e-14 | ok |
| Mixture mean (log odds ratio) | -0.213802 | -0.213802 | 1.1e-15 | ok |
| Mixture variance | 0.2209 | 0.2209 | 1.2e-15 | ok |
| Grid point with the largest weight | 0.05 | 0.05 | 3.5e-17 | ok |
| Largest single weight | 0.479011 | 0.479011 | 2.3e-14 | ok |
| Total weight on grid points below 0 | 0.213183 | 0.213183 | 1.1e-16 | ok |
| Weight within 0.1 of a log odds ratio of 0 | 0.786818 | 0.786818 | 1.1e-16 | ok |
| Weight within 0.2 of a log odds ratio of -1.1 | 0.213182 | 0.213182 | 2.8e-16 | ok |

## Summary of the check

*About the counts.* The tables on this page list 61 values. The text below may count saved quantities that are not all listed in a table (it names 51), so its numbers can differ from the 61 listed here.

The tables set the R 5.3-4 value beside the Python value for 51 quantities. 41 of them agree with R to within 1e-6 in Python. 10 differ by more than 1e-6; the largest difference is 3.7e-04. The quantities that differ are listed here:

| Section | Quantity | Python minus R |
|---|---|---|
| Exact conditional likelihood | Common odds ratio: estimate (log odds ratio) | -1.6e-06 |
| Exact conditional likelihood | Common odds ratio: standard error | 1.9e-04 |
| Exact conditional likelihood | Common odds ratio: CI lower | -3.7e-04 |
| Exact conditional likelihood | Common odds ratio: CI upper | 3.6e-04 |
| Exact conditional likelihood | Common odds ratio: odds ratio | -1.4e-06 |
| Exact conditional likelihood | Normal random effects (ML): standard error | 8.9e-05 |
| Exact conditional likelihood | Normal random effects (ML): CI lower | -1.7e-04 |
| Exact conditional likelihood | Normal random effects (ML): CI upper | 1.7e-04 |
| Exact conditional likelihood | Normal random effects (ML): prediction interval lower (odds ratio) | -2.5e-05 |
| Exact conditional likelihood | Normal random effects (ML): prediction interval upper (odds ratio) | 1.1e-04 |

What lies behind the differences:

- The two-step analysis, the Mantel-Haenszel method and the grid mixture agree with R to rounding error.
- For the exact likelihood, the estimates, tau^2 and the log-likelihoods agree with R to about 1e-6. The standard errors
  differ in the fourth decimal, and with them the confidence and prediction intervals. These standard errors come from a
  numerically differentiated Hessian, and Python differentiates it differently from R. For the common odds ratio, Python differs from R by 2e-4.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
