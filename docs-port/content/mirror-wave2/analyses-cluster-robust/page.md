# Cluster-robust inference for dependent effect sizes

## Description

When a study contributes several effect sizes computed from the same people, their sampling errors are correlated, but the size of that correlation is almost never reported.
A common way through has two parts. First fit a *working model* that describes the dependence as well as one can: a guessed correlation between sampling errors (built with `vcalc`)
and random effects for studies and for effect sizes within studies (`rma.mv`). Then replace the model-based standard errors with *cluster-robust* ones (`robust`), which stay valid
even when the working model is wrong, as long as the studies are independent of each other. With few studies the robust standard errors need a small-sample correction;
the `clubSandwich = TRUE` option gives the bias-reduced "CR2" estimator with Satterthwaite degrees of freedom (Pustejovsky and Tipton, 2022).

This page uses `dat.tannersmith2016` from the metadat companion packages: 113 correlations (on the Fisher z scale) between school motivation or attitudes and later delinquent behaviour,
from 17 longitudinal studies that contribute 2 to 12 correlations each. The data set is meant for teaching, not as a current review of the topic.
Everything is run in R metafor 5.3-4 (with the R package clubSandwich 0.7.0 for the CR2 step), metafor for Python and metafor for Julia. In Python and Julia the CR2 computations are built in, so no extra package is needed.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data, give every effect size its own id and centre age at 14 years.
2. Build the sampling covariance matrix with `vcalc`, assuming a correlation of 0.6 between sampling errors from the same study.
3. Fit the working model with `rma.mv`: random effects for studies and for effect sizes within studies.
4. Apply `robust` three ways: CR0 (`adjust = FALSE`), CR1 (the default) and CR2 (`clubSandwich = TRUE`).
5. Fit a deliberately wrong working model (all estimates independent) and see what the robust step does to it.
6. Add moderators (sex composition of the sample, age), then test and predict from the robust fits with `anova` and `predict`.
7. Repeat the main fit with assumed correlations of 0.4 and 0.8.
8. Draw the estimate and interval from each approach.

### R

```r
# Cluster-robust inference for dependent effect sizes (113 correlations from 17 studies: school motivation and later delinquency)
library(metafor)
library(clubSandwich)   # needed by robust(..., clubSandwich = TRUE)

dat <- dat.tannersmith2016          # columns: studyid, yi, vi, sei, aget1, aget2, propmale, sexmix
dat$esid <- seq_len(nrow(dat))      # one id per effect size
dat$age  <- dat$aget1 - 14          # age at the first measurement, centred at 14 years

# Working model: sampling errors within a study correlate 0.6, plus random effects for studies and effect sizes
V   <- vcalc(vi, cluster = studyid, obs = esid, data = dat, rho = 0.6)
res <- rma.mv(yi, V, random = ~ 1 | studyid/esid, data = dat)
res

# Three cluster-robust versions of the same fit
rob_cr0 <- robust(res, cluster = studyid, adjust = FALSE)        # plain sandwich
rob_cr1 <- robust(res, cluster = studyid)                        # small-sample factor n/(n-p), t with n-p df
rob_cr2 <- robust(res, cluster = studyid, clubSandwich = TRUE)   # bias-reduced, Satterthwaite df
rob_cr2

# A deliberately wrong working model (all 113 estimates independent), then repaired by the robust step
naive     <- rma(yi, vi, data = dat)
naive_cr2 <- robust(naive, cluster = studyid, clubSandwich = TRUE)

# Meta-regression: sex composition of the sample and age
resm     <- rma.mv(yi, V, mods = ~ sexmix + age, random = ~ 1 | studyid/esid, data = dat)
resm_cr1 <- robust(resm, cluster = studyid)
resm_cr2 <- robust(resm, cluster = studyid, clubSandwich = TRUE)
resm_cr2

# Robust test of the two sexmix coefficients, and predicted averages for the three groups at age 14
wald_cr1 <- anova(resm_cr1, btt = 2:3)
newmods  <- rbind(female = c(0, 0, 0), male = c(1, 0, 0), mixed = c(0, 1, 0))
pred_cr1 <- predict(resm_cr1, newmods = newmods)
wald_cr1
pred_cr1

# The same three steps from the CR2 fit (the three languages differ here, see the results)
wald_cr2 <- anova(resm_cr2, btt = 2:3)
con_cr2  <- anova(resm_cr2, X = rbind(c(0, 1, -1, 0)))   # male minus mixed
pred_cr2 <- predict(resm_cr2, newmods = newmods)

# How much does the assumed correlation matter?
sens <- lapply(c(0.4, 0.6, 0.8), function(rho) {
  Vr <- vcalc(vi, cluster = studyid, obs = esid, data = dat, rho = rho)
  robust(rma.mv(yi, Vr, random = ~ 1 | studyid/esid, data = dat), cluster = studyid, clubSandwich = TRUE)
})

# Figure: the average correlation (z scale) with its 95% interval under each approach
fits <- list("Independence model, model-based" = naive, "Independence model, CR2" = naive_cr2,
             "Multilevel model, model-based" = res, "Multilevel model, CR0" = rob_cr0,
             "Multilevel model, CR1" = rob_cr1, "Multilevel model, CR2" = rob_cr2)
est <- sapply(fits, function(f) coef(f)); lb <- sapply(fits, function(f) f$ci.lb); ub <- sapply(fits, function(f) f$ci.ub)
png("intervals_R.png", width = 1500, height = 800, res = 200)
par(mar = c(4, 14, 1, 1))
ypos <- rev(seq_along(fits))
plot(est, ypos, xlim = range(lb, ub), pch = 19, yaxt = "n", ylab = "", xlab = "Average effect (Fisher z) with 95% interval")
segments(lb, ypos, ub, ypos, lwd = 2)
axis(2, at = ypos, labels = names(fits), las = 1, cex.axis = 0.8)
abline(v = coef(res), lty = 3)
dev.off()
```

### Python

```python
# Cluster-robust inference for dependent effect sizes (113 correlations from 17 studies: school motivation and later delinquency)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

dat = mf.load_dataset("dat.tannersmith2016")   # columns: studyid, yi, vi, sei, aget1, aget2, propmale, sexmix
dat = dat.assign(esid=np.arange(1, len(dat) + 1),   # one id per effect size
                 age=dat["aget1"] - 14)             # age at the first measurement, centred at 14 years

# Working model: sampling errors within a study correlate 0.6, plus random effects for studies and effect sizes
V = mf.vcalc(dat["vi"], dat["studyid"], obs=dat["esid"], rho=0.6)
res = mf.rma_mv(dat["yi"], V, random="~ 1 | studyid/esid", data=dat)
print(res)

# Three cluster-robust versions of the same fit
rob_cr0 = mf.robust(res, cluster="studyid", adjust=False)        # plain sandwich
rob_cr1 = mf.robust(res, cluster="studyid")                      # small-sample factor n/(n-p), t with n-p df
rob_cr2 = mf.robust(res, cluster="studyid", clubSandwich=True)   # bias-reduced, Satterthwaite df
print(rob_cr2)

# A deliberately wrong working model (all 113 estimates independent), then repaired by the robust step
naive = mf.rma(dat["yi"], dat["vi"])
naive_cr2 = mf.robust(naive, cluster=dat["studyid"], clubSandwich=True)

# Meta-regression: sex composition of the sample and age
resm = mf.rma_mv(dat["yi"], V, mods="~ sexmix + age", random="~ 1 | studyid/esid", data=dat)
resm_cr1 = mf.robust(resm, cluster="studyid")
resm_cr2 = mf.robust(resm, cluster="studyid", clubSandwich=True)
print(resm_cr2)

# Robust test of the two sexmix coefficients, and predicted averages for the three groups at age 14
wald_cr1 = mf.anova(resm_cr1, btt=[2, 3])
newmods = pd.DataFrame({"male": [0, 1, 0], "mixed": [0, 0, 1], "age": [0, 0, 0]}, index=["female", "male", "mixed"])
pred_cr1 = mf.predict(resm_cr1, newmods=newmods.to_numpy())
print(wald_cr1)
print(pred_cr1)

# The same three steps from the CR2 fit (the three languages differ here, see the results)
wald_cr2 = mf.anova(resm_cr2, btt=[2, 3])
con_cr2 = mf.anova(resm_cr2, X=[[0, 1, -1, 0]])   # male minus mixed
pred_cr2 = mf.predict(resm_cr2, newmods=newmods.to_numpy())

# How much does the assumed correlation matter?
sens = []
for rho in (0.4, 0.6, 0.8):
    Vr = mf.vcalc(dat["vi"], dat["studyid"], obs=dat["esid"], rho=rho)
    sens.append(mf.robust(mf.rma_mv(dat["yi"], Vr, random="~ 1 | studyid/esid", data=dat), cluster="studyid", clubSandwich=True))

# Figure: the average correlation (z scale) with its 95% interval under each approach
fits = {"Independence model, model-based": naive, "Independence model, CR2": naive_cr2,
        "Multilevel model, model-based": res, "Multilevel model, CR0": rob_cr0,
        "Multilevel model, CR1": rob_cr1, "Multilevel model, CR2": rob_cr2}
tab = pd.DataFrame({"est": [float(np.ravel(f.beta)[0]) for f in fits.values()],
                    "lb": [float(np.ravel(f.ci_lb)[0]) for f in fits.values()],
                    "ub": [float(np.ravel(f.ci_ub)[0]) for f in fits.values()]}, index=list(fits))
fig, ax = plt.subplots(figsize=(7.5, 4))
ypos = np.arange(len(tab))[::-1]
ax.hlines(ypos, tab["lb"], tab["ub"], color="black", lw=2)
ax.plot(tab["est"], ypos, "o", color="black")
ax.axvline(tab.loc["Multilevel model, model-based", "est"], ls=":", color="grey")
ax.set_yticks(ypos, tab.index)
ax.set_xlabel("Average effect (Fisher z) with 95% interval")
fig.savefig("intervals_Python.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

### Julia

```julia
# Cluster-robust inference for dependent effect sizes (113 correlations from 17 studies: school motivation and later delinquency)
using Metafor, DataFrames, CairoMakie

dat = load_dataset("dat.tannersmith2016")   # columns: studyid, yi, vi, sei, aget1, aget2, propmale, sexmix
dat.esid = 1:size(dat, 1)                   # one id per effect size
dat.age = dat.aget1 .- 14                   # age at the first measurement, centred at 14 years

# Working model: sampling errors within a study correlate 0.6, plus random effects for studies and effect sizes
V = vcalc(dat.vi; cluster = dat.studyid, obs = dat.esid, rho = 0.6)
res = rma_mv(dat.yi, V; random = "~ 1 | studyid/esid", data = dat)
res

# Three cluster-robust versions of the same fit
rob_cr0 = robust(res; cluster = dat.studyid, adjust = false)        # plain sandwich
rob_cr1 = robust(res; cluster = dat.studyid)                        # small-sample factor n/(n-p), t with n-p df
rob_cr2 = robust(res; cluster = dat.studyid, clubSandwich = true)   # bias-reduced, Satterthwaite df
rob_cr2

# A deliberately wrong working model (all 113 estimates independent), then repaired by the robust step
naive = rma(dat.yi, dat.vi)
naive_cr2 = robust(naive; cluster = dat.studyid, clubSandwich = true)

# Meta-regression: sex composition of the sample and age
resm = rma_mv(dat.yi, V; mods = "~ sexmix + age", random = "~ 1 | studyid/esid", data = dat)
resm_cr1 = robust(resm; cluster = dat.studyid)
resm_cr2 = robust(resm; cluster = dat.studyid, clubSandwich = true)
resm_cr2

# Robust test of the two sexmix coefficients, and predicted averages for the three groups at age 14
wald_cr1 = anova(resm_cr1; btt = 2:3)
newmods = [0 0 0;    # female
           1 0 0;    # male
           0 1 0]    # mixed
pred_cr1 = predict(resm_cr1; newmods = newmods)
wald_cr1
pred_cr1

# From the CR2 fit only predict() runs in Julia; anova() of a CR2 fit is not available yet (see the results)
pred_cr2 = predict(resm_cr2; newmods = newmods)

# How much does the assumed correlation matter?
sens = map((0.4, 0.6, 0.8)) do rho
    Vr = vcalc(dat.vi; cluster = dat.studyid, obs = dat.esid, rho = rho)
    robust(rma_mv(dat.yi, Vr; random = "~ 1 | studyid/esid", data = dat); cluster = dat.studyid, clubSandwich = true)
end

# Figure: the average correlation (z scale) with its 95% interval under each approach
fits = ["Independence model, model-based" => naive, "Independence model, CR2" => naive_cr2,
        "Multilevel model, model-based" => res, "Multilevel model, CR0" => rob_cr0,
        "Multilevel model, CR1" => rob_cr1, "Multilevel model, CR2" => rob_cr2]
tab = DataFrame(label = first.(fits), est = [first(f.beta) for (_, f) in fits],
                lb = [first(f.ci_lb) for (_, f) in fits], ub = [first(f.ci_ub) for (_, f) in fits])
ypos = reverse(1:size(tab, 1))
fig = Figure(size = (750, 400))
ax = Axis(fig[1, 1]; yticks = (ypos, tab.label), xlabel = "Average effect (Fisher z) with 95% interval")
rangebars!(ax, ypos, tab.lb, tab.ub; direction = :x, color = :black, linewidth = 2)
scatter!(ax, tab.est, ypos; color = :black)
vlines!(ax, [first(res.beta)]; linestyle = :dot, color = :grey)
save("intervals_Julia.png", fig; px_per_unit = 2)
```

The scripts that produced the saved results (`cluster-robust.R`, `cluster-robust.py`, `cluster-robust.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.
The cluster variable can be given as a column name of the data (`cluster="studyid"`, Python) or as the column itself.

## Results

The working model puts the average correlation at 0.1025 on the z scale (model-based standard error 0.0237), with variance 0.0046 between studies and 0.0061 within studies.
The CR2 standard error is 0.0237, almost the same, and the test uses a t distribution with 15.28 degrees of freedom instead of a normal distribution, so the interval is a little wider: 0.0520 to 0.1529.

### Working model (multilevel, rho = 0.6), model-based inference

| Working model (multilevel, rho = 0.6), model-based inference | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | 0.102453 | 0.102453 | 0.102453 | 1.1e-12 | ok |
| Standard error | 0.0237439 | 0.0237439 | 0.0237439 | 1.1e-12 | ok |
| Test statistic (z or t) | 4.31492 | 4.31492 | 4.31492 | 2.5e-10 | ok |
| p value | 1.5966e-05 | 1.5966e-05 | 1.5966e-05 | 1.8e-14 | ok |
| CI lower | 0.0559158 | 0.0559158 | 0.0559158 | 3.3e-12 | ok |
| CI upper | 0.14899 | 0.14899 | 0.14899 | 1.1e-12 | ok |
| Variance between studies (sigma^2.1) | 0.0045719 | 0.0045719 | 0.0045719 | 1.2e-12 | ok |
| Variance within studies (sigma^2.2) | 0.00607199 | 0.00607199 | 0.00607199 | 1.5e-12 | ok |
| Q statistic (112 df) | 469.151 | 469.151 | 469.151 | 5.1e-13 | ok |
| REML log-likelihood | 94.0894 | 94.0894 | 94.0894 | 1.4e-13 | ok |

### Cluster-robust inference for the average effect

| Cluster-robust inference for the average effect | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| CR0: standard error | 0.0230026 | 0.0230026 | 0.0230026 | 5.9e-13 | ok |
| CR0: t value | 4.45396 | 4.45396 | 4.45396 | 1.6e-10 | ok |
| CR0: degrees of freedom | 16 | 16 | 16 | 0 | ok |
| CR0: p value | 0.000399884 | 0.000399884 | 0.000399884 | 1.3e-13 | ok |
| CR0: CI lower | 0.0536895 | 0.0536895 | 0.0536895 | 2.3e-12 | ok |
| CR0: CI upper | 0.151216 | 0.151216 | 0.151216 | 1.9e-13 | ok |
| CR1: standard error | 0.0237106 | 0.0237106 | 0.0237106 | 6.1e-13 | ok |
| CR1: t value | 4.32098 | 4.32098 | 4.32098 | 1.6e-10 | ok |
| CR1: degrees of freedom | 16 | 16 | 16 | 0 | ok |
| CR1: p value | 0.000527112 | 0.000527112 | 0.000527112 | 1.7e-13 | ok |
| CR1: CI lower | 0.0521887 | 0.0521887 | 0.0521887 | 2.4e-12 | ok |
| CR1: CI upper | 0.152717 | 0.152717 | 0.152717 | 2.3e-13 | ok |
| CR2: standard error | 0.0237248 | 0.0237248 | 0.0237248 | 6.2e-13 | ok |
| CR2: t value | 4.31838 | 4.31838 | 4.31838 | 1.6e-10 | ok |
| CR2: degrees of freedom | 15.2757 | 15.2757 | 15.2757 | 2.1e-10 | ok |
| CR2: p value | 0.000585365 | 0.000585365 | 0.000585365 | 1.7e-13 | ok |
| CR2: CI lower | 0.0519639 | 0.0519639 | 0.0519639 | 2.3e-12 | ok |
| CR2: CI upper | 0.152942 | 0.152942 | 0.152942 | 2.0e-13 | ok |
| CR2: prediction interval, lower | -0.122833 | -0.122833 | -0.122833 | 2.6e-12 | ok |
| CR2: prediction interval, upper | 0.327738 | 0.327738 | 0.327738 | 3.7e-12 | ok |

CR0 is the plain sandwich estimator, CR1 multiplies it by n / (n - p) with n = 17 studies, and both use a t distribution with n - p degrees of freedom. CR2 adjusts each study's residuals before forming the sandwich and estimates the degrees of freedom from the data.

### Independence working model, before and after the robust step

| Independence working model, before and after the robust step | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Model-based: estimate | 0.115634 | 0.115634 | 0.115634 | 2.8e-16 | ok |
| Model-based: standard error | 0.0108972 | 0.0108972 | 0.0108972 | 3.1e-17 | ok |
| Model-based: test statistic (z or t) | 10.6114 | 10.6114 | 10.6114 | 3.7e-14 | ok |
| Model-based: p value | 2.63732e-26 | 2.63732e-26 | 2.63732e-26 | 1.7e-39 | ok |
| Model-based: CI lower | 0.0942762 | 0.0942762 | 0.0942762 | 6.9e-17 | ok |
| Model-based: CI upper | 0.136992 | 0.136992 | 0.136992 | 4.4e-16 | ok |
| Model-based: tau^2 | 0.00758993 | 0.00758993 | 0.00758993 | 1.1e-17 | ok |
| CR2: standard error | 0.0169815 | 0.0169815 | 0.0169815 | 4.9e-17 | ok |
| CR2: t value | 6.80943 | 6.80943 | 6.80943 | 6.2e-15 | ok |
| CR2: degrees of freedom | 11.3633 | 11.3633 | 11.3633 | 2.7e-14 | ok |
| CR2: p value | 2.47652e-05 | 2.47652e-05 | 2.47652e-05 | 1.2e-19 | ok |
| CR2: CI lower | 0.0784035 | 0.0784035 | 0.0784035 | 1.1e-13 | ok |
| CR2: CI upper | 0.152865 | 0.152865 | 0.152865 | 1.1e-13 | ok |

![Average effect and 95% interval under each approach, R](intervals_R.png)

![Average effect and 95% interval under each approach, Python](intervals_Python.png)

![Average effect and 95% interval under each approach, Julia](intervals_Julia.png)

Each figure is drawn with the plotting tools of that language (base graphics, matplotlib, Makie) from the fitted objects. The dotted line marks the estimate of the multilevel working model.

### Meta-regression with CR2 standard errors and Satterthwaite degrees of freedom

| Meta-regression with CR2 standard errors and Satterthwaite degrees of freedom | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| intercept (female samples, age 14): estimate | 0.109425 | 0.109425 | 0.109425 | 6.6e-13 | ok |
| intercept (female samples, age 14): model-based standard error | 0.0533576 | 0.0533576 | 0.0533576 | 4.3e-12 | ok |
| intercept (female samples, age 14): CR2 standard error | 0.0691797 | 0.0691797 | 0.0691797 | 1.8e-12 | ok |
| intercept (female samples, age 14): degrees of freedom | 2.97055 | 2.97055 | 2.97055 | 2.8e-11 | ok |
| intercept (female samples, age 14): p value | 0.212741 | 0.212741 | 0.212741 | 1.2e-11 | ok |
| intercept (female samples, age 14): CI lower | -0.111976 | -0.111976 | -0.111976 | 7.6e-12 | ok |
| intercept (female samples, age 14): CI upper | 0.330825 | 0.330825 | 0.330825 | 6.3e-12 | ok |
| male samples: estimate | -0.0177462 | -0.0177462 | -0.0177462 | 8.6e-13 | ok |
| male samples: model-based standard error | 0.0673795 | 0.0673795 | 0.0673795 | 5.6e-12 | ok |
| male samples: CR2 standard error | 0.0824371 | 0.0824371 | 0.0824371 | 1.4e-12 | ok |
| male samples: degrees of freedom | 6.19929 | 6.19929 | 6.19929 | 9.8e-11 | ok |
| male samples: p value | 0.836465 | 0.836465 | 0.836465 | 1.0e-11 | ok |
| male samples: CI lower | -0.217901 | -0.217901 | -0.217901 | 3.7e-12 | ok |
| male samples: CI upper | 0.182409 | 0.182409 | 0.182409 | 4.7e-12 | ok |
| mixed samples: estimate | 0.000669275 | 0.000669275 | 0.000669275 | 1.3e-12 | ok |
| mixed samples: model-based standard error | 0.0678485 | 0.0678485 | 0.0678485 | 5.3e-12 | ok |
| mixed samples: CR2 standard error | 0.0733483 | 0.0733483 | 0.0733483 | 1.6e-12 | ok |
| mixed samples: degrees of freedom | 6.37257 | 6.37257 | 6.37257 | 2.8e-11 | ok |
| mixed samples: p value | 0.992999 | 0.992999 | 0.992999 | 1.3e-11 | ok |
| mixed samples: CI lower | -0.176294 | -0.176294 | -0.176294 | 2.8e-12 | ok |
| mixed samples: CI upper | 0.177633 | 0.177633 | 0.177633 | 5.2e-12 | ok |
| age (per year): estimate | -0.00549023 | -0.00549023 | -0.00549023 | 3.0e-13 | ok |
| age (per year): model-based standard error | 0.0107009 | 0.0107009 | 0.0107009 | 5.3e-13 | ok |
| age (per year): CR2 standard error | 0.0212506 | 0.0212506 | 0.0212506 | 7.9e-13 | ok |
| age (per year): degrees of freedom | 5.1004 | 5.1004 | 5.1004 | 9.7e-11 | ok |
| age (per year): p value | 0.806235 | 0.806235 | 0.806235 | 1.2e-11 | ok |
| age (per year): CI lower | -0.0597949 | -0.0597949 | -0.0597949 | 2.1e-12 | ok |
| age (per year): CI upper | 0.0488144 | 0.0488144 | 0.0488144 | 2.5e-12 | ok |
| Omnibus test of all three moderators: F | 0.0452121 | 0.0452121 | 0.0452121 | 3.5e-12 | ok |
| Omnibus test: denominator df | 6.38125 | 6.38125 | 6.38125 | 7.3e-11 | ok |
| Omnibus test: p value | 0.986068 | 0.986068 | 0.986068 | 1.6e-12 | ok |

### CR1 version: coefficients, test of the sex composition, predicted averages

| CR1 version: coefficients, test of the sex composition, predicted averages | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| intercept (female samples, age 14): CR1 standard error | 0.0666119 | 0.0666119 | 0.0666119 | 1.5e-12 | ok |
| intercept (female samples, age 14): p value (13 df) | 0.124396 | 0.124396 | 0.124396 | 9.7e-12 | ok |
| male samples: CR1 standard error | 0.081704 | 0.081704 | 0.081704 | 1.1e-12 | ok |
| male samples: p value (13 df) | 0.831423 | 0.831423 | 0.831423 | 9.9e-12 | ok |
| mixed samples: CR1 standard error | 0.0709745 | 0.0709745 | 0.0709745 | 1.3e-12 | ok |
| mixed samples: p value (13 df) | 0.992619 | 0.992619 | 0.992619 | 1.4e-11 | ok |
| age (per year): CR1 standard error | 0.021026 | 0.021026 | 0.021026 | 8.7e-13 | ok |
| age (per year): p value (13 df) | 0.798093 | 0.798093 | 0.798093 | 1.4e-11 | ok |
| Test of the two sex composition coefficients: F | 0.0601535 | 0.0601535 | 0.0601535 | 4.9e-12 | ok |
| Test: denominator df | 13 | 13 | 13 | 0 | ok |
| Test: p value | 0.941881 | 0.941881 | 0.941881 | 4.6e-12 | ok |
| Predicted average, female | 0.109425 | 0.109425 | 0.109425 | 6.6e-13 | ok |
| Predicted average, female: standard error | 0.0666119 | 0.0666119 | 0.0666119 | 1.5e-12 | ok |
| Predicted average, female: CI lower | -0.0344814 | -0.0344814 | -0.0344814 | 4.0e-12 | ok |
| Predicted average, female: CI upper | 0.253331 | 0.253331 | 0.253331 | 2.7e-12 | ok |
| Predicted average, male | 0.0916786 | 0.0916786 | 0.0916786 | 6.0e-13 | ok |
| Predicted average, male: standard error | 0.0477234 | 0.0477234 | 0.0477234 | 5.7e-13 | ok |
| Predicted average, male: CI lower | -0.0114214 | -0.0114214 | -0.0114214 | 1.4e-12 | ok |
| Predicted average, male: CI upper | 0.194779 | 0.194779 | 0.194779 | 9.4e-13 | ok |
| Predicted average, mixed | 0.110094 | 0.110094 | 0.110094 | 6.1e-13 | ok |
| Predicted average, mixed: standard error | 0.0244031 | 0.0244031 | 0.0244031 | 4.2e-13 | ok |
| Predicted average, mixed: CI lower | 0.0573745 | 0.0573745 | 0.0573745 | 1.5e-12 | ok |
| Predicted average, mixed: CI upper | 0.162814 | 0.162814 | 0.162814 | 2.5e-13 | ok |

The predicted averages are for samples of girls only, boys only and mixed samples at age 14 (the rows of `newmods` are the two dummy variables and centred age).

### Sensitivity to the assumed correlation (CR2)

| Sensitivity to the assumed correlation (CR2) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| rho = 0.4: estimate | 0.102577 | 0.102577 | 0.102577 | 2.8e-12 | ok |
| rho = 0.4: CR2 standard error | 0.0232864 | 0.0232864 | 0.0232864 | 1.5e-12 | ok |
| rho = 0.4: degrees of freedom | 15.5642 | 15.5642 | 15.5642 | 1.8e-09 | ok |
| rho = 0.4: variance between studies | 0.0053138 | 0.0053138 | 0.0053138 | 1.6e-11 | ok |
| rho = 0.4: variance within studies | 0.00490368 | 0.00490368 | 0.00490368 | 3.9e-12 | ok |
| rho = 0.6: estimate | 0.102453 | 0.102453 | 0.102453 | 1.1e-12 | ok |
| rho = 0.6: CR2 standard error | 0.0237248 | 0.0237248 | 0.0237248 | 6.2e-13 | ok |
| rho = 0.6: degrees of freedom | 15.2757 | 15.2757 | 15.2757 | 2.1e-10 | ok |
| rho = 0.6: variance between studies | 0.0045719 | 0.0045719 | 0.0045719 | 1.2e-12 | ok |
| rho = 0.6: variance within studies | 0.00607199 | 0.00607199 | 0.00607199 | 1.5e-12 | ok |
| rho = 0.8: estimate | 0.102299 | 0.102299 | 0.102299 | 6.5e-13 | ok |
| rho = 0.8: CR2 standard error | 0.0240849 | 0.0240849 | 0.0240849 | 8.8e-13 | ok |
| rho = 0.8: degrees of freedom | 14.8788 | 14.8788 | 14.8788 | 1.5e-08 | ok |
| rho = 0.8: variance between studies | 0.00380959 | 0.00380959 | 0.00380959 | 5.0e-11 | ok |
| rho = 0.8: variance within studies | 0.00731596 | 0.00731596 | 0.00731596 | 3.4e-12 | ok |

### Follow-up steps on the CR2 fit, where the three languages differ

| Follow-up steps on the CR2 fit, where the three languages differ | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Test of the two sex composition coefficients: F | 0.0569299 | 0.0643266 | not available | 7.4e-03 | DIFFERENCE over 1e-6 (not available in Julia) |
| Test: denominator df | 7.69668 | 6.38125 | not available | 1.3e+00 | DIFFERENCE over 1e-6 (not available in Julia) |
| Test: p value | 0.945054 | 0.938299 | not available | 6.8e-03 | DIFFERENCE over 1e-6 (not available in Julia) |
| Contrast male minus mixed: estimate | -0.0184155 | -0.0184155 | not available | 4.1e-13 | ok (not available in Julia) |
| Contrast: standard error | 0.0518705 | 0.0518705 | not available | 6.3e-13 | ok (not available in Julia) |
| Contrast: degrees of freedom | 10.3446 | 6.19929 | not available | 4.1e+00 | DIFFERENCE over 1e-6 (not available in Julia) |
| Contrast: p value | 0.7297 | 0.734336 | not available | 4.6e-03 | DIFFERENCE over 1e-6 (not available in Julia) |
| Predicted average, female | 0.109425 | 0.109425 | 0.109425 | 6.6e-13 | ok |
| Predicted average, female: standard error | 0.0691797 | 0.0691797 | 0.0691797 | 1.8e-12 | ok |
| Predicted average, female: CI lower | -0.111976 | -0.111976 | -0.111976 | 7.6e-12 | ok |
| Predicted average, female: CI upper | 0.330825 | 0.330825 | 0.330825 | 6.3e-12 | ok |
| Predicted average, male | 0.0916786 | 0.0916786 | 0.0916786 | 6.0e-13 | ok |
| Predicted average, male: standard error | 0.0458771 | 0.0458771 | 0.0458771 | 4.8e-13 | ok |
| Predicted average, male: CI lower | -0.0272982 | -0.055145 | -0.055145 | 2.8e-02 | DIFFERENCE over 1e-6 |
| Predicted average, male: CI upper | 0.210655 | 0.238502 | 0.238502 | 2.8e-02 | DIFFERENCE over 1e-6 |
| Predicted average, mixed | 0.110094 | 0.110094 | 0.110094 | 6.1e-13 | ok |
| Predicted average, mixed: standard error | 0.023467 | 0.023467 | 0.023467 | 4.0e-13 | ok |
| Predicted average, mixed: CI lower | 0.0522663 | 0.034991 | 0.034991 | 1.7e-02 | DIFFERENCE over 1e-6 |
| Predicted average, mixed: CI upper | 0.167922 | 0.185197 | 0.185197 | 1.7e-02 | DIFFERENCE over 1e-6 |

In R, `anova` and `predict` on a CR2 fit ask clubSandwich for a new Satterthwaite approximation for every test, contrast and predicted value. Python reuses degrees of freedom that are already stored in the fit
(on this data set: for `btt` the omnibus df of the whole fit, for the contrast in `X` the df of the second coefficient, and for `newmods` the df of the intercept, one t quantile used for every row), so its statistic for the two-coefficient test, its degrees of freedom and therefore its p values and interval limits differ from R.
Julia does the same as Python in `predict` and stops with an error in `anova`: with `btt` it fails while converting the non-integer degrees of freedom to a whole number, and with `X` it says that a non-integer denominator df is not available.
Estimates and standard errors agree everywhere; only the reference distribution differs. Until this is aligned, use the R values of this table, or the CR1 versions above, which agree in all three languages.

## Compared with R

Leaving the last table aside, the tables set the R 5.3-4 value beside the Python and Julia value for 112 quantities. The largest absolute difference from R in any of them is 1.5e-08;
no quantity differs by more than 1e-6, the tolerance of the check column. The last table has 19 quantities, of which 9 differ from R by more than 1e-6 in Python or Julia
(largest difference 4.1e+00) and 7 are not available in Julia; the reason is given under the table.

## How to read it

- **The working model was reasonable here.** Model-based and robust standard errors of the average are nearly equal (0.0237 against 0.0237). When they are far apart, the working model is missing something.
- **The robust step repairs a wrong model, at a price.** Treating all 113 correlations as independent gives a standard error of 0.0109, too small because it counts dependent estimates as separate evidence. Its CR2 version is 0.0170 with only 11.4 degrees of freedom. The estimate itself (0.1156) still comes from the poorer weights, so a good working model plus the robust step is better than the robust step alone.
- **Degrees of freedom tell you how much to trust a coefficient.** In the meta-regression the Satterthwaite degrees of freedom run from 3.0 to 6.4, far below the 13 that CR1 assumes for every coefficient. Values under about 4 mean the test cannot be relied on; the intercept (3.0), which rests on the few all-female samples, is in that zone.
- **No moderator effect is visible.** Neither sex composition nor age is related to the size of the correlation (omnibus F = 0.045, p = 0.99).
- **The guessed correlation hardly matters.** With rho of 0.4, 0.6 and 0.8 the estimate moves from 0.1026 to 0.1023 and the CR2 standard error from 0.0233 to 0.0241. The within-study variance absorbs most of the change. This is the point of the two-part approach: the guess shapes the weights, and the robust step protects the inference.
- **Studies must be the independent units.** The cluster variable should be the highest level at which dependence can arise. With fewer than about ten clusters even CR2 becomes unreliable.

## Not yet available

Tested in all three languages on this data set:

- `robust(..., clubSandwich = TRUE)` itself works in R, Python and Julia and agrees to 2.1e-10 (coefficients, standard errors, Satterthwaite degrees of freedom, omnibus test).
- Julia: `anova` on a CR2 fit (with `btt` or with `X`) stops with an error. `anova` on a CR0 or CR1 fit works.
- Python: `anova` on a CR2 fit runs but does not recompute the Satterthwaite approximation for the chosen coefficients or contrast, so it differs from R (table above).
- Python and Julia: `predict` with `newmods` on a CR2 fit reuses the degrees of freedom of the intercept (2.97) for every row of `newmods`, with the same t quantile in all rows, instead of computing new ones for each predicted value. Interval limits therefore differ from R in the rows whose R degrees of freedom differ from the intercept's. That the rows differ because of this reuse was read off the stored limits, not tested by changing the code.

## Credit

Inspired by the worked analyses of the metafor project (https://www.metafor-project.org/doku.php/analyses) and its documentation of cluster-robust inference (https://wviechtb.github.io/metafor/reference/robust.html); see the original for the R version.
References: Tanner-Smith, E. E., Tipton, E., and Polanin, J. R. (2016). Handling complex meta-analytic data structures using robust variance estimates: A tutorial in R. Journal of Developmental and Life-Course Criminology, 2, 85-112.
Pustejovsky, J. E., and Tipton, E. (2022). Meta-analysis with robust variance estimation: Expanding the range of working models. Prevention Science, 23, 425-438.
