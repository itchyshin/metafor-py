# Multiple imputation for missing moderators

## Description

Meta-regression needs a value of every moderator for every study. Primary studies often leave some study characteristics
unreported, and the default response of the model-fitting functions is to drop every study with a missing moderator
(a complete-case analysis). That throws away the effect sizes of those studies, which were observed, and it can bias the
results when the studies with missing values differ from the rest.

Multiple imputation keeps all studies. The missing moderator values are filled in several times, each time with plausible
values drawn from a model for the incomplete moderator given the other variables. The meta-regression is fitted to each
completed data set, and the sets of results are combined with Rubin's rules: the pooled coefficient is the average of the
coefficients, and its variance adds the average sampling variance to the variance between imputations, so that the
uncertainty about the missing values is carried into the standard errors.

In R the imputation step is usually done with the mice package. Python and Julia have no copy of mice, so this page writes
the whole procedure out in about forty lines that read the same in all three languages: a chained predictive mean matching
imputation with a bootstrap step, followed by `rma` on each completed data set and Rubin's rules. The example is
`dat.bangertdrowns2004` from the metadat companion packages: 48 studies of writing-to-learn interventions, with the
standardized mean difference as effect size and seven moderators (length of the intervention and six yes/no programme
features). Six of the seven moderators have missing values, 11 values in total, and only 41 of the 48
studies are complete.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the meta-regression to the complete cases, as the reference point.
2. Define a small random number generator that produces the same stream in the three languages (a multiplicative congruential generator with multiplier 16807 and modulus 2^31 - 1).
3. Impute. Start by filling each missing value with a randomly chosen observed value of the same moderator. Then cycle five times through the incomplete moderators. For each one:
   regress it on the effect size and the other moderators in the studies where it is observed; repeat the regression in a bootstrap resample of those studies; predict the moderator
   for the observed studies from the first regression and for the studies with a missing value from the second; for each missing value find the five observed studies with the
   closest predictions and copy the observed value of one of them, chosen at random.
4. Repeat step 3 to obtain 20 completed data sets and fit the same mixed-effects meta-regression (REML) to each.
5. Pool the 20 sets of coefficients and standard errors with Rubin's rules, with the small-sample degrees of freedom of Barnard and Rubin (1999).
6. Compare R, Python and Julia.

### R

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

# A small random number generator that gives the same stream in R, Python and Julia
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

### Python

```python
# Multiple imputation of missing moderators, written out in full, then meta-regression and Rubin's rules
import numpy as np
from scipy import stats
import metadat
import metafor as mf

dat  = metadat.load("dat.bangertdrowns2004", as_frame=True)   # 48 studies of writing-to-learn interventions
mods = ["length", "wic", "feedback", "info", "pers", "imag", "meta"]
yi, vi = dat["yi"].to_numpy(float), dat["vi"].to_numpy(float)
Z0 = dat[mods].to_numpy(float)                                # missing values are NaN
k  = len(yi)

# Complete-case analysis: only the studies with all seven moderators observed
cc     = ~np.isnan(Z0).any(axis=1)
res_cc = mf.rma(yi[cc], vi[cc], mods=Z0[cc])

# A small random number generator that gives the same stream in R, Python and Julia
state = 20261130.0
def runif1():
    global state
    state = (16807.0 * state) % 2147483647.0
    return state / 2147483647.0

def randint(n):               # 0, 1, ..., n - 1
    return int(np.floor(runif1() * n))

# Least squares with a very small ridge term, so that a resample in which a moderator is constant still has a solution
def ols(X, y):
    A = X.T @ X
    return np.linalg.solve(A + np.diag(1e-5 * np.diag(A) + 1e-8), X.T @ y)

# One completed copy of the moderators: chained predictive mean matching with a bootstrap step
def impute_once(n_iter=5, n_donors=5):
    Z    = Z0.copy()
    miss = np.isnan(Z0)
    inc  = [j for j in range(len(mods)) if miss[:, j].any()]
    for j in inc:                                     # starting values: random observed values
        obs = np.flatnonzero(~miss[:, j])
        for i in np.flatnonzero(miss[:, j]):
            Z[i, j] = Z[obs[randint(len(obs))], j]
    for _ in range(n_iter):
        for j in inc:
            obs  = np.flatnonzero(~miss[:, j])
            X    = np.column_stack([np.ones(k), yi, np.delete(Z, j, axis=1)])   # predictors: effect size and the other moderators
            boot = obs[[randint(len(obs)) for _ in range(len(obs))]]
            b_hat  = ols(X[obs], Z[obs, j])                                     # coefficients from the observed studies
            b_star = ols(X[boot], Z[boot, j])                                   # coefficients from a bootstrap resample of them
            fit_obs = X[obs] @ b_hat
            for i in np.flatnonzero(miss[:, j]):
                d      = np.round(np.abs(fit_obs - X[i] @ b_star), 8)
                donors = obs[np.lexsort((obs, d))[:n_donors]]                   # the studies with the closest predicted values
                Z[i, j] = Z[donors[randint(n_donors)], j]                       # copy the observed value of one of them
    return Z

# Twenty completed data sets, one meta-regression per data set
M    = 20
imps = [impute_once() for _ in range(M)]
fits = [mf.rma(yi, vi, mods=Z) for Z in imps]

# Rubin's rules
Q    = np.column_stack([np.ravel(f.beta) for f in fits])      # coefficients, one column per imputation
U    = np.column_stack([np.ravel(f.se) ** 2 for f in fits])   # their squared standard errors
qbar = Q.mean(axis=1)                                         # pooled coefficients
ubar = U.mean(axis=1)                                         # within-imputation variance
b    = Q.var(axis=1, ddof=1)                                  # between-imputation variance
tot  = ubar + (1 + 1 / M) * b                                 # total variance
se   = np.sqrt(tot)
lam  = (1 + 1 / M) * b / tot                                  # share of the variance that is due to the missing values
df_com = k - len(qbar)                                        # residual degrees of freedom with complete data
df_old = (M - 1) / lam ** 2
df_obs = (df_com + 1) / (df_com + 3) * df_com * (1 - lam)
df     = df_old * df_obs / (df_old + df_obs)                  # Barnard and Rubin (1999) small-sample degrees of freedom
tval   = qbar / se
pval   = 2 * stats.t.sf(np.abs(tval), df)
ci_lb  = qbar - stats.t.ppf(0.975, df) * se
ci_ub  = qbar + stats.t.ppf(0.975, df) * se
tau2_mean = np.mean([float(np.ravel(f.tau2)[0]) for f in fits])
```

### Julia

```julia
# Multiple imputation of missing moderators, written out in full, then meta-regression and Rubin's rules
using Metafor, Metadat, Statistics, LinearAlgebra, Distributions

dat  = Metadat.dat_bangertdrowns2004()   # 48 studies of writing-to-learn interventions
mods = ["length", "wic", "feedback", "info", "pers", "imag", "meta"]
yi = Float64.(dat.yi); vi = Float64.(dat.vi)
Z0 = hcat([Float64.(coalesce.(getproperty(dat, Symbol(v)), NaN)) for v in mods]...)   # missing values become NaN
k  = length(yi)

# Complete-case analysis: only the studies with all seven moderators observed
cc     = [!any(isnan, Z0[i, :]) for i in 1:k]
res_cc = rma(yi[cc], vi[cc]; mods = Z0[cc, :])

# A small random number generator that gives the same stream in R, Python and Julia
state = Ref(20261130.0)
runif1() = (state[] = mod(16807.0 * state[], 2147483647.0); state[] / 2147483647.0)
randint(n) = floor(Int, runif1() * n) + 1

# Least squares with a very small ridge term, so that a resample in which a moderator is constant still has a solution
ols(X, y) = (A = X' * X; (A + Diagonal(1e-5 .* diag(A) .+ 1e-8)) \ (X' * y))

# One completed copy of the moderators: chained predictive mean matching with a bootstrap step
function impute_once(; n_iter = 5, n_donors = 5)
    Z    = copy(Z0)
    miss = isnan.(Z0)
    inc  = [j for j in 1:length(mods) if any(miss[:, j])]
    for j in inc                                      # starting values: random observed values
        obs = findall(.!miss[:, j])
        for i in findall(miss[:, j])
            Z[i, j] = Z[obs[randint(length(obs))], j]
        end
    end
    for _ in 1:n_iter, j in inc
        obs  = findall(.!miss[:, j])
        X    = hcat(ones(k), yi, Z[:, setdiff(1:length(mods), j)])      # predictors: effect size and the other moderators
        boot = obs[[randint(length(obs)) for _ in 1:length(obs)]]
        b_hat  = ols(X[obs, :], Z[obs, j])                              # coefficients from the observed studies
        b_star = ols(X[boot, :], Z[boot, j])                            # coefficients from a bootstrap resample of them
        fit_obs = X[obs, :] * b_hat
        for i in findall(miss[:, j])
            d      = round.(abs.(fit_obs .- dot(X[i, :], b_star)); digits = 8)
            donors = obs[sortperm(collect(zip(d, obs)))[1:n_donors]]    # the studies with the closest predicted values
            Z[i, j] = Z[donors[randint(n_donors)], j]                   # copy the observed value of one of them
        end
    end
    Z
end

# Twenty completed data sets, one meta-regression per data set
M    = 20
imps = [impute_once() for _ in 1:M]
fits = [rma(yi, vi; mods = Z) for Z in imps]

# Rubin's rules
Q    = hcat([vec(f.beta) for f in fits]...)          # coefficients, one column per imputation
U    = hcat([vec(f.se) .^ 2 for f in fits]...)       # their squared standard errors
qbar = vec(mean(Q, dims = 2))                        # pooled coefficients
ubar = vec(mean(U, dims = 2))                        # within-imputation variance
b    = vec(var(Q, dims = 2))                         # between-imputation variance
tot  = ubar .+ (1 + 1 / M) .* b                      # total variance
se   = sqrt.(tot)
lambda = (1 + 1 / M) .* b ./ tot                     # share of the variance that is due to the missing values
df_com = k - length(qbar)                            # residual degrees of freedom with complete data
df_old = (M - 1) ./ lambda .^ 2
df_obs = (df_com + 1) / (df_com + 3) * df_com .* (1 .- lambda)
df     = df_old .* df_obs ./ (df_old .+ df_obs)      # Barnard and Rubin (1999) small-sample degrees of freedom
tval   = qbar ./ se
pval   = 2 .* ccdf.(TDist.(df), abs.(tval))
ci_lb  = qbar .- quantile.(TDist.(df), 0.975) .* se
ci_ub  = qbar .+ quantile.(TDist.(df), 0.975) .* se
tau2_mean = mean(first(f.tau2) for f in fits)
```

The snippets run on their own once the packages are installed (the Python snippet uses scipy for the t distribution, the Julia snippet uses Distributions). The scripts that
produced the saved results (`mi.R`, `mi.py`, `mi.jl`) run these snippets and write the numbers to a results file; `build_page.py` turns the three results files into this page.

## Results

The summary shows the R 5.3-4 values: the complete-case fit (41 studies) beside the pooled fit after multiple imputation (48 studies, 20 imputations).
The last two columns are the degrees of freedom of the pooled t-test and lambda, the share of the total variance of the coefficient that is due to the missing values.

| Coefficient | Complete cases: estimate (SE) | p | Multiple imputation: estimate (SE) | p | df | lambda |
|---|---|---|---|---|---|---|
| intercept | 0.2689 (0.2154) | 0.2119 | 0.3975 (0.2447) | 0.1128 | 37.2 | 0.024 |
| length | 0.0072 (0.0078) | 0.3555 | 0.0131 (0.0088) | 0.1449 | 37.1 | 0.025 |
| wic | -0.0472 (0.1097) | 0.6666 | -0.0622 (0.1314) | 0.6392 | 34.6 | 0.082 |
| feedback | 0.0677 (0.1080) | 0.5310 | -0.0083 (0.1216) | 0.9457 | 34.3 | 0.088 |
| info | -0.2233 (0.2029) | 0.2711 | -0.3106 (0.2355) | 0.1951 | 37.7 | 0.012 |
| pers | -0.1137 (0.1898) | 0.5490 | -0.3268 (0.1994) | 0.1098 | 36.5 | 0.039 |
| imag | 0.4106 (0.1847) | 0.0262 | 0.2097 (0.2117) | 0.3282 | 37.7 | 0.011 |
| meta | 0.2010 (0.1742) | 0.2486 | 0.4659 (0.1781) | 0.0128 | 36.8 | 0.032 |

The residual heterogeneity variance tau2 is 0.0223 in the complete-case fit and averages 0.0469 over the 20 completed data sets
(range 0.0418 to 0.0535).

### Data and complete-case fit

| Data and complete-case fit | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| number of studies | 48 | 48 | 48 | 0 | ok |
| studies with all moderators observed | 41 | 41 | 41 | 0 | ok |
| missing values per moderator (length, wic, feedback, info, pers, imag, meta) | 2, 2, 1, ... (7 values) | 2, 2, 1, ... (7 values) | 2, 2, 1, ... (7 values) | 0 | ok |
| complete-case coefficient, intercept | 0.268887 | 0.268887 | 0.268887 | 4.4e-15 | ok |
| complete-case coefficient, length | 0.00721753 | 0.00721753 | 0.00721753 | 3.1e-17 | ok |
| complete-case coefficient, wic | -0.0472427 | -0.0472427 | -0.0472427 | 3.9e-16 | ok |
| complete-case coefficient, feedback | 0.0676564 | 0.0676564 | 0.0676564 | 2.6e-16 | ok |
| complete-case coefficient, info | -0.223323 | -0.223323 | -0.223323 | 2.1e-15 | ok |
| complete-case coefficient, pers | -0.113714 | -0.113714 | -0.113714 | 4.4e-16 | ok |
| complete-case coefficient, imag | 0.410624 | 0.410624 | 0.410624 | 7.8e-16 | ok |
| complete-case coefficient, meta | 0.200961 | 0.200961 | 0.200961 | 1.1e-15 | ok |
| complete-case standard errors | 0.215384, 0.00781157, 0.109663, ... (8 values) | 0.215384, 0.00781157, 0.109663, ... (8 values) | 0.215384, 0.00781157, 0.109663, ... (8 values) | 6.1e-16 | ok |
| complete-case p values | 0.211883, 0.35551, 0.666614, ... (8 values) | 0.211883, 0.35551, 0.666614, ... (8 values) | 0.211883, 0.35551, 0.666614, ... (8 values) | 6.5e-15 | ok |
| complete-case tau2 | 0.0223318 | 0.0223318 | 0.0223318 | 3.8e-17 | ok |

### Imputations

The imputed values themselves are compared, not only the model results: the three languages must draw the same donors for every missing value.

| Imputations | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| imputed values in the first completed data set (11 values) | 9, 15, 1, ... (11 values) | 9, 15, 1, ... (11 values) | 9, 15, 1, ... (11 values) | 0 | ok |
| sum of the imputed values, per imputation | 31, 20, 31, ... (20 values) | 31, 20, 31, ... (20 values) | 31, 20, 31, ... (20 values) | 0 | ok |
| sum of all imputed values | 575 | 575 | 575 | 0 | ok |
| state of the generator after the last draw | 1.26075e+09 | 1.26075e+09 | 1.26075e+09 | 0 | ok |
| coefficients of the fit to the first completed data set | 0.388016, 0.0138133, -0.0542134, ... (8 values) | 0.388016, 0.0138133, -0.0542134, ... (8 values) | 0.388016, 0.0138133, -0.0542134, ... (8 values) | 4.2e-15 | ok |
| tau2 of that fit | 0.043482 | 0.043482 | 0.043482 | 9.7e-17 | ok |

### Pooled results

| Pooled results (Rubin's rules) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| pooled coefficient, intercept | 0.397457 | 0.397457 | 0.397457 | 1.1e-15 | ok |
| pooled coefficient, length | 0.013134 | 0.013134 | 0.013134 | 3.6e-17 | ok |
| pooled coefficient, wic | -0.0621588 | -0.0621588 | -0.0621588 | 1.3e-16 | ok |
| pooled coefficient, feedback | -0.00834934 | -0.00834934 | -0.00834934 | 1.4e-16 | ok |
| pooled coefficient, info | -0.310593 | -0.310593 | -0.310593 | 1.2e-15 | ok |
| pooled coefficient, pers | -0.326828 | -0.326828 | -0.326828 | 2.8e-16 | ok |
| pooled coefficient, imag | 0.209655 | 0.209655 | 0.209655 | 4.2e-16 | ok |
| pooled coefficient, meta | 0.465938 | 0.465938 | 0.465938 | 2.8e-16 | ok |
| pooled standard error, intercept | 0.244737 | 0.244737 | 0.244737 | 2.5e-16 | ok |
| pooled standard error, length | 0.00881897 | 0.00881897 | 0.00881897 | 0 | ok |
| pooled standard error, wic | 0.131422 | 0.131422 | 0.131422 | 2.2e-16 | ok |
| pooled standard error, feedback | 0.121638 | 0.121638 | 0.121638 | 3.2e-16 | ok |
| pooled standard error, info | 0.235483 | 0.235483 | 0.235483 | 4.4e-16 | ok |
| pooled standard error, pers | 0.199436 | 0.199436 | 0.199436 | 4.7e-16 | ok |
| pooled standard error, imag | 0.211663 | 0.211663 | 0.211663 | 1.7e-16 | ok |
| pooled standard error, meta | 0.178099 | 0.178099 | 0.178099 | 3.1e-16 | ok |
| p value, intercept | 0.112823 | 0.112823 | 0.112823 | 1.0e-15 | ok |
| p value, length | 0.144854 | 0.144854 | 0.144854 | 6.9e-16 | ok |
| p value, wic | 0.639207 | 0.639207 | 0.639207 | 6.7e-16 | ok |
| p value, feedback | 0.945674 | 0.945674 | 0.945674 | 1.0e-15 | ok |
| p value, info | 0.195146 | 0.195146 | 0.195146 | 1.5e-15 | ok |
| p value, pers | 0.10985 | 0.10985 | 0.10985 | 2.5e-16 | ok |
| p value, imag | 0.328238 | 0.328238 | 0.328238 | 3.9e-16 | ok |
| p value, meta | 0.0128173 | 0.0128173 | 0.0128173 | 4.3e-17 | ok |
| within-imputation variances | 0.0584452, 7.58197e-05, 0.0158543, ... (8 values) | 0.0584452, 7.58197e-05, 0.0158543, ... (8 values) | 0.0584452, 7.58197e-05, 0.0158543, ... (8 values) | 4.2e-17 | ok |
| between-imputation variances | 0.00138175, 1.86145e-06, 0.00135004, ... (8 values) | 0.00138175, 1.86145e-06, 0.00135004, ... (8 values) | 0.00138175, 1.86145e-06, 0.00135004, ... (8 values) | 6.6e-17 | ok |
| share of variance due to missing values (lambda) | 0.0242225, 0.0251308, 0.0820723, ... (8 values) | 0.0242225, 0.0251308, 0.0820723, ... (8 values) | 0.0242225, 0.0251308, 0.0820723, ... (8 values) | 1.6e-15 | ok |
| degrees of freedom | 37.173, 37.1352, 34.5801, ... (8 values) | 37.173, 37.1352, 34.5801, ... (8 values) | 37.173, 37.1352, 34.5801, ... (8 values) | 8.5e-14 | ok |
| t values | 1.62402, 1.48929, -0.472969, ... (8 values) | 1.62402, 1.48929, -0.472969, ... (8 values) | 1.62402, 1.48929, -0.472969, ... (8 values) | 5.6e-15 | ok |
| CI lower bounds | -0.098349, -0.00473269, -0.329076, ... (8 values) | -0.098349, -0.00473269, -0.329076, ... (8 values) | -0.098349, -0.00473269, -0.329076, ... (8 values) | 1.1e-15 | ok |
| CI upper bounds | 0.893263, 0.0310008, 0.204759, ... (8 values) | 0.893263, 0.0310008, 0.204759, ... (8 values) | 0.893263, 0.0310008, 0.204759, ... (8 values) | 1.6e-15 | ok |
| mean tau2 over the imputations | 0.0468941 | 0.0468941 | 0.0468941 | 2.8e-17 | ok |
| smallest tau2 | 0.0417756 | 0.0417756 | 0.0417756 | 3.5e-17 | ok |
| largest tau2 | 0.053519 | 0.053519 | 0.053519 | 6.2e-17 | ok |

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

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 54 quantities (a vector counts as one quantity, and the difference shown is the largest over its elements). The largest absolute difference from R is 8.5e-14. No quantity differs by more than 1e-6, the tolerance of the check column. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

Imputation is a random procedure, so agreement to this level needs two things that the scripts provide. The random numbers come from the same hand-written generator
in each language, so no language-specific generator is involved. And the choice of donors must not depend on rounding error, so the distances between predicted
values are rounded to eight decimals and ties are broken by study order. The identical imputed values in the table above show that both conditions hold for these data.

## How to read it

- **What changed.** In the complete-case fit the only moderator with a p value below 0.05 is `imag` (estimate 0.4106, p = 0.0262). After multiple imputation, with
  all 48 studies, it is `meta` (estimate 0.4659, 95% interval 0.1050 to 0.8269, p = 0.0128), and `imag` is no longer distinguishable from zero
  (estimate 0.2097, p = 0.3282). Seven studies were excluded from the complete-case fit, and their effect sizes carry information that changes the picture.
- **Do not pick the analysis by its result.** Neither set of p values is the true one. The complete-case analysis is unbiased only if the excluded studies are a random subset;
  multiple imputation is valid if the chance that a moderator is missing depends only on observed quantities (missing at random) and the imputation model is adequate. With
  eight coefficients and 48 studies, both fits are fragile, and a single p value crossing 0.05 is weak evidence either way.
- **lambda and the degrees of freedom.** lambda is below 0.09 for every coefficient: little of the uncertainty comes from the imputation, because only 11 values
  are missing. The degrees of freedom (34.3 to 37.7) stay close to the complete-data residual degrees of freedom, 48 - 8 = 40.
  The pooled tests use a t distribution with these degrees of freedom, while the complete-case column uses the default z-test of `rma`, so the two p value columns are not on exactly the same footing.
- **Why the effect size is a predictor.** The imputation model for each moderator includes the effect size `yi`. Leaving the outcome out of the imputation model weakens the association between the
  imputed moderator values and the outcome and biases the moderator coefficients toward zero. The sampling variance is not used as a predictor here.
- **How this differs from mice.** mice draws regression parameters from their posterior distribution, offers a separate method for each type of variable (for example logistic regression for
  yes/no variables) and has many diagnostics. The code here uses one method for all moderators (predictive mean matching, which only ever imputes values that were observed, so yes/no
  moderators stay 0 or 1), represents parameter uncertainty by a bootstrap resample, and has no diagnostics. It is meant to show the mechanics and to give identical numbers in three languages.
  The R-only table above shows that, for these data, its pooled results are close to those from mice imputations.
- **Number of imputations.** Twenty imputations are used. With lambda this small, the pooled estimates change little with more imputations; with more missing data, use more.
- **Using your own imputations.** The Rubin's rules block does not depend on how the completed data sets were made. Imputations from mice in R, from `statsmodels.imputation.mice` in Python or from any other
  tool can be passed through the same lines: fit `rma` to each completed data set, collect the coefficients and squared standard errors, and pool.

## Not yet available

Nothing in the three metafor packages is missing for this page. The imputation engine is not part of metafor: R users normally use the mice package, which has no counterpart
inside the Python and Julia packages, so the imputation here is the hand-written procedure shown above. Pooled tests of several coefficients at once (the multivariate Wald
test that mice provides as `D1`) are not covered.

## Credit

Inspired by the "Multiple Imputation with the mice and metafor Packages" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:multiple_imputation_with_mice_and_metafor; see the original for the R version. The text and code on this page were written for this project. Rubin's rules follow Rubin (1987), Multiple Imputation for Nonresponse in Surveys; the degrees of freedom follow Barnard and Rubin (1999), Biometrika 86, 948-955.
