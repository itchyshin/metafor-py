# Numbers checked against R: A comparison of rma() and rma.mv()

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / A comparison of rma() and rma.mv()</p>
```

This page is for readers who want to see how closely the numbers of [A comparison of rma() and rma.mv()](../../notes/rma-uni-vs-rma-mv.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: A comparison of rma() and rma.mv()](../../notes/rma-uni-vs-rma-mv.md)

```{raw} html
<p class="count-line" data-n="81" data-big="1.4e-09" data-bad="0"><strong>Values listed on this page: 81</strong> (Python beside R, in the tables below). Largest difference 1.4e-09; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# The same meta-analysis with rma() and with rma.mv(): the BCG vaccine trials (log odds ratios)
library(metafor)
dat <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
dat$study <- seq_len(nrow(dat))   # one random effect per trial

# 1. Equal-effects model: no random effects in rma.mv
fe_uni <- rma(yi, vi, data = dat, method = "FE")
fe_mv  <- rma.mv(yi, vi, data = dat)

# 2. Random-effects model: tau^2 in rma() is sigma^2 of a trial-level random effect in rma.mv()
re_uni <- rma(yi, vi, data = dat, method = "REML")
re_mv  <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, method = "REML")

# 3. Same, estimated by maximum likelihood
ml_uni <- rma(yi, vi, data = dat, method = "ML")
ml_mv  <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, method = "ML")

# 4. Meta-regression on absolute latitude
mr_uni <- rma(yi, vi, mods = ~ ablat, data = dat, method = "REML")
mr_mv  <- rma.mv(yi, vi, mods = ~ ablat, random = ~ 1 | study, data = dat, method = "REML")

# 5. Tests: z (default), t with k - p degrees of freedom, and the Knapp and Hartung adjustment
t_mv    <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, test = "t")
knha    <- rma(yi, vi, data = dat, test = "knha")
knha_mv <- rma.mv(yi, vi, random = ~ 1 | study, data = dat, test = "knha")   # warns that it is experimental
knha_mr <- rma(yi, vi, mods = ~ ablat, data = dat, test = "knha")
knha_mr_mv <- rma.mv(yi, vi, mods = ~ ablat, random = ~ 1 | study, data = dat, test = "knha")

# 6. Log-likelihood and information criteria
ll_uni <- logLik(re_uni); ll_mv <- logLik(re_mv)
re_mv
```

## Python beside R

### The two functions give the same model

| Equal-effects model | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma(): estimate | -0.436139 | -0.436139 | 1.1e-16 | ok |
| rma.mv(): estimate | -0.436139 | -0.436139 | 1.7e-16 | ok |
| rma(): standard error | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| rma.mv(): standard error | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| rma(): p value | 5.77962e-25 | 5.77962e-25 | 1.2e-38 | ok |
| rma.mv(): p value | 5.77962e-25 | 5.77962e-25 | 1.5e-38 | ok |
| rma(): QE | 163.165 | 163.165 | 2.0e-13 | ok |
| rma.mv(): QE | 163.165 | 163.165 | 2.0e-13 | ok |

| Random-effects model, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma(): estimate | -0.745178 | -0.745178 | 3.3e-16 | ok |
| rma.mv(): estimate | -0.745178 | -0.745178 | 3.3e-12 | ok |
| rma(): standard error | 0.186028 | 0.186028 | 3.1e-16 | ok |
| rma.mv(): standard error | 0.186028 | 0.186028 | 8.9e-12 | ok |
| rma(): p value | 6.1826e-05 | 6.1826e-05 | 1.8e-19 | ok |
| rma.mv(): p value | 6.18263e-05 | 6.18263e-05 | 4.6e-14 | ok |
| rma(): tau^2 | 0.337772 | 0.337772 | 2.8e-16 | ok |
| rma.mv(): sigma^2 of the trial random effect | 0.337772 | 0.337772 | 4.0e-11 | ok |
| rma(): QE | 163.165 | 163.165 | 2.0e-13 | ok |
| rma.mv(): QE | 163.165 | 163.165 | 2.0e-13 | ok |
| rma(): QM | 16.0459 | 16.0459 | 1.8e-14 | ok |
| rma.mv(): QM | 16.0459 | 16.0459 | 1.4e-09 | ok |

| Random-effects model, ML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma(): estimate | -0.741967 | -0.741967 | 6.7e-16 | ok |
| rma.mv(): estimate | -0.741967 | -0.741967 | 7.0e-12 | ok |
| rma(): standard error | 0.177953 | 0.177953 | 2.5e-16 | ok |
| rma.mv(): standard error | 0.177953 | 0.177953 | 1.7e-11 | ok |
| rma(): p value | 3.05342e-05 | 3.05342e-05 | 2.2e-19 | ok |
| rma.mv(): p value | 3.05344e-05 | 3.05344e-05 | 4.7e-14 | ok |
| rma(): tau^2 | 0.302457 | 0.302457 | 1.1e-16 | ok |
| rma.mv(): sigma^2 of the trial random effect | 0.302457 | 0.302457 | 7.0e-11 | ok |
| rma(): QE | 163.165 | 163.165 | 2.0e-13 | ok |
| rma.mv(): QE | 163.165 | 163.165 | 2.0e-13 | ok |

| Meta-regression on absolute latitude (REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma(): intercept | 0.301034 | 0.301034 | 7.8e-16 | ok |
| rma.mv(): intercept | 0.301045 | 0.301045 | 1.1e-12 | ok |
| rma(): intercept standard error | 0.214649 | 0.214649 | 1.9e-16 | ok |
| rma.mv(): intercept standard error | 0.214628 | 0.214628 | 2.1e-12 | ok |
| rma(): intercept p value | 0.16078 | 0.16078 | 5.6e-16 | ok |
| rma.mv(): intercept p value | 0.160725 | 0.160725 | 5.7e-12 | ok |
| rma(): slope | -0.0315336 | -0.0315336 | 3.5e-17 | ok |
| rma.mv(): slope | -0.0315338 | -0.0315338 | 2.2e-14 | ok |
| rma(): slope standard error | 0.00627637 | 0.00627637 | 1.7e-18 | ok |
| rma.mv(): slope standard error | 0.0062758 | 0.0062758 | 5.8e-14 | ok |
| rma(): slope p value | 5.05589e-07 | 5.05589e-07 | 3.4e-20 | ok |
| rma.mv(): slope p value | 5.04308e-07 | 5.04308e-07 | 1.3e-16 | ok |
| rma(): residual tau^2 | 0.0504467 | 0.0504467 | 0 | ok |
| rma.mv(): residual sigma^2 | 0.0504331 | 0.0504331 | 1.4e-12 | ok |
| rma(): QM | 25.2424 | 25.2424 | 8.9e-14 | ok |
| rma.mv(): QM | 25.2473 | 25.2473 | 5.0e-10 | ok |
| rma(): QE | 25.0954 | 25.0954 | 7.1e-14 | ok |
| rma.mv(): QE | 25.0954 | 25.0954 | 2.8e-14 | ok |

### Tests and intervals

| Tests and confidence intervals for the mean (random-effects, REML) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma.mv() with test = "z": standard error | 0.186028 | 0.186028 | 8.9e-12 | ok |
| rma.mv() with test = "z": p value | 6.18263e-05 | 6.18263e-05 | 4.6e-14 | ok |
| rma.mv() with test = "z": lower confidence bound | -1.10979 | -1.10979 | 2.1e-11 | ok |
| rma.mv() with test = "t": p value | 0.00174363 | 0.00174363 | 5.5e-13 | ok |
| rma.mv() with test = "t": lower confidence bound | -1.1505 | -1.1505 | 2.4e-11 | ok |
| rma.mv() with test = "t": upper confidence bound | -0.339858 | -0.339858 | 1.7e-11 | ok |
| rma.mv() with test = "t": degrees of freedom | 12 | 12 | 0 | ok |
| rma() with test = "knha": standard error | 0.186726 | 0.186726 | 3.3e-16 | ok |
| rma() with test = "knha": p value | 0.00179127 | 0.00179127 | 4.6e-18 | ok |
| rma() with test = "knha": lower confidence bound | -1.15202 | -1.15202 | 7.1e-13 | ok |
| rma() with test = "knha": upper confidence bound | -0.338336 | -0.338336 | 7.1e-13 | ok |
| rma() with test = "knha": degrees of freedom | 12 | 12 | 0 | ok |
| rma.mv() with test = "knha": standard error | 0.186726 | 0.186726 | 7.6e-13 | ok |
| rma.mv() with test = "knha": p value | 0.00179127 | 0.00179127 | 5.5e-15 | ok |
| rma.mv() with test = "knha": lower confidence bound | -1.15202 | -1.15202 | 5.7e-12 | ok |
| rma.mv() with test = "knha": upper confidence bound | -0.338336 | -0.338336 | 9.8e-13 | ok |
| rma.mv() with test = "knha": degrees of freedom | 12 | 12 | 0 | ok |

| Knapp and Hartung adjustment in the meta-regression on absolute latitude | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma(): intercept standard error | 0.257092 | 0.257092 | 5.6e-17 | ok |
| rma.mv(): intercept standard error | 0.257077 | 0.257077 | 1.5e-12 | ok |
| rma(): intercept p value | 0.266372 | 0.266372 | 1.4e-15 | ok |
| rma.mv(): intercept p value | 0.26633 | 0.26633 | 4.4e-12 | ok |
| rma(): slope standard error | 0.00751743 | 0.00751743 | 6.1e-18 | ok |
| rma.mv(): slope standard error | 0.00751704 | 0.00751704 | 4.1e-14 | ok |
| rma(): slope p value | 0.00149884 | 0.00149884 | 2.1e-17 | ok |
| rma.mv(): slope p value | 0.00149822 | 0.00149822 | 6.5e-14 | ok |
| rma(): degrees of freedom | 11 | 11 | 0 | ok |
| rma.mv(): degrees of freedom | 11 | 11 | 0 | ok |
| rma(): QM (F-scaled) | 17.5958 | 17.5958 | 5.7e-14 | ok |
| rma.mv(): QM (F-scaled) | 17.5978 | 17.5978 | 2.1e-10 | ok |

### Likelihood

| Likelihood-based quantities (REML fits) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| rma(): log-likelihood | -12.5757 | -12.5757 | 2.8e-14 | ok |
| rma.mv(): log-likelihood | -12.5757 | -12.5757 | 4.6e-14 | ok |
| rma(): AIC | 29.1513 | 29.1513 | 4.3e-14 | ok |
| rma.mv(): AIC | 29.1513 | 29.1513 | 7.1e-15 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 81 quantities. The largest absolute difference from R in any of them is at most 2.2e-09; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder.
The `rma.mv()` rows agree with R a little less closely than the `rma()` rows (by up to about 2.2e-09), because `rma.mv()` estimates the variance component with a general numerical optimiser, so the Python copy, which uses its own optimiser, stops at a
slightly different point than R does; `rma()` uses a closed-form or a short iterative routine for tau^2 that reproduces R almost exactly.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
