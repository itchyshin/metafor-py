# Equal-effects, DerSimonian-Laird and REML models compared on two small data sets

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Equal-effects, DerSimonian-Laird and REML models compared on two small data sets</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:normand1999).

Checked against R <code>metafor</code> 5.3-4: 66 values, largest difference 4.5e-13. [Details](../r-check/analyses/normand1999.md)

## Description

A random-effects meta-analysis needs an estimate of the between-study variance tau^2, and the estimator you choose can change the answer. Normand (1999) wrote a tutorial that walks through such analyses for two sets of clinical trials and shows how the equal-effects model and the random-effects model fitted by moment (DerSimonian-Laird) or likelihood (REML) methods behave. This page redoes that kind of comparison with the two data sets that <code>metafor</code> ships with the metadat package: `dat.hine1989` (six trials, events in a treated and a control group, analysed as risk differences) and `dat.normand1999` (nine trials, length of hospital stay, analysed as raw mean differences). The data rows are not reproduced here; `escalc` computes the effect sizes from them and the results are compared.

## Code

1. Load `dat.hine1989` and compute risk differences with `escalc` and the measure `RD`.
2. Fit an equal-effects, a DerSimonian-Laird and a REML model to them.
3. Load `dat.normand1999` and compute raw mean differences with `escalc` and the measure `MD`.
4. Fit the same three models.

```python
# Comparing equal-effects, DerSimonian-Laird and REML models on two classic small data sets
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

## Part 1: six trials of an intervention after myocardial infarction (events in treated and control groups), risk difference
d1 = mf.load_dataset("dat.hine1989")
dat1 = mf.escalc("RD", ai=d1["ai"], n1i=d1["n1i"], ci=d1["ci"], n2i=d1["n2i"])
yi1, vi1 = np.asarray(dat1["yi"], float), np.asarray(dat1["vi"], float)

ee1 = mf.rma(yi1, vi1, method="EE")
dl1 = mf.rma(yi1, vi1, method="DL")
reml1 = mf.rma(yi1, vi1, method="REML")
print(ee1); print(dl1); print(reml1)

## Part 2: nine trials of length of hospital stay (mean, SD and n per group), raw mean difference
d2 = mf.load_dataset("dat.normand1999")
dat2 = mf.escalc("MD", m1i=d2["m1i"], sd1i=d2["sd1i"], n1i=d2["n1i"], m2i=d2["m2i"], sd2i=d2["sd2i"], n2i=d2["n2i"])
yi2, vi2 = np.asarray(dat2["yi"], float), np.asarray(dat2["vi"], float)

ee2 = mf.rma(yi2, vi2, method="EE")
dl2 = mf.rma(yi2, vi2, method="DL")
reml2 = mf.rma(yi2, vi2, method="REML", slab=list(d2["source"]))
print(ee2); print(dl2); print(reml2)

# Side by side: pooled estimate, standard error and tau^2 for each method
for name, m in (("EE", ee2), ("DL", dl2), ("REML", reml2)):
    print(name, float(m.beta[0]), float(m.se[0]), float(m.tau2))

# Forest plot of the length-of-stay data with the REML model
fp = mf.forest(reml2, xlab="Mean difference in length of stay (days)", header=True, draw=False)
fig, ax = render(fp["trace"], figsize=(7.3, 5.0)); fig.set_size_inches(7.3, 5.0)
fig.savefig("forest-py.png", dpi=150); plt.close(fig)
```

These snippets run on their own from a clone of the repository (see Getting started). Python reads the data with `load_dataset("dat.hine1989")`.

## Output

What the code above prints:

```text
Equal-Effects Model (k = 6)

I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  0.17

Test for Heterogeneity:
Q(df = 5) = 0.8597, p-val = 0.9731

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.0294  0.0131  2.2531  0.0243  0.0038  0.0551  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 6; tau^2 estimator: DL)

tau^2 (estimated amount of total heterogeneity): 0 (SE = 0.0007)
tau (square root of estimated tau^2 value):      0
I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  1.00

Test for Heterogeneity:
Q(df = 5) = 0.8597, p-val = 0.9731

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.0294  0.0131  2.2531  0.0243  0.0038  0.0551  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 6; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0 (SE = 0.0006)
tau (square root of estimated tau^2 value):      0
I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  1.00

Test for Heterogeneity:
Q(df = 5) = 0.8597, p-val = 0.9731

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub    
  0.0294  0.0131  2.2531  0.0243  0.0038  0.0551  * 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Equal-Effects Model (k = 9)

I^2 (total heterogeneity / total variability):   96.65%
H^2 (total variability / sampling variability):  29.86

Test for Heterogeneity:
Q(df = 8) = 238.9158, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -3.4636  0.7648  -4.5286  <.0001  -4.9626  -1.9646  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 9; tau^2 estimator: DL)

tau^2 (estimated amount of total heterogeneity): 205.4094 (SE = 179.7183)
tau (square root of estimated tau^2 value):      14.3321
I^2 (total heterogeneity / total variability):   96.65%
H^2 (total variability / sampling variability):  29.86

Test for Heterogeneity:
Q(df = 8) = 238.9158, p-val < .0001

Model Results:

estimate      se     zval    pval     ci.lb    ci.ub     
-13.9817  5.1267  -2.7272  0.0064  -24.0299  -3.9336  ** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 9; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 684.6462 (SE = 359.7541)
tau (square root of estimated tau^2 value):      26.1657
I^2 (total heterogeneity / total variability):   98.97%
H^2 (total variability / sampling variability):  97.21

Test for Heterogeneity:
Q(df = 8) = 238.9158, p-val < .0001

Model Results:

estimate      se     zval    pval     ci.lb   ci.ub    
-15.1060  8.9466  -1.6885  0.0913  -32.6409  2.4289  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1

EE -3.4636126277767247 0.764827521161047 0.0
DL -13.98172181704394 5.126698339231327 205.40937546791082
REML -15.106027474390487 8.94655284568962 684.6461528818471
```

## Results

**Part 1, risk differences.** The six trials are homogeneous (Q = 0.8597 on 5 df, p = 0.9731), so all three methods estimate tau^2 as 0.0000 and give the same pooled risk difference
of 0.0294 (standard error 0.0131, 95% interval 0.0038 to 0.0551).

**Part 2, mean differences.** The nine trials are extremely heterogeneous (Q = 238.9 on 8 df, I^2 = 96.7 percent), and the choice of method now matters a great deal:

| Method | Pooled mean difference (days) | Standard error | tau^2 | 95% interval |
|---|---|---|---|---|
| Equal-effects | -3.46 | 0.76 | 0 | -4.96 to -1.96 |
| DerSimonian-Laird | -13.98 | 5.13 | 205.4 | -24.03 to -3.93 |
| REML | -15.11 | 8.95 | 684.6 | -32.64 to 2.43 |

Both random-effects models widen it; REML estimates a larger tau^2 than DerSimonian-Laird and its interval now includes zero.

### Part 1: risk differences, effect sizes

| Part 1: risk differences, effect sizes | Python |
|---|---|
| Risk differences yi | 0.0280262, 0, 0.0197111, ... (6 values) |
| Sampling variances vi | 0.00177575, 0.00375657, 0.000813234, ... (6 values) |

### Part 2: mean differences, effect sizes

| Part 2: mean differences, effect sizes | Python |
|---|---|
| Mean differences yi (days) | -20, -2, -55, ... (9 values) |
| Sampling variances vi | 40.508, 2.08065, 15.6984, ... (9 values) |

### Forest plot

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:normand1999).

![Forest plot of nine length-of-stay differences, Python](normand1999_files/forest-py.png)

## How to read this

With six homogeneous trials every estimator returns tau^2 = 0, so equal-effects and random-effects models coincide. That is a property of these data, not a general rule: with few trials a tau^2 of zero often just means the data cannot tell. The equal-effects weights are the inverse sampling variances, so the pooled value is dominated by trials with small standard deviations and gets close to zero. With a large tau^2 the random-effects weights become much more even, so the trials with larger reductions in stay count for more and the pooled value moves away from zero. The standard error grows with it, which is why the intervals differ so much. In these data the moment estimator DerSimonian-Laird gives a smaller tau^2 than REML; REML is the default in <code>metafor</code>.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:normand1999).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
