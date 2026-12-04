# Eight estimators of the between-study variance in the random-effects model

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Eight estimators of the between-study variance in the random-effects model</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2005).

Checked against R <code>metafor</code> 5.3-4: 47 values, largest difference 1.8e-14. [Details](../r-check/analyses/viechtbauer2005.md)

## Description

In a random-effects meta-analysis each study estimates its own true effect, and the true effects vary around an overall mean with
variance tau2 (the between-study variance). The size of tau2 is the main thing that distinguishes a random-effects analysis from an
equal-effects one: it enters the weights of every study, so the choice of estimator for tau2 changes the pooled estimate, its standard
error and the confidence interval. Several estimators are in common use. Viechtbauer (2005, Journal of Educational and Behavioral
Statistics) compared the main ones for bias and efficiency; this page does not repeat that comparison, which needs a simulation study, but
shows how to compute the estimators in <code>metafor</code> and what they give on two small data sets.

`rma` selects the estimator with the `method` argument. This page uses `HS` (Hunter-Schmidt), `HE` (Hedges), `DL` (DerSimonian-Laird), `ML`
(maximum likelihood), `REML` (restricted maximum likelihood), `EB` (empirical Bayes) and `SJ` (Sidik-Jonkman), and adds `PM` (Paule-Mandel).
HS, HE, DL and SJ are non-iterative formulas; ML, REML, EB and PM are found by an iterative search. Every estimate is truncated at zero when the
raw value would be negative.

## Code

1. Type in the effect sizes `yi` and the sampling variances `vi` of the two data sets.
2. Fit the random-effects model once per estimator by changing only `method`.
3. Collect tau2, the pooled mean and its standard error for each fit.
4. Compute HS, HE and DL directly from their formulas and compare them with `rma`.
5. Draw a forest plot of data set A.

```python
# Eight between-study variance estimators on two small made-up data sets
import numpy as np
import metafor as mf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Data set A: 12 studies with clear heterogeneity (invented effect sizes and sampling variances)
yiA = np.array([0.31, -0.12, 0.58, 0.07, 0.44, -0.25, 0.19, 0.71, 0.02, 0.36, -0.08, 0.52])
viA = np.array([0.045, 0.032, 0.060, 0.025, 0.071, 0.040, 0.018, 0.085, 0.022, 0.050, 0.030, 0.065])
# Data set B: 8 studies with mild heterogeneity
yiB = np.array([-0.10, 0.52, 0.05, 0.60, 0.15, -0.20, 0.50, 0.28])
viB = np.array([0.030, 0.040, 0.025, 0.050, 0.035, 0.045, 0.020, 0.040])

methods = ["HS", "HE", "DL", "ML", "REML", "EB", "SJ", "PM"]
fitA = {m: mf.rma_uni(yiA, viA, method=m) for m in methods}
fitB = {m: mf.rma_uni(yiB, viB, method=m) for m in methods}

# tau^2 and the pooled mean under each estimator
for name, fits in (("A", fitA), ("B", fitB)):
    print(name)
    for m, f in fits.items():
        print(m, float(f.tau2), float(f.beta[0]), float(f.se[0]))

# Equal-effects model and Cochran's Q for reference
ee = mf.rma_uni(yiA, viA, method="EE")
print(ee.QE, ee.QEp)

# Three of the estimators written out by hand for data set A (wi = 1/vi, k studies)
wi = 1 / viA; k = len(yiA)
Q = np.sum(wi * (yiA - np.sum(wi * yiA) / np.sum(wi)) ** 2)
hand = dict(HS=(Q - k) / np.sum(wi),                                   # Hunter-Schmidt
            HE=np.var(yiA, ddof=1) - np.mean(viA),                     # Hedges: variance of the estimates minus mean sampling variance
            DL=(Q - (k - 1)) / (np.sum(wi) - np.sum(wi ** 2) / np.sum(wi)))   # DerSimonian-Laird
print({m: float(max(v, 0.0)) for m, v in hand.items()})

# Forest plot of data set A under the REML model
fig = plt.figure(figsize=(7, 5.2))
mf.forest(fitA["REML"], xlab="Effect size")
plt.savefig("forest-Python.png", dpi=110)
```

These snippets run on their own from a clone of the repository (see Getting started).

## Output

What the code above prints:

```text
A
HS 0.026180698665265643 0.1716316166237839 0.0741134307913241
HE 0.047903787878787865 0.1837129961149088 0.08607900555077688
DL 0.03253961049161891 0.17578700956181365 0.077848182610224
ML 0.024082204294504698 0.17011468455974554 0.07282778575376633
REML 0.03261459201951233 0.17583242637288207 0.07789090460583684
EB 0.041980339852152646 0.18095432043131837 0.08302031595289242
SJ 0.05799997959600222 0.18774881342021393 0.09102103967095741
PM 0.04197943106787106 0.1809538713580035 0.08301983651880118
B
HS 0.03999583080385755 0.22304583046396642 0.09642512090628876
HE 0.05420357142857143 0.22306895400959476 0.10535312422285058
DL 0.05109790990416323 0.22305528016904763 0.10347100830906561
ML 0.03978526821481114 0.22304652470697606 0.09628618072626019
REML 0.05072899482657614 0.22305388749343552 0.10324503825950207
EB 0.052253229888384496 0.22305997690692617 0.10417533689452578
SJ 0.06061909930235456 0.2231056433603037 0.10913365545792246
PM 0.05226238553566503 0.22306001607309706 0.10418089854722838
20.658379907245518 0.03708807182409856
{'HS': 0.026180698665265643, 'HE': 0.04790378787878787, 'DL': 0.032539610491618916}
```

## Results

### Figures

Forest plot of data set A from the REML fit, drawn by the `forest` function.

![Python forest plot](viechtbauer2005_files/forest-Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2005).

## How to read this

On data set A, tau2 runs from 0.0241 (ML) to 0.0580 (SJ); on data set B from 0.0398 (ML) to 0.0606 (SJ). ML does not correct for estimating the mean, so it gives a smaller tau2 than REML on both data sets here (0.0241 against 0.0326 on A). The difference matters most when k is small. The pooled mean moves little (0.170 to 0.188 on data set A) because the weights stay nearly proportional; the standard error moves more, since it grows with tau2. HS, HE and DL are simple enough to write out, and the formulas reproduce `rma` to within 0 (after truncating at zero). This is a useful check when you doubt what a function does.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:viechtbauer2005).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
