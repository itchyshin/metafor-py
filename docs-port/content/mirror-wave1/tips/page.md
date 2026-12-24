# Tips and notes

## Description

The tips are short notes on single questions that come up when fitting meta-analytic models: how to prepare data, how one function relates to another, how to read a coefficient, what to do
when a fit does not converge. This page is the index. Each note is written for R metafor 5.3-4, metafor for Python and metafor for Julia, with the three outputs side by side where a number is involved.
This index runs no code and shows no numbers, so there is nothing to compare across the languages here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## How to use the index

1. Find the group that matches your question (the groups are by topic, not by difficulty).
2. Open the note; each one states the data it uses, the call in each language and the agreement of the three outputs.
3. For general help (documentation, version checks, how to ask) see the page on documentation and help; for short answers to common questions see the frequently asked questions.

## The notes (30)

### Preparing data

- [Assembling data for a meta-analysis of log odds ratios](../tips-assembling-data-or/page.md): how to lay out two-by-two counts, compute the effect sizes and check them before fitting.
- [Assembling data for a meta-analysis of standardized mean differences](../tips-assembling-data-smd/page.md): how to lay out group means, standard deviations and sample sizes.
- [Giving the right inputs to rma()](../tips-input-to-rma-function/page.md): which combinations of arguments the fitting function accepts and what each one means.

### Comparing functions, models and software

- [Ordinary regression and meta-regression](../tips-regression-with-rma/page.md): when a weighted regression and a mixed-effects meta-regression give the same numbers and when they do not.
- [The univariate and the multilevel fitting function](../tips-rma-uni-vs-rma-mv/page.md): the same model fitted two ways.
- [rma() next to lm(), lme() and lmer()](../tips-rma-vs-lm-lme-lmer/page.md): what the general linear-model functions can and cannot reproduce (adapted: lme and lmer are R-only, Julia uses MixedModels.jl, Python has no equivalent).
- [Two-stage analysis against a mixed model for longitudinal data](../tips-two-stage-analysis/page.md): pooling per-study estimates against one joint model (adapted).
- [Mantel-Haenszel in different programs](../tips-comp-mh-different-software/page.md): why the same tables can give different heterogeneity statistics.
- [The random-effects Mantel-Haenszel approach of systematic-review software](../tips-random-effects-mh-method/page.md): how to reproduce it with the building blocks of the package.
- [The Hunter-Schmidt method](../tips-hunter-schmidt-method/page.md): correlations, the HS estimator and the weights it implies.
- [Conditional logistic regression for paired binary data](../tips-clogit-paired-binary-data/page.md): fitting matched-pair counts with a conditional model (adapted).

### Meta-regression

- [Models with and without an intercept](../tips-models-with-or-without-intercept/page.md): how the coefficients and the omnibus test change.
- [Interpreting coefficients when the outcome is a log risk ratio](../tips-meta-regression-with-log-rr/page.md): back-transforming slopes and predictions.
- [Testing factors and linear combinations of parameters](../tips-testing-factors-lincoms/page.md): contrasts and joint tests.
- [Several factors and their interaction](../tips-multiple-factors-interactions/page.md): coding, testing and predicting.
- [Adjusted effects from a meta-regression](../tips-computing-adjusted-effects/page.md): predictions at chosen moderator values and averaging over a factor.
- [Omnibus test against tests of single coefficients](../tips-diff-omnibus-vs-individual-tests/page.md): why they can disagree.
- [Why tau squared can go up when a moderator is added](../tips-increasing-tau2-when-adding-moderators/page.md): an effect of estimation, not a software fault.
- [Confidence intervals for R squared](../tips-ci-for-r2/page.md): a resampling approach (adapted: our own resampling code in place of the R boot package).
- [Comparing estimates from independent analyses or subgroups](../tips-comp-two-independent-estimates/page.md): a z test for the difference and when it is valid.
- [Letting tau squared differ between subgroups](../tips-different-tau2-across-subgroups/page.md): separate heterogeneity per group.
- [Non-linear relationships](../tips-non-linear-meta-regression/page.md): polynomials and splines in the moderator.

### Working with other packages (adapted)

- [Bootstrapping meta-analytic models](../tips-bootstrapping-with-ma/page.md): resampling studies and refitting.
- [Model selection over many moderators](../tips-model-selection-with-glmulti-and-mumin/page.md): fitting all candidate models and comparing information criteria.
- [Multiple imputation of missing moderators](../tips-multiple-imputation-with-mice-and-metafor/page.md): imputing, fitting and pooling.

### Multilevel and multivariate models

- [I squared for multilevel and multivariate models](../tips-i2-multilevel-multivariate/page.md): splitting variability by level.
- [How weights work in multilevel models](../tips-weights-in-rma-mv-models/page.md): what weights mean when random effects are crossed or nested.

### Other topics

- [Speeding up model fitting](../tips-speeding-up-model-fitting/page.md): options that shorten the run time of large models.
- [Convergence problems with rma()](../tips-convergence-problems-rma/page.md): what to try when the fit does not converge.
- [Convergence problems with rma.mv()](../tips-convergence-problems-rma-mv/page.md): optimisers, starting values and profile likelihood checks.

Notes marked "adapted" use an R-only package in the original discussion (for example `boot`, `glmulti`, `MuMIn`, `mice`, `lme4`, `nlme`). The adapted notes use our own implementation or the closest
Python or Julia equivalent and say plainly what differs. Where a note found an option that one of the three languages lacks, it says so in a closing section headed "Not yet available". Most notes have one; a few found nothing missing and have none.

Two older topics have been folded into current notes: model selection with `glmulti` alone (in the note on model selection above) and the earlier comparison of `rma()` with `lm()` and `lme()` (in the note on `rma()` next to `lm()`, `lme()` and `lmer()`).

## Related pages

- Documentation and help (`help`)
- Frequently asked questions (`faq`)

---

Inspired by the Tips and Notes index of the metafor project; see the [original](https://www.metafor-project.org/doku.php/tips) for the R version.
