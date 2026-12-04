# I^2 for multilevel and multivariate models

## Description

In a model with one random effect, I^2 is the share of the total variability in the observed effects that is due to heterogeneity rather than sampling error, and `rma()` prints it.
`rma.mv()` does not print an I^2, because with several random effects, or correlated effect sizes, the question has to be made precise: which variance is compared with which, and what is the
"typical" sampling variance when the studies have different variances and correlated errors? This page computes I^2 for any `rma.mv` model from three ingredients that the fitted
object and the sampling covariance matrix supply, and checks it three ways: against `rma()` on a one-level model, on a three-level model where I^2 is split over the levels, and on a
multivariate model with a block-diagonal sampling covariance matrix.

The definition used here: let V be the sampling covariance matrix, W its inverse, X the design matrix of the fixed effects with p columns, and k the number of effect sizes. With
P = W - W X (X' W X)^-1 X' W, the typical sampling variance is s^2 = (k - p) / trace(P). For a model with only a mean and a diagonal V this is the familiar Higgins and Thompson typical variance. The
random-effects variance is the average, over the k effect sizes, of the part of the model-implied variance that is not sampling variance; with several random-effects terms and an overall mean it is
the sum of the variance components. Then I^2 (total) = tau^2 / (tau^2 + s^2), and the I^2 for one level is its variance component divided by (tau^2 + s^2), so the levels and the sampling part add up to 100 percent.

The helper never forms the k x k matrix P; it needs only the diagonal of P, which it gets from W X and (X' W X)^-1, and it can return the quantities for each group of rows (for example each outcome).

We use the BCG vaccine trials (`dat.bcg`, 13 trials, log risk ratio), the school-district data of `dat.konstantopoulos2011` (56 effect sizes from schools within districts) and
the periodontal disease trials of `dat.berkey1998` (two correlated outcomes per trial). The rows are not shown here. We run R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Write one function that takes a fitted `rma.mv` model and its sampling covariance matrix V and returns s^2, tau^2, I^2 and H^2, overall and optionally per group. It needs the design matrix (`model.matrix`) and the marginal covariance matrix of the observed effects (`vcov(res, type = "obs")`).
2. Check it on the BCG data, where `rma()` reports I^2 itself, with and without a moderator (publication year).
3. Apply it to a three-level model and divide I^2 into a district part and a school part.
4. Build a block-diagonal V with `bldiag` for a multivariate model (structure `UN`), compute I^2 overall and for each outcome, and see what dropping the covariances from V does.

### R

```r
# I^2 for multilevel and multivariate models, from the sampling covariance matrix V
library(metafor)
library(metadat)

# Typical sampling variance s2, random-effects variance tau2, I^2 and H^2 for a fitted rma.mv model.
# V is the sampling covariance matrix given to rma.mv. With `group` (one label per effect size) the same
# quantities are also returned for each group, using the rows of that group only.
i2.mv <- function(res, V, group = NULL, p.group = 1) {
  W   <- chol2inv(chol(V))                        # inverse of V from its Cholesky factor
  WX  <- W %*% model.matrix(res)
  A   <- solve(crossprod(model.matrix(res), WX))  # (X' W X)^-1
  dP  <- diag(W) - rowSums((WX %*% A) * WX)       # diagonal of P, without forming the k x k matrix P
  ex  <- diag(vcov(res, type = "obs")) - diag(V)  # part of each marginal variance that is not sampling variance
  est <- function(i, p) {
    s2 <- (length(i) - p) / sum(dP[i]); tau2 <- mean(ex[i])
    c(s2 = s2, tau2 = tau2, I2 = 100 * tau2 / (tau2 + s2), H2 = (tau2 + s2) / s2)
  }
  out <- as.list(est(seq_len(res$k), res$p))
  if (!is.null(group)) out$by <- t(sapply(split(seq_len(res$k), group), est, p = p.group))
  out
}

# 1. BCG trials, one random effect: compare with the I^2 that rma() reports
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
uni   <- rma(yi, vi, data = dat)
mv    <- rma.mv(yi, vi, random = ~ 1 | trial, data = dat)
i2.a  <- i2.mv(mv, diag(dat$vi))
uni.m <- rma(yi, vi, mods = ~ year, data = dat)                        # moderator: publication year
mv.m  <- rma.mv(yi, vi, mods = ~ year, random = ~ 1 | trial, data = dat)
i2.b  <- i2.mv(mv.m, diag(dat$vi))

# 2. Three-level model: schools nested in districts, I^2 divided over the levels
dat2 <- dat.konstantopoulos2011
mv3  <- rma.mv(yi, vi, random = ~ 1 | district / school, data = dat2)
i2.c <- i2.mv(mv3, diag(dat2$vi))
tot3 <- i2.c$tau2 + i2.c$s2
I2.level <- 100 * mv3$sigma2 / tot3             # district level, school level
I2.district <- I2.level[1]
I2.school   <- I2.level[2]

# 3. Two outcomes per trial, block-diagonal V (periodontal disease trials), I^2 overall and per outcome
dat3 <- dat.berkey1998
V <- bldiag(lapply(split(dat3[, c("v1i", "v2i")], dat3$trial), as.matrix))
mv.u <- rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat3)
i2.d  <- i2.mv(mv.u, V, group = dat3$outcome)
i2.d0 <- i2.mv(mv.u, diag(diag(V)))             # same fit, but the covariances inside V are dropped
```

### Python

```python
# I^2 for multilevel and multivariate models, from the sampling covariance matrix V
import numpy as np
import metadat
import metafor as mf

# Typical sampling variance s2, random-effects variance tau2, I^2 and H^2 for a fitted rma_mv model.
# V is the sampling covariance matrix given to rma_mv. With `group` (one label per effect size) the same
# quantities are also returned for each group, using the rows of that group only.
def i2_mv(res, V, group=None, p_group=1):
    V = np.asarray(V, float)
    L = np.linalg.cholesky(V)
    W = np.linalg.inv(L).T @ np.linalg.inv(L)             # inverse of V from its Cholesky factor
    X = np.asarray(mf.model_matrix(res), float)
    WX = W @ X
    A = np.linalg.inv(X.T @ WX)                           # (X' W X)^-1
    dP = np.diag(W) - ((WX @ A) * WX).sum(axis=1)         # diagonal of P, without forming the k x k matrix P
    ex = np.diag(np.asarray(mf.vcov(res, type="obs"), float)) - np.diag(V)   # part of each marginal variance that is not sampling variance
    def est(i, p):
        s2 = (len(i) - p) / dP[i].sum(); tau2 = ex[i].mean()
        return dict(s2=s2, tau2=tau2, I2=100 * tau2 / (tau2 + s2), H2=(tau2 + s2) / s2)
    out = est(np.arange(res.k), res.p)
    if group is not None:
        g = np.asarray(group)
        out["by"] = {str(u): est(np.where(g == u)[0], p_group) for u in np.unique(g)}
    return out

# 1. BCG trials, one random effect: compare with the I^2 that rma() reports
d = metadat.load("dat.bcg", as_frame=True)
dat = mf.escalc("RR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"])
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)
trial = d["trial"].to_numpy()
year = d["year"].to_numpy(float)
uni   = mf.rma(yi, vi)
mv    = mf.rma_mv(yi, vi, random=["~ 1 | trial"], data=dict(trial=trial))
i2_a  = i2_mv(mv, np.diag(vi))
uni_m = mf.rma(yi, vi, mods=year)                                    # moderator: publication year
mv_m  = mf.rma_mv(yi, vi, mods=year, random=["~ 1 | trial"], data=dict(trial=trial))
i2_b  = i2_mv(mv_m, np.diag(vi))

# 2. Three-level model: schools nested in districts, I^2 divided over the levels
d2 = metadat.load("dat.konstantopoulos2011", as_frame=True)
mv3  = mf.rma_mv(d2["yi"], d2["vi"], random=["~ 1 | district/school"], data=d2)
i2_c = i2_mv(mv3, np.diag(d2["vi"].to_numpy(float)))
tot3 = i2_c["tau2"] + i2_c["s2"]
I2_level = 100 * np.asarray(mv3.sigma2) / tot3          # district level, school level
I2_district, I2_school = I2_level[0], I2_level[1]

# 3. Two outcomes per trial, block-diagonal V (periodontal disease trials), I^2 overall and per outcome
d3 = metadat.load("dat.berkey1998", as_frame=True)
tr = d3["trial"].to_numpy()
V = mf.bldiag([np.column_stack([d3["v1i"].to_numpy(float)[tr == t], d3["v2i"].to_numpy(float)[tr == t]]) for t in np.unique(tr)])
mv_u = mf.rma_mv(d3["yi"], V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=d3)
i2_d  = i2_mv(mv_u, V, group=d3["outcome"].to_numpy())
i2_d0 = i2_mv(mv_u, np.diag(np.diag(V)))                # same fit, but the covariances inside V are dropped
```

### Julia

```julia
# I^2 for multilevel and multivariate models, from the sampling covariance matrix V
using Metafor, Metadat, LinearAlgebra, Statistics

# Typical sampling variance s2, random-effects variance tau2, I^2 and H^2 for a fitted rma_mv model.
# V is the sampling covariance matrix given to rma_mv. With `group` (one label per effect size) the same
# quantities are also returned for each group, using the rows of that group only.
function i2_mv(res, V; group = nothing, p_group = 1)
    V = Matrix{Float64}(V)
    W = inv(cholesky(Symmetric(V)))                       # inverse of V from its Cholesky factor
    X = Matrix{Float64}(model_matrix(res))
    WX = W * X
    A = inv(X' * WX)                                      # (X' W X)^-1
    dP = diag(W) .- vec(sum((WX * A) .* WX, dims = 2))    # diagonal of P, without forming the k x k matrix P
    ex = diag(Matrix{Float64}(vcov(res; type = "obs"))) .- diag(V)   # part of each marginal variance that is not sampling variance
    est(i, p) = begin
        s2 = (length(i) - p) / sum(dP[i]); tau2 = mean(ex[i])
        (s2 = s2, tau2 = tau2, I2 = 100 * tau2 / (tau2 + s2), H2 = (tau2 + s2) / s2)
    end
    tot = est(1:res.k, res.p)
    group === nothing && return tot
    by = [est(findall(==(u), group), p_group) for u in sort(unique(group))]
    return merge(tot, (by = by,))
end

# 1. BCG trials, one random effect: compare with the I^2 that rma() reports
d   = Metadat.dat_bcg()
dat = escalc("RR"; ai = d.tpos, bi = d.tneg, ci = d.cpos, di = d.cneg)
yi, vi = Float64.(dat.yi), Float64.(dat.vi)
year = Float64.(d.year)
uni   = rma(yi, vi)
mv    = rma_mv(yi, vi; random = ["~ 1 | trial"], data = (trial = d.trial,))
i2_a  = i2_mv(mv, Diagonal(vi))
uni_m = rma(yi, vi; mods = year)                                     # moderator: publication year
mv_m  = rma_mv(yi, vi; mods = year, random = ["~ 1 | trial"], data = (trial = d.trial,))
i2_b  = i2_mv(mv_m, Diagonal(vi))

# 2. Three-level model: schools nested in districts, I^2 divided over the levels
d2   = Metadat.dat_konstantopoulos2011()
mv3  = rma_mv(Float64.(d2.yi), Float64.(d2.vi); random = ["~ 1 | district/school"], data = d2)
i2_c = i2_mv(mv3, Diagonal(Float64.(d2.vi)))
tot3 = i2_c.tau2 + i2_c.s2
I2_level = 100 .* mv3.sigma2 ./ tot3                    # district level, school level
I2_district, I2_school = I2_level[1], I2_level[2]

# 3. Two outcomes per trial, block-diagonal V (periodontal disease trials), I^2 overall and per outcome
d3 = Metadat.dat_berkey1998()
V  = bldiag([hcat(Float64.(d3.v1i[d3.trial .== t]), Float64.(d3.v2i[d3.trial .== t])) for t in unique(d3.trial)])
mv_u = rma_mv(Float64.(d3.yi), V; mods = "~ outcome - 1", random = "~ outcome | trial", struct_ = "UN", data = d3)
i2_d  = i2_mv(mv_u, V; group = d3.outcome)
i2_d0 = i2_mv(mv_u, Diagonal(diag(V)))                  # same fit, but the covariances inside V are dropped
```

In Julia the structure option is spelled `struct_`, because `struct` is a reserved word of the language. The scripts that produced the saved results (`i2.R`, `i2.py`, `i2.jl`) run these snippets and write the numbers to the results files.

## Results

R 5.3-4 values first, then the three languages side by side.

| Quantity | R metafor 5.3-4 |
|---|---|
| Example 1: I^2 from rma(), from the P formula (percent) | 92.221, 92.221 |
| Example 1 with year: residual I^2 from rma(), from the P formula (percent) | 87.694, 87.694 |
| Example 2: I^2 for districts, schools, total (percent) | 63.32, 31.86, 95.19 |
| Example 3: averaged I^2, first outcome, second outcome (percent) | 90.13, 94.86, 75.19 |

### Example 1: BCG trials, one random effect

| Example 1: BCG trials, one random effect | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2 from rma() (REML) | 0.313243 | 0.313243 | 0.313243 | 1.7e-16 | ok |
| sigma^2 from rma.mv (REML) | 0.313244 | 0.313244 | 0.313244 | 8.8e-11 | ok |
| I^2 (percent) reported by rma() | 92.2214 | 92.2214 | 92.2214 | 2.8e-14 | ok |
| I^2 (percent) from the P formula after rma.mv | 92.2214 | 92.2214 | 92.2214 | 2.0e-09 | ok |
| Typical sampling variance s^2 | 0.0264212 | 0.0264212 | 0.0264212 | 3.1e-17 | ok |
| H^2 from the P formula | 12.8558 | 12.8558 | 12.8558 | 3.3e-09 | ok |

### Example 1 with publication year as a moderator

| Example 1 with publication year as a moderator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2 from rma() (REML) | 0.266556 | 0.266556 | 0.266556 | 7.4e-13 | ok |
| sigma^2 from rma.mv (REML) | 0.266556 | 0.266556 | 0.266556 | 3.8e-07 | ok |
| Residual I^2 (percent) reported by rma() | 87.6936 | 87.6936 | 87.6936 | 1.1e-10 | ok |
| Residual I^2 (percent) from the P formula | 87.6936 | 87.6936 | 87.6936 | 1.5e-05 | DIFFERENCE over 1e-6 |
| Typical sampling variance s^2 | 0.0374069 | 0.0374069 | 0.0374069 | 3.9e-14 | ok |

### Example 2: schools within districts (56 effect sizes)

| Example 2: schools within districts (56 effect sizes) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| sigma^2, districts | 0.0650619 | 0.0650619 | 0.0650619 | 6.2e-11 | ok |
| sigma^2, schools within districts | 0.0327365 | 0.0327365 | 0.0327365 | 1.1e-11 | ok |
| Typical sampling variance s^2 | 0.00494471 | 0.00494471 | 0.00494471 | 4.3e-18 | ok |
| I^2 for districts (percent) | 63.3248 | 63.3248 | 63.3248 | 2.9e-08 | ok |
| I^2 for schools (percent) | 31.8625 | 31.8625 | 31.8625 | 2.6e-08 | ok |
| Total I^2 (percent) | 95.1873 | 95.1873 | 95.1873 | 2.4e-09 | ok |

### Example 3: two outcomes per trial (10 effect sizes, block-diagonal V)

| Example 3: two outcomes per trial (10 effect sizes, block-diagonal V) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Dimension of V (rows) | 10 | 10 | 10 | 0 | ok |
| Sum of all elements of V | 0.1002 | 0.1002 | 0.1002 | 1.4e-17 | ok |
| V[1, 1] | 0.0075 | 0.0075 | 0.0075 | 0 | ok |
| V[1, 2], covariance within trial 1 | 0.003 | 0.003 | 0.003 | 0 | ok |
| tau^2, first outcome | 0.0326513 | 0.0326513 | 0.0326513 | 2.2e-11 | ok |
| tau^2, second outcome | 0.011733 | 0.011733 | 0.011733 | 4.5e-12 | ok |
| Correlation of the random effects | 0.608799 | 0.608799 | 0.608799 | 2.1e-10 | ok |
| Mean, first outcome | -0.339215 | -0.339215 | -0.339215 | 4.2e-12 | ok |
| Mean, second outcome | 0.353428 | 0.353428 | 0.353428 | 1.0e-12 | ok |
| Typical sampling variance s^2 | 0.00242968 | 0.00242968 | 0.00242968 | 3.5e-18 | ok |
| Average random-effects variance | 0.0221922 | 0.0221922 | 0.0221922 | 1.3e-11 | ok |
| I^2 (percent), averaged over the effect sizes | 90.132 | 90.132 | 90.132 | 5.2e-09 | ok |
| Typical sampling variance, first outcome | 0.00177027 | 0.00177027 | 0.00177027 | 8.7e-19 | ok |
| Typical sampling variance, second outcome | 0.00387197 | 0.00387197 | 0.00387197 | 4.3e-19 | ok |
| I^2 (percent), first outcome | 94.8571 | 94.8571 | 94.8571 | 3.2e-09 | ok |
| I^2 (percent), second outcome | 75.1876 | 75.1876 | 75.1876 | 7.2e-09 | ok |
| Typical sampling variance with the covariances of V set to zero | 0.00290846 | 0.00290846 | 0.00290846 | 4.8e-18 | ok |
| I^2 (percent) with the covariances of V set to zero | 88.4128 | 88.4128 | 88.4128 | 6.0e-09 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 35 quantities. The largest absolute difference from R in any of them is 1.5e-05;
1 quantity differs by more than 1e-6. The tolerance used in the check column is 1e-6. All values were produced by the scripts in this folder.
The variance components of the `rma.mv` fits come from a numerical optimiser, so they agree less tightly than the closed-form quantities (V, s^2).
The flagged row is the residual I^2 of the model with year as moderator: the R `rma.mv` estimate of sigma^2 is 0.2665562 against 0.2665558 (Python) and 0.2665558 (Julia), and the `rma()` value of tau^2 is 0.2665558. Python and Julia agree with `rma()` more closely than R `rma.mv` does; the unscaled year (values near 1950) probably makes the optimisation less well conditioned, which we did not test. The I^2 is affected only in the fifth decimal.

## How to read it

- **Agreement with rma().** On the BCG data the I^2 from the helper after `rma.mv` (92.2214 percent) and the I^2 printed by `rma()` (92.2214 percent) differ by 4.7e-06; with year in the model the residual values differ by 1.6e-05. The gap comes from the two functions estimating tau^2 by different optimisation routes, not from the formula.
- **Reading the three-level split.** Sampling error accounts for only 4.8 percent of the variance of an observed effect. The other 95.2 percent is heterogeneity, of which 63.3 percentage points lie between districts and 31.9 between schools of the same district.
- **One number or one per outcome.** In the bivariate model the averaged I^2 is 90.1 percent, but the two outcomes differ: 94.9 percent for the first and 75.2 percent for the second, because both their tau^2 and their typical sampling variance differ. Report the per-outcome values when the outcomes are on different footing; the average hides the contrast.
- **The covariances in V matter.** Setting the within-trial covariances of V to zero in the formula (the fit itself is unchanged) moves s^2 from 0.00243 to 0.00291 and the averaged I^2 from 90.1 to 88.4 percent. A diagonal V is therefore not a harmless shortcut when the effect sizes in a trial are correlated.
- **What I^2 does not tell you.** It is a ratio, so it says nothing about how large the heterogeneity is on the scale of the effect. Give tau^2 (or each sigma^2) as well, and state which definition of the typical sampling variance you used, since several are in use.

## Not yet available

Nothing needed for this page is missing from the Python or Julia copies: `vcov(type = "obs")`, `model_matrix`, `bldiag` and `struct = "UN"` were all run in both for this page. There is no built-in function that returns this I^2 in any of the three languages, so the helper above is
written out in each script.

## Credit

Inspired by the "I2 for Multilevel and Multivariate Models" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:i2_multilevel_multivariate; see the original for the R version. The trace-based definition of the typical sampling variance is the one that page uses, and the choice of datasets is shared with it. The helper function, the extra examples (publication year as moderator, per-outcome values, the effect of dropping covariances), the Python and Julia versions and all text were written for this project.
