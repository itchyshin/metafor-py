# Funnel-plot asymmetry tests without a plot: regression test and rank correlation test

```{raw} html
<p class="crumb"><a href="index.html">Examples</a> / Funnel-plot asymmetry tests without a plot: regression test and rank correlation test</p>
```

Partly checked against R <code>metafor</code> 5.3-4: 13 quantities, largest difference 5.22e-15; the [details page](../r-check/examples/regtest-ranktest-bcg.md) says what was not compared.

## Description

A funnel plot is only a picture, so asymmetry is often checked with a test. The regression test regresses the effect sizes on their standard errors, and the rank correlation test asks whether effect size and sampling variance are correlated. Both are run here on the BCG vaccine trials, using log risk ratios from a REML random-effects model fitted with control = list(threshold = 1e-12, maxiter = 1000).

The data set `dat.bcg` ships with <code>metafor</code> for Python: `load_dataset("dat.bcg")` reads it by name. No data rows are printed here, only results.

## Code

```python
from metafor import load_dataset, escalc, rma_uni, regtest, ranktest

bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
ctl = dict(threshold=1e-12, maxiter=1000)
res = rma_uni(dat["yi"], dat["vi"], method="REML", control=ctl)

rt = regtest(res)                      # model="rma", predictor="sei" (defaults)
rl = regtest(res, model="lm")          # classical Egger regression test
rk = ranktest(res)                     # Begg and Mazumdar rank correlation test
rn = ranktest(dat["yi"], dat["vi"], exact=False)

print("regtest, model = rma:", rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
print("regtest, model = lm:", rl.zval, rl.pval, rl.dfs, rl.est, rl.ci_lb, rl.ci_ub)
print("ranktest:", rk.tau, rk.pval)
print("ranktest, exact = False:", rn.tau, rn.pval)
```

## Output

What the code prints:

```text
regtest, model = rma: -0.8033291930908062 0.4217844888553176 -0.5104318741030354 -1.1182239890087824 0.09736024080271155
regtest, model = lm: -1.4012820022893318 0.18870699508197886 11 -0.19092864235982027 -0.675332350276082 0.2934750655564415
ranktest: 0.02564102564102564 0.9523619079608663
ranktest, exact = False: 0.02564102564102564 0.9028849408697099
```

## How to read this

If small studies with weak results are missing from the literature (publication bias), the funnel plot looks lopsided. These two tests check for that; a small p-value (below .05) suggests asymmetry. Neither test is significant here: p = 0.4218 for the regression test and p = 0.9524 for the rank test, so these tests give no evidence of funnel asymmetry. With only 13 trials these tests have little power, so a non-significant result does not rule asymmetry out. (The regression test is also shown with an ordinary linear model, model = lm, p = 0.1887.)

Wolfgang Viechtbauer's reference pages for the functions used here: [`regtest`](https://wviechtb.github.io/metafor/reference/regtest.html); [`ranktest`](https://wviechtb.github.io/metafor/reference/ranktest.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

