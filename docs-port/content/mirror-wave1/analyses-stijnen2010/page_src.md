# Sparse event data: exact likelihoods in place of the normal approximation

## Description

The usual random-effects meta-analysis works in two steps. First each trial is reduced to an effect size and a sampling
variance, for example a log odds ratio and its large-sample variance. Then the effect sizes are pooled as if each one were
normally distributed with a known variance. With rare events this breaks down: a trial with no events in one arm needs a
continuity correction before a log odds ratio exists, the variance is estimated badly, and the estimate and its variance are
correlated. Stijnen, Hamza and Ozdemir (2010, Statistics in Medicine, 29, 3046 to 3067) describe one-step models that keep the
random effects normal but replace the normal within-study model by the exact distribution of the counts: binomial for
events out of patients, Poisson for events over person-time. These are generalized linear mixed models, fitted with `rma.glmm`.

This page fits both kinds of model to two sets of trials of anti-infective catheters, taken from the metadat collection:

- `dat.nielweise2007`: 18 trials with the number of catheter-related bloodstream infections and the number of patients in each arm.
- `dat.nielweise2008`: 9 trials with the number of infections and the total catheter days in each arm.

For each data set there is one model for a single arm (the risk or the rate in the control arm) and several models for the
comparison of the two arms (the odds ratio or the incidence rate ratio). The four `rma.glmm` models for two arms are:

| Model | What it is |
|---|---|
| `UM.FS` | Unconditional model with a separate fixed intercept for each trial and a random treatment effect |
| `UM.RS` | Unconditional model with a random intercept for each trial and a random treatment effect |
| `CM.EL` | Conditional model with the exact likelihood: given the total number of events in a trial, the number in the treated arm follows a noncentral hypergeometric distribution (for rates: a binomial distribution) |
| `CM.AL` | Conditional model with a binomial approximation to the noncentral hypergeometric distribution, adequate when events are rare |

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia. In R the unconditional models are fitted by the lme4
package; the Python and Julia packages have their own fitting engine, so small numerical differences are expected and are
reported below.

## Steps

1. Load the two data sets.
2. Part 1, one arm: pool the logit of the infection risk in the control arm with a normal model (`rma`, `measure = "PLO"`, maximum likelihood) and with a binomial model (`rma.glmm`). Back-transform to a risk with the inverse logit.
3. Part 1, two arms: pool the log odds ratio with the normal model and with the four `rma.glmm` models.
4. Part 2, one arm: pool the log of the infection rate in the control arm (per 1000 catheter days) with a normal model (`measure = "IRLN"`) and with a Poisson model.
5. Part 2, two arms: pool the log incidence rate ratio with the normal model and with `UM.FS`, `UM.RS` and `CM.EL`.
6. Compare the numbers across the three languages.

### R

{{code:show_stijnen2010.R}}

### Python

{{code:show_stijnen2010.py}}

### Julia

{{code:show_stijnen2010.jl}}

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`stijnen2010.R`, `stijnen2010.py`, `stijnen2010.jl`) run these snippets and write the numbers to a results file.

In R the default for `CM.EL` with odds ratios takes the noncentral hypergeometric density from the BiasedUrn package. That
package was not installed here, so the R snippet asks for the density that metafor computes itself
(`control = list(dnchgcalc = "dnoncenhypergeom")`). This is the same model.

## Results

One trial in part 1 has no infection in either arm. It carries no information about the odds ratio and is left out of all
five odds ratio models (`drop00 = TRUE`), so these use {{r:Sample|Trials in part 1 (odds ratio models)|.0f}} of the 18 trials. The single-arm models use all 18. Part 2 uses all {{r:Sample|Trials in part 2|.0f}} trials.

Summary of the R 5.3-4 results, back-transformed to the natural scale, with 95% confidence intervals:

| Quantity | Normal within-study model | Exact within-study model |
|---|---|---|
| Infection risk, control arm | {{r:Control-arm risk (logit scale)|Normal model: back-transformed estimate|.4f}} ({{r:Control-arm risk (logit scale)|Normal model: back-transformed CI lower|.4f}} to {{r:Control-arm risk (logit scale)|Normal model: back-transformed CI upper|.4f}}) | {{r:Control-arm risk (logit scale)|Binomial model: back-transformed estimate|.4f}} ({{r:Control-arm risk (logit scale)|Binomial model: back-transformed CI lower|.4f}} to {{r:Control-arm risk (logit scale)|Binomial model: back-transformed CI upper|.4f}}), binomial |
| Odds ratio | {{r:Log odds ratio|Normal model: back-transformed estimate|.3f}} ({{r:Log odds ratio|Normal model: back-transformed CI lower|.3f}} to {{r:Log odds ratio|Normal model: back-transformed CI upper|.3f}}) | {{r:Log odds ratio|CM.EL: back-transformed estimate|.3f}} ({{r:Log odds ratio|CM.EL: back-transformed CI lower|.3f}} to {{r:Log odds ratio|CM.EL: back-transformed CI upper|.3f}}), `CM.EL` |
| Infections per 1000 catheter days, control arm | {{r:Control-arm rate (log scale)|Normal model: back-transformed estimate|.2f}} ({{r:Control-arm rate (log scale)|Normal model: back-transformed CI lower|.2f}} to {{r:Control-arm rate (log scale)|Normal model: back-transformed CI upper|.2f}}) | {{r:Control-arm rate (log scale)|Poisson model: back-transformed estimate|.2f}} ({{r:Control-arm rate (log scale)|Poisson model: back-transformed CI lower|.2f}} to {{r:Control-arm rate (log scale)|Poisson model: back-transformed CI upper|.2f}}), Poisson |
| Incidence rate ratio | {{r:Log incidence rate ratio|Normal model: back-transformed estimate|.3f}} ({{r:Log incidence rate ratio|Normal model: back-transformed CI lower|.3f}} to {{r:Log incidence rate ratio|Normal model: back-transformed CI upper|.3f}}) | {{r:Log incidence rate ratio|CM.EL: back-transformed estimate|.3f}} ({{r:Log incidence rate ratio|CM.EL: back-transformed CI lower|.3f}} to {{r:Log incidence rate ratio|CM.EL: back-transformed CI upper|.3f}}), `CM.EL` |

The tables below set R, Python and Julia side by side. Estimates, standard errors and intervals are on the analysis scale
(logit, log odds ratio, log rate, log rate ratio); the rows marked back-transformed are risks, odds ratios, rates and rate ratios.

### Part 1: risk in the control arm

{{table:Control-arm risk (logit scale)}}

### Part 1: odds ratio

{{table:Log odds ratio}}

### Part 2: rate in the control arm

{{table:Control-arm rate (log scale)}}

### Part 2: incidence rate ratio

{{table:Log incidence rate ratio}}

### Forest plot of the trial odds ratios

The figure shows what the normal model works with in part 1: one odds ratio per trial, computed after adding 1/2 to the
cells of trials with a zero count. The exact models never compute these per-trial values.

R:

{{code:fig_forest.R}}

![R: forest plot of the trial odds ratios](fig_forest_r.png)

Python:

{{code:fig_forest.py}}

![Python: forest plot of the trial odds ratios](fig_forest_py.png)

Julia:

{{code:fig_forest.jl}}

![Julia: forest plot of the trial odds ratios](fig_forest_jl.png)

## Compared with R

{{agreement}}

What lies behind the differences:

- The normal models, the single-arm binomial and Poisson models, `UM.RS` and `CM.AL` agree with R to 1e-6 or better.
- `UM.FS`, odds ratio. Python reproduces the R estimate. Julia stops at a slightly different point, with a log-likelihood
  that is higher than the one R gives (by about 0.002). R itself prints a convergence warning from lme4 for this fit
  (a gradient larger than its tolerance), so the R value is not an exact optimum either. The estimates differ in the fourth decimal.
- `UM.FS`, incidence rate ratio. Python and Julia agree with each other and reach a log-likelihood about 0.0006 higher than R. The estimates differ in the fifth decimal.
- `CM.EL`, odds ratio. The estimate and the log-likelihood agree with R. The standard error does not: Python minus R is {{dv:Python|Log odds ratio|CM.EL: standard error}} and Julia minus R is {{dv:Julia|Log odds ratio|CM.EL: standard error}}, so the two
  languages miss R in the same direction by different amounts, and the interval limits move with it (the Julia and Python differences in the interval limits are in the table above). The standard error comes from a numerically
  differentiated Hessian of a likelihood that contains one numerical integral per trial. I did not trace which step produces the difference, so I give no cause. The next subsection reports how stable the values are from run to run.

None of these differences changes a conclusion, but they are real, and they are larger than for the closed-form parts of the packages.

### Is the CM.EL standard error stable from run to run?

I fitted the `CM.EL` odds ratio model in a fresh process several times per language (`repeat_cmel.R`, `repeat_cmel.py`, `repeat_cmel.jl`; the raw values are in `repeat_cmel.txt`):

{{repeat}}

Within each language the value was the same to all 17 digits in every run, with the thread settings used for this page (two Julia threads, one BLAS thread). In addition, the full run script for
Julia was repeated six times and an in-process loop of eight fits was run; the standard error did not change either. I also tried one, four and eight Julia threads, again without a change.
One caveat: an earlier check of this page, made while the Julia copy was still being edited, saw a second Julia value for this standard error that was closer to R. I could not bring that value back with the Julia copy as it stands now.
The Julia figures on this page therefore describe that copy at the time of the run (`results_Julia.json`), and a later version of the package may move the `CM.EL` standard error toward or away from R.

## How to read it

- **The exact models move the estimate away from 1.** The normal model gives an odds ratio of {{r:Log odds ratio|Normal model: back-transformed estimate|.2f}};
  the four exact models give {{r:Log odds ratio|UM.FS: back-transformed estimate|.2f}}, {{r:Log odds ratio|UM.RS: back-transformed estimate|.2f}}, {{r:Log odds ratio|CM.AL: back-transformed estimate|.2f}} and {{r:Log odds ratio|CM.EL: back-transformed estimate|.2f}} (`UM.FS`, `UM.RS`, `CM.AL`, `CM.EL`). The continuity correction that the normal
  model needs for trials with a zero count pulls the per-trial odds ratios toward 1, and so the pooled value as well.
- **The normal model sees no heterogeneity, the exact models do.** The estimate of tau^2 is {{r:Log odds ratio|Normal model: tau^2|.2f}} under the normal model and between
  {{r:Log odds ratio|UM.FS: tau^2|.2f}} and {{r:Log odds ratio|UM.RS: tau^2|.2f}} under the exact models. Inflated sampling variances of sparse trials hide the between-trial variance. The
  intervals of the exact models are wider as a result, which is the more honest statement of the uncertainty.
- **The same pattern, weaker, for rates.** The rate ratio is {{r:Log incidence rate ratio|Normal model: back-transformed estimate|.2f}} under the normal model and about {{r:Log incidence rate ratio|CM.EL: back-transformed estimate|.2f}} under the exact
  models. The normal-model interval includes 1; the intervals of the three exact models do not. Events are less sparse in part 2, so the gap is smaller.
- **Single arms.** The pooled control-arm risk is {{r:Control-arm risk (logit scale)|Normal model: back-transformed estimate|.3f}} under the normal model and {{r:Control-arm risk (logit scale)|Binomial model: back-transformed estimate|.3f}} under the binomial model. For a proportion
  near zero, the logit and its estimated variance are correlated, which biases the normal model upward.
- **Which exact model.** `UM.FS` spends one parameter per trial, `UM.RS` assumes normal trial intercepts, and the conditional
  models remove the trial intercepts by conditioning on the total number of events. For rare events `CM.AL` is close to `CM.EL` and cheaper to compute.
- **Log-likelihoods are not comparable across model types.** Each model has its own likelihood
  (different data reduction, different constants). Compare the log-likelihood rows between languages, not between models.
- **Time unit.** Dividing the catheter days by 1000 changes the intercept of the single-arm rate model (the rate is per 1000 days) and nothing else.

## Not yet available

- In Python and Julia, `rma.glmm` is fitted by each package's own engine; lme4, GLMMadaptive and BiasedUrn are not used. The numerical differences this causes for these data are the ones listed above.
- The experimental measures `"RR"`, `"RD"`, `"PR"` and `"PLN"` of `rma.glmm`, which use log and identity links. I tried each on the catheter data of part 1 (`exper.R`, `exper.py`, `exper.jl`). R and Julia print a warning that the measure is experimental. The outcome differs by language and, for R and Julia, by data:

{{experimental}}

  "Fit failed" is the message that the model could not be fitted to these data; it is not a missing feature. `"RD"` and `"PR"` fail in R as well as in Julia on these data, so those two failures are a property of the data and the identity link, not of one package.
  Python has no `"RR"` or `"RD"` models at all (it raises a not-implemented error) and, unlike R and Julia, it fails to fit `"PLN"` here. So the gap is not limited to Julia, and in Julia `"RR"` and `"PLN"` do run.
  Nothing else on this page needs these measures.
- The arguments that pass a `family`, a `link`, or request the fitted lme4 object back (`retfit`, `retdat`) are not available in Python.
- In R, `CM.EL` for odds ratios with the default settings needs the BiasedUrn package; see the note under the code.

## Credit

Inspired by the Stijnen et al. (2010) page of the metafor project wiki (https://www.metafor-project.org/doku.php/analyses:stijnen2010); see the original for the R version. The code, the figure and the text on this page were written for this project. The models are those of Stijnen, Hamza and Ozdemir (2010), Statistics in Medicine, 29, 3046 to 3067.
