# Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators

## Description

The wiki entry that carries this name is an old page that says it is outdated and points to a newer version. This page is a current replacement for the topic the name stands for: the analysis workflow
taught in Lipsey and Wilson's textbook *Practical Meta-Analysis* (2001) for studies that compare two groups on a continuous outcome. The workflow is: convert each study to a standardised mean difference with the
small-sample correction (Hedges' g); combine the studies with a random-effects model whose between-study variance is estimated by the method of moments; judge heterogeneity with the Q statistic; and explain heterogeneity with
moderators, either a categorical moderator (the textbook's "analogue to the ANOVA") or a continuous one (a weighted regression). In metafor all of it is `escalc` followed by `rma`, with the `mods` argument for the moderators.

The data are invented for this page: ten two-group studies with a post-test mean, standard deviation and sample size per group, a setting (school or clinic) and the hours of treatment. The file `studies.csv` and the script `make_data.R`
that wrote it are in this folder; no real data are used. The page runs the workflow in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Read the ten studies.
2. Compute Hedges' g and its sampling variance with `escalc(measure = "SMD")`.
3. Fit the random-effects model with the method-of-moments (`DL`) and REML estimators of the between-study variance.
4. Test the categorical moderator setting; get the mean effect in each setting.
5. Test the continuous moderator hours.
6. Draw a forest plot.

### R

```r
# Random-effects meta-analysis of standardised mean differences with a categorical and a continuous moderator (ten invented studies)
library(metafor)

dat <- read.csv("studies.csv")   # columns: study, setting, hours, n1i, m1i, sd1i, n2i, m2i, sd2i (invented data)

# Standardised mean difference (bias-corrected, Hedges' g) from the group summaries
dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i, m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat, slab = study)

# Overall effect: method-of-moments (DerSimonian-Laird) and REML estimates of the between-study variance
res_dl   <- rma(yi, vi, data = dat, method = "DL")
res_reml <- rma(yi, vi, data = dat, method = "REML")
res_reml

# Categorical moderator (the "analogue to the ANOVA"): test of the moderator and the mean effect in each setting
res_set  <- rma(yi, vi, mods = ~ setting, data = dat)
res_mean <- rma(yi, vi, mods = ~ setting - 1, data = dat)
res_set
coef(summary(res_mean))

# Continuous moderator (a weighted regression on the hours of treatment)
res_hrs <- rma(yi, vi, mods = ~ hours, data = dat)
res_hrs

# Forest plot of the ten studies with the REML summary
png("forest_R.png", width = 7, height = 4.5, units = "in", res = 200)
forest(res_reml, header = TRUE, xlab = "Standardised mean difference", mlab = "Random effects (REML)")
dev.off()
```

### Python

```python
# Random-effects meta-analysis of standardised mean differences with a categorical and a continuous moderator (ten invented studies)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = pd.read_csv("studies.csv")   # columns: study, setting, hours, n1i, m1i, sd1i, n2i, m2i, sd2i (invented data)

# Standardised mean difference (bias-corrected, Hedges' g) from the group summaries
d = mf.escalc(measure="SMD", m1i=dat["m1i"], sd1i=dat["sd1i"], n1i=dat["n1i"], m2i=dat["m2i"], sd2i=dat["sd2i"], n2i=dat["n2i"], data=dat)
dat = pd.DataFrame({"study": dat["study"], "setting": dat["setting"], "hours": dat["hours"],
                    "yi": np.asarray(d["yi"], float), "vi": np.asarray(d["vi"], float)})

# Overall effect: method-of-moments (DerSimonian-Laird) and REML estimates of the between-study variance
res_dl = mf.rma(dat["yi"], dat["vi"], method="DL")
res_reml = mf.rma(dat["yi"], dat["vi"], method="REML", slab=list(dat["study"]))
print(res_reml)

# Categorical moderator (the "analogue to the ANOVA"): test of the moderator and the mean effect in each setting
res_set = mf.rma(dat["yi"], dat["vi"], mods="~ setting", data=dat)
res_mean = mf.rma(dat["yi"], dat["vi"], mods="~ setting - 1", data=dat)
print(res_set)
print(res_mean.beta, res_mean.se)

# Continuous moderator (a weighted regression on the hours of treatment)
res_hrs = mf.rma(dat["yi"], dat["vi"], mods="~ hours", data=dat)
print(res_hrs)

# Forest plot of the ten studies with the REML summary
r = mf.forest(res_reml, header=True, xlab="Standardised mean difference", mlab="Random effects (REML)", draw=False)
fig, ax = render(r["trace"], figsize=(7, 4.5)); fig.set_size_inches(7, 4.5)
fig.savefig("forest_Python.png", dpi=200); plt.close(fig)
```

### Julia

```julia
# Random-effects meta-analysis of standardised mean differences with a categorical and a continuous moderator (ten invented studies)
using Metafor
using Metafor: forest_trace, render_trace

dat = read_metadat("studies"; file = "studies.csv")   # columns: study, setting, hours, n1i, m1i, sd1i, n2i, m2i, sd2i (invented data)

# Standardised mean difference (bias-corrected, Hedges' g) from the group summaries
d = escalc("SMD"; m1i = dat.m1i, sd1i = dat.sd1i, n1i = dat.n1i, m2i = dat.m2i, sd2i = dat.sd2i, n2i = dat.n2i, data = dat)
dat = (study = dat.study, setting = dat.setting, hours = dat.hours, yi = d.yi, vi = d.vi)

# Overall effect: method-of-moments (DerSimonian-Laird) and REML estimates of the between-study variance
res_dl = rma(dat.yi, dat.vi; method = "DL")
res_reml = rma(dat.yi, dat.vi; method = "REML", slab = dat.study)
res_reml

# Categorical moderator (the "analogue to the ANOVA"): test of the moderator and the mean effect in each setting
res_set = rma(dat.yi, dat.vi; mods = "~ setting", data = dat)
res_mean = rma(dat.yi, dat.vi; mods = "~ setting - 1", data = dat)
res_set
res_mean.beta, res_mean.se

# Continuous moderator (a weighted regression on the hours of treatment)
res_hrs = rma(dat.yi, dat.vi; mods = "~ hours", data = dat)
res_hrs

# Forest plot of the ten studies with the REML summary
fr = forest_trace(res_reml; header = true, xlab = "Standardised mean difference", mlab = "Random effects (REML)")
render_trace(fr.trace; file = "forest_Julia.png", size = (700, 450))
```

The scripts that produced the saved results (`lipsey2001.R`, `lipsey2001.py`, `lipsey2001.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## Results

With the method-of-moments estimator the average effect is 0.2884 (standard error 0.0870, interval 0.1180 to 0.4588); with REML it is 0.2867 (standard error 0.0895).
The studies are only mildly heterogeneous: Q = 12.20 on 9 degrees of freedom (p = 0.202), I^2 = 30 percent. In this invented data set the mean effect is
0.455 in schools and 0.098 in clinics; the difference of 0.357 is tested by QM = 5.72 (p = 0.017).

### Effect sizes (Hedges' g, ten studies)

| Effect sizes (Hedges' g, ten studies) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Sum of the ten effect sizes | 2.60226 | 2.60226 | 2.60226 | 2.1e-14 | ok |
| Sum of the ten sampling variances | 0.593788 | 0.593788 | 0.593788 | 4.4e-16 | ok |
| Effect size of study A | 0.307983 | 0.307983 | 0.307983 | 4.0e-15 | ok |
| Sampling variance of study A | 0.0604227 | 0.0604227 | 0.0604227 | 1.4e-17 | ok |

### Overall random-effects model

| Overall random-effects model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: estimate | 0.288402 | 0.288402 | 0.288402 | 1.3e-15 | ok |
| DL: standard error | 0.0869541 | 0.0869541 | 0.0869541 | 1.4e-15 | ok |
| DL: CI lower | 0.117975 | 0.117975 | 0.117975 | 1.3e-15 | ok |
| DL: CI upper | 0.458829 | 0.458829 | 0.458829 | 2.9e-15 | ok |
| DL: tau^2 | 0.0196705 | 0.0196705 | 0.0196705 | 2.5e-15 | ok |
| DL: I^2 (percent) | 26.2492 | 26.2492 | 26.2492 | 2.4e-12 | ok |
| DL: Q statistic (9 df) | 12.2033 | 12.2033 | 12.2033 | 4.1e-13 | ok |
| DL: p value of Q | 0.202092 | 0.202092 | 0.202092 | 2.1e-14 | ok |
| REML: estimate | 0.286747 | 0.286747 | 0.286747 | 1.9e-15 | ok |
| REML: standard error | 0.0895091 | 0.0895091 | 0.0895091 | 1.3e-15 | ok |
| REML: CI lower | 0.111312 | 0.111312 | 0.111312 | 1.1e-15 | ok |
| REML: CI upper | 0.462182 | 0.462182 | 0.462182 | 3.0e-15 | ok |
| REML: tau^2 | 0.0239996 | 0.0239996 | 0.0239996 | 2.2e-15 | ok |
| REML: I^2 (percent) | 30.277 | 30.277 | 30.277 | 1.9e-12 | ok |
| REML: Q statistic (9 df) | 12.2033 | 12.2033 | 12.2033 | 4.1e-13 | ok |
| REML: p value of Q | 0.202092 | 0.202092 | 0.202092 | 2.1e-14 | ok |

### Categorical moderator: setting (school or clinic), REML

| Categorical moderator: setting (school or clinic), REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Mean effect in clinics (intercept) | 0.0975528 | 0.0975528 | 0.0975528 | 1.2e-15 | ok |
| Difference, schools minus clinics | 0.357261 | 0.357261 | 0.357261 | 4.5e-15 | ok |
| Standard error of the difference | 0.149332 | 0.149332 | 0.149332 | 4.4e-16 | ok |
| QM (moderator test, 1 df) | 5.72351 | 5.72351 | 5.72351 | 1.4e-13 | ok |
| p value of QM | 0.0167392 | 0.0167392 | 0.0167392 | 1.4e-15 | ok |
| QE (residual heterogeneity, 8 df) | 6.47974 | 6.47974 | 6.47974 | 2.7e-13 | ok |
| p value of QE | 0.593656 | 0.593656 | 0.593656 | 2.9e-14 | ok |
| Residual tau^2 | 0 | 0 | 0 | 0 | ok |
| Mean effect in schools (model without intercept) | 0.454813 | 0.454813 | 0.454813 | 4.9e-15 | ok |
| Its standard error | 0.0983339 | 0.0983339 | 0.0983339 | 6.9e-17 | ok |
| Its CI lower | 0.262083 | 0.262083 | 0.262083 | 4.8e-15 | ok |
| Its CI upper | 0.647544 | 0.647544 | 0.647544 | 3.9e-15 | ok |

### Continuous moderator: hours of treatment, REML

| Continuous moderator: hours of treatment, REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | -0.0999794 | -0.0999794 | -0.0999794 | 1.1e-14 | ok |
| Slope per hour | 0.0228026 | 0.0228026 | 0.0228026 | 7.9e-16 | ok |
| Standard error of the slope | 0.0101145 | 0.0101145 | 0.0101145 | 1.9e-17 | ok |
| QM (1 df) | 5.08254 | 5.08254 | 5.08254 | 3.7e-13 | ok |
| p value of QM | 0.024168 | 0.024168 | 0.024168 | 5.1e-15 | ok |
| QE (8 df) | 7.12071 | 7.12071 | 7.12071 | 5.2e-14 | ok |
| Residual tau^2 | 0 | 0 | 0 | 0 | ok |

![Forest plot of the ten studies, R](forest_R.png)

![Forest plot of the ten studies, Python](forest_Python.png)

![Forest plot of the ten studies, Julia](forest_Julia.png)

The forest plots are drawn by the plot function of each package and show the random-effects summary of the ten studies.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 39 quantities. The largest absolute difference from R in any of them is 2.4e-12;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.

## How to read it

- **Two estimators, one data set.** The method-of-moments estimate of tau^2 (0.0197) and the REML estimate (0.0240) differ a little, and so do the pooled effects and their standard errors. Report the estimator used. The Q statistic does not depend on it (12.2033 for both).
- **Analogue to the ANOVA.** The moderator test QM compares the settings, and QE is the heterogeneity left within them. With the intercept removed (`~ setting - 1`) the coefficients are the group means directly, but the QM test of that model is a test that both means are zero, not a test of the difference; use the model with the intercept for the difference.
- **Residual heterogeneity of zero.** After either moderator the between-study variance is estimated as 0. With ten studies this is weak evidence that the moderator explains all heterogeneity; the standard errors do not allow for the uncertainty in that estimate.
- **Moderators are observational.** Settings and hours were not randomised across studies, so a moderator effect may stand for something else that differs between studies. With ten studies a continuous moderator and a categorical one cannot be told apart reliably (the two models above fit nearly equally well).
- **Invented data.** Nothing here is an empirical finding.

## Not yet available

Nothing needed for this page is missing in either package.

## Credit

Inspired by the Lipsey and Wilson (2001) analysis entry of the metafor project (https://www.metafor-project.org/doku.php/analyses:lipsey2001, an outdated notice); see the original for the R version. Reference: Lipsey, M. W. and Wilson, D. B. (2001). Practical Meta-Analysis. Sage.
