# Mixed-effects meta-regression with moderators (ablat, year), Wald test and prediction at new moderator values

```{raw} html
<p class="crumb"><a href="index.html">Examples</a> / Mixed-effects meta-regression with moderators (ablat, year), Wald test and prediction at new moderator values</p>
```

Partly checked against R <code>metafor</code> 5.3-4: 35 quantities, largest difference 2.20e-03; the [details page](../r-check/examples/rma-moderators-bcg.md) says what was not compared.

## Description

This example fits a mixed-effects meta-regression to the BCG vaccine trials, with absolute latitude (ablat) and publication year as moderators, using REML. It then runs a Wald test of the latitude coefficient alone and predicts the effect at latitude 30 and year 1950.

The data set `dat.bcg` ships with <code>metafor</code> for Python: `load_dataset("dat.bcg")` reads it by name. No data rows are printed here, only results.

## Code

```python
from metafor import load_dataset, escalc, rma, anova, predict

bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
res = rma(yi="yi", vi="vi", mods="~ ablat + year", data=dat, method="REML")
print(res)
print(anova(res, btt=2))
print(predict(res, newmods=[30, 1950]))
```

## Output

What the code prints:

```text
Mixed-Effects Model (k = 13; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.1108 (SE = 0.0845)
tau (square root of estimated tau^2 value):             0.3328
I^2 (residual heterogeneity / unaccounted variability): 71.98%
H^2 (unaccounted variability / sampling variability):   3.57
R^2 (amount of heterogeneity accounted for):            64.63%

Test for Residual Heterogeneity:
QE(df = 10) = 28.3251, p-val = 0.0016

Test of Moderators (coefficients 2:3):
QM(df = 2) = 12.2043, p-val = 0.0022

Model Results:

         estimate       se     zval    pval     ci.lb    ci.ub     
intrcpt   -3.5455  29.0959  -0.1219  0.9030  -60.5724  53.4814     
ablat     -0.0280   0.0102  -2.7371  0.0062   -0.0481  -0.0080  ** 
year       0.0019   0.0147   0.1299  0.8966   -0.0269   0.0307     

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Test of Moderators (coefficient 2):
QM(df = 1) = 7.4915, p-val = 0.0062


    pred     se   ci.lb   ci.ub   pi.lb  pi.ub 
 -0.6661 0.3048 -1.2634 -0.0688 -1.5506 0.2184 
```

## How to read this

The formula `~ ablat + year` means the effect size depends on absolute latitude (ablat) and publication year. QM tests whether the moderators together explain anything: QM(df = 2) = 12.2043, p = 0.0022, so yes. Individually, latitude is clearly related to the vaccine effect (coefficient -0.0280 per degree, p = 0.0062); year is not (p = 0.8966). QE tests whether differences between trials remain after the moderators are included: QE(df = 10) = 28.3251, p = 0.0016, so some remain, although R^2 = 64.63% of the heterogeneity is accounted for. The intercept (-3.5455) is the predicted effect at latitude 0 and year 0, which has no real meaning here; ignore it. `btt=2` in anova means test only the second coefficient (latitude): QM(df = 1) = 7.4915, p = 0.0062. `newmods` lists values in the formula's order, so latitude 30 and year 1950 give a predicted log risk ratio of -0.6661 (95% CI -1.2634 to -0.0688), about 49% fewer cases.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma`](https://wviechtb.github.io/metafor/reference/rma.uni.html); [`anova`](https://wviechtb.github.io/metafor/reference/anova.rma.html); [`predict`](https://wviechtb.github.io/metafor/reference/predict.rma.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

