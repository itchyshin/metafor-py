# Mirror wave 2: coverage audit and page plan

Date: 2026-11-30. Planning only: no page was written and no model was fitted for this plan.

## How this audit was done

- Compared the wiki inventory (107 content pages) with mirror-wave1/PAGES.md (61 pages), the site sources of both documentation sites (analyses, plots, notes, examples, reference, features, cheat sheet, function map, limitations, news) and the two ledgers in match-r/.
- "blocked_by" entries below come from reading the source of the Python and Julia copies and the ledgers. They were NOT tested by running code, because the machine load average stayed above 20 for the whole audit (limit 12). Every entry marked "to test" must be tried in R, Python and Julia by the page writer before the page says anything is missing. The ledgers are known to be stale in places (wave 1 found false "not available" notes).
- Dataset presence was checked by file name in the Python and Julia data packages: every dataset named below is in both.

## What the wiki has and we now cover

| wiki namespace | pages | covered after wave 1 | still open |
|---|---|---|---|
| analyses | 21 | 20 (19 in wave 1, berkey1998 as analyses/multivariate) | crede2010 |
| plots | 24 | 24 (17 older plot pages, 7 in wave 1) | none |
| tips | 35 | 35 (32 in wave 1, 3 as plot pages: aggregated, exact-ci, missing) | none |
| news | 12 yearly pages | R NEWS file shown on news/r-news | a dated page about OUR copies (see `updates`) |
| other | 15 | home, features, installation, diagram, indexes, help, faq | updates, todo, contributors, links |

So the wiki itself is almost fully mirrored. Wave 2 therefore has three parts:

1. Wiki-style site pages we lack: `updates`, `datasets`, `recipes`, `credits-and-links`, plus the one open analysis (`analyses-crede2010`, whose dataset is now bundled).
2. Worked analyses for features that the wiki only touches or that wave 1 marked partial: selection models, location-scale models, cluster-robust inference, rma.glmm, funnel asymmetry tests, network and multivariate models, phylogenetic and spatial models.
3. A few tips and plot pages for functions with no page yet (conv functions, deltamethod, permutation plot, profile plot for multilevel models, BLUPs for multilevel models).

Not planned, because it exists: the function-by-function map from R names to Python and Julia names is already on features.html (one row per R function with both names), cheat-sheet.html (argument names) and function-map.html (diagram), and the reference section has one page per function. If the owner wants a single short "R name to our name" lookup page, it can be generated from diagram-tips-features/parity-table.json by the registration agent; no new numbers are needed.

Not planned, because it is in wave 1: rothman2008, stijnen2010, vanhouwelingen1993/2002, clogit tip, different-tau2 tip and the other 55 pages.

## The batch (24 pages, most valuable first)

Size: S under 1 h, M 1 to 3 h, L over 3 h of agent work. Namespace decides the site path: analyses/<name>.html, plots/<name>.html, notes/<name>.html, other pages at the top level.

| # | slug | title | namespace | R functions | datasets | size | blocked_by |
|---|---|---|---|---|---|---|---|
| 1 | updates | Updates: what changed in the Python and Julia copies, by date | other | none (a few re-run checks: rma, rma.mv, rma.glmm, selmodel) | dat.bcg, dat.konstantopoulos2011 | M | none; every dated entry needs a source in the project notes and, where it claims agreement with R 5.3-4, a re-run number. Include a short "what is next" section (takes the place of the wiki to-do page) |
| 2 | datasets | Datasets: the metadat data in R, Python and Julia | other | escalc, rma, forest, funnel (for the three summary figures) | all metadat datasets (table from the data manifest); figures for dat.bcg, dat.konstantopoulos2011, dat.senn2013 | L | none; count the datasets from the manifest of each package and report any that differ between languages (list-type data: dat.lim2014, dat.maire2019, dat.moura2021, dat.metap are split into several files) |
| 3 | recipes | Frequently needed recipes | other | escalc, rma, predict, confint, anova, forest, funnel, leave1out, aggregate, to.long, to.wide, weights | dat.bcg, dat.normand1999, dat.assink2016 | M | none; about 12 short task-first recipes ("pool odds ratios", "add a subgroup row", "export a results table"), each with pandas / DataFrames idioms |
| 4 | analyses-crede2010 | Crede et al. (2010): class attendance and grades | analyses | escalc (ZCOR, COR), rma (HS), rma.mv, predict, transf.ztor | dat.crede2010 | M | none (dataset is now bundled in both data packages) |
| 5 | analyses-selection-models | Selection models: step functions and smooth weight functions | analyses | selmodel (stepfun, beta, halfnorm, negexp, logistic, power), confint, profile, plot, anova | dat.lehmann2018, dat.baskerville2012 | L | to test: type "stepcon" raises in Python and Julia (source); optimisers other than BFGS / Nelder-Mead; plot ci= uses random draws |
| 6 | analyses-location-scale | Location-scale models: predictors of heterogeneity | analyses | rma (scale=), anova, predict (newscale), confint, permutest, profile | dat.bangertdrowns2004 | M | to test: link="identity", optbeta and randhet raise in Python and Julia (source); confint and profile for the scale part differ from R in some ledger cases; the wave 1 tip covers only the subgroup case |
| 7 | analyses-cluster-robust | Cluster-robust inference for dependent effect sizes | analyses | vcalc, rma.mv, robust (adjust, clubSandwich), anova, predict | dat.tannersmith2016 | M | to test: robust(clubSandwich=TRUE) raises in Julia (source) and has a CR2 path in Python; R needs the clubSandwich package installed |
| 8 | analyses-network-senn2013 | Network meta-analysis from contrasts: glucose-lowering drugs | analyses | escalc, contrmat, vcalc or bldiag, rma.mv, predict, anova, forest | dat.senn2013 | L | to test: contrmat arguments in Julia; consistency versus inconsistency model |
| 9 | analyses-network-hasselblad1998 | Network meta-analysis from arm-level counts: smoking cessation | analyses | to.long, escalc, contrmat, rma.mv, predict | dat.hasselblad1998 | M | none known; do after page 8 and share its helper code |
| 10 | analyses-rare-events-nissen2007 | Rare events: Mantel-Haenszel, Peto and exact models compared | analyses | escalc (add, to, drop00), rma, rma.mh, rma.peto, rma.glmm (UM.FS, CM.AL, CM.EL) | dat.nissen2007 | L | rma.glmm: Python and Julia use their own fitting code, wave 1 measured differences up to 2e-3 in standard errors; R CM.EL needs control dnchgcalc because BiasedUrn is not installed; show the measured differences |
| 11 | analyses-proportions-glmm | Pooling single proportions: transformations against a binomial model | analyses | escalc (PLO, PFT, PAS), rma, rma.glmm (PLO), predict, transf.ilogit, transf.ipft.hm | dat.pritz1997 | M | rma.glmm as in page 10 (PLO fits agreed with R in wave 1) |
| 12 | analyses-funnel-asymmetry-magnesium | Funnel asymmetry tests and their options: the magnesium trials | analyses | regtest (model, predictor), ranktest, trimfill (estimator, side), fsn (four types), funnel, cumul | dat.egger2001 | M | none known; must go beyond analyses/pubbias (which runs each test once on dat.hackshaw1998) by comparing the options |
| 13 | analyses-kalaian1996 | Two outcomes per study with missing outcomes: coaching for the SAT | analyses | vcalc, rma.mv (UN, random = ~ outcome over study), anova, predict | dat.kalaian1996 | M | none known |
| 14 | analyses-ishak2007 | Repeated measurements over time: autoregressive structures | analyses | vcalc (time1, phi), rma.mv (struct HAR, AR, CAR), anova, predict | dat.ishak2007 | M | to test: struct AR/HAR/CAR are listed in the Python source; Python optimiser for rma.mv is not R's nlminb, so small differences are expected and must be shown |
| 15 | analyses-phylogenetic-lim2014 | Phylogenetic meta-analysis: a known correlation matrix among species | analyses | rma.mv (R=, Rscale), vcv (ape in R), confint | dat.lim2014 (data plus tree) | L | to test: vcv_phylo exists in Python and Julia; R needs ape for the tree; Julia cooks_distance/dfbetas raise with R= (do not use them) |
| 16 | analyses-spatial-maire2019 | Spatially correlated effects: distance-based structures | analyses | rma.mv (struct SPGAU, SPEXP, dist=), profile, predict | dat.maire2019 (data plus distance matrix) | M | to test: user distance matrix through dist=; dist="gcd" raises in Python and Julia (source); profile plot with several components |
| 17 | analyses-matreg-craft2003 | Regression from pooled correlation matrices | analyses | rcalc, rma.mv, vcov, matreg | dat.craft2003 | M | to test: rcalc in Julia; Julia matreg rejected a scalar x in wave 1 |
| 18 | analyses-cumulative-lau1992 | Cumulative meta-analysis over time | analyses | escalc, rma, cumul (order), forest, leave1out | dat.lau1992 | S | none known |
| 19 | tips-effect-size-conversion | Recovering effect sizes from incomplete reports | tips | conv.2x2, conv.wald, conv.fivenum, conv.delta, escalc | invented tables | M | conv.fivenum methods qe, bc, mln, blue raise in Python and Julia (source; they need other R packages in R too); to test the rest |
| 20 | tips-deltamethod | Standard errors of transformed estimates: the delta method | tips | deltamethod, coef, vcov, se, predict (transf) | dat.bcg | S | to test: Python coef()/vcov() reject deltamethod objects in the ledger (use coef_deltamethod); Julia suite failed in the ledger; R may need the calculus package |
| 21 | tips-blup-ranef-multilevel | Study-level predictions from multilevel models | tips | ranef, blup, predict, rma.mv, forest | dat.konstantopoulos2011 | M | to test: Julia ranef raises for GEN/GDIAG and for fits without stored data (source); blup for rma.mv does not exist in R either |
| 22 | plots-permutation-distribution | Plot of a permutation distribution | plots | permutest (exact, iter), plot | dat.hine1989 or a small invented set | S | random permutations cannot follow R's stream (use exact=TRUE or shared index files, as in wave 1) |
| 23 | plots-profile-likelihood-multilevel | Profile likelihood plots for multilevel models | plots | rma.mv, profile (sigma2, tau2, rho), plot, confint | dat.konstantopoulos2011, dat.berkey1998 | M | to test: plot of a profile with several components is marked missing in both ledgers; plots/profile.html covers rma.uni only |
| 24 | credits-and-links | Credits, licences and further reading | other | none | none | S | none; own text, links to the R package, the wiki, metadat and the cited papers (takes the place of the wiki contributors and links pages); no numbers |

## Order and dependencies

- Pages 1 to 4 have no technical blockers and give the wiki-style look the owner asked for; do them first.
- Pages 5 to 7 and 10 to 12 are the "fixes landed" group (selmodel, location-scale, robust, rma.glmm, bias tests). Each must start with a short test script that tries every option it plans to show in all three languages, and record the result in the page folder.
- Pages 8 and 9 share code (contrast matrix, league table); 13 to 17 are independent of each other.
- Pages 19 to 24 are small fillers that can run in parallel with anything.

## Rules for the writers (repeated from the task)

Own prose, code and figures; one attribution line with a link per page; no em dashes; each language idiomatic (pandas / numpy / matplotlib names in Python, DataFrames / Makie in Julia); every number from R 5.3-4, the Python copy and the Julia copy; three outputs plus an agreement note; a "Not yet available" note only after testing, naming the language; one process, OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=2; append one line per finished page to mirror-wave2/PAGES.md.
