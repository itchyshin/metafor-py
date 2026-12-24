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

```r
# Sparse event data: approximate (normal) likelihood against exact (binomial or Poisson) likelihood
library(metafor)

## Part 1: infection counts in two arms (18 catheter trials)
dat <- dat.nielweise2007

# Risk in the control arm on the logit scale
plo_nn <- rma(measure = "PLO", xi = ci, ni = n2i, data = dat, method = "ML")   # normal within-study model
plo_bn <- rma.glmm(measure = "PLO", xi = ci, ni = n2i, data = dat)            # binomial within-study model
predict(plo_nn, transf = transf.ilogit)
predict(plo_bn, transf = transf.ilogit)

# Log odds ratio, treated against control
or_nn <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, method = "ML", drop00 = TRUE)
or_fs <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, model = "UM.FS")
or_rs <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, model = "UM.RS")
or_al <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, model = "CM.AL")
or_el <- rma.glmm(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, model = "CM.EL",
                  control = list(dnchgcalc = "dnoncenhypergeom"))
predict(or_el, transf = exp)

## Part 2: infection counts with person-time (9 catheter trials), time in units of 1000 days
dat2 <- dat.nielweise2008
dat2$t1i <- dat2$t1i / 1000
dat2$t2i <- dat2$t2i / 1000

# Rate in the control arm on the log scale
ir_nn <- rma(measure = "IRLN", xi = x2i, ti = t2i, data = dat2, method = "ML")   # normal within-study model
ir_pn <- rma.glmm(measure = "IRLN", xi = x2i, ti = t2i, data = dat2)            # Poisson within-study model
predict(ir_pn, transf = exp)

# Log incidence rate ratio, treated against control
irr_nn <- rma(measure = "IRR", x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat2, method = "ML")
irr_fs <- rma.glmm(measure = "IRR", x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat2, model = "UM.FS")
irr_rs <- rma.glmm(measure = "IRR", x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat2, model = "UM.RS")
irr_el <- rma.glmm(measure = "IRR", x1i = x1i, t1i = t1i, x2i = x2i, t2i = t2i, data = dat2, model = "CM.EL")
predict(irr_el, transf = exp)
```

### Python

```python
# Sparse event data: approximate (normal) likelihood against exact (binomial or Poisson) likelihood
import numpy as np
import metadat
import metafor as mf

## Part 1: infection counts in two arms (18 catheter trials)
dat = metadat.load("dat.nielweise2007")

# Risk in the control arm on the logit scale
plo_nn = mf.rma(measure="PLO", xi=dat["ci"], ni=dat["n2i"], method="ML")   # normal within-study model
plo_bn = mf.rma_glmm(measure="PLO", xi=dat["ci"], ni=dat["n2i"])           # binomial within-study model
print(mf.predict(plo_nn, transf=mf.transf_ilogit))
print(mf.predict(plo_bn, transf=mf.transf_ilogit))

# Log odds ratio, treated against control
tabs = dict(ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"])
or_nn = mf.rma(measure="OR", method="ML", drop00=True, **tabs)
or_fs = mf.rma_glmm(measure="OR", model="UM.FS", **tabs)
or_rs = mf.rma_glmm(measure="OR", model="UM.RS", **tabs)
or_al = mf.rma_glmm(measure="OR", model="CM.AL", **tabs)
or_el = mf.rma_glmm(measure="OR", model="CM.EL", **tabs)
print(mf.predict(or_el, transf=np.exp))

## Part 2: infection counts with person-time (9 catheter trials), time in units of 1000 days
dat2 = metadat.load("dat.nielweise2008")
dat2["t1i"] = dat2["t1i"] / 1000
dat2["t2i"] = dat2["t2i"] / 1000

# Rate in the control arm on the log scale
ir_nn = mf.rma(measure="IRLN", xi=dat2["x2i"], ti=dat2["t2i"], method="ML")   # normal within-study model
ir_pn = mf.rma_glmm(measure="IRLN", xi=dat2["x2i"], ti=dat2["t2i"])           # Poisson within-study model
print(mf.predict(ir_pn, transf=np.exp))

# Log incidence rate ratio, treated against control
rates = dict(x1i=dat2["x1i"], t1i=dat2["t1i"], x2i=dat2["x2i"], t2i=dat2["t2i"])
irr_nn = mf.rma(measure="IRR", method="ML", **rates)
irr_fs = mf.rma_glmm(measure="IRR", model="UM.FS", **rates)
irr_rs = mf.rma_glmm(measure="IRR", model="UM.RS", **rates)
irr_el = mf.rma_glmm(measure="IRR", model="CM.EL", **rates)
print(mf.predict(irr_el, transf=np.exp))
```

### Julia

```julia
# Sparse event data: approximate (normal) likelihood against exact (binomial or Poisson) likelihood
using Metafor
using Metadat

## Part 1: infection counts in two arms (18 catheter trials)
dat = Metadat.dat_nielweise2007()

# Risk in the control arm on the logit scale
plo_nn = rma(; measure = "PLO", xi = dat.ci, ni = dat.n2i, method = "ML")   # normal within-study model
plo_bn = rma_glmm(; measure = "PLO", xi = dat.ci, ni = dat.n2i)             # binomial within-study model
println(predict(plo_nn; transf = transf_ilogit))
println(predict(plo_bn; transf = transf_ilogit))

# Log odds ratio, treated against control
tabs = (ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i)
or_nn = rma(; measure = "OR", method = "ML", drop00 = true, tabs...)
or_fs = rma_glmm(; measure = "OR", model = "UM.FS", tabs...)
or_rs = rma_glmm(; measure = "OR", model = "UM.RS", tabs...)
or_al = rma_glmm(; measure = "OR", model = "CM.AL", tabs...)
or_el = rma_glmm(; measure = "OR", model = "CM.EL", tabs...)
println(predict(or_el; transf = exp))

## Part 2: infection counts with person-time (9 catheter trials), time in units of 1000 days
dat2 = Metadat.dat_nielweise2008()
t1 = dat2.t1i ./ 1000
t2 = dat2.t2i ./ 1000

# Rate in the control arm on the log scale
ir_nn = rma(; measure = "IRLN", xi = dat2.x2i, ti = t2, method = "ML")   # normal within-study model
ir_pn = rma_glmm(; measure = "IRLN", xi = dat2.x2i, ti = t2)             # Poisson within-study model
println(predict(ir_pn; transf = exp))

# Log incidence rate ratio, treated against control
rates = (x1i = dat2.x1i, t1i = t1, x2i = dat2.x2i, t2i = t2)
irr_nn = rma(; measure = "IRR", method = "ML", rates...)
irr_fs = rma_glmm(; measure = "IRR", model = "UM.FS", rates...)
irr_rs = rma_glmm(; measure = "IRR", model = "UM.RS", rates...)
irr_el = rma_glmm(; measure = "IRR", model = "CM.EL", rates...)
println(predict(irr_el; transf = exp))
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`stijnen2010.R`, `stijnen2010.py`, `stijnen2010.jl`) run these snippets and write the numbers to a results file.

In R the default for `CM.EL` with odds ratios takes the noncentral hypergeometric density from the BiasedUrn package. That
package was not installed here, so the R snippet asks for the density that metafor computes itself
(`control = list(dnchgcalc = "dnoncenhypergeom")`). This is the same model.

## Results

One trial in part 1 has no infection in either arm. It carries no information about the odds ratio and is left out of all
five odds ratio models (`drop00 = TRUE`), so these use 17 of the 18 trials. The single-arm models use all 18. Part 2 uses all 9 trials.

Summary of the R 5.3-4 results, back-transformed to the natural scale, with 95% confidence intervals:

| Quantity | Normal within-study model | Exact within-study model |
|---|---|---|
| Infection risk, control arm | 0.0359 (0.0231 to 0.0552) | 0.0294 (0.0180 to 0.0478), binomial |
| Odds ratio | 0.380 (0.239 to 0.604) | 0.258 (0.130 to 0.514), `CM.EL` |
| Infections per 1000 catheter days, control arm | 4.33 (2.76 to 6.79) | 4.06 (2.58 to 6.38), Poisson |
| Incidence rate ratio | 0.694 (0.462 to 1.041) | 0.621 (0.390 to 0.990), `CM.EL` |

The tables below set R, Python and Julia side by side. Estimates, standard errors and intervals are on the analysis scale
(logit, log odds ratio, log rate, log rate ratio); the rows marked back-transformed are risks, odds ratios, rates and rate ratios.

### Part 1: risk in the control arm

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Normal model: estimate | -3.29152 | -3.29152 | -3.29152 | 8.9e-16 | ok |
| Normal model: standard error | 0.230692 | 0.230692 | 0.230692 | 3.1e-16 | ok |
| Normal model: CI lower | -3.74367 | -3.74367 | -3.74367 | 4.9e-15 | ok |
| Normal model: CI upper | -2.83938 | -2.83938 | -2.83938 | 2.7e-15 | ok |
| Normal model: tau^2 | 0.607336 | 0.607336 | 0.607336 | 4.4e-16 | ok |
| Normal model: log-likelihood | -25.645 | -25.645 | -25.645 | 1.4e-14 | ok |
| Normal model: back-transformed estimate | 0.0358631 | 0.0358631 | 0.0358631 | 1.4e-17 | ok |
| Normal model: back-transformed CI lower | 0.0231199 | 0.0231199 | 0.0231199 | 2.8e-17 | ok |
| Normal model: back-transformed CI upper | 0.0552331 | 0.0552331 | 0.0552331 | 4.9e-17 | ok |
| Binomial model: estimate | -3.49644 | -3.49644 | -3.49644 | 2.3e-09 | ok |
| Binomial model: standard error | 0.256991 | 0.256991 | 0.256991 | 3.1e-08 | ok |
| Binomial model: CI lower | -4.00014 | -4.00014 | -4.00014 | 6.1e-08 | ok |
| Binomial model: CI upper | -2.99275 | -2.99275 | -2.99275 | 5.9e-08 | ok |
| Binomial model: tau^2 | 0.812354 | 0.812354 | 0.812354 | 1.7e-08 | ok |
| Binomial model: log-likelihood | -29.5783 | -29.5783 | -29.5783 | 6.1e-08 | ok |
| Binomial model: back-transformed estimate | 0.0294136 | 0.0294136 | 0.0294136 | 6.6e-11 | ok |
| Binomial model: back-transformed CI lower | 0.0179838 | 0.0179838 | 0.0179838 | 1.1e-09 | ok |
| Binomial model: back-transformed CI upper | 0.0477544 | 0.0477544 | 0.0477544 | 2.7e-09 | ok |

### Part 1: odds ratio

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Normal model: estimate | -0.966427 | -0.966427 | -0.966427 | 1.1e-16 | ok |
| Normal model: standard error | 0.236242 | 0.236242 | 0.236242 | 2.8e-17 | ok |
| Normal model: CI lower | -1.42945 | -1.42945 | -1.42945 | 3.1e-15 | ok |
| Normal model: CI upper | -0.503401 | -0.503401 | -0.503401 | 1.0e-15 | ok |
| Normal model: tau^2 | 0 | 0 | 0 | 0 | ok |
| Normal model: log-likelihood | -25.1814 | -25.1814 | -25.1814 | 2.8e-14 | ok |
| Normal model: back-transformed estimate | 0.38044 | 0.38044 | 0.38044 | 2.2e-16 | ok |
| Normal model: back-transformed CI lower | 0.23944 | 0.23944 | 0.23944 | 5.3e-16 | ok |
| Normal model: back-transformed CI upper | 0.604471 | 0.604471 | 0.604471 | 4.4e-16 | ok |
| UM.FS: estimate | -1.23692 | -1.23692 | -1.23712 | 2.0e-04 | differs by more than 1e-6 |
| UM.FS: standard error | 0.280409 | 0.280409 | 0.280451 | 4.2e-05 | differs by more than 1e-6 |
| UM.FS: CI lower | -1.78651 | -1.78651 | -1.78679 | 2.8e-04 | differs by more than 1e-6 |
| UM.FS: CI upper | -0.687329 | -0.687329 | -0.687447 | 1.2e-04 | differs by more than 1e-6 |
| UM.FS: tau^2 | 0.319794 | 0.319794 | 0.319988 | 1.9e-04 | differs by more than 1e-6 |
| UM.FS: log-likelihood | -49.5186 | -49.5186 | -49.5168 | 1.9e-03 | differs by more than 1e-6 |
| UM.FS: back-transformed estimate | 0.290277 | 0.290277 | 0.290219 | 5.8e-05 | differs by more than 1e-6 |
| UM.FS: back-transformed CI lower | 0.167544 | 0.167544 | 0.167496 | 4.7e-05 | differs by more than 1e-6 |
| UM.FS: back-transformed CI upper | 0.502918 | 0.502918 | 0.502858 | 5.9e-05 | differs by more than 1e-6 |
| UM.RS: estimate | -1.28122 | -1.28122 | -1.28122 | 4.5e-09 | ok |
| UM.RS: standard error | 0.329647 | 0.329647 | 0.329647 | 8.7e-08 | ok |
| UM.RS: CI lower | -1.92732 | -1.92732 | -1.92732 | 1.7e-07 | ok |
| UM.RS: CI upper | -0.635128 | -0.635128 | -0.635128 | 1.7e-07 | ok |
| UM.RS: tau^2 | 0.725846 | 0.725846 | 0.725846 | 3.6e-08 | ok |
| UM.RS: log-likelihood | -74.8577 | -74.8577 | -74.8577 | 8.3e-12 | ok |
| UM.RS: back-transformed estimate | 0.277697 | 0.277697 | 0.277697 | 1.2e-09 | ok |
| UM.RS: back-transformed CI lower | 0.145538 | 0.145538 | 0.145538 | 2.4e-08 | ok |
| UM.RS: back-transformed CI upper | 0.529868 | 0.529868 | 0.529868 | 9.3e-08 | ok |
| CM.AL: estimate | -1.30265 | -1.30265 | -1.30265 | 7.8e-10 | ok |
| CM.AL: standard error | 0.338641 | 0.338641 | 0.338641 | 8.2e-09 | ok |
| CM.AL: CI lower | -1.96638 | -1.96638 | -1.96638 | 1.7e-08 | ok |
| CM.AL: CI upper | -0.638929 | -0.638929 | -0.638929 | 1.5e-08 | ok |
| CM.AL: tau^2 | 0.600685 | 0.600685 | 0.600685 | 6.0e-09 | ok |
| CM.AL: log-likelihood | -17.9758 | -17.9758 | -17.9758 | 3.1e-08 | ok |
| CM.AL: back-transformed estimate | 0.27181 | 0.27181 | 0.27181 | 2.1e-10 | ok |
| CM.AL: back-transformed CI lower | 0.139963 | 0.139963 | 0.139963 | 2.4e-09 | ok |
| CM.AL: back-transformed CI upper | 0.527857 | 0.527857 | 0.527857 | 8.0e-09 | ok |
| CM.EL: estimate | -1.35316 | -1.35316 | -1.35316 | 3.2e-07 | ok |
| CM.EL: standard error | 0.351151 | 0.350984 | 0.350842 | 3.1e-04 | differs by more than 1e-6 |
| CM.EL: CI lower | -2.0414 | -2.04107 | -2.0408 | 6.1e-04 | differs by more than 1e-6 |
| CM.EL: CI upper | -0.664915 | -0.665242 | -0.66552 | 6.0e-04 | differs by more than 1e-6 |
| CM.EL: tau^2 | 0.693459 | 0.693458 | 0.693458 | 1.6e-06 | differs by more than 1e-6 |
| CM.EL: log-likelihood | -24.9445 | -24.9445 | -24.9445 | 9.8e-07 | ok |
| CM.EL: back-transformed estimate | 0.258423 | 0.258423 | 0.258423 | 8.2e-08 | ok |
| CM.EL: back-transformed CI lower | 0.129847 | 0.129889 | 0.129925 | 7.9e-05 | differs by more than 1e-6 |
| CM.EL: back-transformed CI upper | 0.514317 | 0.514149 | 0.514006 | 3.1e-04 | differs by more than 1e-6 |

### Part 2: rate in the control arm

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Normal model: estimate | 1.46516 | 1.46516 | 1.46516 | 3.3e-15 | ok |
| Normal model: standard error | 0.229618 | 0.229618 | 0.229618 | 5.6e-17 | ok |
| Normal model: CI lower | 1.01512 | 1.01512 | 1.01512 | 2.2e-15 | ok |
| Normal model: CI upper | 1.9152 | 1.9152 | 1.9152 | 3.3e-15 | ok |
| Normal model: tau^2 | 0.318405 | 0.318405 | 0.318405 | 3.9e-16 | ok |
| Normal model: log-likelihood | -9.19272 | -9.19272 | -9.19272 | 0 | ok |
| Normal model: back-transformed estimate | 4.32824 | 4.32824 | 4.32824 | 9.8e-15 | ok |
| Normal model: back-transformed CI lower | 2.75969 | 2.75969 | 2.75969 | 8.9e-16 | ok |
| Normal model: back-transformed CI upper | 6.78831 | 6.78831 | 6.78831 | 1.1e-14 | ok |
| Poisson model: estimate | 1.40069 | 1.40069 | 1.40069 | 6.6e-10 | ok |
| Poisson model: standard error | 0.231014 | 0.231014 | 0.231014 | 3.7e-09 | ok |
| Poisson model: CI lower | 0.947914 | 0.947914 | 0.947914 | 7.2e-09 | ok |
| Poisson model: CI upper | 1.85347 | 1.85347 | 1.85347 | 7.3e-09 | ok |
| Poisson model: tau^2 | 0.316526 | 0.316526 | 0.316526 | 1.1e-08 | ok |
| Poisson model: log-likelihood | -18.1189 | -18.1189 | -18.1189 | 4.3e-08 | ok |
| Poisson model: back-transformed estimate | 4.05801 | 4.05801 | 4.05801 | 2.7e-09 | ok |
| Poisson model: back-transformed CI lower | 2.58032 | 2.58032 | 2.58032 | 1.8e-08 | ok |
| Poisson model: back-transformed CI upper | 6.38194 | 6.38194 | 6.38194 | 4.6e-08 | ok |

### Part 2: incidence rate ratio

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Normal model: estimate | -0.365492 | -0.365492 | -0.365492 | 5.6e-17 | ok |
| Normal model: standard error | 0.206984 | 0.206984 | 0.206984 | 4.2e-16 | ok |
| Normal model: CI lower | -0.771174 | -0.771174 | -0.771174 | 1.3e-15 | ok |
| Normal model: CI upper | 0.0401903 | 0.0401903 | 0.0401903 | 1.2e-15 | ok |
| Normal model: tau^2 | 0.036957 | 0.036957 | 0.036957 | 2.8e-17 | ok |
| Normal model: log-likelihood | -9.46043 | -9.46043 | -9.46043 | 1.8e-15 | ok |
| Normal model: back-transformed estimate | 0.693855 | 0.693855 | 0.693855 | 0 | ok |
| Normal model: back-transformed CI lower | 0.46247 | 0.46247 | 0.46247 | 8.3e-16 | ok |
| Normal model: back-transformed CI upper | 1.04101 | 1.04101 | 1.04101 | 2.7e-15 | ok |
| UM.FS: estimate | -0.458767 | -0.458745 | -0.458745 | 2.3e-05 | differs by more than 1e-6 |
| UM.FS: standard error | 0.224817 | 0.224827 | 0.224827 | 9.5e-06 | differs by more than 1e-6 |
| UM.FS: CI lower | -0.8994 | -0.899396 | -0.899396 | 3.9e-06 | differs by more than 1e-6 |
| UM.FS: CI upper | -0.0181338 | -0.0180926 | -0.0180926 | 4.1e-05 | differs by more than 1e-6 |
| UM.FS: tau^2 | 0.0955856 | 0.0956217 | 0.0956216 | 3.6e-05 | differs by more than 1e-6 |
| UM.FS: log-likelihood | -34.6464 | -34.6458 | -34.6458 | 6.1e-04 | differs by more than 1e-6 |
| UM.FS: back-transformed estimate | 0.632062 | 0.632077 | 0.632077 | 1.4e-05 | differs by more than 1e-6 |
| UM.FS: back-transformed CI lower | 0.406814 | 0.406815 | 0.406815 | 1.6e-06 | differs by more than 1e-6 |
| UM.FS: back-transformed CI upper | 0.98203 | 0.98207 | 0.98207 | 4.1e-05 | differs by more than 1e-6 |
| UM.RS: estimate | -0.467552 | -0.467552 | -0.467552 | 2.5e-09 | ok |
| UM.RS: standard error | 0.223335 | 0.223335 | 0.223335 | 3.1e-08 | ok |
| UM.RS: CI lower | -0.905281 | -0.905281 | -0.905281 | 6.3e-08 | ok |
| UM.RS: CI upper | -0.0298228 | -0.0298227 | -0.0298228 | 5.9e-08 | ok |
| UM.RS: tau^2 | 0.0912369 | 0.0912369 | 0.0912369 | 8.5e-09 | ok |
| UM.RS: log-likelihood | -48.6845 | -48.6845 | -48.6845 | 4.3e-11 | ok |
| UM.RS: back-transformed estimate | 0.626534 | 0.626534 | 0.626534 | 1.6e-09 | ok |
| UM.RS: back-transformed CI lower | 0.404428 | 0.404428 | 0.404428 | 2.6e-08 | ok |
| UM.RS: back-transformed CI upper | 0.970618 | 0.970618 | 0.970618 | 5.7e-08 | ok |
| CM.EL: estimate | -0.476239 | -0.476239 | -0.476239 | 1.4e-10 | ok |
| CM.EL: standard error | 0.2377 | 0.2377 | 0.2377 | 4.2e-09 | ok |
| CM.EL: CI lower | -0.942124 | -0.942124 | -0.942124 | 8.4e-09 | ok |
| CM.EL: CI upper | -0.0103552 | -0.0103551 | -0.0103551 | 8.1e-09 | ok |
| CM.EL: tau^2 | 0.122561 | 0.122561 | 0.122561 | 5.5e-10 | ok |
| CM.EL: log-likelihood | -15.1294 | -15.1294 | -15.1294 | 6.8e-09 | ok |
| CM.EL: back-transformed estimate | 0.621115 | 0.621115 | 0.621115 | 8.9e-11 | ok |
| CM.EL: back-transformed CI lower | 0.389799 | 0.389799 | 0.389799 | 3.3e-09 | ok |
| CM.EL: back-transformed CI upper | 0.989698 | 0.989698 | 0.989698 | 8.0e-09 | ok |

### Forest plot of the trial odds ratios

The figure shows what the normal model works with in part 1: one odds ratio per trial, computed after adding 1/2 to the
cells of trials with a zero count. The exact models never compute these per-trial values.

R:

```r
# Forest plot of the trial odds ratios under the normal model (part 1). Writes fig_forest_r.png.
library(metafor)

dat <- dat.nielweise2007
fit <- rma(measure = "OR", ai = ai, n1i = n1i, ci = ci, n2i = n2i, data = dat, method = "ML", drop00 = TRUE,
           slab = paste0(author, ", ", year))
png("fig_forest_r.png", width = 9, height = 7, units = "in", res = 150)
forest(fit, atransf = exp, at = log(c(0.01, 0.1, 1, 10)), xlab = "Odds ratio (log scale)",
       header = c("Trial", "Odds ratio [95% CI]"), mlab = "Normal model (ML)", cex = 0.8)
dev.off()
```

![R: forest plot of the trial odds ratios](fig_forest_r.png)

Python:

```python
# Forest plot of the trial odds ratios under the normal model (part 1). Writes fig_forest_py.png.
import matplotlib
matplotlib.use("Agg")
import numpy as np
import metadat
import metafor as mf
from metafor.plot_render import render

dat = metadat.load("dat.nielweise2007")
labels = [f"{a}, {int(y)}" for a, y in zip(dat["author"], dat["year"])]
fit = mf.rma(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], method="ML", drop00=True, slab=labels)
plot = mf.forest(fit, atransf=np.exp, at=np.log([0.01, 0.1, 1, 10]), xlab="Odds ratio (log scale)",
                 header=["Trial", "Odds ratio [95% CI]"], mlab="Normal model (ML)", cex=0.8, draw=False)
fig, ax = render(plot["trace"], figsize=(9, 7))
fig.set_size_inches(9, 7)
fig.savefig("fig_forest_py.png", dpi=150)
```

![Python: forest plot of the trial odds ratios](fig_forest_py.png)

Julia:

```julia
# Forest plot of the trial odds ratios under the normal model (part 1). Writes fig_forest_jl.png. Needs CairoMakie.
using Metafor
using Metafor: forest_trace, render_trace
using Metadat

dat = Metadat.dat_nielweise2007()
labels = string.(dat.author, ", ", dat.year)
fit = rma(; measure = "OR", ai = dat.ai, n1i = dat.n1i, ci = dat.ci, n2i = dat.n2i, method = "ML", drop00 = true, slab = labels)
plot = forest_trace(fit; atransf = exp, at = log.([0.01, 0.1, 1, 10]), xlab = "Odds ratio (log scale)",
                    header = ["Trial", "Odds ratio [95% CI]"], mlab = "Normal model (ML)", cex = 0.8)
render_trace(plot.trace; file = joinpath(@__DIR__, "fig_forest_jl.png"), size = (900, 700))
```

![Julia: forest plot of the trial odds ratios](fig_forest_jl.png)

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 119 quantities. 95 of them agree with R to within 1e-6 in both languages. 24 differ by more than 1e-6 in at least one language (Python: 15, Julia: 24); the largest difference is 1.9e-03. The quantities that differ are listed here with the larger of the two differences (Python against R, Julia against R):

| Section | Quantity | Python minus R | Julia minus R |
|---|---|---|---|
| Log odds ratio | UM.FS: estimate | 3.5e-12 | -2.0e-04 |
| Log odds ratio | UM.FS: standard error | 2.5e-08 | 4.2e-05 |
| Log odds ratio | UM.FS: CI lower | -4.8e-08 | -2.8e-04 |
| Log odds ratio | UM.FS: CI upper | 4.8e-08 | -1.2e-04 |
| Log odds ratio | UM.FS: tau^2 | -3.6e-11 | 1.9e-04 |
| Log odds ratio | UM.FS: log-likelihood | -4.0e-10 | 1.9e-03 |
| Log odds ratio | UM.FS: back-transformed estimate | 1.0e-12 | -5.8e-05 |
| Log odds ratio | UM.FS: back-transformed CI lower | -8.1e-09 | -4.7e-05 |
| Log odds ratio | UM.FS: back-transformed CI upper | 2.4e-08 | -5.9e-05 |
| Log odds ratio | CM.EL: standard error | -1.7e-04 | -3.1e-04 |
| Log odds ratio | CM.EL: CI lower | 3.3e-04 | 6.1e-04 |
| Log odds ratio | CM.EL: CI upper | -3.3e-04 | -6.0e-04 |
| Log odds ratio | CM.EL: tau^2 | -1.4e-06 | -1.6e-06 |
| Log odds ratio | CM.EL: back-transformed CI lower | 4.2e-05 | 7.9e-05 |
| Log odds ratio | CM.EL: back-transformed CI upper | -1.7e-04 | -3.1e-04 |
| Log incidence rate ratio | UM.FS: estimate | 2.3e-05 | 2.3e-05 |
| Log incidence rate ratio | UM.FS: standard error | 9.5e-06 | 9.5e-06 |
| Log incidence rate ratio | UM.FS: CI lower | 3.9e-06 | 3.9e-06 |
| Log incidence rate ratio | UM.FS: CI upper | 4.1e-05 | 4.1e-05 |
| Log incidence rate ratio | UM.FS: tau^2 | 3.6e-05 | 3.6e-05 |
| Log incidence rate ratio | UM.FS: log-likelihood | 6.1e-04 | 6.1e-04 |
| Log incidence rate ratio | UM.FS: back-transformed estimate | 1.4e-05 | 1.4e-05 |
| Log incidence rate ratio | UM.FS: back-transformed CI lower | 1.6e-06 | 1.6e-06 |
| Log incidence rate ratio | UM.FS: back-transformed CI upper | 4.1e-05 | 4.0e-05 |

What lies behind the differences:

- The normal models, the single-arm binomial and Poisson models, `UM.RS` and `CM.AL` agree with R to 1e-6 or better.
- `UM.FS`, odds ratio. Python reproduces the R estimate. Julia stops at a slightly different point, with a log-likelihood
  that is higher than the one R gives (by about 0.002). R itself prints a convergence warning from lme4 for this fit
  (a gradient larger than its tolerance), so the R value is not an exact optimum either. The estimates differ in the fourth decimal.
- `UM.FS`, incidence rate ratio. Python and Julia agree with each other and reach a log-likelihood about 0.0006 higher than R. The estimates differ in the fifth decimal.
- `CM.EL`, odds ratio. The estimate and the log-likelihood agree with R. The standard error does not: Python minus R is -1.7e-04 and Julia minus R is -3.1e-04, so the two
  languages miss R in the same direction by different amounts, and the interval limits move with it (the Julia and Python differences in the interval limits are in the table above). The standard error comes from a numerically
  differentiated Hessian of a likelihood that contains one numerical integral per trial. I did not trace which step produces the difference, so I give no cause. The next subsection reports how stable the values are from run to run.

None of these differences changes a conclusion, but they are real, and they are larger than for the closed-form parts of the packages.

### Is the CM.EL standard error stable from run to run?

I fitted the `CM.EL` odds ratio model in a fresh process several times per language (`repeat_cmel.R`, `repeat_cmel.py`, `repeat_cmel.jl`; the raw values are in `repeat_cmel.txt`):

| Language | Fresh runs | Smallest standard error | Largest standard error | Spread |
|---|---|---|---|---|
| R | 10 | 0.3511508518522245 | 0.3511508518522245 | 0.0e+00 |
| Python | 10 | 0.35098408806732023 | 0.35098408806732023 | 0.0e+00 |
| Julia | 10 | 0.35084225536480307 | 0.35084225536480307 | 0.0e+00 |

Within each language the value was the same to all 17 digits in every run, with the thread settings used for this page (two Julia threads, one BLAS thread). In addition, the full run script for
Julia was repeated six times and an in-process loop of eight fits was run; the standard error did not change either. I also tried one, four and eight Julia threads, again without a change.
One caveat: an earlier check of this page, made while the Julia copy was still being edited, saw a second Julia value for this standard error that was closer to R. I could not bring that value back with the Julia copy as it stands now.
The Julia figures on this page therefore describe that copy at the time of the run (`results_Julia.json`), and a later version of the package may move the `CM.EL` standard error toward or away from R.

## How to read it

- **The exact models move the estimate away from 1.** The normal model gives an odds ratio of 0.38;
  the four exact models give 0.29, 0.28, 0.27 and 0.26 (`UM.FS`, `UM.RS`, `CM.AL`, `CM.EL`). The continuity correction that the normal
  model needs for trials with a zero count pulls the per-trial odds ratios toward 1, and so the pooled value as well.
- **The normal model sees no heterogeneity, the exact models do.** The estimate of tau^2 is 0.00 under the normal model and between
  0.32 and 0.73 under the exact models. Inflated sampling variances of sparse trials hide the between-trial variance. The
  intervals of the exact models are wider as a result, which is the more honest statement of the uncertainty.
- **The same pattern, weaker, for rates.** The rate ratio is 0.69 under the normal model and about 0.62 under the exact
  models. The normal-model interval includes 1; the intervals of the three exact models do not. Events are less sparse in part 2, so the gap is smaller.
- **Single arms.** The pooled control-arm risk is 0.036 under the normal model and 0.029 under the binomial model. For a proportion
  near zero, the logit and its estimated variance are correlated, which biases the normal model upward.
- **Which exact model.** `UM.FS` spends one parameter per trial, `UM.RS` assumes normal trial intercepts, and the conditional
  models remove the trial intercepts by conditioning on the total number of events. For rare events `CM.AL` is close to `CM.EL` and cheaper to compute.
- **Log-likelihoods are not comparable across model types.** Each model has its own likelihood
  (different data reduction, different constants). Compare the log-likelihood rows between languages, not between models.
- **Time unit.** Dividing the catheter days by 1000 changes the intercept of the single-arm rate model (the rate is per 1000 days) and nothing else.

## Not yet available

- In Python and Julia, `rma.glmm` is fitted by each package's own engine; lme4, GLMMadaptive and BiasedUrn are not used. The numerical differences this causes for these data are the ones listed above.
- The experimental measures `"RR"`, `"RD"`, `"PR"` and `"PLN"` of `rma.glmm`, which use log and identity links. I tried each on the catheter data of part 1 (`exper.R`, `exper.py`, `exper.jl`). R and Julia print a warning that the measure is experimental. The outcome differs by language and, for R and Julia, by data:

| Measure | R | Python | Julia | Julia minus R |
|---|---|---|---|---|
| `RR` (log risk ratio) | fits, estimate -1.183434 | not implemented | fits, estimate -1.183430 | 3.6e-06 |
| `RD` (risk difference) | fit failed | not implemented | fit failed |  |
| `PR` (single-arm proportion) | fit failed | fit failed | fit failed |  |
| `PLN` (single-arm log proportion) | fits, estimate -3.536777 | fit failed | fits, estimate -3.536777 | 2.5e-10 |

  "Fit failed" is the message that the model could not be fitted to these data; it is not a missing feature. `"RD"` and `"PR"` fail in R as well as in Julia on these data, so those two failures are a property of the data and the identity link, not of one package.
  Python has no `"RR"` or `"RD"` models at all (it raises a not-implemented error) and, unlike R and Julia, it fails to fit `"PLN"` here. So the gap is not limited to Julia, and in Julia `"RR"` and `"PLN"` do run.
  Nothing else on this page needs these measures.
- The arguments that pass a `family`, a `link`, or request the fitted lme4 object back (`retfit`, `retdat`) are not available in Python.
- In R, `CM.EL` for odds ratios with the default settings needs the BiasedUrn package; see the note under the code.

## Credit

Inspired by the Stijnen et al. (2010) page of the metafor project wiki (https://www.metafor-project.org/doku.php/analyses:stijnen2010); see the original for the R version. The code, the figure and the text on this page were written for this project. The models are those of Stijnen, Hamza and Ozdemir (2010), Statistics in Medicine, 29, 3046 to 3067.
