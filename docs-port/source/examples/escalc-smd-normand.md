# Standardized mean differences from group means, SDs and sample sizes (escalc, measure SMD)

```{raw} html
<p class="crumb"><a href="index.html">Examples</a> / Standardized mean differences from group means, SDs and sample sizes (escalc, measure SMD)</p>
```

Partly checked against R <code>metafor</code> 5.3-4: 21 quantities, largest difference 2.22e-05; the [details page](../r-check/examples/escalc-smd-normand.md) says what was not compared.

## Description

Nine studies report a mean, SD and sample size for a treatment group and a control group (dat.normand1999). escalc with measure SMD turns each study into a standardized mean difference (yi) and its sampling variance (vi); summary then adds standard errors, z values, p values and confidence limits. A REML random-effects model, fitted with the convergence control used for the reference output (threshold 1e-12, maxiter 1000), pools the nine effects, giving tau^2, I^2, Q and a prediction interval.

The data set `dat.normand1999` ships with <code>metafor</code> for Python: `load_dataset("dat.normand1999")` reads it by name. No data rows are printed here, only results.

## Code

```python
from metafor import load_dataset, escalc, summary_escalc, rma, predict

dat = load_dataset("dat.normand1999")
e = escalc("SMD", m1i="m1i", m2i="m2i", sd1i="sd1i", sd2i="sd2i",
           n1i="n1i", n2i="n2i", data=dat, append=False)   # only yi and vi
print(e)
print(summary_escalc(e))   # adds sei, zi, pval, ci.lb, ci.ub
res = rma(e["yi"], e["vi"], method="REML",
          control={"threshold": 1e-12, "maxiter": 1000})
print(res)
print(predict(res))
```

## Output

What the code prints:

```text
       yi     vi 
1 -0.3552 0.0131 
2 -0.3479 0.0645 
3 -2.3176 0.0458 
4 -1.8880 0.1606 
5 -0.3840 0.2054 
6  0.1721 0.0369 
7  0.2721 0.0603 
8 -0.4246 0.0149 
9  0.2896 0.0363 


       yi     vi    sei       zi   pval   ci.lb   ci.ub 
1 -0.3552 0.0131 0.1143  -3.1073 0.0019 -0.5792 -0.1311 
2 -0.3479 0.0645 0.2539  -1.3703 0.1706 -0.8456  0.1497 
3 -2.3176 0.0458 0.2140 -10.8279 <.0001 -2.7371 -1.8981 
4 -1.8880 0.1606 0.4008  -4.7109 <.0001 -2.6735 -1.1025 
5 -0.3840 0.2054 0.4532  -0.8471 0.3969 -1.2723  0.5044 
6  0.1721 0.0369 0.1921   0.8960 0.3702 -0.2044  0.5487 
7  0.2721 0.0603 0.2455   1.1082 0.2678 -0.2091  0.7532 
8 -0.4246 0.0149 0.1219  -3.4828 0.0005 -0.6635 -0.1856 
9  0.2896 0.0363 0.1905   1.5204 0.1284 -0.0837  0.6628 


Random-Effects Model (k = 9; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.7908 (SE = 0.4281)
tau (square root of estimated tau^2 value):      0.8893
I^2 (total heterogeneity / total variability):   95.49%
H^2 (total variability / sampling variability):  22.20

Test for Heterogeneity:
Q(df = 8) = 123.7293, p-val < .0001

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.5371  0.3087  -1.7401  0.0818  -1.1421  0.0679  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    pred     se   ci.lb  ci.ub   pi.lb  pi.ub 
 -0.5371 0.3087 -1.1421 0.0679 -2.3821 1.3079 
```

## How to read this

yi is the standardized mean difference of each study (measure SMD gives Hedges' g, a bias-corrected version) and vi its sampling variance (the uncertainty of that one study). In the second table sei = standard error, zi = z statistic, and ci.lb and ci.ub are the lower and upper 95% confidence limits. Here yi is the effect size (SMD); this page does not say which direction is better. Studies 3 and 4 have very large negative values (-2.3176 and -1.8880, p < .0001); studies 1, 2, 5 and 8 are about -0.35 to -0.42 (studies 1 and 8 are individually significant); studies 6, 7 and 9 are positive (0.1721, 0.2721, 0.2896). The pooled estimate hides a lot of variation: tau^2 = 0.7908, I^2 = 95.49%, and Q = 123.7293 on 8 degrees of freedom (p < .0001) says the studies differ far more than chance alone would. The pooled estimate is -0.5371 (95% CI -1.1421 to 0.0679, p = 0.0818), which is not significant at the 0.05 level. The 95% prediction interval, where a new study's true effect is expected to fall, is -2.3821 to 1.3079.

Wolfgang Viechtbauer's reference pages for the functions used here: [`escalc`](https://wviechtb.github.io/metafor/reference/escalc.html); [`rma`](https://wviechtb.github.io/metafor/reference/rma.uni.html); [`predict`](https://wviechtb.github.io/metafor/reference/predict.rma.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

