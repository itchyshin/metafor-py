# Outliers and influential studies: residuals, leave-one-out, Cook's distance and DFBETAS

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Outliers and influential studies: residuals, leave-one-out, Cook&#x27;s distance and DFBETAS</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:plot_of_influence_diagnostics).

Checked against R <code>metafor</code> 5.3-4: 16 values, largest difference 3.1e-12. [Details](../r-check/analyses/influence.md)

## Description

**The question.** A pooled estimate can be dominated by one study that does not look like the others. Before trusting a random-effects result we ask three things: which studies fit the model poorly (outliers), which studies move the result most when they are removed (influential studies), and what happens to the conclusions if we set the worst offender aside.

A negative value means a lower outcome in the treated group. The model is a random-effects model fitted by REML (the same model as the random-effects fit on the equal-effects versus random-effects page).

## Code

**Step 1. Fit the model and look at residuals.** `rma` gives the random-effects fit. `residuals` returns raw residuals, the observed effect minus the fitted pooled effect. `rstandard` divides by the standard error of each residual. `rstudent` does the same after refitting the model without that study, so a study cannot hide its own misfit by pulling the fit toward itself; this is the usual outlier check. `hatvalues` gives leverage and `weights` the percentage weights.

**Step 2. Leave one out.** `leave1out` refits the model without each study in turn and returns the pooled estimate, its standard error, tau^2, I^2 and Q for each refit.

**Step 3. Cook's distance and DFBETAS.** `influence` computes, for each study, the studentised residual, DFFITS, Cook's distance, the covariance ratio, tau^2 and Q when the study is deleted, leverage and weight, and marks a study with an asterisk if any rule of thumb is crossed. With an intercept-only model there is one DFBETAS column, for the intercept; in a meta-regression there is one column per coefficient.

**Step 4.

**Step 5. Decide what to do.** Refit the model without the flagged study and put the two results next to each other.

```python
import numpy as np
import matplotlib.pyplot as plt
import metafor as m

np.set_printoptions(precision=10, linewidth=200)

d = m.load_dataset("dat.normand1999")
dat = m.escalc(measure="SMD", m1i=d["m1i"], sd1i=d["sd1i"], n1i=d["n1i"],
               m2i=d["m2i"], sd2i=d["sd2i"], n2i=d["n2i"], data=d)
yi, vi = np.asarray(dat["yi"]), np.asarray(dat["vi"])
res = m.rma(yi, vi, method="REML")

raw = m.residuals(res)        # raw residuals
rst = m.rstandard(res)        # standardised residuals
rsd = m.rstudent(res)         # externally standardised residuals
hat = m.hatvalues(res)
wts = m.weights(res)          # percentage weights
loo = m.leave1out(res)        # refit with each study left out in turn
inf = m.influence(res)        # all case-deletion diagnostics at once
cd = m.cooks_distance(res)
dfb = m.dfbetas(res)

m.plot_infl(inf)              # the influence plot
plt.savefig("influence-plot.png", dpi=150)

keep = np.arange(len(yi)) != 2                     # without study 3
res_wo = m.rma(yi[keep], vi[keep], method="REML")

print("full estimate", res.beta)
print("full tau2", res.tau2)
print("resid raw", raw)
print("rstandard z", rst.z)
print("rstudent z", rsd.z)
print("hat", hat)
print("weights", wts)
print("loo estimate", loo.estimate)
print("loo tau2", loo.tau2)
print("cooks", cd)
print("dfbetas", dfb.intrcpt)
print("infl dffits", inf.inf.dffits)
print("infl flagged", inf.is_infl.astype(float))
print("without3 estimate", res_wo.beta)
print("without3 se", res_wo.se)
print("without3 tau2", res_wo.tau2)
print("without3 I2", res_wo.I2)
```

Each snippet loads the data, fits the model, runs the diagnostics, saves the influence plot and prints the headline numbers, so it can be pasted into a fresh session and run as it is. Both print <code>metafor</code>'s warning that one or more standardised mean differences are unusually large (absolute value above 2) and that standard errors may have been entered in place of standard deviations. The value that triggers it is study 3's (-2.32), the same study the diagnostics below flag. The warning is a prompt to check that study's inputs against the original report; nothing in the data set shows that standard errors were used, so the analysis below keeps the value as reported.

## Results

### Pooled result with and without study 3

| All nine studies | Python |
|---|---|
| Pooled estimate (standardised mean difference) | -0.537108 |
| Standard error | 0.308661 |
| p value | 0.0818378 |
| CI lower | -1.14207 |
| CI upper | 0.0678571 |
| tau^2 | 0.790843 |
| I^2 (%) | 95.4949 |
| Q (df = 8) | 123.729 |

| Study 3 left out | Python |
|---|---|
| Pooled estimate (standardised mean difference) | -0.281764 |
| Standard error | 0.216171 |
| p value | 0.192427 |
| CI lower | -0.705451 |
| CI upper | 0.141923 |
| tau^2 | 0.309668 |
| I^2 (%) | 89.3745 |
| Q (df = 7) | 37.1817 |

### Influence plot

![Influence plot from Python](influence-plot-py.png)

## How to read this

Study 3 has a studentised residual of -3.21, far outside the usual limits of plus and minus 1.96; every other study lies within about 1.6. Its raw residual is -1.78: it sits 1.8 standardised-mean-difference units below the fitted pooled estimate. If all nine studies fitted the model, the chance that at least one studentised residual falls beyond plus or minus 1.96 would be about 37% (1 - 0.95^9), so a single value just past 1.96 would not be remarkable. A value as far out as -3.21 in any of nine studies has a chance of only about 1.2% under the same normal approximation. The hat values are all close to 1/9 = 0.11 because the nine studies receive similar weights (9.6 to 11.9 percent). Study 3 is influential because it is poorly fitted, not because it is large.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:plot_of_influence_diagnostics).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
