# Documentation and help

## Description

This page collects the ways to find documentation and to get an answer when something does not work, for R metafor 5.3-4 and metafor for
Julia. The two packages share one set of functions and one set of formulas, so a question about the method is
usually answered by the R documentation, while a question about argument names, indexing or output objects is answered by the
documentation of the language you are using. The page ends with a small reproducible example whose numbers are compared across R and Julia.

Versions: R metafor 5.3-4, Julia Metafor.

## Steps

1. Read the documentation of the function in your own language (the commands are listed below).
2. Check which version you have installed, because behaviour and defaults change between versions.
3. Search the documentation by keyword, and look at the analysis pages and tips pages of this site for worked calls.
4. If the problem remains, reduce it to a minimal reproducible example and ask for help with it.

### Reading the documentation at the prompt

These commands open documentation in an interactive session, so they are shown here but not run on this page.

| What you want | Julia | R |
|---|---|---|
| Documentation of one function | `?rma_uni` at the REPL, or `@doc(rma_uni)` | `help(rma)` or `?rma` |
| The documentation as a string | `string(@doc(rma_uni))` | `capture.output(tools::Rd2txt(...))` |
| Search by topic | `apropos("heterogeneity")` | `help.search("heterogeneity")` |
| Run the examples of a manual page | no `example()` (checked below); see the analysis pages | `example(rma)` |
| Package overview | `names(Metafor)` | `help(package = "metafor")` |
| Installed version | `pkgversion(Metafor)` | `packageVersion("metafor")` |

The R manual pages are the full reference: every argument, the formulas and the literature references. In Julia each function
has a docstring, and these are shorter than the R pages. The Julia documentation opens with the call signature.
Results are indexed from 1 (`fit.beta[1]`), as in R. For the meaning of an option, read the R manual page of the matching function and then the docstring
in Julia for the argument names; the analysis pages of this site show the calls side by side.

## Runnable part

The snippets below run on their own. They print the installed version where the language can report it, list the exported functions whose
names start with `rma`, check that the documentation text is available, run a keyword search, test whether an `example()` command exists, and then fit one small model.

### Julia

```julia
# Getting help: documentation as text, names, versions, and a minimal reproducible example
using Metafor, Metadat, REPL

println(pkgversion(Metafor))                                      # which version is installed
println(sort(filter(startswith("rma"), string.(names(Metafor)))))   # exported names that start with rma
println(length(sprint(show, MIME("text/plain"), @doc(rma_uni))) > 100)   # ?rma_uni shows this documentation
println(strip(first(split(sprint(show, MIME("text/plain"), @doc(rma_uni)), "\n"))))   # first documentation line is the call signature
println(length(unique(split(strip(sprint(REPL.Docs.apropos, "heterogeneity")), "\n"))))   # apropos("heterogeneity") hits
println(isdefined(Metafor, :example))                             # no example() in the package

# A minimal reproducible example: companion data package, one call, no files
bcg = Metadat.dat_bcg()
dat = escalc("RR"; ai = bcg.tpos, bi = bcg.tneg, ci = bcg.cpos, di = bcg.cneg)
fit = rma_uni(dat.yi, dat.vi; method = "REML")
display(fit)
println((k = fit.k, estimate = fit.beta[1], se = fit.se[1], tau2 = fit.tau2, I2 = fit.I2, QE = fit.QE))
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

Output of the help lines when the snippets were run for this page (the model summary is shown in the next section):

| Line | Julia | R 5.3-4 |
|---|---|---|
| Version | 0.1.0 | 5.3.4 |
| Exported names starting with `rma` | `rma`, `rma_glmm`, `rma_mh`, `rma_mv`, `rma_peto`, `rma_uni` | `rma`, `rma.glmm`, `rma.mh`, `rma.mv`, `rma.peto`, `rma.uni` |
| Long documentation text available | true | TRUE |
| Keyword search for "heterogeneity" | 9 hits from `apropos` | 1 manual page (`hettest`) |
| `example` available | false | TRUE (`example(rma)`) |

The keyword counts are not comparable between R and Julia: R searches the manual-page titles and keywords, and Julia
`apropos` searches the documentation strings.

## Results

The model is a random-effects meta-analysis of the log risk ratios of 13 trials of the BCG vaccine (data set `dat.bcg`, from the metadat package in R,
from Metadat.jl in Julia). The two outputs below are the printed model summary of each language;
the values agree line by line. The R 5.3-4 estimate is -0.7145 with standard error 0.1798, tau squared 0.3132 and I squared 92.22 percent.

| Minimal example: 13 BCG trials, log risk ratio, REML | Julia | R | Julia minus R | Check |
|---|---|---|---|---|
| Number of studies | 13 | 13 | 0 | ok |
| Estimate (log risk ratio) | -0.714532 | -0.714532 | 2.2e-16 | ok |
| Standard error | 0.179782 | 0.179782 | 4.7e-16 | ok |
| tau squared | 0.313243 | 0.313243 | 5.6e-17 | ok |
| I squared (percent) | 92.2214 | 92.2214 | 1.4e-14 | ok |
| Q statistic (12 df) | 152.233 | 152.233 | 2.8e-13 | ok |

## Compared with R

The table sets the R 5.3-4 value beside the Julia value for 6 quantities. The largest absolute difference from R is 2.8e-13;
no quantity differs by more than 1e-6. The tolerance used for the check column is 1e-6.
The values were produced by `help.R` and `help.jl` in this folder and written to `results_R.json` and `results_Julia.json`.

## Asking for help

- **Say which copy you use.** A question about the R package belongs to the R community; a question about the Julia copy belongs to the issue tracker of the
  repository you installed it from. Do not send questions about the Julia copy to the maintainer of the R package, who answers R questions on the
  public mailing list for meta-analysis in R and asks not to be contacted privately.
- **Reduce the problem.** Use a built-in or companion data set, as in the runnable part above, or a few invented numbers typed into the call, so that others can run your code
  without your files.
- **Include the versions.** The package version, the language version and the operating system (in R `sessionInfo()`, in Julia `versioninfo()`).
- **Show the output you got and the output you expected.** If you expected R to give a different number, say which R version and which function call.
- **Check the known differences first.** The notes at the end of the analysis and tips pages say which options a copy does not have yet; a call that works in R can raise an
  error in Julia for exactly that reason.
- **Statistics questions.** For questions about which model to use rather than how to call a function, general statistics question-and-answer sites and the meta-analysis mailing list are better places than a software tracker.

## Not yet available

Checked by running the snippets above: Julia has no `example()` command that runs the examples attached to a function, so the analysis pages of this site take that role.
Keyword search does exist: Julia has `apropos`.

---

Inspired by the Documentation and Help page of the metafor project; see the [original](https://www.metafor-project.org/doku.php/help) for the R version.
