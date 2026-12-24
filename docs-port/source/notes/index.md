# Tips and notes

## Description

The tips are short notes on single questions that come up when fitting meta-analytic models: how to prepare data, how one function relates to another, how to read a coefficient, what to do
when a fit does not converge. This page is the index. Each note is written for R <code>metafor</code> 5.3-4 and <code>metafor</code> for Python, with the two outputs side by side where a number is involved.
This index runs no code and shows no numbers, so there is nothing to compare across the languages here.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## How to use the index

1. Find the group that matches your question (the groups are by topic, not by difficulty).
2. Open the note; each one states the data it uses, the call in each language and the agreement of the two outputs.
3. For general help (documentation, version checks, how to ask) see the page on documentation and help; for short answers to common questions see the frequently asked questions.

## The notes (30)

### Preparing data

- [Assembling data for a meta-analysis of log odds ratios](assembling-data-or.md): how to lay out two-by-two counts, compute the effect sizes and check them before fitting.
- [Assembling data for a meta-analysis of standardized mean differences](assembling-data-smd.md): how to lay out group means, standard deviations and sample sizes.
- [Giving the right inputs to rma()](input-to-rma-function.md): which combinations of arguments the fitting function accepts and what each one means.

### Comparing functions, models and software

- [Ordinary regression and meta-regression](regression-with-rma.md): when a weighted regression and a mixed-effects meta-regression give the same numbers and when they do not.
- [The univariate and the multilevel fitting function](rma-uni-vs-rma-mv.md): the same model fitted two ways.

- [Two-stage analysis against a mixed model for longitudinal data](two-stage-analysis.md): pooling per-study estimates against one joint model (adapted).
- [Mantel-Haenszel in different programs](comp-mh-different-software.md): why the same tables can give different heterogeneity statistics.
- [The random-effects Mantel-Haenszel approach of systematic-review software](random-effects-mh-method.md): how to reproduce it with the building blocks of the package.
- [The Hunter-Schmidt method](hunter-schmidt-method.md): correlations, the HS estimator and the weights it implies.
- [Conditional logistic regression for paired binary data](clogit-paired-binary-data.md): fitting matched-pair counts with a conditional model (adapted).

### Meta-regression

- [Models with and without an intercept](models-with-or-without-intercept.md): how the coefficients and the omnibus test change.
- [Interpreting coefficients when the outcome is a log risk ratio](meta-regression-with-log-rr.md): back-transforming slopes and predictions.
- [Testing factors and linear combinations of parameters](testing-factors-lincoms.md): contrasts and joint tests.
- [Several factors and their interaction](multiple-factors-interactions.md): coding, testing and predicting.
- [Adjusted effects from a meta-regression](computing-adjusted-effects.md): predictions at chosen moderator values and averaging over a factor.
- [Omnibus test against tests of single coefficients](diff-omnibus-vs-individual-tests.md): why they can disagree.
- [Why tau squared can go up when a moderator is added](increasing-tau2-when-adding-moderators.md): an effect of estimation, not a software fault.
- [Confidence intervals for R squared](ci-for-r2.md): a resampling approach (adapted: our own resampling code in place of the R boot package).
- [Comparing estimates from independent analyses or subgroups](comp-two-independent-estimates.md): a z test for the difference and when it is valid.
- [Letting tau squared differ between subgroups](different-tau2-across-subgroups.md): separate heterogeneity per group.
- [Non-linear relationships](non-linear-meta-regression.md): polynomials and splines in the moderator.

### Working with other packages (adapted)

- [Bootstrapping meta-analytic models](bootstrapping-with-ma.md): resampling studies and refitting.
- [Model selection over many moderators](model-selection-with-glmulti-and-mumin.md): fitting all candidate models and comparing information criteria.
- [Multiple imputation of missing moderators](multiple-imputation-with-mice-and-metafor.md): imputing, fitting and pooling.

### Multilevel and multivariate models

- [I squared for multilevel and multivariate models](i2-multilevel-multivariate.md): splitting variability by level.
- [How weights work in multilevel models](weights-in-rma-mv-models.md): what weights mean when random effects are crossed or nested.

### Other topics

- [Speeding up model fitting](speeding-up-model-fitting.md): options that shorten the run time of large models.
- [Convergence problems with rma()](convergence-problems-rma.md): what to try when the fit does not converge.
- [Convergence problems with rma.mv()](convergence-problems-rma-mv.md): optimisers, starting values and profile likelihood checks.

Notes marked "adapted" use an R-only package in the original discussion (for example `boot`, `glmulti`, `MuMIn`, `mice`, `lme4`, `nlme`). The adapted notes use our own implementation or the closest Python equivalent and say plainly what differs. Where a note found an option that Python lacks, it says so in a closing section headed "Not yet available". Most notes have one; a few found nothing missing and have none.

Two older topics have been folded into current notes: model selection with `glmulti` alone (in the note on model selection above) and the earlier comparison of `rma()` with `lm()` and `lme()` (in the note on `rma()` next to `lm()`, `lme()` and `lmer()`).

## Related pages

- [Documentation and help](../help.md)
- [Frequently asked questions](../faq.md)

---

Inspired by the Tips and Notes index of the <code>metafor</code> project; see the [original](https://www.metafor-project.org/doku.php/tips) for the R version.


## Older notes kept for their links

- [Model Selection with an All-Subsets Search (replaces the glmulti page)](model-selection-with-glmulti.md)
- [Standard Errors of Transformed Estimates: the Delta Method](deltamethod.md)
- [Study-Level Predictions from Multilevel Models: ranef(), blup() and predict()](blup-ranef-multilevel.md)
- [Recovering Effect Sizes from Incomplete Reports](effect-size-conversion.md)

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```


```{toctree}
:hidden:
:maxdepth: 1

convergence-problems-rma
comp-mh-different-software
diff-omnibus-vs-individual-tests
hunter-schmidt-method
i2-multilevel-multivariate
increasing-tau2-when-adding-moderators
assembling-data-or
assembling-data-smd
bootstrapping-with-ma
ci-for-r2
input-to-rma-function
meta-regression-with-log-rr
model-selection-with-glmulti-and-mumin
model-selection-with-glmulti
models-with-or-without-intercept
multiple-factors-interactions
clogit-paired-binary-data
multiple-imputation-with-mice-and-metafor
non-linear-meta-regression
random-effects-mh-method
regression-with-rma
comp-two-independent-estimates
computing-adjusted-effects
convergence-problems-rma-mv
different-tau2-across-subgroups
rma-uni-vs-rma-mv
speeding-up-model-fitting
testing-factors-lincoms
two-stage-analysis
weights-in-rma-mv-models
deltamethod
blup-ranef-multilevel
effect-size-conversion
```
