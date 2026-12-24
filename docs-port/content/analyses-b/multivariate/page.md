# Multivariate model with a given sampling covariance matrix

## Description

Five trials compare two ways of treating gum disease, and each trial reports two outcomes on the same patients: the
change in probing depth (PD) and the change in clinical attachment level (AL). The two outcomes within a trial are
correlated, so their sampling errors are correlated too. The data set `dat.berkey1998` supplies, for each trial, the two
sampling variances and the sampling covariance (columns `v1i` and `v2i`, which together form a 2 x 2 block per trial).

The multivariate model needs the full sampling variance-covariance matrix V, with one 2 x 2 block per trial and zeros
between trials. It is built here with `bldiag` from the blocks that the data provide. A second fit builds V with `vcalc`
from the variances alone, assuming the same within-trial correlation of 0.5 for every trial, to show the other way of
obtaining V when covariances are not reported.

The random-effects part is `random = ~ outcome | trial`: each outcome gets its own between-trial variance, and the two random
effects within a trial may correlate. With `struct = "UN"` (unstructured) that correlation is estimated freely; with
`struct = "CS"` (compound symmetry) the two variances are forced to be equal.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Split `v1i` and `v2i` by trial into 2 x 2 matrices and combine them with `bldiag` into V (10 x 10).
2. Fit the unstructured model by ML and by REML, with one coefficient per outcome (`mods = ~ 0 + outcome`).
3. Fit the compound-symmetry model by ML and compare the two structures with a likelihood-ratio test.
4. Add the publication year as a moderator with a separate slope for each outcome.
5. Refit the unstructured ML model with V from `vcalc`.

### R

```r
# Multivariate model with a given sampling covariance matrix (5 trials, 2 outcomes each)
library(metafor)

dat <- dat.berkey1998

# V: one 2 x 2 block per trial (variances and covariance of AL and PD), zeros between trials
V <- bldiag(lapply(split(dat[, c("v1i", "v2i")], dat$trial), as.matrix))

# One coefficient per outcome; each outcome gets its own random effect, and the two may correlate
un_ml   <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")
un_reml <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat)

# Compound symmetry: the two between-trial variances are forced to be equal
cs_ml <- rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "CS", data = dat, method = "ML")
anova(un_ml, cs_ml)   # likelihood-ratio test of equal variances

# A separate year slope for each outcome (year centred at 1983)
dat$yearc_AL <- (dat$year - 1983) * (dat$outcome == "AL")
dat$yearc_PD <- (dat$year - 1983) * (dat$outcome == "PD")
un_ml_year <- rma.mv(yi, V, mods = ~ 0 + outcome + yearc_AL + yearc_PD, random = ~ outcome | trial,
                     struct = "UN", data = dat, method = "ML")

# V built from the variances alone, assuming a within-trial correlation of 0.5
V2 <- vcalc(vi, cluster = trial, obs = outcome, rho = 0.5, data = dat)
un_ml_vcalc <- rma.mv(yi, V2, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")

coef(un_ml)
```

### Python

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

### Julia

```julia
# Multivariate model with a given sampling covariance matrix (5 trials, 2 outcomes each)
using Metafor

dat = load_dataset("dat.berkey1998")
yi = dat.yi

# V: one 2 x 2 block per trial (variances and covariance of AL and PD), zeros between trials
blocks = [Matrix{Float64}(hcat(dat.v1i[dat.trial .== t], dat.v2i[dat.trial .== t])) for t in unique(dat.trial)]
V = bldiag(blocks...)

fit(mods, st, method; V = V) =
    rma_mv(yi, V; mods = mods, random = "~ outcome | trial", struct_ = st, data = dat, method = method)

# One coefficient per outcome; each outcome gets its own random effect, and the two may correlate
un_ml = fit("~ 0 + outcome", "UN", "ML")
un_reml = fit("~ 0 + outcome", "UN", "REML")

# Compound symmetry: the two between-trial variances are forced to be equal
cs_ml = fit("~ 0 + outcome", "CS", "ML")
lrt = anova(un_ml, cs_ml)   # likelihood-ratio test of equal variances

# A separate year slope for each outcome (year centred at 1983)
dat.yearc_AL = (dat.year .- 1983) .* (dat.outcome .== "AL")
dat.yearc_PD = (dat.year .- 1983) .* (dat.outcome .== "PD")
un_ml_year = fit("~ 0 + outcome + yearc_AL + yearc_PD", "UN", "ML")

# V built from the variances alone, assuming a within-trial correlation of 0.5
V2 = vcalc(dat.vi; cluster = dat.trial, obs = dat.outcome, rho = 0.5)
un_ml_vcalc = fit("~ 0 + outcome", "UN", "ML"; V = V2)

println(un_ml.beta, " ", lrt.LRT, " ", lrt.pval)
```

These snippets run on their own once the package is installed (in Python and Julia, with the package on the path). The scripts that
produced the saved results (`multivariate.R`, `multivariate.py`, `multivariate.jl`) fit the same models and additionally write the numbers to a results file.

## Results

The first outcome is AL (attachment level), the second PD (probing depth); outcome levels are sorted alphabetically. The summary table shows
the R 5.3-4 values for the two outcome coefficients; the year model has two further slope coefficients, shown in its own table below.

| Model | Change in AL (standard error) | Change in PD (standard error) | Between-trial variance | Correlation of random effects | Log-likelihood |
|---|---|---|---|---|---|
| Unstructured, ML | -0.3379 (0.0798) | 0.3448 (0.0495) | 0.0261, 0.0070 (AL, PD) | 0.699 | 5.841 |
| Unstructured, REML | -0.3392 (0.0879) | 0.3534 (0.0588) | 0.0327, 0.0117 (AL, PD) | 0.609 | 3.692 |
| Compound symmetry, ML | -0.3368 (0.0706) | 0.3605 (0.0716) | 0.0197 (shared) | 0.553 | 5.206 |
| Unstructured, ML, with a year slope for each outcome | -0.3351 (0.0787) | 0.3479 (0.0520) | 0.0250, 0.0080 (AL, PD) | 0.659 | 6.004 |
| Unstructured, ML, V from vcalc (correlation 0.5) | -0.3455 (0.0799) | 0.3511 (0.0519) | 0.0262, 0.0081 (AL, PD) | 0.598 | 5.671 |

### Unstructured, ML

| Unstructured, ML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient: AL | -0.337938 | -0.337938 | -0.337938 | 2.0e-09 | ok |
| Coefficient: PD | 0.344839 | 0.344839 | 0.344839 | 6.4e-10 | ok |
| Standard error: AL | 0.0797631 | 0.0797632 | 0.0797632 | 3.4e-09 | ok |
| Standard error: PD | 0.0494598 | 0.0494598 | 0.0494598 | 7.8e-10 | ok |
| Between-trial variance, AL | 0.0261445 | 0.0261445 | 0.0261445 | 2.5e-09 | ok |
| Between-trial variance, PD | 0.007002 | 0.007002 | 0.007002 | 3.6e-10 | ok |
| Correlation of random effects | 0.69923 | 0.69923 | 0.69923 | 2.5e-08 | ok |
| Q statistic | 128.227 | 128.227 | 128.227 | 4.3e-13 | ok |
| Log-likelihood | 5.84066 | 5.84066 | 5.84066 | 2.4e-14 | ok |
| AIC | -1.68131 | -1.68131 | -1.68131 | 5.8e-14 | ok |
| BIC | -0.168388 | -0.168388 | -0.168388 | 5.3e-14 | ok |

### Unstructured, REML

| Unstructured, REML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient: AL | -0.339215 | -0.339215 | -0.339215 | 1.9e-09 | ok |
| Coefficient: PD | 0.353428 | 0.353428 | 0.353428 | 3.3e-10 | ok |
| Standard error: AL | 0.0879051 | 0.0879051 | 0.0879051 | 1.4e-08 | ok |
| Standard error: PD | 0.0588486 | 0.0588486 | 0.0588486 | 4.0e-09 | ok |
| Between-trial variance, AL | 0.0326513 | 0.0326513 | 0.0326513 | 1.2e-08 | ok |
| Between-trial variance, PD | 0.011733 | 0.011733 | 0.011733 | 2.3e-09 | ok |
| Correlation of random effects | 0.608799 | 0.608799 | 0.608799 | 1.1e-07 | ok |
| Q statistic | 128.227 | 128.227 | 128.227 | 4.3e-13 | ok |
| Log-likelihood | 3.69177 | 3.69177 | 3.69177 | 1.2e-13 | ok |
| AIC | 2.61646 | 2.61646 | 2.61646 | 2.5e-13 | ok |
| BIC | 3.01367 | 3.01367 | 3.01367 | 2.5e-13 | ok |

### Compound symmetry, ML

| Compound symmetry, ML | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient: AL | -0.336807 | -0.336807 | -0.336807 | 1.2e-11 | ok |
| Coefficient: PD | 0.360472 | 0.360472 | 0.360472 | 1.6e-10 | ok |
| Standard error: AL | 0.0705928 | 0.0705928 | 0.0705928 | 3.9e-10 | ok |
| Standard error: PD | 0.0715904 | 0.0715904 | 0.0715904 | 3.7e-10 | ok |
| Between-trial variance (shared by AL and PD) | 0.0197396 | 0.0197396 | 0.0197396 | 2.6e-10 | ok |
| Correlation of random effects | 0.553061 | 0.553061 | 0.553061 | 1.1e-10 | ok |
| Q statistic | 128.227 | 128.227 | 128.227 | 4.3e-13 | ok |
| Log-likelihood | 5.20556 | 5.20556 | 5.20556 | 1.8e-15 | ok |
| AIC | -2.41111 | -2.41111 | -2.41111 | 4.0e-15 | ok |
| BIC | -1.20077 | -1.20077 | -1.20077 | 1.0e-14 | ok |

### Unstructured, ML, with a year slope for each outcome

| Unstructured, ML, with a year slope for each outcome | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient: AL | -0.335129 | -0.335129 | -0.335129 | 9.5e-09 | ok |
| Coefficient: PD | 0.347899 | 0.347899 | 0.347899 | 4.7e-09 | ok |
| Coefficient: AL year slope | -0.0108278 | -0.0108278 | -0.0108278 | 4.0e-09 | ok |
| Coefficient: PD year slope | 0.000974665 | 0.000974663 | 0.000974663 | 1.7e-09 | ok |
| Standard error: AL | 0.0786517 | 0.0786518 | 0.0786518 | 8.4e-09 | ok |
| Standard error: PD | 0.0519743 | 0.0519742 | 0.0519742 | 6.6e-09 | ok |
| Standard error: AL year slope | 0.0243286 | 0.0243286 | 0.0243286 | 2.6e-09 | ok |
| Standard error: PD year slope | 0.0154369 | 0.0154369 | 0.0154369 | 2.0e-09 | ok |
| Between-trial variance, AL | 0.0250135 | 0.0250135 | 0.0250135 | 6.0e-09 | ok |
| Between-trial variance, PD | 0.00804054 | 0.00804054 | 0.00804054 | 3.2e-09 | ok |
| Correlation of random effects | 0.658686 | 0.658686 | 0.658686 | 2.5e-07 | ok |
| Q statistic | 125.756 | 125.756 | 125.756 | 4.4e-13 | ok |
| Log-likelihood | 6.0043 | 6.0043 | 6.0043 | 4.3e-13 | ok |
| AIC | 1.99141 | 1.99141 | 1.99141 | 8.7e-13 | ok |
| BIC | 4.1095 | 4.1095 | 4.1095 | 8.7e-13 | ok |

### Unstructured, ML, V from vcalc (correlation 0.5)

| Unstructured, ML, V from vcalc (correlation 0.5) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Coefficient: AL | -0.345494 | -0.345494 | -0.345494 | 2.1e-08 | ok |
| Coefficient: PD | 0.351124 | 0.351125 | 0.351125 | 1.1e-07 | ok |
| Standard error: AL | 0.0799036 | 0.079904 | 0.079904 | 3.5e-07 | ok |
| Standard error: PD | 0.0518807 | 0.0518809 | 0.0518809 | 1.8e-07 | ok |
| Between-trial variance, AL | 0.0261912 | 0.0261915 | 0.0261915 | 2.7e-07 | ok |
| Between-trial variance, PD | 0.00807313 | 0.00807322 | 0.00807322 | 8.9e-08 | ok |
| Correlation of random effects | 0.597547 | 0.597547 | 0.597547 | 8.0e-07 | ok |
| Q statistic | 135.749 | 135.749 | 135.749 | 5.4e-13 | ok |
| Log-likelihood | 5.67108 | 5.67108 | 5.67108 | 1.4e-10 | ok |
| AIC | -1.34216 | -1.34216 | -1.34216 | 2.7e-10 | ok |
| BIC | 0.170762 | 0.170762 | 0.170762 | 2.7e-10 | ok |

### Likelihood-ratio test

| Likelihood-ratio test, compound symmetry against unstructured (ML) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Test statistic (1 df) | 1.2702 | 1.2702 | 1.2702 | 4.9e-14 | ok |
| p value | 0.259729 | 0.259729 | 0.259729 | 1.2e-14 | ok |

### Check of the covariance matrix

| Sampling covariance matrix V | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Sum of the diagonal of V (bldiag) | 0.0748 | 0.0748 | 0.0748 | 0 | ok |
| Sum of all elements of V (vcalc) | 0.109546 | 0.109546 | 0.109546 | 2.2e-16 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 62 quantities. The largest absolute difference from R
in any of them is 8.0e-07; no quantity differs by more than 1e-6. Every value was produced by the scripts
in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

The correlation between the random effects is the least tightly determined quantity (largest difference 8.0e-07), as is usual for a
correlation estimated from five trials. The differences are optimiser-tolerance effects: the log-likelihoods agree to 1e-10 or better, and
Python and Julia agree with each other much more closely than either does with R.

## How to read it

- **The two outcomes.** With the unstructured ML fit, attachment level changes by -0.338 and probing depth by 0.345
  (the outcomes are differences between the two treatments). The standard errors are
  0.080 and 0.049, so both coefficients are several standard errors from zero.
- **Between-trial variation and correlation.** The between-trial variances are 0.0261 for AL and 0.0070 for
  PD, and the random effects are correlated at 0.70. A trial whose AL difference is above its average tends to have its PD difference above
  average too. The correlation comes from five trials, so treat it as a rough guide.
- **Unstructured against compound symmetry.** Forcing the two variances to be equal changes the log-likelihood little. The likelihood-ratio
  statistic is 1.27 on one degree of freedom (p = 0.26). With so few trials the test has little power, so the
  honest reading is that the data cannot distinguish the two structures, not that the variances are known to be equal.
- **ML and REML.** REML gives larger variances than ML (0.0327 against 0.0261 for AL), the usual
  small-sample pattern. The coefficients move only slightly.
- **Year slopes.** The slopes are -0.0108 (AL) and 0.0010 (PD) per year, small next to their standard errors
  (0.0243 and 0.0154), so there is no sign that the effect changes with publication year.
- **Using vcalc.** Building V from the variances alone with a guessed correlation of 0.5 gives coefficients of -0.345 and
  0.351, close to the -0.338 and 0.345 from the reported covariances. Use the reported covariances when
  you have them; use `vcalc` with a stated assumption when you do not, and check how much the answer depends on it.
- **Agreement across languages.** All three languages fit the same models and agree to better than 1e-6.
