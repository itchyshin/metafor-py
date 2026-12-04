# Numbers checked against R: Model selection and multimodel inference for a meta-regression

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Model selection and multimodel inference for a meta-regression</p>
```

This page is for readers who want to see how closely the numbers of [Model selection and multimodel inference for a meta-regression](../../notes/model-selection-with-glmulti-and-mumin.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Model selection and multimodel inference for a meta-regression](../../notes/model-selection-with-glmulti-and-mumin.md)

```{raw} html
<p class="count-line" data-n="63" data-big="7.8e-14" data-bad="0"><strong>Values listed on this page: 63</strong> (Python beside R, in the tables below). Largest difference 7.8e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# All-subsets model selection and multimodel inference for a meta-regression, written out by hand
# (48 studies on writing-to-learn interventions, 7 candidate moderators, 128 models)
library(metafor)

dat <- dat.bangertdrowns2004   # from the metadat package
mods <- c("length", "wic", "feedback", "info", "pers", "imag", "meta")
dat <- dat[complete.cases(dat[mods]), ]   # every model must use the same studies
nrow(dat)

# All 2^7 = 128 subsets of the moderators (model 1 has none, model 128 has all seven)
subsets <- lapply(0:127, function(i) mods[bitwAnd(i, 2^(0:6)) > 0])
label <- sapply(subsets, function(s) if (length(s)) paste(s, collapse = " + ") else "1")

# Fit each model by maximum likelihood (REML likelihoods are not comparable across sets of moderators)
fits <- lapply(label, function(l) rma(yi, vi, mods = as.formula(paste("~", l)), data = dat, method = "ML"))

# AICc: AIC with a small-sample correction; npar counts the coefficients and tau^2
aicc_of <- function(fit) {
  npar <- length(coef(fit)) + 1
  -2 * as.numeric(logLik(fit)) + 2 * npar + 2 * npar * (npar + 1) / (fit$k - npar - 1)
}
aicc <- sapply(fits, aicc_of)

# Akaike weights: relative support for each model within this set
delta <- aicc - min(aicc)
w <- exp(-delta / 2) / sum(exp(-delta / 2))
ord <- order(aicc)
top10 <- data.frame(model = label[ord], AICc = aicc[ord], delta = delta[ord], weight = w[ord])[1:10, ]
top10
best <- fits[[ord[1]]]
best

# Importance of a moderator: the summed weight of the models that contain it
importance <- sapply(mods, function(m) sum(w[sapply(subsets, function(s) m %in% s)]))
sort(importance, decreasing = TRUE)

# Model-averaged coefficients: a moderator that is not in a model has coefficient 0 (and variance 0) there
terms <- c("intrcpt", mods)
B <- V <- matrix(0, nrow = 128, ncol = 8, dimnames = list(NULL, terms))
for (i in 1:128) {
  B[i, c("intrcpt", subsets[[i]])] <- coef(fits[[i]])
  V[i, c("intrcpt", subsets[[i]])] <- fits[[i]]$se^2
}
avg <- colSums(w * B)
# unconditional standard error (Buckland, Burnham and Augustin 1997): adds the spread of the estimates across models
avg_se <- colSums(w * sqrt(V + sweep(B, 2, avg)^2))
# the same idea in its later form (Burnham and Anderson 2004): average the variances, then take the root
avg_se2 <- sqrt(colSums(w * (V + sweep(B, 2, avg)^2)))
averaged <- data.frame(estimate = avg, se = avg_se, se2 = avg_se2, ci.lb = avg - qnorm(0.975) * avg_se, ci.ub = avg + qnorm(0.975) * avg_se)
averaged

# Multimodel prediction for one profile of moderator values (our own choice of profile)
new <- c(length = 10, wic = 1, feedback = 1, info = 0, pers = 1, imag = 0, meta = 1)
pr <- t(sapply(1:128, function(i) {
  p <- if (length(subsets[[i]])) predict(fits[[i]], newmods = unname(new[subsets[[i]]])) else predict(fits[[i]])
  c(p$pred, p$se)
}))
mm_pred <- sum(w * pr[, 1])
mm_se <- sum(w * sqrt(pr[, 2]^2 + (pr[, 1] - mm_pred)^2))
mm_se2 <- sqrt(sum(w * (pr[, 2]^2 + (pr[, 1] - mm_pred)^2)))
c(pred = mm_pred, se = mm_se, se2 = mm_se2, ci.lb = mm_pred - qnorm(0.975) * mm_se, ci.ub = mm_pred + qnorm(0.975) * mm_se)

# Figures (base R graphics): AICc of all models in rank order, and the importance of each moderator
png("aicc_R.png", width = 7, height = 5, units = "in", res = 150)
plot(1:128, aicc[ord], pch = 19, cex = 0.6, xlab = "Model rank", ylab = "AICc")
abline(h = min(aicc) + 2, lty = 2)
dev.off()
png("importance_R.png", width = 7, height = 5, units = "in", res = 150)
par(mar = c(5, 6, 2, 2))
barplot(sort(importance), horiz = TRUE, las = 1, xlim = c(0, 1), xlab = "Importance (summed Akaike weight)")
abline(v = 0.8, lty = 2)
dev.off()
```

## Python beside R

### AICc of the ten best models

| AICc of the ten best models | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 1. `~ imag` | 13.5022 | 13.5022 | 2.7e-14 | ok |
| 2. `~ imag + meta` | 13.5045 | 13.5045 | 3.0e-14 | ok |
| 3. `~ feedback + imag` | 14.0031 | 14.0031 | 1.6e-14 | ok |
| 4. `~ length + imag` | 14.1309 | 14.1309 | 2.1e-14 | ok |
| 5. `~ feedback + imag + meta` | 14.4343 | 14.4343 | 7.8e-14 | ok |
| 6. `~ wic + imag + meta` | 14.7483 | 14.7483 | 2.8e-14 | ok |
| 7. `~ feedback + pers + imag` | 14.9866 | 14.9866 | 5.3e-15 | ok |
| 8. `~ pers + imag` | 15.0582 | 15.0582 | 3.9e-14 | ok |
| 9. `~ length + imag + meta` | 15.2106 | 15.2106 | 2.3e-14 | ok |
| 10. `~ wic + imag` | 15.4107 | 15.4107 | 1.2e-14 | ok |
| Sum of AICc over all 128 models | 2510.5 | 2510.5 | ≤ 4.5e-13 | ok |
| Largest AICc of the 128 models | 27.6767 | 27.6767 | 6.8e-14 | ok |

### Akaike weights of the ten best models

| Akaike weights of the ten best models | Python | R | Python minus R | Check |
|---|---|---|---|---|
| 1. `~ imag` | 0.0670569 | 0.0670569 | 7.8e-16 | ok |
| 2. `~ imag + meta` | 0.0669809 | 0.0669809 | 1.1e-15 | ok |
| 3. `~ feedback + imag` | 0.0522004 | 0.0522004 | 1.9e-16 | ok |
| 4. `~ length + imag` | 0.0489692 | 0.0489692 | 4.6e-16 | ok |
| 5. `~ feedback + imag + meta` | 0.0420768 | 0.0420768 | 8.8e-16 | ok |
| 6. `~ wic + imag + meta` | 0.0359633 | 0.0359633 | 6.9e-18 | ok |
| 7. `~ feedback + pers + imag` | 0.0319235 | 0.0319235 | 2.0e-16 | ok |
| 8. `~ pers + imag` | 0.0308017 | 0.0308017 | 5.0e-16 | ok |
| 9. `~ length + imag + meta` | 0.0285415 | 0.0285415 | 1.7e-16 | ok |
| 10. `~ wic + imag` | 0.0258238 | 0.0258238 | 1.5e-16 | ok |

### Best model (ML fit)

| Best model (ML fit) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept | 0.143887 | 0.143887 | 1.1e-16 | ok |
| Intercept: standard error | 0.0346905 | 0.0346905 | 1.4e-17 | ok |
| Coefficient of `imag` | 0.443716 | 0.443716 | 1.1e-16 | ok |
| Its standard error | 0.144232 | 0.144232 | 2.5e-16 | ok |
| Its p value | 0.00209518 | 0.00209518 | 3.0e-18 | ok |
| tau^2 (residual, ML) | 0.00877766 | 0.00877766 | 3.5e-18 | ok |
| QE | 57.8357 | 57.8357 | 1.4e-14 | ok |
| Log-likelihood | -3.4268 | -3.4268 | 9.3e-15 | ok |

### Importance of each moderator

| Importance of each moderator | Python | R | Python minus R | Check |
|---|---|---|---|---|
| `imag` | 0.847824 | 0.847824 | 2.2e-16 | ok |
| `meta` | 0.424365 | 0.424365 | 6.1e-16 | ok |
| `feedback` | 0.367132 | 0.367132 | 1.1e-15 | ok |
| `length` | 0.325539 | 0.325539 | 1.1e-15 | ok |
| `pers` | 0.291322 | 0.291322 | 5.6e-16 | ok |
| `wic` | 0.264263 | 0.264263 | 6.7e-16 | ok |
| `info` | 0.241566 | 0.241566 | 1.9e-16 | ok |

### Model-averaged coefficients

| Model-averaged coefficients | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Intercept: estimate | 0.108404 | 0.108404 | 1.7e-16 | ok |
| Intercept: standard error (1997 form) | 0.0956134 | 0.0956134 | 9.7e-17 | ok |
| Intercept: standard error (2004 form) | 0.103105 | 0.103105 | 2.5e-16 | ok |
| length: estimate | 0.00227214 | 0.00227214 | 5.2e-18 | ok |
| length: standard error (1997 form) | 0.00413835 | 0.00413835 | 6.9e-18 | ok |
| length: standard error (2004 form) | 0.00501893 | 0.00501893 | 7.8e-18 | ok |
| wic: estimate | -0.017004 | -0.017004 | 7.6e-17 | ok |
| wic: standard error (1997 form) | 0.0393368 | 0.0393368 | 6.2e-17 | ok |
| wic: standard error (2004 form) | 0.054466 | 0.054466 | 6.9e-18 | ok |
| feedback: estimate | 0.0366037 | 0.0366037 | 1.3e-16 | ok |
| feedback: standard error (1997 form) | 0.0607114 | 0.0607114 | 7.6e-17 | ok |
| feedback: standard error (2004 form) | 0.0689264 | 0.0689264 | 9.7e-17 | ok |
| info: estimate | -0.0182717 | -0.0182717 | 2.4e-17 | ok |
| info: standard error (1997 form) | 0.0516306 | 0.0516306 | 2.1e-17 | ok |
| info: standard error (2004 form) | 0.0799113 | 0.0799113 | 1.4e-16 | ok |
| pers: estimate | 0.0132443 | 0.0132443 | 4.3e-17 | ok |
| pers: standard error (1997 form) | 0.0446786 | 0.0446786 | 0 | ok |
| pers: standard error (2004 form) | 0.068788 | 0.068788 | 5.6e-17 | ok |
| imag: estimate | 0.351153 | 0.351153 | 5.0e-16 | ok |
| imag: standard error (1997 form) | 0.18953 | 0.18953 | 2.5e-16 | ok |
| imag: standard error (2004 form) | 0.201648 | 0.201648 | 4.7e-16 | ok |
| meta: estimate | 0.0512014 | 0.0512014 | 6.9e-18 | ok |
| meta: standard error (1997 form) | 0.0767002 | 0.0767002 | 2.8e-17 | ok |
| meta: standard error (2004 form) | 0.0852895 | 0.0852895 | 1.4e-17 | ok |

### Multimodel prediction

| Multimodel prediction | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Predicted value | 0.21517 | 0.21517 | 5.3e-16 | ok |
| Standard error (1997 form) | 0.089429 | 0.089429 | 5.6e-17 | ok |
| Standard error (2004 form) | 0.100245 | 0.100245 | 5.1e-16 | ok |

### The ten best models (R 5.3-4 values)

| Rank | Moderators in the model | AICc | Difference from the best | Akaike weight |
|---|---|---|---|---|
| 1 | `~ imag` | 13.5022 | 0.0000 | 0.0671 |
| 2 | `~ imag + meta` | 13.5045 | 0.0023 | 0.0670 |
| 3 | `~ feedback + imag` | 14.0031 | 0.5009 | 0.0522 |
| 4 | `~ length + imag` | 14.1309 | 0.6287 | 0.0490 |
| 5 | `~ feedback + imag + meta` | 14.4343 | 0.9321 | 0.0421 |
| 6 | `~ wic + imag + meta` | 14.7483 | 1.2461 | 0.0360 |
| 7 | `~ feedback + pers + imag` | 14.9866 | 1.4844 | 0.0319 |
| 8 | `~ pers + imag` | 15.0582 | 1.5559 | 0.0308 |
| 9 | `~ length + imag + meta` | 15.2106 | 1.7084 | 0.0285 |
| 10 | `~ wic + imag` | 15.4107 | 1.9085 | 0.0258 |

The ten best models together carry 43 percent of the total weight, and 10 of the 128 models lie within 2 AICc units of the best one.

### Model-averaged coefficients (R 5.3-4 values, 1997 form of the standard error)

| Term | Estimate | Standard error | 95% interval | Importance |
|---|---|---|---|---|
| Intercept | 0.1084 | 0.0956 | -0.0790 to 0.2958 | 1 (in every model) |
| length | 0.0023 | 0.0041 | -0.0058 to 0.0104 | 0.326 |
| wic | -0.0170 | 0.0393 | -0.0941 to 0.0601 | 0.264 |
| feedback | 0.0366 | 0.0607 | -0.0824 to 0.1556 | 0.367 |
| info | -0.0183 | 0.0516 | -0.1195 to 0.0829 | 0.242 |
| pers | 0.0132 | 0.0447 | -0.0743 to 0.1008 | 0.291 |
| imag | 0.3512 | 0.1895 | -0.0203 to 0.7226 | 0.848 |
| meta | 0.0512 | 0.0767 | -0.0991 to 0.2015 | 0.424 |

## Figures drawn in R

The lesson shows the Python figure. The same figure drawn by R:

![R AICc plot](../../notes/model-selection-with-glmulti-and-mumin_files/aicc_R.png)

![R importance plot](../../notes/model-selection-with-glmulti-and-mumin_files/importance_R.png)

## Summary of the check

*About the counts.* The tables on this page list 63 values. The text below may count saved quantities that are not all listed in a table (it names 64), so its numbers can differ from the 63 listed here.

The tables set the R 5.3-4 value beside the Python value for 64 quantities. The largest absolute difference from R is at most
4.5e-13; no quantity differs by more than 1e-6. The tolerance of the check column is 1e-6. Over all 128 models, the largest difference in AICc between R and
Python is at most 9.2e-14, and the ranking of the 128 models is the same in R and Python.
Every value was produced by the scripts in this folder (`modsel.R`, `modsel.py`) and written to `results_R.json`
and `results_Python.json`. The figures were drawn with base R graphics and matplotlib; they are not
package plot functions.

Two further checks were run in R only (`check_mumin.R`, results in `check_mumin.json`):

- The hand formula for AICc agrees with the AICc that `fitstats` reports, to 3.6e-15 over the 128 models.
- The MuMIn package (version 1.48.19; `dredge`, `sw` and `model.avg` on the full model) gives the same AICc values (largest difference
  5.0e-14), the same weights (3.4e-16), the same importance values (6.9e-16) and the same
  full-average coefficients (5.6e-17). Its standard errors equal our 2004 form (8.3e-17) and differ from our
  1997 form by up to 0.0283. The glmulti package was not installed and was not checked.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
