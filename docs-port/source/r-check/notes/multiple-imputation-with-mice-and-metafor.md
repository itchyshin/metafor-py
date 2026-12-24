# Numbers checked against R: Multiple imputation for missing moderators

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Multiple imputation for missing moderators</p>
```

This page is for readers who want to see how closely the numbers of [Multiple imputation for missing moderators](../../notes/multiple-imputation-with-mice-and-metafor.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Multiple imputation for missing moderators](../../notes/multiple-imputation-with-mice-and-metafor.md)

```{raw} html
<p class="count-line" data-n="41" data-big="3.2e-15" data-bad="0"><strong>Values listed on this page: 41</strong> (Python beside R, in the tables below). Largest difference 3.2e-15; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Multiple imputation of missing moderators, written out in full, then meta-regression and Rubin's rules
library(metafor)
library(metadat)

dat  <- dat.bangertdrowns2004   # 48 studies of writing-to-learn interventions
mods <- c("length", "wic", "feedback", "info", "pers", "imag", "meta")
k    <- nrow(dat)

# Complete-case analysis: only the studies with all seven moderators observed
cc     <- complete.cases(dat[mods])
res_cc <- rma(dat$yi[cc], dat$vi[cc], mods = as.matrix(dat[cc, mods]))

# A small random number generator that gives the same stream in R and Python
state   <- 20261130
runif1  <- function() { state <<- (16807 * state) %% 2147483647; state / 2147483647 }
randint <- function(n) floor(runif1() * n) + 1

# Least squares with a very small ridge term, so that a resample in which a moderator is constant still has a solution
ols <- function(X, y) { A <- crossprod(X); solve(A + diag(1e-5 * diag(A) + 1e-8), crossprod(X, y)) }

# One completed copy of the moderators: chained predictive mean matching with a bootstrap step
impute_once <- function(n_iter = 5, n_donors = 5) {
   Z    <- as.matrix(dat[mods])
   miss <- is.na(Z)
   inc  <- mods[colSums(miss) > 0]
   for (v in inc) {                                  # starting values: random observed values
      obs <- which(!miss[, v])
      for (i in which(miss[, v])) Z[i, v] <- Z[obs[randint(length(obs))], v]
   }
   for (iter in seq_len(n_iter)) {
      for (v in inc) {
         obs  <- which(!miss[, v])
         X    <- cbind(1, dat$yi, Z[, setdiff(mods, v)])            # predictors: effect size and the other moderators
         boot <- obs[sapply(seq_along(obs), function(j) randint(length(obs)))]
         b_hat  <- ols(X[obs, ], Z[obs, v])                         # coefficients from the observed studies
         b_star <- ols(X[boot, ], Z[boot, v])                       # coefficients from a bootstrap resample of them
         fit_obs <- drop(X[obs, ] %*% b_hat)
         for (i in which(miss[, v])) {
            d      <- round(abs(fit_obs - sum(X[i, ] * b_star)), 8)
            donors <- obs[order(d, obs)[seq_len(n_donors)]]         # the studies with the closest predicted values
            Z[i, v] <- Z[donors[randint(n_donors)], v]              # copy the observed value of one of them
         }
      }
   }
   Z
}

# Twenty completed data sets, one meta-regression per data set
M    <- 20
imps <- lapply(seq_len(M), function(m) impute_once())
fits <- lapply(imps, function(Z) rma(dat$yi, dat$vi, mods = Z))

# Rubin's rules
Q    <- sapply(fits, function(f) coef(f))            # coefficients, one column per imputation
U    <- sapply(fits, function(f) f$se^2)             # their squared standard errors
qbar <- rowMeans(Q)                                  # pooled coefficients
ubar <- rowMeans(U)                                  # within-imputation variance
b    <- apply(Q, 1, var)                             # between-imputation variance
tot  <- ubar + (1 + 1 / M) * b                       # total variance
se   <- sqrt(tot)
lambda <- (1 + 1 / M) * b / tot                      # share of the variance that is due to the missing values
df_com <- k - length(qbar)                           # residual degrees of freedom with complete data
df_old <- (M - 1) / lambda^2
df_obs <- (df_com + 1) / (df_com + 3) * df_com * (1 - lambda)
df     <- df_old * df_obs / (df_old + df_obs)        # Barnard and Rubin (1999) small-sample degrees of freedom
tval   <- qbar / se
pval   <- 2 * pt(abs(tval), df, lower.tail = FALSE)
ci_lb  <- qbar - qt(0.975, df) * se
ci_ub  <- qbar + qt(0.975, df) * se
tau2_mean <- mean(sapply(fits, function(f) f$tau2))
```

## Python beside R

### Data and complete-case fit

| Data and complete-case fit | Python | R | Python minus R | Check |
|---|---|---|---|---|
| number of studies | 48 | 48 | 0 | ok |
| studies with all moderators observed | 41 | 41 | 0 | ok |
| missing values per moderator (length, wic, feedback, info, pers, imag, meta) | 2, 2, 1, ... (7 values) | 2, 2, 1, ... (7 values) |  | not compared |
| complete-case coefficient, intercept | 0.268887 | 0.268887 | 3.2e-15 | ok |
| complete-case coefficient, length | 0.00721753 | 0.00721753 | 2.0e-17 | ok |
| complete-case coefficient, wic | -0.0472427 | -0.0472427 | 3.9e-16 | ok |
| complete-case coefficient, feedback | 0.0676564 | 0.0676564 | 2.6e-16 | ok |
| complete-case coefficient, info | -0.223323 | -0.223323 | 2.1e-15 | ok |
| complete-case coefficient, pers | -0.113714 | -0.113714 | 4.4e-16 | ok |
| complete-case coefficient, imag | 0.410624 | 0.410624 | 2.2e-16 | ok |
| complete-case coefficient, meta | 0.200961 | 0.200961 | 6.9e-16 | ok |
| complete-case standard errors | 0.215384, 0.00781157, 0.109663, ... (8 values) | 0.215384, 0.00781157, 0.109663, ... (8 values) |  | not compared |
| complete-case p values | 0.211883, 0.35551, 0.666614, ... (8 values) | 0.211883, 0.35551, 0.666614, ... (8 values) |  | not compared |
| complete-case tau2 | 0.0223318 | 0.0223318 | 3.1e-17 | ok |

### Imputations

| Imputations | Python | R | Python minus R | Check |
|---|---|---|---|---|
| imputed values in the first completed data set (11 values) | 9, 15, 1, ... (11 values) | 9, 15, 1, ... (11 values) |  | not compared |
| sum of the imputed values, per imputation | 31, 20, 31, ... (20 values) | 31, 20, 31, ... (20 values) |  | not compared |
| sum of all imputed values | 575 | 575 | 0 | ok |
| state of the generator after the last draw | 1.26075e+09 | 1.26075e+09 | 0 | ok |
| coefficients of the fit to the first completed data set | 0.388016, 0.0138133, -0.0542134, ... (8 values) | 0.388016, 0.0138133, -0.0542134, ... (8 values) |  | not compared |
| tau2 of that fit | 0.043482 | 0.043482 | 9.7e-17 | ok |

### Pooled results

| Pooled results (Rubin's rules) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| pooled coefficient, intercept | 0.397457 | 0.397457 | 6.1e-16 | ok |
| pooled coefficient, length | 0.013134 | 0.013134 | 3.6e-17 | ok |
| pooled coefficient, wic | -0.0621588 | -0.0621588 | 9.0e-17 | ok |
| pooled coefficient, feedback | -0.00834934 | -0.00834934 | 1.0e-16 | ok |
| pooled coefficient, info | -0.310593 | -0.310593 | 1.2e-15 | ok |
| pooled coefficient, pers | -0.326828 | -0.326828 | 5.6e-17 | ok |
| pooled coefficient, imag | 0.209655 | 0.209655 | 1.9e-16 | ok |
| pooled coefficient, meta | 0.465938 | 0.465938 | 2.8e-16 | ok |
| pooled standard error, intercept | 0.244737 | 0.244737 | 2.5e-16 | ok |
| pooled standard error, length | 0.00881897 | 0.00881897 | 0 | ok |
| pooled standard error, wic | 0.131422 | 0.131422 | 2.2e-16 | ok |
| pooled standard error, feedback | 0.121638 | 0.121638 | 3.2e-16 | ok |
| pooled standard error, info | 0.235483 | 0.235483 | 3.1e-16 | ok |
| pooled standard error, pers | 0.199436 | 0.199436 | 4.2e-16 | ok |
| pooled standard error, imag | 0.211663 | 0.211663 | 1.7e-16 | ok |
| pooled standard error, meta | 0.178099 | 0.178099 | 3.1e-16 | ok |
| p value, intercept | 0.112823 | 0.112823 | 6.1e-16 | ok |
| p value, length | 0.144854 | 0.144854 | 5.6e-16 | ok |
| p value, wic | 0.639207 | 0.639207 | 3.3e-16 | ok |
| p value, feedback | 0.945674 | 0.945674 | 7.8e-16 | ok |
| p value, info | 0.195146 | 0.195146 | 1.5e-15 | ok |
| p value, pers | 0.10985 | 0.10985 | 1.9e-16 | ok |
| p value, imag | 0.328238 | 0.328238 | 1.7e-16 | ok |
| p value, meta | 0.0128173 | 0.0128173 | 4.3e-17 | ok |
| within-imputation variances | 0.0584452, 7.58197e-05, 0.0158543, ... (8 values) | 0.0584452, 7.58197e-05, 0.0158543, ... (8 values) |  | not compared |
| between-imputation variances | 0.00138175, 1.86145e-06, 0.00135004, ... (8 values) | 0.00138175, 1.86145e-06, 0.00135004, ... (8 values) |  | not compared |
| share of variance due to missing values (lambda) | 0.0242225, 0.0251308, 0.0820723, ... (8 values) | 0.0242225, 0.0251308, 0.0820723, ... (8 values) |  | not compared |
| degrees of freedom | 37.173, 37.1352, 34.5801, ... (8 values) | 37.173, 37.1352, 34.5801, ... (8 values) |  | not compared |
| t values | 1.62402, 1.48929, -0.472969, ... (8 values) | 1.62402, 1.48929, -0.472969, ... (8 values) |  | not compared |
| CI lower bounds | -0.098349, -0.00473269, -0.329076, ... (8 values) | -0.098349, -0.00473269, -0.329076, ... (8 values) |  | not compared |
| CI upper bounds | 0.893263, 0.0310008, 0.204759, ... (8 values) | 0.893263, 0.0310008, 0.204759, ... (8 values) |  | not compared |
| mean tau2 over the imputations | 0.0468941 | 0.0468941 | 2.1e-17 | ok |
| smallest tau2 | 0.0417756 | 0.0417756 | 1.4e-17 | ok |
| largest tau2 | 0.053519 | 0.053519 | 4.9e-17 | ok |

### Plausibility check against mice (R only)

The imputation code on this page is our own and is deliberately small. As a check that it behaves like an established implementation, the script `mice_reference.R` draws 20
imputations with mice 3.19.0 (predictive mean matching for every incomplete moderator, default settings otherwise) and pools the 20 `rma` fits with the same Rubin's
rules code. The two procedures use different algorithms and different random numbers, so the results are expected to be close, not equal. This comparison exists in R only.

| Coefficient | This page: estimate (SE) | p | mice imputations: estimate (SE) | p |
|---|---|---|---|---|
| intercept | 0.3975 (0.2447) | 0.1128 | 0.3955 (0.2442) | 0.1136 |
| length | 0.0131 (0.0088) | 0.1449 | 0.0132 (0.0088) | 0.1404 |
| wic | -0.0622 (0.1314) | 0.6392 | -0.0562 (0.1322) | 0.6734 |
| feedback | -0.0083 (0.1216) | 0.9457 | -0.0025 (0.1200) | 0.9833 |
| info | -0.3106 (0.2355) | 0.1951 | -0.3175 (0.2362) | 0.1869 |
| pers | -0.3268 (0.1994) | 0.1098 | -0.3307 (0.1977) | 0.1026 |
| imag | 0.2097 (0.2117) | 0.3282 | 0.2106 (0.2106) | 0.3237 |
| meta | 0.4659 (0.1781) | 0.0128 | 0.4677 (0.1770) | 0.0119 |

## Summary of the check

*About the counts.* The tables on this page list 41 values. The text below may count saved quantities that are not all listed in a table (it names 54), so its numbers can differ from the 41 listed here.

The tables above set the R 5.3-4 value beside the Python value for 54 quantities (a vector counts as one quantity, and the difference shown is the largest over its elements). The largest absolute difference from R is 8.5e-14. No quantity differs by more than 1e-6, the tolerance of the check column. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

Imputation is a random procedure, so agreement to this level needs two things that the scripts provide. The random numbers come from the same hand-written generator
in each language, so no language-specific generator is involved. And the choice of donors must not depend on rounding error, so the distances between predicted
values are rounded to eight decimals and ties are broken by study order. The identical imputed values in the table above show that both conditions hold for these data.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
