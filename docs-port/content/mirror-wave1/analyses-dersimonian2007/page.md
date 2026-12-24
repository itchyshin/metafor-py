# Comparing estimators of the between-study variance

## Description

In a random-effects meta-analysis the pooled effect depends on the weights, and the weights depend on an estimate of the between-study
variance tau2. There are many estimators of tau2, and they can give noticeably different answers when the number of studies is small. DerSimonian and Kacker (2007) discussed the
closed-form estimators (moment estimators) and what they imply for the pooled estimate. This page fits nine estimators to one small data set and shows
how much tau2, the pooled estimate and its standard error move: the DerSimonian-Laird (`DL`), Hedges (`HE`), Hunter-Schmidt (`HS`), Sidik-Jonkman (`SJ`),
maximum likelihood (`ML`), restricted maximum likelihood (`REML`), empirical Bayes (`EB`), Paule-Mandel (`PM`) and generalised Q-statistic (`GENQ`) estimators.

The data are ten invented trials typed into the scripts (an effect estimate, its sampling variance and a sample size for each; they are not taken from any
publication), so the numbers are for illustration. The generalised Q-statistic estimator needs weights; here the sample sizes are used.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Type in the effect estimates `yi`, sampling variances `vi` and sample sizes `ni`.
2. Fit one random-effects model per estimator with `rma(..., method = ...)`; for `GENQ` pass `weights = ni`.
3. Collect tau2, the pooled estimate and its standard error from each fit.
4. Plot tau2 and the pooled estimate by estimator, and compare R, Python and Julia.

### R

```r
# Nine estimators of the between-study variance, applied to ten invented trials
library(metafor)

# Invented data: effect estimate yi, sampling variance vi and sample size ni for each trial
dat <- data.frame(trial = 1:10,
                  yi = c(0.12, 0.35, -0.05, 0.48, 0.22, 0.61, 0.09, 0.30, 0.41, -0.12),
                  vi = c(0.020, 0.045, 0.012, 0.060, 0.030, 0.080, 0.015, 0.025, 0.050, 0.035),
                  ni = c(200, 90, 330, 70, 135, 50, 270, 160, 80, 115))

# One random-effects fit per estimator of tau^2 (GENQ needs weights; here the sample sizes)
methods <- c("DL", "HE", "HS", "SJ", "ML", "REML", "EB", "PM", "GENQ")
fits <- lapply(methods, function(m)
  if (m == "GENQ") rma(yi, vi, weights = ni, data = dat, method = m) else rma(yi, vi, data = dat, method = m))
names(fits) <- methods

# Between-study variance, pooled estimate and its standard error for each estimator
tab <- data.frame(method = methods,
                  tau2 = sapply(fits, function(f) f$tau2),
                  mu = sapply(fits, function(f) coef(f)),
                  se = sapply(fits, function(f) f$se))
tab
```

### Python

```python
# Nine estimators of the between-study variance, applied to ten invented trials
import numpy as np
import metafor as mf

# Invented data: effect estimate yi, sampling variance vi and sample size ni for each trial
yi = np.array([0.12, 0.35, -0.05, 0.48, 0.22, 0.61, 0.09, 0.30, 0.41, -0.12])
vi = np.array([0.020, 0.045, 0.012, 0.060, 0.030, 0.080, 0.015, 0.025, 0.050, 0.035])
ni = np.array([200, 90, 330, 70, 135, 50, 270, 160, 80, 115], dtype=float)

# One random-effects fit per estimator of tau^2 (GENQ needs weights; here the sample sizes)
methods = ["DL", "HE", "HS", "SJ", "ML", "REML", "EB", "PM", "GENQ"]
fits = {m: (mf.rma(yi, vi, weights=ni, method=m) if m == "GENQ" else mf.rma(yi, vi, method=m)) for m in methods}

# Between-study variance, pooled estimate and its standard error for each estimator
for m, f in fits.items():
    print(m, float(f.tau2), float(f.beta[0]), float(f.se[0]))
```

### Julia

```julia
# Nine estimators of the between-study variance, applied to ten invented trials
using Metafor

# Invented data: effect estimate yi, sampling variance vi and sample size ni for each trial
yi = [0.12, 0.35, -0.05, 0.48, 0.22, 0.61, 0.09, 0.30, 0.41, -0.12]
vi = [0.020, 0.045, 0.012, 0.060, 0.030, 0.080, 0.015, 0.025, 0.050, 0.035]
ni = [200.0, 90, 330, 70, 135, 50, 270, 160, 80, 115]

# One random-effects fit per estimator of tau^2 (GENQ needs weights; here the sample sizes)
methods = ["DL", "HE", "HS", "SJ", "ML", "REML", "EB", "PM", "GENQ"]
fits = Dict(m => (m == "GENQ" ? rma(yi, vi; weights = ni, method = m) : rma(yi, vi; method = m)) for m in methods)

# Between-study variance, pooled estimate and its standard error for each estimator
for m in methods
    println(m, " ", fits[m].tau2, " ", first(fits[m].beta), " ", first(fits[m].se))
end
```

The scripts that produced the saved results (`dersimonian2007.R`, `.py`, `.jl`) run these snippets and additionally write the numbers to `results_*.json`.

## Results

R 5.3-4 values:

| Estimator | tau2 | Pooled estimate (standard error) |
|---|---|---|
| DL | 0.0138 | 0.1765 (0.0661) |
| HE | 0.0173 | 0.1807 (0.0690) |
| HS | 0.0093 | 0.1698 (0.0620) |
| SJ | 0.0293 | 0.1914 (0.0780) |
| ML | 0.0080 | 0.1675 (0.0607) |
| REML | 0.0127 | 0.1749 (0.0651) |
| EB | 0.0148 | 0.1778 (0.0670) |
| PM | 0.0148 | 0.1778 (0.0670) |
| GENQ | 0.0138 | 0.1494 (0.0672) |

### tau2 estimate

| tau2 estimate | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL (DerSimonian-Laird) | 0.0138178 | 0.0138178 | 0.0138178 | 5.2e-17 | ok |
| HE (Hedges) | 0.0172544 | 0.0172544 | 0.0172544 | 4.5e-17 | ok |
| HS (Hunter-Schmidt) | 0.00928028 | 0.00928028 | 0.00928028 | 1.4e-17 | ok |
| SJ (Sidik-Jonkman) | 0.0292509 | 0.0292509 | 0.0292509 | 6.9e-18 | ok |
| ML (maximum likelihood) | 0.0079746 | 0.0079746 | 0.0079746 | 1.0e-17 | ok |
| REML (restricted maximum likelihood) | 0.0126578 | 0.0126578 | 0.0126578 | 6.2e-17 | ok |
| EB (empirical Bayes) | 0.0148327 | 0.0148327 | 0.0148327 | 1.2e-17 | ok |
| PM (Paule-Mandel) | 0.0148341 | 0.0148341 | 0.0148341 | 3.8e-17 | ok |
| GENQ (generalised Q-statistic (weights = sample sizes)) | 0.0137679 | 0.0137679 | 0.0137679 | 4.3e-17 | ok |

### Pooled estimate

| Pooled estimate | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL | 0.176483 | 0.176483 | 0.176483 | 4.4e-16 | ok |
| HE | 0.180655 | 0.180655 | 0.180655 | 2.2e-16 | ok |
| HS | 0.169781 | 0.169781 | 0.169781 | 3.1e-16 | ok |
| SJ | 0.191425 | 0.191425 | 0.191425 | 1.1e-16 | ok |
| ML | 0.167521 | 0.167521 | 0.167521 | 1.4e-16 | ok |
| REML | 0.174916 | 0.174916 | 0.174916 | 1.4e-16 | ok |
| EB | 0.177784 | 0.177784 | 0.177784 | 3.1e-16 | ok |
| PM | 0.177786 | 0.177786 | 0.177786 | 2.8e-16 | ok |
| GENQ | 0.1494 | 0.1494 | 0.1494 | 5.6e-17 | ok |

### Standard error of the pooled estimate

| Standard error of the pooled estimate | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL | 0.0660893 | 0.0660893 | 0.0660893 | 2.8e-17 | ok |
| HE | 0.0689815 | 0.0689815 | 0.0689815 | 1.4e-17 | ok |
| HS | 0.0619614 | 0.0619614 | 0.0619614 | 2.1e-17 | ok |
| SJ | 0.077977 | 0.077977 | 0.077977 | 4.2e-17 | ok |
| ML | 0.060693 | 0.060693 | 0.060693 | 1.4e-17 | ok |
| REML | 0.0650709 | 0.0650709 | 0.0650709 | 4.2e-17 | ok |
| EB | 0.066962 | 0.066962 | 0.066962 | 5.6e-17 | ok |
| PM | 0.0669631 | 0.0669631 | 0.0669631 | 4.2e-17 | ok |
| GENQ | 0.0672281 | 0.0672281 | 0.0672281 | 2.8e-17 | ok |

### 95% confidence interval and test

| 95% confidence interval and test | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: CI lower | 0.0469503 | 0.0469503 | 0.0469503 | 3.7e-16 | ok |
| DL: CI upper | 0.306016 | 0.306016 | 0.306016 | 7.8e-16 | ok |
| DL: z value | 2.67037 | 2.67037 | 2.67037 | 8.9e-16 | ok |
| DL: p value | 0.00757674 | 0.00757674 | 0.00757674 | 1.7e-18 | ok |
| HE: CI lower | 0.0454536 | 0.0454536 | 0.0454536 | 5.0e-16 | ok |
| HE: CI upper | 0.315856 | 0.315856 | 0.315856 | 2.2e-16 | ok |
| HE: z value | 2.61889 | 2.61889 | 2.61889 | 2.7e-15 | ok |
| HE: p value | 0.00882169 | 0.00882169 | 0.00882169 | 4.0e-17 | ok |
| HS: CI lower | 0.0483384 | 0.0483384 | 0.0483384 | 3.5e-16 | ok |
| HS: CI upper | 0.291223 | 0.291223 | 0.291223 | 3.9e-16 | ok |
| HS: z value | 2.7401 | 2.7401 | 2.7401 | 4.0e-15 | ok |
| HS: p value | 0.00614203 | 0.00614203 | 0.00614203 | 5.2e-18 | ok |
| SJ: CI lower | 0.038593 | 0.038593 | 0.038593 | 4.2e-16 | ok |
| SJ: CI upper | 0.344257 | 0.344257 | 0.344257 | 2.2e-16 | ok |
| SJ: z value | 2.45489 | 2.45489 | 2.45489 | 4.0e-15 | ok |
| SJ: p value | 0.0140927 | 0.0140927 | 0.0140927 | 2.3e-17 | ok |
| ML: CI lower | 0.048565 | 0.048565 | 0.048565 | 3.3e-16 | ok |
| ML: CI upper | 0.286477 | 0.286477 | 0.286477 | 6.7e-16 | ok |
| ML: z value | 2.76014 | 2.76014 | 2.76014 | 4.0e-15 | ok |
| ML: p value | 0.00577771 | 0.00577771 | 0.00577771 | 2.9e-17 | ok |
| REML: CI lower | 0.0473793 | 0.0473793 | 0.0473793 | 3.0e-16 | ok |
| REML: CI upper | 0.302452 | 0.302452 | 0.302452 | 2.8e-16 | ok |
| REML: z value | 2.68808 | 2.68808 | 2.68808 | 3.6e-15 | ok |
| REML: p value | 0.00718636 | 0.00718636 | 0.00718636 | 6.9e-18 | ok |
| EB: CI lower | 0.0465409 | 0.0465409 | 0.0465409 | 3.2e-16 | ok |
| EB: CI upper | 0.309027 | 0.309027 | 0.309027 | 9.4e-16 | ok |
| EB: z value | 2.655 | 2.655 | 2.655 | 2.2e-15 | ok |
| EB: p value | 0.00793087 | 0.00793087 | 0.00793087 | 1.6e-17 | ok |
| PM: CI lower | 0.0465403 | 0.0465403 | 0.0465403 | 3.5e-16 | ok |
| PM: CI upper | 0.309031 | 0.309031 | 0.309031 | 5.0e-16 | ok |
| PM: z value | 2.65498 | 2.65498 | 2.65498 | 5.3e-15 | ok |
| PM: p value | 0.00793136 | 0.00793136 | 0.00793136 | 5.2e-18 | ok |
| GENQ: CI lower | 0.0176354 | 0.0176354 | 0.0176354 | 4.2e-16 | ok |
| GENQ: CI upper | 0.281165 | 0.281165 | 0.281165 | 6.7e-16 | ok |
| GENQ: z value | 2.22229 | 2.22229 | 2.22229 | 3.6e-15 | ok |
| GENQ: p value | 0.026264 | 0.026264 | 0.026264 | 5.2e-17 | ok |

### Heterogeneity statistics

| Heterogeneity statistics | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| DL: I2 | 33.1564 | 33.1564 | 33.1564 | 4.3e-14 | ok |
| DL: H2 | 1.49603 | 1.49603 | 1.49603 | 1.6e-15 | ok |
| DL: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| HE: I2 | 38.2486 | 38.2486 | 38.2486 | 2.8e-14 | ok |
| HE: H2 | 1.6194 | 1.6194 | 1.6194 | 8.9e-16 | ok |
| HE: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| HS: I2 | 24.9892 | 24.9892 | 24.9892 | 7.1e-14 | ok |
| HS: H2 | 1.33314 | 1.33314 | 1.33314 | 6.7e-16 | ok |
| HS: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| SJ: I2 | 51.2206 | 51.2206 | 51.2206 | 5.0e-14 | ok |
| SJ: H2 | 2.05004 | 2.05004 | 2.05004 | 4.4e-15 | ok |
| SJ: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| ML: I2 | 22.2559 | 22.2559 | 22.2559 | 6.8e-14 | ok |
| ML: H2 | 1.28627 | 1.28627 | 1.28627 | 4.4e-16 | ok |
| ML: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| REML: I2 | 31.2425 | 31.2425 | 31.2425 | 4.3e-14 | ok |
| REML: H2 | 1.45439 | 1.45439 | 1.45439 | 2.0e-15 | ok |
| REML: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| EB: I2 | 34.7455 | 34.7455 | 34.7455 | 1.4e-14 | ok |
| EB: H2 | 1.53246 | 1.53246 | 1.53246 | 2.4e-15 | ok |
| EB: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| PM: I2 | 34.7476 | 34.7476 | 34.7476 | 7.1e-15 | ok |
| PM: H2 | 1.53251 | 1.53251 | 1.53251 | 4.4e-15 | ok |
| PM: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |
| GENQ: I2 | 33.0763 | 33.0763 | 33.0763 | 2.8e-14 | ok |
| GENQ: H2 | 1.49424 | 1.49424 | 1.49424 | 4.4e-15 | ok |
| GENQ: Q | 13.4643 | 13.4643 | 13.4643 | 1.4e-14 | ok |

### Figure

**R**

![tau2 and pooled estimate by estimator, R](fig_dersimonian2007_R.png)

**Python**

![tau2 and pooled estimate by estimator, Python](fig_dersimonian2007_Python.png)

**Julia**

![tau2 and pooled estimate by estimator, Julia](fig_dersimonian2007_Julia.png)

## Compared with R

The tables above compare 90 quantities. The largest absolute difference from R in any of them is 7.1e-14;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6. The largest difference in a tau2 estimate is 6.2e-17. The moment estimators (`DL`, `HE`, `HS`, `SJ`, `GENQ`) are closed-form calculations;
`ML`, `REML`, `EB` and `PM` are solved iteratively, so they agree to the convergence tolerance of the iteration rather than to rounding error.

## How to read it

- **tau2 depends on the estimator.** The smallest estimate is 0.0080 (ML) and the largest is 0.0293 (SJ), a ratio of 3.7. No estimator was truncated at zero here.
- **The pooled estimate moves less.** Across the nine estimators the pooled estimate ranges over 0.042 (from 0.149 to 0.191). A larger tau2 gives flatter weights, so the pooled value drifts toward the unweighted mean of the trials, and its standard error grows.
- **Which to choose.** Maximum likelihood tends to be biased downward in small samples and `HS` likewise; `SJ` tends to be large. `REML`, `PM` and `EB` are common defaults. None is best for every data set, so a sensitivity check across a few estimators, as done here, is cheap and informative.
- **The `GENQ` row depends on the weights you choose.** Its pooled estimate is a weighted mean with the weights you supply (here the sample sizes), not with inverse-variance weights, so it can sit apart from the others.
- **Not yet available.** Nothing needed for this page was missing: every call used here works in all three languages.

Inspired by the comparison of tau2 estimators in DerSimonian and Kacker (2007), as described on the metafor project site (https://www.metafor-project.org/doku.php/analyses:dersimonian2007); see the original for the R version. The data, code, text and figures on this page were written for this project.
