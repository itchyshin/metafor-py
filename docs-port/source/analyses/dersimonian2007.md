# Comparing estimators of the between-study variance

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Comparing estimators of the between-study variance</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:dersimonian2007).

Checked against R <code>metafor</code> 5.3-4: 90 values, largest difference 7.1e-14. [Details](../r-check/analyses/dersimonian2007.md)

## Description

In a random-effects meta-analysis the pooled effect depends on the weights, and the weights depend on an estimate of the between-study
variance tau2. There are many estimators of tau2, and they can give noticeably different answers when the number of studies is small. DerSimonian and Kacker (2007) discussed the
closed-form estimators (moment estimators) and what they imply for the pooled estimate. This page fits nine estimators to one small data set and shows
how much tau2, the pooled estimate and its standard error move: the DerSimonian-Laird (`DL`), Hedges (`HE`), Hunter-Schmidt (`HS`), Sidik-Jonkman (`SJ`),
maximum likelihood (`ML`), restricted maximum likelihood (`REML`), empirical Bayes (`EB`), Paule-Mandel (`PM`) and generalised Q-statistic (`GENQ`) estimators.

The data are ten invented trials typed into the scripts (an effect estimate, its sampling variance and a sample size for each; they are not taken from any
publication), so the numbers are for illustration. The generalised Q-statistic estimator needs weights; here the sample sizes are used.

## Code

1. Type in the effect estimates `yi`, sampling variances `vi` and sample sizes `ni`.
2. Fit one random-effects model per estimator with `rma(..., method = ...)`; for `GENQ` pass `weights = ni`.
3. Collect tau2, the pooled estimate and its standard error from each fit.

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

## Output

What the code above prints:

```text
DL 0.013817817071485453 0.17648296648636258 0.06608930022826588
HE 0.017254444444444444 0.18065480411884494 0.06898149323561521
HS 0.009280280529070043 0.16978056911511175 0.06196142301196282
SJ 0.029250908990679794 0.19142520370640093 0.07797704611767754
ML 0.007974596216328289 0.16752114032995014 0.06069304626325761
REML 0.012657766244574339 0.17491584608077185 0.06507085281812916
EB 0.014832686279326488 0.1777839480493163 0.06696197058251005
PM 0.014834056995754569 0.17778566358919873 0.06696313819885566
GENQ 0.013767918430165444 0.14940000000000003 0.06722805785904262
```

## Results

### 95% confidence interval and test

| 95% confidence interval and test | Python |
|---|---|
| DL: CI lower | 0.0469503 |
| DL: CI upper | 0.306016 |
| DL: z value | 2.67037 |
| DL: p value | 0.00757674 |
| HE: CI lower | 0.0454536 |
| HE: CI upper | 0.315856 |
| HE: z value | 2.61889 |
| HE: p value | 0.00882169 |
| HS: CI lower | 0.0483384 |
| HS: CI upper | 0.291223 |
| HS: z value | 2.7401 |
| HS: p value | 0.00614203 |
| SJ: CI lower | 0.038593 |
| SJ: CI upper | 0.344257 |
| SJ: z value | 2.45489 |
| SJ: p value | 0.0140927 |
| ML: CI lower | 0.048565 |
| ML: CI upper | 0.286477 |
| ML: z value | 2.76014 |
| ML: p value | 0.00577771 |
| REML: CI lower | 0.0473793 |
| REML: CI upper | 0.302452 |
| REML: z value | 2.68808 |
| REML: p value | 0.00718636 |
| EB: CI lower | 0.0465409 |
| EB: CI upper | 0.309027 |
| EB: z value | 2.655 |
| EB: p value | 0.00793087 |
| PM: CI lower | 0.0465403 |
| PM: CI upper | 0.309031 |
| PM: z value | 2.65498 |
| PM: p value | 0.00793136 |
| GENQ: CI lower | 0.0176354 |
| GENQ: CI upper | 0.281165 |
| GENQ: z value | 2.22229 |
| GENQ: p value | 0.026264 |

### Heterogeneity statistics

| Heterogeneity statistics | Python |
|---|---|
| DL: I2 | 33.1564 |
| DL: H2 | 1.49603 |
| DL: Q | 13.4643 |
| HE: I2 | 38.2486 |
| HE: H2 | 1.6194 |
| HE: Q | 13.4643 |
| HS: I2 | 24.9892 |
| HS: H2 | 1.33314 |
| HS: Q | 13.4643 |
| SJ: I2 | 51.2206 |
| SJ: H2 | 2.05004 |
| SJ: Q | 13.4643 |
| ML: I2 | 22.2559 |
| ML: H2 | 1.28627 |
| ML: Q | 13.4643 |
| REML: I2 | 31.2425 |
| REML: H2 | 1.45439 |
| REML: Q | 13.4643 |
| EB: I2 | 34.7455 |
| EB: H2 | 1.53246 |
| EB: Q | 13.4643 |
| PM: I2 | 34.7476 |
| PM: H2 | 1.53251 |
| PM: Q | 13.4643 |
| GENQ: I2 | 33.0763 |
| GENQ: H2 | 1.49424 |
| GENQ: Q | 13.4643 |

### Figure

![tau2 and pooled estimate by estimator, Python](dersimonian2007_files/fig_dersimonian2007_Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:dersimonian2007).

## How to read this

The smallest estimate is 0.0080 (ML) and the largest is 0.0293 (SJ), a ratio of 3.7. No estimator was truncated at zero here. Across the nine estimators the pooled estimate ranges over 0.042 (from 0.149 to 0.191). A larger tau2 gives flatter weights, so the pooled value drifts toward the unweighted mean of the trials, and its standard error grows. Maximum likelihood tends to be biased downward in small samples and `HS` likewise; `SJ` tends to be large. `REML`, `PM` and `EB` are common defaults.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:dersimonian2007).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
