# Funnel asymmetry tests and their options: the magnesium trials

## Description

A funnel plot sets each trial's effect against its precision. When small trials report larger benefits than large ones, the
plot is lopsided, and a family of methods tries to put a number on that: regression tests, a rank correlation test, trim and
fill, and fail-safe N. Each of them has options, and the options are not cosmetic. This page runs them side by side on one
data set, so that the spread of the answers can be seen.

The data are the 16 trials of intravenous magnesium after an acute myocardial infarction, `dat.egger2001` in the metadat
packages (the R package, `metadat` for Python and `Metadat.jl` for Julia). The outcome is death. Fifteen of the trials are
small or of moderate size and most of them favour magnesium. The sixteenth, ISIS-4, randomised about 58000 patients and
found no benefit. The set is a standard teaching example for small-study effects, because here the answer is known: the
largest trial disagrees with the pooled small ones.

The publication bias page among the analysis examples (analyses/pubbias) runs each of these tools once with its defaults on another
data set. This page asks a different question: how far do the results move when the model, the predictor, the estimator
or the side is changed?

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia.

## Steps

1. Load the data and pool the log odds ratios with an equal-effects and a random-effects (REML) model.
2. Run the regression test with both models (`"rma"`: a meta-regression with the same heterogeneity model as the fit; `"lm"`: the classical weighted regression) and all six predictors.
3. Run the rank correlation test.
4. Run trim and fill with two estimators of the number of missing trials (`"L0"`, `"R0"`), on both sides, for both models. Try the third estimator (`"Q0"`) as well.
5. Compute the fail-safe N in its four definitions.
6. Run a cumulative meta-analysis, adding the trials from the most precise to the least precise, and in order of publication.
7. Compare the numbers across the three languages.

### R

```r
# Funnel plot asymmetry in the magnesium trials: how much the answer depends on the options
library(metafor)

dat <- dat.egger2001   # 16 trials of intravenous magnesium after a heart attack: deaths and patients per arm
dat$label <- paste(dat$study, dat$year)

# Log odds ratios pooled with an equal-effects and a random-effects model
ee <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = label, method = "EE")
re <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, slab = label, method = "REML")

# 1. Regression tests: two models times six predictors
grid <- expand.grid(predictor = c("sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"), model = c("rma", "lm"),
                    stringsAsFactors = FALSE)
reg <- lapply(seq_len(nrow(grid)), function(i) regtest(re, model = grid$model[i], predictor = grid$predictor[i]))
grid$statistic <- sapply(reg, function(r) r$zval)
grid$pval      <- sapply(reg, function(r) r$pval)
grid$limit     <- sapply(reg, function(r) if (is.null(r$est)) NA else r$est)   # estimate for an infinitely large trial
print(grid, digits = 4)

# 2. Rank correlation test
rank <- ranktest(re)
print(rank)

# 3. Trim and fill: two estimators, both sides, both models
tf <- expand.grid(side = c("left", "right"), estimator = c("L0", "R0"), model = c("EE", "RE"), stringsAsFactors = FALSE)
fills <- lapply(seq_len(nrow(tf)), function(i)
   trimfill(if (tf$model[i] == "EE") ee else re, estimator = tf$estimator[i], side = tf$side[i]))
tf$k0  <- sapply(fills, function(f) f$k0)
tf$or  <- sapply(fills, function(f) exp(coef(f)))
tf$lb  <- sapply(fills, function(f) exp(f$ci.lb))
tf$ub  <- sapply(fills, function(f) exp(f$ci.ub))
print(tf, digits = 3)
tf_default <- trimfill(re)   # side chosen by the function, estimator L0

# 4. Fail-safe N: four definitions
fs_rosenthal <- fsn(re$yi, re$vi)                                        # Rosenthal: how many null trials until p > 0.05
fs_orwin     <- fsn(re$yi, type = "Orwin", target = log(0.9))            # Orwin: until the plain mean reaches OR = 0.9
fs_rosenberg <- fsn(re$yi, re$vi, type = "Rosenberg")                    # Rosenberg: weighted, equal-effects version
fs_general   <- fsn(re$yi, re$vi, type = "General")                      # General: random-effects version
fs_general_t <- fsn(re$yi, re$vi, type = "General", target = log(0.9))   # General with an effect size target
print(c(fs_rosenthal$fsnum, fs_orwin$fsnum, fs_rosenberg$fsnum, fs_general$fsnum, fs_general_t$fsnum))

# 5. Cumulative meta-analysis, adding trials from the most to the least precise, and in order of publication
cum_precision <- cumul(re, order = re$vi)
cum_year      <- cumul(re, order = dat$year)
print(cum_precision)
```

### Python

```python
# Funnel plot asymmetry in the magnesium trials: how much the answer depends on the options
from itertools import product
import numpy as np
import pandas as pd
import metadat
import metafor as mf

dat = pd.DataFrame(metadat.load("dat.egger2001"))   # 16 trials of intravenous magnesium after a heart attack
dat["label"] = dat["study"] + " " + dat["year"].astype(int).astype(str)

# Log odds ratios pooled with an equal-effects and a random-effects model
tabs = dict(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], slab=list(dat["label"]))
ee = mf.rma(method="EE", **tabs)
re = mf.rma(method="REML", **tabs)

# 1. Regression tests: two models times six predictors
rows = []
for model, predictor in product(["rma", "lm"], ["sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"]):
    r = mf.regtest(re, model=model, predictor=predictor)
    rows.append(dict(model=model, predictor=predictor, statistic=r.zval, pval=r.pval,
                     limit=np.nan if r.est is None else r.est))   # estimate for an infinitely large trial
grid = pd.DataFrame(rows)
print(grid.round(4))

# 2. Rank correlation test
rank = mf.ranktest(re)
print(rank)

# 3. Trim and fill: two estimators, both sides, both models
fills = {(name, est, side): mf.trimfill(fit, estimator=est, side=side)
         for (name, fit), est, side in product([("EE", ee), ("RE", re)], ["L0", "R0"], ["left", "right"])}
tf = pd.DataFrame([dict(model=key[0], estimator=key[1], side=key[2], k0=f.k0, odds_ratio=np.exp(f.beta[0]),
                        lb=np.exp(f.ci_lb[0]), ub=np.exp(f.ci_ub[0])) for key, f in fills.items()])
print(tf.round(3))
tf_default = mf.trimfill(re)   # side chosen by the function, estimator L0

# 4. Fail-safe N: four definitions
yi, vi = np.asarray(re.yi), np.asarray(re.vi)
fs_rosenthal = mf.fsn(yi, vi)                                        # Rosenthal: how many null trials until p > 0.05
fs_orwin     = mf.fsn(yi, type="Orwin", target=np.log(0.9))          # Orwin: until the plain mean reaches OR = 0.9
fs_rosenberg = mf.fsn(yi, vi, type="Rosenberg")                      # Rosenberg: weighted, equal-effects version
fs_general   = mf.fsn(yi, vi, type="General")                        # General: random-effects version
fs_general_t = mf.fsn(yi, vi, type="General", target=np.log(0.9))    # General with an effect size target
print([f.fsnum for f in (fs_rosenthal, fs_orwin, fs_rosenberg, fs_general, fs_general_t)])

# 5. Cumulative meta-analysis, adding trials from the most to the least precise, and in order of publication
cum_precision = mf.cumul(re, order=vi)
cum_year      = mf.cumul(re, order=dat["year"])
print(cum_precision)
```

### Julia

```julia
# Funnel plot asymmetry in the magnesium trials: how much the answer depends on the options
using Metafor
using Metadat
using DataFrames

dat = DataFrame(Metadat.dat_egger2001())   # 16 trials of intravenous magnesium after a heart attack
dat.label = string.(dat.study, " ", dat.year)

# Log odds ratios pooled with an equal-effects and a random-effects model
tabs = (measure = "OR", ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, slab = dat.label)
ee = rma(; tabs..., method = "EE")
re = rma(; tabs..., method = "REML")

# 1. Regression tests: two models times six predictors
ni = dat.n1i .+ dat.n2i   # the Julia regtest() needs the trial sizes passed in for the sample-size predictors
grid = DataFrame(model = String[], predictor = String[], statistic = Float64[], pval = Float64[], limit = Union{Missing,Float64}[])
for model in ["rma", "lm"], predictor in ["sei", "vi", "ni", "ninv", "sqrtni", "sqrtninv"]
    r = regtest(re; model, predictor, ni)
    limit = r.est === nothing ? missing : r.est   # estimate for an infinitely large trial
    push!(grid, (model, predictor, r.zval, r.pval, limit))
end
show(grid; allrows = true); println()

# 2. Rank correlation test
rank = ranktest(re)
display(rank)

# 3. Trim and fill: two estimators, both sides, both models
fills = Dict((name, est, side) => trimfill(fit; estimator = est, side = side)
             for (name, fit) in [("EE", ee), ("RE", re)], est in ["L0", "R0"], side in ["left", "right"])
tf = DataFrame([(model = key[1], estimator = key[2], side = key[3], k0 = f.k0, odds_ratio = exp(f.beta[1]),
                 lb = exp(f.ci_lb[1]), ub = exp(f.ci_ub[1])) for (key, f) in fills])
sort!(tf, [:model, :estimator, :side])
show(tf; allrows = true); println()
tf_default = trimfill(re)   # side chosen by the function, estimator L0

# 4. Fail-safe N: four definitions
yi, vi = re.yi, re.vi
fs_rosenthal = fsn(yi; vi)                                         # Rosenthal: how many null trials until p > 0.05
fs_orwin     = fsn(yi; type = "Orwin", target = log(0.9))          # Orwin: until the plain mean reaches OR = 0.9
fs_rosenberg = fsn(yi; vi, type = "Rosenberg")                     # Rosenberg: weighted, equal-effects version
fs_general   = fsn(yi; vi, type = "General")                       # General: random-effects version
fs_general_t = fsn(yi; vi, type = "General", target = log(0.9))    # General with an effect size target
println([f.fsnum for f in (fs_rosenthal, fs_orwin, fs_rosenberg, fs_general, fs_general_t)])

# 5. Cumulative meta-analysis, adding trials from the most to the least precise, and in order of publication
cum_precision = cumul(re; order = vi)
cum_year      = cumul(re; order = dat.year)
display(cum_precision)
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`funnel-asymmetry-magnesium.R`, `.py`, `.jl`) run these snippets and write the numbers to a results file.

The fits are the same in the three languages, but the code around them is written in the manner of each language. R builds
the grid of options with `expand.grid` and `sapply`. Python loops over `itertools.product` and collects the rows in a pandas
`DataFrame`. Julia pushes rows into a `DataFrame` inside a double `for` loop and uses keyword shorthand (`regtest(re; model, predictor, ni)`).

## Results

### The two pooled estimates already disagree

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Trials | 16 | 16 | 16 | 0 | ok |
| Equal-effects: estimate | 0.0147545 | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| Equal-effects: standard error | 0.0305129 | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| Equal-effects: odds ratio | 1.01486 | 1.01486 | 1.01486 | 3.6e-15 | ok |
| Equal-effects: odds ratio CI lower | 0.95595 | 0.95595 | 0.95595 | 2.2e-16 | ok |
| Equal-effects: odds ratio CI upper | 1.07741 | 1.07741 | 1.07741 | 1.6e-15 | ok |
| Random-effects: estimate | -0.766589 | -0.766589 | -0.766589 | 0 | ok |
| Random-effects: standard error | 0.211801 | 0.211801 | 0.211801 | 2.8e-16 | ok |
| Random-effects: odds ratio | 0.464595 | 0.464595 | 0.464595 | 5.6e-17 | ok |
| Random-effects: odds ratio CI lower | 0.306753 | 0.306753 | 0.306753 | 5.0e-16 | ok |
| Random-effects: odds ratio CI upper | 0.703655 | 0.703655 | 0.703655 | 1.1e-15 | ok |
| Random-effects: tau^2 | 0.292636 | 0.292636 | 0.292636 | 3.9e-16 | ok |
| Random-effects: I^2 | 73.6401 | 73.6401 | 73.6401 | 9.9e-14 | ok |
| Q statistic | 47.0593 | 47.0593 | 47.0593 | 1.1e-12 | ok |
| Q test p value | 3.60222e-05 | 3.60222e-05 | 3.60222e-05 | 1.5e-17 | ok |

The equal-effects odds ratio is 1.01 (0.96 to 1.08): no effect. The random-effects odds ratio is
0.46 (0.31 to 0.70): the odds of death roughly halved. The equal-effects model weights by precision alone, so ISIS-4
decides the result. The random-effects model adds the same between-trial variance to every trial, which evens out the weights and lets the
fifteen smaller trials speak. A gap of this size between the two models is itself a sign of small-study effects.

### Regression tests: twelve versions

The statistic is a z value for `model = "rma"` and a t value with 14 degrees of freedom for `model = "lm"`. The limit
estimate is the intercept of the regression: the log odds ratio predicted for a trial with a standard error (or sampling
variance, or inverse sample size) of zero.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| rma, sei: statistic | -4.66865 | -4.66865 | -4.66865 | 6.2e-15 | ok |
| rma, sei: p value | 3.03186e-06 | 3.03186e-06 | 3.03186e-06 | 2.3e-20 | ok |
| rma, sei: limit estimate | 0.0419181 | 0.0419181 | 0.0419181 | 1.9e-16 | ok |
| rma, sei: limit CI lower | -0.160445 | -0.160445 | -0.160445 | 8.0e-16 | ok |
| rma, sei: limit CI upper | 0.244281 | 0.244281 | 0.244281 | 7.5e-16 | ok |
| rma, vi: statistic | -2.09136 | -2.09136 | -2.09136 | 6.2e-15 | ok |
| rma, vi: p value | 0.036496 | 0.036496 | 0.036496 | 1.9e-16 | ok |
| rma, vi: limit estimate | -0.400077 | -0.400077 | -0.400077 | 5.6e-16 | ok |
| rma, vi: limit CI lower | -0.809619 | -0.809619 | -0.809619 | 1.0e-15 | ok |
| rma, vi: limit CI upper | 0.00946619 | 0.00946619 | 0.00946619 | 1.5e-15 | ok |
| rma, ni: statistic | 2.01175 | 2.01175 | 2.01175 | 4.4e-15 | ok |
| rma, ni: p value | 0.0442468 | 0.0442468 | 0.0442468 | 2.1e-16 | ok |
| rma, ninv: statistic | -2.11246 | -2.11246 | -2.11246 | 5.8e-15 | ok |
| rma, ninv: p value | 0.0346472 | 0.0346472 | 0.0346472 | 1.6e-16 | ok |
| rma, ninv: limit estimate | -0.359101 | -0.359101 | -0.359101 | 1.1e-16 | ok |
| rma, ninv: limit CI lower | -0.79154 | -0.79154 | -0.79154 | 1.3e-15 | ok |
| rma, ninv: limit CI upper | 0.073337 | 0.073337 | 0.073337 | 1.4e-15 | ok |
| rma, sqrtni: statistic | 2.346 | 2.346 | 2.346 | 9.3e-15 | ok |
| rma, sqrtni: p value | 0.0189762 | 0.0189762 | 0.0189762 | 2.6e-16 | ok |
| rma, sqrtninv: statistic | -4.97725 | -4.97725 | -4.97725 | 9.8e-15 | ok |
| rma, sqrtninv: p value | 6.44948e-07 | 6.44948e-07 | 6.44948e-07 | 2.7e-20 | ok |
| rma, sqrtninv: limit estimate | 0.0735084 | 0.0735084 | 0.0735084 | 5.6e-16 | ok |
| rma, sqrtninv: limit CI lower | -0.0867101 | -0.0867101 | -0.0867101 | 1.2e-15 | ok |
| rma, sqrtninv: limit CI upper | 0.233727 | 0.233727 | 0.233727 | 5.0e-16 | ok |
| lm, sei: statistic | -5.78462 | -5.78462 | -5.78462 | 8.9e-16 | ok |
| lm, sei: p value | 4.72866e-05 | 4.72866e-05 | 4.72866e-05 | 1.0e-19 | ok |
| lm, sei: limit estimate | 0.0996171 | 0.0996171 | 0.0996171 | 5.6e-17 | ok |
| lm, sei: limit CI lower | 0.0272528 | 0.0272528 | 0.0272528 | 3.0e-14 | ok |
| lm, sei: limit CI upper | 0.171981 | 0.171981 | 0.171981 | 2.9e-14 | ok |
| lm, vi: statistic | -3.34729 | -3.34729 | -3.34729 | 5.3e-15 | ok |
| lm, vi: p value | 0.00478974 | 0.00478974 | 0.00478974 | 1.6e-17 | ok |
| lm, vi: limit estimate | 0.033642 | 0.033642 | 0.033642 | 6.9e-18 | ok |
| lm, vi: limit CI lower | -0.056597 | -0.056597 | -0.056597 | 3.7e-14 | ok |
| lm, vi: limit CI upper | 0.123881 | 0.123881 | 0.123881 | 3.7e-14 | ok |
| lm, ni: statistic | 4.28219 | 4.28219 | 4.28219 | 9.8e-15 | ok |
| lm, ni: p value | 0.000759276 | 0.000759276 | 0.000759276 | 8.8e-18 | ok |
| lm, ninv: statistic | -3.61617 | -3.61617 | -3.61617 | 2.2e-15 | ok |
| lm, ninv: p value | 0.00280697 | 0.00280697 | 0.00280697 | 1.4e-17 | ok |
| lm, ninv: limit estimate | 0.0371727 | 0.0371727 | 0.0371727 | 2.1e-17 | ok |
| lm, ninv: limit CI lower | -0.0501224 | -0.0501224 | -0.0501224 | 3.6e-14 | ok |
| lm, ninv: limit CI upper | 0.124468 | 0.124468 | 0.124468 | 3.6e-14 | ok |
| lm, sqrtni: statistic | 4.64104 | 4.64104 | 4.64104 | 1.1e-14 | ok |
| lm, sqrtni: p value | 0.000381514 | 0.000381514 | 0.000381514 | 4.9e-18 | ok |
| lm, sqrtninv: statistic | -5.60829 | -5.60829 | -5.60829 | 5.3e-15 | ok |
| lm, sqrtninv: p value | 6.45087e-05 | 6.45087e-05 | 6.45087e-05 | 6.8e-20 | ok |
| lm, sqrtninv: limit estimate | 0.105015 | 0.105015 | 0.105015 | 3.6e-16 | ok |
| lm, sqrtninv: limit CI lower | 0.0300096 | 0.0300096 | 0.0300096 | 3.1e-14 | ok |
| lm, sqrtninv: limit CI upper | 0.18002 | 0.18002 | 0.18002 | 3.1e-14 | ok |
| equal-effects fit, rma, sei: statistic | -5.76004 | -5.76004 | -5.76004 | 7.1e-15 | ok |
| equal-effects fit, rma, sei: p value | 8.40934e-09 | 8.40934e-09 | 8.40934e-09 | 1.7e-22 | ok |

Three things stand out.

- **All twelve tests reject symmetry at the 5% level, but the p values span five orders of magnitude**, from 6.4e-07 (`rma`, `sqrtninv`) to 0.044 (`rma`, `ni`).
  With fewer trials or a weaker pattern, the choice of predictor would decide whether the test is "significant".
- **The sign of the statistic depends on the predictor.** It is negative for `sei`, `vi`, `ninv` and `sqrtninv`, which grow as trials get smaller, and positive for
  `ni` and `sqrtni`, which grow as trials get larger. Both signs say the same thing: smaller trials show lower odds ratios.
- **The limit estimate is not robust.** With `sei` or `sqrtninv` it is close to zero in both models (odds ratios near 1, in line with ISIS-4).
  With `vi` or `ninv` in the mixed-effects model it is -0.40 and -0.36 (odds ratios near 0.7). The assumed shape of the
  relation between effect and precision drives the extrapolation. No limit estimate is given for `ni` and `sqrtni`, because the intercept would describe a trial of size zero.

The last two rows of the table repeat the default test on the equal-effects fit. The statistic is larger in size than for the random-effects fit, because without a
between-trial variance all scatter is read as a relation with precision.

### Rank correlation test: no signal at all

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Kendall tau | 0.15 | 0.15 | 0.15 | 0 | ok |
| p value | 0.450285 | 0.450285 | 0.450285 | 3.3e-16 | ok |

Kendall's tau is 0.15 with p = 0.45. This is not a contradiction of the regression tests but a property of the test: it
standardises each trial around the equal-effects estimate, and that estimate is ISIS-4 in all but name. Seen from there, almost every
trial lies on the same side, and the ranks of the standardised deviations carry little information about precision. The test has
no options to change this. With one dominant trial, do not read a non-significant rank test as evidence of symmetry.

### Trim and fill: side, estimator and model all matter

The number of trials that the method adds (`k0`) and the pooled odds ratio after adding them:

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| EE, L0, left: k0 | 0 | 0 | 0 | 0 | ok |
| EE, L0, left: estimate | 0.0147545 | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| EE, L0, left: standard error | 0.0305129 | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| EE, L0, left: odds ratio | 1.01486 | 1.01486 | 1.01486 | 3.6e-15 | ok |
| EE, L0, left: odds ratio CI lower | 0.95595 | 0.95595 | 0.95595 | 2.2e-16 | ok |
| EE, L0, left: odds ratio CI upper | 1.07741 | 1.07741 | 1.07741 | 1.6e-15 | ok |
| EE, L0, left: tau^2 | 0 | 0 | 0 | 0 | ok |
| EE, L0, right: k0 | 8 | 8 | 8 | 0 | ok |
| EE, L0, right: estimate | 0.0352058 | 0.0352058 | 0.0352058 | 5.6e-17 | ok |
| EE, L0, right: standard error | 0.030305 | 0.030305 | 0.030305 | 3.8e-17 | ok |
| EE, L0, right: odds ratio | 1.03583 | 1.03583 | 1.03583 | 3.8e-15 | ok |
| EE, L0, right: odds ratio CI lower | 0.976099 | 0.976099 | 0.976099 | 1.1e-16 | ok |
| EE, L0, right: odds ratio CI upper | 1.09922 | 1.09922 | 1.09922 | 2.9e-15 | ok |
| EE, L0, right: tau^2 | 0 | 0 | 0 | 0 | ok |
| EE, R0, left: k0 | 0 | 0 | 0 | 0 | ok |
| EE, R0, left: estimate | 0.0147545 | 0.0147545 | 0.0147545 | 1.9e-17 | ok |
| EE, R0, left: standard error | 0.0305129 | 0.0305129 | 0.0305129 | 2.8e-17 | ok |
| EE, R0, left: odds ratio | 1.01486 | 1.01486 | 1.01486 | 3.6e-15 | ok |
| EE, R0, left: odds ratio CI lower | 0.95595 | 0.95595 | 0.95595 | 2.2e-16 | ok |
| EE, R0, left: odds ratio CI upper | 1.07741 | 1.07741 | 1.07741 | 1.6e-15 | ok |
| EE, R0, left: tau^2 | 0 | 0 | 0 | 0 | ok |
| EE, R0, right: k0 | 12 | 12 | 12 | 0 | ok |
| EE, R0, right: estimate | 0.0423762 | 0.0423762 | 0.0423762 | 4.9e-17 | ok |
| EE, R0, right: standard error | 0.0301766 | 0.0301766 | 0.0301766 | 3.8e-17 | ok |
| EE, R0, right: odds ratio | 1.04329 | 1.04329 | 1.04329 | 2.7e-15 | ok |
| EE, R0, right: odds ratio CI lower | 0.983371 | 0.983371 | 0.983371 | 2.2e-16 | ok |
| EE, R0, right: odds ratio CI upper | 1.10685 | 1.10685 | 1.10685 | 1.1e-15 | ok |
| EE, R0, right: tau^2 | 0 | 0 | 0 | 0 | ok |
| RE, L0, left: k0 | 0 | 0 | 0 | 0 | ok |
| RE, L0, left: estimate | -0.766589 | -0.766589 | -0.766589 | 0 | ok |
| RE, L0, left: standard error | 0.211801 | 0.211801 | 0.211801 | 2.8e-16 | ok |
| RE, L0, left: odds ratio | 0.464595 | 0.464595 | 0.464595 | 5.6e-17 | ok |
| RE, L0, left: odds ratio CI lower | 0.306753 | 0.306753 | 0.306753 | 5.0e-16 | ok |
| RE, L0, left: odds ratio CI upper | 0.703655 | 0.703655 | 0.703655 | 1.1e-15 | ok |
| RE, L0, left: tau^2 | 0.292636 | 0.292636 | 0.292636 | 3.9e-16 | ok |
| RE, L0, right: k0 | 7 | 7 | 7 | 0 | ok |
| RE, L0, right: estimate | -0.391534 | -0.391534 | -0.391534 | 5.6e-17 | ok |
| RE, L0, right: standard error | 0.215389 | 0.215389 | 0.215389 | 3.1e-16 | ok |
| RE, L0, right: odds ratio | 0.676019 | 0.676019 | 0.676019 | 2.2e-16 | ok |
| RE, L0, right: odds ratio CI lower | 0.443221 | 0.443221 | 0.443221 | 9.4e-16 | ok |
| RE, L0, right: odds ratio CI upper | 1.03109 | 1.03109 | 1.03109 | 8.9e-16 | ok |
| RE, L0, right: tau^2 | 0.482907 | 0.482907 | 0.482907 | 5.6e-17 | ok |
| RE, R0, left: k0 | 0 | 0 | 0 | 0 | ok |
| RE, R0, left: estimate | -0.766589 | -0.766589 | -0.766589 | 0 | ok |
| RE, R0, left: standard error | 0.211801 | 0.211801 | 0.211801 | 2.8e-16 | ok |
| RE, R0, left: odds ratio | 0.464595 | 0.464595 | 0.464595 | 5.6e-17 | ok |
| RE, R0, left: odds ratio CI lower | 0.306753 | 0.306753 | 0.306753 | 5.0e-16 | ok |
| RE, R0, left: odds ratio CI upper | 0.703655 | 0.703655 | 0.703655 | 1.1e-15 | ok |
| RE, R0, left: tau^2 | 0.292636 | 0.292636 | 0.292636 | 3.9e-16 | ok |
| RE, R0, right: k0 | 3 | 3 | 3 | 0 | ok |
| RE, R0, right: estimate | -0.586889 | -0.586889 | -0.586889 | 2.2e-16 | ok |
| RE, R0, right: standard error | 0.205679 | 0.205679 | 0.205679 | 2.8e-16 | ok |
| RE, R0, right: odds ratio | 0.556055 | 0.556055 | 0.556055 | 1.1e-16 | ok |
| RE, R0, right: odds ratio CI lower | 0.371572 | 0.371572 | 0.371572 | 4.4e-16 | ok |
| RE, R0, right: odds ratio CI upper | 0.832131 | 0.832131 | 0.832131 | 1.3e-15 | ok |
| RE, R0, right: tau^2 | 0.318185 | 0.318185 | 0.318185 | 1.1e-16 | ok |
| Default call: side is right (1 = yes) | 1 | 1 | 1 | 0 | ok |
| Default call: k0 | 7 | 7 | 7 | 0 | ok |
| Default call: standard error of k0 | 2.44522 | 2.44522 | 2.44522 | 1.8e-15 | ok |
| RE, R0, right: p value for k0 | 0.0625 | 0.0625 | 0.0625 | 0 | ok |
| EE, R0, right: p value for k0 | 0.00012207 | 0.00012207 | 0.00012207 | 0 | ok |
| Q0, right, RE: stops with an error (1 = yes) | 1 | 1 | 1 | 0 | ok |
| Q0, right, EE: stops with an error (1 = yes) | 1 | 1 | 1 | 0 | ok |
| Q0, left, RE: k0 | 0 | 0 | 0 | 0 | ok |

- **Side.** Left to itself, `trimfill` picks the side from the sign of the regression test and chooses the right-hand side here, where the missing trials would show harm.
  Forcing `side = "left"` adds no trial in any of the four combinations, so the result equals the original fit. A wrong side does not produce an error, only a
  reassuring and empty answer.
- **Estimator.** For the random-effects fit, `L0` adds 7 trials and `R0` adds 3. The adjusted odds ratio is
  0.68 (0.44 to 1.03) with `L0`, whose interval includes 1, and
  0.56 (0.37 to 0.83) with `R0`, whose interval does not. `R0` also gives a test of
  "no missing trials" (p = 0.0625 for the random-effects fit).
- **Model.** For the equal-effects fit the method adds more trials (8 with `L0`, 12 with `R0`) and the estimate hardly moves
  (1.015 before, 1.036 and 1.043 after), because the added trials are small and ISIS-4 keeps its weight.
- **The third estimator.** `estimator = "Q0"` with `side = "right"` stops with an error for these data in R (a square root of a negative number inside the
  estimator), and the Python and Julia packages stop in the same place. With `side = "left"` it runs and adds no trial. The rows marked "stops with an error" record this.

None of the adjusted random-effects estimates comes close to the result of ISIS-4. Trim and fill assumes that the asymmetry comes from suppressed
trials on one side of a symmetric funnel; it shrinks the estimate but does not replace a large, well-run trial.

The funnel plot of the default call (random-effects fit, `L0`, right-hand side), with the filled-in trials as open circles:

R:

```r
# Funnel plot of the random-effects fit after trim and fill (estimator L0); open circles are the filled-in trials.
# Writes fig_funnel_r.png.
library(metafor)

dat <- dat.egger2001
re <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, method = "REML")
tf <- trimfill(re)
png("fig_funnel_r.png", width = 8, height = 6.5, units = "in", res = 150)
funnel(tf, xlab = "Log odds ratio")
abline(v = coef(re), lty = "dashed")   # the estimate before filling
legend("topleft", bg = "white", pch = c(19, 1, NA, NA), lty = c(NA, NA, "dotted", "dashed"),
       legend = c("Observed trials", "Filled-in trials", "Estimate after filling", "Estimate before filling"))
dev.off()
```

![R: funnel plot after trim and fill](fig_funnel_r.png)

Python:

```python
# Funnel plot of the random-effects fit after trim and fill (estimator L0); open circles are the filled-in trials.
# Writes fig_funnel_py.png.
import matplotlib
matplotlib.use("Agg")
import pandas as pd
from matplotlib.lines import Line2D
import metadat
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(metadat.load("dat.egger2001"))
re = mf.rma(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], method="REML")
tf = mf.trimfill(re)
plot = mf.funnel(tf, xlab="Log odds ratio", draw=False)
plot["trace"].abline(v=float(re.beta[0]), lty="dashed")   # the estimate before filling
fig, ax = render(plot["trace"], figsize=(8, 6.5))
fig.set_size_inches(8, 6.5)
handles = [Line2D([], [], marker="o", color="black", linestyle="none", label="Observed trials"),
           Line2D([], [], marker="o", color="black", markerfacecolor="white", linestyle="none", label="Filled-in trials"),
           Line2D([], [], color="black", linestyle=":", label="Estimate after filling"),
           Line2D([], [], color="black", linestyle="--", label="Estimate before filling")]
ax.legend(handles=handles, loc="upper left", framealpha=1)
fig.savefig("fig_funnel_py.png", dpi=150)
```

![Python: funnel plot after trim and fill](fig_funnel_py.png)

Julia:

```julia
# Funnel plot of the random-effects fit after trim and fill (estimator L0); open circles are the filled-in trials.
# Drawn with CairoMakie from the numbers of the fit. Writes fig_funnel_jl.png.
using Metafor
using Metadat
using DataFrames
using CairoMakie

dat = DataFrame(Metadat.dat_egger2001())
re = rma(; measure = "OR", ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, method = "REML")
tf = trimfill(re)

sei = sqrt.(tf.vi)
filled = Bool.(tf.fill)
center = tf.beta[1]
top = maximum(sei) * 1.04
half = 1.96 * top   # half-width of the pseudo confidence region at the bottom of the plot
grid = [0, top]
reach = 1.96 .* grid

fig = Figure(size = (800, 650))
ax = Axis(fig[1, 1]; xlabel = "Log odds ratio", ylabel = "Standard error", yreversed = true,
          xgridvisible = false, ygridvisible = false, backgroundcolor = :gray85)
band!(ax, Point2f.(center .- reach, grid), Point2f.(center .+ reach, grid); color = :white)
vlines!(ax, center; color = :black, linestyle = :dot, label = "Estimate after filling")
vlines!(ax, re.beta[1]; color = :black, linestyle = :dash, label = "Estimate before filling")
scatter!(ax, tf.yi[.!filled], sei[.!filled]; color = :black, markersize = 11, label = "Observed trials")
scatter!(ax, tf.yi[filled], sei[filled]; color = :white, strokecolor = :black, strokewidth = 1.5, markersize = 11,
         label = "Filled-in trials")
xlims!(ax, center - half, center + half)
ylims!(ax, top, 0)
axislegend(ax; position = :lt, framevisible = true)
save(joinpath(@__DIR__, "fig_funnel_jl.png"), fig; px_per_unit = 1.5)
```

![Julia: funnel plot after trim and fill](fig_funnel_jl.png)

The R and Python figures come from each package's `funnel` function, with a legend added by base graphics and by matplotlib. The Julia figure is drawn with CairoMakie from the
numbers of the trim-and-fill fit (`tf.yi`, `tf.vi`, `tf.fill`); the reason is given under "Not yet available".

### Fail-safe N: four numbers that answer four questions

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Rosenthal: N | 131 | 131 | 131 | 0 | ok |
| Rosenthal: observed p value | 3.23243e-07 | 3.23243e-07 | 3.23243e-07 | 1.5e-21 | ok |
| Orwin (target OR 0.9): N | 139 | 139 | 139 | 0 | ok |
| Orwin: unweighted mean log odds ratio | -1.01646 | -1.01646 | -1.01646 | 8.9e-16 | ok |
| Rosenberg: N | 0 | 0 | 0 | 0 | ok |
| Rosenberg: observed p value | 0.628707 | 0.628707 | 0.628707 | 4.4e-16 | ok |
| General: N | 17 | 17 | 17 | 0 | ok |
| General: estimate with the added trials | -0.260263 | -0.260263 | -0.260263 | 2.8e-16 | ok |
| General: tau^2 with the added trials | 0.434858 | 0.434858 | 0.434858 | 4.4e-16 | ok |
| General: p value with the added trials | 0.0527094 | 0.0527094 | 0.0527094 | 2.2e-16 | ok |
| General (target OR 0.9): N | 52 | 52 | 52 | 0 | ok |
| General (target OR 0.9): estimate with the added trials | -0.10359 | -0.10359 | -0.10359 | 6.9e-17 | ok |

| Type | Question it answers | N |
|---|---|---|
| Rosenthal | How many trials with a z value of zero until the combined (unweighted) test is no longer significant? | 131 |
| Orwin, target odds ratio 0.9 | How many null trials until the plain average of the log odds ratios reaches the target? | 139 |
| Rosenberg | How many null trials of average precision until the equal-effects estimate is no longer significant? | 0 |
| General | The same for the random-effects estimate | 17 |
| General, target odds ratio 0.9 | How many until the random-effects estimate reaches the target? | 52 |

The answers run from 0 to 139. Rosenthal and Orwin ignore the size of the trials, so the fifteen small trials outvote ISIS-4 and the result
looks safe. Rosenberg weights by precision, the equal-effects estimate is not significant to begin with (p = 0.63), and so
the number is zero. The general version sits in between. A fail-safe N without its type says very little.

### Cumulative meta-analysis: the order tells the story

Random-effects odds ratio after each added trial, most precise trial first:

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| after 1 trial: odds ratio | 1.05928 | 1.05928 | 1.05928 | 3.8e-15 | ok |
| after 1 trial: CI lower | 0.99558 | 0.99558 | 0.99558 | 2.2e-16 | ok |
| after 1 trial: CI upper | 1.12705 | 1.12705 | 1.12705 | 4.4e-16 | ok |
| after 2 trials: odds ratio | 0.911938 | 0.911938 | 0.911938 | 1.1e-16 | ok |
| after 2 trials: CI lower | 0.645703 | 0.645703 | 0.645703 | 6.7e-16 | ok |
| after 2 trials: CI upper | 1.28795 | 1.28795 | 1.28795 | 8.9e-16 | ok |
| after 3 trials: odds ratio | 0.730465 | 0.730465 | 0.730465 | 0 | ok |
| after 3 trials: CI lower | 0.425572 | 0.425572 | 0.425572 | 3.3e-16 | ok |
| after 3 trials: CI upper | 1.25379 | 1.25379 | 1.25379 | 6.0e-15 | ok |
| after 4 trials: odds ratio | 0.805693 | 0.805693 | 0.805693 | 3.3e-16 | ok |
| after 4 trials: CI lower | 0.527013 | 0.527013 | 0.527013 | 1.0e-15 | ok |
| after 4 trials: CI upper | 1.23174 | 1.23174 | 1.23174 | 4.4e-15 | ok |
| after 5 trials: odds ratio | 0.770149 | 0.770149 | 0.770149 | 1.1e-16 | ok |
| after 5 trials: CI lower | 0.52028 | 0.52028 | 0.52028 | 4.4e-16 | ok |
| after 5 trials: CI upper | 1.14002 | 1.14002 | 1.14002 | 2.7e-15 | ok |
| after 6 trials: odds ratio | 0.64654 | 0.64654 | 0.64654 | 5.6e-16 | ok |
| after 6 trials: CI lower | 0.399299 | 0.399299 | 0.399299 | 3.9e-16 | ok |
| after 6 trials: CI upper | 1.04687 | 1.04687 | 1.04687 | 5.1e-15 | ok |
| after 7 trials: odds ratio | 0.6284 | 0.6284 | 0.6284 | 2.2e-16 | ok |
| after 7 trials: CI lower | 0.402868 | 0.402868 | 0.402868 | 8.9e-16 | ok |
| after 7 trials: CI upper | 0.980191 | 0.980191 | 0.980191 | 1.1e-15 | ok |
| after 8 trials: odds ratio | 0.61773 | 0.61773 | 0.61773 | 1.1e-16 | ok |
| after 8 trials: CI lower | 0.408433 | 0.408433 | 0.408433 | 7.8e-16 | ok |
| after 8 trials: CI upper | 0.934281 | 0.934281 | 0.934281 | 1.3e-15 | ok |
| after 9 trials: odds ratio | 0.548895 | 0.548895 | 0.548895 | 4.4e-16 | ok |
| after 9 trials: CI lower | 0.351667 | 0.351667 | 0.351667 | 7.2e-16 | ok |
| after 9 trials: CI upper | 0.856736 | 0.856736 | 0.856736 | 1.1e-15 | ok |
| after 10 trials: odds ratio | 0.52951 | 0.52951 | 0.52951 | 0 | ok |
| after 10 trials: CI lower | 0.343469 | 0.343469 | 0.343469 | 2.2e-16 | ok |
| after 10 trials: CI upper | 0.816321 | 0.816321 | 0.816321 | 1.6e-15 | ok |
| after 11 trials: odds ratio | 0.488761 | 0.488761 | 0.488761 | 1.7e-16 | ok |
| after 11 trials: CI lower | 0.312669 | 0.312669 | 0.312669 | 2.2e-16 | ok |
| after 11 trials: CI upper | 0.764028 | 0.764028 | 0.764028 | 5.6e-16 | ok |
| after 12 trials: odds ratio | 0.459172 | 0.459172 | 0.459172 | 0 | ok |
| after 12 trials: CI lower | 0.292106 | 0.292106 | 0.292106 | 2.8e-16 | ok |
| after 12 trials: CI upper | 0.721791 | 0.721791 | 0.721791 | 1.1e-15 | ok |
| after 13 trials: odds ratio | 0.454085 | 0.454085 | 0.454085 | 1.1e-16 | ok |
| after 13 trials: CI lower | 0.291787 | 0.291787 | 0.291787 | 5.6e-16 | ok |
| after 13 trials: CI upper | 0.706656 | 0.706656 | 0.706656 | 1.6e-15 | ok |
| after 14 trials: odds ratio | 0.456568 | 0.456568 | 0.456568 | 3.3e-16 | ok |
| after 14 trials: CI lower | 0.29684 | 0.29684 | 0.29684 | 7.8e-16 | ok |
| after 14 trials: CI upper | 0.702247 | 0.702247 | 0.702247 | 1.0e-15 | ok |
| after 15 trials: odds ratio | 0.466601 | 0.466601 | 0.466601 | 5.6e-17 | ok |
| after 15 trials: CI lower | 0.306579 | 0.306579 | 0.306579 | 7.2e-16 | ok |
| after 15 trials: CI upper | 0.710148 | 0.710148 | 0.710148 | 1.0e-15 | ok |
| after 16 trials: odds ratio | 0.464595 | 0.464595 | 0.464595 | 1.1e-16 | ok |
| after 16 trials: CI lower | 0.306753 | 0.306753 | 0.306753 | 5.6e-16 | ok |
| after 16 trials: CI upper | 0.703655 | 0.703655 | 0.703655 | 1.1e-15 | ok |

And in order of publication (year; trials of the same year in the order of the data set):

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| after 1 trial: odds ratio | 0.435897 | 0.435897 | 0.435897 | 5.6e-17 | ok |
| after 1 trial: CI lower | 0.0378374 | 0.0378374 | 0.0378374 | 2.1e-16 | ok |
| after 1 trial: CI upper | 5.02166 | 5.02166 | 5.02166 | 3.3e-14 | ok |
| after 2 trials: odds ratio | 0.35571 | 0.35571 | 0.35571 | 5.0e-16 | ok |
| after 2 trials: CI lower | 0.164663 | 0.164663 | 0.164663 | 3.6e-16 | ok |
| after 2 trials: CI upper | 0.768415 | 0.768415 | 0.768415 | 1.1e-15 | ok |
| after 3 trials: odds ratio | 0.339448 | 0.339448 | 0.339448 | 2.2e-16 | ok |
| after 3 trials: CI lower | 0.169806 | 0.169806 | 0.169806 | 2.8e-16 | ok |
| after 3 trials: CI upper | 0.678566 | 0.678566 | 0.678566 | 1.1e-15 | ok |
| after 4 trials: odds ratio | 0.36034 | 0.36034 | 0.36034 | 7.8e-16 | ok |
| after 4 trials: CI lower | 0.183944 | 0.183944 | 0.183944 | 5.3e-16 | ok |
| after 4 trials: CI upper | 0.705894 | 0.705894 | 0.705894 | 1.7e-15 | ok |
| after 5 trials: odds ratio | 0.545902 | 0.545902 | 0.545902 | 2.2e-16 | ok |
| after 5 trials: CI lower | 0.254837 | 0.254837 | 0.254837 | 6.7e-16 | ok |
| after 5 trials: CI upper | 1.16941 | 1.16941 | 1.16941 | 6.0e-15 | ok |
| after 6 trials: odds ratio | 0.450307 | 0.450307 | 0.450307 | 2.8e-16 | ok |
| after 6 trials: CI lower | 0.207195 | 0.207195 | 0.207195 | 6.9e-16 | ok |
| after 6 trials: CI upper | 0.978677 | 0.978677 | 0.978677 | 1.6e-15 | ok |
| after 7 trials: odds ratio | 0.437069 | 0.437069 | 0.437069 | 2.2e-16 | ok |
| after 7 trials: CI lower | 0.213415 | 0.213415 | 0.213415 | 5.3e-16 | ok |
| after 7 trials: CI upper | 0.895108 | 0.895108 | 0.895108 | 1.7e-15 | ok |
| after 8 trials: odds ratio | 0.432866 | 0.432866 | 0.432866 | 3.3e-16 | ok |
| after 8 trials: CI lower | 0.217579 | 0.217579 | 0.217579 | 3.1e-16 | ok |
| after 8 trials: CI upper | 0.861173 | 0.861173 | 0.861173 | 1.2e-15 | ok |
| after 9 trials: odds ratio | 0.45528 | 0.45528 | 0.45528 | 4.4e-16 | ok |
| after 9 trials: CI lower | 0.260378 | 0.260378 | 0.260378 | 8.3e-16 | ok |
| after 9 trials: CI upper | 0.796073 | 0.796073 | 0.796073 | 1.2e-15 | ok |
| after 10 trials: odds ratio | 0.416286 | 0.416286 | 0.416286 | 3.9e-16 | ok |
| after 10 trials: CI lower | 0.237832 | 0.237832 | 0.237832 | 1.9e-16 | ok |
| after 10 trials: CI upper | 0.728642 | 0.728642 | 0.728642 | 1.6e-15 | ok |
| after 11 trials: odds ratio | 0.365452 | 0.365452 | 0.365452 | 3.9e-16 | ok |
| after 11 trials: CI lower | 0.208132 | 0.208132 | 0.208132 | 2.5e-16 | ok |
| after 11 trials: CI upper | 0.641684 | 0.641684 | 0.641684 | 1.1e-15 | ok |
| after 12 trials: odds ratio | 0.380245 | 0.380245 | 0.380245 | 2.8e-16 | ok |
| after 12 trials: CI lower | 0.231817 | 0.231817 | 0.231817 | 2.8e-16 | ok |
| after 12 trials: CI upper | 0.623706 | 0.623706 | 0.623706 | 1.1e-15 | ok |
| after 13 trials: odds ratio | 0.393936 | 0.393936 | 0.393936 | 0 | ok |
| after 13 trials: CI lower | 0.253285 | 0.253285 | 0.253285 | 6.1e-16 | ok |
| after 13 trials: CI upper | 0.612693 | 0.612693 | 0.612693 | 1.4e-15 | ok |
| after 14 trials: odds ratio | 0.45174 | 0.45174 | 0.45174 | 1.7e-16 | ok |
| after 14 trials: CI lower | 0.299702 | 0.299702 | 0.299702 | 5.0e-16 | ok |
| after 14 trials: CI upper | 0.680905 | 0.680905 | 0.680905 | 6.7e-16 | ok |
| after 15 trials: odds ratio | 0.41705 | 0.41705 | 0.41705 | 5.6e-16 | ok |
| after 15 trials: CI lower | 0.27743 | 0.27743 | 0.27743 | 3.3e-16 | ok |
| after 15 trials: CI upper | 0.626938 | 0.626938 | 0.626938 | 8.9e-16 | ok |
| after 16 trials: odds ratio | 0.464595 | 0.464595 | 0.464595 | 5.6e-17 | ok |
| after 16 trials: CI lower | 0.306753 | 0.306753 | 0.306753 | 5.0e-16 | ok |
| after 16 trials: CI upper | 0.703655 | 0.703655 | 0.703655 | 1.1e-15 | ok |

Sorted by precision, the pooled odds ratio starts at 1.06 with ISIS-4 alone and drifts down as the smaller trials are added, to
0.46 with all sixteen. A drift in one direction as precision falls is the cumulative picture of a small-study effect.
Sorted by year, the estimate was 0.39 after the thirteen trials up to 1991 and still 0.42 just before ISIS-4;
adding ISIS-4 under a random-effects model moves it only to 0.46.

R:

```r
# Cumulative forest plot: trials added from the most to the least precise. Writes fig_cumul_r.png.
library(metafor)

dat <- dat.egger2001
re <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, method = "REML",
          slab = paste(study, year))
cum <- cumul(re, order = re$vi)
png("fig_cumul_r.png", width = 8, height = 6.5, units = "in", res = 150)
forest(cum, atransf = exp, at = log(c(0.25, 0.5, 1, 2)), xlab = "Pooled odds ratio (log scale)",
       header = c("Trial added", "Odds ratio [95% CI]"))
dev.off()
```

![R: cumulative forest plot by precision](fig_cumul_r.png)

Python:

```python
# Cumulative forest plot: trials added from the most to the least precise. Writes fig_cumul_py.png.
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pandas as pd
import metadat
import metafor as mf
from metafor.plot_render import render

dat = pd.DataFrame(metadat.load("dat.egger2001"))
labels = list(dat["study"] + " " + dat["year"].astype(int).astype(str))
re = mf.rma(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], method="REML", slab=labels)
cum = mf.cumul(re, order=np.asarray(re.vi))
plot = mf.forest(cum, atransf=np.exp, at=np.log([0.25, 0.5, 1, 2]), xlab="Pooled odds ratio (log scale)",
                 header=["Trial added", "Odds ratio [95% CI]"], draw=False)
fig, ax = render(plot["trace"], figsize=(8, 6.5))
fig.set_size_inches(8, 6.5)
fig.savefig("fig_cumul_py.png", dpi=150)
```

![Python: cumulative forest plot by precision](fig_cumul_py.png)

Julia:

```julia
# Cumulative forest plot: trials added from the most to the least precise.
# Drawn with CairoMakie from the cumulative results. Writes fig_cumul_jl.png.
using Metafor
using Metadat
using DataFrames
using CairoMakie
using Printf

dat = DataFrame(Metadat.dat_egger2001())
labels = string.(dat.study, " ", dat.year)
re = rma(; measure = "OR", ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, method = "REML", slab = labels)
cum = cumul(re; order = re.vi)

k = length(cum.estimate)
added = labels[sortperm(re.vi)]
rows = k:-1:1
text = [@sprintf("%.2f [%.2f, %.2f]", exp(cum.estimate[i]), exp(cum.ci_lb[i]), exp(cum.ci_ub[i])) for i in 1:k]

fig = Figure(size = (800, 650))
ax = Axis(fig[1, 1]; xlabel = "Pooled odds ratio (log scale)", xscale = log10, xticks = [0.25, 0.5, 1, 2],
          yticks = (rows, [i == 1 ? added[i] : "+ " * added[i] for i in 1:k]), xgridvisible = false, ygridvisible = false,
          title = "Trial added", titlealign = :left)
rangebars!(ax, rows, exp.(cum.ci_lb), exp.(cum.ci_ub); direction = :x, color = :black, whiskerwidth = 8)
scatter!(ax, exp.(cum.estimate), rows; marker = :rect, color = :black, markersize = 12)
vlines!(ax, 1; color = :black, linestyle = :dot)
xlims!(ax, 0.22, 2.2)
ax2 = Axis(fig[1, 2]; yticks = (rows, text), yaxisposition = :right, yticksvisible = false, title = "Odds ratio [95% CI]", titlealign = :right)
hidexdecorations!(ax2); hidespines!(ax2); hidespines!(ax, :t, :r)
linkyaxes!(ax, ax2); ylims!(ax, 0.3, k + 0.7)
colsize!(fig.layout, 2, Fixed(1))
save(joinpath(@__DIR__, "fig_cumul_jl.png"), fig; px_per_unit = 1.5)
```

![Julia: cumulative forest plot by precision](fig_cumul_jl.png)

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 239 quantities. 239 of them agree with R to within 1e-6 in both languages. The largest difference is 1.1e-12.

All of these methods are closed-form or use the same one-dimensional REML fit, so agreement to many digits is expected. The three rows "stops with an error" and the row
"side is right" are yes or no checks coded as 1 or 0; they agree because Python and Julia stop where R stops and pick the side that R picks.

## How to read it

- **Report the option with the result.** "Egger's test was significant" is incomplete: say which model and which predictor. The same holds for the trim-and-fill estimator and side and for the type of fail-safe N.
- **Pick the predictor for a reason.** For log odds ratios the standard error is tied to the effect size by construction, which can produce asymmetry on its own; predictors based on the sample size (`ninv`, `sqrtninv`) avoid that. The test of Peters and colleagues follows this idea; `model = "lm"` with `predictor = "ninv"` is the closest version here.
- **Do not trust the limit estimate as an adjusted effect** unless the conclusions are the same across predictors. Here they are not.
- **Check the side of trim and fill.** If `k0` is zero, look at the funnel plot before concluding that nothing is missing.
- **A dominant trial changes how every tool behaves.** The rank test loses its power, the equal-effects versions of trim and fill and fail-safe N barely react, and the random-effects versions react strongly. Fit both models and look at the gap.
- **Asymmetry is not proof of suppressed trials.** Small trials can differ from large ones in patients, dose, timing or quality. For magnesium, the usual reading is that the small trials overstated the benefit, and the tools on this page flag the pattern without explaining it.

## Not yet available

Each point below was tried in the three languages for this page.

- **Julia, `regtest` with sample-size predictors.** In R and Python, a fit made from the 2x2 counts keeps the trial sizes, and `regtest(re, predictor = "ni")` works as it is. In Julia the same call stops with "No sample size information available to use this predictor"; the sizes have to be passed with `ni = dat.n1i .+ dat.n2i`, as in the snippet. With `ni` passed, the Julia results equal those of R.
- **Julia, funnel plot of a trim-and-fill fit.** `funnel_trace(tf)` draws the plot, but the filled-in trials get the same solid symbol as the observed ones, so the two cannot be told apart. R and Python draw them as open circles. The Julia figure above is therefore drawn with CairoMakie.
- **Julia, cumulative forest plot.** `forest_cumul_trace(cum)` draws the plot with the right numbers, but labels the rows "Study 16", "+ Study 14" and so on in place of the labels given with `slab`. The Julia figure above is therefore drawn with CairoMakie. R and Python show the labels.
- **Python, `funnel(..., legend=True)`.** The plot is drawn, but the legend shows unformatted expression text. The Python figure above adds its legend with matplotlib. In R and Julia `legend = TRUE` gives a readable legend (in Julia without a separate entry for filled-in trials, see above).
- **`trimfill(estimator = "Q0", side = "right")`** fails for these data in all three languages, R included. This is a property of the estimator and the data, not a missing feature.

Everything else on this page (twelve regression tests, rank test, `L0` and `R0` on both sides, four types of fail-safe N, cumulative analysis in either order) runs in all three languages.

## Credit

Inspired by the worked analyses and plot pages of the metafor project wiki (https://www.metafor-project.org/doku.php/metafor); see the wiki for the R originals. This page has no single counterpart there. The code, the figures and the text were written for this project. The data are those in `dat.egger2001` of the metadat package.
