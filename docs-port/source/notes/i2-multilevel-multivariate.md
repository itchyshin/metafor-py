# I^2 for multilevel and multivariate models

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / I^2 for multilevel and multivariate models</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:i2_multilevel_multivariate).

Checked against R <code>metafor</code> 5.3-4: 35 values, 1 of them above the tolerance of the check (largest difference 1.5e-05). The recorded reason is on the [details page](../r-check/notes/i2-multilevel-multivariate.md).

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

## Code

1. Write one function that takes a fitted `rma.mv` model and its sampling covariance matrix V and returns s^2, tau^2, I^2 and H^2, overall and optionally per group. It needs the design matrix (`model.matrix`) and the marginal covariance matrix of the observed effects (`vcov(res, type = "obs")`).
2. Check it on the BCG data, where `rma()` reports I^2 itself, with and without a moderator (publication year).
3. Apply it to a three-level model and divide I^2 into a district part and a school part.
4. Build a block-diagonal V with `bldiag` for a multivariate model (structure `UN`), compute I^2 overall and for each outcome, and see what dropping the covariances from V does.

```python
# I^2 for multilevel and multivariate models, from the sampling covariance matrix V
import numpy as np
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
d = mf.load_dataset("dat.bcg")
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
d2 = mf.load_dataset("dat.konstantopoulos2011")
mv3  = mf.rma_mv(d2["yi"], d2["vi"], random=["~ 1 | district/school"], data=d2)
i2_c = i2_mv(mv3, np.diag(d2["vi"].to_numpy(float)))
tot3 = i2_c["tau2"] + i2_c["s2"]
I2_level = 100 * np.asarray(mv3.sigma2) / tot3          # district level, school level
I2_district, I2_school = I2_level[0], I2_level[1]

# 3. Two outcomes per trial, block-diagonal V (periodontal disease trials), I^2 overall and per outcome
d3 = mf.load_dataset("dat.berkey1998")
tr = d3["trial"].to_numpy()
V = mf.bldiag([np.column_stack([d3["v1i"].to_numpy(float)[tr == t], d3["v2i"].to_numpy(float)[tr == t]]) for t in np.unique(tr)])
mv_u = mf.rma_mv(d3["yi"], V, mods="~ outcome - 1", random="~ outcome | trial", struct="UN", data=d3)
i2_d  = i2_mv(mv_u, V, group=d3["outcome"].to_numpy())
i2_d0 = i2_mv(mv_u, np.diag(np.diag(V)))                # same fit, but the covariances inside V are dropped
```

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print("rma():", uni.I2, " rma_mv + i2_mv:", i2_a["I2"], i2_a["H2"])
print("with year: rma():", uni_m.I2, " rma_mv + i2_mv:", i2_b["I2"])
print("three levels: total I2 =", i2_c["I2"], " district =", I2_district, " school =", I2_school)
print("two outcomes: overall", i2_d["I2"], " by outcome:", {k: v["I2"] for k, v in i2_d["by"].items()}, " covariances dropped:", i2_d0["I2"])
```

What the code prints with those lines added:

```text
rma(): 92.22138607496557  rma_mv + i2_mv: 92.22139082215564 12.855768648825775
with year: rma(): 87.69359802575792  rma_mv + i2_mv: 87.6935987681902
three levels: total I2 = 95.18731372368276  district = 63.324837835877574  school = 31.862475887805196
two outcomes: overall 90.13200082123868  by outcome: {'AL': np.float64(94.85709747147854), 'PD': np.float64(75.18759799063726)}  covariances dropped: 88.41278651616253
```

## Results

### Example 1: BCG trials, one random effect

| Example 1: BCG trials, one random effect | Python |
|---|---|
| tau^2 from rma() (REML) | 0.313243 |
| sigma^2 from rma.mv (REML) | 0.313244 |
| I^2 (percent) reported by rma() | 92.2214 |
| I^2 (percent) from the P formula after rma.mv | 92.2214 |
| Typical sampling variance s^2 | 0.0264212 |
| H^2 from the P formula | 12.8558 |

### Example 1 with publication year as a moderator

| Example 1 with publication year as a moderator | Python |
|---|---|
| tau^2 from rma() (REML) | 0.266556 |
| sigma^2 from rma.mv (REML) | 0.266556 |
| Residual I^2 (percent) reported by rma() | 87.6936 |
| Residual I^2 (percent) from the P formula | 87.6936 |
| Typical sampling variance s^2 | 0.0374069 |

### Example 2: schools within districts (56 effect sizes)

| Example 2: schools within districts (56 effect sizes) | Python |
|---|---|
| sigma^2, districts | 0.0650619 |
| sigma^2, schools within districts | 0.0327365 |
| Typical sampling variance s^2 | 0.00494471 |
| I^2 for districts (percent) | 63.3248 |
| I^2 for schools (percent) | 31.8625 |
| Total I^2 (percent) | 95.1873 |

### Example 3: two outcomes per trial (10 effect sizes, block-diagonal V)

| Example 3: two outcomes per trial (10 effect sizes, block-diagonal V) | Python |
|---|---|
| Dimension of V (rows) | 10 |
| Sum of all elements of V | 0.1002 |
| V[1, 1] | 0.0075 |
| V[1, 2], covariance within trial 1 | 0.003 |
| tau^2, first outcome | 0.0326513 |
| tau^2, second outcome | 0.011733 |
| Correlation of the random effects | 0.608799 |
| Mean, first outcome | -0.339215 |
| Mean, second outcome | 0.353428 |
| Typical sampling variance s^2 | 0.00242968 |
| Average random-effects variance | 0.0221922 |
| I^2 (percent), averaged over the effect sizes | 90.132 |
| Typical sampling variance, first outcome | 0.00177027 |
| Typical sampling variance, second outcome | 0.00387197 |
| I^2 (percent), first outcome | 94.8571 |
| I^2 (percent), second outcome | 75.1876 |
| Typical sampling variance with the covariances of V set to zero | 0.00290846 |
| I^2 (percent) with the covariances of V set to zero | 88.4128 |

## How to read this

On the BCG data the I^2 from the helper after `rma.mv` (92.2214 percent) and the I^2 printed by `rma()` (92.2214 percent) differ by 4.7e-06; with year in the model the residual values differ by 1.6e-05. The gap comes from the two functions estimating tau^2 by different optimisation routes, not from the formula. Sampling error accounts for only 4.8 percent of the variance of an observed effect. The other 95.2 percent is heterogeneity, of which 63.3 percentage points lie between districts and 31.9 between schools of the same district. In the bivariate model the averaged I^2 is 90.1 percent, but the two outcomes differ: 94.9 percent for the first and 75.2 percent for the second, because both their tau^2 and their typical sampling variance differ. Report the per-outcome values when the outcomes are on different footing; the average hides the contrast.


## Not yet available

Nothing needed for this page is missing from the Python copy: `vcov(type = "obs")`, `model_matrix`, `bldiag` and `struct = "UN"` were all run in Python for this page. There is no built-in function that returns this I^2 in R or Python, so the helper above is written out in each script.

## Credit

Inspired by the "I2 for Multilevel and Multivariate Models" page of the <code>metafor</code> project documentation, [https://www.metafor-project.org/doku.php/tips:i2_multilevel_multivariate](https://www.metafor-project.org/doku.php/tips:i2_multilevel_multivariate); see the original for the R version. The trace-based definition of the typical sampling variance is the one that page uses, and the choice of datasets is shared with it. The helper function, the extra examples (publication year as moderator, per-outcome values, the effect of dropping covariances), the Python version and all text were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
