# Credits, licences and further reading

## Description

This page says who wrote what, under which licence each piece is shared, and where to read more. It has no code and no numbers: everything the other pages
show was produced by running R metafor 5.3-4, metafor for Python and metafor for Julia, and this page only names the people and projects behind them.
It takes the role that the contributors and links pages play on the metafor project website.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Where the methods come from

All three packages implement the methods of the R package **metafor**, written and maintained by Wolfgang Viechtbauer. The statistical methods, the defaults and the
layout of the printed output are his; the Python and Julia copies follow them function by function and are checked against R. When you use any of the three, please cite the
R package, because the methods and the defaults are those of R metafor:

> Viechtbauer, W. (2010). Conducting meta-analyses in R with the metafor package. *Journal of Statistical Software*, 36(3), 1 to 48. https://doi.org/10.18637/jss.v036.i03

In R, `citation("metafor")` prints the current reference. Add the version you ran; the pages of this site use R metafor 5.3-4.

| Piece | Authors | Where to find it |
|---|---|---|
| R package metafor | Wolfgang Viechtbauer | https://www.metafor-project.org/ and https://cran.r-project.org/package=metafor |
| metafor for Python | Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer (based on the R package) | https://github.com/itchyshin/metafor-py |
| metafor for Julia (Metafor.jl) | Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer (based on the R package) | https://github.com/itchyshin/Metafor.jl |
| The data sets (metadat in R, a Python copy, a Julia copy) | Wolfgang Viechtbauer and the authors of each data set; the copies load the data under the names they have in R | https://github.com/wviechtb/metadat |

## Licences

| What | Licence |
|---|---|
| R metafor, the Python copy and the Julia copy | R metafor: GNU General Public License, version 2 or later (GPL-2.0-or-later). The Python copy and the Julia copy are each labelled GPL-2.0-only as a whole (decision of the owners, 2 December 2026). The reason, as each NOTICE file gives it: each contains translations of R packages that are GPL-2 without "or later" (numDeriv, metaBLUE, Rsolnp and mvtnorm). R metafor's own code is GPL (>= 2), which may be combined into a GPL-2.0-only work, and source files translated from metafor keep their own GPL-2.0-or-later header. The translation of the R package estmeansd (GPL 3 or later) is not part of either package: it is a separate optional add-on for each, licensed GPL-3.0-or-later. Still inside both packages, and an open question for the owners and their adviser (not decided, and not covered by the decision of 2 December): translations of the GPL-3 packages calculus and clubSandwich, and of pracma (GPL 3 or later; in Julia it is not settled whether the pracma code is a translation). BiasedUrn (GPL-3) is also unresolved: whether the code is a translation or a derived work is not established. The licence of the original optimisation routines behind nlminb() (D. M. Gay's library) is UNRESOLVED in both. The copyright notice names Wolfgang Viechtbauer for the original R package and the three authors above for the Python and Julia versions. |
| The metadat data sets and their Python and Julia copies | GPL-2.0-or-later, as the R package metadat; each data set is a published collection, and its page or help entry names the source paper. |
| Pages of this site | Written for this project: the prose, the code and the figures are our own. They were not copied from the metafor project website. |
| The metafor project website | Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0), except where a page says otherwise. |

The last two rows are the reason for how this site is written. The website's licence requires that adaptations of its text, code and figures carry the same licence and not be used commercially,
and that cannot be combined with the GPL under which the packages are shared. So no text, code or figure of the website was copied into the packages or into this site. Where a page here
covers the same topic as a page of the website, it is written from scratch, runs its own code on its own data or figures, and says so in one line at the end: "Inspired by ...; see the original for the R version."
If you want the R version of an example, the original page is the right place to read it, and the examples there are worth reading for their commentary on the statistics.

## Third-party code in the packages

A number of routines in the Python and Julia copies are translations of code written by others, because R itself relies on them. The NOTICE file of each package, as kept in our development copies, names the authors, the original licence where it is known, and the points still open. Both NOTICE files list the optimisation routine that R's `nlminb()` uses (by David M. Gay, with the R interface by Douglas Bates and Deepayan Sarkar; its original licence is UNRESOLVED in both), the L-BFGS-B code of R, and the translations of the R packages metaBLUE, Rsolnp, numDeriv (GPL-2), mvtnorm, calculus, pracma, clubSandwich, CompQuadForm and lme4, of QUADPACK as in R's integrate(), and of routines of R itself (random numbers and optimisers); both say that the translation of estmeansd is a separate optional add-on. Points the NOTICE files still mark as UNRESOLVED or as not read include: the original terms of QUADPACK and of Genz's mvtnorm Fortran code, the NLopt licence behind lme4's Nelder-Mead search, and, in the Julia copy, Matrix::nearPD and the pracma and BiasedUrn / stocc questions named above; in the Python copy, the Fortran file ppr.f behind supsmu() and whether the earlier lme4 engine contains translated lme4 code. We could not confirm that the public repositories linked above already contain these NOTICE files at their top level, so check the repository you install from. Read the NOTICE file of the package you install before redistributing it; it is the authoritative statement, and this page does not replace it.

## Further reading

**The package and the website**

- The metafor project website, with the package documentation, news and many worked analyses, plots and tips written in R: https://www.metafor-project.org/
- The package on CRAN: https://cran.r-project.org/package=metafor
- Viechtbauer, W. (2010), cited above: the paper that introduces the package and its main functions.

**Methods used across the pages of this site**

- Konstantopoulos, S. (2011). Fixed effects and variance components estimation in three-level meta-analysis. *Research Synthesis Methods*, 2(1), 61 to 76.
  The multilevel model of the schools data used on the multilevel pages.
- Berkey, C. S., Hoaglin, D. C., Antczak-Bouckoms, A., Mosteller, F. and Colditz, G. A. (1998). Meta-analysis of multiple outcomes by regression with random effects. *Statistics in Medicine*, 17(22), 2537 to 2550.
  The data set with two correlated outcomes per trial used on the multivariate pages.
- Higgins, J. P. T. and Thompson, S. G. (2002). Quantifying heterogeneity in a meta-analysis. *Statistics in Medicine*, 21(11), 1539 to 1558. The source of the I^2 statistic.
- Williams, C., McGillycuddy, M., Brooks, M. E., Bolker, B. M., Mizuno, A., Yang, Y., Viechtbauer, W., Warton, D. I. and Nakagawa, S. (2026). Meta-analysis with the glmmTMB R package.
  *Research Synthesis Methods*. We could not verify the volume, pages or DOI at the time of writing (a DOI we had noted did not resolve), so check the journal record before citing it. The idea behind the multilevel page that builds its sampling covariance matrix with `vcalc`.

**Where this site sits next to the R material**

- Each analysis, plot and note page of this site shows R, Python and Julia output side by side, with an agreement note. The page "How closely we match R" collects those notes in one place,
  and the Limitations page is meant to list what is not yet available in Python or Julia; it is part of the planned site navigation and was not yet written when this page was produced.
- For questions about the method itself, the R documentation is the primary source for all three languages. For questions about argument names, indexing or output objects in your own language,
  use the documentation of that language (see the Documentation and help page).

## Corrections and thanks

If you find a number, a figure or a sentence on this site that is wrong, or a case where Python or Julia differs from R, please open an issue in the repository of the package concerned (links in the first table).
A reproducible example is the most useful thing to send. We thank Wolfgang Viechtbauer, whose package, documentation and careful reading of our copies made this work possible, and the authors
of the published data sets, who made their data available for others to learn from.

---

Inspired by the Contributors and Links pages of the metafor project; see the originals ([contributors](https://www.metafor-project.org/doku.php/contributors), [links](https://www.metafor-project.org/doku.php/links)) for the R version.
