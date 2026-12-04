# Documentation and help

## Description

This page collects the ways to find documentation and to get an answer when something does not work, for R metafor 5.3-4 and metafor for
Python. The two packages share one set of functions and one set of formulas, so a question about the method is
usually answered by the R documentation, while a question about argument names, indexing or output objects is answered by the
documentation of the language you are using. The page ends with a small reproducible example whose numbers are compared across R and Python.

Versions: R metafor 5.3-4, Python metafor.

## Steps

1. Read the documentation of the function in your own language (the commands are listed below).
2. Check which version you have installed, because behaviour and defaults change between versions.
3. Search the documentation by keyword, and look at the analysis pages and tips pages of this site for worked calls.
4. If the problem remains, reduce it to a minimal reproducible example and ask for help with it.

### Reading the documentation at the prompt

These commands open documentation in an interactive session, so they are shown here but not run on this page.

| What you want | Python | R |
|---|---|---|
| Documentation of one function | `help(mf.rma_uni)` | `help(rma)` or `?rma` |
| The documentation as a string | `mf.rma_uni.__doc__` | `capture.output(tools::Rd2txt(...))` |
| Search by topic | scan the docstrings (snippet below), or `pydoc -k heterogeneity` | `help.search("heterogeneity")` |
| Run the examples of a manual page | no `example()` (checked below); see the analysis pages | `example(rma)` |
| Package overview | `dir(mf)` | `help(package = "metafor")` |
| Installed version | `pip show metafor` | `packageVersion("metafor")` |

The R manual pages are the full reference: every argument, the formulas and the literature references. In Python each function
has a docstring, and these are shorter than the R pages. The first line of the Python docstring names the R function it follows
(`R: rma() / rma.uni()`). The Python docstring says that `subset` follows R's 1-based study numbers,
while results are indexed from 0 (`fit.beta[0]`), against `fit.beta[1]` in R. For the meaning of an option, read the R manual page of the matching function and then the docstring
in Python for the argument names; the analysis pages of this site show the calls side by side.

## Runnable part

The snippets below run on their own. They print the installed version where the language can report it, list the exported functions whose
names start with `rma`, check that the documentation text is available, run a keyword search, test whether an `example()` command exists, and then fit one small model.

### Python

```python
# Getting help: documentation as text, names, versions, and a minimal reproducible example
import importlib.metadata
import numpy as np
import metadat
import metafor as mf

try:
    print(importlib.metadata.version("metafor"))                  # which version is installed
except importlib.metadata.PackageNotFoundError:
    print("not installed with pip (running from a source folder)")
print(sorted(n for n in dir(mf) if n.startswith("rma")))         # names that start with rma
print(len(mf.rma_uni.__doc__) > 100)                              # help(mf.rma_uni) shows this docstring
print(mf.rma_uni.__doc__.splitlines()[0])                         # first docstring line names the R function
print(sum("heterogeneity" in (getattr(getattr(mf, n), "__doc__", None) or "").lower() for n in dir(mf) if not n.startswith("_")))   # docstring keyword search
print(hasattr(mf, "example"))                                     # no example() in the package

# A minimal reproducible example: companion data package, one call, no files
bcg = metadat.load("dat.bcg")
dat = mf.escalc("RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
fit = mf.rma_uni(dat["yi"], dat["vi"], method="REML")
print(fit)
print(dict(k=fit.k, estimate=fit.beta[0], se=fit.se[0], tau2=fit.tau2, I2=fit.I2, QE=fit.QE))
```

### R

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

In Python the version line prints a message instead of a number when the package is imported from a source folder and not installed with pip;
after `pip install` it prints the installed version. This is a difference in how the package is installed here, not in the statistics.

Output of the help lines when the snippets were run for this page (the model summary is shown in the next section):

| Line | Python | R 5.3-4 |
|---|---|---|
| Version | no pip version (source folder) | 5.3.4 |
| Exported names starting with `rma` | `rma`, `rma_glmm`, `rma_mh`, `rma_mh_peto`, `rma_mv`, `rma_peto`, `rma_plot`, `rma_uni`, `rma_util` | `rma`, `rma.glmm`, `rma.mh`, `rma.mv`, `rma.peto`, `rma.uni` |
| Long documentation text available | True | TRUE |
| Keyword search for "heterogeneity" | 11 exported objects with the word in the docstring | 1 manual page (`hettest`) |
| `example` available | False | TRUE (`example(rma)`) |

The keyword counts are not comparable between R and Python: R searches the manual-page titles and keywords, and Python counts docstrings in the snippet. `rma_mh_peto`, `rma_plot` and `rma_util` are modules, not functions.

## Results

The model is a random-effects meta-analysis of the log risk ratios of 13 trials of the BCG vaccine (data set `dat.bcg`, from the metadat package in R,
from the companion metadat package in Python). The two outputs below are the printed model summary of each language;
the values agree line by line. The R 5.3-4 estimate is -0.7145 with standard error 0.1798, tau squared 0.3132 and I squared 92.22 percent.

| Minimal example: 13 BCG trials, log risk ratio, REML | Python | R | Python minus R | Check |
|---|---|---|---|---|
| Number of studies | 13 | 13 | 0 | ok |
| Estimate (log risk ratio) | -0.714532 | -0.714532 | 1.1e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 4.4e-16 | ok |
| tau squared | 0.313243 | 0.313243 | 1.7e-16 | ok |
| I squared (percent) | 92.2214 | 92.2214 | 2.8e-14 | ok |
| Q statistic (12 df) | 152.233 | 152.233 | 2.6e-13 | ok |

## Compared with R

The table sets the R 5.3-4 value beside the Python value for 6 quantities. The largest absolute difference from R is 2.6e-13;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6.
The values were produced by `help.R` and `help.py` in this folder and written to `results_R.json` and `results_Python.json`.

## Asking for help

- **Say which copy you use.** A question about the R package belongs to the R community; a question about the Python copy belongs to the issue tracker of the
  repository you installed it from. Do not send questions about the Python copy to the maintainer of the R package, who answers R questions on the
  public mailing list for meta-analysis in R and asks not to be contacted privately.
- **Reduce the problem.** Use a built-in or companion data set, as in the runnable part above, or a few invented numbers typed into the call, so that others can run your code
  without your files.
- **Include the versions.** The package version, the language version and the operating system (in R `sessionInfo()`, in Python `platform.python_version()`).
- **Show the output you got and the output you expected.** If you expected R to give a different number, say which R version and which function call.
- **Check the known differences first.** The notes at the end of the analysis and tips pages say which options a copy does not have yet; a call that works in R can raise an
  error in Python for exactly that reason.
- **Statistics questions.** For questions about which model to use rather than how to call a function, general statistics question-and-answer sites and the meta-analysis mailing list are better places than a software tracker.

## Not yet available

Checked by running the snippets above: Python has no `example()` command that runs the examples attached to a function, so the analysis pages of this site take that role.
Keyword search does exist: Python has `pydoc -k` (`pydoc.apropos`), which searches the one-line summaries of every installed module and imports each of them,
so in a large Python environment it can be slow; here it printed its first hits but was still scanning after two minutes, and the docstring scan in the snippet above is the faster route.

---

Inspired by the Documentation and Help page of the metafor project; see the [original](https://www.metafor-project.org/doku.php/help) for the R version.
