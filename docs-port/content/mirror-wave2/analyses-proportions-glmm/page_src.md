# Pooling single proportions: transformations against a binomial model

## Description

Many meta-analyses pool one proportion per study: a response rate, a prevalence, a complication rate. The classical route
has two steps. Each study is first reduced to an effect size and a sampling variance on some scale, and the effect sizes
are then pooled as if they were normally distributed with known variances. The scale is a choice, and there are four common ones:

| Measure | Scale | Sampling variance | Weak point |
|---|---|---|---|
| `"PR"` | the proportion itself | p(1 - p)/n | intervals can leave the range 0 to 1; the variance is zero when p is 0 or 1 |
| `"PLO"` | logit, log(p/(1 - p)) | 1/x + 1/(n - x) | undefined when x is 0 or n, so a correction is added |
| `"PAS"` | arcsine of the square root of p | 1/(4n) | the pooled value is harder to interpret; back-transformation is approximate |
| `"PFT"` | Freeman-Tukey double arcsine | 1/(4n + 2) | the back-transformation needs a sample size, and the choice matters |

The alternative has one step: keep the counts, assume that the number of events in each study is binomial, and put a normal
random effect on the logit of the true proportions. This is a logistic regression with a random intercept, fitted by
`rma.glmm` with `measure = "PLO"`. It needs no correction for studies with 0% or 100%.

The data are 14 studies of hyperdynamic therapy for cerebral vasospasm, `dat.pritz1997` in the metadat packages (the R
package, `metadat` for Python and `Metadat.jl` for Julia). Each study reports how many of its treated patients improved.
The studies are small (5 to 68 patients), the proportions are high, and in {{r:Data|Studies in which every patient improved|.0f}} studies every patient improved. That is the setting
in which the choice of scale shows.

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia. In R, `rma.glmm` hands the model to the lme4 package;
the Python and Julia packages have their own fitting engine.

## Steps

1. Load the data.
2. Compute the effect sizes on the four scales with `escalc`, and fit a random-effects model (REML) to each.
3. Back-transform the pooled value, its confidence interval and its prediction interval to proportions with `predict`.
4. For the logit, compare three corrections for the studies with 100%.
5. Fit the binomial model with `rma.glmm`, and the normal model by maximum likelihood for a like-for-like comparison.
6. Vary the binomial model: Laplace approximation in place of adaptive quadrature, and no heterogeneity.
7. Compare the numbers across the three languages.

### R

{{code:show_proportions-glmm.R}}

### Python

{{code:show_proportions-glmm.py}}

### Julia

{{code:show_proportions-glmm.jl}}

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`proportions-glmm.R`, `.py`, `.jl`) run these snippets and write the numbers to a results file.

The R snippet keeps one data frame per scale, as `escalc` returns the data with `yi` and `vi` added. The Python snippet
holds the four results in a dictionary built by a comprehension and unpacks the four fits from a generator; the counts
travel as keyword arguments (`**counts`). The Julia snippet does the same with a `Dict` and splats a named tuple (`counts...`).

## Results

### The data in one line

{{table:Data}}

Adding up all patients gives {{r:Data|Patients improved|.0f}} of {{r:Data|Patients|.0f}}, or {{r:Data|Proportion from the summed counts|.3f}}. This ignores differences between studies and serves only as a reference.

### Four scales, one normal model

Estimates, standard errors and tau^2 are on the scale of the measure and cannot be compared between measures. The rows
"proportion", "CI" and "prediction interval" are back-transformed and can.

{{table:Normal model on four scales}}

| Scale | Pooled proportion (95% CI) | 95% prediction interval |
|---|---|---|
| Raw proportion | {{r:Normal model on four scales|Raw proportion (PR): proportion|.3f}} ({{r:Normal model on four scales|Raw proportion (PR): CI lower|.3f}} to {{r:Normal model on four scales|Raw proportion (PR): CI upper|.3f}}) | {{r:Normal model on four scales|Raw proportion (PR): prediction interval lower|.3f}} to {{r:Normal model on four scales|Raw proportion (PR): prediction interval upper|.3f}} |
| Logit | {{r:Normal model on four scales|Logit (PLO): proportion|.3f}} ({{r:Normal model on four scales|Logit (PLO): CI lower|.3f}} to {{r:Normal model on four scales|Logit (PLO): CI upper|.3f}}) | {{r:Normal model on four scales|Logit (PLO): prediction interval lower|.3f}} to {{r:Normal model on four scales|Logit (PLO): prediction interval upper|.3f}} |
| Arcsine | {{r:Normal model on four scales|Arcsine (PAS): proportion|.3f}} ({{r:Normal model on four scales|Arcsine (PAS): CI lower|.3f}} to {{r:Normal model on four scales|Arcsine (PAS): CI upper|.3f}}) | {{r:Normal model on four scales|Arcsine (PAS): prediction interval lower|.3f}} to {{r:Normal model on four scales|Arcsine (PAS): prediction interval upper|.3f}} |
| Freeman-Tukey | {{r:Normal model on four scales|Freeman-Tukey (PFT): proportion|.3f}} ({{r:Normal model on four scales|Freeman-Tukey (PFT): CI lower|.3f}} to {{r:Normal model on four scales|Freeman-Tukey (PFT): CI upper|.3f}}) | {{r:Normal model on four scales|Freeman-Tukey (PFT): prediction interval lower|.3f}} to {{r:Normal model on four scales|Freeman-Tukey (PFT): prediction interval upper|.3f}} |

The pooled proportion runs from {{r:Normal model on four scales|Logit (PLO): proportion|.2f}} (logit) to {{r:Normal model on four scales|Arcsine (PAS): proportion|.2f}} (arcsine). The raw scale gives a prediction interval that ends above 1,
which is not a possible proportion. The two arcsine scales stay inside the range but their prediction intervals end almost at 1.

### The correction for the logit

The logit of 10 out of 10 is infinite. By default `escalc` adds 1/2 to the events and to the non-events of the studies
that need it (`add = 1/2`, `to = "only0"`). Two other choices:

{{table:Correction for the logit}}

The pooled proportion is {{r:Correction for the logit|1/2 where needed (default): proportion|.3f}} with the default, {{r:Correction for the logit|1/2 in every study: proportion|.3f}} when 1/2 is added in every study and {{r:Correction for the logit|0.1 where needed: proportion|.3f}} when 0.1 is added where needed.
The differences are modest here, but none of the three numbers has a better claim than the others: the correction is a convention, not an estimate.

### Normal against binomial model

Both models below are fitted by maximum likelihood on the logit scale, so they differ only in the within-study model.

{{table:Normal against binomial model}}

- The binomial model gives a pooled proportion of {{r:Normal against binomial model|Binomial model: proportion|.3f}} ({{r:Normal against binomial model|Binomial model: CI lower|.3f}} to {{r:Normal against binomial model|Binomial model: CI upper|.3f}}); the normal model on the logit scale gives {{r:Normal against binomial model|Normal model, ML: proportion|.3f}} ({{r:Normal against binomial model|Normal model, ML: CI lower|.3f}} to {{r:Normal against binomial model|Normal model, ML: CI upper|.3f}}).
- The binomial model sees about twice the heterogeneity: tau^2 is {{r:Normal against binomial model|Binomial model: tau^2|.2f}} against {{r:Normal against binomial model|Normal model, ML: tau^2|.2f}}. Its prediction interval is wider at both ends ({{r:Normal against binomial model|Binomial model: prediction interval lower|.2f}} to {{r:Normal against binomial model|Binomial model: prediction interval upper|.2f}} against {{r:Normal against binomial model|Normal model, ML: prediction interval lower|.2f}} to {{r:Normal against binomial model|Normal model, ML: prediction interval upper|.2f}}).
- `rma.glmm` reports two heterogeneity tests. The Wald-type test gives {{r:Normal against binomial model|Binomial model: Wald heterogeneity statistic|.1f}} (p = {{r:Normal against binomial model|Binomial model: Wald heterogeneity p value|.3f}}) and the likelihood ratio test {{r:Normal against binomial model|Binomial model: likelihood ratio heterogeneity statistic|.1f}} (p = {{r:Normal against binomial model|Binomial model: likelihood ratio heterogeneity p value|.5f}}). With sparse studies the two can be far apart, as here.
- The default uses adaptive Gauss-Hermite quadrature with 7 points. The Laplace approximation (`nAGQ = 1`) gives almost the same proportion ({{r:Normal against binomial model|Binomial model, Laplace: proportion|.4f}} against {{r:Normal against binomial model|Binomial model: proportion|.4f}}) and a slightly smaller tau^2 ({{r:Normal against binomial model|Binomial model, Laplace: tau^2|.3f}} against {{r:Normal against binomial model|Binomial model: tau^2|.3f}}).
- Without heterogeneity (`method = "EE"`) the binomial model returns {{r:Normal against binomial model|Binomial model, no heterogeneity: proportion|.4f}}, which is the proportion from the summed counts. This is a useful check that the model does what it says.

### All methods in one figure

R:

{{code:fig_compare.R}}

![R: pooled proportion by method](fig_compare_r.png)

Python:

{{code:fig_compare.py}}

![Python: pooled proportion by method](fig_compare_py.png)

Julia:

{{code:fig_compare.jl}}

![Julia: pooled proportion by method](fig_compare_jl.png)

The three figures are drawn with the plotting tools of each language (base graphics, matplotlib, CairoMakie) from the numbers that `predict` returns.

### One call in place of two steps

`rma` also accepts the counts directly (`rma(measure = "PLO", xi = xi, ni = ni)`) and computes the effect sizes itself. The table compares
that call with the two-step route used above.

{{table:One call in place of two steps}}

For `"PR"` and `"PLO"` the three languages agree. For `"PAS"` and `"PFT"` the Python one-step call gives a different value; see "Compared with R".

## Compared with R

{{agreement}}

What lies behind this:

- **Everything that the page uses agrees.** The two-step fits on all four scales, the three corrections, the back-transformations and the binomial model with its two variations agree with R to 1e-6 or better in Python and in Julia. For `rma.glmm` this is not a given, since Python and Julia do not call lme4; for this model (one arm, logit link) they reach the same optimum.
- **The four rows that differ are one defect in the Python package.** In R, the correction `add = 1/2` is used for the logit but not for the arcsine and Freeman-Tukey measures, which are defined at 0% and 100%. The Python `rma(measure="PAS", ...)` and `rma(measure="PFT", ...)` calls apply the correction all the same, in the two studies in which every patient improved, and so pool slightly different effect sizes (`check_onestep.py` shows which rows change). The Python `escalc` function does not do this and matches R, which is why the snippet above computes the effect sizes with `escalc` first. Passing `add=0` to the one-step call also gives the R value. Julia matches R in both forms.

## How to read it

- **The logit with a correction gives the lowest answer here.** Studies with 100% get a corrected value below 100% and the largest sampling variances of all, so they are pulled down and then down-weighted. More generally, on the logit scale the estimate and its variance are tied together: the closer a study is to 0% or 100%, the larger its variance. This biases the pooled value toward 50%.
- **The arcsine scales avoid the correction but not the approximation.** Their variances depend only on the sample size, which removes the tie between estimate and weight. The price is the back-transformation: for the Freeman-Tukey measure it needs a sample size, and using the harmonic mean ({{r:Data|Harmonic mean of the sample sizes|.1f}} here) is a convention that can misbehave when the sample sizes differ a lot.
- **The raw scale is the easiest to explain and the easiest to break.** With proportions near 1 the intervals leave the range.
- **The binomial model is the principled choice for small or extreme studies.** It works with the counts, needs no correction and no back-transformation convention, and it does not treat an estimated variance as known. Its answer here ({{r:Normal against binomial model|Binomial model: proportion|.2f}}) lies close to those of the arcsine scales and the raw scale and above that of the logit with a correction.
- **Heterogeneity is scale-bound.** I^2 runs from {{r:Normal model on four scales|Logit (PLO): I^2|.0f}}% to {{r:Normal model on four scales|Arcsine (PAS): I^2|.0f}}% across the four scales for the same data. Quote it with the scale.
- **Prediction intervals say more than the pooled value.** Under every method, a new study could plausibly show anything from roughly half to nearly all patients improved. The pooled proportion is an average over settings that differ.

## Not yet available

Each point below was tried in the three languages for this page.

- **Python, `rma` called with counts for `"PAS"` or `"PFT"`.** The call runs but applies the 1/2 correction where R does not (see above). Use `escalc` and then `rma`, or pass `add=0`. R and Julia are not affected.
- **Julia, `nrow` with DataFrames.** Metafor and DataFrames both export a function called `nrow`. With both packages loaded, a bare `nrow(dat)` stops with an error about an ambiguous name. Write `size(dat, 1)` or `DataFrames.nrow(dat)`. This does not affect any fit.
- **Python and Julia, the engine behind `rma.glmm`.** lme4 is not used; each package has its own fitting code. For the model on this page the results equal those of R to 1e-6 or better, including the Laplace variant. Models with two arms can differ more; see the page on rare events.

Everything else on this page (`escalc` and `rma` with `"PR"`, `"PLO"`, `"PAS"`, `"PFT"`, `add` and `to`, `predict` with `transf.ilogit`, `transf.iarcsin` and `transf.ipft.hm` with `targs`, `rma.glmm` with `nAGQ` and `method = "EE"`) runs in all three languages.

## Credit

Inspired by the Miller (1978) page (https://www.metafor-project.org/doku.php/analyses:miller1978) and the Stijnen et al. (2010) page (https://www.metafor-project.org/doku.php/analyses:stijnen2010) of the metafor project wiki; see the originals for the R version. The code, the figures and the text on this page were written for this project. The data are those in `dat.pritz1997` of the metadat package.
