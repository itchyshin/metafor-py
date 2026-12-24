# Numbers checked against R: Documentation and help

```{raw} html
<p class="crumb"><a href="index.html">R checks</a> / Documentation and help</p>
```

This page is for readers who want to see how closely the numbers of [Documentation and help](../help.md) match R `metafor` 5.3-4. The lesson itself shows only the Python results. Each table below gives the Python value, the R value, the difference and whether the difference is within the tolerance of the check.

[Back to the lesson: Documentation and help](../help.md)

```{raw} html
<p class="count-line" data-n="6" data-big="2.6e-13" data-bad="0"><strong>Values listed on this page: 6</strong> (Python beside R, in the tables below). Largest difference 2.6e-13; 0 above the tolerance of the check. The badge on the lesson shows these same numbers.</p>
```

## R code

```r
# Getting help: documentation as text, names, versions, and a minimal reproducible example
library(metafor)

as.character(packageVersion("metafor"))                       # which version is installed
grep("^rma", ls("package:metafor"), value = TRUE)           # exported names that start with rma
nchar(paste(capture.output(tools::Rd2txt(utils:::.getHelpFile(help(rma)), options = list(underline_titles = FALSE))), collapse = "\n")) > 1000   # help(rma) holds a long manual page
nrow(help.search("heterogeneity", package = "metafor")$matches)   # manual pages that match a topic search
exists("example")                                           # example(rma) runs the examples of a manual page

# A minimal reproducible example: built-in data, one call, no files
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
fit <- rma(yi, vi, data = dat, method = "REML")
fit
c(k = fit$k, estimate = coef(fit), se = fit$se, tau2 = fit$tau2, I2 = fit$I2, QE = fit$QE)
```

## Python beside R

| Minimal example: 13 BCG trials, log risk ratio, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of studies | 13 | 13 | 0 | ok |
| Estimate (log risk ratio) | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| tau squared | 0.313243 | 0.313243 | 1.7e-16 | ok |
| I squared (percent) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| Q statistic (12 df) | 152.233 | 152.233 | 2.6e-13 | ok |

| What you want | Python | R |
|---|---|---|
| Documentation of one function | `help(mf.rma_uni)` | `help(rma)` or `?rma` |
| The documentation as a string | `mf.rma_uni.__doc__` | `capture.output(tools::Rd2txt(...))` |
| Search by topic | scan the docstrings (snippet below), or `pydoc -k heterogeneity` | `help.search("heterogeneity")` |
| Run the examples of a manual page | no `example()` (checked below); see the analysis pages | `example(rma)` |
| Package overview | `dir(mf)` | `help(package = "metafor")` |
| Installed version | `python -m pip show metafor` (after the editable install described in the repository README); from a plain clone, the `version` line of `pyproject.toml` | `packageVersion("metafor")` |

| Line | Python | R 5.3-4 |
|---|---|---|
| Version | not printed by the snippet (see the paragraph above) | 5.3.4 |
| Exported names starting with `rma` | `rma`, `rma_glmm`, `rma_mh`, `rma_mh_peto`, `rma_mv`, `rma_peto`, `rma_plot`, `rma_uni`, `rma_util` | `rma`, `rma.glmm`, `rma.mh`, `rma.mv`, `rma.peto`, `rma.uni` |
| Long documentation text available | True | TRUE |
| Keyword search for "heterogeneity" | 11 exported objects with the word in the docstring | 1 manual page (`hettest`) |
| `example` available | False | TRUE (`example(rma)`) |

## Summary of the check

The table sets the R 5.3-4 value beside the Python value for 6 quantities. The largest absolute difference from R is 2.6e-13;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6.
The values were produced by `help.R` and `help.py` in this folder and written to `results_R.json` and `results_Python.json`.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
