# Estimators of between-study variance, Knapp-Hartung and robust inference

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Estimators of between-study variance, Knapp-Hartung and robust inference</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:raudenbush2009).

Checked against R <code>metafor</code> 5.3-4: 94 values, largest difference 4.3e-14. [Details](../r-check/analyses/raudenbush2009.md)

## Description

A random-effects meta-analysis needs an estimate of the between-study variance tau^2, and the choice of estimator changes the pooled effect and its standard error. It finishes with prediction intervals and BLUPs.

The page is an original write-up, inspired by the treatment of these data in the <code>metafor</code> project's worked examples (see the credit line at the end). A companion page covers the
REML fit, predictions and plot in more detail.

## Code

1. Load the data and give each study its own cluster id (one row per study).
2. Fit the intercept-only model with five estimators: EE (equal effects, no tau^2), DL (DerSimonian-Laird), HE (Hedges), ML and REML.
3. Regress the effect on `weeks` with REML and compare the z-test, the Knapp-Hartung test (`test = "knha"`) and the sandwich estimator from `robust`.
4. Predict the average effect at 0, 4, 10 and 20 weeks from the Knapp-Hartung model.
5. Compute BLUPs for the first three studies from the DerSimonian-Laird model.

```python
# Teacher expectancy data (19 studies): estimators of tau^2, Knapp-Hartung test, robust inference, prediction
import numpy as np
import metafor as mf

d = mf.load_dataset("dat.raudenbush1985")   # columns: yi, vi, weeks of prior contact
yi, vi = d["yi"], d["vi"]
weeks = np.asarray(d["weeks"], dtype=float)
study = np.arange(1, len(yi) + 1)        # one row per study: use the row number as the cluster id

# Intercept-only models with five estimators: equal-effects (no tau^2), DerSimonian-Laird, Hedges, maximum likelihood, REML
methods = ["EE", "DL", "HE", "ML", "REML"]
fits = {m: mf.rma(yi, vi, method=m) for m in methods}
for m, f in fits.items():
    print(m, f.beta, f.se, f.tau2)

# Meta-regression on weeks (REML): the usual z-test and the Knapp-Hartung adjustment
fit_z = mf.rma(yi, vi, mods=weeks, method="REML")
fit_kh = mf.rma(yi, vi, mods=weeks, method="REML", test="knha")
print(fit_kh.beta, fit_kh.se, fit_kh.pval)

# The same model with sandwich standard errors, clusters = studies
fit_rob = mf.robust(fit_z, cluster=study)
print(fit_rob.beta, fit_rob.se, fit_rob.pval)

# Prediction intervals at 0, 4, 10 and 20 weeks, with the Knapp-Hartung model (t-based)
pr = mf.predict(fit_kh, newmods=np.array([[0.0], [4.0], [10.0], [20.0]]))
print(pr.pred, pr.pi_lb, pr.pi_ub)

# BLUPs of the first three studies under the DerSimonian-Laird model
bl = mf.blup(fits["DL"])
print(bl.pred[:3])
```

The snippets run on their own from a clone of the repository (see Getting started). The Python calls take the moderator as a plain numeric vector (no R formula); a single moderator does not need one.

## Output

What the code above prints:

```text
EE [0.06036557] [0.03646785] 0.0
DL [0.08932208] [0.05579392] 0.025903672299806096
HE [0.11431769] [0.07921376] 0.08037017543859647
ML [0.07774721] [0.04749828] 0.012562092553714701
REML [0.08370824] [0.05164568] 0.0188263480558419
[ 0.19416013 -0.01574303] [0.07071315 0.00641267] [0.01379049 0.02515638]
[ 0.19416013 -0.01574303] [0.06772944 0.00545902] [0.01069017 0.01030918]
[ 0.19416013  0.13118803  0.03672988 -0.12070038] [-0.07418413 -0.12173618 -0.21406206 -0.42135677] [0.46250439 0.38411224 0.28752181 0.17995601]
[ 0.05229741  0.1060507  -0.02108458]
```

## Results

### Slope on weeks: z-test, Knapp-Hartung and sandwich

For the Knapp-Hartung and sandwich models the "test statistic" is a t value (the p value comes from a t distribution with 17 degrees of freedom), and the moderator test is an F test.

### BLUPs under the DerSimonian-Laird model

| Quantity | Python |
|---|---|
| Study 1: BLUP | 0.0522974 |
| Study 1: SE | 0.100877 |
| Study 1: PI lower | -0.145418 |
| Study 1: PI upper | 0.250013 |
| Study 2: BLUP | 0.106051 |
| Study 2: SE | 0.111454 |
| Study 2: PI lower | -0.112396 |
| Study 2: PI upper | 0.324497 |
| Study 3: BLUP | -0.0210846 |
| Study 3: SE | 0.119455 |
| Study 3: PI lower | -0.255212 |
| Study 3: PI upper | 0.213043 |

### Not yet available

Nothing used on this page is missing in the Python copy. Options of `robust` not used here, such as the clubSandwich small-sample corrections, were not run.

## How to read this

The pooled effect moves from 0.0604 (equal effects) to 0.1143 (Hedges) as tau^2 goes from 0 to 0.0804, because a larger tau^2 gives small studies relatively more weight. In these data the small studies have the larger effects, so the more tau^2 the estimator allows, the larger the pooled effect. This is a reason to name the estimator in any report and to check that conclusions survive a change of estimator. With tau^2 = 0 the standard error (0.0365) is the smallest. The random-effects standard errors are larger (0.0516 for REML and 0.0792 for Hedges), which is the honest price for the heterogeneity that the Q test detects. For the slope on weeks, the z-test gives p = 0.0061 and Knapp-Hartung gives p = 0.0252.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:raudenbush2009).

## Credit

Inspired by the Raudenbush (2009) analysis on the <code>metafor</code> project site (https://www.metafor-project.org/doku.php/analyses:raudenbush2009); see the original for the R version. Text, code and the way the comparisons are organised on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
