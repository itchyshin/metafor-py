# Giving effect sizes to rma(): variances or standard errors

```{raw} html
<p class="crumb"><a href="index.html">Tips and notes</a> / Giving effect sizes to rma(): variances or standard errors</p>
```

R version of this note: [the <code>metafor</code> project tip](https://www.metafor-project.org/doku.php/tips:input_to_rma_function).

Checked against R <code>metafor</code> 5.3-4: 36 values, largest difference 2.3e-14. [Details](../r-check/notes/input-to-rma-function.md)

## Description

`rma()` needs two things for each study: the observed effect size and a measure of how precise it is. The first argument (`yi`) takes
the effect sizes. The second argument (`vi`) takes the **sampling variances**, not the standard errors. A standard error is the square
root of a sampling variance, so the two are easy to mix up, and a column of standard errors put in the second place is accepted
without an error: the model is fitted, the output looks ordinary, and the numbers are wrong.

This page shows the forms of input that are right, the one that is wrong, and how far apart the answers are. The data are six
invented studies with a standardized mean difference (`d`), its standard error (`se`) and its sampling variance (`var`, which is
`se` squared). They were made up for this page and come from no publication.

## Code

1. Type in the six studies with the columns `d`, `se` and `var`.
2. Fit the random-effects model with the variances as the second argument.
3. Fit it again with the arguments named (`yi`, `vi`), with the standard errors passed through `sei`, and with the standard errors squared by hand. All of these must give the same answer.
4. Fit it once more with the standard errors in the place of the variances, and compare.

```python
# Giving effect sizes to rma(): sampling variances or standard errors (6 invented studies)
import pandas as pd
import metafor as mf

# Our own made-up data: a standardized mean difference, its standard error and its sampling variance (se squared)
dat = pd.DataFrame({"study": [1, 2, 3, 4, 5, 6],
                    "d":   [0.42, 0.15, 0.61, 0.28, -0.05, 0.37],
                    "se":  [0.21, 0.12, 0.30, 0.17, 0.25, 0.10],
                    "var": [0.0441, 0.0144, 0.0900, 0.0289, 0.0625, 0.0100]})

# Right: the second argument is the sampling variance
fit_var = mf.rma("d", "var", data=dat)

# Right: say by name which argument each column is
fit_named = mf.rma(yi="d", vi="var", data=dat)

# Right: hand over standard errors through sei
fit_sei = mf.rma("d", sei="se", data=dat)

# Right: square the standard errors yourself
fit_sq = mf.rma("d", dat["se"] ** 2, data=dat)

# Wrong: standard errors in the place of the variances (no error is raised, only a warning about the name)
fit_wrong = mf.rma("d", "se", data=dat)

print(fit_var)
print(fit_wrong)
```

In Python the column names are given as strings with `data`; plain vectors work as well.

## Output

What the code above prints:

```text
Random-Effects Model (k = 6; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0017 (SE = 0.0155)
tau (square root of estimated tau^2 value):      0.0414
I^2 (total heterogeneity / total variability):   6.04%
H^2 (total variability / sampling variability):  1.06

Test for Heterogeneity:
Q(df = 5) = 5.3712, p-val = 0.3723

Model Results:

estimate      se    zval    pval   ci.lb   ci.ub      
  0.2849  0.0662  4.3059  <.0001  0.1552  0.4147  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Random-Effects Model (k = 6; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0 (SE = 0.1018)
tau (square root of estimated tau^2 value):      0
I^2 (total heterogeneity / total variability):   0.00%
H^2 (total variability / sampling variability):  1.00

Test for Heterogeneity:
Q(df = 5) = 1.1119, p-val = 0.9530

Model Results:

estimate      se    zval    pval    ci.lb   ci.ub    
  0.2873  0.1660  1.7309  0.0835  -0.0380  0.6125  . 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1
```

## How to read this

With standard errors in the place of variances, each study is treated as far less precise than it is (a standard error of 0.10 is read as a variance of 0.10, when the true variance is 0.01). Here the standard error of the pooled estimate grows from 0.0662 to 0.1660, the confidence interval widens to include zero, and the p value moves from 0.00002 to 0.08346. The pooled estimate is 0.2849 with the right input and 0.2873 with the wrong one. A plausible estimate is therefore no sign that the input was right; look at the standard error and the heterogeneity statistics. Taking the square root compresses the differences in precision between studies, so precise studies lose weight: study 2 has 27.17 percent of the weight with the right input and 22.95 percent with the wrong one. The Q statistic falls from 5.3712 to 1.1119, because the inflated variances make the studies look more consistent than they are.


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
