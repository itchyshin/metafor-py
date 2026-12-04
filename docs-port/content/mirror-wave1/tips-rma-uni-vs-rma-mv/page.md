# A comparison of rma() and rma.mv()

## Description

`rma()` fits the standard meta-analytic models (equal-effects, random-effects and mixed-effects meta-regression) with one heterogeneity parameter, tau^2. `rma.mv()` fits the much wider family of multilevel
and multivariate models. The two overlap: a standard random-effects model can be written as a model for the effect sizes with one random effect per study, and `rma.mv()` then has to return the
same answer. This page checks that overlap on the BCG vaccine trials (13 trials, log odds ratios) and points out where the two functions legitimately differ: the heterogeneity estimator (a
dedicated routine against a general optimiser), the available tests, and what each function reports. It runs R metafor 5.3-4, metafor for Python and metafor for Julia on the same data.

The data come from `dat.bcg` (Python: `metadat.load("dat.bcg")`; Julia: `Metadat.dat_bcg()`). Log risk ratios and their sampling variances are computed with `escalc`. The rows are not shown here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the equal-effects model with `rma(method = "FE")` and with `rma.mv()` without random effects.
2. Fit the random-effects model by REML with `rma()` and with `rma.mv()` using a random intercept for each trial (`random = ~ 1 | trial`); then the same by ML.
3. Fit a meta-regression on absolute latitude both ways.
4. Compare the tests available: z tests, t tests with k - p degrees of freedom, and the Knapp and Hartung adjustment (`test = "knha"`), which both functions accept.
5. Compare the log-likelihood and AIC.

### R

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

### Python

```python
# The same meta-analysis with rma() and with rma_mv(): the BCG vaccine trials (log odds ratios)
import numpy as np
import metadat
import metafor as mf

dat = metadat.load("dat.bcg", as_frame=True)
dat = mf.escalc(measure="OR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)
dat["study"] = np.arange(1, len(dat) + 1)   # one random effect per trial
y, v = dat["yi"], dat["vi"]

# 1. Equal-effects model: no random effects in rma_mv
fe_uni = mf.rma(y, v, data=dat, method="FE")
fe_mv  = mf.rma_mv(y, v, data=dat)

# 2. Random-effects model: tau^2 in rma() is sigma^2 of a trial-level random effect in rma_mv()
re_uni = mf.rma(y, v, data=dat, method="REML")
re_mv  = mf.rma_mv(y, v, random="~ 1 | study", data=dat, method="REML")

# 3. Same, estimated by maximum likelihood
ml_uni = mf.rma(y, v, data=dat, method="ML")
ml_mv  = mf.rma_mv(y, v, random="~ 1 | study", data=dat, method="ML")

# 4. Meta-regression on absolute latitude
mr_uni = mf.rma(y, v, mods="~ ablat", data=dat, method="REML")
mr_mv  = mf.rma_mv(y, v, mods="~ ablat", random="~ 1 | study", data=dat, method="REML")

# 5. Tests: z (default), t with k - p degrees of freedom, and the Knapp and Hartung adjustment
t_mv    = mf.rma_mv(y, v, random="~ 1 | study", data=dat, test="t")
knha    = mf.rma(y, v, data=dat, test="knha")
knha_mv = mf.rma_mv(y, v, random="~ 1 | study", data=dat, test="knha")
knha_mr = mf.rma(y, v, mods="~ ablat", data=dat, test="knha")
knha_mr_mv = mf.rma_mv(y, v, mods="~ ablat", random="~ 1 | study", data=dat, test="knha")

# 6. Log-likelihood and information criteria
ll_uni = mf.logLik(re_uni); ll_mv = mf.logLik(re_mv)
print(re_mv)
```

### Julia

```julia
# The same meta-analysis with rma() and with rma_mv(): the BCG vaccine trials (log odds ratios)
using Metafor, Metadat

bcg = Metadat.dat_bcg()
dat = escalc("OR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg, data = bcg)
dat.study = collect(1:nrow(dat))   # one random effect per trial
y, v = dat.yi, dat.vi

# 1. Equal-effects model: no random effects in rma_mv
fe_uni = rma(y, v; data = dat, method = "FE")
fe_mv  = rma_mv(y, v; data = dat)

# 2. Random-effects model: tau^2 in rma() is sigma^2 of a trial-level random effect in rma_mv()
re_uni = rma(y, v; data = dat, method = "REML")
re_mv  = rma_mv(y, v; random = "~ 1 | study", data = dat, method = "REML")

# 3. Same, estimated by maximum likelihood
ml_uni = rma(y, v; data = dat, method = "ML")
ml_mv  = rma_mv(y, v; random = "~ 1 | study", data = dat, method = "ML")

# 4. Meta-regression on absolute latitude
mr_uni = rma(y, v; mods = "~ ablat", data = dat, method = "REML")
mr_mv  = rma_mv(y, v; mods = "~ ablat", random = "~ 1 | study", data = dat, method = "REML")

# 5. Tests: z (default), t with k - p degrees of freedom, and the Knapp and Hartung adjustment
t_mv    = rma_mv(y, v; random = "~ 1 | study", data = dat, test = "t")
knha    = rma(y, v; data = dat, test = "knha")
knha_mv = rma_mv(y, v; random = "~ 1 | study", data = dat, test = "knha")
knha_mr = rma(y, v; mods = "~ ablat", data = dat, test = "knha")
knha_mr_mv = rma_mv(y, v; mods = "~ ablat", random = "~ 1 | study", data = dat, test = "knha")

# 6. Log-likelihood and information criteria
ll_uni = logLik(re_uni); ll_mv = logLik(re_mv)
println(re_mv)
```

The scripts that produced the saved results (`unimv.R`, `unimv.py`, `unimv.jl`) run these snippets and write the numbers to the results files.

## Results

### The two functions give the same model

The random-effects estimate of the mean log risk ratio is -0.7452 with `rma()` and -0.7452 with `rma.mv()` (REML), and the heterogeneity is 0.3378 (tau^2) and 0.3378 (the variance of the trial random effect).
In the equal-effects case the two functions agree to machine precision: -0.4361 with a standard error of 0.0423.

| Equal-effects model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma(): estimate | -0.436139 | -0.436139 | -0.436139 | 2.2e-16 | ok |
| rma.mv(): estimate | -0.436139 | -0.436139 | -0.436139 | 3.9e-16 | ok |
| rma(): standard error | 0.0422655 | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| rma.mv(): standard error | 0.0422655 | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| rma(): p value | 5.77962e-25 | 5.77962e-25 | 5.77962e-25 | 1.2e-38 | ok |
| rma.mv(): p value | 5.77962e-25 | 5.77962e-25 | 5.77962e-25 | 1.5e-38 | ok |
| rma(): QE | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |
| rma.mv(): QE | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |

| Random-effects model, REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma(): estimate | -0.745178 | -0.745178 | -0.745178 | 3.3e-16 | ok |
| rma.mv(): estimate | -0.745178 | -0.745178 | -0.745178 | 3.6e-12 | ok |
| rma(): standard error | 0.186028 | 0.186028 | 0.186028 | 3.1e-16 | ok |
| rma.mv(): standard error | 0.186028 | 0.186028 | 0.186028 | 9.6e-12 | ok |
| rma(): p value | 6.1826e-05 | 6.1826e-05 | 6.1826e-05 | 1.8e-19 | ok |
| rma.mv(): p value | 6.18263e-05 | 6.18263e-05 | 6.18263e-05 | 4.9e-14 | ok |
| rma(): tau^2 | 0.337772 | 0.337772 | 0.337772 | 3.9e-16 | ok |
| rma.mv(): sigma^2 of the trial random effect | 0.337772 | 0.337772 | 0.337772 | 4.3e-11 | ok |
| rma(): QE | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |
| rma.mv(): QE | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |
| rma(): QM | 16.0459 | 16.0459 | 16.0459 | 1.8e-14 | ok |
| rma.mv(): QM | 16.0459 | 16.0459 | 16.0459 | 1.5e-09 | ok |

| Random-effects model, ML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma(): estimate | -0.741967 | -0.741967 | -0.741967 | 7.8e-16 | ok |
| rma.mv(): estimate | -0.741967 | -0.741967 | -0.741967 | 7.0e-12 | ok |
| rma(): standard error | 0.177953 | 0.177953 | 0.177953 | 2.5e-16 | ok |
| rma.mv(): standard error | 0.177953 | 0.177953 | 0.177953 | 1.7e-11 | ok |
| rma(): p value | 3.05342e-05 | 3.05342e-05 | 3.05342e-05 | 2.2e-19 | ok |
| rma.mv(): p value | 3.05344e-05 | 3.05344e-05 | 3.05344e-05 | 4.7e-14 | ok |
| rma(): tau^2 | 0.302457 | 0.302457 | 0.302457 | 1.1e-16 | ok |
| rma.mv(): sigma^2 of the trial random effect | 0.302457 | 0.302457 | 0.302457 | 7.0e-11 | ok |
| rma(): QE | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |
| rma.mv(): QE | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |

| Meta-regression on absolute latitude (REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma(): intercept | 0.301034 | 0.301034 | 0.301034 | 1.7e-15 | ok |
| rma.mv(): intercept | 0.301045 | 0.301045 | 0.301045 | 4.9e-12 | ok |
| rma(): intercept standard error | 0.214649 | 0.214649 | 0.214649 | 3.1e-16 | ok |
| rma.mv(): intercept standard error | 0.214628 | 0.214628 | 0.214628 | 9.3e-12 | ok |
| rma(): intercept p value | 0.16078 | 0.16078 | 0.16078 | 1.6e-15 | ok |
| rma.mv(): intercept p value | 0.160725 | 0.160725 | 0.160725 | 2.5e-11 | ok |
| rma(): slope | -0.0315336 | -0.0315336 | -0.0315336 | 5.6e-17 | ok |
| rma.mv(): slope | -0.0315338 | -0.0315338 | -0.0315338 | 9.5e-14 | ok |
| rma(): slope standard error | 0.00627637 | 0.00627637 | 0.00627637 | 5.2e-18 | ok |
| rma.mv(): slope standard error | 0.0062758 | 0.0062758 | 0.0062758 | 2.5e-13 | ok |
| rma(): slope p value | 5.05589e-07 | 5.05589e-07 | 5.05589e-07 | 3.4e-20 | ok |
| rma.mv(): slope p value | 5.04308e-07 | 5.04308e-07 | 5.04308e-07 | 5.8e-16 | ok |
| rma(): residual tau^2 | 0.0504467 | 0.0504467 | 0.0504467 | 5.6e-17 | ok |
| rma.mv(): residual sigma^2 | 0.0504331 | 0.0504331 | 0.0504331 | 6.1e-12 | ok |
| rma(): QM | 25.2424 | 25.2424 | 25.2424 | 9.2e-14 | ok |
| rma.mv(): QM | 25.2473 | 25.2473 | 25.2473 | 2.2e-09 | ok |
| rma(): QE | 25.0954 | 25.0954 | 25.0954 | 7.1e-14 | ok |
| rma.mv(): QE | 25.0954 | 25.0954 | 25.0954 | 3.2e-14 | ok |

### Tests and intervals

`rma.mv()` defaults to z tests; `test = "t"` gives t tests with k - p degrees of freedom (12 here), which widens the interval to (-1.1505, -0.3399) but leaves the standard error unchanged (0.1860).
The Knapp and Hartung adjustment goes further: it rescales the variance of the estimate, so the standard error changes to 0.1867 and the interval to (-1.1520, -0.3383) with `rma(test = "knha")`. `rma.mv(test = "knha")` accepts the same option in R, Python and Julia and gives the same standard error (0.1867); in R it issues a warning that the use of the adjustment in `rma.mv()` is experimental. The two functions differ by 5.4e-09 in that standard error, again optimiser tolerance. In the meta-regression the adjusted standard errors of the two functions also match, and the t reference distribution uses k - p = 11 degrees of freedom.

| Tests and confidence intervals for the mean (random-effects, REML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma.mv() with test = "z": standard error | 0.186028 | 0.186028 | 0.186028 | 9.6e-12 | ok |
| rma.mv() with test = "z": p value | 6.18263e-05 | 6.18263e-05 | 6.18263e-05 | 4.9e-14 | ok |
| rma.mv() with test = "z": lower confidence bound | -1.10979 | -1.10979 | -1.10979 | 2.2e-11 | ok |
| rma.mv() with test = "t": p value | 0.00174363 | 0.00174363 | 0.00174363 | 5.9e-13 | ok |
| rma.mv() with test = "t": lower confidence bound | -1.1505 | -1.1505 | -1.1505 | 2.4e-11 | ok |
| rma.mv() with test = "t": upper confidence bound | -0.339858 | -0.339858 | -0.339858 | 1.7e-11 | ok |
| rma.mv() with test = "t": degrees of freedom | 12 | 12 | 12 | 0 | ok |
| rma() with test = "knha": standard error | 0.186726 | 0.186726 | 0.186726 | 3.3e-16 | ok |
| rma() with test = "knha": p value | 0.00179127 | 0.00179127 | 0.00179127 | 4.6e-18 | ok |
| rma() with test = "knha": lower confidence bound | -1.15202 | -1.15202 | -1.15202 | 7.1e-13 | ok |
| rma() with test = "knha": upper confidence bound | -0.338336 | -0.338336 | -0.338336 | 7.1e-13 | ok |
| rma() with test = "knha": degrees of freedom | 12 | 12 | 12 | 0 | ok |
| rma.mv() with test = "knha": standard error | 0.186726 | 0.186726 | 0.186726 | 8.1e-13 | ok |
| rma.mv() with test = "knha": p value | 0.00179127 | 0.00179127 | 0.00179127 | 5.9e-15 | ok |
| rma.mv() with test = "knha": lower confidence bound | -1.15202 | -1.15202 | -1.15202 | 5.7e-12 | ok |
| rma.mv() with test = "knha": upper confidence bound | -0.338336 | -0.338336 | -0.338336 | 1.8e-12 | ok |
| rma.mv() with test = "knha": degrees of freedom | 12 | 12 | 12 | 0 | ok |

| Knapp and Hartung adjustment in the meta-regression on absolute latitude | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma(): intercept standard error | 0.257092 | 0.257092 | 0.257092 | 5.6e-17 | ok |
| rma.mv(): intercept standard error | 0.257077 | 0.257077 | 0.257077 | 6.7e-12 | ok |
| rma(): intercept p value | 0.266372 | 0.266372 | 0.266372 | 2.5e-15 | ok |
| rma.mv(): intercept p value | 0.26633 | 0.26633 | 0.26633 | 1.9e-11 | ok |
| rma(): slope standard error | 0.00751743 | 0.00751743 | 0.00751743 | 8.7e-18 | ok |
| rma.mv(): slope standard error | 0.00751704 | 0.00751704 | 0.00751704 | 1.8e-13 | ok |
| rma(): slope p value | 0.00149884 | 0.00149884 | 0.00149884 | 2.5e-17 | ok |
| rma.mv(): slope p value | 0.00149822 | 0.00149822 | 0.00149822 | 2.8e-13 | ok |
| rma(): degrees of freedom | 11 | 11 | 11 | 0 | ok |
| rma.mv(): degrees of freedom | 11 | 11 | 11 | 0 | ok |
| rma(): QM (F-scaled) | 17.5958 | 17.5958 | 17.5958 | 6.8e-14 | ok |
| rma.mv(): QM (F-scaled) | 17.5978 | 17.5978 | 17.5978 | 9.4e-10 | ok |

### Likelihood

The REML log-likelihood is -12.5757 in both functions, so models fitted by the two can be compared with the same information criteria (AIC 29.151).

| Likelihood-based quantities (REML fits) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rma(): log-likelihood | -12.5757 | -12.5757 | -12.5757 | 2.8e-14 | ok |
| rma.mv(): log-likelihood | -12.5757 | -12.5757 | -12.5757 | 4.6e-14 | ok |
| rma(): AIC | 29.1513 | 29.1513 | 29.1513 | 4.3e-14 | ok |
| rma.mv(): AIC | 29.1513 | 29.1513 | 29.1513 | 7.1e-15 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 81 quantities. The largest absolute difference from R in any of them is 2.2e-09; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder.
The `rma.mv()` rows agree with R a little less closely than the `rma()` rows (by up to about 2.2e-09), because `rma.mv()` estimates the variance component with a general numerical optimiser, so the Python and Julia copies, which use their own optimiser, stop at a
slightly different point than R does; `rma()` uses a closed-form or a short iterative routine for tau^2 that reproduces R almost exactly.

## How to read it

- **Same model, slightly different numbers.** Within R itself, `rma()` and `rma.mv()` differ in the seventh decimal for tau^2 (0.33777205 against 0.33777233, difference 2.9e-07) and in the estimate (2.4e-08). This is optimiser tolerance, not a modelling difference.
- **Where the two functions are the same model.** Whenever the model is "one random effect per observation plus sampling variance", `rma.mv(yi, vi, random = ~ 1 | id)` reproduces `rma()`. The equal-effects model is `rma.mv()` with no `random` argument.
- **Where they differ.** `rma()` reports I^2 and H^2 (92.07 percent for these data) and offers the DerSimonian-Laird, Hunter-Schmidt and other tau^2 estimators, and `permutest`; `rma.mv()` does none of these. Both accept `test = "knha"`, but in `rma.mv()` it is flagged as experimental. `rma.mv()` handles several random effects, correlated sampling errors (a full V matrix) and structured variance components that `rma()` cannot.
- **Why REML and ML in `rma.mv()`.** Only the likelihood-based estimators are available there, which is why the table compares REML and ML. For tau^2 estimators such as DL or PM you need `rma()`.
- **Which to use.** For a standard model use `rma()`: it is faster, gives the full set of heterogeneity statistics, and offers more tau^2 estimators. Move to `rma.mv()` when the data have a structure (several estimates per study, dependent sampling errors, nested levels).

## Not yet available

Nothing needed for this page is missing from R, Python or Julia. The Knapp and Hartung adjustment works in `rma.mv()` in all three languages (R warns that it is experimental); what `rma.mv()` lacks, in R as much as in the other two, are the tau^2 estimators other than REML and ML, I^2 and H^2, and `permutest`.

## Reproducibility

The R script was run twice from scratch and wrote byte-identical results files, so there is no run-to-run spread to report. All values on this page come from one run of each script.

## Credit

Inspired by the "A Comparison of rma.uni() and rma.mv()" page of the metafor project documentation, https://www.metafor-project.org/doku.php/tips:rma.uni_vs_rma.mv; see the original for the R version. The text, code and examples on this page were written for this project.
