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

```r
# Exact conditional likelihood for odds ratios from 2x2 tables (H2 blocker trials, outcome: persistent or recurrent bleeding)
library(metafor)

dat <- dat.collins1985a
dat <- dat[!is.na(dat$b.xti) & !is.na(dat$b.xci), ]   # trials that report the bleeding outcome

# Usual two-step analysis: log odds ratios with normal sampling errors
dat <- escalc(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat)
nn_ee <- rma(yi, vi, data = dat, method = "EE")
nn_ml <- rma(yi, vi, data = dat, method = "ML")

# Mantel-Haenszel pooled odds ratio
mh <- rma.mh(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat)

# Exact conditional likelihood (noncentral hypergeometric), one common odds ratio
el_ee <- rma.glmm(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat,
                  model = "CM.EL", method = "EE", control = list(dnchgcalc = "dnoncenhypergeom"))

# Exact conditional likelihood with normally distributed true log odds ratios
el_ml <- rma.glmm(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat,
                  model = "CM.EL", method = "ML", control = list(dnchgcalc = "dnoncenhypergeom"))
predict(el_ml, transf = exp)

# Nonparametric alternative to the normal distribution: a discrete mixture on a fixed grid of log odds ratios.
# Own code: conditional likelihood of each table at each grid point, then EM updates of the grid weights only.
condlik <- function(a, n1, c, n2, theta) {
   m <- a + c
   s <- max(0, m - n2):min(n1, m)                    # possible numbers of events in the treated arm
   lw <- lchoose(n1, s) + lchoose(n2, m - s) + s * theta
   exp(lw[s == a] - max(lw)) / sum(exp(lw - max(lw)))
}
grid <- seq(-3, 3, by = 0.05)
L <- sapply(grid, function(theta) mapply(condlik, dat$b.xti, dat$nti, dat$b.xci, dat$nci, theta))   # trials x grid points
w <- rep(1 / length(grid), length(grid))
for (iter in 1:5000) w <- w * colMeans(L / drop(L %*% w))
mix_ll   <- sum(log(L %*% w))
mix_mean <- sum(w * grid)
mix_var  <- sum(w * (grid - mix_mean)^2)
ll_common <- sum(log(mapply(condlik, dat$b.xti, dat$nti, dat$b.xci, dat$nci, coef(el_ee))))          # check against el_ee
```

### Python

```python
# Exact conditional likelihood for odds ratios from 2x2 tables (H2 blocker trials, outcome: persistent or recurrent bleeding)
import numpy as np
import metadat
import metafor as mf

dat = metadat.load("dat.collins1985a", as_frame=True)
dat = dat[dat["b.xti"].notna() & dat["b.xci"].notna()].reset_index(drop=True)   # trials that report the bleeding outcome
tabs = dict(ai=dat["b.xti"], n1i=dat["nti"], ci=dat["b.xci"], n2i=dat["nci"])

# Usual two-step analysis: log odds ratios with normal sampling errors
es = mf.escalc(measure="OR", **tabs)
nn_ee = mf.rma(es["yi"], es["vi"], method="EE")
nn_ml = mf.rma(es["yi"], es["vi"], method="ML")

# Mantel-Haenszel pooled odds ratio
mh = mf.rma_mh(measure="OR", **tabs)

# Exact conditional likelihood (noncentral hypergeometric), one common odds ratio
el_ee = mf.rma_glmm(measure="OR", model="CM.EL", method="EE", **tabs)

# Exact conditional likelihood with normally distributed true log odds ratios
el_ml = mf.rma_glmm(measure="OR", model="CM.EL", method="ML", **tabs)
print(mf.predict(el_ml, transf=np.exp))

# Nonparametric alternative to the normal distribution: a discrete mixture on a fixed grid of log odds ratios.
# Own code: conditional likelihood of each table at each grid point, then EM updates of the grid weights only.
from math import lgamma

def lchoose(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)

def condlik(a, n1, c, n2, theta):
    m = a + c
    s = np.arange(max(0, m - n2), min(n1, m) + 1)   # possible numbers of events in the treated arm
    lw = np.array([lchoose(n1, v) + lchoose(n2, m - v) for v in s]) + s * theta
    return float(np.exp(lw[s == a] - lw.max())[0] / np.exp(lw - lw.max()).sum())

cells = [tuple(int(v) for v in row) for row in zip(dat["b.xti"], dat["nti"], dat["b.xci"], dat["nci"])]
grid = np.linspace(-3, 3, 121)
L = np.array([[condlik(*cell, theta) for theta in grid] for cell in cells])   # trials x grid points
w = np.full(len(grid), 1 / len(grid))
for _ in range(5000):
    w = w * (L / (L @ w)[:, None]).mean(axis=0)
mix_ll = float(np.log(L @ w).sum())
mix_mean = float((w * grid).sum())
mix_var = float((w * (grid - mix_mean) ** 2).sum())
ll_common = sum(np.log(condlik(*cell, float(el_ee.beta[0]))) for cell in cells)   # check against el_ee
```

### Julia

```julia
# Exact conditional likelihood for odds ratios from 2x2 tables (H2 blocker trials, outcome: persistent or recurrent bleeding)
using Metafor
using Metadat

raw = Metadat.dat_collins1985a()
keep = .!ismissing.(raw[Symbol("b.xti")]) .& .!ismissing.(raw[Symbol("b.xci")])   # trials that report the bleeding outcome
tabs = (ai = Int.(raw[Symbol("b.xti")][keep]), n1i = raw.nti[keep], ci = Int.(raw[Symbol("b.xci")][keep]), n2i = raw.nci[keep])

# Usual two-step analysis: log odds ratios with normal sampling errors
es = escalc("OR"; tabs...)
nn_ee = rma(es.yi, es.vi; method = "EE")
nn_ml = rma(es.yi, es.vi; method = "ML")

# Mantel-Haenszel pooled odds ratio
mh = rma_mh(; measure = "OR", tabs...)

# Exact conditional likelihood (noncentral hypergeometric), one common odds ratio
el_ee = rma_glmm(; measure = "OR", model = "CM.EL", method = "EE", tabs...)

# Exact conditional likelihood with normally distributed true log odds ratios
el_ml = rma_glmm(; measure = "OR", model = "CM.EL", method = "ML", tabs...)
println(predict(el_ml; transf = exp))

# Nonparametric alternative to the normal distribution: a discrete mixture on a fixed grid of log odds ratios.
# Own code: conditional likelihood of each table at each grid point, then EM updates of the grid weights only.
lchoose(n, k) = sum(log, (n - k + 1):n; init = 0.0) - sum(log, 1:k; init = 0.0)
function condlik(a, n1, c, n2, theta)
    m = a + c
    s = max(0, m - n2):min(n1, m)                    # possible numbers of events in the treated arm
    lw = [lchoose(n1, v) + lchoose(n2, m - v) + v * theta for v in s]
    return exp(lw[findfirst(==(a), s)] - maximum(lw)) / sum(exp.(lw .- maximum(lw)))
end
cells = collect(zip(tabs.ai, tabs.n1i, tabs.ci, tabs.n2i))
grid = collect(range(-3, 3; length = 121))
L = [condlik(cell..., theta) for cell in cells, theta in grid]   # trials x grid points
function em_weights(L, iterations)
    w = fill(1 / size(L, 2), size(L, 2))
    for _ in 1:iterations
        w = w .* vec(sum(L ./ (L * w); dims = 1)) ./ size(L, 1)
    end
    return w
end
w = em_weights(L, 5000)
mix_ll = sum(log.(L * w))
mix_mean = sum(w .* grid)
mix_var = sum(w .* (grid .- mix_mean) .^ 2)
ll_common = sum(log(condlik(cell..., el_ee.beta[1])) for cell in cells)   # check against el_ee
```

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`vanhouwelingen1993.R`, `vanhouwelingen1993.py`, `vanhouwelingen1993.jl`) run these snippets and write the numbers to a results file.

In R the default for `CM.EL` takes the noncentral hypergeometric density from the BiasedUrn package. That package was not
installed here, so the R snippet asks for the density that metafor computes itself (`control = list(dnchgcalc = "dnoncenhypergeom")`).
This is the same model.

## Results

Summary of the R 5.3-4 results as odds ratios (H2 antagonist against control, values below 1 favour the treatment):

| Method | Odds ratio | 95% interval (log odds ratio) | tau^2 | Trials |
|---|---|---|---|---|
| Normal model, equal effects | 0.901 | -0.306 to 0.096 | | 25 |
| Normal model, random effects (ML) | 0.874 | -0.368 to 0.098 | 0.046 | 25 |
| Mantel-Haenszel | 0.886 | -0.316 to 0.074 | | 25 |
| Exact likelihood, common odds ratio | 0.886 | -0.316 to 0.073 | | 24 |
| Exact likelihood, normal random effects (ML) | 0.840 | -0.442 to 0.093 | 0.119 | 24 |

The exact-likelihood fits use one trial fewer than the other methods. One trial has no bleeding in either arm. Its table says nothing about the odds ratio, and `rma.glmm` leaves it out
(`drop00 = TRUE`); the two-step analysis keeps it, with a continuity correction.

### Two-step analysis and Mantel-Haenszel

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Normal model, equal effects: estimate (log odds ratio) | -0.104749 | -0.104749 | -0.104749 | 2.2e-16 | ok |
| Normal model, equal effects: standard error | 0.102532 | 0.102532 | 0.102532 | 3.9e-16 | ok |
| Normal model, equal effects: CI lower | -0.305708 | -0.305708 | -0.305708 | 4.4e-16 | ok |
| Normal model, equal effects: CI upper | 0.0962096 | 0.0962096 | 0.0962096 | 5.8e-16 | ok |
| Normal model, equal effects: odds ratio | 0.90055 | 0.90055 | 0.90055 | 2.2e-16 | ok |
| Normal model, equal effects: tau^2 | 0 | 0 | 0 | 0 | ok |
| Normal model, equal effects: log-likelihood | -29.8085 | -29.8085 | -29.8085 | 2.1e-14 | ok |
| Normal model, equal effects: trials used | 25 | 25 | 25 | 0 | ok |
| Normal model, random effects (ML): estimate (log odds ratio) | -0.135031 | -0.135031 | -0.135031 | 2.8e-16 | ok |
| Normal model, random effects (ML): standard error | 0.118689 | 0.118689 | 0.118689 | 2.9e-16 | ok |
| Normal model, random effects (ML): CI lower | -0.367657 | -0.367657 | -0.367657 | 8.9e-16 | ok |
| Normal model, random effects (ML): CI upper | 0.0975946 | 0.0975946 | 0.0975946 | 6.1e-16 | ok |
| Normal model, random effects (ML): odds ratio | 0.873689 | 0.873689 | 0.873689 | 1.1e-16 | ok |
| Normal model, random effects (ML): tau^2 | 0.0463352 | 0.0463352 | 0.0463352 | 1.0e-16 | ok |
| Normal model, random effects (ML): log-likelihood | -29.6848 | -29.6848 | -29.6848 | 5.3e-14 | ok |
| Normal model, random effects (ML): trials used | 25 | 25 | 25 | 0 | ok |
| Mantel-Haenszel: estimate (log odds ratio) | -0.121113 | -0.121113 | -0.121113 | 4.2e-17 | ok |
| Mantel-Haenszel: standard error | 0.0993563 | 0.0993563 | 0.0993563 | 0 | ok |
| Mantel-Haenszel: CI lower | -0.315848 | -0.315848 | -0.315848 | 5.0e-16 | ok |
| Mantel-Haenszel: CI upper | 0.0736215 | 0.0736215 | 0.0736215 | 4.9e-16 | ok |
| Mantel-Haenszel: odds ratio | 0.885934 | 0.885934 | 0.885934 | 3.3e-16 | ok |
| Mantel-Haenszel: tau^2 | 0 | 0 | 0 | 0 | ok |
| Mantel-Haenszel: log-likelihood | -28.1905 | -28.1905 | -28.1905 | 3.6e-14 | ok |
| Mantel-Haenszel: trials used | 25 | 25 | 25 | 0 | ok |

### Exact conditional likelihood

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Common odds ratio: estimate (log odds ratio) | -0.121587 | -0.121589 | -0.121589 | 1.6e-06 | differs by more than 1e-6 |
| Common odds ratio: standard error | 0.0993723 | 0.0995579 | 0.0993517 | 1.9e-04 | differs by more than 1e-6 |
| Common odds ratio: CI lower | -0.316353 | -0.316719 | -0.316315 | 3.7e-04 | differs by more than 1e-6 |
| Common odds ratio: CI upper | 0.0731786 | 0.0735408 | 0.0731367 | 3.6e-04 | differs by more than 1e-6 |
| Common odds ratio: odds ratio | 0.885514 | 0.885512 | 0.885512 | 1.4e-06 | differs by more than 1e-6 |
| Common odds ratio: tau^2 | 0 | 0 | 0 | 0 | ok |
| Common odds ratio: log-likelihood | -53.6789 | -53.6789 | -53.6789 | 1.3e-10 | ok |
| Common odds ratio: trials used | 24 | 24 | 24 | 0 | ok |
| Normal random effects (ML): estimate (log odds ratio) | -0.174407 | -0.174406 | -0.174407 | 4.6e-07 | ok |
| Normal random effects (ML): standard error | 0.13637 | 0.136459 | 0.136505 | 1.3e-04 | differs by more than 1e-6 |
| Normal random effects (ML): CI lower | -0.441688 | -0.441861 | -0.441951 | 2.6e-04 | differs by more than 1e-6 |
| Normal random effects (ML): CI upper | 0.0928743 | 0.0930485 | 0.0931377 | 2.6e-04 | differs by more than 1e-6 |
| Normal random effects (ML): odds ratio | 0.839955 | 0.839956 | 0.839955 | 3.8e-07 | ok |
| Normal random effects (ML): tau^2 | 0.11921 | 0.11921 | 0.11921 | 8.9e-07 | ok |
| Normal random effects (ML): log-likelihood | -52.9901 | -52.9901 | -52.9901 | 1.3e-09 | ok |
| Normal random effects (ML): trials used | 24 | 24 | 24 | 0 | ok |
| Normal random effects (ML): prediction interval lower (odds ratio) | 0.40576 | 0.405736 | 0.405721 | 3.9e-05 | differs by more than 1e-6 |
| Normal random effects (ML): prediction interval upper (odds ratio) | 1.73877 | 1.73888 | 1.73894 | 1.7e-04 | differs by more than 1e-6 |

### Likelihood of each trial

`llplot` with `measure = "OR"` draws the exact conditional likelihood of the log odds ratio for each trial, scaled to the same
area. Thick dark curves belong to precise trials, thin pale curves to small ones.

Python:

```python
# Likelihood of the log odds ratio in each trial (exact conditional likelihood). Writes fig_llplot_py.png.
import matplotlib
matplotlib.use("Agg")
import metadat
import metafor as mf
from metafor.plot_render import render

dat = metadat.load("dat.collins1985a", as_frame=True)
dat = dat[dat["b.xti"].notna() & dat["b.xci"].notna()]
plot = mf.llplot(measure="OR", ai=dat["b.xti"], n1i=dat["nti"], ci=dat["b.xci"], n2i=dat["nci"], xlim=(-4, 4),
                 xlab="Log odds ratio", ylab="Scaled likelihood", draw=False)
fig, ax = render(plot["trace"], figsize=(9, 7))
fig.set_size_inches(9, 7)
fig.savefig("fig_llplot_py.png", dpi=150)
```

![Python: likelihood of the log odds ratio in each trial](fig_llplot_py.png)

Julia:

```julia
# Likelihood of the log odds ratio in each trial (exact conditional likelihood). Writes fig_llplot_jl.png. Needs CairoMakie.
using Metafor
using Metafor: render_trace
using Metadat

raw = Metadat.dat_collins1985a()
keep = .!ismissing.(raw[Symbol("b.xti")]) .& .!ismissing.(raw[Symbol("b.xci")])
ai = Int.(raw[Symbol("b.xti")][keep]); ci = Int.(raw[Symbol("b.xci")][keep])
bi = raw.nti[keep] .- ai; di = raw.nci[keep] .- ci        # the four cells: the group-size form is not yet available here
plot = llplot("OR"; ai = ai, bi = bi, ci = ci, di = di, xlim = (-4, 4), xlab = "Log odds ratio", ylab = "Scaled likelihood",
              draw = false)
render_trace(plot.trace; file = joinpath(@__DIR__, "fig_llplot_jl.png"), size = (900, 700))
```

![Julia: likelihood of the log odds ratio in each trial](fig_llplot_jl.png)

R (shown for reference, not run here):

```r
# Likelihood of the log odds ratio in each trial (exact conditional likelihood).
# Not run for this page: llplot() with measure = "OR" needs the BiasedUrn package in R, which was not installed.
library(metafor)

dat <- dat.collins1985a
dat <- dat[!is.na(dat$b.xti) & !is.na(dat$b.xci), ]
png("fig_llplot_r.png", width = 9, height = 7, units = "in", res = 150)
llplot(measure = "OR", ai = b.xti, n1i = nti, ci = b.xci, n2i = nci, data = dat, xlim = c(-4, 4),
       xlab = "Log odds ratio", ylab = "Scaled likelihood")
dev.off()
```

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

| Quantity | R | Python | Julia | Largest difference from R | Check |
|---|---|---|---|---|---|
| Log-likelihood at the common odds ratio, recomputed | -53.6789 | -53.6789 | -53.6789 | 1.3e-10 | ok |
| Mixture log-likelihood | -51.7675 | -51.7675 | -51.7675 | 1.3e-13 | ok |
| Mixture mean (log odds ratio) | -0.213802 | -0.213802 | -0.213802 | 4.6e-15 | ok |
| Mixture variance | 0.2209 | 0.2209 | 0.2209 | 5.7e-15 | ok |
| Grid point with the largest weight | 0.05 | 0.05 | 0.05 | 3.0e-16 | ok |
| Largest single weight | 0.479011 | 0.479011 | 0.479011 | 1.9e-13 | ok |
| Total weight on grid points below 0 | 0.213183 | 0.213183 | 0.213183 | 7.4e-15 | ok |
| Weight within 0.1 of a log odds ratio of 0 | 0.786818 | 0.786818 | 0.786818 | 7.4e-15 | ok |
| Weight within 0.2 of a log odds ratio of -1.1 | 0.213182 | 0.213182 | 0.213182 | 7.6e-15 | ok |

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 51 quantities. 41 of them agree with R to within 1e-6 in both languages. 10 differ by more than 1e-6; the largest difference is 3.7e-04. The quantities that differ are listed here with the larger of the two differences (Python against R, Julia against R):

| Section | Quantity | Python minus R | Julia minus R |
|---|---|---|---|
| Exact conditional likelihood | Common odds ratio: estimate (log odds ratio) | -1.6e-06 | -1.6e-06 |
| Exact conditional likelihood | Common odds ratio: standard error | 1.9e-04 | -2.1e-05 |
| Exact conditional likelihood | Common odds ratio: CI lower | -3.7e-04 | 3.9e-05 |
| Exact conditional likelihood | Common odds ratio: CI upper | 3.6e-04 | -4.2e-05 |
| Exact conditional likelihood | Common odds ratio: odds ratio | -1.4e-06 | -1.4e-06 |
| Exact conditional likelihood | Normal random effects (ML): standard error | 8.9e-05 | 1.3e-04 |
| Exact conditional likelihood | Normal random effects (ML): CI lower | -1.7e-04 | -2.6e-04 |
| Exact conditional likelihood | Normal random effects (ML): CI upper | 1.7e-04 | 2.6e-04 |
| Exact conditional likelihood | Normal random effects (ML): prediction interval lower (odds ratio) | -2.5e-05 | -3.9e-05 |
| Exact conditional likelihood | Normal random effects (ML): prediction interval upper (odds ratio) | 1.1e-04 | 1.7e-04 |

What lies behind the differences:

- The two-step analysis, the Mantel-Haenszel method and the grid mixture agree with R to rounding error.
- For the exact likelihood, the estimates, tau^2 and the log-likelihoods agree with R to about 1e-6. The standard errors
  differ in the fourth decimal, and with them the confidence and prediction intervals. These standard errors come from a
  numerically differentiated Hessian, and the three languages differentiate it differently. For the common odds ratio, Julia is closer to R (2e-5) than Python (2e-4).

## How to read it

- **All methods agree on the direction and on the uncertainty.** Every pooled odds ratio lies between 0.84 and 0.90, and every
  95% interval includes 1. The data do not show a clear effect of the treatment on bleeding.
- **Mantel-Haenszel and the exact common odds ratio are nearly the same.** Both avoid the continuity correction; their odds ratios are 0.8859 and 0.8855.
  The two-step equal-effects estimate (0.9006) is a little closer to 1.
- **The exact likelihood finds more heterogeneity.** tau^2 is 0.046 in the two-step random-effects model and 0.119 with the exact
  likelihood. The prediction interval for the odds ratio in a new trial runs from 0.41 to 1.74.
- **Is the heterogeneity needed?** The log-likelihood rises from -53.679 (common odds ratio) to -52.990 (normal random effects), a gain of
  about 0.69 for one extra parameter. Twice that gain is about 1.4, which is weak evidence for heterogeneity.
- **The mixture.** The grid mixture reaches a log-likelihood of -51.768, higher than the normal model because it is free to take any shape.
  Its mean is -0.214 and its variance 0.221 on the log odds ratio scale. The weight collects in two places: 0.79 of it
  within 0.1 of a log odds ratio of 0 (the largest single weight, 0.48, is at the grid point 0.05), and 0.21 within 0.2 of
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
