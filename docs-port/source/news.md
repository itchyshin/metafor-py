# News

## Changelog

Dated from the recorded test reports and the project notes (overall summary). Nothing has been committed or released. This is not a release log and no commit history is claimed here.

* **2026-11-27**: The package now exports 187 public names, and every one of them resolves (the project notes (overall summary)).
* **2026-11-27**: The influence diagnostics (`leave1out`, `hatvalues`, `weights`, `rstandard`, `rstudent`, `influence`, `cooks_distance`, `dfbetas`) now use the newer, better-tested implementation (the project notes (univariate-model comparison record) follow-up). `weights` for rma.mh and rma.peto still uses the older version.
* **2026-11-27**: One-element array to scalar conversions replaced in `uni_methods.py` and `w5_matreg.py` for NumPy 2.5.5 (the project notes (diagnostics comparison record), NumPy 2.5.5 re-run).
* **2026-11-26 to 27**: Initial translation of the main functions of <code>metafor</code>: effect sizes and transforms, reshape, rma.uni/ls/mh/peto and methods, plots, diagnostics, bias, robust, profile, selmodel, permutest, rma.mv, vcalc, matreg, rma.glmm, utilities and a dataset loader, written overnight 2026-11-26 to 27 (the project notes (overall summary)). No release yet.
* **unreleased**: Version 0.1.0 in `pyproject.toml`; no package has been published.

## R <code>metafor</code> NEWS

The NEWS.md of the R package (5.3-4, pinned commit 0031b3e) is copied unchanged on [its own page](news/r-news.md). It is GPL (>= 2) text by Wolfgang Viechtbauer and describes R, not <code>metafor</code> for Python.

```{toctree}
:hidden:

news/r-news
```
