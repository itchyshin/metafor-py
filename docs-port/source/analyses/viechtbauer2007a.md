# Confidence intervals for the between-study variance

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Confidence intervals for the between-study variance</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2007a).

Checked against R <code>metafor</code> 5.3-4: 82 values, largest difference 1.4e-11. [Details](../r-check/analyses/viechtbauer2007a.md)

## Description

The between-study variance tau2 is estimated with considerable uncertainty when a meta-analysis has only a handful of studies,
yet most reports give a point estimate alone. This page shows three ways to get an interval for tau2 in <code>metafor</code>. The Q-profile method
(Viechtbauer, 2007, Statistics in Medicine) finds the values of tau2 for which the generalised Q statistic equals the relevant chi-square quantiles; the
profile likelihood method collects the values of tau2 that a likelihood ratio test does not reject; a parametric bootstrap simulates new data sets from the
fitted model and takes percentiles of the re-estimated tau2. A Wald interval is not offered for tau2 because its sampling distribution is skewed and bounded at zero.

The data are nine trials of corticosteroid treatment before preterm birth, from the `dat.collins1985b` data set of the metadat package (<code>metafor</code> for Python ships the same data), analysed as log odds ratios of preterm birth.

## Code

1. Compute log odds ratios and sampling variances with `escalc`.
2. Fit the random-effects model by REML and read the Q-profile interval from `confint` (the default) and the profile likelihood interval from `confint(type = "PL")`.
3. Repeat for ML (profile likelihood) and DL (Q-profile).
4. Fit the same model as a multilevel model with one random intercept per trial (`rma.mv`) and get its profile likelihood interval.
5. Profile the REML log-likelihood on a fixed grid of tau2 values and draw the profile plot.
6. Run the parametric bootstrap from a file of fixed normal draws.

```python
# Confidence intervals for the between-study variance: Q-profile, profile likelihood and a parametric bootstrap
import numpy as np
import pandas as pd
import metafor as mf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Log odds ratios for preterm birth, corticosteroid trials (nine trials)
d = pd.DataFrame(mf.load_dataset("dat.collins1985b"))
dat = mf.escalc("OR", ai=d["pre.xti"], n1i=d["pre.nti"], ci=d["pre.xci"], n2i=d["pre.nci"], data=d)
d["yi"], d["vi"] = np.asarray(dat["yi"]), np.asarray(dat["vi"])
yi, vi = d["yi"].to_numpy(), d["vi"].to_numpy()

res = mf.rma_uni(yi, vi, method="REML")
print(res)

# Q-profile interval (the default) and profile likelihood interval for tau^2 from the REML fit
ci_qp = mf.confint(res)
ci_pl = mf.confint(res, type="PL")
print(ci_qp); print(ci_pl)

# Profile likelihood interval after ML estimation, and the Q-profile interval from the DerSimonian-Laird fit
res_ml = mf.rma_uni(yi, vi, method="ML")
ci_ml_pl = mf.confint(res_ml, type="PL")
res_dl = mf.rma_uni(yi, vi, method="DL")
ci_dl = mf.confint(res_dl)

# The same random-effects model as a multilevel model with one random intercept per trial
res_mv = mf.rma_mv(d["yi"], d["vi"], random="~ 1 | id", data=d)
ci_mv = mf.confint(res_mv)
print(ci_mv)

# Profile of the restricted log-likelihood over tau^2 (and sigma^2 in the multilevel fit) on a fixed grid
prof = mf.profile(res, xlim=(0.05, 2), steps=12)
prof_mv = mf.profile(res_mv, sigma2=1, xlim=(0.05, 2), steps=12)
plt.figure(figsize=(7, 5.2))
mf.plot_profile(mf.profile(res, xlim=(0.05, 2), steps=40))
plt.savefig("profile-Python.png", dpi=110)

# Parametric bootstrap of tau^2: simulate y* ~ N(mu, vi + tau^2) from the DerSimonian-Laird fit, refit with DL, collect tau^2*.
# (DL is closed-form, so every bootstrap sample gives an estimate; an iterative estimator can fail to converge in some samples.)
# The 500 x 9 standard normal draws are read from a file so that every language resamples the same numbers.
Z = np.loadtxt("boot-normals.csv", delimiter=",")
mu, tau2 = float(res_dl.beta[0]), float(res_dl.tau2)
tau2_boot = np.array([mf.rma_uni(mu + np.sqrt(vi + tau2) * z, vi, method="DL").tau2 for z in Z])
print(np.quantile(tau2_boot, [0.025, 0.975]))   # percentile interval
print(tau2_boot.mean(), np.mean(tau2_boot == 0))
```

These snippets run on their own from a clone of the repository (see Getting started) and `boot-normals.csv` is in the working directory.

## Output

What the code above prints:

```text
Random-Effects Model (k = 9; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3008 (SE = 0.2201)
tau (square root of estimated tau^2 value):      0.5484
I^2 (total heterogeneity / total variability):   75.92%
H^2 (total variability / sampling variability):  4.15

Test for Heterogeneity:
Q(df = 8) = 27.2649, p-val = 0.0006

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub    
 -0.5181  0.2236  -2.3167  0.0205  -0.9564  -0.0798  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


       estimate   ci.lb   ci.ub 
tau^2    0.3008  0.0723  2.2027 
tau      0.5484  0.2689  1.4842 
I^2(%)  75.9238 43.1209 95.8494 
H^2      4.1535  1.7581 24.0929 


       estimate   ci.lb   ci.ub 
tau^2    0.3008  0.0427  1.4747 
tau      0.5484  0.2067  1.2144 
I^2(%)  75.9238 30.9434 93.9247 
H^2      4.1535  1.4481 16.4600 


        estimate  ci.lb  ci.ub 
sigma^2   0.3008 0.0427 1.4747 
sigma     0.5484 0.2067 1.2144 

[0.         0.71266205]
0.23921438143384222 0.042
```

## Results

### Interval estimates

| Profile likelihood interval, ML fit | Python |
|---|---|
| tau2 estimate | 0.238566 |
| tau2 lower | 0.0265565 |
| tau2 upper | 1.13075 |
| tau lower | 0.162962 |
| tau upper | 1.06337 |
| I2 lower (%) | 21.778 |
| I2 upper (%) | 92.2206 |
| H2 lower | 1.27841 |
| H2 upper | 12.8545 |

### Profile of the log-likelihood

| Profile of the REML log-likelihood (rma) | Python |
|---|---|
| tau2 = 0.0500 | -10.697 |
| tau2 = 0.2273 | -9.04629 |
| tau2 = 0.4045 | -9.05599 |
| tau2 = 0.5818 | -9.32603 |
| tau2 = 0.7591 | -9.65314 |
| tau2 = 0.9364 | -9.98525 |
| tau2 = 1.1136 | -10.3062 |
| tau2 = 1.2909 | -10.6112 |
| tau2 = 1.4682 | -10.8991 |
| tau2 = 1.6455 | -11.1706 |
| tau2 = 1.8227 | -11.4268 |
| tau2 = 2.0000 | -11.6688 |

| Profile of the REML log-likelihood (rma.mv) | Python |
|---|---|
| sigma2 = 0.0500 | -10.697 |
| sigma2 = 0.2273 | -9.04629 |
| sigma2 = 0.4045 | -9.05599 |
| sigma2 = 0.5818 | -9.32603 |
| sigma2 = 0.7591 | -9.65314 |
| sigma2 = 0.9364 | -9.98525 |
| sigma2 = 1.1136 | -10.3062 |
| sigma2 = 1.2909 | -10.6112 |
| sigma2 = 1.4682 | -10.8991 |
| sigma2 = 1.6455 | -11.1706 |
| sigma2 = 1.8227 | -11.4268 |
| sigma2 = 2.0000 | -11.6688 |

### Figures

The profile of the REML log-likelihood for tau2 from the `profile` plot (40 grid points).

![Python profile plot](viechtbauer2007a_files/profile-Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2007a).

## How to read this

The REML estimate of tau2 is 0.301, and the Q-profile interval runs from 0.072 to 2.203: the upper limit is about 7 times the estimate. With nine trials the data fit a wide range of heterogeneity. In terms of I2 the Q-profile interval is 43% to 96%. The profile likelihood interval (0.043 to 1.475) is shorter than the Q-profile interval on these data, and it depends on a large-sample approximation, which is rough for nine trials. The Q-profile interval rests on an exact distributional result when the effect sizes are normal with known variances. The DL fit gives the same interval as the REML fit; only the point estimate inside it changes (0.230 against 0.301).

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2007a).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
