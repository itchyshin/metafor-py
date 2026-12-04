plots-labbe-plot | L'Abbe Plot | plots | written | labbe FULL (IRR/IRD/IRSD run in R, Python and Julia; pi for rma.mh and any labbe() call on rma.peto fail in R too, and the copies match R)
plots-forest-plot-revman | Forest Plot in RevMan Style | plots | written | partial: Python and Julia renderers ignore italic (font = 3) and Python bold headings need a manual fix; text overlays (favours labels, heterogeneity line) work in all three
tips-convergence-problems-rma | Convergence Problems with the rma() Function | tips | written | none (Python Nelder-Mead stops 6.4e-6 from R in rma_mv; documented on page)
analyses-yusuf1985 | Yusuf et al. (1985) | analyses | written | Julia llplot PARTIAL (OR density ~1e-10 relative vs BiasedUrn; PETO/RR/RD not in R either); R llplot not run (BiasedUrn not installed), R figure and likelihood values from a base-R conditional likelihood
help | Documentation and Help | other | written | none
tips | Tips and Notes (index) | other | written | none (index only, no code; links point to ../tips-<slug>/page.md and need rewriting by the registrar)
faq | Frequently Asked Questions | other | written | none
tips-comp-mh-different-software | Comparing the Mantel-Haenszel method across programs | tips | written | none
analyses-raudenbush1985 | Raudenbush & Bryk (1985) | analyses | written | none (Python regplot prediction object partial, figure complete)
analyses-raudenbush2009 | Raudenbush (2009) | analyses | written | none
tips-diff-omnibus-vs-individual-tests | Difference Between the Omnibus Test and Individual Tests | tips | written | none used (vif(sim=TRUE) and rma.mv vif reestimate not run; noted on page)
analyses-miller1978 | Miller (1978) | analyses | written | none (Julia forest needs transf wrapped in a function because targs is a keyword; noted on page)
analyses-morris2008 | Morris (2008) | analyses | written | none (Julia cmicalc keyword is correct, not method; outputs equal R)
analyses-normand1999 | Normand (1999) | analyses | written | none
plots-funnel-plot-with-limit-estimate | Funnel Plot with Limit Estimate | plots | written | none
tips-hunter-schmidt-method | Hunter and Schmidt Method | tips | written | none
tips-i2-multilevel-multivariate | I2 for Multilevel and Multivariate Models | tips | written | none
tips-increasing-tau2-when-adding-moderators | Increasing Value of tau2 When Adding Moderators | tips | written | none
tips-assembling-data-or | Assembling Data for a Meta-Analysis of Odds Ratios | tips | written | none
tips-assembling-data-smd | Assembling Data for a Meta-Analysis of SMDs | tips | written | none
tips-bootstrapping-with-ma | Bootstrapping with Meta-Analytic Models | tips | written | none (R boot package replaced by own resampling loops with shared index files)
analyses-berkey1995 | Berkey et al. (1995): random-effects meta-regression of the BCG trials (EB) | analyses | written | none
analyses-dersimonian2007 | Comparing estimators of the between-study variance | analyses | written | none
analyses-gleser2009 | Several treatments against one control: block-diagonal covariance matrix | analyses | written | none
tips-ci-for-r2 | Confidence intervals for R2 in a meta-regression | tips | written | none (R boot package replaced by own resampling loops)
tips-input-to-rma-function | Giving effect sizes to rma(): variances or standard errors | tips | written | none (Julia rma takes yi and vi by position only and does not give the standard-error name warning; both noted on the page)
tips-meta-regression-with-log-rr | Reading meta-regression coefficients when the outcome is a log risk ratio | tips | written | none
tips-model-selection-with-glmulti-and-mumin | Model selection and multimodel inference for a meta-regression | tips | written | glmulti and MuMIn are R packages: all-subsets AICc selection, weights, importance, model averaging and multimodel prediction written by hand in R, Python and Julia; checked against MuMIn in R; figures drawn with base graphics, matplotlib and CairoMakie
tips-model-selection-with-glmulti | Model Selection with an All-Subsets Search (replaces the glmulti page) | tips | written | none (superseded page; glmulti itself is an R package, replaced by an own AICc loop over rma fits)
tips-models-with-or-without-intercept | Meta-Regression Models With or Without an Intercept | tips | written | none
tips-multiple-factors-interactions | Models with Multiple Factors and Their Interactions | tips | written | none (own contact-by-tester factor used because setting x tester has an empty cell; Python Escalc column assignment bug noted)
tips-clogit-paired-binary-data | Matched-pair binary data: conditional logistic regression in a meta-analysis | tips | written | rma.glmm PARTIAL (PLO fits agree with R; clogit/glmer R-only cross-checks, statsmodels for Python)
analyses-rothman2008 | Rothman et al. (2008) | analyses | partial | rma.glmm CM.EL not run: R needs BiasedUrn (not installed), so no three-way comparison; UM.FS, UM.RS, CM.AL shown
tips-multiple-imputation-with-mice-and-metafor | Multiple imputation for missing moderators | tips | written | mice is R only: own chained predictive mean matching (bootstrap) plus Rubin's rules in all three languages; R-only plausibility table against mice 3.19.0; no figure
tips-non-linear-meta-regression | Curved relationships in meta-regression | tips | written | figure uses regplot with pred=<predict object> and xvals, tested working in R, Python and Julia; rcs/ns/mgcv bases are R only (own restricted cubic spline basis; thin plate spline not covered)
tips-random-effects-mh-method | The random-effects Mantel-Haenszel method | tips | written | none (own invented data, 5 trials)
tips-regression-with-rma | Linear Regression and the Mixed-Effects Meta-Regression Model | tips | written | none (own invented data replace R stackloss; Python statsmodels WLS, Julia weighted least squares written out)
tips-rma-vs-lm-and-lme | A Comparison of rma() and lm() and lme() (superseded) | tips | written | superseded; short guide page with no code, points to tips-regression-with-rma and tips-rma-vs-lm-lme-lmer
tips-rma-vs-lm-lme-lmer | A Comparison of rma() and lm(), lme(), lmer() | tips | partial | lme/lmer results are R only; Julia has an independent fixed-variance mixed-model route (MixedModels.jl 4.36.0, sigma keyword, agrees with rma.mv/rma) shown from Julia only and needs MixedModels in the Julia env; Python has no such route (statsmodels MixedLM 0.15.0 has no weights and cannot fix the scale), so Python uses WLS and rma_mv; nlme lme() REML tau2 disagrees with rma() (cause untraced)
analyses-viechtbauer2005 | Viechtbauer (2005) | analyses | written | none
analyses-viechtbauer2007a | Viechtbauer (2007) CIs for tau2 | analyses | written | none (R boot package replaced by a written-out parametric bootstrap with shared normal draws, DL estimator)
analyses-viechtbauer2007b | Viechtbauer (2007) RE models and moderators | analyses | written | none (Python regplot accepted the predict object in the current copy, so the ledger blocked_by note no longer applies)
tips-comp-two-independent-estimates | Comparing Estimates of Independent Meta-Analyses | tips | written | none
tips-computing-adjusted-effects | Computing Adjusted Effects Based on Meta-Regression Models | tips | written | Julia emmprep PARTIAL (returns reference-grid inputs, no emmeans object; marginal means computed by hand from them on the page)
tips-convergence-problems-rma-mv | Convergence Problems with the rma.mv() Function | tips | written | none blocking (Python: only nlminb is R's routine, other optimisers are stand-ins; Julia: nlminb, Nelder-Mead, BFGS are R's routines, nlm and L-BFGS-B stand-ins; Julia BFGS needs 101-120 iterations where R needs 21-30 and stops 1.6e-6 lower, cause unknown, shown on page; Python UN correlations differ from R up to 4e-6)
plots-contour-enhanced-funnel-plot-2 | Contour-Enhanced Funnel Plot 2 | plots | written | none for the content shown; R axis-style arguments (xaxs, yaxs, las, lty=0) not taken by the Python and Julia funnel, explicit limits used
plots-forest-plot-bmj | Forest Plot in BMJ Style | plots | written | invented data; fonts argument: R only (Python accepts and ignores it, Julia errors); predstyle dist, preddist and predlim tested and work in all three
plots-forest-plot-orchard-style | Forest Plot in Orchard Style | plots | partial | subset of dat.moura2021 (5 subphyla, up to 100 correlations each) instead of all 1828 rows; full 1828-row fit run once per language for timing only (R 92 s sparse, Python 267 s, Julia 437 s); transparent colours work in all three (8-digit hex); orchaRd package not available in Python and Julia; x axis title added by hand in Python; phylogenetic tree not used
analyses-stijnen2010 | Stijnen et al. (2010) | analyses | written | rma.glmm PARTIAL: UM.FS (OR, IRR) and CM.EL standard error differ from R by up to 1.9e-3 (shown on page); R CM.EL run with control dnchgcalc=dnoncenhypergeom because BiasedUrn is not installed
analyses-vanhouwelingen1993 | van Houwelingen et al. (1993) | analyses | written | rma.glmm PARTIAL: CM.EL standard errors differ from R by up to 3.7e-4 (shown on page); Julia llplot fails with n1i/n2i (figure uses ai,bi,ci,di); R llplot not run (BiasedUrn not installed); CAMAN mixture replaced by own grid EM mixture in all three languages
analyses-vanhouwelingen2002 | van Houwelingen et al. (2002) | analyses | written | none blocking (all 62 quantities within 1e-6); Julia matreg rejects scalar x (use [1]); CAMAN mixture not covered; profile and blup/forest steps not included
tips-different-tau2-across-subgroups | Allowing tau2 to Differ Across Subgroups | tips | written | location-scale identity link not in Python/Julia (log link only); Julia rma_mv rejects factor() in random; scale-coefficient SEs differ up to 1.3e-4 and 2 Python permutation p values differ by 0.005 (shown on page)
analyses-henmi2010 | Henmi & Copas (2010) | analyses | written | none
analyses-konstantopoulos2011 | Konstantopoulos (2011) | analyses | written | none
analyses-lipsey2001 | lipsey2001 (outdated redirect; current page on SMD workflow with moderators, invented data) | analyses | written | none
tips-rma-uni-vs-rma-mv | A Comparison of rma.uni() and rma.mv() | tips | written | none (rma.mv estimates agree with R to 3e-9)
tips-speeding-up-model-fitting | Speeding Up Model Fitting | tips | partial | sparse=True/true accepted but fits stay dense in Python and Julia (no speed gain); scipy sparse V passed to Python rma_mv errors; timings shown are not compared
tips-testing-factors-lincoms | Testing Factors and Linear Combinations of Coefficients | tips | written | none (exact permutest p value in Python differs from R by 3.6e-5, one rearrangement of 25740; random permutest cannot reproduce R stream)
plots-gosh-plot | GOSH Plot | plots | written | gosh OK: trim= and the moderator scatter-plot matrix (pairs) run in R, Python and Julia and agree (max diff 2.8e-12); Julia plot_gosh draws too slowly (65535 points not finished in 15 min; 8178-point matrix not in 280 s), so Julia figures are drawn with Makie; Julia gosh prints via Metafor.rtext_gosh
tips-two-stage-analysis | Two-Stage Analysis versus Linear Mixed-Effects Models | tips | written | none blocking (simulated data replace nlme Orthodont; nlme replaced by statsmodels MixedLM and MixedModels.jl, whose variance components agree with nlme to about 2e-5 (MixedModels.jl 5.11.0) or 7e-5 (4.36.0), measured on the page; Julia model script needs an environment with MixedModels.jl, figure by a separate script)
tips-weights-in-rma-mv-models | Weights in Models Fitted with rma.mv() | tips | written | none
