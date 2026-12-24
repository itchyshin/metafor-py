# Henmi and Copas (2010): a confidence interval that allows for the estimated weights

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Henmi and Copas (2010): a confidence interval that allows for the estimated weights</p>
```

R version of this analysis: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:henmi2010).

Checked against R <code>metafor</code> 5.3-4: 33 values, largest difference 2.8e-14. [Details](../r-check/analyses/henmi2010.md)

## Description

The usual confidence interval of a random-effects meta-analysis treats the weights as known. They are not: each weight is
`1 / (vi + tau^2)`, and both the sampling variances `vi` and the heterogeneity variance `tau^2` are estimates. With few studies, or with
a lot of heterogeneity, the usual interval is then too narrow and covers the true mean less often than the nominal 95 percent. Henmi
and Copas (2010, Statistics in Medicine) proposed an interval that accounts for this. In <code>metafor</code> it is the function `hc`, which takes
a fitted `rma` model. It centres the interval on the fixed-effect estimate and takes the DerSimonian-Laird estimate of `tau^2` for the
width.

This page uses 16 trials of stimulation of the P6 acupuncture point against postoperative nausea (`dat.lee2004` from the metadat collection; the effect size is the log odds ratio, and a negative value favours the treatment). A second comparison uses only the first 8 trials, where the difference matters more.

## Code

1. Load the trials and compute log odds ratios with `escalc`.
2. Fit the usual random-effects model by REML.
3. Apply `hc` to the fitted model; repeat on the odds ratio scale with `transf = exp`.
4. Fit the fixed-effect and DerSimonian-Laird models to see where the Henmi-Copas estimate and width come from.
5. Repeat the comparison on the first 8 trials.
6. Draw a forest plot of the trials with the usual summary.

```python
# Henmi and Copas confidence interval for a random-effects meta-analysis (16 trials of P6 acupuncture point stimulation)
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf
from metafor.plot_render import render

dat = mf.load_dataset("dat.lee2004")   # columns: id, study, year, ai, n1i, ci, n2i

# Log odds ratios of postoperative nausea, treated versus control
dat = mf.escalc(measure="OR", ai=dat["ai"], n1i=dat["n1i"], ci=dat["ci"], n2i=dat["n2i"], data=dat)
slab = [f"{s} {int(y)}" for s, y in zip(dat["study"], dat["year"])]
yi, vi = np.asarray(dat["yi"], float), np.asarray(dat["vi"], float)

# Usual random-effects model (REML) and the Henmi-Copas interval
res = mf.rma(yi, vi, method="REML", slab=slab)
print(res)
hc_res = mf.hc(res)
print(hc_res)

# On the odds ratio scale
print(mf.hc(res, transf=np.exp))

# The same comparison when the usual model uses the DerSimonian-Laird estimate of tau^2
res_dl = mf.rma(yi, vi, method="DL")
hc_dl = mf.hc(res_dl)

# The fixed-effect estimate (weights 1/vi), for comparison with the centre of the Henmi-Copas interval
res_fe = mf.rma(yi, vi, method="FE")

# Fewer studies: the first 8 trials only
res8 = mf.rma(yi[:8], vi[:8])
hc8 = mf.hc(res8)

# Forest plot of the 16 trials with the usual random-effects summary
r = mf.forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-8, 5), alim=np.log([0.05, 6]),
              xlab="Odds ratio (log scale)", header=["Trial", "Odds ratio [95% CI]"], mlab="Random effects (REML)", draw=False)
fig, ax = render(r["trace"], figsize=(8, 5.5)); fig.set_size_inches(8, 5.5)
fig.savefig("forest_Python.png", dpi=200); plt.close(fig)
```

## Output

What the code above prints:

```text
Random-Effects Model (k = 16; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.3526 (SE = 0.2254)
tau (square root of estimated tau^2 value):      0.5938
I^2 (total heterogeneity / total variability):   62.35%
H^2 (total variability / sampling variability):  2.66

Test for Heterogeneity:
Q(df = 15) = 38.4231, p-val = 0.0008

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.6820  0.2013  -3.3877  0.0007  -1.0766  -0.2874  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


    method   tau2 estimate     se   ci.lb   ci.ub 
rma   REML 0.3526  -0.6820 0.2013 -1.0766 -0.2874 
hc      DL 0.3325  -0.5145 0.2178 -0.9994 -0.0295 


    method   tau2 estimate  ci.lb  ci.ub 
rma   REML 0.3526   0.5056 0.3408 0.7502 
hc      DL 0.3325   0.5978 0.3681 0.9709 
```

## Results

The usual REML model gives a log odds ratio of -0.6820 (standard error 0.2013, 95% interval -1.0766 to -0.2874),
that is an odds ratio of 0.506 (0.341 to 0.750). The Henmi-Copas result is -0.5145 (standard error 0.2178, interval -0.9994 to -0.0295),
an odds ratio of 0.598 (0.368 to 0.971). The Henmi-Copas interval is 23 percent wider than the usual one and its
upper limit comes close to zero (an odds ratio of 0.97), so the conclusion is less secure than the usual interval suggests.

### First 8 trials only

| First 8 trials only | Python |
|---|---|
| Usual REML model: estimate | -0.391686 |
| Usual REML model: CI lower | -0.837847 |
| Usual REML model: CI upper | 0.0544754 |
| Usual REML model: tau^2 | 0.183604 |
| Henmi-Copas: estimate | -0.307808 |
| Henmi-Copas: CI lower | -0.888633 |
| Henmi-Copas: CI upper | 0.273016 |
| Henmi-Copas: tau^2 | 0.184262 |

### Figure: Forest plot of the 16 trials

![Forest plot of the 16 trials, Python](henmi2010_files/forest_Python.png)

The forest plot is drawn by the plot function; it shows the trial estimates and the usual random-effects summary on the odds ratio scale.

The R version of this analysis, with its own figure, is at [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:henmi2010).

## How to read this

The Henmi-Copas estimate (-0.5145) equals the fixed-effect estimate (-0.5145) and is not the random-effects estimate (-0.6820). It is therefore not the same point as the centre of the usual interval, so the two intervals are shifted as well as differently wide. The standard error of the Henmi-Copas interval (0.2178) is far larger than the fixed-effect one (0.1128) because it carries the between-trial variance, and it is also larger than the usual random-effects standard error (0.2013) because it allows for the uncertainty in the weights. `hc` uses the DerSimonian-Laird estimate (0.3325) whatever estimator the model passed in was fitted with, so the Henmi-Copas lines for the REML and DL fits are identical (-0.9994 to -0.0295 in both). On the first 8 trials the usual REML interval is -0.838 to 0.054 and the Henmi-Copas interval is -0.889 to 0.273; the ratio of widths is 1.30, against 1.23 with all 16 trials. This is one data set, so it illustrates the direction of the effect and does not measure coverage.

Wolfgang Viechtbauer's own explanation: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/analyses:henmi2010).

## Not yet available

Nothing needed for this page is missing in either package.

## Credit

Inspired by the Henmi and Copas (2010) analysis page of the <code>metafor</code> project (https://www.metafor-project.org/doku.php/analyses:henmi2010); see the original for the R version. Reference: Henmi, M. and Copas, J. B. (2010). Confidence intervals for random effects meta-analysis and robustness to publication bias. Statistics in Medicine, 29, 2969-2983.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
