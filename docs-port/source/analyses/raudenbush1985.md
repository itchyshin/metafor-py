# Teacher expectancy: random effects, a moderator, predictions and BLUPs

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Teacher expectancy: random effects, a moderator, predictions and BLUPs</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:raudenbush1985).

Checked against R <code>metafor</code> 5.3-4: 76 values, largest difference 3.6e-14. [Details](../r-check/analyses/raudenbush1985.md)

## Description

Do teachers' expectations about pupils change pupils' measured ability? Each study reports a standardised mean difference `yi` between pupils whose teachers were told to expect a gain and pupils whose teachers were not, with sampling variance `vi`. The data also record how many weeks the teacher had known the pupils before the expectancy was induced (`weeks`).

This page works through four standard steps on those data: a random-effects model with the REML estimator of the between-study variance, a meta-regression on `weeks`, predictions of the average effect at chosen values of `weeks`, and best linear unbiased predictions (BLUPs) of each study's true effect. It ends with a regression plot.

## Code

1. Load the data: 19 studies, with `yi`, `vi` and `weeks`.
2. Fit the random-effects model by REML and read off the average effect, tau^2, I^2 and the Q test.
3. Add `weeks` as a moderator and read off the slope, the residual heterogeneity and R^2.
4. Predict the average effect at 0, 4, 10 and 20 weeks, with confidence intervals (for the average effect) and prediction intervals (for a new study).
5. Compute BLUPs for each study, from the model without and with the moderator.
6. Draw the regression plot.

```python
# Teacher expectancy meta-analysis (19 studies): random effects, a moderator, predictions, BLUPs, regression plot
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

d = mf.load_dataset("dat.raudenbush1985")   # columns: yi (standardised mean differences), vi (sampling variances), weeks (weeks of prior contact)
yi, vi = d["yi"], d["vi"]
weeks = np.asarray(d["weeks"], dtype=float)

# Intercept-only random-effects model, REML estimate of tau^2
fit = mf.rma(yi, vi, method="REML")
print(fit.beta, fit.tau2)

# Add the weeks of prior teacher-student contact as a moderator
fit_w = mf.rma(yi, vi, mods=weeks, method="REML")
print(fit_w.beta, fit_w.QM, fit_w.R2)

# Predicted average effect (with confidence and prediction intervals) at 0, 4, 10 and 20 weeks
pr = mf.predict(fit_w, newmods=np.array([[0.0], [4.0], [10.0], [20.0]]))
print(pr.pred, pr.pi_lb, pr.pi_ub)

# Best linear unbiased predictions of the true effect of each study, without and with the moderator
bl = mf.blup(fit)
bl_w = mf.blup(fit_w)
print(bl.pred[:3], bl_w.pred[:3])

# Regression plot: observed effects, regression line, confidence region and prediction region
fig, ax = plt.subplots(figsize=(7, 5))
mf.regplot(fit_w, pi=True, xlab="Weeks of prior contact", ylab="Standardised mean difference", ax=ax)
fig.savefig("regplot_Python.png", dpi=200)
```

The snippets run on their own from a clone of the repository (see Getting started). In the Python calls the moderator is passed as a plain numeric vector, because these versions take a matrix or vector rather than an R formula; a single moderator needs no formula.

## Output

What the code above prints:

```text
[0.08370824] 0.0188263480558419
[ 0.19416013 -0.01574303] 7.509448772821592 40.633398568993734
[ 0.19416013  0.13118803  0.03672988 -0.12070038] [-0.04739911 -0.0985587  -0.1913921  -0.38731847] [0.43571937 0.36093476 0.26485185 0.14591772]
[ 0.05433742  0.10060913 -0.00642526] [ 0.10729579 -0.04899812 -0.11498015]
```

## Results

### Random-effects model

| Quantity | Python |
|---|---|
| Estimate (average effect) | 0.0837082 |
| Standard error | 0.0516457 |
| z value | 1.62082 |
| p value | 0.105057 |
| CI lower | -0.0175154 |
| CI upper | 0.184932 |
| tau^2 (REML) | 0.0188263 |
| SE of tau^2 | 0.0155273 |
| I^2 (%) | 41.8571 |
| H^2 | 1.7199 |
| Q statistic (18 df) | 35.8295 |
| p value of the Q test | 0.00741931 |

### BLUPs of the true study effects

| Quantity | Python |
|---|---|
| Study 1, random-effects model: BLUP | 0.0543374 |
| Study 1, random-effects model: SE | 0.0952821 |
| Study 1, random-effects model: PI lower | -0.132412 |
| Study 1, random-effects model: PI upper | 0.241087 |
| Study 2, random-effects model: BLUP | 0.100609 |
| Study 2, random-effects model: SE | 0.104021 |
| Study 2, random-effects model: PI lower | -0.103269 |
| Study 2, random-effects model: PI upper | 0.304488 |
| Study 3, random-effects model: BLUP | -0.00642526 |
| Study 3, random-effects model: SE | 0.110418 |
| Study 3, random-effects model: PI lower | -0.22284 |
| Study 3, random-effects model: PI upper | 0.209989 |
| Study 1, meta-regression: BLUP | 0.107296 |
| Study 1, meta-regression: SE | 0.0870796 |
| Study 1, meta-regression: PI lower | -0.0633771 |
| Study 1, meta-regression: PI upper | 0.277969 |
| Study 2, meta-regression: BLUP | -0.0489981 |
| Study 2, meta-regression: SE | 0.104504 |
| Study 2, meta-regression: PI lower | -0.253821 |
| Study 2, meta-regression: PI upper | 0.155825 |
| Study 3, meta-regression: BLUP | -0.11498 |
| Study 3, meta-regression: SE | 0.106355 |
| Study 3, meta-regression: PI lower | -0.323432 |
| Study 3, meta-regression: PI upper | 0.0934721 |

### Regression plot

The figure below comes from `regplot`, with the confidence region (dark) and the prediction region (light). Point area grows with the weight of the study.

![regression plot, Python](raudenbush1985_files/regplot_Python.png)

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:raudenbush1985).

### Not yet available

None of the options used on this page is missing in the Python copy. Python's `regplot` returns a plot-data object whose prediction part is only partly populated
(the status record lists it as partial); the line, bands and points drawn above are complete.

## How to read this

Averaged over studies the standardised mean difference is 0.0837 (95% interval -0.0175 to 0.1849). The interval includes zero, so the overall evidence for an expectancy effect is weak in this model. The Q test rejects homogeneity (p = 0.0074), and I^2 is 41.9%: a little under half of the variability in observed effects is not sampling error. Each extra week of prior contact lowers the expected effect by about 0.0157 standardised units (p = 0.0061). The moderator explains 40.6% of the heterogeneity; residual heterogeneity is still detected (QE p = 0.0489). Fourteen of the 19 studies had 7 weeks of prior contact or fewer and five had 17 or more, with nothing in between, so the slope rests mostly on the contrast between these two groups and says little about the shape of the relation in between.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:raudenbush1985).

## Credit

Inspired by the Raudenbush and Bryk (1985) analysis on the <code>metafor</code> project site (https://www.metafor-project.org/doku.php/analyses:raudenbush1985); see the original for the R version. Text, code and figures on this page were written for this project.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
