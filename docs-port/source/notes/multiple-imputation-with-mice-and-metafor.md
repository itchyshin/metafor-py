# Multiple imputation for missing moderators

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Multiple imputation for missing moderators</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:multiple_imputation_with_mice_and_metafor).

Checked against R <code>metafor</code> 5.3-4: 41 values, largest difference 3.2e-15. [Details](../r-check/notes/multiple-imputation-with-mice-and-metafor.md)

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

## Code

1. Fit the meta-regression to the complete cases, as the reference point.
3. Impute. Start by filling each missing value with a randomly chosen observed value of the same moderator. Then cycle five times through the incomplete moderators. For each one:
   regress it on the effect size and the other moderators in the studies where it is observed; repeat the regression in a bootstrap resample of those studies; predict the moderator
   for the observed studies from the first regression and for the studies with a missing value from the second; for each missing value find the five observed studies with the
   closest predictions and copy the observed value of one of them, chosen at random.
4. Repeat step 3 to obtain 20 completed data sets and fit the same mixed-effects meta-regression (REML) to each.
5. Pool the 20 sets of coefficients and standard errors with Rubin's rules, with the small-sample degrees of freedom of Barnard and Rubin (1999).

```python
# Multiple imputation of missing moderators, written out in full, then meta-regression and Rubin's rules
import numpy as np
from scipy import stats
import metafor as mf

dat  = mf.load_dataset("dat.bangertdrowns2004")   # 48 studies of writing-to-learn interventions
mods = ["length", "wic", "feedback", "info", "pers", "imag", "meta"]
yi, vi = dat["yi"].to_numpy(float), dat["vi"].to_numpy(float)
Z0 = dat[mods].to_numpy(float)                                # missing values are NaN
k  = len(yi)

# Complete-case analysis: only the studies with all seven moderators observed
cc     = ~np.isnan(Z0).any(axis=1)
res_cc = mf.rma(yi[cc], vi[cc], mods=Z0[cc])

# A small random number generator that gives the same stream in R and Python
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

The snippets run on their own from a clone of the repository (see Getting started) (the Python snippet uses scipy for the t distribution).

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print("complete cases:", int(cc.sum()), "of", k)
print(res_cc)
print("pooled coefficients:", qbar)
print("standard errors:", se)
print("p values:", pval)
print("share of variance due to missing values:", lam)
print("mean tau2 over the 20 imputations:", tau2_mean)
```

What the code prints with those lines added:

```text
complete cases: 41 of 48

Mixed-Effects Model (k = 41; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.0223 (SE = 0.0153)
tau (square root of estimated tau^2 value):             0.1494
I^2 (residual heterogeneity / unaccounted variability): 36.91%
H^2 (unaccounted variability / sampling variability):   1.59
R^2 (amount of heterogeneity accounted for):            21.01%

Test for Residual Heterogeneity:
QE(df = 33) = 51.4963, p-val = 0.0211

Test of Moderators (coefficients 2:8):
QM(df = 7) = 11.7175, p-val = 0.1102

Model Results:

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt    0.2689  0.2154   1.2484  0.2119  -0.1533  0.6910    
.1         0.0072  0.0078   0.9240  0.3555  -0.0081  0.0225    
.2        -0.0472  0.1097  -0.4308  0.6666  -0.2622  0.1677    
.3         0.0677  0.1080   0.6265  0.5310  -0.1440  0.2793    
.4        -0.2233  0.2029  -1.1006  0.2711  -0.6210  0.1744    
.5        -0.1137  0.1898  -0.5992  0.5490  -0.4857  0.2582    
.6         0.4106  0.1847   2.2233  0.0262   0.0486  0.7726  * 
.7         0.2010  0.1742   1.1537  0.2486  -0.1404  0.5424    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

pooled coefficients: [ 0.39745684  0.01313404 -0.0621588  -0.00834934 -0.3105928  -0.32682832
  0.20965537  0.46593778]
standard errors: [0.24473676 0.00881897 0.13142246 0.1216379  0.23548314 0.19943613
 0.21166345 0.17809947]
p values: [0.11282279 0.14485445 0.63920696 0.94567417 0.19514592 0.10984988
 0.32823812 0.01281725]
share of variance due to missing values: [0.02422251 0.02513077 0.08207229 0.08822069 0.01217662 0.03946239
 0.01120826 0.03236801]
mean tau2 over the 20 imputations: 0.04689407756197692
```

## Results

the complete-case fit (41 studies) beside the pooled fit after multiple imputation (48 studies, 20 imputations). The last two columns are the degrees of freedom of the pooled t-test and lambda, the share of the total variance of the coefficient that is due to the missing values.

The residual heterogeneity variance tau2 is 0.0223 in the complete-case fit and averages 0.0469 over the 20 completed data sets
(range 0.0418 to 0.0535).

### Imputations

| Imputations | Python |
|---|---|
| imputed values in the first completed data set (11 values) | 9, 15, 1, ... (11 values) |
| sum of the imputed values, per imputation | 31, 20, 31, ... (20 values) |
| sum of all imputed values | 575 |
| state of the generator after the last draw | 1.26075e+09 |
| coefficients of the fit to the first completed data set | 0.388016, 0.0138133, -0.0542134, ... (8 values) |
| tau2 of that fit | 0.043482 |


## How to read this

In the complete-case fit the only moderator with a p value below 0.05 is `imag` (estimate 0.4106, p = 0.0262). After multiple imputation, with all 48 studies, it is `meta` (estimate 0.4659, 95% interval 0.1050 to 0.8269, p = 0.0128), and `imag` is no longer distinguishable from zero (estimate 0.2097, p = 0.3282). Seven studies were excluded from the complete-case fit, and their effect sizes carry information that changes the picture. Neither set of p values is the true one. The complete-case analysis is unbiased only if the excluded studies are a random subset; multiple imputation is valid if the chance that a moderator is missing depends only on observed quantities (missing at random) and the imputation model is adequate. With eight coefficients and 48 studies, both fits are fragile, and a single p value crossing 0.05 is weak evidence either way. lambda is below 0.09 for every coefficient: little of the uncertainty comes from the imputation, because only 11 values are missing.


## Not yet available

Nothing in <code>metafor</code> for Python is missing for this page. The imputation engine is not part of <code>metafor</code>: R users normally use the mice package, which has no counterpart
inside the Python package, so the imputation here is the hand-written procedure shown above. Pooled tests of several coefficients at once (the multivariate Wald
test that mice provides as `D1`) are not covered.

## Credit

Inspired by the "Multiple Imputation with the mice and <code>metafor</code> Packages" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:multiple_imputation_with_mice_and_metafor](https://www.metafor-project.org/doku.php/tips:multiple_imputation_with_mice_and_metafor); see the original for the R version. The text and code on this page were written for this project. Rubin's rules follow Rubin (1987), Multiple Imputation for Nonresponse in Surveys; the degrees of freedom follow Barnard and Rubin (1999), Biometrika 86, 948-955.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
