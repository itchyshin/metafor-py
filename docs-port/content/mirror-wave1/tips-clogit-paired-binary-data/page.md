# Matched-pair binary data: conditional logistic regression in a meta-analysis

## Description

In a matched-pair design each case is paired with a control (or each person is measured twice) and a binary exposure is recorded for both members. Within a study the data reduce to four counts of pairs:
both exposed (n11), only the case exposed (n10), only the control exposed (n01) and neither (n00). Only the discordant pairs, n10 and n01, carry information about the odds ratio. Conditional on the number of discordant pairs m = n10 + n01,
n10 is binomial with probability p = OR / (1 + OR), so logit(p) is the log odds ratio. A conditional logistic regression with one stratum per pair (what `clogit` fits in R) is therefore the same as a binomial logit model for n10 out of m,
and a meta-analysis of matched-pair studies can be fitted as a binomial model with the study as a random intercept.

In metafor this is `rma.glmm` with `measure = "PLO"` (the logit of a proportion), `xi = n10` and `ni = n10 + n01`; the intercept is the pooled log odds ratio. The common-effect version
(`method = "FE"`) reproduces the pooled conditional logistic regression, which in closed form is log(sum of n10 / sum of n01). The random-effects version (`method = "ML"`) is the mixed-effects logistic regression that `lme4::glmer` fits.
This page fits both, adds a two-stage analysis for comparison, and checks them against implementations outside metafor.

The data are simulated here: 12 studies of 40 to 260 pairs each, true mean log odds ratio 0.55 and between-study standard deviation 0.8 (`make_data.R` in this folder; the study-level counts are in `tables-sim.csv` and the pair-level data in `pairs-sim.csv`).
The first three studies, for illustration of the structure:

| "study" | "n11" | "n10" | "n01" | "n00" |
|---|---|---|---|---|
| 1 | 18 | 21 | 20 | 61 |
| 2 | 19 | 30 | 24 | 47 |
| 3 | 18 | 43 | 25 | 64 |

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Read the study tables and form m = n10 + n01 for each study.
2. Fit the common-effect binomial model, which is the pooled conditional logistic regression.
3. Fit the random-effects binomial model with a study-level random intercept.
4. Fit the two-stage alternative: the logit of n10 / m and its sampling variance, then `rma` with REML.
5. Reproduce the common-effect estimate by hand, and compare with implementations outside metafor.

### R

```r
# Meta-analysis of matched-pair binary data: conditional logistic regression through rma.glmm (12 simulated studies)
library(metafor)

tab <- read.csv("tables-sim.csv")      # study, n11, n10, n01, n00: counts of pairs by (case exposed?, control exposed?)
tab$m <- tab$n10 + tab$n01             # discordant pairs: the only pairs that carry information about the odds ratio

# Given m discordant pairs, the number n10 in which only the case is exposed is binomial with
# logit(p) = log odds ratio, so the conditional analysis is a logistic model for n10 out of m ("PLO", logit of a proportion).
# (For this outcome measure rma.glmm fits a binomial logit model; its model argument is not needed.)
# Common log odds ratio: binomial model with one intercept (this is what clogit gives)
fit_fe <- rma.glmm(measure = "PLO", xi = n10, ni = m, data = tab, method = "FE")
# Random log odds ratio: the same model with a study-level random intercept (what glmer gives)
fit_re <- rma.glmm(measure = "PLO", xi = n10, ni = m, data = tab, method = "ML")
# Two-stage alternative: logit(n10 / m) with its known sampling variance, then an ordinary random-effects model
dat <- escalc(measure = "PLO", xi = n10, ni = m, data = tab)
fit_ts <- rma(yi, vi, data = dat, method = "REML")
fit_fe; fit_re

# The common-effect estimate by hand: log of (all type-10 pairs) / (all type-01 pairs)
hand <- c(est = log(sum(tab$n10) / sum(tab$n01)), se = sqrt(1 / sum(tab$n10) + 1 / sum(tab$n01)))
hand
```

R-only cross-check, using packages that exist only in R:

```r
# R-only cross-check with the packages the common R workflow uses: survival::clogit on the pair-level data, lme4::glmer on the study tables
library(survival)
library(lme4)

pairs <- read.csv("pairs-sim.csv")      # study, pair, ctrl, case (0/1 exposure of the control and of the case in each pair)
long <- data.frame(pid = rep(paste(pairs$study, pairs$pair), 2), y = rep(c(1, 0), each = nrow(pairs)), x = c(pairs$case, pairs$ctrl))
fit_clogit <- clogit(y ~ x + strata(pid), data = long)          # conditional logistic regression, one stratum per pair
coef(fit_clogit); sqrt(vcov(fit_clogit))

fit_glmer <- glmer(cbind(n10, n01) ~ 1 + (1 | study), family = binomial, data = tab, nAGQ = 7)   # needs tab from the main snippet; 7 quadrature points, as rma.glmm uses
fixef(fit_glmer); sqrt(diag(vcov(fit_glmer))); as.data.frame(VarCorr(fit_glmer))$vcov
```

### Python

```python
# Meta-analysis of matched-pair binary data: conditional logistic regression through rma_glmm (12 simulated studies)
import numpy as np
import metafor as mf

tab = np.genfromtxt("tables-sim.csv", delimiter=",", names=True)   # study, n11, n10, n01, n00: counts of pairs by (case exposed?, control exposed?)
n10, n01 = tab["n10"], tab["n01"]
m = n10 + n01                      # discordant pairs: the only pairs that carry information about the odds ratio

# Given m discordant pairs, the number n10 in which only the case is exposed is binomial with
# logit(p) = log odds ratio, so the conditional analysis is a logistic model for n10 out of m ("PLO", logit of a proportion).
# (For this outcome measure rma_glmm fits a binomial logit model; its model argument is not needed.)
# Common log odds ratio: binomial model with one intercept (this is what clogit gives)
fit_fe = mf.rma_glmm(measure="PLO", xi=n10, ni=m, method="FE")
# Random log odds ratio: the same model with a study-level random intercept (what glmer gives)
fit_re = mf.rma_glmm(measure="PLO", xi=n10, ni=m, method="ML")
# Two-stage alternative: logit(n10 / m) with its known sampling variance, then an ordinary random-effects model
dat = mf.escalc(measure="PLO", xi=n10, ni=m)
fit_ts = mf.rma_uni(dat["yi"], dat["vi"], method="REML")
print(fit_fe.beta, fit_fe.se, fit_re.beta, fit_re.se, fit_re.tau2)

# The common-effect estimate by hand: log of (all type-10 pairs) / (all type-01 pairs)
hand = (np.log(n10.sum() / n01.sum()), np.sqrt(1 / n10.sum() + 1 / n01.sum()))
print(hand)
```

Cross-check outside metafor, with statsmodels:

```python
# Cross-check outside metafor: conditional logistic regression on the pair-level data with statsmodels (the Python counterpart of survival::clogit)
import numpy as np
from statsmodels.discrete.conditional_models import ConditionalLogit

pairs = np.genfromtxt("pairs-sim.csv", delimiter=",", names=True)    # study, pair, ctrl, case (0/1 exposure of the control and of the case)
npair = len(pairs)
y = np.r_[np.ones(npair), np.zeros(npair)]                           # first member of each pair is the case
x = np.r_[pairs["case"], pairs["ctrl"]].reshape(-1, 1)
groups = np.r_[np.arange(npair), np.arange(npair)]                   # one stratum per pair
fit_cl = ConditionalLogit(y, x, groups=groups).fit(method="newton", tol=1e-12, disp=False)
print(fit_cl.params, fit_cl.bse)
```

### Julia

```julia
# Meta-analysis of matched-pair binary data: conditional logistic regression through rma_glmm (12 simulated studies)
using Metafor, DelimitedFiles

raw, hdr = readdlm("tables-sim.csv", ','; header = true)        # study, n11, n10, n01, n00: counts of pairs by (case exposed?, control exposed?)
col(nm) = Float64.(raw[:, findfirst(==(nm), vec(hdr))])
n10, n01 = col("n10"), col("n01")
m = n10 .+ n01                      # discordant pairs: the only pairs that carry information about the odds ratio

# Given m discordant pairs, the number n10 in which only the case is exposed is binomial with
# logit(p) = log odds ratio, so the conditional analysis is a logistic model for n10 out of m ("PLO", logit of a proportion).
# (For this outcome measure rma_glmm fits a binomial logit model; its model argument is not needed.)
# Common log odds ratio: binomial model with one intercept (this is what clogit gives)
fit_fe = rma_glmm(measure = "PLO", xi = n10, ni = m, method = "FE")
# Random log odds ratio: the same model with a study-level random intercept (what glmer gives)
fit_re = rma_glmm(measure = "PLO", xi = n10, ni = m, method = "ML")
# Two-stage alternative: logit(n10 / m) with its known sampling variance, then an ordinary random-effects model
dat = escalc("PLO"; xi = n10, ni = m)
fit_ts = rma_uni(dat.yi, dat.vi; method = "REML")
println(fit_fe.beta, " ", fit_fe.se, " ", fit_re.beta, " ", fit_re.se, " ", fit_re.tau2)

# The common-effect estimate by hand: log of (all type-10 pairs) / (all type-01 pairs)
hand = (log(sum(n10) / sum(n01)), sqrt(1 / sum(n10) + 1 / sum(n01)))
println(hand)
```

These snippets run on their own once the packages are installed and the files in this folder are in the working directory. The scripts that produced the saved results
(`clogit.R`, `clogit.py`, `clogit.jl`) run these snippets and additionally write the numbers to a results file.

## Results

The pooled odds ratio under the random-effects model is 1.65 (95% interval 1.12 to 2.43); the common-effect log odds ratio is 0.482 (standard error 0.089), and the estimated among-study variance is 0.337.
Allowing the odds ratio to vary between studies roughly doubles the standard error (0.089 to 0.198), because the simulated studies differ substantially.

### Common log odds ratio (rma.glmm, method FE)

| Common log odds ratio (rma.glmm, method FE) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Log odds ratio (estimate) | 0.481692 | 0.481692 | 0.481692 | 3.9e-16 | ok |
| Standard error | 0.0894902 | 0.0894902 | 0.0894902 | 5.6e-17 | ok |
| z value | 5.38263 | 5.38263 | 5.38263 | 9.8e-15 | ok |
| p value | 7.3406e-08 | 7.3406e-08 | 7.3406e-08 | 2.1e-21 | ok |
| CI lower | 0.306295 | 0.306295 | 0.306295 | 1.3e-15 | ok |
| CI upper | 0.65709 | 0.65709 | 0.65709 | 2.2e-16 | ok |
| Log-likelihood | -46.8841 | -46.8841 | -46.8841 | 1.4e-13 | ok |

### Random log odds ratio (rma.glmm, ML, random study intercept)

| Random log odds ratio (rma.glmm, ML, random study intercept) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Log odds ratio (estimate) | 0.501092 | 0.501092 | 0.501092 | 3.2e-10 | ok |
| Standard error | 0.197579 | 0.197579 | 0.197579 | 1.8e-09 | ok |
| z value | 2.53616 | 2.53616 | 2.53616 | 2.5e-08 | ok |
| p value | 0.0112076 | 0.0112076 | 0.0112076 | 7.9e-10 | ok |
| CI lower | 0.113844 | 0.113844 | 0.113844 | 3.8e-09 | ok |
| CI upper | 0.88834 | 0.88834 | 0.88834 | 3.3e-09 | ok |
| Among-study variance (tau^2) | 0.337326 | 0.337326 | 0.337326 | 1.2e-08 | ok |
| Log-likelihood | -25.4851 | -25.4851 | -25.4851 | 8.9e-08 | ok |

### Two-stage random-effects model on the logit of n10 / m (REML)

| Two-stage random-effects model on the logit of n10 / m (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Log odds ratio (estimate) | 0.494372 | 0.494372 | 0.494372 | 2.8e-16 | ok |
| Standard error | 0.198184 | 0.198184 | 0.198184 | 4.7e-16 | ok |
| z value | 2.49451 | 2.49451 | 2.49451 | 1.8e-15 | ok |
| p value | 0.012613 | 0.012613 | 0.012613 | 5.6e-17 | ok |
| CI lower | 0.105939 | 0.105939 | 0.105939 | 1.4e-15 | ok |
| CI upper | 0.882805 | 0.882805 | 0.882805 | 1.4e-15 | ok |
| Among-study variance (tau^2) | 0.333406 | 0.333406 | 0.333406 | 3.9e-16 | ok |

The two-stage estimate is close to the binomial mixed model but not identical: it treats the logit of n10 / m and its variance 1 / n10 + 1 / n01 as known quantities, while the binomial model works with the exact likelihood.

### Common-effect estimate by hand

| Common-effect estimate by hand | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| log(sum n10 / sum n01) | 0.481692 | 0.481692 | 0.481692 | 2.8e-16 | ok |
| Standard error | 0.0894908 | 0.0894908 | 0.0894908 | 2.8e-17 | ok |

### Against implementations outside metafor

These rows are not part of the three-language agreement count above. The common-effect analysis (all estimates should coincide; the standard error of `rma.glmm` comes from a numerical Hessian, the one from the closed form is exact):

| Implementation | Log odds ratio | Standard error |
|---|---|---|
| rma.glmm FE, R | 0.481692 | 0.0894902 |
| rma.glmm FE, Python | 0.481692 | 0.0894902 |
| rma_glmm FE, Julia | 0.481692 | 0.0894902 |
| survival::clogit on the pairs, R | 0.481692 | 0.0894908 |
| statsmodels ConditionalLogit on the pairs, Python | 0.481692 | 0.0894908 |

The random-effects analysis (`glmer` is given the same number of quadrature points as `rma.glmm` uses; the log-likelihoods are not compared because the two programs drop different constants):

| Implementation | Log odds ratio | Standard error | tau^2 |
|---|---|---|---|
| rma.glmm ML, R | 0.501092 | 0.197579 | 0.337326 |
| rma_glmm ML, Python | 0.501092 | 0.197579 | 0.337326 |
| rma_glmm ML, Julia | 0.501092 | 0.197579 | 0.337326 |
| lme4::glmer, 7 quadrature points, R | 0.501092 | 0.197579 | 0.337326 |

Largest difference from the first row: common effect 3.6e-10 in the estimate and 5.8e-07 in the standard error; random effects 3.2e-10 in the estimate, 1.8e-09 in the standard error and 1.2e-08 in tau^2.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 24 quantities. The largest absolute difference from R in any of them is 8.9e-08; no quantity differs by more than 1e-6.
The tolerance used for the check column is 1e-6. The random-effects model is fitted by a numerical optimiser and numerical integration, so tau^2, the standard error and the likelihood agree less tightly than closed-form quantities.
Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **Why only discordant pairs matter.** A pair in which both members are exposed (or neither) has the same conditional likelihood whatever the odds ratio is, so it drops out of the conditional analysis. Studies with few discordant pairs get little weight.
- **Common versus random effect.** The common-effect fit answers "what single odds ratio fits all studies best"; its interval is only valid if the studies share one odds ratio. With the simulated heterogeneity, the random-effects interval is the one to report.
- **Two-stage versus one-stage.** When some studies have very few discordant pairs, the two-stage approach (which relies on large-sample variances) is less trustworthy than the binomial model, and a study with n10 = 0 or n01 = 0 would need a continuity correction in the two-stage approach but not in the binomial model.
- **Different software.** `clogit` and `ConditionalLogit` work on the pair-level data; `rma.glmm` works on the 2 x 2 summary of discordant pairs. They give the same common-effect estimate because they maximise the same conditional likelihood.

## Not yet available

- The metafor `rma.glmm` for Python and Julia is a partial copy of the R function: it fits the measure used here (PLO), but several other measures and options are not matched to R at 1e-4 in the existing test suite (for example the incidence rate ratio with random effects, and `cor = TRUE`); nothing used on this page is affected, as the table shows.
- `survival::clogit` and `lme4::glmer` are R packages and are used only as R-side cross-checks. For Python the statsmodels conditional logit stands in for `clogit`; no mixed-model counterpart of `glmer` is run for Python or Julia here, so the random-effects numbers there are checked against R only.

## Source

Inspired by the page "Conditional logistic regression for paired binary data" on the metafor project website (https://www.metafor-project.org/doku.php/tips:clogit_paired_binary_data); see the original for the R version. This page is written independently, with its own text, code and simulated data.
