# Multivariate model with a given sampling covariance matrix

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Multivariate model with a given sampling covariance matrix</p>
```

R write-up on the same data: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1998).

Checked against R <code>metafor</code> 5.3-4: 62 values, largest difference 8.0e-07. [Details](../r-check/analyses/multivariate.md)

## Description

Five trials compare two ways of treating gum disease, and each trial reports two outcomes on the same patients: the
change in probing depth (PD) and the change in clinical attachment level (AL). The two outcomes within a trial are
correlated, so their sampling errors are correlated too. The data set `dat.berkey1998` supplies, for each trial, the two
sampling variances and the sampling covariance (columns `v1i` and `v2i`, which together form a 2 x 2 block per trial).

The multivariate model needs the full sampling variance-covariance matrix V, with one 2 x 2 block per trial and zeros
between trials. It is built here with `bldiag` from the blocks that the data provide. A second fit builds V with `vcalc`
from the variances alone, assuming the same within-trial correlation of 0.5 for every trial, to show the other way of
obtaining V when covariances are not reported.

## Code

1. Split `v1i` and `v2i` by trial into 2 x 2 matrices and combine them with `bldiag` into V (10 x 10).
2. Fit the unstructured model by ML and by REML, with one coefficient per outcome (`mods = ~ 0 + outcome`).
3. Fit the compound-symmetry model by ML and compare the two structures with a likelihood-ratio test.
4. Add the publication year as a moderator with a separate slope for each outcome.
5. Refit the unstructured ML model with V from `vcalc`.

```python
# Multivariate model with a given sampling covariance matrix (5 trials, 2 outcomes each)
import numpy as np
import metafor as mf

dat = mf.load_dataset("dat.berkey1998")
yi = dat["yi"]

# V: one 2 x 2 block per trial (variances and covariance of AL and PD), zeros between trials
blocks = [np.array(dat.loc[dat["trial"] == t, ["v1i", "v2i"]]) for t in dat["trial"].unique()]
V = mf.bldiag(*blocks)

def fit(mods, struct, method, V=V):
    return mf.rma_mv(yi, V, mods=mods, random="~ outcome | trial", struct=struct, data=dat, method=method)

# One coefficient per outcome; each outcome gets its own random effect, and the two may correlate
un_ml = fit("~ 0 + outcome", "UN", "ML")
un_reml = fit("~ 0 + outcome", "UN", "REML")

# Compound symmetry: the two between-trial variances are forced to be equal
cs_ml = fit("~ 0 + outcome", "CS", "ML")
lrt = mf.anova(un_ml, cs_ml)   # likelihood-ratio test of equal variances

# A separate year slope for each outcome (year centred at 1983)
dat["yearc_AL"] = (dat["year"] - 1983) * (dat["outcome"] == "AL")
dat["yearc_PD"] = (dat["year"] - 1983) * (dat["outcome"] == "PD")
un_ml_year = fit("~ 0 + outcome + yearc_AL + yearc_PD", "UN", "ML")

# V built from the variances alone, assuming a within-trial correlation of 0.5
V2 = mf.vcalc(dat["vi"], dat["trial"], obs=dat["outcome"], rho=0.5)
un_ml_vcalc = fit("~ 0 + outcome", "UN", "ML", V=V2)

print(un_ml.beta, lrt.LRT, lrt.pval)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
[-0.33793811  0.34483917] 1.2701989555337825 0.2597293592987735
```

## Results

The first outcome is AL (attachment level), the second PD (probing depth); outcome levels are sorted alphabetically. the year model has two further slope coefficients, shown in its own table below.

### Unstructured, ML

| Unstructured, ML | Python |
|---|---|
| Coefficient: AL | -0.337938 |
| Coefficient: PD | 0.344839 |
| Standard error: AL | 0.0797632 |
| Standard error: PD | 0.0494598 |
| Between-trial variance, AL | 0.0261445 |
| Between-trial variance, PD | 0.007002 |
| Correlation of random effects | 0.69923 |
| Q statistic | 128.227 |
| Log-likelihood | 5.84066 |
| AIC | -1.68131 |
| BIC | -0.168388 |

### Unstructured, REML

| Unstructured, REML | Python |
|---|---|
| Coefficient: AL | -0.339215 |
| Coefficient: PD | 0.353428 |
| Standard error: AL | 0.0879051 |
| Standard error: PD | 0.0588486 |
| Between-trial variance, AL | 0.0326513 |
| Between-trial variance, PD | 0.011733 |
| Correlation of random effects | 0.608799 |
| Q statistic | 128.227 |
| Log-likelihood | 3.69177 |
| AIC | 2.61646 |
| BIC | 3.01367 |

### Compound symmetry, ML

| Compound symmetry, ML | Python |
|---|---|
| Coefficient: AL | -0.336807 |
| Coefficient: PD | 0.360472 |
| Standard error: AL | 0.0705928 |
| Standard error: PD | 0.0715904 |
| Between-trial variance (shared by AL and PD) | 0.0197396 |
| Correlation of random effects | 0.553061 |
| Q statistic | 128.227 |
| Log-likelihood | 5.20556 |
| AIC | -2.41111 |
| BIC | -1.20077 |

### Unstructured, ML, with a year slope for each outcome

| Unstructured, ML, with a year slope for each outcome | Python |
|---|---|
| Coefficient: AL | -0.335129 |
| Coefficient: PD | 0.347899 |
| Coefficient: AL year slope | -0.0108278 |
| Coefficient: PD year slope | 0.000974663 |
| Standard error: AL | 0.0786518 |
| Standard error: PD | 0.0519742 |
| Standard error: AL year slope | 0.0243286 |
| Standard error: PD year slope | 0.0154369 |
| Between-trial variance, AL | 0.0250135 |
| Between-trial variance, PD | 0.00804054 |
| Correlation of random effects | 0.658686 |
| Q statistic | 125.756 |
| Log-likelihood | 6.0043 |
| AIC | 1.99141 |
| BIC | 4.1095 |

### Unstructured, ML, V from vcalc (correlation 0.5)

| Unstructured, ML, V from vcalc (correlation 0.5) | Python |
|---|---|
| Coefficient: AL | -0.345494 |
| Coefficient: PD | 0.351125 |
| Standard error: AL | 0.079904 |
| Standard error: PD | 0.0518809 |
| Between-trial variance, AL | 0.0261915 |
| Between-trial variance, PD | 0.00807322 |
| Correlation of random effects | 0.597547 |
| Q statistic | 135.749 |
| Log-likelihood | 5.67108 |
| AIC | -1.34216 |
| BIC | 0.170762 |

### Check of the covariance matrix

| Sampling covariance matrix V | Python |
|---|---|
| Sum of the diagonal of V (bldiag) | 0.0748 |
| Sum of all elements of V (vcalc) | 0.109546 |

## How to read this

With the unstructured ML fit, attachment level changes by -0.338 and probing depth by 0.345 (the outcomes are differences between the two treatments). The standard errors are 0.080 and 0.049, so both coefficients are several standard errors from zero. The between-trial variances are 0.0261 for AL and 0.0070 for PD, and the random effects are correlated at 0.70. A trial whose AL difference is above its average tends to have its PD difference above average too. The correlation comes from five trials, so treat it as a rough guide. Forcing the two variances to be equal changes the log-likelihood little.

Wolfgang Viechtbauer's write-up on the same data: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:berkey1998).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
