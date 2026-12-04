# Matched-pair binary data: conditional logistic regression in a meta-analysis

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Matched-pair binary data: conditional logistic regression in a meta-analysis</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:clogit_paired_binary_data).

Checked against R <code>metafor</code> 5.3-4: 24 values, largest difference 6.9e-08. [Details](../r-check/notes/clogit-paired-binary-data.md)

## Description

In a matched-pair design each case is paired with a control (or each person is measured twice) and a binary exposure is recorded for both members. Within a study the data reduce to four counts of pairs: both exposed (n11), only the case exposed (n10), only the control exposed (n01) and neither (n00). Only the discordant pairs, n10 and n01, carry information about the odds ratio. Conditional on the number of discordant pairs m = n10 + n01, n10 is binomial with probability p = OR / (1 + OR), so logit(p) is the log odds ratio.

In <code>metafor</code> this is `rma.glmm` with `measure = "PLO"` (the logit of a proportion), `xi = n10` and `ni = n10 + n01`; the intercept is the pooled log odds ratio. The common-effect version
(`method = "FE"`) reproduces the pooled conditional logistic regression, which in closed form is log(sum of n10 / sum of n01). The random-effects version (`method = "ML"`) is the mixed-effects logistic regression that `lme4::glmer` fits.
This page fits both, adds a two-stage analysis for comparison, and checks them against implementations outside <code>metafor</code>.

## Code

1. Read the study tables and form m = n10 + n01 for each study.
2. Fit the common-effect binomial model, which is the pooled conditional logistic regression.
3. Fit the random-effects binomial model with a study-level random intercept.
4. Fit the two-stage alternative: the logit of n10 / m and its sampling variance, then `rma` with REML.
5. Reproduce the common-effect estimate by hand, and compare with implementations outside <code>metafor</code>.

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

Cross-check outside <code>metafor</code>, with statsmodels:

These snippets run on their own from a clone of the repository (see Getting started) and the files in this folder are in the working directory.

## Output

What the code above prints:

```text
[0.48169247] [0.0894902] [0.50109197] [0.19757904] 0.3373261526559922
(np.float64(0.4816924734960487), np.float64(0.08949077620090307))
```

## Results

The pooled odds ratio under the random-effects model is 1.65 (95% interval 1.12 to 2.43); the common-effect log odds ratio is 0.482 (standard error 0.089), and the estimated among-study variance is 0.337.
Allowing the odds ratio to vary between studies roughly doubles the standard error (0.089 to 0.198), because the simulated studies differ substantially.

### Common log odds ratio (rma.glmm, method FE)

| Common log odds ratio (rma.glmm, method FE) | Python |
|---|---|
| Log odds ratio (estimate) | 0.481692 |
| Standard error | 0.0894902 |
| z value | 5.38263 |
| p value | 7.3406e-08 |
| CI lower | 0.306295 |
| CI upper | 0.65709 |
| Log-likelihood | -46.8841 |

### Random log odds ratio (rma.glmm, ML, random study intercept)

| Random log odds ratio (rma.glmm, ML, random study intercept) | Python |
|---|---|
| Log odds ratio (estimate) | 0.501092 |
| Standard error | 0.197579 |
| z value | 2.53616 |
| p value | 0.0112076 |
| CI lower | 0.113844 |
| CI upper | 0.88834 |
| Among-study variance (tau^2) | 0.337326 |
| Log-likelihood | -25.4851 |

### Two-stage random-effects model on the logit of n10 / m (REML)

| Two-stage random-effects model on the logit of n10 / m (REML) | Python |
|---|---|
| Log odds ratio (estimate) | 0.494372 |
| Standard error | 0.198184 |
| z value | 2.49451 |
| p value | 0.012613 |
| CI lower | 0.105939 |
| CI upper | 0.882805 |
| Among-study variance (tau^2) | 0.333406 |

The two-stage estimate is close to the binomial mixed model but not identical: it treats the logit of n10 / m and its variance 1 / n10 + 1 / n01 as known quantities, while the binomial model works with the exact likelihood.

### Against implementations outside <code>metafor</code>

These rows are not part of the agreement count above. The common-effect analysis (all estimates should coincide; the standard error of `rma.glmm` comes from a numerical Hessian, the one from the closed form is exact):

| Implementation | Log odds ratio | Standard error |
|---|---|---|
| rma.glmm FE, R | 0.481692 | 0.0894902 |
| rma.glmm FE, Python | 0.481692 | 0.0894902 |
| survival::clogit on the pairs, R | 0.481692 | 0.0894908 |
| statsmodels ConditionalLogit on the pairs, Python | 0.481692 | 0.0894908 |

The random-effects analysis (`glmer` is given the same number of quadrature points as `rma.glmm` uses; the log-likelihoods are not compared because the two programs drop different constants):

| Implementation | Log odds ratio | Standard error | tau^2 |
|---|---|---|---|
| rma.glmm ML, R | 0.501092 | 0.197579 | 0.337326 |
| rma_glmm ML, Python | 0.501092 | 0.197579 | 0.337326 |
| lme4::glmer, 7 quadrature points, R | 0.501092 | 0.197579 | 0.337326 |

Largest difference from the first row: common effect 3.6e-10 in the estimate and 5.8e-07 in the standard error; random effects 3.2e-10 in the estimate, 1.8e-09 in the standard error and 1.2e-08 in tau^2.

## How to read this

A pair in which both members are exposed (or neither) has the same conditional likelihood whatever the odds ratio is, so it drops out of the conditional analysis. Studies with few discordant pairs get little weight. The common-effect fit answers "what single odds ratio fits all studies best"; its interval is only valid if the studies share one odds ratio. With the simulated heterogeneity, the random-effects interval is the one to report. When some studies have very few discordant pairs, the two-stage approach (which relies on large-sample variances) is less trustworthy than the binomial model, and a study with n10 = 0 or n01 = 0 would need a continuity correction in the two-stage approach but not in the binomial model. `clogit` and `ConditionalLogit` work on the pair-level data; `rma.glmm` works on the 2 x 2 summary of discordant pairs.


## Not yet available

- The <code>metafor</code> `rma.glmm` for Python is a partial copy of the R function: it fits the measure used here (PLO), but several other measures and options are not matched to R at 1e-4 in the existing test suite (for example the incidence rate ratio with random effects, and `cor = TRUE`); nothing used on this page is affected, as the table shows.

## Source

Inspired by the page "Conditional logistic regression for paired binary data" on the <code>metafor</code> project website (https://www.metafor-project.org/doku.php/tips:clogit_paired_binary_data); see the original for the R version. This page is written independently, with its own text, code and simulated data.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
