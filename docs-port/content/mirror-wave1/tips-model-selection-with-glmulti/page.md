# Model selection with an all-subsets search (replaces the glmulti page)

## Description

This page replaces an older page about model selection in meta-regression with the `glmulti` R package; the metafor project website marks that page as outdated and superseded by a later one. `glmulti` is an R package that searches
through combinations of moderators and ranks them by an information criterion. Neither metafor for Python nor metafor for Julia has an equivalent, and this page does not call `glmulti`. It shows instead what the technique amounts to
for a small set of moderators and how to do it in all three languages with an ordinary loop over `rma()` fits: fit every subset of the candidate moderators by maximum likelihood, compute AICc, convert the differences to Akaike weights, and sum
the weights to judge how important each moderator is. The same code, apart from syntax, runs in R metafor 5.3-4, metafor for Python and metafor for Julia.

The example uses the BCG vaccine trials (13 trials, log risk ratio; Python `metadat.load("dat.bcg")`, Julia `Metadat.dat_bcg()`) with three candidate moderators: absolute latitude (`ablat`), publication year (`year`) and allocation method (`alloc`, three levels). With three
terms there are eight models, including the model with no moderator. Larger searches (many terms, interactions) need a smarter search than a full enumeration, which is where `glmulti` and similar tools help; they are not available here.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Compute log risk ratios with `escalc`.
2. List all subsets of the three moderators (eight models, from none to all three).
3. Fit each by ML (REML likelihoods of models with different fixed effects are not comparable) and extract the log-likelihood and the number of parameters (coefficients plus tau^2).
4. Compute AICc, the difference to the best model, and the Akaike weights; sum the weights per term.
5. Compare the numbers across languages.

### R

```r
# All-subsets model selection by AICc for a meta-regression, written with a plain loop (the BCG vaccine trials)
library(metafor)
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)

terms <- c("ablat", "year", "alloc")
subsets <- c(list(character(0)), unlist(lapply(1:3, function(m) combn(terms, m, simplify = FALSE)), recursive = FALSE))

fit_one <- function(s) {
  if (length(s) == 0) rma(yi, vi, data = dat, method = "ML")
  else rma(yi, vi, mods = as.formula(paste("~", paste(s, collapse = " + "))), data = dat, method = "ML")
}
fits <- lapply(subsets, fit_one)

# ML log-likelihood, number of parameters (coefficients plus tau^2) and AICc
ll   <- sapply(fits, function(f) as.numeric(logLik(f)))
npar <- sapply(fits, function(f) f$p + 1)
k    <- nrow(dat)
aicc <- -2 * ll + 2 * npar + 2 * npar * (npar + 1) / (k - npar - 1)

delta <- aicc - min(aicc)
w     <- exp(-delta / 2) / sum(exp(-delta / 2))          # Akaike weights
label <- sapply(subsets, function(s) if (length(s) == 0) "(none)" else paste(s, collapse = " + "))
tab <- data.frame(model = label, npar, logLik = ll, AICc = aicc, delta, weight = w)
tab[order(tab$AICc), ]

# Importance of each term: the summed weight of the models that contain it
sapply(terms, function(t) sum(w[sapply(subsets, function(s) t %in% s)]))
```

### Python

```python
# All-subsets model selection by AICc for a meta-regression, written with a plain loop (the BCG vaccine trials)
from itertools import combinations
import numpy as np
import metadat
import metafor as mf

dat = metadat.load("dat.bcg", as_frame=True)
dat = mf.escalc(measure="RR", ai=dat["tpos"], bi=dat["tneg"], ci=dat["cpos"], di=dat["cneg"], data=dat)

terms = ["ablat", "year", "alloc"]
subsets = [()] + [s for m in (1, 2, 3) for s in combinations(terms, m)]

def fit_one(s):
    if len(s) == 0:
        return mf.rma(dat["yi"], dat["vi"], method="ML")
    return mf.rma(dat["yi"], dat["vi"], mods="~ " + " + ".join(s), data=dat, method="ML")
fits = [fit_one(s) for s in subsets]

# ML log-likelihood, number of parameters (coefficients plus tau^2) and AICc
ll   = np.array([float(mf.logLik(f)) for f in fits])
npar = np.array([int(f.p) + 1 for f in fits])
k    = len(dat["yi"])
aicc = -2 * ll + 2 * npar + 2 * npar * (npar + 1) / (k - npar - 1)

delta = aicc - aicc.min()
w     = np.exp(-delta / 2) / np.exp(-delta / 2).sum()    # Akaike weights
label = ["(none)" if len(s) == 0 else " + ".join(s) for s in subsets]
for i in np.argsort(aicc):
    print(f"{label[i]:24s} {npar[i]} {ll[i]:9.4f} {aicc[i]:9.4f} {delta[i]:8.4f} {w[i]:7.4f}")

# Importance of each term: the summed weight of the models that contain it
importance = {t: float(sum(w[i] for i, s in enumerate(subsets) if t in s)) for t in terms}
print(importance)
```

### Julia

```julia
# All-subsets model selection by AICc for a meta-regression, written with a plain loop (the BCG vaccine trials)
using Metafor, Metadat

bcg = Metadat.dat_bcg()
dat = escalc("RR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg, data = bcg)

terms = ["ablat", "year", "alloc"]
subsets = vcat([String[]], [terms[[i for i in 1:3 if (b >> (i - 1)) & 1 == 1]] for m in 1:3 for b in 1:7 if count_ones(b) == m])   # all non-empty subsets, by size

fit_one(s) = isempty(s) ? rma(dat.yi, dat.vi; method = "ML") :
             rma(dat.yi, dat.vi; mods = "~ " * join(s, " + "), data = dat, method = "ML")
fits = [fit_one(s) for s in subsets]

# ML log-likelihood, number of parameters (coefficients plus tau^2) and AICc
ll   = [Float64(logLik(f)) for f in fits]
npar = [Int(f.p) + 1 for f in fits]
k    = length(dat.yi)
aicc = -2 .* ll .+ 2 .* npar .+ 2 .* npar .* (npar .+ 1) ./ (k .- npar .- 1)

delta = aicc .- minimum(aicc)
w     = exp.(-delta ./ 2) ./ sum(exp.(-delta ./ 2))      # Akaike weights
label = [isempty(s) ? "(none)" : join(s, " + ") for s in subsets]
for i in sortperm(aicc)
    println(rpad(label[i], 24), npar[i], " ", round(ll[i]; digits = 4), " ", round(aicc[i]; digits = 4), " ", round(delta[i]; digits = 4), " ", round(w[i]; digits = 4))
end

# Importance of each term: the summed weight of the models that contain it
importance = Dict(t => sum(w[i] for (i, s) in enumerate(subsets) if t in s) for t in terms)
println(importance)
```

These snippets run on their own once the package and the data package are installed. The scripts that produced the saved results (`selection.R`, `selection.py`, `selection.jl`) run these snippets and additionally write the numbers
to a results file.

## Results

Ranked by AICc, the best model has `ablat` as its only moderator (AICc 24.0380, weight 0.8306); the runner-up has `ablat + year` (AICc 28.2922, weight 0.0990). The summed weights are 0.9414 for `ablat`, 0.1238 for `year` and 0.0142 for `alloc`. These are the R 5.3-4 values.

### AICc of the eight models (ML fits, best first in R)

| AICc of the eight models (ML fits, best first in R) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| ablat | 24.038 | 24.038 | 24.038 | 5.0e-14 | ok |
| ablat + year | 28.2922 | 28.2922 | 28.2922 | 4.6e-14 | ok |
| (none) | 30.5302 | 30.5302 | 30.5302 | 2.8e-14 | ok |
| year | 31.1388 | 31.1388 | 31.1388 | 6.0e-14 | ok |
| ablat + alloc | 32.5984 | 32.5984 | 32.5984 | 1.4e-14 | ok |
| alloc | 36.3563 | 36.3563 | 36.3563 | 3.6e-14 | ok |
| year + alloc | 38.2772 | 38.2772 | 38.2772 | 2.8e-14 | ok |
| ablat + year + alloc | 39.8412 | 39.8412 | 39.8412 | 2.8e-14 | ok |

### Akaike weights

| Akaike weights | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| ablat | 0.830597 | 0.830597 | 0.830597 | 1.8e-15 | ok |
| ablat + year | 0.0989909 | 0.0989909 | 0.0989909 | 1.3e-15 | ok |
| (none) | 0.0323323 | 0.0323323 | 0.0323323 | 6.9e-17 | ok |
| year | 0.0238492 | 0.0238492 | 0.0238492 | 4.4e-16 | ok |
| ablat + alloc | 0.0114956 | 0.0114956 | 0.0114956 | 4.2e-17 | ok |
| alloc | 0.00175594 | 0.00175594 | 0.00175594 | 3.0e-18 | ok |
| year + alloc | 0.000672015 | 0.000672015 | 0.000672015 | 1.3e-18 | ok |
| ablat + year + alloc | 0.000307447 | 0.000307447 | 0.000307447 | 1.8e-18 | ok |

### Log-likelihood, parameter count and rank

| Log-likelihood, parameter count and rank | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| ablat: log-likelihood | -7.68567 | -7.68567 | -7.68567 | 3.6e-15 | ok |
| ablat: parameters | 3 | 3 | 3 | 0 | ok |
| ablat: rank by AICc | 1 | 1 | 1 | 0 | ok |
| ablat + year: log-likelihood | -7.64612 | -7.64612 | -7.64612 | 1.3e-14 | ok |
| ablat + year: parameters | 4 | 4 | 4 | 0 | ok |
| ablat + year: rank by AICc | 2 | 2 | 2 | 0 | ok |
| (none): log-likelihood | -12.6651 | -12.6651 | -12.6651 | 3.6e-14 | ok |
| (none): parameters | 2 | 2 | 2 | 0 | ok |
| (none): rank by AICc | 3 | 3 | 3 | 0 | ok |
| year: log-likelihood | -11.2361 | -11.2361 | -11.2361 | 6.4e-14 | ok |
| year: parameters | 3 | 3 | 3 | 0 | ok |
| year: rank by AICc | 4 | 4 | 4 | 0 | ok |
| ablat + alloc: log-likelihood | -7.01346 | -7.01346 | -7.01346 | 2.7e-15 | ok |
| ablat + alloc: parameters | 5 | 5 | 5 | 0 | ok |
| ablat + alloc: rank by AICc | 5 | 5 | 5 | 0 | ok |
| alloc: log-likelihood | -11.6781 | -11.6781 | -11.6781 | 3.2e-14 | ok |
| alloc: parameters | 4 | 4 | 4 | 0 | ok |
| alloc: rank by AICc | 6 | 6 | 6 | 0 | ok |
| year + alloc: log-likelihood | -9.8529 | -9.8529 | -9.8529 | 0 | ok |
| year + alloc: parameters | 5 | 5 | 5 | 0 | ok |
| year + alloc: rank by AICc | 7 | 7 | 7 | 0 | ok |
| ablat + year + alloc: log-likelihood | -6.9206 | -6.9206 | -6.9206 | 4.4e-15 | ok |
| ablat + year + alloc: parameters | 6 | 6 | 6 | 0 | ok |
| ablat + year + alloc: rank by AICc | 8 | 8 | 8 | 0 | ok |

### Importance of each term (summed weight of the models containing it)

| Importance of each term (summed weight of the models containing it) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| ablat | 0.941391 | 0.941391 | 0.941391 | 3.3e-16 | ok |
| year | 0.12382 | 0.12382 | 0.12382 | 1.2e-15 | ok |
| alloc | 0.014231 | 0.014231 | 0.014231 | 5.7e-17 | ok |

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 43 quantities. The largest absolute difference from R in any of them is 6.4e-14; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.

## How to read it

- **AICc, not AIC.** With 13 trials and up to six parameters the small-sample correction is large, and it penalises the bigger models heavily; that is why the model with all three terms ranks last despite the highest likelihood.
- **Weights are relative.** An Akaike weight is the support for a model within this set of eight. Change the candidate set and the weights change.
- **Term importance is a rough guide.** Summing weights across models is a common summary, but it depends on how many models contain each term; here each term appears in four of the eight models, so the sums are comparable.
- **Model selection is not inference.** The best-ranked model was chosen using the same data, so its p values and confidence intervals do not account for the selection. With 13 trials, treat a ranking as a description of this data set.
- **What differs from `glmulti`.** This is a complete enumeration with a fixed criterion and no interactions; `glmulti` can also search heuristically through large model sets and handle interactions. Neither is claimed to be reproduced here.

Inspired by the page "Model Selection using the glmulti Package (outdated)" on the metafor project website (https://www.metafor-project.org/doku.php/tips:model_selection_with_glmulti); see the original for the R version. The text, code and data handling here were written for this project.
