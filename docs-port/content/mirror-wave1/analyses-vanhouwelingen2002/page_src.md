# From one effect size per trial to a bivariate model of the two arms

## Description

A meta-analysis of a treatment usually pools one number per trial, such as a log odds ratio. van Houwelingen, Arends and
Stijnen (2002, Statistics in Medicine, 21, 589 to 624) lay out a sequence of models that goes further. It starts with the equal-effects and the random-effects
model for the log odds ratio. It then treats the two arms of each trial as a pair of outcomes, the log odds of the event
in the control arm and in the treated arm, with their own between-trial variances and a correlation. That bivariate model
answers a question the univariate model cannot: how does the outcome in the treated arm depend on the baseline risk in
the control arm? Finally a trial-level covariate is added, first to the univariate and then to the bivariate model.

This page follows that sequence with the 13 trials of the BCG vaccine against tuberculosis, `dat.colditz1994` in the
metadat collection: for each trial the number of vaccinated and unvaccinated people with and without tuberculosis,
and the absolute latitude of the study site.

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia.

## Steps

1. Compute the log odds ratio of each trial with `escalc` and fit the equal-effects and the random-effects model (maximum likelihood) with `rma`.
2. Get a profile likelihood interval for tau^2 with `confint`, and the pooled odds ratio with a prediction interval with `predict`.
3. Reshape the data to two rows per trial with `to.long` and compute the log odds of tuberculosis in each arm (`measure = "PLO"`).
4. Fit the bivariate model with `rma.mv`: one mean per arm, and an unstructured 2 x 2 between-trial covariance matrix (`random = ~ arm | study`, `struct = "UN"`).
5. Use `matreg` on the estimated covariance matrix to get the regression line of the vaccinated-arm log odds on the control-arm log odds.
6. Add latitude: a meta-regression of the log odds ratio (`rma` with `mods = ~ ablat`, with and without the Knapp and Hartung adjustment), and the bivariate model with a latitude slope for each arm.
7. Fit the binomial counterpart of the random-effects model with `rma.glmm`.
8. Compare the numbers across the three languages.

### R

{{code:show_vanhouwelingen2002.R}}

### Python

{{code:show_vanhouwelingen2002.py}}

### Julia

{{code:show_vanhouwelingen2002.jl}}

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`vanhouwelingen2002.R`, `vanhouwelingen2002.py`, `vanhouwelingen2002.jl`) run these snippets and write the numbers to a results file.

The long data set has this structure (first three rows of the columns used; `group` 1 is the vaccinated arm, `out1` the
number with tuberculosis, `out2` the number without):

| study | group | out1 | out2 | ablat | arm |
|---|---|---|---|---|---|
| 1 | 1 | 4 | 119 | 44 | vaccinated |
| 1 | 2 | 11 | 128 | 44 | control |
| 2 | 1 | 6 | 300 | 55 | vaccinated |

## Results

Summary of the R 5.3-4 results:

| Quantity | Value |
|---|---|
| Pooled log odds ratio, equal effects | {{r:Log odds ratio, univariate|Equal effects: estimate|.4f}} (standard error {{r:Log odds ratio, univariate|Equal effects: standard error|.4f}}) |
| Pooled log odds ratio, random effects (ML) | {{r:Log odds ratio, univariate|Random effects (ML): estimate|.4f}} (standard error {{r:Log odds ratio, univariate|Random effects (ML): standard error|.4f}}) |
| tau^2 with profile likelihood interval | {{r:Log odds ratio, univariate|tau^2 (ML)|.4f}} ({{r:Log odds ratio, univariate|tau^2: profile likelihood CI lower|.4f}} to {{r:Log odds ratio, univariate|tau^2: profile likelihood CI upper|.4f}}) |
| Pooled odds ratio, 95% confidence interval | {{r:Log odds ratio, univariate|Pooled odds ratio|.3f}} ({{r:Log odds ratio, univariate|Odds ratio: CI lower|.3f}} to {{r:Log odds ratio, univariate|Odds ratio: CI upper|.3f}}) |
| 95% prediction interval for the odds ratio | {{r:Log odds ratio, univariate|Odds ratio: prediction interval lower|.3f}} to {{r:Log odds ratio, univariate|Odds ratio: prediction interval upper|.3f}} |
| Bivariate model: mean log odds, control and vaccinated | {{r:Bivariate model|Mean log odds, control arm: estimate|.4f}} and {{r:Bivariate model|Mean log odds, vaccinated arm: estimate|.4f}} |
| Bivariate model: between-trial variances and correlation | {{r:Bivariate model|Between-trial variance, control arm|.4f}}, {{r:Bivariate model|Between-trial variance, vaccinated arm|.4f}}, correlation {{r:Bivariate model|Between-trial correlation of the two arms|.4f}} |
| Slope of vaccinated on control log odds | {{r:Regression of vaccinated on control arm|Slope|.4f}} ({{r:Regression of vaccinated on control arm|Slope: CI lower|.4f}} to {{r:Regression of vaccinated on control arm|Slope: CI upper|.4f}}) |
| Latitude slope of the log odds ratio, per degree | {{r:Latitude, univariate|Slope per degree|.4f}} |

### Univariate models for the log odds ratio

{{table:Log odds ratio, univariate}}

### Bivariate model for the two arms

{{table:Bivariate model}}

### Regression of the vaccinated arm on the control arm

`matreg` takes the estimated 2 x 2 covariance matrix of the true log odds, the two estimated means and the number of trials,
and returns the regression line that this covariance matrix implies. The inference treats the matrix as if it were a sample covariance matrix of 13 observed pairs,
so the standard errors are approximate.

{{table:Regression of vaccinated on control arm}}

### Latitude in the univariate model

{{table:Latitude, univariate}}

### Latitude in the bivariate model

{{table:Latitude, bivariate}}

### Binomial likelihood

`rma.glmm` with `model = "UM.RS"` is the one-step version of the same idea: binomial counts in each arm, a random intercept
for each trial and a random treatment effect. The Laplace approximation is used (`nAGQ = 1`).

{{table:Binomial likelihood (UM.RS)}}

### Figures

The L'Abbe plot shows the two arms against each other, one circle per trial, sized by precision. The solid line marks equal
log odds in both arms and the dashed line the pooled log odds ratio. The second figure shows the log odds ratio against latitude with
the fitted meta-regression line and its confidence band.

R:

{{code:fig_plots.R}}

![R: L'Abbe plot of the two arms](fig_labbe_r.png)

![R: log odds ratio against latitude](fig_regplot_r.png)

Python:

{{code:fig_plots.py}}

![Python: L'Abbe plot of the two arms](fig_labbe_py.png)

![Python: log odds ratio against latitude](fig_regplot_py.png)

Julia:

{{code:fig_plots.jl}}

![Julia: L'Abbe plot of the two arms](fig_labbe_jl.png)

![Julia: log odds ratio against latitude](fig_regplot_jl.png)

## Compared with R

{{agreement}}

The models fitted by a numerical optimiser (the two `rma.mv` models and the `rma.glmm` model) agree a little less tightly
than the closed-form quantities, but all stay within the 1e-6 check for these data. In the bivariate model with latitude the
estimated correlation sits on the boundary at 1 in all three languages.

## How to read it

- **Equal effects is not tenable here.** The Q statistic is {{r:Log odds ratio, univariate|Q statistic|.1f}} on 12 degrees of freedom. The random-effects estimate
  ({{r:Log odds ratio, univariate|Random effects (ML): estimate|.2f}}) is far from the equal-effects estimate ({{r:Log odds ratio, univariate|Equal effects: estimate|.2f}}), because the equal-effects model lets the largest trials dominate.
- **The average effect and the range of effects are different statements.** The pooled odds ratio is {{r:Log odds ratio, univariate|Pooled odds ratio|.2f}} with a confidence
  interval that excludes 1, but the prediction interval for a new trial runs from {{r:Log odds ratio, univariate|Odds ratio: prediction interval lower|.2f}} to {{r:Log odds ratio, univariate|Odds ratio: prediction interval upper|.2f}} and includes 1.
- **tau^2 is poorly determined.** With 13 trials the profile likelihood interval for tau^2 runs from {{r:Log odds ratio, univariate|tau^2: profile likelihood CI lower|.2f}} to {{r:Log odds ratio, univariate|tau^2: profile likelihood CI upper|.2f}}.
- **The bivariate model contains the univariate one.** The difference of the two arm means is {{r:Bivariate model|Difference of the two means (log odds ratio)|.4f}} (standard error {{r:Bivariate model|Difference: standard error|.4f}}),
  close to the univariate random-effects estimate of {{r:Log odds ratio, univariate|Random effects (ML): estimate|.4f}} (standard error {{r:Log odds ratio, univariate|Random effects (ML): standard error|.4f}}). They are not identical because the bivariate model
  estimates three between-trial parameters jointly from both arms, while the univariate model estimates one from the differences alone.
- **Baseline risk.** The true log odds of the two arms are strongly correlated ({{r:Bivariate model|Between-trial correlation of the two arms|.2f}}), and the slope of the vaccinated arm on
  the control arm is {{r:Regression of vaccinated on control arm|Slope|.2f}}, below 1. A slope below 1 means the vaccine lowers the log odds by more where the
  baseline risk is higher. Estimating this line from the bivariate model avoids the bias of regressing the observed
  treated-arm outcome, or the observed effect, on the observed control-arm outcome, which carries sampling error.
- **Latitude explains most of the heterogeneity.** The slope is {{r:Latitude, univariate|Slope per degree|.4f}} per degree: the further from the equator, the
  larger the benefit. The residual tau^2 drops from {{r:Log odds ratio, univariate|tau^2 (ML)|.3f}} to {{r:Latitude, univariate|Residual tau^2 (ML)|.3f}}.
- **Standard errors with few trials.** The Knapp and Hartung adjustment raises the standard error of the latitude slope from
  {{r:Latitude, univariate|Slope: standard error (z test)|.4f}} to {{r:Latitude, univariate|Slope: standard error (Knapp-Hartung)|.4f}} and uses a t distribution with 11 degrees of freedom. The conclusion stands, but the
  unadjusted test overstates the precision when tau^2 is estimated from 13 trials.
- **The bivariate model with latitude is at the edge of what 13 trials allow.** The estimated correlation is {{r:Latitude, bivariate|Between-trial correlation of the two arms|.2f}}, on the
  boundary of the parameter space. The latitude slopes of the two arms ({{r:Latitude, bivariate|Slope per degree, control arm: estimate|.3f}} for control, {{r:Latitude, bivariate|Slope per degree, vaccinated arm: estimate|.3f}} for vaccinated) say that risk rises with
  latitude in both arms and rises less with the vaccine; their difference is close to the univariate latitude slope. Treat the standard errors of this model with caution.
- **Binomial likelihood.** The one-step binomial model gives {{r:Binomial likelihood (UM.RS)|Estimate (log odds ratio)|.4f}} (standard error {{r:Binomial likelihood (UM.RS)|Standard error|.4f}}) and tau^2 of {{r:Binomial likelihood (UM.RS)|tau^2|.3f}}, close to the
  two-step values. With trials this large and no zero cells, the normal approximation within trials does little harm.

## Not yet available

- In Python, `to_long` returns its own table type with factor columns; the snippet copies the needed columns into a pandas data frame. In Julia the factor columns are converted with a one-line helper.
- In Julia, `matreg` needs the predictor index as a vector (`matreg(2, [1]; ...)`); a single number is not yet accepted. The `struct` argument of `rma.mv` is spelled `struct_` in Julia because `struct` is a reserved word.
- In Python and Julia, `labbe` works on an `rma` fit that was built from the 2x2 counts with `measure=`; it stops with a message asking for `measure` when the fit was built from `yi` and `vi` alone, even if the counts are given again in Julia (`tables = ...`). The confidence and prediction bands (`ci = true`, `pi = true`) draw in both languages for such a fit; both were run for this page.
- In Python and Julia, `rma.mv` and `rma.glmm` use the packages' own optimisers in place of the `nlminb` optimiser and lme4 that R uses. For these data the results agree with R within the 1e-6 check.
- The nonparametric mixture analysis of the 2002 paper (fitted with the R package CAMAN on the metafor project page) is not covered here; it is not a metafor function. A grid-based version is shown on the van Houwelingen et al. (1993) page.

## Credit

Inspired by the van Houwelingen et al. (2002) page of the metafor project wiki (https://www.metafor-project.org/doku.php/analyses:vanhouwelingen2002); see the original for the R version. The code, the figures and the text on this page were written for this project. The models are those of van Houwelingen, Arends and Stijnen (2002), Statistics in Medicine, 21, 589 to 624.
