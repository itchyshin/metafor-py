# Several treatments against one control: correlated effects and a block-diagonal covariance matrix

## Description

Some trials compare more than one treatment with the same control group. The two treatment-versus-control effects from such a trial are not independent,
because they share the control arm and its sampling error. Treating them as independent double-counts the control group and understates the standard error of the pooled
effect. Gleser and Olkin (2009) describe the remedy: write down the covariance between the shared-control effects, assemble a full sampling variance-covariance matrix
that is block-diagonal across trials, and fit a model that uses the whole matrix. This page does that with `escalc`, `bldiag` and `rma.mv` for four effect measures:
the risk difference (`RD`), the log risk ratio (`RR`), the log odds ratio (`OR`) and the arcsine difference (`AS`).

The data are eight treatment-versus-control contrasts from six invented trials (events and group sizes; typed into the scripts, not taken from any publication). Trials 1 to 4
each compare one treatment (A or B) with a control. In trials 5 and 6 both treatments are compared with the same control arm, so each contributes two correlated rows.

For two contrasts `treatment minus control` that share a control arm with `ci` events among `n2i` participants, the covariance between the two effects is the sampling variance of the
control term alone:

| Measure | Covariance between the two effects |
|---|---|
| `RD` | `ci (n2i - ci) / n2i^3` |
| `RR` | `1 / ci - 1 / n2i` |
| `OR` | `1 / ci + 1 / (n2i - ci)` |
| `AS` | `1 / (4 n2i)` |

(These come from the usual large-sample variance formulas of each measure, applied to the control group only.) The covariance matrix `V` is built with one small matrix per trial
and `bldiag`. Three models are then fitted with `rma.mv`: a common-effect model (fixed effects, intercept only), a fixed-effects model with a treatment indicator (so the
second coefficient is B minus A), and a random-effects model with one random intercept per trial.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Put the eight contrasts in a table, with the trial number, the treatment label and the event counts and sizes.
2. For each measure, compute `yi` and `vi` for every row with `escalc`.
3. Build the matrix `V`: the variances on the diagonal, the shared-control covariance between the two rows of trials 5 and 6, then `bldiag` over the six trials.
4. Fit the common-effect model, the model with a treatment indicator, and the model with a random trial effect, each with `V` as the sampling covariance matrix.
5. Compare R, Python and Julia.

### R

```r
# Trials with two treatments and one shared control: correlated effect sizes and a block-diagonal covariance matrix
library(metafor)

# Invented trials. Each row is one treatment-versus-control contrast: events and group sizes in the
# treatment arm (ai, n1i) and in the control arm (ci, n2i). Trials 5 and 6 compare A and B with the SAME control arm.
dat <- data.frame(study = c(1, 2, 3, 4, 5, 5, 6, 6),
                  trt   = c("A", "A", "B", "B", "A", "B", "A", "B"),
                  ai  = c(20, 33, 12, 36, 28, 22, 17, 15),
                  n1i = c(100, 150, 80, 200, 120, 120, 90, 90),
                  ci  = c(30, 45, 22, 58, 40, 40, 27, 27),
                  n2i = c(100, 150, 80, 200, 120, 120, 90, 90))

# Covariance between two contrasts of one trial: it is the sampling variance of the shared control term
cov_shared <- function(measure, ci, n2i) switch(measure,
  RD = ci * (n2i - ci) / n2i^3,        # risk difference
  RR = 1 / ci - 1 / n2i,               # log risk ratio
  OR = 1 / ci + 1 / (n2i - ci),        # log odds ratio
  AS = 1 / (4 * n2i))                  # arcsine difference

fits <- list(); Vs <- list()
for (m in c("RD", "RR", "OR", "AS")) {
  es <- escalc(measure = m, ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat)
  # One small matrix per trial, then bldiag() puts them on the diagonal of the full matrix
  blocks <- lapply(split(es, es$study), function(d) {
    V <- diag(d$vi, nrow = nrow(d))
    if (nrow(d) == 2) V[1, 2] <- V[2, 1] <- cov_shared(m, d$ci[1], d$n2i[1])
    V
  })
  V <- bldiag(blocks)
  Vs[[m]] <- V
  fits[[m]] <- list(
    common = rma.mv(yi, V, data = es, method = "FE"),                          # one effect for both treatments
    bytrt  = rma.mv(yi, V, mods = ~ trt, data = es, method = "FE"),            # A, and B minus A
    random = rma.mv(yi, V, random = ~ 1 | study, data = es, method = "REML"))  # random trial effect on top
}
fits$OR$common
```

### Python

```python
# Trials with two treatments and one shared control: correlated effect sizes and a block-diagonal covariance matrix
import numpy as np
import pandas as pd
import metafor as mf

# Invented trials. Each row is one treatment-versus-control contrast: events and group sizes in the
# treatment arm (ai, n1i) and in the control arm (ci, n2i). Trials 5 and 6 compare A and B with the SAME control arm.
dat = pd.DataFrame(dict(study=[1, 2, 3, 4, 5, 5, 6, 6],
                        trt=["A", "A", "B", "B", "A", "B", "A", "B"],
                        ai=[20, 33, 12, 36, 28, 22, 17, 15],
                        n1i=[100, 150, 80, 200, 120, 120, 90, 90],
                        ci=[30, 45, 22, 58, 40, 40, 27, 27],
                        n2i=[100, 150, 80, 200, 120, 120, 90, 90]))

# Covariance between two contrasts of one trial: it is the sampling variance of the shared control term
def cov_shared(measure, ci, n2i):
    return {"RD": ci * (n2i - ci) / n2i**3,     # risk difference
            "RR": 1 / ci - 1 / n2i,             # log risk ratio
            "OR": 1 / ci + 1 / (n2i - ci),      # log odds ratio
            "AS": 1 / (4 * n2i)}[measure]       # arcsine difference

isB = (dat["trt"] == "B").astype(float).to_numpy()
fits, Vs = {}, {}
for m in ["RD", "RR", "OR", "AS"]:
    es = mf.escalc(m, ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
    # One small matrix per trial, then bldiag() puts them on the diagonal of the full matrix
    blocks = []
    for s in np.unique(dat["study"]):
        ix = np.where(dat["study"].to_numpy() == s)[0]
        V = np.diag(np.asarray(es["vi"], dtype=float)[ix])
        if len(ix) == 2:
            V[0, 1] = V[1, 0] = cov_shared(m, dat["ci"].iloc[ix[0]], dat["n2i"].iloc[ix[0]])
        blocks.append(V)
    V = mf.bldiag(blocks)
    Vs[m] = np.asarray(V)
    fits[m] = dict(
        common=mf.rma_mv(es["yi"], V, data=es, method="FE"),                                # one effect for both treatments
        bytrt=mf.rma_mv(es["yi"], V, mods=isB, data=es, method="FE"),                       # A, and B minus A
        random=mf.rma_mv(es["yi"], V, random=["~ 1 | study"], data=es, method="REML"))     # random trial effect on top
print(fits["OR"]["common"])
```

### Julia

```julia
# Trials with two treatments and one shared control: correlated effect sizes and a block-diagonal covariance matrix
using Metafor, DataFrames, LinearAlgebra

# Invented trials. Each row is one treatment-versus-control contrast: events and group sizes in the
# treatment arm (ai, n1i) and in the control arm (ci, n2i). Trials 5 and 6 compare A and B with the SAME control arm.
dat = DataFrame(study = [1, 2, 3, 4, 5, 5, 6, 6],
                trt = ["A", "A", "B", "B", "A", "B", "A", "B"],
                ai = [20, 33, 12, 36, 28, 22, 17, 15],
                n1i = [100, 150, 80, 200, 120, 120, 90, 90],
                ci = [30, 45, 22, 58, 40, 40, 27, 27],
                n2i = [100, 150, 80, 200, 120, 120, 90, 90])

# Covariance between two contrasts of one trial: it is the sampling variance of the shared control term
cov_shared(m, ci, n2i) = m == "RD" ? ci * (n2i - ci) / n2i^3 :     # risk difference
                         m == "RR" ? 1 / ci - 1 / n2i :            # log risk ratio
                         m == "OR" ? 1 / ci + 1 / (n2i - ci) :     # log odds ratio
                                     1 / (4 * n2i)                 # arcsine difference

isB = Float64.(dat.trt .== "B")
fits = Dict{String,Any}(); Vs = Dict{String,Any}()
for m in ["RD", "RR", "OR", "AS"]
    es = escalc(m; ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, data = dat)
    # One small matrix per trial, then bldiag() puts them on the diagonal of the full matrix
    blocks = Matrix{Float64}[]
    for s in unique(dat.study)
        ix = findall(dat.study .== s)
        V = Matrix(Diagonal(Float64.(es.vi[ix])))
        if length(ix) == 2
            V[1, 2] = V[2, 1] = cov_shared(m, dat.ci[ix[1]], dat.n2i[ix[1]])
        end
        push!(blocks, V)
    end
    V = bldiag(blocks...)
    Vs[m] = V
    fits[m] = Dict("common" => rma_mv(es.yi, V; data = es, method = "FE"),                            # one effect for both treatments
                   "bytrt" => rma_mv(es.yi, V; mods = isB, data = es, method = "FE"),                 # A, and B minus A
                   "random" => rma_mv(es.yi, V; random = ["~ 1 | study"], data = es, method = "REML"))  # random trial effect on top
end
println(fits["OR"]["common"])
```

The scripts that produced the saved results (`gleser2009.R`, `.py`, `.jl`) run these snippets and additionally write the numbers to `results_*.json`.

## Results

R 5.3-4 values:

| Measure | Common effect (standard error) | B minus A (p value) | Random-trial sigma2 |
|---|---|---|---|
| RD, risk difference | -0.1100 (0.0214) | -0.0333 (0.283) | 0.0000 |
| RR, log risk ratio | -0.4473 (0.0878) | -0.1804 (0.226) | 0.0000 |
| OR, log odds ratio | -0.5963 (0.1166) | -0.2205 (0.243) | 0.0000 |
| AS, arcsine difference | -0.1282 (0.0248) | -0.0428 (0.262) | 0.0000 |

The covariance between the two contrasts of trial 5 on the log odds ratio scale is 0.03750.

### RD: risk difference

| RD: risk difference | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.0264518 | 0.0264518 | 0.0264518 | 2.8e-17 | ok |
| sum of all elements of V | 0.0348221 | 0.0348221 | 0.0348221 | 6.9e-18 | ok |
| V[5,6] (trial 5, shared control) | 0.00185185 | 0.00185185 | 0.00185185 | 2.0e-18 | ok |
| V[7,8] (trial 6, shared control) | 0.00233333 | 0.00233333 | 0.00233333 | 3.5e-18 | ok |
| Common effect: estimate | -0.110019 | -0.110019 | -0.110019 | 4.4e-16 | ok |
| Common effect: standard error | 0.0213826 | 0.0213826 | 0.0213826 | 2.4e-17 | ok |
| Common effect: p value | 2.67169e-07 | 2.67169e-07 | 2.67169e-07 | 1.0e-21 | ok |
| Common effect: QE (7 df) | 1.66996 | 1.66996 | 1.66996 | 6.7e-16 | ok |
| Common effect: log-likelihood | 15.2057 | 15.2057 | 15.2057 | 1.8e-14 | ok |
| By treatment: Treatment A effect | -0.0918552 | -0.0918552 | -0.0918552 | 5.6e-17 | ok |
| By treatment: Treatment A effect, standard error | 0.0272678 | 0.0272678 | 0.0272678 | 2.1e-17 | ok |
| By treatment: B minus A | -0.0333142 | -0.0333142 | -0.0333142 | 6.9e-17 | ok |
| By treatment: B minus A, standard error | 0.0310348 | 0.0310348 | 0.0310348 | 6.9e-18 | ok |
| By treatment: p value of B minus A | 0.283072 | 0.283072 | 0.283072 | 5.6e-16 | ok |
| By treatment: QM (B minus A) | 1.15228 | 1.15228 | 1.15228 | 8.9e-16 | ok |
| Random trial effect: estimate | -0.110019 | -0.110019 | -0.110019 | 4.3e-16 | ok |
| Random trial effect: standard error | 0.0213826 | 0.0213826 | 0.0213826 | 1.5e-16 | ok |
| Random trial effect: sigma2 | 1.53042e-12 | 1.53039e-12 | 1.5304e-12 | 2.5e-17 | ok |
| Random trial effect: log-likelihood | 13.3192 | 13.3192 | 13.3192 | 2.0e-14 | ok |

### RR: log risk ratio

| RR: log risk ratio | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.494288 | 0.494288 | 0.494288 | 2.8e-16 | ok |
| sum of all elements of V | 0.579473 | 0.579473 | 0.579473 | 1.1e-16 | ok |
| V[5,6] (trial 5, shared control) | 0.0166667 | 0.0166667 | 0.0166667 | 3.1e-17 | ok |
| V[7,8] (trial 6, shared control) | 0.0259259 | 0.0259259 | 0.0259259 | 2.1e-17 | ok |
| Common effect: estimate | -0.447274 | -0.447274 | -0.447274 | 1.1e-16 | ok |
| Common effect: standard error | 0.0878008 | 0.0878008 | 0.0878008 | 4.2e-17 | ok |
| Common effect: p value | 3.50242e-07 | 3.50242e-07 | 3.50242e-07 | 4.2e-21 | ok |
| Common effect: QE (7 df) | 1.93703 | 1.93703 | 1.93703 | 3.8e-15 | ok |
| Common effect: log-likelihood | 3.19026 | 3.19026 | 3.19026 | 1.3e-15 | ok |
| By treatment: Treatment A effect | -0.363485 | -0.363485 | -0.363485 | 2.2e-16 | ok |
| By treatment: Treatment A effect, standard error | 0.11176 | 0.11176 | 0.11176 | 2.8e-16 | ok |
| By treatment: B minus A | -0.180435 | -0.180435 | -0.180435 | 1.4e-16 | ok |
| By treatment: B minus A, standard error | 0.148906 | 0.148906 | 0.148906 | 3.3e-16 | ok |
| By treatment: p value of B minus A | 0.225612 | 0.225612 | 0.225612 | 3.6e-16 | ok |
| By treatment: QM (B minus A) | 1.46832 | 1.46832 | 1.46832 | 3.6e-15 | ok |
| Random trial effect: estimate | -0.447274 | -0.447274 | -0.447274 | 3.3e-16 | ok |
| Random trial effect: standard error | 0.0878008 | 0.0878008 | 0.0878008 | 2.8e-17 | ok |
| Random trial effect: sigma2 | 6.26843e-12 | 6.26844e-12 | 6.26844e-12 | 9.6e-18 | ok |
| Random trial effect: log-likelihood | 2.71624 | 2.71624 | 2.71624 | 1.3e-15 | ok |

### OR: log odds ratio

| OR: log odds ratio | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.835194 | 0.835194 | 0.835194 | 4.4e-16 | ok |
| sum of all elements of V | 1.01601 | 1.01601 | 1.01601 | 4.4e-16 | ok |
| V[5,6] (trial 5, shared control) | 0.0375 | 0.0375 | 0.0375 | 6.9e-18 | ok |
| V[7,8] (trial 6, shared control) | 0.0529101 | 0.0529101 | 0.0529101 | 6.9e-18 | ok |
| Common effect: estimate | -0.59626 | -0.59626 | -0.59626 | 2.2e-16 | ok |
| Common effect: standard error | 0.11659 | 0.11659 | 0.11659 | 2.8e-17 | ok |
| Common effect: p value | 3.15162e-07 | 3.15162e-07 | 3.15162e-07 | 2.9e-21 | ok |
| Common effect: QE (7 df) | 1.8293 | 1.8293 | 1.8293 | 4.9e-15 | ok |
| Common effect: log-likelihood | 1.1612 | 1.1612 | 1.1612 | 4.4e-16 | ok |
| By treatment: Treatment A effect | -0.48866 | -0.48866 | -0.48866 | 5.0e-16 | ok |
| By treatment: Treatment A effect, standard error | 0.148612 | 0.148612 | 0.148612 | 4.4e-16 | ok |
| By treatment: B minus A | -0.220541 | -0.220541 | -0.220541 | 1.7e-16 | ok |
| By treatment: B minus A, standard error | 0.188882 | 0.188882 | 0.188882 | 8.3e-17 | ok |
| By treatment: p value of B minus A | 0.242962 | 0.242962 | 0.242962 | 6.4e-16 | ok |
| By treatment: QM (B minus A) | 1.36332 | 1.36332 | 1.36332 | 3.6e-15 | ok |
| Random trial effect: estimate | -0.59626 | -0.59626 | -0.59626 | 3.3e-16 | ok |
| Random trial effect: standard error | 0.11659 | 0.11659 | 0.11659 | 3.1e-16 | ok |
| Random trial effect: sigma2 | 4.23767e-12 | 4.23766e-12 | 4.23764e-12 | 2.9e-17 | ok |
| Random trial effect: log-likelihood | 0.97077 | 0.97077 | 0.97077 | 0 | ok |

### AS: arcsine difference

| AS: arcsine difference | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| trace of V (sum of the 8 variances) | 0.0365278 | 0.0365278 | 0.0365278 | 2.1e-17 | ok |
| sum of all elements of V | 0.04625 | 0.04625 | 0.04625 | 0 | ok |
| V[5,6] (trial 5, shared control) | 0.00208333 | 0.00208333 | 0.00208333 | 3.5e-18 | ok |
| V[7,8] (trial 6, shared control) | 0.00277778 | 0.00277778 | 0.00277778 | 2.2e-18 | ok |
| Common effect: estimate | -0.128224 | -0.128224 | -0.128224 | 1.9e-16 | ok |
| Common effect: standard error | 0.0248452 | 0.0248452 | 0.0248452 | 3.8e-17 | ok |
| Common effect: p value | 2.45724e-07 | 2.45724e-07 | 2.45724e-07 | 2.1e-21 | ok |
| Common effect: QE (7 df) | 1.73802 | 1.73802 | 1.73802 | 3.1e-15 | ok |
| Common effect: log-likelihood | 13.7751 | 13.7751 | 13.7751 | 3.7e-14 | ok |
| By treatment: Treatment A effect | -0.106012 | -0.106012 | -0.106012 | 3.7e-16 | ok |
| By treatment: Treatment A effect, standard error | 0.0317821 | 0.0317821 | 0.0317821 | 1.4e-17 | ok |
| By treatment: B minus A | -0.042839 | -0.042839 | -0.042839 | 1.1e-16 | ok |
| By treatment: B minus A, standard error | 0.0382235 | 0.0382235 | 0.0382235 | 2.1e-17 | ok |
| By treatment: p value of B minus A | 0.262395 | 0.262395 | 0.262395 | 9.4e-16 | ok |
| By treatment: QM (B minus A) | 1.25608 | 1.25608 | 1.25608 | 6.2e-15 | ok |
| Random trial effect: estimate | -0.128224 | -0.128224 | -0.128224 | 1.4e-16 | ok |
| Random trial effect: standard error | 0.0248452 | 0.0248452 | 0.0248452 | 2.4e-17 | ok |
| Random trial effect: sigma2 | 2.53031e-12 | 2.53032e-12 | 2.53031e-12 | 1.2e-17 | ok |
| Random trial effect: log-likelihood | 12.0387 | 12.0387 | 12.0387 | 1.6e-14 | ok |

### Figure

The eight log odds ratios with 95% intervals (red: treatment A, blue: treatment B; the dashed line is the common-effect estimate). Rows from trials 5 and 6 share a control group.

**R**

![Log odds ratios of the eight contrasts, R](fig_gleser2009_R.png)

**Python**

![Log odds ratios of the eight contrasts, Python](fig_gleser2009_Python.png)

**Julia**

![Log odds ratios of the eight contrasts, Julia](fig_gleser2009_Julia.png)

## Compared with R

The tables above compare 76 quantities. The largest absolute difference from R in any of them is 3.7e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The matrix `V` is a closed-form calculation; the fixed-effects models are weighted least squares in closed form, so these agree to rounding error.
The random-effects model has one variance component estimated numerically, and its agreement is the entry for sigma2 and the log-likelihood.

## How to read it

- **Why the covariance matters.** The covariance for trial 5 on the log odds ratio scale is 0.0375, against variances of about 0.104 on average. Ignoring it would treat the shared control group as if it had been counted twice.
- **Common effect.** On the log odds ratio scale the pooled effect is -0.596 (standard error 0.117), a risk of the event lower in treated groups. The same direction and similar significance appear on the other three scales; the numbers differ because the scales differ.
- **A versus B.** B minus A is -0.221 on the log odds ratio scale with p = 0.243. With six trials, only two of which have both treatments, there is little power to separate A from B, so a large p value is not evidence that they are equal.
- **Random trial effect.** The between-trial variance on the log odds ratio scale is 0.0000; it is estimated as zero on all four scales here, so the random-effects results equal the common-effect results; with only six trials a zero estimate says little about true heterogeneity.
- **Not yet available.** Nothing needed for this page was missing: every call used here works in all three languages. In metafor itself the covariance formulas are not built in for `escalc`; the user supplies them, as done here.

Inspired by the multiple-treatment-study analysis in Gleser and Olkin (2009), as described on the metafor project site (https://www.metafor-project.org/doku.php/analyses:gleser2009); see the original for the R version. The data, code, text and figures on this page were written for this project.
