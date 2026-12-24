# Random-effects meta-analysis with REML, tau^2 confidence interval and back-transformed prediction

```{raw} html
<p class="crumb"><a href="index.html">Examples</a> / Random-effects meta-analysis with REML, tau^2 confidence interval and back-transformed prediction</p>
```

Partly checked against R <code>metafor</code> 5.3-4: 31 quantities, largest difference 2.56e-13; the [details page](../r-check/examples/rma-reml-confint-predict-bcg.md) says what was not compared.

## Description

A random-effects model is fitted to the 13 BCG vaccine trials on the log risk ratio scale with REML, using the fitting control threshold=1e-12 and maxiter=1000 in R and in Python. The confidence interval for tau^2 (and the derived tau, I^2 and H^2) is then computed, and the pooled effect is back-transformed to a risk ratio with a prediction interval. The Python text output is identical to the R <code>metafor</code> 5.3-4 reference output, and the numbers agree to within 2.6e-13.

The data set `dat.bcg` ships with <code>metafor</code> for Python: `load_dataset("dat.bcg")` reads it by name. No data rows are printed here, only results.

## Code

```python
import numpy as np
from metafor import load_dataset, escalc, rma, confint, predict

bcg = load_dataset("dat.bcg")
dat = escalc("RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
res = rma(dat["yi"], dat["vi"], method="REML", control={"threshold": 1e-12, "maxiter": 1000})
print(res.summary())
print(confint(res))
print(predict(res, transf=np.exp))
```

## Output

What the code prints:

```text
Random-Effects Model (k = 13; tau^2 estimator: REML)

  logLik  deviance       AIC       BIC      AICc   
-12.2024   24.4047   28.4047   29.3746   29.7381   

tau^2 (estimated amount of total heterogeneity): 0.3132 (SE = 0.1664)
tau (square root of estimated tau^2 value):      0.5597
I^2 (total heterogeneity / total variability):   92.22%
H^2 (total variability / sampling variability):  12.86

Test for Heterogeneity:
Q(df = 12) = 152.2330, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.7145  0.1798  -3.9744  <.0001  -1.0669  -0.3622  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


       estimate   ci.lb   ci.ub 
tau^2    0.3132  0.1197  1.1115 
tau      0.5597  0.3460  1.0543 
I^2(%)  92.2214 81.9177 97.6781 
H^2     12.8558  5.5303 43.0680 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.4894 0.3441 0.6962 0.1546 1.5490 
```

## How to read this

Studies differ far more than chance alone would explain: I^2 = 92.22% means an estimated 92% of the total variability is due to between-study heterogeneity rather than sampling error, and Q (which tests whether the studies share one true effect) is 152.2330 on 12 degrees of freedom, p < .0001. tau^2 = 0.3132 is the between-study variance on the log risk ratio scale. The pooled effect is -0.7145 (95% CI -1.0669 to -0.3622, p < .0001), a clear benefit of vaccination on average. confint adds a 95% confidence interval for each heterogeneity measure (for tau^2: 0.1197 to 1.1115). predict(res, transf=exp) converts to a risk ratio: pred = 0.4894, about 51% fewer cases on average, with 95% confidence interval (ci) 0.3441 to 0.6962. The prediction interval (pi), the range where a new trial's true effect is expected to fall, is 0.1546 to 1.5490; it includes 1, and its upper limit 1.5490 means the interval includes effects up to about 55% higher risk, so in a new setting the true effect could range from strongly protective (about 85% fewer cases at 0.1546) to possibly harmful. The average (0.4894) hides a wide range of true effects, as the high I^2 above already shows.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma`](https://wviechtb.github.io/metafor/reference/rma.uni.html); [`confint`](https://wviechtb.github.io/metafor/reference/confint.rma.html); [`predict`](https://wviechtb.github.io/metafor/reference/predict.rma.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

