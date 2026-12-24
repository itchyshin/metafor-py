# Selection models: step functions and smooth weight functions

## Description

A meta-analysis can only use the studies that were written up and found. If studies with significant results are more likely to be published, the mean
of the published effects overstates the true mean. A selection model describes this process directly. It combines the usual random-effects model with a
weight function `w(p)` that gives the relative chance that a study with one-sided p value `p` ends up in the data. The model is fitted by maximum
likelihood, and it returns a mean effect and a heterogeneity variance adjusted for the estimated selection, together with a test of whether any selection is needed at all.

Two families of weight functions are common:

- **Step functions** (Hedges, 1992; Vevea and Hedges, 1995). The p value scale is cut into intervals and each interval has its own weight. The first interval is the reference (weight 1).
  With one cutpoint at 0.025 this is the "three-parameter selection model": mean, heterogeneity variance, and one weight for the non-significant studies.
- **Smooth functions**. The weight changes gradually with `p`. One parameter `delta` sets how fast: half-normal, negative exponential, logistic and power functions (Preston et al., 2004),
  and the two-parameter beta function (Citkowicz and Vevea, 2017). `delta = 0` (or both beta parameters equal to 1) means no selection.

In metafor all of them are fitted by `selmodel`, which takes a model fitted by `rma`. This page fits them to two data sets from the metadat companion packages, in R metafor 5.3-4,
metafor for Python and metafor for Julia:

- `dat.lehmann2018`: 81 standardized mean differences from experiments on whether the colour red makes a person look more attractive (Lehmann et al., 2018);
  25 of them have a one-sided p value of 0.025 or less.
- `dat.baskerville2012`: 23 trials of practice facilitation in primary care (Baskerville et al., 2012), too few to estimate a weight function well, so the weights are fixed in advance as a sensitivity analysis (Vevea and Woods, 2005).

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Fit the random-effects model by maximum likelihood (`method = "ML"`). Selection models are compared with this model by likelihood ratio tests, so it has to be an ML fit.
2. Fit step functions with one, two and three cutpoints (`type = "stepfun"`, `steps = ...`). Test the second cutpoint with `anova`. With `decreasing = TRUE` the weights are not allowed to rise as `p` rises.
3. For the one-cutpoint model, get profile likelihood intervals for the weight and for tau^2 with `confint`, and look at the profile with `profile`.
4. Fit the five smooth weight functions and collect all models in one table.
5. Draw the estimated selection functions. The plot method (`plot` in R, `plot_selmodel` in Python and Julia) returns the curve it draws, so the page takes the curves and draws them together with base R graphics, matplotlib and Makie.
6. For the second data set, fix the weights at values that stand for moderate and for severe selection (`delta = ...`) and see how far the mean moves.

In Python the data are pandas tables and the model table is a `DataFrame` built from a dictionary of fits. In Julia the data are DataFrames.jl tables and the fits sit in a `Dict`.
Julia has no `NA`, so the Julia table uses `missing` for the model without selection.

### R

```r
# Selection models for publication bias: step functions and smooth weight functions
library(metafor)

# Part 1. 81 effects from studies of whether the colour red makes a person look more attractive
dat <- dat.lehmann2018                    # yi = standardized mean difference, vi = its sampling variance
res <- rma(yi, vi, data = dat, method = "ML")   # selection models are fitted by maximum likelihood
res

# Step functions: studies with a one-sided p value above a cutpoint are less likely to be published
sel1 <- selmodel(res, type = "stepfun", steps = 0.025)             # one cutpoint
sel2 <- selmodel(res, type = "stepfun", steps = c(0.025, 0.5))     # two cutpoints
sel1
sel2
anova(sel1, sel2)                         # does the second cutpoint improve the fit?

# Profile likelihood for the relative weight of the non-significant studies in the one-cutpoint model
ci_delta <- confint(sel1, delta = 2)
ci_tau2  <- confint(sel1, tau2 = TRUE)
prof <- profile(sel1, delta = 2, xlim = c(0.1, 2), steps = 20, plot = FALSE)

# The same step model with the weights forced to fall as p rises
sel3  <- selmodel(res, type = "stepfun", steps = c(0.025, 0.10, 0.5))
sel3d <- selmodel(res, type = "stepfun", steps = c(0.025, 0.10, 0.5), decreasing = TRUE)

# Smooth weight functions: the weight changes gradually with the p value
types  <- c("beta", "halfnorm", "negexp", "logistic", "power")
smooth <- lapply(types, function(type) selmodel(res, type = type))
names(smooth) <- types
smooth$halfnorm

# One table for all models
models <- c(list(none = res, step1 = sel1, step2 = sel2), smooth)
tab <- data.frame(estimate = sapply(models, function(m) m$beta[1]),
                  ci.lb    = sapply(models, function(m) m$ci.lb),
                  ci.ub    = sapply(models, function(m) m$ci.ub),
                  tau2     = sapply(models, function(m) m$tau2),
                  AIC      = sapply(models, AIC),
                  LRT.pval = sapply(models, function(m) if (is.null(m$LRTp)) NA else m$LRTp))
round(tab, 4)

# Estimated selection functions (plot() returns the curve; here they are drawn together)
pdf(NULL)
curves <- lapply(c(list(step2 = sel2), smooth[c("halfnorm", "negexp", "logistic", "power")]), plot)
invisible(dev.off())
cols <- c("black", "#1b6ca8", "#d95f02", "#2a9d5c", "#9b59b6")
png("selection_functions_R.png", width = 7.5, height = 5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(NA, xlim = c(0, 1), ylim = c(0, 1.05), xlab = "One-sided p value", ylab = "Relative likelihood of selection", las = 1)
for (i in seq_along(curves)) lines(curves[[i]]$xs, curves[[i]]$ys, col = cols[i], lwd = 2, type = if (i == 1) "s" else "l")
rug(sel1$pvals)
legend("topright", c("step (0.025, 0.5)", "half-normal", "negative exponential", "logistic", "power"), col = cols, lwd = 2, bty = "n")
dev.off()

# Profile likelihood of the weight parameter, with the 95% cut-off line
png("profile_delta_R.png", width = 7, height = 4.5, units = "in", res = 200)
par(mar = c(4.5, 4.5, 1, 1))
plot(prof$delta, prof$ll, type = "o", pch = 19, las = 1, xlab = "Relative weight of studies with p > 0.025", ylab = "Log-likelihood")
abline(h = logLik(sel1) - qchisq(0.95, df = 1) / 2, lty = 2)
abline(v = c(ci_delta$random[1, ]), lty = c(1, 3, 3))
dev.off()

# Part 2. Sensitivity analysis with fixed weights: 23 trials of practice facilitation
bas <- dat.baskerville2012
res_b <- rma(smd, sei = se, data = bas, method = "ML")
steps <- c(0.05, 0.10, 0.50, 1)
moderate <- selmodel(res_b, type = "stepfun", steps = steps, delta = c(1, 0.9, 0.7, 0.5))
severe   <- selmodel(res_b, type = "stepfun", steps = steps, delta = c(1, 0.7, 0.5, 0.3))
moderate
severe
sel_b <- selmodel(res_b, type = "stepfun", steps = 0.025)   # an estimated weight, for comparison
```

### Python

```python
# Selection models for publication bias: step functions and smooth weight functions
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import chi2
import metadat
import metafor as mf

# Part 1. 81 effects from studies of whether the colour red makes a person look more attractive
dat = pd.DataFrame(metadat.load("dat.lehmann2018"))   # yi = standardized mean difference, vi = its sampling variance
res = mf.rma("yi", "vi", data=dat, method="ML")       # selection models are fitted by maximum likelihood
print(res)

# Step functions: studies with a one-sided p value above a cutpoint are less likely to be published
sel1 = mf.selmodel(res, type="stepfun", steps=0.025)            # one cutpoint
sel2 = mf.selmodel(res, type="stepfun", steps=[0.025, 0.5])     # two cutpoints
print(sel1)
print(sel2)
print(mf.anova(sel1, sel2))               # does the second cutpoint improve the fit?

# Profile likelihood for the relative weight of the non-significant studies in the one-cutpoint model
ci_delta = mf.confint(sel1, delta=2)
ci_tau2 = mf.confint(sel1, tau2=True)
prof = mf.profile(sel1, delta=2, xlim=(0.1, 2), steps=20, plot=False, progbar=False)

# The same step model with the weights forced to fall as p rises
sel3 = mf.selmodel(res, type="stepfun", steps=[0.025, 0.10, 0.5])
sel3d = mf.selmodel(res, type="stepfun", steps=[0.025, 0.10, 0.5], decreasing=True)

# Smooth weight functions: the weight changes gradually with the p value
types = ["beta", "halfnorm", "negexp", "logistic", "power"]
smooth = {type_: mf.selmodel(res, type=type_) for type_ in types}
print(smooth["halfnorm"])

# One table for all models
models = {"none": res, "step1": sel1, "step2": sel2, **smooth}
tab = pd.DataFrame({
    "estimate": {name: float(m.beta[0]) for name, m in models.items()},
    "ci_lb": {name: float(m.ci_lb[0]) for name, m in models.items()},
    "ci_ub": {name: float(m.ci_ub[0]) for name, m in models.items()},
    "tau2": {name: float(m.tau2) for name, m in models.items()},
    "AIC": {name: float(mf.AIC(m)) for name, m in models.items()},
    "LRT_pval": {name: getattr(m, "LRTp", np.nan) for name, m in models.items()},
})
print(tab.round(4))

# Estimated selection functions (plot_selmodel returns the curve; here they are drawn together)
shown = {"step (0.025, 0.5)": sel2, "half-normal": smooth["halfnorm"], "negative exponential": smooth["negexp"],
         "logistic": smooth["logistic"], "power": smooth["power"]}
curves = {label: mf.plot_selmodel(m, draw=False) for label, m in shown.items()}
fig, ax = plt.subplots(figsize=(7.5, 5))
for (label, cv), colour in zip(curves.items(), ["black", "#1b6ca8", "#d95f02", "#2a9d5c", "#9b59b6"]):
    ax.plot(cv["xs"], cv["ys"], color=colour, lw=2, label=label, drawstyle="steps-post" if label.startswith("step") else "default")
ax.plot(sel1.pvals, np.zeros(len(sel1.pvals)), "|", color="black", ms=10)
ax.set(xlim=(0, 1), ylim=(0, 1.05), xlabel="One-sided p value", ylabel="Relative likelihood of selection")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig("selection_functions_Python.png", dpi=200)
plt.close(fig)

# Profile likelihood of the weight parameter, with the 95% cut-off line
est, lb, ub = np.asarray(ci_delta.random, float)[0]
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(prof["delta"], prof["ll"], "o-", color="black")
ax.axhline(float(mf.logLik(sel1)) - chi2.ppf(0.95, df=1) / 2, ls="--", color="black", lw=1)
ax.axvline(est, color="black", lw=1)
for bound in (lb, ub):
    ax.axvline(bound, color="black", ls=":", lw=1)
ax.set(xlabel="Relative weight of studies with p > 0.025", ylabel="Log-likelihood")
fig.tight_layout()
fig.savefig("profile_delta_Python.png", dpi=200)
plt.close(fig)

# Part 2. Sensitivity analysis with fixed weights: 23 trials of practice facilitation
bas = pd.DataFrame(metadat.load("dat.baskerville2012"))
res_b = mf.rma("smd", sei="se", data=bas, method="ML")
steps = [0.05, 0.10, 0.50, 1]
moderate = mf.selmodel(res_b, type="stepfun", steps=steps, delta=[1, 0.9, 0.7, 0.5])
severe = mf.selmodel(res_b, type="stepfun", steps=steps, delta=[1, 0.7, 0.5, 0.3])
print(moderate)
print(severe)
sel_b = mf.selmodel(res_b, type="stepfun", steps=0.025)   # an estimated weight, for comparison
```

### Julia

```julia
# Selection models for publication bias: step functions and smooth weight functions
using Metafor, Metadat, DataFrames, CairoMakie

# Part 1. 81 effects from studies of whether the colour red makes a person look more attractive
dat = DataFrame(dat_lehmann2018())            # yi = standardized mean difference, vi = its sampling variance
res = rma(dat.yi, dat.vi; method = "ML")      # selection models are fitted by maximum likelihood
res

# Step functions: studies with a one-sided p value above a cutpoint are less likely to be published
sel1 = selmodel(res; type = "stepfun", steps = 0.025)             # one cutpoint
sel2 = selmodel(res; type = "stepfun", steps = [0.025, 0.5])      # two cutpoints
sel1
sel2
anova(sel1, sel2)                             # does the second cutpoint improve the fit?

# Profile likelihood for the relative weight of the non-significant studies in the one-cutpoint model
ci_delta = confint(sel1; delta = 2)
ci_tau2  = confint(sel1; tau2 = true)
prof = profile(sel1; delta = 2, xlim = (0.1, 2), steps = 20, plot = false)

# The same step model with the weights forced to fall as p rises
sel3  = selmodel(res; type = "stepfun", steps = [0.025, 0.10, 0.5])
sel3d = selmodel(res; type = "stepfun", steps = [0.025, 0.10, 0.5], decreasing = true)

# Smooth weight functions: the weight changes gradually with the p value
types  = ["beta", "halfnorm", "negexp", "logistic", "power"]
smooth = Dict(type => selmodel(res; type = type) for type in types)
smooth["halfnorm"]

# One table for all models
names_ = ["none", "step1", "step2", types...]
models = [res, sel1, sel2, (smooth[t] for t in types)...]
tab = DataFrame(model = names_,
                estimate = [m.beta[1] for m in models],
                ci_lb = [m.ci_lb[1] for m in models],
                ci_ub = [m.ci_ub[1] for m in models],
                tau2 = [m.tau2 for m in models],
                AIC = [AIC(m) for m in models],
                LRT_pval = [hasproperty(m, :LRTp) ? m.LRTp : missing for m in models])
tab

# Estimated selection functions (plot_selmodel returns the curve; here they are drawn together)
shown = ["step (0.025, 0.5)" => sel2, "half-normal" => smooth["halfnorm"], "negative exponential" => smooth["negexp"],
         "logistic" => smooth["logistic"], "power" => smooth["power"]]
curves = [label => plot_selmodel(m; draw = false) for (label, m) in shown]
fig = Figure(size = (750, 500))
ax = Axis(fig[1, 1]; xlabel = "One-sided p value", ylabel = "Relative likelihood of selection", limits = (0, 1, 0, 1.05))
for ((label, cv), colour) in zip(curves, ["black", "#1b6ca8", "#d95f02", "#2a9d5c", "#9b59b6"])
    if startswith(label, "step")
        stairs!(ax, cv.xs, cv.ys; step = :post, color = colour, linewidth = 2, label = label)
    else
        lines!(ax, cv.xs, cv.ys; color = colour, linewidth = 2, label = label)
    end
end
scatter!(ax, sel1.pvals, fill(0.01, length(sel1.pvals)); marker = :vline, color = :black, markersize = 12)
axislegend(ax; position = :rt, framevisible = false)
save("selection_functions_Julia.png", fig; px_per_unit = 2)

# Profile likelihood of the weight parameter, with the 95% cut-off line
est, lb, ub = ci_delta.random[1, :]
fig = Figure(size = (700, 450))
ax = Axis(fig[1, 1]; xlabel = "Relative weight of studies with p > 0.025", ylabel = "Log-likelihood")
scatterlines!(ax, prof.delta, prof.ll; color = :black)
hlines!(ax, logLik(sel1) - 3.841459 / 2; color = :black, linestyle = :dash)     # 3.841459: 95th percentile of chi-square with 1 df
vlines!(ax, est; color = :black)
vlines!(ax, [lb, ub]; color = :black, linestyle = :dot)
save("profile_delta_Julia.png", fig; px_per_unit = 2)

# Part 2. Sensitivity analysis with fixed weights: 23 trials of practice facilitation
bas = DataFrame(dat_baskerville2012())
res_b = rma(bas.smd; sei = bas.se, method = "ML")
steps = [0.05, 0.10, 0.50, 1]
moderate = selmodel(res_b; type = "stepfun", steps = steps, delta = [1, 0.9, 0.7, 0.5])
severe   = selmodel(res_b; type = "stepfun", steps = steps, delta = [1, 0.7, 0.5, 0.3])
moderate
severe
sel_b = selmodel(res_b; type = "stepfun", steps = 0.025)   # an estimated weight, for comparison
```

The scripts that produced the saved results (`selection-models.R`, `selection-models.py`, `selection-models.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.
The scripts `option_tests.R`, `option_tests.py` and `option_tests.jl` try the options listed under "Not yet available" and write `option_tests_R.json`, `option_tests_Python.json` and `option_tests_Julia.json`.

## Results

Without selection the mean effect of red is 0.207 (95% interval 0.119 to 0.295). The step, half-normal, negative exponential and logistic selection models all pull it towards zero:
0.133 with one cutpoint, 0.073 with two, and 0.085, 0.112 and 0.099 for the half-normal, negative exponential and logistic functions. The power and beta functions do not behave like this, as described below.
In the one-cutpoint model a non-significant result is estimated to be 0.55 times as likely to be in the data as a significant one, but the profile likelihood interval
for that weight runs from 0.22 to 1.33 and includes 1, and the likelihood ratio test of the weight gives p = 0.18. So the data are compatible
with a good deal of selection and also with none.

### Red and attractiveness: no selection and step functions (81 effects)

| Red and attractiveness: no selection and step functions (81 effects) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| No selection: mean effect | 0.206854 | 0.206854 | 0.206854 | 1.1e-16 | ok |
| No selection: CI lower | 0.119051 | 0.119051 | 0.119051 | 4.3e-16 | ok |
| No selection: CI upper | 0.294657 | 0.294657 | 0.294657 | 2.8e-16 | ok |
| No selection: tau^2 | 0.100869 | 0.100869 | 0.100869 | 2.4e-16 | ok |
| No selection: log-likelihood | -45.3467 | -45.3467 | -45.3467 | 1.4e-14 | ok |
| Effects with one-sided p of 0.025 or less | 25 | 25 | 25 | 0 | ok |
| One cutpoint: mean effect | 0.1328 | 0.1328 | 0.1328 | 2.1e-13 | ok |
| One cutpoint: standard error | 0.0655245 | 0.0655245 | 0.0655245 | 2.3e-11 | ok |
| One cutpoint: CI lower | 0.00437388 | 0.00437388 | 0.00437388 | 4.4e-11 | ok |
| One cutpoint: CI upper | 0.261225 | 0.261225 | 0.261225 | 4.5e-11 | ok |
| One cutpoint: tau^2 | 0.0811283 | 0.0811283 | 0.0811283 | 9.6e-14 | ok |
| One cutpoint: weight of interval 2 | 0.548454 | 0.548454 | 0.548454 | 1.0e-12 | ok |
| One cutpoint: standard error of weight 2 | 0.249511 | 0.249511 | 0.249511 | 8.4e-11 | ok |
| One cutpoint: test of the weights (LRT) | 1.76462 | 1.76462 | 1.76462 | 4.4e-14 | ok |
| One cutpoint: p value of the test | 0.184049 | 0.184049 | 0.184049 | 9.2e-15 | ok |
| One cutpoint: log-likelihood | -44.4644 | -44.4644 | -44.4644 | 3.6e-14 | ok |
| One cutpoint: AIC | 94.9287 | 94.9287 | 94.9287 | 1.7e-13 | ok |
| Two cutpoints: mean effect | 0.0725095 | 0.0725095 | 0.0725095 | 4.4e-10 | ok |
| Two cutpoints: standard error | 0.09004 | 0.09004 | 0.09004 | 6.0e-10 | ok |
| Two cutpoints: CI lower | -0.103966 | -0.103966 | -0.103966 | 1.6e-09 | ok |
| Two cutpoints: CI upper | 0.248985 | 0.248985 | 0.248985 | 7.4e-10 | ok |
| Two cutpoints: tau^2 | 0.0841995 | 0.0841995 | 0.0841995 | 1.1e-11 | ok |
| Two cutpoints: weight of interval 2 | 0.50223 | 0.50223 | 0.50223 | 2.7e-10 | ok |
| Two cutpoints: weight of interval 3 | 0.341002 | 0.341002 | 0.341002 | 9.6e-11 | ok |
| Two cutpoints: standard error of weight 2 | 0.2337 | 0.2337 | 0.2337 | 1.0e-09 | ok |
| Two cutpoints: standard error of weight 3 | 0.229157 | 0.229157 | 0.229157 | 2.1e-09 | ok |
| Two cutpoints: test of the weights (LRT) | 2.71822 | 2.71822 | 2.71822 | 3.1e-14 | ok |
| Two cutpoints: p value of the test | 0.256889 | 0.256889 | 0.256889 | 3.7e-15 | ok |
| Two cutpoints: log-likelihood | -43.9876 | -43.9876 | -43.9876 | 6.4e-14 | ok |
| Two cutpoints: AIC | 95.9751 | 95.9751 | 95.9751 | 1.3e-13 | ok |
| Three cutpoints: mean effect | 0.0701209 | 0.0701209 | 0.0701209 | 1.0e-10 | ok |
| Three cutpoints: standard error | 0.0972526 | 0.0972526 | 0.0972526 | 2.0e-10 | ok |
| Three cutpoints: CI lower | -0.120491 | -0.120491 | -0.120491 | 4.9e-10 | ok |
| Three cutpoints: CI upper | 0.260732 | 0.260732 | 0.260732 | 2.9e-10 | ok |
| Three cutpoints: tau^2 | 0.0838447 | 0.0838447 | 0.0838447 | 8.6e-13 | ok |
| Three cutpoints: weight of interval 2 | 0.507125 | 0.507125 | 0.507125 | 4.9e-13 | ok |
| Three cutpoints: weight of interval 3 | 0.493367 | 0.493367 | 0.493367 | 4.1e-12 | ok |
| Three cutpoints: weight of interval 4 | 0.335251 | 0.335251 | 0.335251 | 2.2e-12 | ok |
| Three cutpoints: test of the weights (LRT) | 2.72235 | 2.72235 | 2.72235 | 9.9e-14 | ok |
| Three cutpoints: p value of the test | 0.436443 | 0.436443 | 0.436443 | 1.6e-14 | ok |
| Three cutpoints: log-likelihood | -43.9855 | -43.9855 | -43.9855 | 5.0e-14 | ok |
| Three cutpoints: AIC | 97.971 | 97.971 | 97.971 | 2.0e-13 | ok |
| Three cutpoints, decreasing: mean effect | 0.0698141 | 0.0698141 | 0.0698141 | 6.4e-12 | ok |
| Three cutpoints, decreasing: standard error | 0.0971306 | 0.0971306 | 0.0971306 | 1.7e-10 | ok |
| Three cutpoints, decreasing: CI lower | -0.120558 | -0.120558 | -0.120558 | 3.4e-10 | ok |
| Three cutpoints, decreasing: CI upper | 0.260187 | 0.260187 | 0.260187 | 3.3e-10 | ok |
| Three cutpoints, decreasing: tau^2 | 0.0838003 | 0.0838003 | 0.0838003 | 4.8e-12 | ok |
| Three cutpoints, decreasing: weight of interval 2 | 0.507763 | 0.507763 | 0.507763 | 3.0e-11 | ok |
| Three cutpoints, decreasing: weight of interval 3 | 0.492275 | 0.492275 | 0.492275 | 8.5e-11 | ok |
| Three cutpoints, decreasing: weight of interval 4 | 0.334509 | 0.334509 | 0.334509 | 4.3e-11 | ok |
| Three cutpoints, decreasing: test of the weights (LRT) | 2.72228 | 2.72228 | 2.72228 | 5.1e-12 | ok |
| Three cutpoints, decreasing: p value of the test | 0.436454 | 0.436454 | 0.436454 | 8.5e-13 | ok |
| Three cutpoints, decreasing: log-likelihood | -43.9855 | -43.9855 | -43.9855 | 2.5e-12 | ok |
| Three cutpoints, decreasing: AIC | 97.9711 | 97.9711 | 97.9711 | 5.0e-12 | ok |
| Two against one cutpoint: LRT | 0.953598 | 0.953598 | 0.953598 | 7.1e-14 | ok |
| Two against one cutpoint: p value | 0.328805 | 0.328805 | 0.328805 | 1.5e-14 | ok |

### Profile likelihood for the one-cutpoint model

| Profile likelihood for the one-cutpoint model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Weight of studies with p > 0.025: estimate | 0.548454 | 0.548454 | 0.548454 | 1.0e-12 | ok |
| Weight of studies with p > 0.025: CI lower | 0.222243 | 0.222243 | 0.222243 | 5.1e-15 | ok |
| Weight of studies with p > 0.025: CI upper | 1.32834 | 1.32834 | 1.32834 | 2.5e-14 | ok |
| tau^2: estimate | 0.0811283 | 0.0811283 | 0.0811283 | 9.6e-14 | ok |
| tau^2: CI lower | 0.0406534 | 0.0406534 | 0.0406534 | 4.8e-16 | ok |
| tau^2: CI upper | 0.14764 | 0.14764 | 0.14764 | 1.1e-15 | ok |
| Log-likelihood with the weight fixed at 0.1 | -51.1165 | -51.1165 | -51.1165 | 2.5e-13 | ok |
| Log-likelihood with the weight fixed at 0.5 | -44.485 | -44.485 | -44.485 | 5.7e-14 | ok |
| Log-likelihood with the weight fixed at 1 | -45.3467 | -45.3467 | -45.3467 | 4.3e-14 | ok |
| Log-likelihood with the weight fixed at 1.5 | -46.952 | -46.952 | -46.952 | 5.7e-14 | ok |
| Log-likelihood with the weight fixed at 2 | -48.5848 | -48.5848 | -48.5848 | 2.8e-14 | ok |

### Red and attractiveness: smooth weight functions

| Red and attractiveness: smooth weight functions | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Half-normal: mean effect | 0.0847758 | 0.0847758 | 0.0847758 | 3.5e-13 | ok |
| Half-normal: standard error | 0.0775717 | 0.0775717 | 0.0775717 | 1.7e-10 | ok |
| Half-normal: CI lower | -0.0672621 | -0.0672621 | -0.0672621 | 3.2e-10 | ok |
| Half-normal: CI upper | 0.236814 | 0.236814 | 0.236814 | 3.3e-10 | ok |
| Half-normal: tau^2 | 0.128898 | 0.128898 | 0.128898 | 1.6e-13 | ok |
| Half-normal: delta | 1.02889 | 1.02889 | 1.02889 | 1.4e-12 | ok |
| Half-normal: standard error of delta | 0.493423 | 0.493423 | 0.493423 | 7.4e-10 | ok |
| Half-normal: test of selection (LRT) | 1.65213 | 1.65213 | 1.65213 | 4.8e-14 | ok |
| Half-normal: p value of the test | 0.198669 | 0.198669 | 0.198669 | 5.3e-15 | ok |
| Half-normal: AIC | 95.0412 | 95.0412 | 95.0412 | 5.7e-14 | ok |
| Negative exponential: mean effect | 0.111813 | 0.111813 | 0.111813 | 1.2e-11 | ok |
| Negative exponential: standard error | 0.120092 | 0.120092 | 0.120092 | 4.5e-10 | ok |
| Negative exponential: CI lower | -0.123563 | -0.123563 | -0.123563 | 8.6e-10 | ok |
| Negative exponential: CI upper | 0.34719 | 0.34719 | 0.34719 | 8.9e-10 | ok |
| Negative exponential: tau^2 | 0.110805 | 0.110805 | 0.110805 | 2.1e-13 | ok |
| Negative exponential: delta | 0.744129 | 0.744129 | 0.744129 | 1.0e-11 | ok |
| Negative exponential: standard error of delta | 0.815545 | 0.815545 | 0.815545 | 3.4e-09 | ok |
| Negative exponential: test of selection (LRT) | 0.836074 | 0.836074 | 0.836074 | 4.3e-14 | ok |
| Negative exponential: p value of the test | 0.360522 | 0.360522 | 0.360522 | 1.2e-14 | ok |
| Negative exponential: AIC | 95.8573 | 95.8573 | 95.8573 | 5.7e-14 | ok |
| Logistic: mean effect | 0.0993335 | 0.0993335 | 0.0993335 | 1.2e-12 | ok |
| Logistic: standard error | 0.122962 | 0.122962 | 0.122962 | 4.8e-10 | ok |
| Logistic: CI lower | -0.141668 | -0.141668 | -0.141668 | 9.5e-10 | ok |
| Logistic: CI upper | 0.340335 | 0.340335 | 0.340335 | 9.5e-10 | ok |
| Logistic: tau^2 | 0.114737 | 0.114737 | 0.114737 | 2.7e-13 | ok |
| Logistic: delta | 1.30606 | 1.30606 | 1.30606 | 1.1e-11 | ok |
| Logistic: standard error of delta | 1.05481 | 1.05481 | 1.05481 | 3.8e-09 | ok |
| Logistic: test of selection (LRT) | 1.01385 | 1.01385 | 1.01385 | 1.3e-13 | ok |
| Logistic: p value of the test | 0.313982 | 0.313982 | 0.313982 | 3.0e-14 | ok |
| Logistic: AIC | 95.6795 | 95.6795 | 95.6795 | 5.7e-14 | ok |
| Power: mean effect | -0.257856 | -0.257856 | -0.257856 | 1.5e-12 | ok |
| Power: standard error | 0.282852 | 0.282852 | 0.282852 | 5.3e-10 | ok |
| Power: CI lower | -0.812236 | -0.812236 | -0.812236 | 1.0e-09 | ok |
| Power: CI upper | 0.296524 | 0.296524 | 0.296524 | 1.0e-09 | ok |
| Power: tau^2 | 0.2623 | 0.2623 | 0.2623 | 7.0e-13 | ok |
| Power: delta | 0.589091 | 0.589091 | 0.589091 | 8.9e-13 | ok |
| Power: standard error of delta | 0.207643 | 0.207643 | 0.207643 | 2.9e-10 | ok |
| Power: test of selection (LRT) | 9.83306 | 9.83306 | 9.83306 | 1.3e-13 | ok |
| Power: p value of the test | 0.00171403 | 0.00171403 | 0.00171403 | 1.2e-16 | ok |
| Power: AIC | 86.8603 | 86.8603 | 86.8603 | 7.1e-14 | ok |
| Beta: mean effect | 0.525658 | 0.525658 | 0.525658 | 4.8e-13 | ok |
| Beta: standard error | 0.38446 | 0.38446 | 0.38446 | 1.1e-10 | ok |
| Beta: CI lower | -0.227871 | -0.227871 | -0.227871 | 2.2e-10 | ok |
| Beta: CI upper | 1.27919 | 1.27919 | 1.27919 | 2.2e-10 | ok |
| Beta: tau^2 | 0.535495 | 0.535495 | 0.535495 | 1.3e-12 | ok |
| Beta: delta 1 | 1.31546 | 1.31546 | 1.31546 | 8.1e-14 | ok |
| Beta: standard error of delta 1 | 0.0870372 | 0.0870372 | 0.0870372 | 1.8e-11 | ok |
| Beta: delta 2 | 1.52446 | 1.52446 | 1.52446 | 4.0e-13 | ok |
| Beta: standard error of delta 2 | 0.206012 | 0.206012 | 0.206012 | 1.0e-10 | ok |
| Beta: test of selection (LRT) | 22.6306 | 22.6306 | 22.6306 | 1.4e-13 | ok |
| Beta: p value of the test | 1.21851e-05 | 1.21851e-05 | 1.21851e-05 | 6.9e-19 | ok |
| Beta: AIC | 76.0628 | 76.0628 | 76.0628 | 1.4e-14 | ok |

### Estimated relative likelihood of selection at chosen p values

| Estimated relative likelihood of selection at chosen p values | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Step (0.025, 0.5), p near 0.025 | 1 | 1 | 1 | 0 | ok |
| Step (0.025, 0.5), p near 0.1 | 0.50223 | 0.50223 | 0.50223 | 2.7e-10 | ok |
| Step (0.025, 0.5), p near 0.5 | 0.50223 | 0.50223 | 0.50223 | 2.7e-10 | ok |
| Step (0.025, 0.5), p near 1 | 0.341002 | 0.341002 | 0.341002 | 9.6e-11 | ok |
| Half-normal, p near 0.025 | 0.999356 | 0.999356 | 0.999356 | 7.8e-16 | ok |
| Half-normal, p near 0.1 | 0.989743 | 0.989743 | 0.989743 | 1.4e-14 | ok |
| Half-normal, p near 0.5 | 0.772798 | 0.772798 | 0.772798 | 2.7e-13 | ok |
| Half-normal, p near 1 | 0.357404 | 0.357404 | 0.357404 | 4.9e-13 | ok |
| Negative exponential, p near 0.025 | 0.98155 | 0.98155 | 0.98155 | 2.5e-13 | ok |
| Negative exponential, p near 0.1 | 0.928219 | 0.928219 | 0.928219 | 9.5e-13 | ok |
| Negative exponential, p near 0.5 | 0.689053 | 0.689053 | 0.689053 | 3.5e-12 | ok |
| Negative exponential, p near 1 | 0.475148 | 0.475148 | 0.475148 | 4.9e-12 | ok |
| Logistic, p near 0.025 | 0.983659 | 0.983659 | 0.983659 | 1.4e-13 | ok |
| Logistic, p near 0.1 | 0.934725 | 0.934725 | 0.934725 | 5.7e-13 | ok |
| Logistic, p near 0.5 | 0.68432 | 0.68432 | 0.68432 | 2.6e-12 | ok |
| Logistic, p near 1 | 0.426294 | 0.426294 | 0.426294 | 3.8e-12 | ok |
| Power, p near 0.025 | 0.985176 | 0.985176 | 0.985176 | 2.2e-14 | ok |
| Power, p near 0.1 | 0.939753 | 0.939753 | 0.939753 | 8.8e-14 | ok |
| Power, p near 0.5 | 0.66437 | 0.66437 | 0.66437 | 4.1e-13 | ok |
| Power, p near 1 | 0.00113382 | 0.00113382 | 0.00113382 | 1.2e-14 | ok |

### Practice facilitation: fixed weights (23 trials)

| Practice facilitation: fixed weights (23 trials) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| No selection: mean effect | 0.555211 | 0.555211 | 0.555211 | 3.3e-16 | ok |
| No selection: CI lower | 0.431201 | 0.431201 | 0.431201 | 3.3e-16 | ok |
| No selection: CI upper | 0.679221 | 0.679221 | 0.679221 | 5.6e-16 | ok |
| No selection: tau^2 | 0.0162192 | 0.0162192 | 0.0162192 | 2.1e-17 | ok |
| Moderate selection: mean effect | 0.517329 | 0.517329 | 0.517329 | 1.3e-14 | ok |
| Moderate selection: standard error | 0.0688775 | 0.0688775 | 0.0688775 | 1.7e-12 | ok |
| Moderate selection: CI lower | 0.382331 | 0.382331 | 0.382331 | 3.4e-12 | ok |
| Moderate selection: CI upper | 0.652326 | 0.652326 | 0.652326 | 3.3e-12 | ok |
| Moderate selection: tau^2 | 0.0166091 | 0.0166091 | 0.0166091 | 1.2e-14 | ok |
| Moderate selection: log-likelihood | -4.97404 | -4.97404 | -4.97404 | 2.7e-15 | ok |
| Severe selection: mean effect | 0.481969 | 0.481969 | 0.481969 | 8.4e-10 | ok |
| Severe selection: standard error | 0.0692661 | 0.0692661 | 0.0692661 | 4.1e-11 | ok |
| Severe selection: CI lower | 0.34621 | 0.34621 | 0.34621 | 7.6e-10 | ok |
| Severe selection: CI upper | 0.617729 | 0.617729 | 0.617729 | 9.2e-10 | ok |
| Severe selection: tau^2 | 0.0161908 | 0.0161908 | 0.0161908 | 9.2e-12 | ok |
| Severe selection: log-likelihood | -3.6844 | -3.6844 | -3.6844 | 4.4e-15 | ok |
| Estimated weight, one cutpoint: mean effect | 0.469033 | 0.469033 | 0.469033 | 1.3e-13 | ok |
| Estimated weight, one cutpoint: standard error | 0.0923737 | 0.0923737 | 0.0923737 | 2.8e-11 | ok |
| Estimated weight, one cutpoint: CI lower | 0.287984 | 0.287984 | 0.287984 | 5.5e-11 | ok |
| Estimated weight, one cutpoint: CI upper | 0.650082 | 0.650082 | 0.650082 | 5.4e-11 | ok |
| Estimated weight, one cutpoint: tau^2 | 0.00769356 | 0.00769356 | 0.00769356 | 1.2e-13 | ok |
| Estimated weight, one cutpoint: log-likelihood | -5.97974 | -5.97974 | -5.97974 | 3.6e-14 | ok |
| Estimated weight, one cutpoint: weight of p > 0.025 | 0.440444 | 0.440444 | 0.440444 | 3.2e-13 | ok |
| Estimated weight, one cutpoint: p value of the test | 0.224993 | 0.224993 | 0.224993 | 1.4e-14 | ok |

![Estimated selection functions, R](selection_functions_R.png)

![Estimated selection functions, Python](selection_functions_Python.png)

![Estimated selection functions, Julia](selection_functions_Julia.png)

Each curve is the estimated chance of selection relative to a study with a p value near zero. The ticks at the bottom are the observed one-sided p values. The beta function is left out of the figure: with both parameters above 1 its weight is zero at p = 0, so it has no reference point at the left edge.

![Profile likelihood of the weight in the one-cutpoint model, R](profile_delta_R.png)

![Profile likelihood of the weight in the one-cutpoint model, Python](profile_delta_Python.png)

![Profile likelihood of the weight in the one-cutpoint model, Julia](profile_delta_Julia.png)

The solid vertical line is the estimate, the dotted lines are the 95% profile likelihood limits, and the dashed line is the log-likelihood at which the limits are read off.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 163 quantities. The largest absolute difference from R in any of them is 3.8e-09;
no quantity differs by more than 1e-6. The tolerance for the check column is 1e-6.
The tables do not show every stored number. Over all 632 finite values in the three results files that can be compared with R (including z values, p values and standard errors of tau^2), the largest absolute difference is 1.0e-08 (step2, zval, Julia), so the 1e-6 conclusion holds there too.
All three packages maximise the same likelihood with their own implementation of the BFGS optimiser. Differences of about 1e-8 are plausibly optimiser tolerance, but this was not tested here.

## How to read it

- **For the step, half-normal, negative exponential and logistic models the direction is consistent, the size is not.** The step, half-normal, negative exponential and logistic functions all lower the mean, but the adjusted value ranges from 0.07 to 0.13, and none of the tests of selection for these five is significant
  (p = 0.18, 0.26, 0.20, 0.36, 0.31). A selection model is best read as a sensitivity analysis: how much could the conclusion change under a plausible selection process?
- **More cutpoints, less information.** The second cutpoint does not improve the fit (p = 0.33) and the third changes almost nothing; each extra weight is estimated from fewer studies and its standard error is large.
  Forcing the weights to decrease made no practical difference here, because the unconstrained estimates were already decreasing.
- **Two functions behave differently.** The power function is also monotone decreasing, but it ends at a weight of zero for p = 1 and gives a negative mean (-0.26, interval -0.81 to 0.30) with a much larger tau^2 (0.26).
  The beta function has two shape parameters, both estimated above 1 (1.32 and 1.52), which describes a weight that is low at both ends of the p scale; its mean is 0.53 with an interval from -0.23 to 1.28.
  Both have the lowest AIC values (76.1 and 86.9, against 94.7 without selection), yet they point in opposite directions. A better fit of the p value distribution is not evidence that the selection story is right:
  heterogeneity, a non-normal distribution of true effects or dependent effects can all produce the same pattern.
- **Dependent effects.** Several of the 81 effects come from the same experiment or paper. `selmodel` works on a model from `rma`, which treats them as independent, so the standard errors here are too small.
- **Fixed weights.** With 23 trials the page does not try to estimate several weights. Under the moderate pattern (weights 1, 0.9, 0.7, 0.5) the mean falls from 0.555 to 0.517, under the severe pattern (1, 0.7, 0.5, 0.3) to 0.482;
  the interval stays well above zero in both (0.35 to 0.62 in the severe case). An estimated one-cutpoint weight gives a similar answer (0.469). With fixed weights there are no selection parameters to test, so the test line shows 0 degrees of freedom.
- **One-sided p values.** By default `alternative = "greater"`: selection is assumed to favour significant positive effects. Use `"less"` when small values are the favoured direction, or `"two.sided"` when significance in either direction is.

## Not yet available

Each option below was tried in R, Python and Julia on the one-cutpoint model for the red data (`option_tests.*`). "Python minus R" and "Julia minus R" give the largest absolute difference in the mean, the weights or the plotted interval limits.

| Option | R | Python | Julia | Python minus R | Julia minus R |
|---|---|---|---|---|---|
| `type = "stepcon"` (step function with constrained weights) | needs the Rsolnp package (not installed here) | not implemented when this page was run (fits now; see the update below) | not implemented when this page was run (fits now; see the update below) |  |  |
| optimizer "BFGS" (the default) | runs | runs | runs | 1.4e-13 | 1.0e-12 |
| optimizer "Nelder-Mead" | runs | runs | runs | 1.1e-15 | 8.0e-16 |
| optimizer "nlminb" | runs | runs | runs | 6.5e-11 | 7.1e-11 |
| optimizer "nlm" | runs | not implemented | not implemented |  |  |
| optimizer "bobyqa" | runs | not implemented | not implemented |  |  |
| optimizer "ucminf" | did not converge | not implemented | not implemented |  |  |
| optimizer "nloptr" | runs | not implemented | not implemented |  |  |
| plot with `ci = "wald"` | runs | runs | runs | 1.7e-10 | 8.9e-11 |
| plot with a bootstrap interval, seed 1234 | runs | runs | runs | 1.6e-10 | 2.2e-02 |
| plot with a bootstrap interval, R-style draws passed as `dsim` | (reference) | not tested | runs | | 8.5e-11 |

- **`type = "stepcon"`** was not available in Python or in Julia when this page was run: both raised a "not implemented" error. In R it needs the Rsolnp package, which is not installed on the machine that built this page, so there is no R result to show either. **Update, 2 December:** since this page was run, both packages fit `type = "stepcon"` with a translation of Rsolnp, and a second person compared it with R (Rsolnp installed) on new data sets. The main fit agrees with R to about 1e-8 in the log-likelihood and 1e-5 in the estimates (Python) and to 4.5e-7 for interior optima (Julia). The likelihood-ratio test of tau^2 for `stepcon` is decided by rounding, in R too, and can differ from R. The saved results of this page were made before that and were not re-run.
- **Optimisers.** Python and Julia offer "BFGS" (the default), "Nelder-Mead" and "nlminb", and all three match R. The R options "nlm", "bobyqa" and "nloptr" are not available in Python or in Julia. In R, "ucminf" did not converge on this model.
- **Bootstrap interval in the plot (`ci = TRUE`).** The interval comes from random draws. Python takes a `seed` and reproduces the R draws: with seed 1234 the limits at p = 0.5 are 0.0728 to 0.9969 in R and 0.0728 to 0.9969 in Python.
  Julia's `seed` argument drives Julia's own random number generator, so the same seed gives different draws: 0.0712 to 1.0185, a difference from R that comes from the draws and not from the model (see the next point).
  The Julia plot also accepts the simulated weights directly (`dsim`). `option_tests.jl` builds R's draws with the package's R-compatible generator (`Metafor.RRngCore`, seeded with 1234) in the same way R's `mvrnorm` does and passes them in. The limits at p = 0.5 are then 0.0728 to 0.9969, within 8.5e-11 of R. So the R bootstrap interval can be reproduced in Julia, but it takes this extra step; the `seed` argument alone does not do it. The Wald interval (`ci = "wald"`) involves no random numbers and agrees in all three.

Everything else on this page runs in all three languages.

## Credit

Inspired by the selection model examples of the metafor project (https://www.metafor-project.org/doku.php/metafor and the `selmodel` help page, https://wviechtb.github.io/metafor/reference/selmodel.html); see the original for the R version. References: Hedges, L. V. (1992). Modeling publication selection effects in meta-analysis. Statistical Science, 7, 246-255.
Vevea, J. L. and Hedges, L. V. (1995). A general linear model for estimating effect size in the presence of publication bias. Psychometrika, 60, 419-435.
Vevea, J. L. and Woods, C. M. (2005). Publication bias in research synthesis: sensitivity analysis using a priori weight functions. Psychological Methods, 10, 428-443.
Preston, C., Ashby, D. and Smyth, R. (2004). Adjusting for publication bias: modelling the selection process. Journal of Evaluation in Clinical Practice, 10, 313-322.
Citkowicz, M. and Vevea, J. L. (2017). A parsimonious weight function for modeling publication bias. Psychological Methods, 22, 28-41.
Lehmann, G. K., Elliot, A. J. and Calin-Jageman, R. J. (2018). Meta-analysis of the effect of red on perceived attractiveness. Evolutionary Psychology, 16(4).
Baskerville, N. B., Liddy, C. and Hogg, W. (2012). Systematic review and meta-analysis of practice facilitation within primary care settings. Annals of Family Medicine, 10, 63-74.
