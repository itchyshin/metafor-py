# A comparison of rma() with lm() and lme() (superseded)

## Description

An older metafor project page compared `rma()` with `lm()` and `lme()`. That page is out of date and its topic is now covered by two newer pages, so this page is a short guide to where the material lives and what still applies to metafor 5.3-4.
It has no code of its own and shows no numbers; every number on the pages it points to comes from runs of R metafor 5.3-4, metafor for Python and metafor for Julia.

## What still applies

- A random-effects meta-analysis is a linear mixed-effects model whose residual variances are the known sampling variances. A general mixed-model function that estimates its own residual variance is therefore a different model, unless the residual variance can be fixed.
- `lm()` with weights `1/(vi + tau^2)` gives the same coefficients as `rma()` once `tau^2` is known, but not the same standard errors; the Knapp-Hartung option of `rma()` is the version that matches `lm()`.
- `lme()` can be made to match `rma()` by fixing the residual variance at 1 and supplying the sampling variances through a fixed variance function. In the comparison run for this site the two agree under ML but not under REML, so check before relying on it.
- For anything beyond one effect per study, use `rma.mv()`, which takes a full sampling covariance matrix.

## Where to look

| Question | Page |
|---|---|
| How does a weighted regression with `lm()` differ from a meta-regression with `rma()`? | `tips-regression-with-rma` |
| What do `lm()`, `lme()` and `lmer()` give compared with `rma()` on a real data set? | `tips-rma-vs-lm-lme-lmer` |

## Source of the idea

Inspired by the superseded metafor project page on comparing rma() with lm() and lme() (https://www.metafor-project.org/doku.php/tips:rma_vs_lm_and_lme); see the original for the R version. This guide is our own text.
