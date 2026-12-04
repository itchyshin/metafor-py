# Sparse event data: exact likelihoods in place of the normal approximation

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Sparse event data: exact likelihoods in place of the normal approximation</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:stijnen2010).

Checked against R <code>metafor</code> 5.3-4: 132 values, 15 of them above the tolerance of the check (largest difference 6.1e-04). The recorded reason is on the [details page](../r-check/analyses/stijnen2010.md).

## Description

The usual random-effects meta-analysis works in two steps. First each trial is reduced to an effect size and a sampling
variance, for example a log odds ratio and its large-sample variance. Then the effect sizes are pooled as if each one were
normally distributed with a known variance. With rare events this breaks down: a trial with no events in one arm needs a
continuity correction before a log odds ratio exists, the variance is estimated badly, and the estimate and its variance are
correlated. Stijnen, Hamza and Ozdemir (2010, Statistics in Medicine, 29, 3046 to 3067) describe one-step models that keep the
random effects normal but replace the normal within-study model by the exact distribution of the counts: binomial for
events out of patients, Poisson for events over person-time. These are generalized linear mixed models, fitted with `rma.glmm`.

This page fits both kinds of model to two sets of trials of anti-infective catheters, taken from the metadat collection:

## Code

1. Load the two data sets.
2. Part 1, one arm: pool the logit of the infection risk in the control arm with a normal model (`rma`, `measure = "PLO"`, maximum likelihood) and with a binomial model (`rma.glmm`). Back-transform to a risk with the inverse logit.
3. Part 1, two arms: pool the log odds ratio with the normal model and with the four `rma.glmm` models.
4. Part 2, one arm: pool the log of the infection rate in the control arm (per 1000 catheter days) with a normal model (`measure = "IRLN"`) and with a Poisson model.
5. Part 2, two arms: pool the log incidence rate ratio with the normal model and with `UM.FS`, `UM.RS` and `CM.EL`.

```python
# Sparse event data: approximate (normal) likelihood against exact (binomial or Poisson) likelihood
import numpy as np
import metafor as mf

## Part 1: infection counts in two arms (18 catheter trials)
dat = mf.load_dataset("dat.nielweise2007")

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
dat2 = mf.load_dataset("dat.nielweise2008")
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

These snippets run on their own from a clone of the repository (see Getting started).

In R the default for `CM.EL` with odds ratios takes the noncentral hypergeometric density from the BiasedUrn package. That
package was not installed here, so the R snippet asks for the density that <code>metafor</code> computes itself
(`control = list(dnchgcalc = "dnoncenhypergeom")`). This is the same model.

## Output

What the code above prints:

```text
   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.0359 0.0231 0.0552 0.0075 0.1547 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.0294 0.0180 0.0478 0.0048 0.1598 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.2584 0.1298 0.5144 0.0440 1.5192 


   pred  ci.lb  ci.ub  pi.lb   pi.ub 
 4.0580 2.5803 6.3819 1.2320 13.3661 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.6211 0.3898 0.9897 0.2710 1.4235 
```

## Results

One trial in part 1 has no infection in either arm. It carries no information about the odds ratio and is left out of all
five odds ratio models (`drop00 = TRUE`), so these use 17 of the 18 trials. The single-arm models use all 18. Part 2 uses all 9 trials.

Estimates, standard errors and intervals are on the analysis scale (logit, log odds ratio, log rate, log rate ratio); the rows marked back-transformed are risks, odds ratios, rates and rate ratios.

### Part 1: risk in the control arm

| Quantity | Python |
|---|---|
| Normal model: estimate | -3.29152 |
| Normal model: standard error | 0.230692 |
| Normal model: CI lower | -3.74367 |
| Normal model: CI upper | -2.83938 |
| Normal model: tau^2 | 0.607336 |
| Normal model: log-likelihood | -25.645 |
| Normal model: back-transformed estimate | 0.0358631 |
| Normal model: back-transformed CI lower | 0.0231199 |
| Normal model: back-transformed CI upper | 0.0552331 |
| Binomial model: estimate | -3.49644 |
| Binomial model: standard error | 0.256991 |
| Binomial model: CI lower | -4.00014 |
| Binomial model: CI upper | -2.99275 |
| Binomial model: tau^2 | 0.812354 |
| Binomial model: log-likelihood | -29.5783 |
| Binomial model: back-transformed estimate | 0.0294136 |
| Binomial model: back-transformed CI lower | 0.0179838 |
| Binomial model: back-transformed CI upper | 0.0477544 |

### Part 1: odds ratio

| Quantity | Python |
|---|---|
| Normal model: estimate | -0.966427 |
| Normal model: standard error | 0.236242 |
| Normal model: CI lower | -1.42945 |
| Normal model: CI upper | -0.503401 |
| Normal model: tau^2 | 0 |
| Normal model: log-likelihood | -25.1814 |
| Normal model: back-transformed estimate | 0.38044 |
| Normal model: back-transformed CI lower | 0.23944 |
| Normal model: back-transformed CI upper | 0.604471 |
| UM.FS: estimate | -1.23692 |
| UM.FS: standard error | 0.280409 |
| UM.FS: CI lower | -1.78651 |
| UM.FS: CI upper | -0.687329 |
| UM.FS: tau^2 | 0.319794 |
| UM.FS: log-likelihood | -49.5186 |
| UM.FS: back-transformed estimate | 0.290277 |
| UM.FS: back-transformed CI lower | 0.167544 |
| UM.FS: back-transformed CI upper | 0.502918 |
| UM.RS: estimate | -1.28122 |
| UM.RS: standard error | 0.329647 |
| UM.RS: CI lower | -1.92732 |
| UM.RS: CI upper | -0.635128 |
| UM.RS: tau^2 | 0.725846 |
| UM.RS: log-likelihood | -74.8577 |
| UM.RS: back-transformed estimate | 0.277697 |
| UM.RS: back-transformed CI lower | 0.145538 |
| UM.RS: back-transformed CI upper | 0.529868 |
| CM.AL: estimate | -1.30265 |
| CM.AL: standard error | 0.338641 |
| CM.AL: CI lower | -1.96638 |
| CM.AL: CI upper | -0.638929 |
| CM.AL: tau^2 | 0.600685 |
| CM.AL: log-likelihood | -17.9758 |
| CM.AL: back-transformed estimate | 0.27181 |
| CM.AL: back-transformed CI lower | 0.139963 |
| CM.AL: back-transformed CI upper | 0.527857 |
| CM.EL: estimate | -1.35316 |
| CM.EL: standard error | 0.350984 |
| CM.EL: CI lower | -2.04107 |
| CM.EL: CI upper | -0.665242 |
| CM.EL: tau^2 | 0.693458 |
| CM.EL: log-likelihood | -24.9445 |
| CM.EL: back-transformed estimate | 0.258423 |
| CM.EL: back-transformed CI lower | 0.129889 |
| CM.EL: back-transformed CI upper | 0.514149 |

### Part 2: rate in the control arm

| Quantity | Python |
|---|---|
| Normal model: estimate | 1.46516 |
| Normal model: standard error | 0.229618 |
| Normal model: CI lower | 1.01512 |
| Normal model: CI upper | 1.9152 |
| Normal model: tau^2 | 0.318405 |
| Normal model: log-likelihood | -9.19272 |
| Normal model: back-transformed estimate | 4.32824 |
| Normal model: back-transformed CI lower | 2.75969 |
| Normal model: back-transformed CI upper | 6.78831 |
| Poisson model: estimate | 1.40069 |
| Poisson model: standard error | 0.231014 |
| Poisson model: CI lower | 0.947914 |
| Poisson model: CI upper | 1.85347 |
| Poisson model: tau^2 | 0.316526 |
| Poisson model: log-likelihood | -18.1189 |
| Poisson model: back-transformed estimate | 4.05801 |
| Poisson model: back-transformed CI lower | 2.58032 |
| Poisson model: back-transformed CI upper | 6.38194 |

### Part 2: incidence rate ratio

| Quantity | Python |
|---|---|
| Normal model: estimate | -0.365492 |
| Normal model: standard error | 0.206984 |
| Normal model: CI lower | -0.771174 |
| Normal model: CI upper | 0.0401903 |
| Normal model: tau^2 | 0.036957 |
| Normal model: log-likelihood | -9.46043 |
| Normal model: back-transformed estimate | 0.693855 |
| Normal model: back-transformed CI lower | 0.46247 |
| Normal model: back-transformed CI upper | 1.04101 |
| UM.FS: estimate | -0.458745 |
| UM.FS: standard error | 0.224827 |
| UM.FS: CI lower | -0.899396 |
| UM.FS: CI upper | -0.0180926 |
| UM.FS: tau^2 | 0.0956217 |
| UM.FS: log-likelihood | -34.6458 |
| UM.FS: back-transformed estimate | 0.632077 |
| UM.FS: back-transformed CI lower | 0.406815 |
| UM.FS: back-transformed CI upper | 0.98207 |
| UM.RS: estimate | -0.467552 |
| UM.RS: standard error | 0.223335 |
| UM.RS: CI lower | -0.905281 |
| UM.RS: CI upper | -0.0298227 |
| UM.RS: tau^2 | 0.0912369 |
| UM.RS: log-likelihood | -48.6845 |
| UM.RS: back-transformed estimate | 0.626534 |
| UM.RS: back-transformed CI lower | 0.404428 |
| UM.RS: back-transformed CI upper | 0.970618 |
| CM.EL: estimate | -0.476239 |
| CM.EL: standard error | 0.2377 |
| CM.EL: CI lower | -0.942124 |
| CM.EL: CI upper | -0.0103551 |
| CM.EL: tau^2 | 0.122561 |
| CM.EL: log-likelihood | -15.1294 |
| CM.EL: back-transformed estimate | 0.621115 |
| CM.EL: back-transformed CI lower | 0.389799 |
| CM.EL: back-transformed CI upper | 0.989698 |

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

Python:

```python
# Forest plot of the trial odds ratios under the normal model (part 1). Writes fig_forest_py.png.
import matplotlib
matplotlib.use("Agg")
import numpy as np
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset("dat.nielweise2007")
labels = [f"{a}, {int(y)}" for a, y in zip(dat["author"], dat["year"])]
fit = mf.rma(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], method="ML", drop00=True, slab=labels)
plot = mf.forest(fit, atransf=np.exp, at=np.log([0.01, 0.1, 1, 10]), xlab="Odds ratio (log scale)",
                 header=["Trial", "Odds ratio [95% CI]"], mlab="Normal model (ML)", cex=0.8, draw=False)
fig, ax = render(plot["trace"], figsize=(9, 7))
fig.set_size_inches(9, 7)
fig.savefig("fig_forest_py.png", dpi=150)
```

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:stijnen2010).

![Python: forest plot of the trial odds ratios](stijnen2010_files/fig_forest_py.png)

## How to read this

The normal model gives an odds ratio of 0.38; the four exact models give 0.29, 0.28, 0.27 and 0.26 (`UM.FS`, `UM.RS`, `CM.AL`, `CM.EL`). The continuity correction that the normal model needs for trials with a zero count pulls the per-trial odds ratios toward 1, and so the pooled value as well. The estimate of tau^2 is 0.00 under the normal model and between 0.32 and 0.73 under the exact models. Inflated sampling variances of sparse trials hide the between-trial variance. The intervals of the exact models are wider as a result, which is the more honest statement of the uncertainty. The rate ratio is 0.69 under the normal model and about 0.62 under the exact models.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:stijnen2010).

## Not yet available

- In Python, `rma.glmm` is fitted by the package's own engine; lme4, GLMMadaptive and BiasedUrn are not used. The numerical differences this causes for these data are the ones listed above.

| Measure | Python |
|---|---|
| `RR` (log risk ratio) | not implemented |
| `RD` (risk difference) | not implemented |
| `PR` (single-arm proportion) | fit failed |
| `PLN` (single-arm log proportion) | fit failed |

  "Fit failed" is the message that the model could not be fitted to these data; it is not a missing feature. `"PR"` fails in R as well as in Python on these data, so that failure is a property of the data and the identity link, not of one package.
  Python has no `"RR"` or `"RD"` models at all (it raises a not-implemented error) and, unlike R, it fails to fit `"PLN"` here.
  Nothing else on this page needs these measures.
- The arguments that pass a `family`, a `link`, or request the fitted lme4 object back (`retfit`, `retdat`) are not available in Python.
- In R, `CM.EL` for odds ratios with the default settings needs the BiasedUrn package; see the note under the code.

## Credit

Inspired by the Stijnen et al. (2010) page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/analyses:stijnen2010); see the original for the R version. The code, the figure and the text on this page were written for this project. The models are those of Stijnen, Hamza and Ozdemir (2010), Statistics in Medicine, 29, 3046 to 3067.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
