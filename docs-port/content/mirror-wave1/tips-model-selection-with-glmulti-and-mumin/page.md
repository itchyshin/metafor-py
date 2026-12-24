# Model selection and multimodel inference for a meta-regression

## Description

With several candidate moderators there are many possible meta-regression models, and picking one by a sequence of significance
tests tends to overstate what the data can tell. An information-theoretic alternative fits every model in a candidate set, ranks the
models by an information criterion, and then draws conclusions from the whole set: how much support each model has, how much
each moderator matters across the set, and what the coefficients and predictions are once model uncertainty is carried along.

In R this is usually done with the glmulti or MuMIn packages. Neither exists for Python or Julia, so **this page writes the whole
procedure out by hand** in about forty lines per language, using only `rma`, `logLik` and `predict`. The steps are plain arithmetic
on the fitted models, which also makes it easy to see what each number means.

The data are `dat.bangertdrowns2004` from the metadat package: 48 studies on the effect of school-based writing-to-learn
interventions on academic achievement (standardized mean differences). Seven moderators are considered: the length of the
treatment in weeks (`length`), and six yes/no features of the intervention, namely writing in class (`wic`), feedback on the writing
(`feedback`), and whether the writing had informational (`info`), personal (`pers`) or imaginative (`imag`) components or prompts for
metacognitive reflection (`meta`).

Versions: R metafor 5.3-4, Python metafor, Julia Metafor. The data come from the metadat package in R and from its Python and Julia companions.

## Steps

1. Keep the studies with no missing value in any of the seven moderators (41 of 48). All models must be fitted to the same studies, or their likelihoods cannot be compared.
2. List all 2^7 = 128 subsets of the moderators (main effects only) and fit each model with `method = "ML"`.
3. Compute AICc for each model from its log-likelihood, and from it the difference to the best model and the Akaike weight.
4. Rank the models and look at the best ones.
5. Sum the weights of the models that contain each moderator (its importance).
6. Average the coefficients over all models with the weights, and compute a standard error that includes the disagreement between models.
7. Predict the average effect for one profile of moderator values from every model and average those predictions in the same way.

### R

```r
# All-subsets model selection and multimodel inference for a meta-regression, written out by hand
# (48 studies on writing-to-learn interventions, 7 candidate moderators, 128 models)
library(metafor)

dat <- dat.bangertdrowns2004   # from the metadat package
mods <- c("length", "wic", "feedback", "info", "pers", "imag", "meta")
dat <- dat[complete.cases(dat[mods]), ]   # every model must use the same studies
nrow(dat)

# All 2^7 = 128 subsets of the moderators (model 1 has none, model 128 has all seven)
subsets <- lapply(0:127, function(i) mods[bitwAnd(i, 2^(0:6)) > 0])
label <- sapply(subsets, function(s) if (length(s)) paste(s, collapse = " + ") else "1")

# Fit each model by maximum likelihood (REML likelihoods are not comparable across sets of moderators)
fits <- lapply(label, function(l) rma(yi, vi, mods = as.formula(paste("~", l)), data = dat, method = "ML"))

# AICc: AIC with a small-sample correction; npar counts the coefficients and tau^2
aicc_of <- function(fit) {
  npar <- length(coef(fit)) + 1
  -2 * as.numeric(logLik(fit)) + 2 * npar + 2 * npar * (npar + 1) / (fit$k - npar - 1)
}
aicc <- sapply(fits, aicc_of)

# Akaike weights: relative support for each model within this set
delta <- aicc - min(aicc)
w <- exp(-delta / 2) / sum(exp(-delta / 2))
ord <- order(aicc)
top10 <- data.frame(model = label[ord], AICc = aicc[ord], delta = delta[ord], weight = w[ord])[1:10, ]
top10
best <- fits[[ord[1]]]
best

# Importance of a moderator: the summed weight of the models that contain it
importance <- sapply(mods, function(m) sum(w[sapply(subsets, function(s) m %in% s)]))
sort(importance, decreasing = TRUE)

# Model-averaged coefficients: a moderator that is not in a model has coefficient 0 (and variance 0) there
terms <- c("intrcpt", mods)
B <- V <- matrix(0, nrow = 128, ncol = 8, dimnames = list(NULL, terms))
for (i in 1:128) {
  B[i, c("intrcpt", subsets[[i]])] <- coef(fits[[i]])
  V[i, c("intrcpt", subsets[[i]])] <- fits[[i]]$se^2
}
avg <- colSums(w * B)
# unconditional standard error (Buckland, Burnham and Augustin 1997): adds the spread of the estimates across models
avg_se <- colSums(w * sqrt(V + sweep(B, 2, avg)^2))
# the same idea in its later form (Burnham and Anderson 2004): average the variances, then take the root
avg_se2 <- sqrt(colSums(w * (V + sweep(B, 2, avg)^2)))
averaged <- data.frame(estimate = avg, se = avg_se, se2 = avg_se2, ci.lb = avg - qnorm(0.975) * avg_se, ci.ub = avg + qnorm(0.975) * avg_se)
averaged

# Multimodel prediction for one profile of moderator values (our own choice of profile)
new <- c(length = 10, wic = 1, feedback = 1, info = 0, pers = 1, imag = 0, meta = 1)
pr <- t(sapply(1:128, function(i) {
  p <- if (length(subsets[[i]])) predict(fits[[i]], newmods = unname(new[subsets[[i]]])) else predict(fits[[i]])
  c(p$pred, p$se)
}))
mm_pred <- sum(w * pr[, 1])
mm_se <- sum(w * sqrt(pr[, 2]^2 + (pr[, 1] - mm_pred)^2))
mm_se2 <- sqrt(sum(w * (pr[, 2]^2 + (pr[, 1] - mm_pred)^2)))
c(pred = mm_pred, se = mm_se, se2 = mm_se2, ci.lb = mm_pred - qnorm(0.975) * mm_se, ci.ub = mm_pred + qnorm(0.975) * mm_se)

# Figures (base R graphics): AICc of all models in rank order, and the importance of each moderator
png("aicc_R.png", width = 7, height = 5, units = "in", res = 150)
plot(1:128, aicc[ord], pch = 19, cex = 0.6, xlab = "Model rank", ylab = "AICc")
abline(h = min(aicc) + 2, lty = 2)
dev.off()
png("importance_R.png", width = 7, height = 5, units = "in", res = 150)
par(mar = c(5, 6, 2, 2))
barplot(sort(importance), horiz = TRUE, las = 1, xlim = c(0, 1), xlab = "Importance (summed Akaike weight)")
abline(v = 0.8, lty = 2)
dev.off()
```

### Python

```python
# All-subsets model selection and multimodel inference for a meta-regression, written out by hand
# (48 studies on writing-to-learn interventions, 7 candidate moderators, 128 models)
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf

dat = metadat.load("dat.bangertdrowns2004", as_frame=True)
mods = ["length", "wic", "feedback", "info", "pers", "imag", "meta"]
dat = dat.dropna(subset=mods).reset_index(drop=True)   # every model must use the same studies
print(len(dat))

# All 2^7 = 128 subsets of the moderators (model 1 has none, model 128 has all seven)
subsets = [[m for j, m in enumerate(mods) if (i >> j) & 1] for i in range(128)]
label = [" + ".join(s) if s else "1" for s in subsets]

# Fit each model by maximum likelihood (REML likelihoods are not comparable across sets of moderators)
fits = [mf.rma("yi", "vi", mods="~ " + l, data=dat, method="ML") for l in label]

# AICc: AIC with a small-sample correction; npar counts the coefficients and tau^2
def aicc_of(fit):
    npar = len(np.ravel(fit.beta)) + 1
    return -2 * float(mf.logLik(fit)) + 2 * npar + 2 * npar * (npar + 1) / (fit.k - npar - 1)
aicc = np.array([aicc_of(f) for f in fits])

# Akaike weights: relative support for each model within this set
delta = aicc - aicc.min()
w = np.exp(-delta / 2) / np.exp(-delta / 2).sum()
order = np.argsort(aicc, kind="stable")
top10 = pd.DataFrame({"model": [label[i] for i in order], "AICc": aicc[order], "delta": delta[order], "weight": w[order]}).head(10)
print(top10)
best = fits[order[0]]
print(best)

# Importance of a moderator: the summed weight of the models that contain it
importance = pd.Series({m: sum(w[i] for i, s in enumerate(subsets) if m in s) for m in mods})
print(importance.sort_values(ascending=False))

# Model-averaged coefficients: a moderator that is not in a model has coefficient 0 (and variance 0) there
terms = ["intrcpt"] + mods
B = np.zeros((128, 8)); V = np.zeros((128, 8))
for i, s in enumerate(subsets):
    cols = [0] + [1 + mods.index(m) for m in s]
    B[i, cols] = np.ravel(fits[i].beta)
    V[i, cols] = np.ravel(fits[i].se) ** 2
avg = w @ B
# unconditional standard error (Buckland, Burnham and Augustin 1997): adds the spread of the estimates across models
avg_se = w @ np.sqrt(V + (B - avg) ** 2)
# the same idea in its later form (Burnham and Anderson 2004): average the variances, then take the root
avg_se2 = np.sqrt(w @ (V + (B - avg) ** 2))
averaged = pd.DataFrame({"estimate": avg, "se": avg_se, "se2": avg_se2, "ci.lb": avg - 1.959963984540054 * avg_se, "ci.ub": avg + 1.959963984540054 * avg_se}, index=terms)
print(averaged)

# Multimodel prediction for one profile of moderator values (our own choice of profile)
new = {"length": 10, "wic": 1, "feedback": 1, "info": 0, "pers": 1, "imag": 0, "meta": 1}
pr = np.zeros((128, 2))
for i, s in enumerate(subsets):
    p = mf.predict(fits[i], newmods=[new[m] for m in s]) if s else mf.predict(fits[i])
    pr[i] = [np.ravel(p.pred)[0], np.ravel(p.se)[0]]
mm_pred = w @ pr[:, 0]
mm_se = w @ np.sqrt(pr[:, 1] ** 2 + (pr[:, 0] - mm_pred) ** 2)
mm_se2 = np.sqrt(w @ (pr[:, 1] ** 2 + (pr[:, 0] - mm_pred) ** 2))
print(mm_pred, mm_se, mm_se2, mm_pred - 1.959963984540054 * mm_se, mm_pred + 1.959963984540054 * mm_se)

# Figures (matplotlib): AICc of all models in rank order, and the importance of each moderator
fig, ax = plt.subplots(figsize=(7, 5))
ax.plot(np.arange(1, 129), aicc[order], "o", color="black", markersize=3)
ax.axhline(aicc.min() + 2, color="black", linestyle="--", linewidth=1)
ax.set_xlabel("Model rank"); ax.set_ylabel("AICc")
fig.savefig("aicc_Python.png", dpi=150); plt.close(fig)
imp = importance.sort_values()
fig, ax = plt.subplots(figsize=(7, 5))
ax.barh(imp.index, imp.values, color="lightgray", edgecolor="black")
ax.axvline(0.8, color="black", linestyle="--", linewidth=1)
ax.set_xlim(0, 1); ax.set_xlabel("Importance (summed Akaike weight)")
fig.savefig("importance_Python.png", dpi=150); plt.close(fig)
```

### Julia

```julia
# All-subsets model selection and multimodel inference for a meta-regression, written out by hand
# (48 studies on writing-to-learn interventions, 7 candidate moderators, 128 models)
using Metafor, Metadat, CairoMakie   # CairoMakie draws the figures

dat = Metadat.dat_bangertdrowns2004()
mods = ["length", "wic", "feedback", "info", "pers", "imag", "meta"]
keep = [all(m -> !ismissing(dat[Symbol(m)][i]), mods) for i in eachindex(dat.yi)]
dat = map(col -> col[keep], dat)   # every model must use the same studies
println(length(dat.yi))

# All 2^7 = 128 subsets of the moderators (model 1 has none, model 128 has all seven)
subsets = [[m for (j, m) in enumerate(mods) if (i >> (j - 1)) & 1 == 1] for i in 0:127]
label = [isempty(s) ? "1" : join(s, " + ") for s in subsets]

# Fit each model by maximum likelihood (REML likelihoods are not comparable across sets of moderators)
fits = [rma(dat.yi, dat.vi; mods = "~ " * l, data = dat, method = "ML") for l in label]

# AICc: AIC with a small-sample correction; npar counts the coefficients and tau^2
function aicc_of(fit)
    npar = length(fit.beta) + 1
    -2 * logLik(fit) + 2 * npar + 2 * npar * (npar + 1) / (fit.k - npar - 1)
end
aicc = [aicc_of(f) for f in fits]

# Akaike weights: relative support for each model within this set
delta = aicc .- minimum(aicc)
w = exp.(-delta ./ 2) ./ sum(exp.(-delta ./ 2))
ord = sortperm(aicc)
top10 = [(model = label[i], AICc = aicc[i], delta = delta[i], weight = w[i]) for i in ord[1:10]]
foreach(println, top10)
best = fits[ord[1]]
println(best)

# Importance of a moderator: the summed weight of the models that contain it
importance = [sum(w[i] for i in 1:128 if m in subsets[i]) for m in mods]
foreach(i -> println(mods[i], "  ", importance[i]), sortperm(importance; rev = true))

# Model-averaged coefficients: a moderator that is not in a model has coefficient 0 (and variance 0) there
terms = vcat("intrcpt", mods)
B = zeros(128, 8); V = zeros(128, 8)
for (i, s) in enumerate(subsets)
    cols = vcat(1, [1 + findfirst(==(m), mods) for m in s])
    B[i, cols] = vec(fits[i].beta)
    V[i, cols] = vec(fits[i].se) .^ 2
end
avg = vec(w' * B)
# unconditional standard error (Buckland, Burnham and Augustin 1997): adds the spread of the estimates across models
avg_se = vec(w' * sqrt.(V .+ (B .- avg') .^ 2))
# the same idea in its later form (Burnham and Anderson 2004): average the variances, then take the root
avg_se2 = vec(sqrt.(w' * (V .+ (B .- avg') .^ 2)))
z = 1.959963984540054
foreach(j -> println(terms[j], "  ", avg[j], "  ", avg_se[j], "  ", avg_se2[j], "  ", avg[j] - z * avg_se[j], "  ", avg[j] + z * avg_se[j]), 1:8)

# Multimodel prediction for one profile of moderator values (our own choice of profile)
new = Dict("length" => 10, "wic" => 1, "feedback" => 1, "info" => 0, "pers" => 1, "imag" => 0, "meta" => 1)
pr = zeros(128, 2)
for (i, s) in enumerate(subsets)
    p = isempty(s) ? predict(fits[i]) : predict(fits[i]; newmods = reshape([new[m] for m in s], 1, :))
    pr[i, :] = [first(p.pred), first(p.se)]
end
mm_pred = sum(w .* pr[:, 1])
mm_se = sum(w .* sqrt.(pr[:, 2] .^ 2 .+ (pr[:, 1] .- mm_pred) .^ 2))
mm_se2 = sqrt(sum(w .* (pr[:, 2] .^ 2 .+ (pr[:, 1] .- mm_pred) .^ 2)))
println((mm_pred, mm_se, mm_se2, mm_pred - z * mm_se, mm_pred + z * mm_se))

# Figures (CairoMakie): AICc of all models in rank order, and the importance of each moderator
fig = Figure(size = (700, 500))
ax = Axis(fig[1, 1]; xlabel = "Model rank", ylabel = "AICc")
scatter!(ax, 1:128, aicc[ord]; color = :black, markersize = 6)
hlines!(ax, [minimum(aicc) + 2]; color = :black, linestyle = :dash)
save("aicc_Julia.png", fig)
io = sortperm(importance)
fig = Figure(size = (700, 500))
ax = Axis(fig[1, 1]; xlabel = "Importance (summed Akaike weight)", yticks = (1:7, mods[io]))
barplot!(ax, 1:7, importance[io]; direction = :x, color = :lightgray, strokecolor = :black, strokewidth = 1)
vlines!(ax, [0.8]; color = :black, linestyle = :dash)
xlims!(ax, 0, 1)
save("importance_Julia.png", fig)
```

## Results

### The ten best models (R 5.3-4 values)

| Rank | Moderators in the model | AICc | Difference from the best | Akaike weight |
|---|---|---|---|---|
| 1 | `~ imag` | 13.5022 | 0.0000 | 0.0671 |
| 2 | `~ imag + meta` | 13.5045 | 0.0023 | 0.0670 |
| 3 | `~ feedback + imag` | 14.0031 | 0.5009 | 0.0522 |
| 4 | `~ length + imag` | 14.1309 | 0.6287 | 0.0490 |
| 5 | `~ feedback + imag + meta` | 14.4343 | 0.9321 | 0.0421 |
| 6 | `~ wic + imag + meta` | 14.7483 | 1.2461 | 0.0360 |
| 7 | `~ feedback + pers + imag` | 14.9866 | 1.4844 | 0.0319 |
| 8 | `~ pers + imag` | 15.0582 | 1.5559 | 0.0308 |
| 9 | `~ length + imag + meta` | 15.2106 | 1.7084 | 0.0285 |
| 10 | `~ wic + imag` | 15.4107 | 1.9085 | 0.0258 |

The ten best models together carry 43 percent of the total weight, and 10 of the 128 models lie within 2 AICc units of the best one.

### Figure: AICc of all 128 models

| R | Python | Julia |
|---|---|---|
| ![R AICc plot](aicc_R.png) | ![Python AICc plot](aicc_Python.png) | ![Julia AICc plot](aicc_Julia.png) |

Models in rank order, best on the left. The dashed line is 2 units above the smallest AICc.

### Figure: importance of the moderators

| R | Python | Julia |
|---|---|---|
| ![R importance plot](importance_R.png) | ![Python importance plot](importance_Python.png) | ![Julia importance plot](importance_Julia.png) |

The dashed line at 0.8 is a common rule of thumb for a moderator that deserves attention. It is a guide, not a test.

### Model-averaged coefficients (R 5.3-4 values, 1997 form of the standard error)

| Term | Estimate | Standard error | 95% interval | Importance |
|---|---|---|---|---|
| Intercept | 0.1084 | 0.0956 | -0.0790 to 0.2958 | 1 (in every model) |
| length | 0.0023 | 0.0041 | -0.0058 to 0.0104 | 0.326 |
| wic | -0.0170 | 0.0393 | -0.0941 to 0.0601 | 0.264 |
| feedback | 0.0366 | 0.0607 | -0.0824 to 0.1556 | 0.367 |
| info | -0.0183 | 0.0516 | -0.1195 to 0.0829 | 0.242 |
| pers | 0.0132 | 0.0447 | -0.0743 to 0.1008 | 0.291 |
| imag | 0.3512 | 0.1895 | -0.0203 to 0.7226 | 0.848 |
| meta | 0.0512 | 0.0767 | -0.0991 to 0.2015 | 0.424 |

### AICc of the ten best models

| AICc of the ten best models | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| 1. `~ imag` | 13.5022 | 13.5022 | 13.5022 | 2.7e-14 | ok |
| 2. `~ imag + meta` | 13.5045 | 13.5045 | 13.5045 | 3.0e-14 | ok |
| 3. `~ feedback + imag` | 14.0031 | 14.0031 | 14.0031 | 1.6e-14 | ok |
| 4. `~ length + imag` | 14.1309 | 14.1309 | 14.1309 | 3.6e-14 | ok |
| 5. `~ feedback + imag + meta` | 14.4343 | 14.4343 | 14.4343 | 9.2e-14 | ok |
| 6. `~ wic + imag + meta` | 14.7483 | 14.7483 | 14.7483 | 3.6e-14 | ok |
| 7. `~ feedback + pers + imag` | 14.9866 | 14.9866 | 14.9866 | 2.0e-14 | ok |
| 8. `~ pers + imag` | 15.0582 | 15.0582 | 15.0582 | 3.9e-14 | ok |
| 9. `~ length + imag + meta` | 15.2106 | 15.2106 | 15.2106 | 2.3e-14 | ok |
| 10. `~ wic + imag` | 15.4107 | 15.4107 | 15.4107 | 1.2e-14 | ok |
| Sum of AICc over all 128 models | 2510.5 | 2510.5 | 2510.5 | 4.5e-13 | ok |
| Largest AICc of the 128 models | 27.6767 | 27.6767 | 27.6767 | 6.8e-14 | ok |

### Akaike weights of the ten best models

| Akaike weights of the ten best models | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| 1. `~ imag` | 0.0670569 | 0.0670569 | 0.0670569 | 8.0e-16 | ok |
| 2. `~ imag + meta` | 0.0669809 | 0.0669809 | 0.0669809 | 1.1e-15 | ok |
| 3. `~ feedback + imag` | 0.0522004 | 0.0522004 | 0.0522004 | 1.9e-16 | ok |
| 4. `~ length + imag` | 0.0489692 | 0.0489692 | 0.0489692 | 7.8e-16 | ok |
| 5. `~ feedback + imag + meta` | 0.0420768 | 0.0420768 | 0.0420768 | 1.2e-15 | ok |
| 6. `~ wic + imag + meta` | 0.0359633 | 0.0359633 | 0.0359633 | 1.5e-16 | ok |
| 7. `~ feedback + pers + imag` | 0.0319235 | 0.0319235 | 0.0319235 | 4.2e-16 | ok |
| 8. `~ pers + imag` | 0.0308017 | 0.0308017 | 0.0308017 | 5.0e-16 | ok |
| 9. `~ length + imag + meta` | 0.0285415 | 0.0285415 | 0.0285415 | 1.7e-16 | ok |
| 10. `~ wic + imag` | 0.0258238 | 0.0258238 | 0.0258238 | 1.5e-16 | ok |

### Best model (ML fit)

| Best model (ML fit) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept | 0.143887 | 0.143887 | 0.143887 | 1.7e-16 | ok |
| Intercept: standard error | 0.0346905 | 0.0346905 | 0.0346905 | 2.1e-17 | ok |
| Coefficient of `imag` | 0.443716 | 0.443716 | 0.443716 | 1.1e-16 | ok |
| Its standard error | 0.144232 | 0.144232 | 0.144232 | 2.5e-16 | ok |
| Its p value | 0.00209518 | 0.00209518 | 0.00209518 | 3.0e-18 | ok |
| tau^2 (residual, ML) | 0.00877766 | 0.00877766 | 0.00877766 | 3.5e-18 | ok |
| QE | 57.8357 | 57.8357 | 57.8357 | 2.8e-14 | ok |
| Log-likelihood | -3.4268 | -3.4268 | -3.4268 | 9.3e-15 | ok |

### Importance of each moderator

| Importance of each moderator | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| `imag` | 0.847824 | 0.847824 | 0.847824 | 2.2e-16 | ok |
| `meta` | 0.424365 | 0.424365 | 0.424365 | 6.1e-16 | ok |
| `feedback` | 0.367132 | 0.367132 | 0.367132 | 1.1e-15 | ok |
| `length` | 0.325539 | 0.325539 | 0.325539 | 1.6e-15 | ok |
| `pers` | 0.291322 | 0.291322 | 0.291322 | 1.1e-15 | ok |
| `wic` | 0.264263 | 0.264263 | 0.264263 | 6.7e-16 | ok |
| `info` | 0.241566 | 0.241566 | 0.241566 | 1.9e-16 | ok |

### Model-averaged coefficients

| Model-averaged coefficients | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Intercept: estimate | 0.108404 | 0.108404 | 0.108404 | 1.9e-16 | ok |
| Intercept: standard error (1997 form) | 0.0956134 | 0.0956134 | 0.0956134 | 1.1e-16 | ok |
| Intercept: standard error (2004 form) | 0.103105 | 0.103105 | 0.103105 | 2.5e-16 | ok |
| length: estimate | 0.00227214 | 0.00227214 | 0.00227214 | 5.2e-18 | ok |
| length: standard error (1997 form) | 0.00413835 | 0.00413835 | 0.00413835 | 6.9e-18 | ok |
| length: standard error (2004 form) | 0.00501893 | 0.00501893 | 0.00501893 | 7.8e-18 | ok |
| wic: estimate | -0.017004 | -0.017004 | -0.017004 | 8.0e-17 | ok |
| wic: standard error (1997 form) | 0.0393368 | 0.0393368 | 0.0393368 | 6.2e-17 | ok |
| wic: standard error (2004 form) | 0.054466 | 0.054466 | 0.054466 | 6.9e-18 | ok |
| feedback: estimate | 0.0366037 | 0.0366037 | 0.0366037 | 1.3e-16 | ok |
| feedback: standard error (1997 form) | 0.0607114 | 0.0607114 | 0.0607114 | 7.6e-17 | ok |
| feedback: standard error (2004 form) | 0.0689264 | 0.0689264 | 0.0689264 | 9.7e-17 | ok |
| info: estimate | -0.0182717 | -0.0182717 | -0.0182717 | 5.9e-17 | ok |
| info: standard error (1997 form) | 0.0516306 | 0.0516306 | 0.0516306 | 2.1e-17 | ok |
| info: standard error (2004 form) | 0.0799113 | 0.0799113 | 0.0799113 | 1.4e-16 | ok |
| pers: estimate | 0.0132443 | 0.0132443 | 0.0132443 | 8.7e-17 | ok |
| pers: standard error (1997 form) | 0.0446786 | 0.0446786 | 0.0446786 | 8.3e-17 | ok |
| pers: standard error (2004 form) | 0.068788 | 0.068788 | 0.068788 | 5.6e-17 | ok |
| imag: estimate | 0.351153 | 0.351153 | 0.351153 | 5.0e-16 | ok |
| imag: standard error (1997 form) | 0.18953 | 0.18953 | 0.18953 | 2.5e-16 | ok |
| imag: standard error (2004 form) | 0.201648 | 0.201648 | 0.201648 | 4.7e-16 | ok |
| meta: estimate | 0.0512014 | 0.0512014 | 0.0512014 | 1.3e-16 | ok |
| meta: standard error (1997 form) | 0.0767002 | 0.0767002 | 0.0767002 | 6.9e-17 | ok |
| meta: standard error (2004 form) | 0.0852895 | 0.0852895 | 0.0852895 | 2.8e-17 | ok |

### Multimodel prediction

The profile is our own choice: a treatment of 10 weeks with writing in class, feedback, personal writing and metacognitive prompts, and without
informational or imaginative components (`length = 10, wic = 1, feedback = 1, info = 0, pers = 1, imag = 0, meta = 1`).

| Multimodel prediction | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Predicted value | 0.21517 | 0.21517 | 0.21517 | 5.3e-16 | ok |
| Standard error (1997 form) | 0.089429 | 0.089429 | 0.089429 | 5.6e-17 | ok |
| Standard error (2004 form) | 0.100245 | 0.100245 | 0.100245 | 5.1e-16 | ok |

With the 1997 form of the standard error the 95% interval is 0.0399 to 0.3904.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 64 quantities. The largest absolute difference from R is
4.5e-13; no quantity differs by more than 1e-6. The tolerance of the check column is 1e-6. Over all 128 models, the largest difference in AICc between R and
either other language is 9.2e-14, and the ranking of the 128 models is the same in all three languages.
Every value was produced by the scripts in this folder (`modsel.R`, `modsel.py`, `modsel.jl`) and written to `results_R.json`,
`results_Python.json` and `results_Julia.json`. The figures were drawn with base R graphics, matplotlib and CairoMakie; they are not
package plot functions.

Two further checks were run in R only (`check_mumin.R`, results in `check_mumin.json`):

- The hand formula for AICc agrees with the AICc that `fitstats` reports, to 3.6e-15 over the 128 models.
- The MuMIn package (version 1.48.19; `dredge`, `sw` and `model.avg` on the full model) gives the same AICc values (largest difference
  5.0e-14), the same weights (3.4e-16), the same importance values (6.9e-16) and the same
  full-average coefficients (5.6e-17). Its standard errors equal our 2004 form (8.3e-17) and differ from our
  1997 form by up to 0.0283. The glmulti package was not installed and was not checked.

## What differs from the R packages

- **No package does the search.** The 128 models are listed and fitted in a loop. This is exhaustive and exact for main effects of seven
  moderators. glmulti also offers a genetic algorithm for candidate sets too large to enumerate, and both packages can include
  interactions and restrict the set; none of that is written here.
- **Two standard errors are shown.** For a model-averaged quantity with estimate b_i and standard error s_i in model i, weight w_i and average b,
  the 1997 form (Buckland, Burnham and Augustin) is the weighted mean of sqrt(s_i^2 + (b_i - b)^2), and the 2004 form (Burnham and Anderson)
  is the square root of the weighted mean of s_i^2 + (b_i - b)^2. The second is never smaller than the first. MuMIn reports the 2004 form by default.
- **Full averages.** A moderator that is absent from a model counts with coefficient 0 and variance 0 in that model, so coefficients of
  weakly supported moderators are shrunk towards zero. Averaging only over the models that contain the moderator (a conditional average)
  gives larger values and answers a different question.
- **Normal intervals.** The intervals use the normal quantile 1.96. The R packages may use other reference distributions, so their interval bounds can differ slightly.
- **No helper functions for plots or tables.** The two figures and the tables are built from the vectors `aicc`, `w` and `importance`.

## How to read it

- **Why ML and not REML.** A REML likelihood depends on the fixed effects in the model, so REML fits with different moderators cannot be
  compared by an information criterion. All 128 models are therefore fitted by maximum likelihood. After choosing a model, refit it by REML for reporting.
- **AICc.** AICc is AIC with a correction that matters when the number of studies is small relative to the number of parameters, as it is
  here (41 studies, up to 9 parameters). Smaller is better. Only differences between models fitted to the same data mean anything.
- **No clear winner.** The best model has `imag` as its only moderator, but the model `~ imag + meta` is only 0.002 AICc units
  behind, and the best model has a weight of just 0.067. In these data, about 7 percent of the support goes to the top model,
  so reporting it alone would hide most of the uncertainty about which model is right.
- **Importance.** `imag` has an importance of 0.85: models that contain it carry 85 percent of the weight. No other moderator
  exceeds 0.42. With seven moderators that each appear in half of the models, a moderator with no relation to the outcome
  still gets an importance well above zero (the weakest ones here have 0.24 to 0.29), so small values are not evidence for an effect.
- **Model-averaged coefficients.** The averaged coefficient of `imag` is 0.3512, smaller than its value in the best model
  (0.4437), because models without it pull the average towards zero. Its interval (-0.0203 to 0.7226)
  includes zero once model uncertainty is counted, although the coefficient is significant within the best model (p = 0.0021).
  The within-model p value ignores that the model was selected from 128.
- **Multimodel prediction.** For the chosen profile the predicted average effect is 0.2152 with standard error 0.0894. Each model contributes its own
  prediction, including models that ignore some of the profile's values.
- **Look at the data behind the leading moderator.** Only 2 of the 41 studies have imaginative components (`imag = 1`). The moderator with by far
  the highest importance therefore rests on 2 studies, and its coefficient is the difference between those 2 and the other 39. An information
  criterion does not warn about this; a table of the moderator does (yes counts among the 41 studies: `wic` 31, `feedback` 26, `info` 39, `pers` 18, `imag` 2, `meta` 14).
- **Limits.** The ranking is a description of this candidate set and these data, not a test of hypotheses. The candidate
  set contains main effects only; interactions and non-linear terms were not considered.

Inspired by the tip "Model Selection using the glmulti and MuMIn Packages" on the metafor project website
(https://www.metafor-project.org/doku.php/tips:model_selection_with_glmulti_and_mumin); see the original for the R version.
