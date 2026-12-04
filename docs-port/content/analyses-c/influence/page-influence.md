# Outliers and influential studies: residuals, leave-one-out, Cook's distance and DFBETAS

## Description

**The question.** A pooled estimate can be dominated by one study that does not look like the others. Before trusting a random-effects result we ask three things: which studies fit the model poorly (outliers), which studies move the result most when they are removed (influential studies), and what happens to the conclusions if we set the worst offender aside.

**The data.** Nine trials of a treatment compared with a control, with the standardised mean difference (Hedges' g, `measure = "SMD"`) as the effect size, from the data set `dat.normand1999` that ships with R's metadat package and with both translations. A negative value means a lower outcome in the treated group. The model is a random-effects model fitted by REML (the same model as the random-effects fit on the equal-effects versus random-effects page).

We work through these steps, all with functions that exist in R metafor 5.3-4, Python metafor and Julia Metafor:

1. residuals (raw, standardised and studentised) and leverage;
2. leave-one-out: refit the model nine times, each time without one study;
3. Cook's distance, DFBETAS and the other case-deletion diagnostics in one call (`influence`);
4. the influence plot, which shows all of them side by side;
5. what to do with the findings: refit without the flagged study and compare.

Every number in the tables was produced by the full script for each language, which makes the same calls as the snippets shown on this page; the numbers each snippet prints were checked against those tables.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

**Step 1. Fit the model and look at residuals.** `rma` gives the random-effects fit. `residuals` returns raw residuals, the observed effect minus the fitted pooled effect. `rstandard` divides by the standard error of each residual. `rstudent` does the same after refitting the model without that study, so a study cannot hide its own misfit by pulling the fit toward itself; this is the usual outlier check. `hatvalues` gives leverage and `weights` the percentage weights.

**Step 2. Leave one out.** `leave1out` refits the model without each study in turn and returns the pooled estimate, its standard error, tau^2, I^2 and Q for each refit.

**Step 3. Cook's distance and DFBETAS.** `influence` computes, for each study, the studentised residual, DFFITS, Cook's distance, the covariance ratio, tau^2 and Q when the study is deleted, leverage and weight, and marks a study with an asterisk if any rule of thumb is crossed. `cooks_distance` (`cooks.distance` in R) and `dfbetas` return two of these on their own. With an intercept-only model there is one DFBETAS column, for the intercept; in a meta-regression there is one column per coefficient.

**Step 4. Draw the influence plot.** `plot` of the `influence` result (`plot_infl` in Python and Julia) shows the eight diagnostics side by side, with flagged studies in red and the usual cut-offs as dotted lines.

**Step 5. Decide what to do.** Refit the model without the flagged study and put the two results next to each other.

### R

```r
library(metafor)
options(digits = 10)

dat <- escalc(measure = "SMD", m1i = m1i, sd1i = sd1i, n1i = n1i,
              m2i = m2i, sd2i = sd2i, n2i = n2i, data = dat.normand1999)
res <- rma(yi, vi, data = dat, method = "REML")

raw <- residuals(res)         # raw residuals
rst <- rstandard(res)         # standardised residuals
rsd <- rstudent(res)          # externally standardised residuals
hat <- hatvalues(res)
wts <- weights(res)           # percentage weights
loo <- leave1out(res)         # refit with each study left out in turn
inf <- influence(res)         # all case-deletion diagnostics at once
cd  <- cooks.distance(res)
dfb <- dfbetas(res)

png("influence-plot.png", width = 1400, height = 1000, res = 150)
plot(inf)                     # the influence plot
dev.off()

res_wo <- rma(yi, vi, data = dat[-3, ], method = "REML")   # without study 3

cat("full estimate", res$beta, "\n")
cat("full tau2", res$tau2, "\n")
cat("resid raw", raw, "\n")
cat("rstandard z", rst$z, "\n")
cat("rstudent z", rsd$z, "\n")
cat("hat", hat, "\n")
cat("weights", wts, "\n")
cat("loo estimate", loo$estimate, "\n")
cat("loo tau2", loo$tau2, "\n")
cat("cooks", cd, "\n")
cat("dfbetas", dfb$intrcpt, "\n")
cat("infl dffits", inf$inf$dffits, "\n")
cat("infl flagged", as.numeric(inf$is.infl), "\n")
cat("without3 estimate", res_wo$beta, "\n")
cat("without3 se", res_wo$se, "\n")
cat("without3 tau2", res_wo$tau2, "\n")
cat("without3 I2", res_wo$I2, "\n")
```

### Python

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

### Julia

```julia
using Metafor, CairoMakie

d = load_dataset("dat.normand1999")
dat = escalc("SMD"; m1i = d.m1i, sd1i = d.sd1i, n1i = d.n1i,
             m2i = d.m2i, sd2i = d.sd2i, n2i = d.n2i, data = d)
yi, vi = dat.yi, dat.vi
res = rma(yi, vi; method = "REML")

raw = residuals(res)          # raw residuals
rst = rstandard(res)          # standardised residuals
rsd = rstudent(res)           # externally standardised residuals
hat = hatvalues(res)
wts = weights(res)            # percentage weights
loo = leave1out(res)          # refit with each study left out in turn
inf = influence(res)          # all case-deletion diagnostics at once
cd = cooks_distance(res)
dfb = dfbetas(res)

pl = plot_infl(inf)           # the influence plot
Metafor.render_trace(pl.trace; file = "influence-plot.png", size = (933, 667))   # 9.33 x 6.67 in, as the R figure (1400 x 1000 px at 150 dpi)

keep = 1:length(yi) .!= 3     # without study 3
res_wo = rma(yi[keep], vi[keep]; method = "REML")

println("full estimate ", res.beta)
println("full tau2 ", res.tau2)
println("resid raw ", raw)
println("rstandard z ", rst.z)
println("rstudent z ", rsd.z)
println("hat ", hat)
println("weights ", wts)
println("loo estimate ", loo.estimate)
println("loo tau2 ", loo.tau2)
println("cooks ", collect(cd))
println("dfbetas ", dfb.intrcpt)
println("infl dffits ", inf.inf.dffits)
println("infl flagged ", inf.is_infl)
println("without3 estimate ", res_wo.beta)
println("without3 se ", res_wo.se)
println("without3 tau2 ", res_wo.tau2)
println("without3 I2 ", res_wo.I2)
```

Each snippet loads the data, fits the model, runs the diagnostics, saves the influence plot and prints the headline numbers, so it can be pasted into a fresh session and run as it is. In Julia the plot needs the optional CairoMakie package (`using CairoMakie`); the numbers do not. All three print metafor's warning that one or more standardised mean differences are unusually large (absolute value above 2) and that standard errors may have been entered in place of standard deviations. The value that triggers it is study 3's (-2.32), the same study the diagnostics below flag. The warning is a prompt to check that study's inputs against the original report; nothing in the data set shows that standard errors were used, so the analysis below keeps the value as reported.

## Results

### Pooled result with and without study 3

| All nine studies | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate (standardised mean difference) | -0.537108 | -0.537108 | -0.537108 | 3.0e-15 | ok |
| Standard error | 0.308661 | 0.308661 | 0.308661 | 6.0e-15 | ok |
| p value | 0.0818378 | 0.0818378 | 0.0818378 | 3.8e-15 | ok |
| CI lower | -1.14207 | -1.14207 | -1.14207 | 1.8e-14 | ok |
| CI upper | 0.0678571 | 0.0678571 | 0.0678571 | 7.6e-15 | ok |
| tau^2 | 0.790843 | 0.790843 | 0.790843 | 3.0e-14 | ok |
| I^2 (%) | 95.4949 | 95.4949 | 95.4949 | 2.0e-13 | ok |
| Q (df = 8) | 123.729 | 123.729 | 123.729 | 3.1e-12 | ok |

| Study 3 left out | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Pooled estimate (standardised mean difference) | -0.281764 | -0.281764 | -0.281764 | 6.4e-15 | ok |
| Standard error | 0.216171 | 0.216171 | 0.216171 | 1.9e-15 | ok |
| p value | 0.192427 | 0.192427 | 0.192427 | 7.1e-15 | ok |
| CI lower | -0.705451 | -0.705451 | -0.705451 | 1.2e-14 | ok |
| CI upper | 0.141923 | 0.141923 | 0.141923 | 3.7e-15 | ok |
| tau^2 | 0.309668 | 0.309668 | 0.309668 | 7.2e-15 | ok |
| I^2 (%) | 89.3745 | 89.3745 | 89.3745 | 2.6e-13 | ok |
| Q (df = 7) | 37.1817 | 37.1817 | 37.1817 | 1.3e-12 | ok |

### Residuals and leverage (R values; the last row compares Python and Julia with R)

| Study | Raw residual | Standardised residual | Studentised residual | Leverage (hat value) | Weight (%) |
|---|---|---|---|---|---|
| 1 | 0.181939 | 0.216129 | 0.203143 | 0.118511 | 11.8511 |
| 2 | 0.189168 | 0.216985 | 0.205392 | 0.111389 | 11.1389 |
| 3 | -1.78046 | -2.06781 | -3.21003 | 0.113872 | 11.3872 |
| 4 | -1.35087 | -1.45992 | -1.56404 | 0.100132 | 10.0132 |
| 5 | 0.153144 | 0.161338 | 0.155271 | 0.095628 | 9.5628 |
| 6 | 0.709257 | 0.828715 | 0.808775 | 0.115097 | 11.5097 |
| 7 | 0.80916 | 0.930722 | 0.920082 | 0.111938 | 11.1938 |
| 8 | 0.112512 | 0.133486 | 0.126168 | 0.118247 | 11.8247 |
| 9 | 0.826664 | 0.966319 | 0.959669 | 0.115186 | 11.5186 |
| Largest difference from R (Python, Julia) | 6.8e-14 | 5.9e-14 | 1.4e-13 | 5.8e-16 | 4.4e-14 |

### Leave-one-out (R values)

| Study | Estimate without this study | Standard error | tau^2 | I^2 (%) | Q |
|---|---|---|---|---|---|
| 1 | -0.563638 | 0.351878 | 0.916237 | 95.1265 | 123.398 |
| 2 | -0.562994 | 0.349483 | 0.909693 | 96.2374 | 123.665 |
| 3 | -0.281764 | 0.216171 | 0.309668 | 89.3745 | 37.1817 |
| 4 | -0.386755 | 0.301167 | 0.669975 | 95.1987 | 109.812 |
| 5 | -0.555513 | 0.344378 | 0.896623 | 96.3945 | 123.726 |
| 6 | -0.630053 | 0.336249 | 0.833838 | 95.655 | 113.474 |
| 7 | -0.639509 | 0.331462 | 0.811429 | 95.7769 | 115.477 |
| 8 | -0.554404 | 0.352409 | 0.919472 | 95.2713 | 123.712 |
| 9 | -0.644914 | 0.330406 | 0.802734 | 95.4832 | 108.634 |
| Largest difference from R (Python, Julia) | 9.7e-15 | 7.0e-15 | 3.5e-14 | 2.7e-13 | 4.2e-12 |

### Case-deletion diagnostics (R values)

| Study | DFFITS | Cook's distance | DFBETAS (intercept) | Covariance ratio | Flagged (1 = yes) |
|---|---|---|---|---|---|
| 1 | 0.0799435 | 0.00738783 | 0.0802619 | 1.29963 | 0 |
| 2 | 0.0785826 | 0.00703331 | 0.0785752 | 1.282 | 0 |
| 3 | -1.26914 | 0.684364 | -1.25646 | 0.490488 | 1 |
| 4 | -0.521353 | 0.23728 | -0.525789 | 0.952026 | 0 |
| 5 | 0.0566924 | 0.00355528 | 0.0562443 | 1.24482 | 0 |
| 6 | 0.293595 | 0.090675 | 0.293815 | 1.18675 | 0 |
| 7 | 0.327816 | 0.110063 | 0.327828 | 1.15319 | 0 |
| 8 | 0.0520335 | 0.00313972 | 0.0522373 | 1.30356 | 0 |
| 9 | 0.346784 | 0.121988 | 0.346861 | 1.14586 | 0 |
| Largest difference from R (Python, Julia) | 5.9e-14 | 3.0e-14 | 6.0e-14 | 2.6e-14 | 0.0e+00 |

### Influence plot

R:

![Influence plot from R](influence-plot-r.png)

Python:

![Influence plot from Python](influence-plot-py.png)

Julia:

![Influence plot from Julia](influence-plot-jl.png)

## Compared with R

Across every number saved for this page (273 numbers, including ones not shown above; a quantity returned by two functions, such as the studentised residual from `rstudent` and from `influence`, is counted twice), the largest absolute difference from R is 4.2e-12 in the Python and Julia versions taken together. No value differs from R by more than 1e-6. The flagged study is the same in all three languages. All steps on this page exist in Python and Julia; nothing was left out. The three influence plots show the same points and cut-offs, but R draws with its base graphics, Python with matplotlib and Julia with CairoMakie, so fonts, sizes and axis ticks differ a little, and the Julia figure arranges the eight panels in three columns rather than two.

## How to read it

- **Residuals.** Study 3 has a studentised residual of -3.21, far outside the usual limits of plus and minus 1.96; every other study lies within about 1.6. Its raw residual is -1.78: it sits 1.8 standardised-mean-difference units below the fitted pooled estimate. If all nine studies fitted the model, the chance that at least one studentised residual falls beyond plus or minus 1.96 would be about 37% (1 - 0.95^9), so a single value just past 1.96 would not be remarkable. A value as far out as -3.21 in any of nine studies has a chance of only about 1.2% under the same normal approximation.
- **Leverage is not the problem.** The hat values are all close to 1/9 = 0.11 because the nine studies receive similar weights (9.6 to 11.9 percent). Study 3 is influential because it is poorly fitted, not because it is large.
- **Leave-one-out.** Without study 3 the pooled estimate moves from -0.54 to -0.28. Leaving out any other study moves it to between -0.64 and -0.39. The more striking change is in heterogeneity: tau^2 falls from 0.79 to 0.31 and Q from 124 to 37. Study 3 accounts for most of the disagreement between studies.
- **Cook's distance and DFBETAS.** Study 3 has Cook's distance 0.68 (the plot's cut-off is 0.45, the 50th percentile of a chi-squared distribution with one degree of freedom) and DFFITS -1.27 (cut-off about 1.06). The DFBETAS for the intercept is -1.26. Deleting the study moves the pooled estimate by 0.26 (from -0.54 to -0.28), which is 0.83 times the standard error of the full fit (0.31). DFBETAS is larger than that ratio because metafor divides the shift by a standard error computed with the smaller tau^2 of the fit without the study (about 0.20 here), so a DFBETAS above 1 does not mean the shift exceeds the standard error shown in the table. Study 4 is the next largest on each of these measures (studentised residual, DFFITS, Cook's distance and DFBETAS) but stays below the cut-offs.
- **Covariance ratio.** The ratio compares the variance of the pooled estimate without the study to the variance with it. A value of 0.49 for study 3 (below 1) means the estimate would be about twice as precise without it, because tau^2 falls so much. Study 4 is also just below 1 (0.95): without it the standard error is 0.301 against 0.309 for the full fit, so removing it makes the estimate slightly more precise. Every other study has a value above 1, so removing any of them makes the estimate less precise. Read it together with the drop in tau^2.
- **What to do.** Do not delete a study just because a diagnostic flags it. Look for a reason: a data entry error, a different population, outcome or scale, an unusually short follow-up. If there is a substantive reason, say so and report the model without it as the main or a sensitivity analysis. If there is none, keep the study in the main analysis and report the result without it beside it. Here the pooled estimate is -0.54 (95% CI -1.14 to 0.07, p = 0.08) with all nine studies and -0.28 (-0.71 to 0.14, p = 0.19) without study 3. The estimate is roughly halved, the interval still includes zero in both, tau^2 drops from 0.79 to 0.31 and I^2 from 95% to 89%; heterogeneity remains large. The conclusion (no clear effect, high heterogeneity) does not change, but the size of the effect and the amount of heterogeneity depend on one study, which the write-up should say.
- **Caution.** These diagnostics assume the random-effects model is right and look at one study at a time. Two outliers can mask each other, and with only nine studies the cut-offs are rough guides. The flag marks a study to look at, not one to remove.

