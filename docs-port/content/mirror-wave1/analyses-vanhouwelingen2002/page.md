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

```r
# From a univariate to a bivariate random-effects model (13 BCG vaccine trials)
library(metafor)

## Part 1: log odds ratios
dat <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994)
ee <- rma(yi, vi, data = dat, method = "EE")   # equal effects
ml <- rma(yi, vi, data = dat, method = "ML")   # random effects, maximum likelihood
ci_tau2 <- confint(ml, type = "PL")            # profile likelihood interval for tau^2
pred <- predict(ml, transf = exp)              # pooled odds ratio with prediction interval

## Part 2: the two arms as a bivariate outcome
long <- to.long(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994)
long$arm <- ifelse(long$group == 1, "vaccinated", "control")
long <- escalc(measure = "PLO", xi = out1, mi = out2, data = long)             # log odds of tuberculosis per arm
biv <- rma.mv(yi, vi, mods = ~ 0 + arm, random = ~ arm | study, struct = "UN", data = long, method = "ML")

# Regression of the vaccinated-arm log odds on the control-arm log odds, from the estimated covariance matrix
line <- matreg(y = 2, x = 1, R = biv$G, cov = TRUE, means = coef(biv), n = biv$g.levels.comb.k)

# Difference between the arms (the pooled log odds ratio implied by the bivariate model)
arm_diff <- predict(biv, newmods = c(-1, 1))

## Part 3: latitude as a moderator
reg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML")
reg_knha <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML", test = "knha")
biv_reg <- rma.mv(yi, vi, mods = ~ 0 + arm + arm:ablat, random = ~ arm | study, struct = "UN", data = long, method = "ML")

## Part 4: the same idea with binomial likelihoods (random study intercepts, random treatment effect)
glmm <- rma.glmm(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994, model = "UM.RS", nAGQ = 1)
```

### Python

```python
# From a univariate to a bivariate random-effects model (13 BCG vaccine trials)
import numpy as np
import pandas as pd
import metadat
import metafor as mf

## Part 1: log odds ratios
raw = metadat.load("dat.colditz1994", as_frame=True)
tabs = dict(ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])
dat = mf.escalc(measure="OR", data=raw, **tabs)
ee = mf.rma(dat["yi"], dat["vi"], method="EE")   # equal effects
ml = mf.rma(dat["yi"], dat["vi"], method="ML")   # random effects, maximum likelihood
ci_tau2 = mf.confint(ml, type="PL")              # profile likelihood interval for tau^2
pred = mf.predict(ml, transf=np.exp)             # pooled odds ratio with prediction interval

## Part 2: the two arms as a bivariate outcome
tl = mf.to_long(measure="OR", data=raw, **tabs)                                # two rows per trial
long = pd.DataFrame({"study": tl["study"].values.astype(int), "group": tl["group"].values.astype(int),
                     "out1": tl["out1"], "out2": tl["out2"], "ablat": tl["ablat"]})
long["arm"] = np.where(long["group"] == 1, "vaccinated", "control")
long = mf.escalc(measure="PLO", xi=long["out1"], mi=long["out2"], data=long)   # log odds of tuberculosis per arm
biv = mf.rma_mv(long["yi"], long["vi"], mods="~ 0 + arm", random="~ arm | study", struct="UN", data=long, method="ML")

# Regression of the vaccinated-arm log odds on the control-arm log odds, from the estimated covariance matrix
line = mf.matreg(y=2, x=[1], R=biv.G, cov=True, means=biv.beta, n=biv.g_levels_comb_k)

# Difference between the arms (the pooled log odds ratio implied by the bivariate model)
arm_diff = mf.predict(biv, newmods=[-1, 1])

## Part 3: latitude as a moderator
reg = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML")
reg_knha = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML", test="knha")
biv_reg = mf.rma_mv(long["yi"], long["vi"], mods="~ 0 + arm + arm:ablat", random="~ arm | study", struct="UN",
                    data=long, method="ML")

## Part 4: the same idea with binomial likelihoods (random study intercepts, random treatment effect)
glmm = mf.rma_glmm(measure="OR", model="UM.RS", nAGQ=1, **tabs)
```

### Julia

```julia
# From a univariate to a bivariate random-effects model (13 BCG vaccine trials)
using Metafor
using Metadat

## Part 1: log odds ratios
raw = Metadat.dat_colditz1994()
tabs = (ai = raw.tpos, bi = raw.tneg, ci = raw.cpos, di = raw.cneg)
dat = escalc("OR"; tabs...)
ee = rma(dat.yi, dat.vi; method = "EE")   # equal effects
ml = rma(dat.yi, dat.vi; method = "ML")   # random effects, maximum likelihood
ci_tau2 = confint(ml; type = "PL")        # profile likelihood interval for tau^2
pred = predict(ml; transf = exp)          # pooled odds ratio with prediction interval

## Part 2: the two arms as a bivariate outcome
tl = to_long("OR"; ai = :tpos, bi = :tneg, ci = :cpos, di = :cneg, data = raw)   # two rows per trial
col(x) = x isa Metafor.RFactor ? parse.(Int, string.(Metafor.Reshape.labels(x))) : collect(x)
long = (study = col(tl["study"]), group = col(tl["group"]), out1 = col(tl["out1"]), out2 = col(tl["out2"]),
        ablat = col(tl["ablat"]))
long = merge(long, (arm = [g == 1 ? "vaccinated" : "control" for g in long.group],))
es = escalc("PLO"; xi = long.out1, mi = long.out2)                               # log odds of tuberculosis per arm
long = merge(long, (yi = es.yi, vi = es.vi))
biv = rma_mv(long.yi, long.vi; mods = "~ 0 + arm", random = "~ arm | study", struct_ = "UN", data = long, method = "ML")

# Regression of the vaccinated-arm log odds on the control-arm log odds, from the estimated covariance matrix
line = matreg(2, [1]; R = biv.G, cov = true, means = biv.beta, n = biv.g_levels_comb_k)

# Difference between the arms (the pooled log odds ratio implied by the bivariate model)
arm_diff = predict(biv; newmods = [-1 1])

## Part 3: latitude as a moderator
wide = merge(raw, (yi = dat.yi, vi = dat.vi))
reg = rma(wide.yi, wide.vi; mods = "~ ablat", data = wide, method = "ML")
reg_knha = rma(wide.yi, wide.vi; mods = "~ ablat", data = wide, method = "ML", test = "knha")
biv_reg = rma_mv(long.yi, long.vi; mods = "~ 0 + arm + arm:ablat", random = "~ arm | study", struct_ = "UN",
                 data = long, method = "ML")

## Part 4: the same idea with binomial likelihoods (random study intercepts, random treatment effect)
glmm = rma_glmm(; measure = "OR", model = "UM.RS", nAGQ = 1, tabs...)
```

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
| Pooled log odds ratio, equal effects | -0.4361 (standard error 0.0423) |
| Pooled log odds ratio, random effects (ML) | -0.7420 (standard error 0.1780) |
| tau^2 with profile likelihood interval | 0.3025 (0.1151 to 0.8937) |
| Pooled odds ratio, 95% confidence interval | 0.476 (0.336 to 0.675) |
| 95% prediction interval for the odds ratio | 0.153 to 1.478 |
| Bivariate model: mean log odds, control and vaccinated | -4.0960 and -4.8337 |
| Bivariate model: between-trial variances and correlation | 2.4073, 1.4314, correlation 0.9467 |
| Slope of vaccinated on control log odds | 0.7300 (0.5651 to 0.8948) |
| Latitude slope of the log odds ratio, per degree | -0.0327 |

### Univariate models for the log odds ratio

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Equal effects: estimate | -0.436139 | -0.436139 | -0.436139 | 2.2e-16 | ok |
| Equal effects: standard error | 0.0422655 | 0.0422655 | 0.0422655 | 3.5e-17 | ok |
| Random effects (ML): estimate | -0.741967 | -0.741967 | -0.741967 | 7.8e-16 | ok |
| Random effects (ML): standard error | 0.177953 | 0.177953 | 0.177953 | 2.5e-16 | ok |
| Random effects (ML): CI lower | -1.09075 | -1.09075 | -1.09075 | 1.3e-15 | ok |
| Random effects (ML): CI upper | -0.393185 | -0.393185 | -0.393185 | 1.8e-15 | ok |
| tau^2 (ML) | 0.302457 | 0.302457 | 0.302457 | 1.1e-16 | ok |
| tau^2: profile likelihood CI lower | 0.115103 | 0.115103 | 0.115103 | 3.5e-16 | ok |
| tau^2: profile likelihood CI upper | 0.893707 | 0.893707 | 0.893707 | 1.3e-15 | ok |
| Log-likelihood (ML) | -13.0728 | -13.0728 | -13.0728 | 4.1e-14 | ok |
| Q statistic | 163.165 | 163.165 | 163.165 | 2.0e-13 | ok |
| Pooled odds ratio | 0.476176 | 0.476176 | 0.476176 | 1.7e-16 | ok |
| Odds ratio: CI lower | 0.335965 | 0.335965 | 0.335965 | 5.6e-16 | ok |
| Odds ratio: CI upper | 0.674904 | 0.674904 | 0.674904 | 1.2e-15 | ok |
| Odds ratio: prediction interval lower | 0.153371 | 0.153371 | 0.153371 | 3.9e-16 | ok |
| Odds ratio: prediction interval upper | 1.4784 | 1.4784 | 1.4784 | 3.6e-15 | ok |

### Bivariate model for the two arms

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Mean log odds, control arm: estimate | -4.09597 | -4.09597 | -4.09597 | 4.8e-12 | ok |
| Mean log odds, control arm: standard error | 0.434698 | 0.434698 | 0.434698 | 2.0e-10 | ok |
| Mean log odds, vaccinated arm: estimate | -4.83374 | -4.83374 | -4.83374 | 9.9e-12 | ok |
| Mean log odds, vaccinated arm: standard error | 0.339617 | 0.339617 | 0.339617 | 1.8e-10 | ok |
| Between-trial variance, control arm | 2.40733 | 2.40733 | 2.40733 | 2.3e-09 | ok |
| Between-trial variance, vaccinated arm | 1.43137 | 1.43137 | 1.43137 | 1.5e-09 | ok |
| Between-trial correlation of the two arms | 0.946691 | 0.946691 | 0.946691 | 6.1e-11 | ok |
| Log-likelihood | -33.0879 | -33.0879 | -33.0879 | 7.1e-15 | ok |
| Difference of the two means (log odds ratio) | -0.737769 | -0.737769 | -0.737769 | 1.5e-11 | ok |
| Difference: standard error | 0.179739 | 0.179739 | 0.179739 | 9.3e-12 | ok |
| Difference: CI lower | -1.09005 | -1.09005 | -1.09005 | 4.3e-12 | ok |
| Difference: CI upper | -0.385488 | -0.385488 | -0.385488 | 3.3e-11 | ok |

### Regression of the vaccinated arm on the control arm

`matreg` takes the estimated 2 x 2 covariance matrix of the true log odds, the two estimated means and the number of trials,
and returns the regression line that this covariance matrix implies. The inference treats the matrix as if it were a sample covariance matrix of 13 observed pairs,
so the standard errors are approximate.

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Intercept | -1.84373 | -1.84373 | -1.84373 | 3.9e-10 | ok |
| Intercept: standard error | 0.326458 | 0.326458 | 0.326458 | 1.4e-10 | ok |
| Slope | 0.729989 | 0.729989 | 0.729989 | 9.1e-11 | ok |
| Slope: standard error | 0.0748962 | 0.0748962 | 0.0748962 | 3.7e-11 | ok |
| Slope: CI lower | 0.565144 | 0.565144 | 0.565144 | 1.7e-10 | ok |
| Slope: CI upper | 0.894834 | 0.894834 | 0.894834 | 9.6e-12 | ok |

### Latitude in the univariate model

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Intercept | 0.370954 | 0.370954 | 0.370954 | 1.2e-15 | ok |
| Slope per degree | -0.0327207 | -0.0327207 | -0.0327207 | 6.9e-18 | ok |
| Intercept: standard error (z test) | 0.1061 | 0.1061 | 0.1061 | 3.9e-16 | ok |
| Slope: standard error (z test) | 0.00337471 | 0.00337471 | 0.00337471 | 1.4e-17 | ok |
| Slope: p value (z test) | 3.13967e-22 | 3.13967e-22 | 3.13967e-22 | 9.9e-35 | ok |
| Intercept: standard error (Knapp-Hartung) | 0.154164 | 0.154164 | 0.154164 | 7.8e-16 | ok |
| Slope: standard error (Knapp-Hartung) | 0.00490349 | 0.00490349 | 0.00490349 | 1.0e-17 | ok |
| Slope: p value (Knapp-Hartung) | 3.50121e-05 | 3.50121e-05 | 3.50121e-05 | 7.9e-19 | ok |
| Residual tau^2 (ML) | 0.00402531 | 0.00402531 | 0.00402531 | 9.4e-17 | ok |
| Log-likelihood | -6.96343 | -6.96343 | -6.96343 | 4.4e-15 | ok |

### Latitude in the bivariate model

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Intercept, control arm: estimate | -6.50866 | -6.50866 | -6.50866 | 7.4e-11 | ok |
| Intercept, control arm: standard error | 0.793564 | 0.793564 | 0.793564 | 2.1e-09 | ok |
| Intercept, vaccinated arm: estimate | -6.11712 | -6.11712 | -6.11712 | 7.9e-11 | ok |
| Intercept, vaccinated arm: standard error | 0.809043 | 0.809043 | 0.809043 | 2.1e-09 | ok |
| Slope per degree, control arm: estimate | 0.0724632 | 0.0724632 | 0.0724632 | 1.3e-12 | ok |
| Slope per degree, control arm: standard error | 0.0219207 | 0.0219207 | 0.0219207 | 5.7e-11 | ok |
| Slope per degree, vaccinated arm: estimate | 0.0391337 | 0.0391337 | 0.0391337 | 1.5e-12 | ok |
| Slope per degree, vaccinated arm: standard error | 0.0223996 | 0.0223996 | 0.0223996 | 5.9e-11 | ok |
| Between-trial variance, control arm | 1.18192 | 1.18192 | 1.18192 | 6.3e-09 | ok |
| Between-trial variance, vaccinated arm | 1.22618 | 1.22618 | 1.22618 | 6.6e-09 | ok |
| Between-trial correlation of the two arms | 1 | 1 | 1 | 2.2e-16 | ok |
| Log-likelihood | -26.7264 | -26.7264 | -26.7264 | 6.0e-14 | ok |

### Binomial likelihood

`rma.glmm` with `model = "UM.RS"` is the one-step version of the same idea: binomial counts in each arm, a random intercept
for each trial and a random treatment effect. The Laplace approximation is used (`nAGQ = 1`).

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Estimate (log odds ratio) | -0.761584 | -0.761584 | -0.761584 | 5.7e-09 | ok |
| Standard error | 0.181465 | 0.181465 | 0.181464 | 4.1e-07 | ok |
| CI lower | -1.11725 | -1.11725 | -1.11725 | 7.9e-07 | ok |
| CI upper | -0.40592 | -0.40592 | -0.405921 | 8.0e-07 | ok |
| tau^2 | 0.319835 | 0.319835 | 0.319836 | 5.7e-08 | ok |
| Log-likelihood | -126.296 | -126.296 | -126.296 | 5.6e-11 | ok |

### Figures

The L'Abbe plot shows the two arms against each other, one circle per trial, sized by precision. The solid line marks equal
log odds in both arms and the dashed line the pooled log odds ratio. The second figure shows the log odds ratio against latitude with
the fitted meta-regression line and its confidence band.

R:

```r
# Two figures for the BCG trials: arm against arm (L'Abbe plot) and log odds ratio against latitude.
# Writes fig_labbe_r.png and fig_regplot_r.png.
library(metafor)

fit <- rma(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994, method = "ML")
png("fig_labbe_r.png", width = 8, height = 8, units = "in", res = 150)
labbe(fit, grid = TRUE, xlab = "Log odds of tuberculosis, control arm", ylab = "Log odds of tuberculosis, vaccinated arm")
dev.off()

dat <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.colditz1994)
reg <- rma(yi, vi, mods = ~ ablat, data = dat, method = "ML")
png("fig_regplot_r.png", width = 9, height = 7, units = "in", res = 150)
regplot(reg, xlab = "Absolute latitude (degrees)", ylab = "Log odds ratio", refline = 0)
dev.off()
```

![R: L'Abbe plot of the two arms](fig_labbe_r.png)

![R: log odds ratio against latitude](fig_regplot_r.png)

Python:

```python
# Two figures for the BCG trials: arm against arm (L'Abbe plot) and log odds ratio against latitude.
# Writes fig_labbe_py.png and fig_regplot_py.png.
import matplotlib
matplotlib.use("Agg")
import metadat
import metafor as mf
from metafor.plot_render import render

raw = metadat.load("dat.colditz1994", as_frame=True)
tabs = dict(ai=raw["tpos"], bi=raw["tneg"], ci=raw["cpos"], di=raw["cneg"])

def save(plot, file, size):
    fig, ax = render(plot["trace"], figsize=size)
    fig.set_size_inches(*size)
    fig.savefig(file, dpi=150)

fit = mf.rma(measure="OR", method="ML", **tabs)
save(mf.labbe(fit, grid=True, xlab="Log odds of tuberculosis, control arm", ylab="Log odds of tuberculosis, vaccinated arm",
              draw=False), "fig_labbe_py.png", (8, 8))

dat = mf.escalc(measure="OR", data=raw, **tabs)
reg = mf.rma(dat["yi"], dat["vi"], mods="~ ablat", data=dat, method="ML")
save(mf.regplot(reg, xlab="Absolute latitude (degrees)", ylab="Log odds ratio", refline=0, draw=False),
     "fig_regplot_py.png", (9, 7))
```

![Python: L'Abbe plot of the two arms](fig_labbe_py.png)

![Python: log odds ratio against latitude](fig_regplot_py.png)

Julia:

```julia
# Two figures for the BCG trials: arm against arm (L'Abbe plot) and log odds ratio against latitude.
# Writes fig_labbe_jl.png and fig_regplot_jl.png. Needs CairoMakie.
using Metafor
using Metafor: render_trace
using Metadat

raw = Metadat.dat_colditz1994()
tabs = (ai = raw.tpos, bi = raw.tneg, ci = raw.cpos, di = raw.cneg)
trace(plot) = hasproperty(plot, :trace) ? plot.trace : plot.calls

fit = rma(; measure = "OR", method = "ML", tabs...)
plot = labbe(fit; grid = true, xlab = "Log odds of tuberculosis, control arm",
             ylab = "Log odds of tuberculosis, vaccinated arm", draw = false)
render_trace(trace(plot); file = joinpath(@__DIR__, "fig_labbe_jl.png"), size = (800, 800))

dat = escalc("OR"; tabs...)
wide = merge(raw, (yi = dat.yi, vi = dat.vi))
reg = rma(wide.yi, wide.vi; mods = "~ ablat", data = wide, method = "ML")
plot = regplot(reg; xlab = "Absolute latitude (degrees)", ylab = "Log odds ratio", refline = 0, draw = false)
render_trace(trace(plot); file = joinpath(@__DIR__, "fig_regplot_jl.png"), size = (900, 700))
```

![Julia: L'Abbe plot of the two arms](fig_labbe_jl.png)

![Julia: log odds ratio against latitude](fig_regplot_jl.png)

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 62 quantities. 62 of them agree with R to within 1e-6 in both languages. The largest difference is 8.0e-07.

The models fitted by a numerical optimiser (the two `rma.mv` models and the `rma.glmm` model) agree a little less tightly
than the closed-form quantities, but all stay within the 1e-6 check for these data. In the bivariate model with latitude the
estimated correlation sits on the boundary at 1 in all three languages.

## How to read it

- **Equal effects is not tenable here.** The Q statistic is 163.2 on 12 degrees of freedom. The random-effects estimate
  (-0.74) is far from the equal-effects estimate (-0.44), because the equal-effects model lets the largest trials dominate.
- **The average effect and the range of effects are different statements.** The pooled odds ratio is 0.48 with a confidence
  interval that excludes 1, but the prediction interval for a new trial runs from 0.15 to 1.48 and includes 1.
- **tau^2 is poorly determined.** With 13 trials the profile likelihood interval for tau^2 runs from 0.12 to 0.89.
- **The bivariate model contains the univariate one.** The difference of the two arm means is -0.7378 (standard error 0.1797),
  close to the univariate random-effects estimate of -0.7420 (standard error 0.1780). They are not identical because the bivariate model
  estimates three between-trial parameters jointly from both arms, while the univariate model estimates one from the differences alone.
- **Baseline risk.** The true log odds of the two arms are strongly correlated (0.95), and the slope of the vaccinated arm on
  the control arm is 0.73, below 1. A slope below 1 means the vaccine lowers the log odds by more where the
  baseline risk is higher. Estimating this line from the bivariate model avoids the bias of regressing the observed
  treated-arm outcome, or the observed effect, on the observed control-arm outcome, which carries sampling error.
- **Latitude explains most of the heterogeneity.** The slope is -0.0327 per degree: the further from the equator, the
  larger the benefit. The residual tau^2 drops from 0.302 to 0.004.
- **Standard errors with few trials.** The Knapp and Hartung adjustment raises the standard error of the latitude slope from
  0.0034 to 0.0049 and uses a t distribution with 11 degrees of freedom. The conclusion stands, but the
  unadjusted test overstates the precision when tau^2 is estimated from 13 trials.
- **The bivariate model with latitude is at the edge of what 13 trials allow.** The estimated correlation is 1.00, on the
  boundary of the parameter space. The latitude slopes of the two arms (0.072 for control, 0.039 for vaccinated) say that risk rises with
  latitude in both arms and rises less with the vaccine; their difference is close to the univariate latitude slope. Treat the standard errors of this model with caution.
- **Binomial likelihood.** The one-step binomial model gives -0.7616 (standard error 0.1815) and tau^2 of 0.320, close to the
  two-step values. With trials this large and no zero cells, the normal approximation within trials does little harm.

## Not yet available

- In Python, `to_long` returns its own table type with factor columns; the snippet copies the needed columns into a pandas data frame. In Julia the factor columns are converted with a one-line helper.
- In Julia, `matreg` needs the predictor index as a vector (`matreg(2, [1]; ...)`); a single number is not yet accepted. The `struct` argument of `rma.mv` is spelled `struct_` in Julia because `struct` is a reserved word.
- In Python and Julia, `labbe` works on an `rma` fit that was built from the 2x2 counts with `measure=`; it stops with a message asking for `measure` when the fit was built from `yi` and `vi` alone, even if the counts are given again in Julia (`tables = ...`). The confidence and prediction bands (`ci = true`, `pi = true`) draw in both languages for such a fit; both were run for this page.
- In Python and Julia, `rma.mv` and `rma.glmm` use the packages' own optimisers in place of the `nlminb` optimiser and lme4 that R uses. For these data the results agree with R within the 1e-6 check.
- The nonparametric mixture analysis of the 2002 paper (fitted with the R package CAMAN on the metafor project page) is not covered here; it is not a metafor function. A grid-based version is shown on the van Houwelingen et al. (1993) page.

## Credit

Inspired by the van Houwelingen et al. (2002) page of the metafor project wiki (https://www.metafor-project.org/doku.php/analyses:vanhouwelingen2002); see the original for the R version. The code, the figures and the text on this page were written for this project. The models are those of van Houwelingen, Arends and Stijnen (2002), Statistics in Medicine, 21, 589 to 624.
