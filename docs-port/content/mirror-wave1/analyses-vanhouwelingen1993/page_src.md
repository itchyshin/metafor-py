# Odds ratios from 2x2 tables: the exact conditional likelihood

## Description

A 2x2 table from one trial does not have to be reduced to a log odds ratio and a standard error before it can be pooled.
If the total number of events in the trial is treated as fixed, the number of events in the treated arm follows a
noncentral hypergeometric distribution that depends on one parameter only, the log odds ratio. This gives an exact
likelihood for each trial. It needs no continuity correction, and a trial with few events simply has a flat, wide likelihood.
van Houwelingen, Zwinderman and Stijnen (1993, Statistics in Medicine, 12, 2273 to 2284) built a random-effects meta-analysis on
these exact likelihoods, with either a normal distribution for the true log odds ratios or a distribution that is left
unspecified and estimated as a discrete mixture.

This page works through that idea with `dat.collins1985a` from the metadat collection: 27 randomized trials of a histamine H2
antagonist (cimetidine or ranitidine) against control in patients with upper gastrointestinal bleeding. The outcome used here is persistent
or recurrent bleeding, which 25 of the 27 trials give for both arms.

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia.

## Steps

1. Load the data and keep the trials that give the bleeding outcome in both arms.
2. For comparison, run the usual two-step analysis: log odds ratios with `escalc`, then an equal-effects and a random-effects model (maximum likelihood) with `rma`.
3. Compute the Mantel-Haenszel pooled odds ratio with `rma.mh`.
4. Fit the exact conditional likelihood with one common odds ratio: `rma.glmm` with `model = "CM.EL"` and `method = "EE"`.
5. Fit the exact conditional likelihood with normally distributed true log odds ratios: the same call with `method = "ML"`.
6. Draw the likelihood of each trial with `llplot`.
7. Replace the normal distribution by a discrete mixture on a grid (own code, described below).
8. Compare the numbers across the three languages.

### R

{{code:show_vanhouwelingen1993.R}}

### Python

{{code:show_vanhouwelingen1993.py}}

### Julia

{{code:show_vanhouwelingen1993.jl}}

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`vanhouwelingen1993.R`, `vanhouwelingen1993.py`, `vanhouwelingen1993.jl`) run these snippets and write the numbers to a results file.

In R the default for `CM.EL` takes the noncentral hypergeometric density from the BiasedUrn package. That package was not
installed here, so the R snippet asks for the density that metafor computes itself (`control = list(dnchgcalc = "dnoncenhypergeom")`).
This is the same model.

## Results

Summary of the R 5.3-4 results as odds ratios (H2 antagonist against control, values below 1 favour the treatment):

| Method | Odds ratio | 95% interval (log odds ratio) | tau^2 | Trials |
|---|---|---|---|---|
| Normal model, equal effects | {{r:Approximate methods|Normal model, equal effects: odds ratio|.3f}} | {{r:Approximate methods|Normal model, equal effects: CI lower|.3f}} to {{r:Approximate methods|Normal model, equal effects: CI upper|.3f}} | | {{r:Approximate methods|Normal model, equal effects: trials used|.0f}} |
| Normal model, random effects (ML) | {{r:Approximate methods|Normal model, random effects (ML): odds ratio|.3f}} | {{r:Approximate methods|Normal model, random effects (ML): CI lower|.3f}} to {{r:Approximate methods|Normal model, random effects (ML): CI upper|.3f}} | {{r:Approximate methods|Normal model, random effects (ML): tau^2|.3f}} | {{r:Approximate methods|Normal model, random effects (ML): trials used|.0f}} |
| Mantel-Haenszel | {{r:Approximate methods|Mantel-Haenszel: odds ratio|.3f}} | {{r:Approximate methods|Mantel-Haenszel: CI lower|.3f}} to {{r:Approximate methods|Mantel-Haenszel: CI upper|.3f}} | | {{r:Approximate methods|Mantel-Haenszel: trials used|.0f}} |
| Exact likelihood, common odds ratio | {{r:Exact conditional likelihood|Common odds ratio: odds ratio|.3f}} | {{r:Exact conditional likelihood|Common odds ratio: CI lower|.3f}} to {{r:Exact conditional likelihood|Common odds ratio: CI upper|.3f}} | | {{r:Exact conditional likelihood|Common odds ratio: trials used|.0f}} |
| Exact likelihood, normal random effects (ML) | {{r:Exact conditional likelihood|Normal random effects (ML): odds ratio|.3f}} | {{r:Exact conditional likelihood|Normal random effects (ML): CI lower|.3f}} to {{r:Exact conditional likelihood|Normal random effects (ML): CI upper|.3f}} | {{r:Exact conditional likelihood|Normal random effects (ML): tau^2|.3f}} | {{r:Exact conditional likelihood|Normal random effects (ML): trials used|.0f}} |

The exact-likelihood fits use one trial fewer than the other methods. One trial has no bleeding in either arm. Its table says nothing about the odds ratio, and `rma.glmm` leaves it out
(`drop00 = TRUE`); the two-step analysis keeps it, with a continuity correction.

### Two-step analysis and Mantel-Haenszel

{{table:Approximate methods}}

### Exact conditional likelihood

{{table:Exact conditional likelihood}}

### Likelihood of each trial

`llplot` with `measure = "OR"` draws the exact conditional likelihood of the log odds ratio for each trial, scaled to the same
area. Thick dark curves belong to precise trials, thin pale curves to small ones.

Python:

{{code:fig_llplot.py}}

![Python: likelihood of the log odds ratio in each trial](fig_llplot_py.png)

Julia:

{{code:fig_llplot.jl}}

![Julia: likelihood of the log odds ratio in each trial](fig_llplot_jl.png)

R (shown for reference, not run here):

{{code:fig_llplot.R}}

### A mixture in place of the normal distribution

The 1993 paper also estimates the distribution of the true log odds ratios without assuming a shape. The estimate is a
discrete distribution: a few support points with weights. The metafor project page fits it with the R package CAMAN, which has no
counterpart in Python or Julia and is not part of metafor. This page uses a simpler method of its own instead, written out in the
snippets above in all three languages:

1. Lay a fixed grid over the log odds ratio, from -3 to 3 in steps of 0.05 (121 points).
2. Compute the exact conditional likelihood of every trial at every grid point.
3. Start with equal weights and update only the weights with the EM algorithm, 5000 times. Weights of grid points that the data do not favour shrink toward zero.

What differs from CAMAN: the support points here can only sit on the grid, the number of components is not chosen by a
separate step, and there is no test of the number of components. The result is the nonparametric maximum likelihood estimate restricted to the grid, to the accuracy that
5000 EM steps give. The first row of the table recomputes the log-likelihood of the common odds ratio model with the same
own code, as a check that this code and `rma.glmm` use the same likelihood.

{{table:Grid mixture (own code)}}

## Compared with R

{{agreement}}

What lies behind the differences:

- The two-step analysis, the Mantel-Haenszel method and the grid mixture agree with R to rounding error.
- For the exact likelihood, the estimates, tau^2 and the log-likelihoods agree with R to about 1e-6. The standard errors
  differ in the fourth decimal, and with them the confidence and prediction intervals. These standard errors come from a
  numerically differentiated Hessian, and the three languages differentiate it differently. For the common odds ratio, Julia is closer to R (2e-5) than Python (2e-4).

## How to read it

- **All methods agree on the direction and on the uncertainty.** Every pooled odds ratio lies between {{r:Exact conditional likelihood|Normal random effects (ML): odds ratio|.2f}} and {{r:Approximate methods|Normal model, equal effects: odds ratio|.2f}}, and every
  95% interval includes 1. The data do not show a clear effect of the treatment on bleeding.
- **Mantel-Haenszel and the exact common odds ratio are nearly the same.** Both avoid the continuity correction; their odds ratios are {{r:Approximate methods|Mantel-Haenszel: odds ratio|.4f}} and {{r:Exact conditional likelihood|Common odds ratio: odds ratio|.4f}}.
  The two-step equal-effects estimate ({{r:Approximate methods|Normal model, equal effects: odds ratio|.4f}}) is a little closer to 1.
- **The exact likelihood finds more heterogeneity.** tau^2 is {{r:Approximate methods|Normal model, random effects (ML): tau^2|.3f}} in the two-step random-effects model and {{r:Exact conditional likelihood|Normal random effects (ML): tau^2|.3f}} with the exact
  likelihood. The prediction interval for the odds ratio in a new trial runs from {{r:Exact conditional likelihood|Normal random effects (ML): prediction interval lower (odds ratio)|.2f}} to {{r:Exact conditional likelihood|Normal random effects (ML): prediction interval upper (odds ratio)|.2f}}.
- **Is the heterogeneity needed?** The log-likelihood rises from {{r:Exact conditional likelihood|Common odds ratio: log-likelihood|.3f}} (common odds ratio) to {{r:Exact conditional likelihood|Normal random effects (ML): log-likelihood|.3f}} (normal random effects), a gain of
  about 0.69 for one extra parameter. Twice that gain is about 1.4, which is weak evidence for heterogeneity.
- **The mixture.** The grid mixture reaches a log-likelihood of {{r:Grid mixture (own code)|Mixture log-likelihood|.3f}}, higher than the normal model because it is free to take any shape.
  Its mean is {{r:Grid mixture (own code)|Mixture mean (log odds ratio)|.3f}} and its variance {{r:Grid mixture (own code)|Mixture variance|.3f}} on the log odds ratio scale. The weight collects in two places: {{r:Grid mixture (own code)|Weight within 0.1 of a log odds ratio of 0|.2f}} of it
  within 0.1 of a log odds ratio of 0 (the largest single weight, {{r:Grid mixture (own code)|Largest single weight|.2f}}, is at the grid point {{r:Grid mixture (own code)|Grid point with the largest weight|.2f}}), and {{r:Grid mixture (own code)|Weight within 0.2 of a log odds ratio of -1.1|.2f}} within 0.2 of
  a log odds ratio of -1.1, an odds ratio of about one third. In words: most trials look like no effect and about a fifth of the weight sits at a clear benefit.
  With 25 trials such a split is suggestive at best; the mixture has many more free parameters than the normal model.
- **Reading the likelihood plot.** A curve that is narrow and tall is a trial that pins the log odds ratio down. A curve
  that never comes down on one side is a trial with a zero cell: the likelihood is still defined, which is the point of the method.

## Not yet available

- In Julia, `llplot` did not accept the group sizes (`n1i`, `n2i`) in place of the two non-event cells when this page was written, so the figure script passes the four cells. It accepts both forms now (10 fresh cases agree with R to 2.2e-13); Python accepted both forms from the start.
- In R, `llplot` with `measure = "OR"` and `CM.EL` with its default settings need the BiasedUrn package, which was not installed. The R figure was therefore not produced; the R numbers for `CM.EL` use metafor's own density, as noted above.
- A nonparametric mixture model is not part of metafor in any of the three languages. The grid method on this page is a stand-in written for this page, not a package function.
- In Python and Julia, `rma.glmm` is fitted by the packages' own engine, with the numerical differences listed above.

## Credit

Inspired by the van Houwelingen et al. (1993) page of the metafor project wiki (https://www.metafor-project.org/doku.php/analyses:vanhouwelingen1993); see the original for the R version. The code, the figures and the text on this page were written for this project. The method is that of van Houwelingen, Zwinderman and Stijnen (1993), Statistics in Medicine, 12, 2273 to 2284.
