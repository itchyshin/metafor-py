# Odds ratios from 2x2 tables: the exact conditional likelihood

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Odds ratios from 2x2 tables: the exact conditional likelihood</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:vanhouwelingen1993).

Checked against R <code>metafor</code> 5.3-4: 61 values, 10 of them above the tolerance of the check (largest difference 3.7e-04). The recorded reason is on the [details page](../r-check/analyses/vanhouwelingen1993.md).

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

## Code

1. Load the data and keep the trials that give the bleeding outcome in both arms.
2. For comparison, run the usual two-step analysis: log odds ratios with `escalc`, then an equal-effects and a random-effects model (maximum likelihood) with `rma`.
3. Compute the Mantel-Haenszel pooled odds ratio with `rma.mh`.
4. Fit the exact conditional likelihood with one common odds ratio: `rma.glmm` with `model = "CM.EL"` and `method = "EE"`.
5. Fit the exact conditional likelihood with normally distributed true log odds ratios: the same call with `method = "ML"`.
6. Draw the likelihood of each trial with `llplot`.
7. Replace the normal distribution by a discrete mixture on a grid (own code, described below).

```python
# Exact conditional likelihood for odds ratios from 2x2 tables (H2 blocker trials, outcome: persistent or recurrent bleeding)
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.collins1985a")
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

These snippets run on their own from a clone of the repository (see Getting started).

In R the default for `CM.EL` takes the noncentral hypergeometric density from the BiasedUrn package. That package was not
installed here, so the R snippet asks for the density that <code>metafor</code> computes itself (`control = list(dnchgcalc = "dnoncenhypergeom")`).
This is the same model.

## Output

What the code above prints:

```text
   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.8400 0.6430 1.0973 0.4058 1.7388 
```

## Results

The exact-likelihood fits use one trial fewer than the other methods. One trial has no bleeding in either arm. Its table says nothing about the odds ratio, and `rma.glmm` leaves it out
(`drop00 = TRUE`); the two-step analysis keeps it, with a continuity correction.

### Two-step analysis and Mantel-Haenszel

| Quantity | Python |
|---|---|
| Normal model, equal effects: estimate (log odds ratio) | -0.104749 |
| Normal model, equal effects: standard error | 0.102532 |
| Normal model, equal effects: CI lower | -0.305708 |
| Normal model, equal effects: CI upper | 0.0962096 |
| Normal model, equal effects: odds ratio | 0.90055 |
| Normal model, equal effects: tau^2 | 0 |
| Normal model, equal effects: log-likelihood | -29.8085 |
| Normal model, equal effects: trials used | 25 |
| Normal model, random effects (ML): estimate (log odds ratio) | -0.135031 |
| Normal model, random effects (ML): standard error | 0.118689 |
| Normal model, random effects (ML): CI lower | -0.367657 |
| Normal model, random effects (ML): CI upper | 0.0975946 |
| Normal model, random effects (ML): odds ratio | 0.873689 |
| Normal model, random effects (ML): tau^2 | 0.0463352 |
| Normal model, random effects (ML): log-likelihood | -29.6848 |
| Normal model, random effects (ML): trials used | 25 |
| Mantel-Haenszel: estimate (log odds ratio) | -0.121113 |
| Mantel-Haenszel: standard error | 0.0993563 |
| Mantel-Haenszel: CI lower | -0.315848 |
| Mantel-Haenszel: CI upper | 0.0736215 |
| Mantel-Haenszel: odds ratio | 0.885934 |
| Mantel-Haenszel: tau^2 | 0 |
| Mantel-Haenszel: log-likelihood | -28.1905 |
| Mantel-Haenszel: trials used | 25 |

### Exact conditional likelihood

| Quantity | Python |
|---|---|
| Common odds ratio: estimate (log odds ratio) | -0.121589 |
| Common odds ratio: standard error | 0.0995579 |
| Common odds ratio: CI lower | -0.316719 |
| Common odds ratio: CI upper | 0.0735408 |
| Common odds ratio: odds ratio | 0.885512 |
| Common odds ratio: tau^2 | 0 |
| Common odds ratio: log-likelihood | -53.6789 |
| Common odds ratio: trials used | 24 |
| Normal random effects (ML): estimate (log odds ratio) | -0.174406 |
| Normal random effects (ML): standard error | 0.136459 |
| Normal random effects (ML): CI lower | -0.441861 |
| Normal random effects (ML): CI upper | 0.0930485 |
| Normal random effects (ML): odds ratio | 0.839956 |
| Normal random effects (ML): tau^2 | 0.11921 |
| Normal random effects (ML): log-likelihood | -52.9901 |
| Normal random effects (ML): trials used | 24 |
| Normal random effects (ML): prediction interval lower (odds ratio) | 0.405736 |
| Normal random effects (ML): prediction interval upper (odds ratio) | 1.73888 |

### Likelihood of each trial

`llplot` with `measure = "OR"` draws the exact conditional likelihood of the log odds ratio for each trial, scaled to the same
area. Thick dark curves belong to precise trials, thin pale curves to small ones.

Python:

```python
# Likelihood of the log odds ratio in each trial (exact conditional likelihood). Writes fig_llplot_py.png.
import matplotlib
matplotlib.use("Agg")
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset("dat.collins1985a")
dat = dat[dat["b.xti"].notna() & dat["b.xci"].notna()]
plot = mf.llplot(measure="OR", ai=dat["b.xti"], n1i=dat["nti"], ci=dat["b.xci"], n2i=dat["nci"], xlim=(-4, 4),
                 xlab="Log odds ratio", ylab="Scaled likelihood", draw=False)
fig, ax = render(plot["trace"], figsize=(9, 7))
fig.set_size_inches(9, 7)
fig.savefig("fig_llplot_py.png", dpi=150)
```

![Python: likelihood of the log odds ratio in each trial](vanhouwelingen1993_files/fig_llplot_py.png)

R (shown for reference, not run here).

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

The 1993 paper also estimates the distribution of the true log odds ratios without assuming a shape. The estimate is a discrete distribution: a few support points with weights.

1. Lay a fixed grid over the log odds ratio, from -3 to 3 in steps of 0.05 (121 points).
2. Compute the exact conditional likelihood of every trial at every grid point.
3. Start with equal weights and update only the weights with the EM algorithm, 5000 times. Weights of grid points that the data do not favour shrink toward zero.

What differs from CAMAN: the support points here can only sit on the grid, the number of components is not chosen by a
separate step, and there is no test of the number of components. The result is the nonparametric maximum likelihood estimate restricted to the grid, to the accuracy that
5000 EM steps give. The first row of the table recomputes the log-likelihood of the common odds ratio model with the same
own code, as a check that this code and `rma.glmm` use the same likelihood.

| Quantity | Python |
|---|---|
| Log-likelihood at the common odds ratio, recomputed | -53.6789 |
| Mixture log-likelihood | -51.7675 |
| Mixture mean (log odds ratio) | -0.213802 |
| Mixture variance | 0.2209 |
| Grid point with the largest weight | 0.05 |
| Largest single weight | 0.479011 |
| Total weight on grid points below 0 | 0.213183 |
| Weight within 0.1 of a log odds ratio of 0 | 0.786818 |
| Weight within 0.2 of a log odds ratio of -1.1 | 0.213182 |

## How to read this

Every pooled odds ratio lies between 0.84 and 0.90, and every 95% interval includes 1. The data do not show a clear effect of the treatment on bleeding. Both avoid the continuity correction; their odds ratios are 0.8859 and 0.8855. The two-step equal-effects estimate (0.9006) is a little closer to 1. tau^2 is 0.046 in the two-step random-effects model and 0.119 with the exact likelihood. The prediction interval for the odds ratio in a new trial runs from 0.41 to 1.74. **Is the heterogeneity needed?** The log-likelihood rises from -53.679 (common odds ratio) to -52.990 (normal random effects), a gain of about 0.69 for one extra parameter. Twice that gain is about 1.4, which is weak evidence for heterogeneity.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:vanhouwelingen1993).

## Not yet available

- In R, `llplot` with `measure = "OR"` and `CM.EL` with its default settings need the BiasedUrn package, which was not installed. The R figure was therefore not produced; the R numbers for `CM.EL` use <code>metafor</code>'s own density, as noted above.
- A nonparametric mixture model is not part of <code>metafor</code> in R or in Python. The grid method on this page is a stand-in written for this page, not a package function.
- In Python, `rma.glmm` is fitted by the package's own engine, with the numerical differences listed above.

## Credit

Inspired by the van Houwelingen et al. (1993) page of the <code>metafor</code> project wiki (https://www.metafor-project.org/doku.php/analyses:vanhouwelingen1993); see the original for the R version. The code, the figures and the text on this page were written for this project. The method is that of van Houwelingen, Zwinderman and Stijnen (1993), Statistics in Medicine, 12, 2273 to 2284.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
