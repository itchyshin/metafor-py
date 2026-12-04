# Network meta-analysis from contrasts: glucose-lowering drugs

## Description

A network meta-analysis compares more than two treatments at once. Trials that compare A with B and trials that compare B with C together say something about A against C, even if no trial
compared them directly. The contrast-based form of the model needs three things: one row per comparison within a trial, a sampling covariance matrix that knows which rows share a trial arm,
and a design matrix with +1 and -1 marking the two treatments of each row (`contrmat`). The model is then an ordinary `rma.mv` meta-regression without an intercept, with one coefficient
per treatment against a common reference.

This page uses `dat.senn2013` from the metadat companion packages: 26 trials of 10 treatments (9 drugs and placebo) in people with type 2 diabetes, with the change in HbA1c
(in percentage points; lower is better) as the outcome. One trial has three arms, so there are 27 contrasts and 15 different designs (sets of treatments compared within a trial).
The page builds the contrasts from the arm-level means, fits the consistency model, derives all pairwise comparisons from it, and asks in two ways whether direct and indirect evidence agree.
Everything is run in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the arm-level data (columns `study`, `treatment`, `mi`, `sdi`, `ni`).
2. Reshape to one row per contrast with `to.wide` (placebo as the reference arm where a trial has one) and compute mean differences with `escalc`.
3. Build the sampling covariance matrix `V` block by block with `bldiag`: within the three-arm trial the two contrasts share the reference arm, and their covariance is the squared SD of that arm divided by its sample size.
4. Add the contrast columns with `contrmat`, placebo last.
5. Fit the consistency model with `rma.mv`: no intercept, one coefficient per drug, a random effect for each contrast within a trial with correlation 1/2.
6. Get every pairwise comparison with `predict` and a matrix of differences between coefficients.
7. Check consistency: compare the consistency model with a design model that gives each design its own parameters, first without and then with heterogeneity (`anova`).
8. Draw the estimates against placebo with `forest`.

### R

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

### Python

```python
# Network meta-analysis from contrasts: 10 glucose-lowering treatments, 26 trials, outcome HbA1c (percentage points)
from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

arms = mf.load_dataset("dat.senn2013")[["study", "treatment", "mi", "sdi", "ni"]]   # one row per trial arm: mean, SD, sample size

# One row per contrast: every arm of a trial against its reference arm (placebo when the trial has one)
wide = mf.to_wide(arms, study="study", grp="treatment", ref="placebo", grpvars=["mi", "sdi", "ni"])
dat = pd.DataFrame(wide.to_dict())
es = mf.escalc(measure="MD", m1i=dat["mi.1"], sd1i=dat["sdi.1"], n1i=dat["ni.1"], m2i=dat["mi.2"], sd2i=dat["sdi.2"], n2i=dat["ni.2"])
dat = dat.assign(yi=np.asarray(es["yi"]), vi=np.asarray(es["vi"]))

# Sampling covariance matrix: two contrasts of a multi-arm trial share the reference arm, so they covary by sd^2 / n of that arm
def block(s):
    b = np.full((len(s), len(s)), s["sdi.2"].iloc[0] ** 2 / s["ni.2"].iloc[0])
    np.fill_diagonal(b, s["vi"])
    return b

V = mf.bldiag(*[block(s) for _, s in dat.groupby("study", sort=False)])   # one block per trial, in row order
V_approx = mf.vcalc(dat["vi"], dat["study"], grp1=dat["treatment.1"], grp2=dat["treatment.2"],
                    w1=dat["ni.1"], w2=dat["ni.2"])                        # the shortcut, for comparison

# Contrast columns: +1 for the first treatment of a row, -1 for the second, placebo last (the reference of the network)
X = mf.contrmat(dat, grp1="treatment.1", grp2="treatment.2", last="placebo", append=False)
X = pd.DataFrame(np.asarray(X), columns=X.dimnames[1], index=dat.index)
dat = dat.join(X)
trts = [t for t in X.columns if t != "placebo"]
cons = "~ 0 + " + " + ".join(trts)                   # ~ 0 + acarbose + benfluorex + ...

# Consistency model with one heterogeneity variance (correlation 1/2 between contrasts of the same trial)
res = mf.rma_mv(dat["yi"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat)
print(res)

# League table: all 45 pairwise differences from the 9 basic parameters
pairs = list(combinations(trts + ["placebo"], 2))
L = np.array([[(t == a) - (t == b) for t in trts] for a, b in pairs], dtype=float)
league = mf.predict(res, newmods=L)
league_tab = pd.DataFrame(pairs, columns=["first", "second"]).assign(
    diff=np.ravel(league.pred), ci_lb=np.ravel(league.ci_lb), ci_ub=np.ravel(league.ci_ub))
print(league_tab.round(3).to_string())

# Inconsistency, common-effect version: split the total Q into heterogeneity within designs and inconsistency between designs
dat["dpar"] = dat["design"] + ":" + dat["comp"]      # one parameter per design and contrast
fe_cons = mf.rma_mv(dat["yi"], V, mods=cons, data=dat, method="ML")
fe_des = mf.rma_mv(dat["yi"], V, mods="~ 0 + dpar", data=dat, method="ML")
q_split = mf.anova(fe_des, fe_cons)                  # LRT equals Q(total) - Q(within designs)
print(q_split)

# Inconsistency, random-effects version: likelihood-ratio test of the design model against the consistency model
re_cons = mf.rma_mv(dat["yi"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat, method="ML")
re_des = mf.rma_mv(dat["yi"], V, mods="~ 0 + dpar", random="~ comp | study", rho=0.5, data=dat, method="ML")
lrt_inc = mf.anova(re_des, re_cons)
print(lrt_inc)

# Forest plot of every treatment against placebo, best (most negative) first
est = pd.DataFrame({"beta": np.ravel(res.beta), "se": np.ravel(res.se)}, index=trts).sort_values("beta")
fig = plt.figure(figsize=(8.5, 5.5))
mf.forest(est["beta"].to_numpy(), sei=est["se"].to_numpy(), slab=list(est.index),
          header=["Treatment", "Difference from placebo [95% CI]"], xlab="Mean difference in HbA1c (percentage points)")
plt.savefig("forest_Python.png", dpi=200, bbox_inches="tight")
plt.close("all")
```

### Julia

```julia
# Network meta-analysis from contrasts: 10 glucose-lowering treatments, 26 trials, outcome HbA1c (percentage points)
using Metafor, DataFrames, LinearAlgebra, CairoMakie

arms = load_dataset("dat.senn2013")[:, [:study, :treatment, :mi, :sdi, :ni]]   # one row per trial arm: mean, SD, sample size

# One row per contrast: every arm of a trial against its reference arm (placebo when the trial has one)
wide = to_wide(arms; study = "study", grp = "treatment", ref = "placebo", grpvars = ["mi", "sdi", "ni"])
dat = DataFrame(wide.columns, wide.names)
es = escalc("MD"; m1i = dat[!, "mi.1"], sd1i = dat[!, "sdi.1"], n1i = dat[!, "ni.1"],
                  m2i = dat[!, "mi.2"], sd2i = dat[!, "sdi.2"], n2i = dat[!, "ni.2"])
dat.yi = es.yi
dat.vi = es.vi

# Sampling covariance matrix: two contrasts of a multi-arm trial share the reference arm, so they covary by sd^2 / n of that arm
function block(s)
    b = fill(s[1, "sdi.2"]^2 / s[1, "ni.2"], size(s, 1), size(s, 1))
    b[diagind(b)] .= s.vi
    return b
end
V = bldiag([block(s) for s in groupby(dat, :study; sort = false)]...)   # one block per trial, in row order
V_approx = vcalc(dat.vi; cluster = dat.study, grp1 = dat[!, "treatment.1"], grp2 = dat[!, "treatment.2"],
                 w1 = dat[!, "ni.1"], w2 = dat[!, "ni.2"])              # the shortcut, for comparison

# Contrast columns: +1 for the first treatment of a row, -1 for the second, placebo last (the reference of the network)
X = contrmat(dat; grp1 = "treatment.1", grp2 = "treatment.2", last = "placebo", append = false)
dat = hcat(dat, DataFrame(Matrix(X), X.dimnames[2]))
trts = filter(!=("placebo"), String.(X.dimnames[2]))
cons = "~ 0 + " * join(trts, " + ")                  # ~ 0 + acarbose + benfluorex + ...

# Consistency model with one heterogeneity variance (correlation 1/2 between contrasts of the same trial)
res = rma_mv(dat.yi, V; mods = cons, random = "~ comp | study", rho = 0.5, data = dat)
res

# League table: all 45 pairwise differences from the 9 basic parameters
all_trts = [trts; "placebo"]
pairs = [(a, b) for (i, a) in enumerate(all_trts) for b in all_trts[i+1:end]]
L = [Float64((t == a) - (t == b)) for (a, b) in pairs, t in trts]
league = predict(res; newmods = L)
league_tab = DataFrame(first = first.(pairs), second = last.(pairs), diff = vec(league.pred),
                       ci_lb = vec(league.ci_lb), ci_ub = vec(league.ci_ub))

# Inconsistency, common-effect version: split the total Q into heterogeneity within designs and inconsistency between designs
dat.dpar = dat.design .* ":" .* dat.comp             # one parameter per design and contrast
fe_cons = rma_mv(dat.yi, V; mods = cons, data = dat, method = "ML")
fe_des = rma_mv(dat.yi, V; mods = "~ 0 + dpar", data = dat, method = "ML")
q_split = anova(fe_des, fe_cons)                     # LRT equals Q(total) - Q(within designs)
q_split

# Inconsistency, random-effects version: likelihood-ratio test of the design model against the consistency model
re_cons = rma_mv(dat.yi, V; mods = cons, random = "~ comp | study", rho = 0.5, data = dat, method = "ML")
re_des = rma_mv(dat.yi, V; mods = "~ 0 + dpar", random = "~ comp | study", rho = 0.5, data = dat, method = "ML")
lrt_inc = anova(re_des, re_cons)
lrt_inc

# Forest plot of every treatment against placebo, best (most negative) first
o = sortperm(vec(res.beta))
forest(vec(res.beta)[o]; sei = vec(res.se)[o], slab = trts[o], header = ["Treatment", "Difference from placebo [95% CI]"],
       xlab = "Mean difference in HbA1c (percentage points)", file = "forest_Julia.png")
```

The scripts that produced the saved results (`network-senn2013.R`, `network-senn2013.py`, `network-senn2013.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.
In Python and Julia `to_wide` and `contrmat` return the package's own small table and matrix types; the snippets turn them into a pandas DataFrame or a DataFrames.jl DataFrame straight away and carry on with the usual idioms of each language.

## Results

Every drug lowers HbA1c compared with placebo. The largest average reduction is for rosiglitazone (-1.23 percentage points, 95% interval -1.48 to -0.99),
followed closely by pioglitazone (-1.13). The heterogeneity variance is 0.0999 (a standard deviation of 0.32 percentage points between trials of the same comparison).

### Data preparation

| Data preparation | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of contrasts | 27 | 27 | 27 | 0 | ok |
| Number of trials | 26 | 26 | 26 | 0 | ok |
| Mean differences and sampling variances, all rows | 54 values | 54 values | 54 values | 4.2e-16 | ok |
| Sum of the mean differences | -21.75 | -21.75 | -21.75 | 0 | ok |
| Sum of the sampling variances | 1.28816 | 1.28816 | 1.28816 | 3.6e-15 | ok |
| Covariance of the two contrasts of the three-arm trial, exact | 0.115606 | 0.115606 | 0.115606 | 8.3e-17 | ok |
| Same covariance from the vcalc shortcut | 0.0891908 | 0.0891908 | 0.0891908 | 4.2e-17 | ok |
| Sum of all elements of V | 1.51937 | 1.51937 | 1.51937 | 6.7e-16 | ok |
| Column sums of the contrast matrix (10 treatments) | 10 values | 10 values | 10 values | 0 | ok |

### Consistency model (REML): each treatment against placebo

| Consistency model (REML): each treatment against placebo | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| acarbose: estimate | -0.841364 | -0.841364 | -0.841364 | 1.7e-12 | ok |
| acarbose: standard error | 0.238426 | 0.238426 | 0.238426 | 3.0e-11 | ok |
| acarbose: CI lower | -1.30867 | -1.30867 | -1.30867 | 6.0e-11 | ok |
| acarbose: CI upper | -0.374057 | -0.374057 | -0.374057 | 5.6e-11 | ok |
| benfluorex: estimate | -0.7369 | -0.7369 | -0.7369 | 2.4e-11 | ok |
| benfluorex: standard error | 0.2776 | 0.2776 | 0.2776 | 3.4e-11 | ok |
| benfluorex: CI lower | -1.28099 | -1.28099 | -1.28099 | 4.3e-11 | ok |
| benfluorex: CI upper | -0.192814 | -0.192814 | -0.192814 | 9.1e-11 | ok |
| metformin: estimate | -1.1284 | -1.1284 | -1.1284 | 6.6e-12 | ok |
| metformin: standard error | 0.149402 | 0.149402 | 0.149402 | 2.0e-11 | ok |
| metformin: CI lower | -1.42123 | -1.42123 | -1.42123 | 3.2e-11 | ok |
| metformin: CI upper | -0.835582 | -0.835582 | -0.835582 | 4.5e-11 | ok |
| miglitol: estimate | -0.949885 | -0.949885 | -0.949885 | 7.1e-13 | ok |
| miglitol: standard error | 0.225253 | 0.225253 | 0.225253 | 2.6e-11 | ok |
| miglitol: CI lower | -1.39137 | -1.39137 | -1.39137 | 5.0e-11 | ok |
| miglitol: CI upper | -0.508396 | -0.508396 | -0.508396 | 5.2e-11 | ok |
| pioglitazone: estimate | -1.1294 | -1.1294 | -1.1294 | 1.2e-12 | ok |
| pioglitazone: standard error | 0.211917 | 0.211917 | 0.211917 | 3.1e-11 | ok |
| pioglitazone: CI lower | -1.54476 | -1.54476 | -1.54476 | 5.9e-11 | ok |
| pioglitazone: CI upper | -0.714054 | -0.714054 | -0.714054 | 6.2e-11 | ok |
| rosiglitazone: estimate | -1.23374 | -1.23374 | -1.23374 | 1.1e-12 | ok |
| rosiglitazone: standard error | 0.123457 | 0.123457 | 0.123457 | 1.7e-11 | ok |
| rosiglitazone: CI lower | -1.47571 | -1.47571 | -1.47571 | 3.3e-11 | ok |
| rosiglitazone: CI upper | -0.991768 | -0.991768 | -0.991768 | 3.5e-11 | ok |
| sitagliptin: estimate | -0.57 | -0.57 | -0.57 | 2.2e-16 | ok |
| sitagliptin: standard error | 0.341447 | 0.341447 | 0.341447 | 5.1e-11 | ok |
| sitagliptin: CI lower | -1.23922 | -1.23922 | -1.23922 | 9.9e-11 | ok |
| sitagliptin: CI upper | 0.0992244 | 0.0992244 | 0.0992244 | 9.9e-11 | ok |
| sulfonylurea: estimate | -0.417528 | -0.417528 | -0.417528 | 4.1e-12 | ok |
| sulfonylurea: standard error | 0.23261 | 0.23261 | 0.23261 | 3.3e-11 | ok |
| sulfonylurea: CI lower | -0.873435 | -0.873435 | -0.873435 | 6.1e-11 | ok |
| sulfonylurea: CI upper | 0.0383792 | 0.0383792 | 0.0383792 | 6.9e-11 | ok |
| vildagliptin: estimate | -0.7 | -0.7 | -0.7 | 0 | ok |
| vildagliptin: standard error | 0.340755 | 0.340755 | 0.340755 | 5.1e-11 | ok |
| vildagliptin: CI lower | -1.36787 | -1.36787 | -1.36787 | 1.0e-10 | ok |
| vildagliptin: CI upper | -0.0321318 | -0.0321318 | -0.0321318 | 1.0e-10 | ok |
| z values and p values of the 9 coefficients | 18 values | 18 values | 18 values | 1.4e-09 | ok |
| Heterogeneity variance tau^2 | 0.0999145 | 0.0999145 | 0.0999145 | 3.5e-11 | ok |
| Residual heterogeneity QE (18 df) | 96.9841 | 96.9841 | 96.9841 | 1.4e-14 | ok |
| Omnibus test QM (9 df) | 167.962 | 167.962 | 167.962 | 4.7e-08 | ok |
| REML log-likelihood | -7.65706 | -7.65706 | -7.65706 | 7.1e-15 | ok |

![Each treatment against placebo, R](forest_R.png)

![Each treatment against placebo, Python](forest_Python.png)

![Each treatment against placebo, Julia](forest_Julia.png)

Each figure is drawn by the `forest` function of that package from the nine coefficients and their standard errors, sorted from the largest to the smallest reduction.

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

### League table: pairwise differences from the consistency model

| League table: pairwise differences from the consistency model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| metformin vs rosiglitazone: difference | 0.105335 | 0.105335 | 0.105335 | 5.5e-12 | ok |
| metformin vs rosiglitazone: standard error | 0.159983 | 0.159983 | 0.159983 | 2.1e-11 | ok |
| metformin vs rosiglitazone: CI lower | -0.208227 | -0.208227 | -0.208227 | 3.5e-11 | ok |
| metformin vs rosiglitazone: CI upper | 0.418897 | 0.418897 | 0.418897 | 4.6e-11 | ok |
| metformin vs sulfonylurea: difference | -0.710876 | -0.710876 | -0.710876 | 2.6e-12 | ok |
| metformin vs sulfonylurea: standard error | 0.227178 | 0.227178 | 0.227178 | 3.2e-11 | ok |
| metformin vs sulfonylurea: CI lower | -1.15614 | -1.15614 | -1.15614 | 6.1e-11 | ok |
| metformin vs sulfonylurea: CI upper | -0.265614 | -0.265614 | -0.265614 | 6.6e-11 | ok |
| rosiglitazone vs sulfonylurea: difference | -0.816211 | -0.816211 | -0.816211 | 3.0e-12 | ok |
| rosiglitazone vs sulfonylurea: standard error | 0.229015 | 0.229015 | 0.229015 | 3.3e-11 | ok |
| rosiglitazone vs sulfonylurea: CI lower | -1.26507 | -1.26507 | -1.26507 | 6.7e-11 | ok |
| rosiglitazone vs sulfonylurea: CI upper | -0.36735 | -0.36735 | -0.36735 | 6.1e-11 | ok |
| pioglitazone vs rosiglitazone: difference | 0.104334 | 0.104334 | 0.104334 | 1.5e-13 | ok |
| pioglitazone vs rosiglitazone: standard error | 0.216296 | 0.216296 | 0.216296 | 3.1e-11 | ok |
| pioglitazone vs rosiglitazone: CI lower | -0.319597 | -0.319597 | -0.319597 | 6.1e-11 | ok |
| pioglitazone vs rosiglitazone: CI upper | 0.528266 | 0.528266 | 0.528266 | 6.1e-11 | ok |
| acarbose vs metformin: difference | 0.28704 | 0.28704 | 0.28704 | 8.3e-12 | ok |
| acarbose vs metformin: standard error | 0.250395 | 0.250395 | 0.250395 | 3.1e-11 | ok |
| acarbose vs metformin: CI lower | -0.203725 | -0.203725 | -0.203725 | 6.9e-11 | ok |
| acarbose vs metformin: CI upper | 0.777804 | 0.777804 | 0.777804 | 5.2e-11 | ok |
| sitagliptin vs vildagliptin: difference | 0.13 | 0.13 | 0.13 | 2.2e-16 | ok |
| sitagliptin vs vildagliptin: standard error | 0.48239 | 0.48239 | 0.48239 | 7.2e-11 | ok |
| sitagliptin vs vildagliptin: CI lower | -0.815468 | -0.815468 | -0.815468 | 1.4e-10 | ok |
| sitagliptin vs vildagliptin: CI upper | 1.07547 | 1.07547 | 1.07547 | 1.4e-10 | ok |
| All 45 comparisons: difference, standard error, confidence and prediction limits | 270 values | 270 values | 270 values | 1.8e-10 | ok |

### Inconsistency: common-effect split of Q

| Inconsistency: common-effect split of Q | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Q total (consistency model, 18 df) | 96.9841 | 96.9841 | 96.9841 | 1.4e-14 | ok |
| Q total: p value | 7.87628e-13 | 7.87628e-13 | 7.87628e-13 | 2.8e-27 | ok |
| Q within designs (design model, 11 df) | 74.4498 | 74.4498 | 74.4498 | 2.8e-14 | ok |
| Q within designs: p value | 1.72809e-11 | 1.72809e-11 | 1.72809e-11 | 6.1e-26 | ok |
| Q between designs = inconsistency (7 df) | 22.5342 | 22.5342 | 22.5342 | 3.9e-14 | ok |
| Q between designs: p value | 0.00205377 | 0.00205377 | 0.00205377 | 2.8e-17 | ok |
| Degrees of freedom of the inconsistency test | 7 | 7 | 7 | 0 | ok |
| Log-likelihood, consistency model | -25.5733 | -25.5733 | -25.5733 | 4.6e-14 | ok |
| Log-likelihood, design model | -14.3062 | -14.3062 | -14.3062 | 1.1e-14 | ok |

The design model has 16 parameters: one for each of the 14 two-arm designs and two for the three-arm design. The consistency model explains the same 27 contrasts with 9, so the comparison has 7 degrees of freedom.
With known sampling variances and no heterogeneity, the likelihood-ratio statistic that `anova` reports equals the difference between the two Q statistics (96.98 - 74.45 = 22.53).

### Inconsistency: random-effects likelihood-ratio test (ML)

| Inconsistency: random-effects likelihood-ratio test (ML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| tau^2, consistency model | 0.056383 | 0.056383 | 0.056383 | 1.3e-11 | ok |
| tau^2, design model | 0.0380847 | 0.0380847 | 0.0380847 | 1.7e-10 | ok |
| Log-likelihood, consistency model | -5.7773 | -5.7773 | -5.7773 | 6.2e-15 | ok |
| Log-likelihood, design model | -2.91384 | -2.91384 | -2.91384 | 1.2e-14 | ok |
| Likelihood-ratio statistic (7 df) | 5.72693 | 5.72693 | 5.72693 | 3.6e-14 | ok |
| p value | 0.571972 | 0.571972 | 0.571972 | 4.3e-15 | ok |
| Consistency model (ML): its 9 coefficients and standard errors | 18 values | 18 values | 18 values | 2.4e-11 | ok |
| Design model: its 16 coefficients and standard errors | 32 values | 32 values | 32 values | 3.9e-10 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 488 quantities (rows marked "values" stand for many numbers at once). The largest absolute difference from R in any of them is 4.7e-08;
no quantity differs by more than 1e-6, the tolerance of the check column. The variance components come from a numerical optimiser, so quantities that depend on tau^2 agree to about eight digits and closed-form ones to machine precision.

## How to read it

- **Coefficients are differences from placebo; everything else follows.** With placebo as the reference, the difference between two drugs is the difference of their coefficients, and `predict` with a row of +1 and -1 gives its standard error from the full covariance matrix. Among the 45 comparisons, 10 have an interval that excludes zero, of which only 3 compare two active drugs.
- **Do not read the order as a ranking with certainty.** The intervals of the first few drugs overlap almost completely (rosiglitazone against pioglitazone: -0.10 (-0.53, 0.32)). Sitagliptin and vildagliptin each rest on one trial.
- **The multi-arm trial needs the covariance.** Its two contrasts share the placebo arm, with covariance 0.1156. The `vcalc` shortcut with `grp1`, `grp2`, `w1` and `w2` gives 0.0892, because it works out the correlation of the two contrasts from the sample sizes alone; for mean differences with unequal SDs the exact value is easy to compute and is used here.
- **Why the correlation is fixed at 1/2.** If every comparison has the same heterogeneity variance tau^2, two contrasts of one trial that share an arm have random effects with correlation 1/2. `random = ~ comp | study` with `rho = 1/2` states exactly that; it only matters for the three-arm trial.
- **Inconsistency depends on how heterogeneity is treated.** Without heterogeneity, the designs disagree more than chance allows (Q between designs 22.53 on 7 df, p = 0.0021), but the trials within designs disagree too (Q within designs 74.45 on 11 df). Once a heterogeneity variance is in the model, the design model fits no better than the consistency model (likelihood-ratio statistic 5.73, p = 0.57). The data show unexplained variation between trials, not a clear conflict between direct and indirect evidence.
- **Both tests have little power here.** Most designs contain one or two trials, so a non-significant test is not proof of consistency.

## Not yet available

Nothing needed for this page is missing in either package: `to_wide`, `escalc`, `bldiag`, `vcalc`, `contrmat` (including `last` and `append`), `rma_mv` with `rho` fixed, `predict` with `newmods`, `anova` for two models and `forest` for a vector of estimates were all tested in R, Python and Julia.
Two things to know: in Julia the name `nrow` is exported by both Metafor and DataFrames, so write `size(dat, 1)` or `DataFrames.nrow(dat)`; and treatment rankings such as P-scores or SUCRA are not part of metafor in any of the three languages.

## Credit

Inspired by the worked analyses of the metafor project (https://www.metafor-project.org/doku.php/analyses) and the documentation of this data set (https://wviechtb.github.io/metadat/reference/dat.senn2013.html); see the original for the R version.
References: Senn, S., Gavini, F., Magrez, D., and Scheen, A. (2013). Issues in performing a network meta-analysis. Statistical Methods in Medical Research, 22, 169-189.
Higgins, J. P. T., Jackson, D., Barrett, J. K., Lu, G., Ades, A. E., and White, I. R. (2012). Consistency and inconsistency in network meta-analysis: Concepts and models for multi-arm studies. Research Synthesis Methods, 3, 98-110.
