# Credits, licences and further reading

## Description

This page says who wrote what, under which licence each piece is shared, and where to read more. It has no code and no numbers: everything the other pages
show was produced by running R <code>metafor</code> 5.3-4 and <code>metafor</code> for Python, and this page only names the people and projects behind them.
It takes the role that the contributors and links pages play on the <code>metafor</code> project website.

Versions: R <code>metafor</code> 5.3-4, Python <code>metafor</code>.

## Where the methods come from

The Python package implements the methods of the R package **<code>metafor</code>**, written and maintained by Wolfgang Viechtbauer. The statistical methods, the defaults and the
layout of the printed output are his; the Python copy follows them function by function and is checked against R. When you use it, please cite the
R package, because the methods and the defaults are those of R <code>metafor</code>:

> Viechtbauer, W. (2010). Conducting meta-analyses in R with the <code>metafor</code> package. *Journal of Statistical Software*, 36(3), 1 to 48. https://doi.org/10.18637/jss.v036.i03

In R, `citation("metafor")` prints the current reference. Add the version you ran; the pages of this site use R <code>metafor</code> 5.3-4.

| Piece | Authors | Where to find it |
|---|---|---|
| R package <code>metafor</code> | Wolfgang Viechtbauer | https://www.metafor-project.org/ and https://cran.r-project.org/package=metafor |
| <code>metafor</code> for Python | Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer (based on the R package) | https://github.com/itchyshin/metafor-py |
| The data sets (metadat in R, a Python copy) | Wolfgang Viechtbauer and the authors of each data set; the copy loads the data under the names they have in R | https://github.com/wviechtb/metadat |

## Licences

| What | Licence |
|---|---|
| R <code>metafor</code> and the Python copy | R <code>metafor</code>: GNU General Public License, version 2 or later (GPL-2.0-or-later). The Python copy is labelled GPL-2.0-only as a whole (decision of the owners, 2 December 2026). The reason, as its NOTICE file gives it: it contains translations of R packages that are GPL-2 without "or later" (numDeriv, metaBLUE, Rsolnp and mvtnorm). R <code>metafor</code>'s own code is GPL (>= 2), which may be combined into a GPL-2.0-only work, and source files translated from <code>metafor</code> keep their own GPL-2.0-or-later header. The translation of the R package estmeansd (GPL 3 or later) is not part of the package: it is the separate optional add-on <code>metafor</code>-estmeansd, licensed GPL-3.0-or-later. Still inside the Python package, and an open question for the owners and their adviser (not decided, and not covered by the decision of 2 December): translations of the GPL-3 packages calculus, pracma (GPL 3 or later) and clubSandwich. Whether BiasedUrn (GPL-3) is a fourth is UNRESOLVED. The licence of the original optimisation routines behind nlminb() (D. M. Gay's library) is UNRESOLVED. The copyright notice names Wolfgang Viechtbauer for the original R package and the three authors above for the Python version. |
| The metadat data sets and their Python copy | GPL-2.0-or-later, as the R package metadat; each data set is a published collection, and its page or help entry names the source paper. |
| Pages of this site | Written for this project: the prose, the code and the figures are our own. They were not copied from the <code>metafor</code> project website. |
| The <code>metafor</code> project website | Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0), except where a page says otherwise. |

The last two rows are the reason for how this site is written. The website's licence requires that adaptations of its text, code and figures carry the same licence and not be used commercially,
and that cannot be combined with the GPL under which the packages are shared. So no text, code or figure of the website was copied into the packages or into this site. Where a page here
covers the same topic as a page of the website, it is written from scratch, runs its own code on its own data or figures, and says so in one line at the end: "Inspired by ...; see the original for the R version."
If you want the R version of an example, the original page is the right place to read it, and the examples there are worth reading for their commentary on the statistics.

## Third-party code in the packages

A number of routines in the Python copy are translations of code written by others, because R itself relies on them. The NOTICE file of the package, as kept in our development copy, names the authors, the original licence where it is known, and the points still open. It lists the optimisation routine that R's `nlminb()` uses (by David M. Gay, with the R interface by Douglas Bates and Deepayan Sarkar; its original licence is UNRESOLVED), the L-BFGS-B code of R, and the translations of the R packages numDeriv (by Paul Gilbert and Ravi Varadhan; GPL-2, its DESCRIPTION read), metaBLUE, Rsolnp, mvtnorm (GPL-2, read), alabama, calculus, pracma, clubSandwich, CompQuadForm and lme4, of QUADPACK as in R's integrate(), and of routines of R itself (random numbers, optimisers, sampling, plotting helpers); it says that the translation of estmeansd is a separate optional add-on. Points it still marks as UNRESOLVED or as not read include: the original terms of QUADPACK (described in R's header as public domain, as reported), the Fortran file ppr.f behind supsmu() (no licence header), whether the earlier lme4 engine contains translated lme4 code, the NLopt licence behind lme4's Nelder-Mead search, whether BiasedUrn is a translation, and that the clubSandwich package itself was not read. We could not confirm that the public repository linked above already contains this NOTICE file at its top level, so check the repository you install from. Read the NOTICE file of the package you install before redistributing it; it is the authoritative statement, and this page does not replace it.

## Further reading

**The package and the website**

- The <code>metafor</code> project website, with the package documentation, news and many worked analyses, plots and tips written in R: https://www.metafor-project.org/
- The package on CRAN: https://cran.r-project.org/package=metafor
- Viechtbauer, W. (2010), cited above: the paper that introduces the package and its main functions.

**Methods used across the pages of this site**

- Konstantopoulos, S. (2011). Fixed effects and variance components estimation in three-level meta-analysis. *Research Synthesis Methods*, 2(1), 61 to 76.
  The multilevel model of the schools data used on the multilevel pages.
- Berkey, C. S., Hoaglin, D. C., Antczak-Bouckoms, A., Mosteller, F. and Colditz, G. A. (1998). Meta-analysis of multiple outcomes by regression with random effects. *Statistics in Medicine*, 17(22), 2537 to 2550.
  The data set with two correlated outcomes per trial used on the multivariate pages.
- Higgins, J. P. T. and Thompson, S. G. (2002). Quantifying heterogeneity in a meta-analysis. *Statistics in Medicine*, 21(11), 1539 to 1558. The source of the I^2 statistic.

**Where this site sits next to the R material**

- The analysis, plot and note pages of this site show the Python code and its results only. Each one links to a page under [R checks](r-check/index.md) that sets the Python numbers beside the R numbers. The page "How closely we match R" collects the agreement in one place, and the [Limitations](limitations.md) page lists what is not yet available in Python.
- For questions about the method itself, the R documentation is the primary source for both languages. For questions about argument names, indexing or output objects in your own language,
  use the documentation of that language (see the Documentation and help page).

## Corrections and thanks

If you find a number, a figure or a sentence on this site that is wrong, or a case where Python differs from R, please open an issue in the repository of the package concerned (links in the first table).
A reproducible example is the most useful thing to send. We thank Wolfgang Viechtbauer, whose package, documentation and careful reading of our copies made this work possible, and the authors
of the published data sets, who made their data available for others to learn from.

---

Inspired by the Contributors and Links pages of the <code>metafor</code> project; see the originals ([contributors](https://www.metafor-project.org/doku.php/contributors), [links](https://www.metafor-project.org/doku.php/links)) for the R version.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

