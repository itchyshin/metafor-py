# Numbers checked against R: Model selection with an all-subsets search (replaces the glmulti page)

```{raw} html
<p class="crumb"><a href="../index.html">R checks</a> / Model selection with an all-subsets search (replaces the glmulti page)</p>
```

This page is for readers who want to see how closely the numbers of [Model selection with an all-subsets search (replaces the glmulti page)](../../notes/model-selection-with-glmulti.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Model selection with an all-subsets search (replaces the glmulti page)](../../notes/model-selection-with-glmulti.md)

```{raw} html
<p class="count-line" data-n="43" data-big="6.4e-14" data-bad="0"><strong>Values listed on this page: 43</strong> (Python beside R, in the tables below). Largest difference 6.4e-14; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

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

## Python beside R

### AICc of the eight models (ML fits, best first in R)

| AICc of the eight models (ML fits, best first in R) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| ablat | 24.038 | 24.038 | 4.6e-14 | ok |
| ablat + year | 28.2922 | 28.2922 | 3.2e-14 | ok |
| (none) | 30.5302 | 30.5302 | 2.8e-14 | ok |
| year | 31.1388 | 31.1388 | 6.0e-14 | ok |
| ablat + alloc | 32.5984 | 32.5984 | 7.1e-15 | ok |
| alloc | 36.3563 | 36.3563 | 3.6e-14 | ok |
| year + alloc | 38.2772 | 38.2772 | 2.8e-14 | ok |
| ablat + year + alloc | 39.8412 | 39.8412 | 2.8e-14 | ok |

### Akaike weights

| Akaike weights | Python | R | Python minus R | Check |
|---|---|---|---|---|
| ablat | 0.830597 | 0.830597 | 1.8e-15 | ok |
| ablat + year | 0.0989909 | 0.0989909 | 7.5e-16 | ok |
| (none) | 0.0323323 | 0.0323323 | 6.9e-17 | ok |
| year | 0.0238492 | 0.0238492 | 4.4e-16 | ok |
| ablat + alloc | 0.0114956 | 0.0114956 | 4.2e-17 | ok |
| alloc | 0.00175594 | 0.00175594 | 3.0e-18 | ok |
| year + alloc | 0.000672015 | 0.000672015 | 2.2e-19 | ok |
| ablat + year + alloc | 0.000307447 | 0.000307447 | 1.8e-18 | ok |

### Log-likelihood, parameter count and rank

| Log-likelihood, parameter count and rank | Python | R | Python minus R | Check |
|---|---|---|---|---|
| ablat: log-likelihood | -7.68567 | -7.68567 | 3.6e-15 | ok |
| ablat: parameters | 3 | 3 | 0 | ok |
| ablat: rank by AICc | 1 | 1 | 0 | ok |
| ablat + year: log-likelihood | -7.64612 | -7.64612 | 6.2e-15 | ok |
| ablat + year: parameters | 4 | 4 | 0 | ok |
| ablat + year: rank by AICc | 2 | 2 | 0 | ok |
| (none): log-likelihood | -12.6651 | -12.6651 | 3.6e-14 | ok |
| (none): parameters | 2 | 2 | 0 | ok |
| (none): rank by AICc | 3 | 3 | 0 | ok |
| year: log-likelihood | -11.2361 | -11.2361 | 6.4e-14 | ok |
| year: parameters | 3 | 3 | 0 | ok |
| year: rank by AICc | 4 | 4 | 0 | ok |
| ablat + alloc: log-likelihood | -7.01346 | -7.01346 | 2.7e-15 | ok |
| ablat + alloc: parameters | 5 | 5 | 0 | ok |
| ablat + alloc: rank by AICc | 5 | 5 | 0 | ok |
| alloc: log-likelihood | -11.6781 | -11.6781 | 3.2e-14 | ok |
| alloc: parameters | 4 | 4 | 0 | ok |
| alloc: rank by AICc | 6 | 6 | 0 | ok |
| year + alloc: log-likelihood | -9.8529 | -9.8529 | 0 | ok |
| year + alloc: parameters | 5 | 5 | 0 | ok |
| year + alloc: rank by AICc | 7 | 7 | 0 | ok |
| ablat + year + alloc: log-likelihood | -6.9206 | -6.9206 | 4.4e-15 | ok |
| ablat + year + alloc: parameters | 6 | 6 | 0 | ok |
| ablat + year + alloc: rank by AICc | 8 | 8 | 0 | ok |

### Importance of each term (summed weight of the models containing it)

| Importance of each term (summed weight of the models containing it) | Python | R | Python minus R | Check |
|---|---|---|---|---|
| ablat | 0.941391 | 0.941391 | 3.3e-16 | ok |
| year | 0.12382 | 0.12382 | 1.1e-15 | ok |
| alloc | 0.014231 | 0.014231 | 6.9e-18 | ok |

## Summary of the check

The tables above set the R 5.3-4 value beside the Python value for 43 quantities. The largest absolute difference from R in any of them is 6.4e-14; no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
