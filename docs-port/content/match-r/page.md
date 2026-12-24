# How closely we match R

## In short

R metafor 5.3-4 is the reference for everything on this site. This page says how close metafor for Python and metafor for Julia come to it, and where they do not. **We do not claim to be perfect.** The packages are close to R on most of what they cover, bitwise equal to R on one important routine (the optimiser `nlminb`), and measurably different on a few things. We list those differences here so that you do not have to find them yourself.

What you can rely on, and what you cannot:

- **Coverage.** R metafor exports 279 names (functions and methods). Python matches R on 268 of them and Julia on 268; the rest are partly covered or missing (section 1). The count follows a strict rule: a name moved to Done in the latest recount only after a second person checked it against R and it passed. Done still does not mean that every option was compared; small differences that a check saw and left open are noted in the ledgers and, where they matter, in sections 4 and 5.
- **Numbers on the worked pages.** On the 83 pages that have saved results from all three languages, 70 agree with R to within 1e-6 (relative, in both languages), and 56 to within 1e-9 (section 2). The remaining 13 are listed with their cause.
- **The optimiser.** R's `nlminb` is reproduced bit for bit in Python and in Julia on 2,344 test problems on one machine type (section 3). Where results still differ, it is not because of the optimiser's logic but because of rounding in the objective function or because a different optimiser was used.
- **Not claimed.** Figures are not compared pixel by pixel. Random numbers (permutation tests, bootstraps, simulated envelopes) do not follow R's random stream in every case. Several options of R functions are not available yet (section 5).

## What is new since the last build

- **Datasets for Python and Julia.** Two small data packages, `metadat` for Python and `Metadat` for Julia, now hold the same 114 datasets as the R package metadat 1.6.0 (131 objects: 126 tables, vectors or matrices and 5 trees). For every dataset, the sum of all numbers agrees with R to 3.5e-15 (relative). One difference we found: `load_dataset` inside metafor for Python and Julia offers 110 of them and refuses four (`dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019`), which load from the data packages. See the [Datasets](datasets.html) page.
- **`nlminb`.** Both packages now use a translation of R's `nlminb` by default for `rma.mv()` and location-scale models, as R does, and can use it in `selmodel()`. It is bitwise equal to R on the tests in section 3, so the optimiser itself is no longer the main source of differences.
- **Fallback warnings.** When `nlminb` reports code 7 or 8 in `rma.mv()`, both packages refit with another optimiser and warn, where R may stop with an error (section 4). A check of the Python warning against R shows that it can be wrong about what R would do, while the estimates are sound.
- **New pages.** Twenty-four pages were added: 15 analyses (network meta-analysis, selection models, location-scale models, cluster-robust inference, phylogenetic and spatial models, rare events and others), 2 plot pages, 3 tips, and the pages Datasets, Recipes, Updates and Credits and links. Each runs the same code in R, Python and Julia. Twenty of the 24 passed an independent check against R in full. Four are marked partly checked, with the reason on the page: `deltamethod` (the page was checked against exact derivatives; R's own function was compared later, in the section 5 entry below), cluster-robust inference (disagreements with R, shown on the page), rare events and cumulative meta-analysis (small points). The comparison in section 2 now covers 83 pages.
- **The scoreboard was recounted (2 December).** Many gaps were closed and then checked by someone other than the author, on R cases the author had not used. A name moved to Done only where that check passed, and where a later repair of a defect found by the check passed a check of its own. Python went from 228 to 268 names and Julia from 222 to 268 (section 1). In the latest recount four Python names moved to Done after a second person's check (`conv.delta`, `profile.rma.ls`, `reporter` and `reporter.rma.uni`) and one Julia name (`llplot`). `selmodel`, `rma()`, `rma.uni()`, `rma.mv()` and `rma.glmm()` stay Partly in both packages, and so do the location-scale print and `permutest` rows in Python (section 5).
- **Repairs not yet checked.** Two last rounds of repairs have been tested by their authors but not by a second person: in Python, the error and warning texts of `rma()` and `rma.mv()` for wrongly typed arguments (for example `btt`, `rho`, `level`, `digits`, `test`, `method`); in Julia, a third round of repairs for location-scale models. They do not move any name to Done, and sections 4 and 5 say so where it matters.
- **More deliberate differences.** Section 4 has six new entries: two places where Julia does not copy R because R's own result looks wrong, one place where both packages differ from R for the same reason, one Python default that now equals R, reference values per machine type, and one open gap for a rarely used correlation measure.
- **Counts.** The test counts in section 5 are from the latest full runs.

## 1. The scoreboard: R functions covered

The project keeps one row for each of the 279 names that R metafor exports (every S3 method counts as a name, because R exports them). Each row has one status:

- **Done**: the function exists, has a documentation entry, and a test compares it with output recorded from real R 5.3-4, with no known failure.
- **Partly**: the function exists, but an option, a class of input or a test case differs from R or is missing, or no test compares it with R yet.
- **Missing**: no working public route.
- **Not applicable**: specific to R itself (for example opening R's NEWS file).

| Status | Python | Julia |
|---|--:|--:|
| Done (matches R) | 268 | 268 |
| Partly | 10 | 10 |
| Missing | 0 | 0 |
| Not applicable | 1 | 1 |
| Total names | 279 | 279 |

These counts come from the project ledgers, recounted on 2026-12-02. The rule: a name is Done only if a second person checked it against fresh output from R 5.3-4 and it passed, and if any later repair of a defect found in that check passed a check of its own. A name that a check graded as partly correct stays Partly, with the reason recorded. Repairs that nobody has checked yet are not counted, so the counts are, if anything, slightly pessimistic. Done does not mean that every option of a function has been compared with R: the checks used a limited number of data sets and options, and notes on what a check left open are kept in the ledgers. A name whose repair was made after a check but has not been checked again stays Partly. A difference that comes from R itself (R gives other digits when it uses another linear-algebra library) is also kept as an open item, so those names stay Partly, with the cause named. The per-function evidence is on the [Verification](verification.html) and [Compared with R](compared-with-r.html) pages; this scoreboard is a coarser view.

### Python, by family of R functions

| Family of R functions | Names | Matches R (done) | Partly | Missing |
|---|--:|--:|--:|--:|
| effect sizes: transf | 58 | 58 | 0 | 0 |
| plots | 39 | 39 | 0 | 0 |
| model methods | 37 | 37 | 0 | 0 |
| influence and outliers | 24 | 24 | 0 | 0 |
| matreg and delta method | 19 | 19 | 0 | 0 |
| bias and heterogeneity | 18 | 18 | 0 | 0 |
| containers and coercions | 16 | 16 | 0 | 0 |
| robust and permutation | 12 | 10 | 2 | 0 |
| utilities and options | 10 | 9 | 0 | 0 |
| printing and summaries | 9 | 7 | 2 | 0 |
| effect sizes: escalc | 8 | 8 | 0 | 0 |
| model fitting | 8 | 4 | 4 | 0 |
| helpers: formatting | 6 | 6 | 0 | 0 |
| reshaping | 6 | 6 | 0 | 0 |
| selection models | 5 | 3 | 2 | 0 |
| effect sizes: conversions | 4 | 4 | 0 | 0 |

### Julia, by family of R functions

The two ledgers group the names a little differently, so the families are not identical.

| Family of R functions | Names | Matches R (done) | Partly | Missing |
|---|--:|--:|--:|--:|
| transf | 58 | 58 | 0 | 0 |
| plot | 40 | 40 | 0 | 0 |
| extract | 26 | 26 | 0 | 0 |
| influence | 26 | 26 | 0 | 0 |
| print | 23 | 23 | 0 | 0 |
| inference | 22 | 21 | 1 | 0 |
| matreg | 16 | 16 | 0 | 0 |
| container | 13 | 13 | 0 | 0 |
| bias | 11 | 11 | 0 | 0 |
| fit | 10 | 4 | 6 | 0 |
| escalc | 9 | 9 | 0 | 0 |
| utility | 9 | 5 | 3 | 0 |
| format | 6 | 6 | 0 | 0 |
| reshape | 6 | 6 | 0 | 0 |
| convert | 4 | 4 | 0 | 0 |

## 2. The worked pages: do R, Python and Julia give the same numbers?

Every worked page in the Analysis examples, Plots, Tips and notes, Datasets and Recipes sections, and the Help, FAQ and Updates pages, runs the same code in R, Python and Julia and saves the results. Here, 83 pages with saved results from all three languages were compared value by value (15,997 numbers per language). A difference is measured as |a - b| / max(1, |a|), so it is relative for large numbers and absolute for small ones. For each page the table uses the largest difference.

| Largest difference from R on a page | Pages, Python | Pages, Julia |
|---|--:|--:|
| below 1e-12 | 41 | 43 |
| 1e-12 to 1e-9 | 17 | 15 |
| 1e-9 to 1e-6 | 12 | 15 |
| 1e-6 to 1e-3 | 7 | 9 |
| 1e-3 or more | 6 | 1 |

The build of this site recomputes this comparison and **fails if any page drifts beyond its tolerance** (1e-6 unless the table below lists a wider one). So a change in either package that moves a published number cannot go unnoticed.

Pages where the largest difference is 1e-6 or more:

| Page | Python | Julia | Cause |
|---|--:|--:|---|
| Analysis: rare-events-nissen2007 | 4.1e-1 | 8.7e-5 | Exact conditional likelihood (CM.EL) with heterogeneity: Python fits where R's default optimiser fails and reports a log-likelihood of -18.88 against R's -32.08; Julia fails with every optimiser (shown on the page). The two flags that record which optimiser stopped with an error are not compared. The other 143 quantities agree within 1e-4. |
| Analysis: cluster-robust | 4.0e-1 | 8.3e-2 | Disclosed disagreements shown on the page: after robust(clubSandwich=TRUE), anova() in Python reuses the stored degrees of freedom (contrast df 6.20 against R 10.34), and predict(newmods) in Python and Julia uses single-coefficient degrees of freedom (interval limits up to 0.083 from R). The other 112 quantities agree within 1e-6. |
| Analysis: proportions-glmm | 2.6e-2 | 3.0e-8 | Python difference shown on the page: when the saved results were made, one-step rma(measure=PAS or PFT) added 1/2 to studies with xi equal to ni, where R and Julia do not (estimate differs by 2.9e-2). The default has since been changed to R's rule and checked independently against R; the saved results on the page have not been regenerated. The page uses escalc and then rma; Julia agrees with R to 3e-8. |
| Tip: different-tau2-across-subgroups | 5.0e-3 | 7.5e-5 | Permutation p values differ by 0.005 in Python and scale-coefficient standard errors by up to 1.3e-4 (shown on the page). |
| Tip: convergence-problems-rma-mv | 4.3e-3 | 3.2e-5 | Optimisers other than nlminb are stand-ins and stop at different points (shown on the page). The ok flags (did the optimiser converge, 1 or 0) are not compared. |
| Analysis: location-scale | 1.0e-3 | 2.4e-4 | The permutation p value of the scale intercept is 0.761 in R, 0.760 in Python and 0.7608 in Julia: in one permutation with a nearly singular Hessian R returns a test statistic and the others do not (shown on the page). A profile limit differs by 3.8e-6. |
| Analysis: stijnen2010 | 3.3e-4 | 6.0e-4 | rma.glmm: the packages use their own fitting engine instead of lme4 and BiasedUrn, so UM.FS and CM.EL standard errors differ in the third decimal (shown on the page). |
| Page: updates | 9.9e-6 | 5.9e-4 | Standard errors of scale coefficients in location-scale models differ by up to 5.9e-4 in Julia, and rma.glmm UM.FS by up to 2.2e-5 (both listed on the page). |
| Analysis: vanhouwelingen1993 | 3.7e-4 | 2.6e-4 | rma.glmm CM.EL: standard errors differ by up to 3.7e-4 (shown on the page). |
| Tip: testing-factors-lincoms | 6.8e-5 | 6.8e-15 | The exact permutation test differs from R by 3.6e-5 in Python. Random permutations (permr_) cannot reproduce R's random stream and are not compared. |
| Tip: two-stage-analysis | 1.1e-5 | 1.5e-5 | Mixed-model variance components from other packages (statsmodels, MixedModels.jl) differ from R's nlme by about 1e-5. |
| Tip: convergence-problems-rma | 6.4e-6 | 8.1e-12 | A Nelder-Mead fit stops 6.4e-6 from R in Python. |
| Analysis: ishak2007 | 2.4e-6 | 2.5e-6 | Heteroscedastic autoregressive (HAR) model: R's default nlminb stops 1.3e-10 lower in log-likelihood than Python and Julia, so tau2 differs by 2.5e-6 (shown on the page). |

Some quantities are not compared at all, because a comparison would be meaningless:

- `tips-testing-factors-lincoms`: The exact permutation test differs from R by 3.6e-5 in Python. Random permutations (permr_) cannot reproduce R's random stream and are not compared.
- `tips-convergence-problems-rma-mv`: Optimisers other than nlminb are stand-ins and stop at different points (shown on the page). The ok flags (did the optimiser converge, 1 or 0) are not compared.
- `tips-speeding-up-model-fitting`: Run times are not compared.
- `analyses-rare-events-nissen2007`: Exact conditional likelihood (CM.EL) with heterogeneity: Python fits where R's default optimiser fails and reports a log-likelihood of -18.88 against R's -32.08; Julia fails with every optimiser (shown on the page). The two flags that record which optimiser stopped with an error are not compared. The other 143 quantities agree within 1e-4.
- `plots-permutation-distribution`: The p value of a random permutation test cannot follow R's random stream (0.011 in R, 0.004 in Python and Julia, Monte Carlo) and is not compared. The exact tests agree to 2.2e-14.
- `plots-profile-likelihood-multilevel`: At one grid point of the rho profile (rho = -0.39357) R and Python give NA and Julia fits; the count of NA points and the sum of the log-likelihoods over the grid are therefore not compared (shown on the page).

A match on these pages shows agreement for the data and options on the page. It does not prove agreement everywhere; the pages were chosen to show how each function is used, not to find failures.

## 3. The optimiser `nlminb`: bitwise equal to R

R's `rma.mv()`, the location-scale model of `rma()` and `selmodel()` use R's optimiser `nlminb()` by default. Both packages contain a translation of that routine (the quasi-Newton code written in Fortran and C for R), including its stopping rules, its messages and its convergence codes. We tested it as follows.

- 2,344 test problems: 44 named ones (for example Rosenbrock's function, limits on iterations, regions where the objective is not a number) and 2,300 randomly generated objectives with fixed seeds.
- For each problem we compared the optimum and the objective value **as bit patterns**, the convergence code, the number of iterations, the number of function and gradient evaluations, the message and the number of warnings, against real R 4.6.0 `nlminb()`.

| System | Python | Julia |
|---|---|---|
| arm64 macOS | identical on all 2,344 | identical on all 2,344 |
| x86-64 Linux | not claimed as bitwise (tolerance test) | identical on 2,279 of 2,344; the 65 others all come from four families whose objective calls `exp` or `log`, where the system maths library rounds some values differently |

Two conditions apply to the word bitwise. First, R itself must be linked to its reference BLAS (the linear-algebra library): with the BLAS that comes with R on macOS (Apple's vecLib) R's own `nlminb` result differs in the last bits, and then no translation can match it bit for bit. Second, Python needs `math.fma` (Python 3.13 or later) for the fastest route; an exact fallback gives the same bits.

Bitwise equal does not mean that every model fit equals R's. The objective function of a model (the likelihood) is computed by our own code, which agrees with R's to about 1e-15 but not bit for bit, and `nlminb` amplifies such differences when a fit is nearly flat. Measured on `rma.mv()` fits against R 5.3-4:

- Julia: 97 of 101 recorded fits agree with R to within 1e-6 on every compared quantity (Linux; 96 on macOS), and 77 to 79 within 1e-8.
- Python: 81 of 86 recorded fits are clean against R on macOS and 82 of 86 on Linux. R compared with itself on a different BLAS gets 78 of 86.

The causes of the remaining differences are rounding in the stopping point, flat likelihoods (see the next section) and optimisers other than `nlminb`.

## 4. Deliberate differences from R

These are choices, not errors. We tell you so you can decide whether they matter for you.

- **A fallback when `nlminb` reports code 7 or 8 in `rma.mv()`.** R stops with the error "Optimizer (nlminb) did not achieve convergence" when `nlminb` returns singular (7) or false (8) convergence. On a flat likelihood, for example when a variance component is at zero, which of these codes comes out depends on the last bits of the objective, so R itself converges in some such fits and stops in others, and the same fit can behave differently on two machines. Both packages instead rerun the fit with a BFGS plus Newton optimiser from the starting values and **issue a warning** that R would have stopped. A second person checked the Python fallback against R on 60 simulated data sets (the Julia fallback has not been checked this way yet) and found that the warning is not a reliable prediction of what R does: it said R would stop in two fits where R converged, and in three fits where R stopped there was no warning. When both converge (54 of 60), the Python coefficients and standard errors agree with R to 1e-6, and each fallback fit has a higher likelihood than R's own BFGS fit, so treat the warning as "R might stop here" and the estimates as sound. Any other `nlminb` failure (iteration limit, evaluation limit, a control value out of range) is an error, as in R. Location-scale models and `selmodel()` keep R's strict rule.
- **Our own engine for `rma.glmm()`.** R uses lme4, glmmTMB and BiasedUrn for some methods; these packages are not available here, so both packages use their own fitting code. The results are close but not identical, and the gap depends on the method (section 5).
- **Other R packages are replaced.** Where a worked page uses an R package that has no counterpart (for example `boot`, `glmulti`, `MuMIn`, `mice`, `nlme`, `lme4`), the page uses our own loop or the nearest Python or Julia package and says which. Such comparisons are marked on the page.
- **Random numbers.** Permutation tests, bootstraps and simulated envelopes use random draws. Both packages reproduce R's random number generator for a fixed seed in the cases that were tested (Python: permutation tests, the random subsets of `gosh()` and the envelope of `qqnorm()`; Julia: the random subsets of `gosh()`, the envelope of `qqnorm()` and `vif(sim=)`). Elsewhere, results with random draws can differ from R by simulation noise.
- **Argument names and indexing.** Names that contain a dot in R (`rma.mv`, `rstudent.rma.uni`) become names with an underscore, some argument names change, and Python counts from 0. The [cheat sheet](cheat-sheet.html) lists them.
- **Drawings.** Figures come from matplotlib (Python) and Makie (Julia). For the plot functions the tests compare the recorded drawing calls with R's (coordinates, labels, colours); the pictures themselves are not compared pixel by pixel and look different in details such as fonts.
- **Julia: a funnel plot after trim and fill draws every study.** When `trimfill()` fills in no study (`k0 = 0`) and the fit has a study with missing data, `funnel()` in R 5.3-4 leaves out one study for each missing study that comes before the last study used. This is a length mismatch in R's code (the same fit drawn without `trimfill()` shows all studies), and the current development version of R metafor still has it. Julia draws every study; everything else in the plot equals R. A second person confirmed this in R's source and on fresh cases.
- **Julia: the bias-corrected correlation (`escalc(measure="UCOR")`) where R's helper library is off.** For a small correlation and an even sample size from 8 to 22, R computes a hypergeometric function with the gsl package, and the value gsl returns is larger than the largest value that function can take. For one study of `dat.cohen1981` this makes R's estimate 5.3e-4 (relative) too large. Julia sums the series itself and agrees with a 256-bit calculation to 1.7e-14, so Julia keeps its value. A second person saw the difference; the explanation is the author's and has not been checked independently yet. Python also sums the series itself; it was not rechecked for this entry.
- **Python and Julia: `vif(sim=, reestimate=TRUE)` for the scale part of a location-scale model.** In R 5.3-4 the simulation for the scale part refits with the location coefficients (an argument is not passed on inside R, which looks like a slip; R stops with an error when the scale part has more coefficients than the location part). Both packages use the scale coefficients. The simulated values then differ from R's, by up to 50 percent in one checked case, while the location part and the variance inflation factors themselves agree with R. Two independent checks saw the difference and confirmed its cause in R's source.
- **Python: the default of `add` in `rma()` now equals R.** For ten measures (for example `AS`, `PHI`, `PFT`, `IRFT`), R adds nothing to zero cells unless you ask for it. Python's `rma()` used to add 1/2 there, which changed estimates for data with zero cells. It now follows R's rule. An independent check on about 13,000 fresh cases found no remaining difference caused by this rule. If you ran such a model with an earlier build, rerun it. The saved numbers of the worked page on proportions are from before this repair.
- **Reference values per machine type.** R itself gives different last bits on Apple arm64 and on x86-64 Linux for some routines (`rnorm()`, `qnorm()`, the smoother behind the `qqnorm()` envelope), and for some seeds it draws different random subsets in `gosh()`; this was measured with R alone on both machines. Where a test compares bit for bit, it therefore uses R's values from the machine type it runs on. In Python, `gosh()` follows R on both machine types (checked independently), and the `rma.glmm()` tests use a separate table of measured gaps on Linux (not yet checked independently). In Julia, the Linux tables were added in the latest round (not yet checked independently); the smoother follows the Apple arithmetic everywhere, so a `qqnorm()` envelope on Linux can differ from R on Linux by about 1e-8. Other machine types have no reference values yet.
- **Python: tetrachoric correlation (`RTET`) for a table with exactly one zero cell.** This is an open gap, not a choice. With one zero cell and nothing added, R sets the estimate to -1 or +1 and takes the variance from a numerical second derivative that is either exactly zero (the study is dropped) or rounding noise (the study is kept with almost no weight). Python can land on the other side: in an independent check, 4 of 18 such tables differed, in both directions, and each one changes the number of studies in `rma()` by one. Tables without a zero cell agree with R to 1e-9. Add a continuity correction, or treat `RTET` results for such tables with care in either program.

## 5. Known gaps

The full list is in the ledgers behind the scoreboard; the main ones are these.

**In both packages**

- `rma.glmm()`: our own engine. Python: of the 336 reference cases 278 are fits; 100 of those are more than 1e-4 from R and 105 are within 1e-6, and R's errors are reproduced in 52 of 53 cases (a second person checked this on 2 December; a count on 26 November, with older code, gave 189 of 336 cases above 1e-4). `CM.EL` maximum-likelihood estimates are about 1e-10 from R except when the heterogeneity is below its tolerance, but the standard errors and tests that come from the numerical Hessian are limited by noise, because R's own values move when its numerical settings change. Whether such a fit succeeds or stops with R's convergence error on near-zero heterogeneity depends on the last bits and differs by platform (agreement with R's outcome on new data: 15 of 17 cases on a Mac, 13 of 17 on Linux). The gaps of `UM.FS`, `CM.AL` and `UM.RS` are at the arithmetic floor of our own engine, because the source of lme4's minqa optimiser is not available. `glmmTMB` is not available. Julia: coefficients up to 1.2e-4 relative, standard errors of `UM.RS` 0.4 to 3.7 percent away from R. In Julia the fixed-effect `CM.EL` standard error is now exact (it matches an exact calculation to 2e-13 on ten fresh fits; R's own default is off by up to 1.4 percent, and R is also unreliable there for the heterogeneity test when a study sits on the boundary). Two earlier Julia defects are closed and were checked by a second person: the standardised moderator of `RD` fits is now computed bit for bit as R's `scale()` does (so the set of warnings equals R's when R uses its reference linear-algebra library), and the warning that the standard errors of a `CM.EL` maximum-likelihood fit look unusually small or large is now issued as in R. Two Julia differences remain: `CM.EL` fitted by maximum likelihood is fragile when the heterogeneity is near zero (for `dat.hahn2001`, `dat.nissen2007` and `dat.hine1989` Julia and R differ in whether the fit stops; R itself differs between a Mac and an x86-64 Linux machine here), and for `RD` with an integer moderator on `dat.dorn2007` Julia gives one extra warning from its mixed-model engine that R does not give. On Linux some Python fits are further from R than on a Mac, because a long simplex search takes another path. Treat results from `rma.glmm()` as approximate unless you have checked them against R.
- Location-scale models, `rma(scale=)`: `optbeta`, `randhet` and `link="identity"` exist in both packages and were checked independently against fresh R cases (equal, including R's own warning when it cannot invert the Hessian). Standard errors and other numbers that come from the numerical Hessian differ from R in some models (R differs from itself in these numbers when it uses another linear-algebra library). `permutest()` of such models differs from R in some cases, because refits fail at different permutations. In most checked examples the p-values differ by a few percent; in a few small, degenerate examples (5 or 6 studies) the difference is much larger, and R differs from itself by about as much when it uses another linear-algebra library (we describe this as equal to R up to R's own spread). Where no refit fails, Python equals R to 1e-16.
- `selmodel()`: type `stepcon` and the optimiser `solnp` now work in both packages (a translation of the R package Rsolnp) and were compared by a second person with fresh R runs: the main fit agrees with R to about 1e-8 in the log-likelihood and 1e-5 in the estimates (Python) and 4.5e-7 for fits with an interior optimum (Julia). Three things stay open. The likelihood-ratio test of the heterogeneity (`LRT.tau2`) for `stepcon` is decided by rounding: R itself gives other numbers with another linear-algebra library or after a change of 1e-13 in the data, and Python differs from R under both libraries in 2 of 14 new fits; Julia differs by 7 percent on one new input. Fits with a weight on its bound can differ from R by about 1e-4 (Julia) because R's own result is not reproducible there. The optimiser `nloptr` and a few others (for example `nlm`, `bobyqa`, `ucminf`) are not available. In Python the optimisers `constrOptim.nl`, `alabama` and `auglag` now work for `stepcon` (a translation of the R package alabama) and so does `hesspack="calculus"`; a second person found them equal to R to 1e-14 in 41 fits and to 1e-9 for the calculus Hessian in 20 fits, except with the default start values, where a one-bit difference in the starting heterogeneity can make Python stop where every R build fits, or fit where R stops. In Julia `alabama` is approximated by another routine and differs from R by about 3.5e-4 in one checked fit.
- `rma.mv()`: `optbeta`, `vccon`, `lambda1`/`lambda2`, `nearpd` and `restart` exist in both packages and were checked independently against fresh R cases. Optimisers other than `nlminb` (and, in Python, R's BFGS and Nelder-Mead) are stand-ins that stop at slightly different points. With `vccon`, R counts too few parameters, so its information criteria differ from the two packages, which count them correctly. In Julia, `beta=` (fixed coefficients) now equals R in the number of parameters, the residual degrees of freedom, the information criteria, the tests and the prediction intervals of `ranef()` (checked by a second person on six fresh fits), and fits with `struct="GEN"`, `"GDIAG"` and the spatial structures print exactly as R's. In Julia, `predict()` and `ranef()` of `GEN` and `GDIAG` fits now equal R's layout (checked by a second person on three fresh fits). Two Julia differences remain for spatial fits: a fit where R stops with its message "convergence = 1" stops in Julia with a message that lacks those words, and `SPLIN` is a knife edge, so that on 2 of 16 new inputs one program fits and the other stops. Phylogenetic structures are not available.
- `deltamethod()`: compared with R's own function (R package calculus) in both packages, on fresh cases of orders 1 to 3. Julia is within 1.1e-8 of R. Python equals R on an Apple arm64 Mac and is expected to be about 1e-7 from R on Linux and Windows, because R's own sums differ there (inferred; not measured, as calculus is not installed on the Linux server).
- `conv.fivenum()`: the methods `qe`, `bc`, `mln` and `blue` (R packages estmeansd and metaBLUE) are translated in both packages and were compared by a second person with fresh R runs: `blue`, `bc` and `mln` match to 5e-15 or better, `qe` to 1e-10 in Python (1e-5 when the gamma distribution is chosen) and 7e-8 in Julia. The name counts as Done, with a licence note: the estmeansd translation (GPL 3 or later) is now a separate optional add-on in each package, and each main package is labelled GPL 2 only (decision of 2 December). Translations of the GPL 3 packages calculus and clubSandwich, and of pracma (in Julia it is not settled whether the pracma code is a translation), are still inside the main packages; that is an open question for the owners, not decided.
- `reporter()`: writes the report text, equal to R's line by line in the cases a second person checked (Python 14 of 14, Julia 12 of 12). Python can also render it to html, pdf or docx, through an installed R (the report code is R code). Julia does not render it.

**Python only**

- Plots: extra graphics arguments such as `las` or `cex.axis` are accepted and recorded, but not all of them change the drawn figure.
- Printed output of location-scale models and of one `anova()` case differs from R in digits that come from the numerical Hessian; in the cases a second person checked, 64 of 72 and then 64 of 64 printed texts equal R's, and the others are fits where R's own two linear-algebra libraries also differ. We call this equal to R up to R's own spread.
- `profile()` of location-scale models was checked by a second person on 7 new fits and agrees with R to 1e-5 or better.

**Julia only**

- `emmprep()` returns the inputs for the R package emmeans, not an emmeans object (emmeans is R only).
- `llplot()` for odds ratios is compared with R and agrees (1e-12), including the form with `n1i` and `n2i` but without `bi` and `di` (2e-13). `llplot("GEN", subset=)` stops in R and now stops in Julia with R's message.

**Tests that still fail.** On the latest full runs on a Linux server (2 December), Python had 21,559 tests passing and 49 failing (13 skipped, 13 expected failures), and Julia 26,436 passing, 16 failing or erroring (14 failures and 2 errors) and 114 marked as known-broken (111 test files, Julia 1.13.3). Both runs were made by a second person, on 2 December. The number of known-broken tests rose from 8 to 114 because three `rma.glmm()` test files that the nightly runner used to count as zero tests are now counted; their known differences from R are marked as broken, not failing. Two caveats apply to those files: their tolerance for fields that depend on the optimiser is 1 percent, not the 1e-4 their header states (so the comparisons of `update()` would not notice a coefficient that is 0.1 percent off), and their lists of cases that must match freeze today's behaviour on a Mac. Two of the 14 failures are `CM.EL` fits on one data set (`dat.laopaiboon2015`) on Linux, where R itself reports a Hessian problem; they test rounding noise. Of the 13 skipped Python tests, 4 are cases whose old R reference lacked an R package, 4 are checks that run only on an Apple arm64 Mac, and one renders a report and needs R, which the server does not have. In both, no test that passed earlier fails now. The failures concentrate in the printed output of location-scale models, `rma.glmm()`, `selmodel()` and the differences listed above.

Each worked page ends with a section called Not yet available that lists what we found missing while writing it, and the [Limitations](limitations.html) page collects what does not work yet.

## 6. If you find a difference

Please tell us. The most useful report is a few lines of R code that give one number, the same few lines in Python or Julia that give another, and the versions of each. If R's result is the one that looks wrong, tell the maintainers of R metafor as well; R's results are the reference here, but that does not make them beyond question.

## Where the numbers come from

- The scoreboard: the two ledgers (`LEDGER-python.csv` and `LEDGER-julia.csv`, recounted on 2026-12-02) in the shared content folder of this project.
- The worked pages: the saved result files of each page (`results_R.json`, `results_Python.json`, `results_Julia.json`), compared by the build with the tolerances in `agreement-policy.json`.
- The optimiser: the project's test reports for the Python and Julia translations of `nlminb`, each checked against R 4.6.0.
- Page generator: `build_page.py` in the same folder rewrites this page from those files.
