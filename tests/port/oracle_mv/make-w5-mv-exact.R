# Exact-digit copy of planning/w5/make-w5-mv.R (owner ruling 15 Dec 2026): identical except digits=I(17) in toJSON (the inputs
# and results round-trip to the bit) and the output name.  Run from any folder with R 4.6.0 + metafor 5.3-4 (vecLib):
#   R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript make-w5-mv-exact.R    -> oracle-w5-mv-exact.json in the working directory
# Used by tests/port/test_rma_mv_fit.py for the cases in EXACT_ORACLE_CASES only; oracle-w5-mv.json is unchanged.
# W5 oracle for rma.mv: REAL R, metafor 5.3.4.  Every case is described by a JSON "spec" that the Python and
# Julia ports turn into an rma_mv call; R builds its call from the very same spec (fit_spec below).
# Run from the repo root:  ORACLE_LIB=... Rscript planning/w5/make-w5-mv.R
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
library(jsonlite); num <- function(x) if (is.null(x)) NULL else unname(as.numeric(x))
mat <- function(m) if (is.null(m) || !is.matrix(m)) NULL else lapply(seq_len(nrow(m)), function(i) num(m[i,]))
set.seed(20261126)

## ---------------------------------------------------------------- datasets (columns + named matrices)
DS <- list()
cols <- function(d) lapply(as.list(d), function(x) if (is.factor(x)) as.character(x) else x)
d <- dat.konstantopoulos2011; DS$kon <- list(cols=cols(d[c("district","school","study","yi","vi","year")]), mats=list())
d <- dat.berkey1998
DS$berkey <- list(cols=cols(d[c("trial","author","year","ni","outcome","yi","vi","v1i","v2i")]),
  mats=list(V=vcalc(vi=1, cluster=author, rvars=c(v1i, v2i), data=d)))
berkey <- d; berkey$V <- NULL
d <- dat.assink2016
DS$assink <- list(cols=cols(d[c("study","esid","yi","vi","deltype","year")]),
  mats=list(V=vcalc(vi, cluster=study, obs=esid, data=d, rho=0.6)))
d <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
DS$bcg <- list(cols=cols(d[c("trial","author","year","ablat","alloc","yi","vi")]), mats=list())
# synthetic: repeated measures over time (AR / HAR / CAR / CS / HCS / UN / DIAG / ID), unbalanced
st <- do.call(rbind, lapply(1:26, function(s) { nt <- sample(2:5, 1); tt <- sort(sample(1:5, nt))
  data.frame(study=s, time=tt, ctime=c(0,1,2.5,4,7.5)[tt], x=rnorm(1)+0.1*tt, type=sample(c("a","b","c"), nt, TRUE)) }))
rho_s <- 0.6; st$yi <- 0.3 + 0.2*st$x + ave(rnorm(nrow(st)), st$study, FUN=function(z) cumsum(z)*0.3) + rnorm(nrow(st), 0, 0.15)
st$vi <- round(runif(nrow(st), 0.01, 0.06), 4); st$grp <- 1L
DS$syn_time <- list(cols=cols(st), mats=list())
# synthetic: spatial
n <- 36; sp <- data.frame(px=round(runif(n, 0, 10), 3), py=round(runif(n, 0, 10), 3), grp=1L)
sp$g2 <- rep(1:2, length.out=n); sp$yi <- 0.4 + sin(sp$px/3) * 0.3 + rnorm(n, 0, 0.2); sp$vi <- round(runif(n, 0.02, 0.08), 4)
sp$pid <- seq_len(n); Dm <- as.matrix(dist(sp[c("px","py")])); dimnames(Dm) <- list(sp$pid, sp$pid)
DS$syn_sp <- list(cols=cols(sp), mats=list(D=Dm))
# synthetic: GEN (random slopes)
g <- do.call(rbind, lapply(1:30, function(s) { nn <- sample(3:5, 1)
  data.frame(study=s, x=round(rnorm(nn), 3), outc=sample(c("o1","o2"), nn, TRUE)) }))
g$yi <- 0.2 + rep(rnorm(30, 0, 0.3), table(g$study)) + g$x * rep(rnorm(30, 0.3, 0.2), table(g$study)) + rnorm(nrow(g), 0, 0.1)
g$vi <- round(runif(nrow(g), 0.01, 0.05), 4)
DS$syn_gen <- list(cols=cols(g), mats=list())
# synthetic: known correlation matrix (phylogeny-like) for argument R
ns <- 18; A <- matrix(rnorm(ns*ns), ns); Rm <- cov2cor(crossprod(A) / ns + diag(0.3, ns))
sr <- data.frame(species=rep(1:ns, times=sample(1:3, ns, TRUE))); sr$obs <- seq_len(nrow(sr))
sr$x <- round(rnorm(nrow(sr)), 3); sr$yi <- 0.3 + 0.1*sr$x + as.numeric(t(chol(Rm)) %*% rnorm(ns))[sr$species]*0.3 + rnorm(nrow(sr), 0, 0.2)
sr$vi <- round(runif(nrow(sr), 0.01, 0.06), 4); Rm2 <- Rm; Rm2[Rm2 < 0] <- 0; Rm2 <- Rm2 * 0.9 + diag(0.1, ns)  # cov-like (non-unit diagonal) to separate Rscale
dimnames(Rm) <- list(1:ns, 1:ns); Rcov <- 2.5 * Rm; DS$syn_R <- list(cols=cols(sr), mats=list(Rm=Rm, Rcov=Rcov))
# synthetic: two '~ inner | outer' terms
t2 <- expand.grid(study=1:20, outc=c("o1","o2","o3"), grp=c("a","b"), stringsAsFactors=FALSE)
t2$study <- t2$study; t2$yi <- rnorm(nrow(t2), 0.3, 0.4) + rep(rnorm(20, 0, 0.3), 6)[order(order(t2$study))]; t2$vi <- round(runif(nrow(t2), 0.02, 0.08), 4)
t2 <- t2[order(t2$study, t2$grp, t2$outc), ]; rownames(t2) <- NULL
DS$syn_two <- list(cols=cols(t2), mats=list())

## ---------------------------------------------------------------- spec -> R call
getd <- function(spec) { ds <- DS[[spec$data]]; as.data.frame(ds$cols, stringsAsFactors=FALSE) }
nz <- function(v) if (is.null(v)) NULL else ifelse(sapply(v, is.null), NA, unlist(lapply(v, function(z) if (is.null(z)) NA else z)))
fit_spec <- function(spec) {
  dat <- getd(spec); ds <- DS[[spec$data]]
  args <- list(data=dat, method=if (is.null(spec$method)) "REML" else spec$method)
  args$yi <- dat[[spec$yi]]
  args$V <- if (!is.null(spec$Vmat)) ds$mats[[spec$Vmat]] else dat[[spec$V]]
  if (!is.null(spec$W)) args$W <- dat[[spec$W]]
  if (!is.null(spec$mods)) args$mods <- as.formula(spec$mods)
  args$random <- if (length(spec$random) == 1) as.formula(spec$random[[1]]) else lapply(spec$random, as.formula)
  if (!is.null(spec$struct)) args$struct <- unlist(spec$struct)
  for (k in c("test","level","Rscale","sparse","cvvc","intercept")) if (!is.null(spec[[k]])) args[[k]] <- spec[[k]]
  if (!is.null(spec$dfs)) args$dfs <- if (is.character(spec$dfs)) spec$dfs else unlist(spec$dfs)
  if (!is.null(spec$btt)) args$btt <- unlist(spec$btt)
  for (k in c("sigma2","tau2","rho","gamma2","phi")) if (!is.null(spec[[k]])) args[[k]] <- nz(spec[[k]])
  if (!is.null(spec$R)) args$R <- lapply(spec$R, function(nm) ds$mats[[nm]])
  if (!is.null(spec$dist)) args$dist <- lapply(spec$dist, function(z) if (!is.null(ds$mats[[z]])) ds$mats[[z]] else z)
  args$control <- if (is.null(spec$control)) list() else spec$control
  # argument names were stripped of data masks: yi/V are vectors, so formulas in 'random'/'mods' resolve via data
  do.call(rma.mv, args)
}

cases <- list()
summ <- function(f) {
  fs <- as.data.frame(f$fit.stats)
  list(k=f$k, p=f$p, beta=num(f$beta), se=num(f$se), zval=num(f$zval), pval=num(f$pval), ci.lb=num(f$ci.lb), ci.ub=num(f$ci.ub),
       sigma2=num(f$sigma2), tau2=num(f$tau2), rho=num(f$rho), gamma2=num(f$gamma2), phi=num(f$phi),
       QE=num(f$QE), QEp=num(f$QEp), QM=num(f$QM), QMp=num(f$QMp), dfs=if (is.numeric(f$dfs)) num(f$dfs) else f$dfs, test=f$test, ddf=num(f$ddf),
       s.nlevels=num(f$s.nlevels), g.nlevels=num(f$g.nlevels), h.nlevels=num(f$h.nlevels), g.levels.k=num(f$g.levels.k),
       ll=num(logLik(f)), fit=lapply(fs, num), vb=mat(f$vb), G=mat(f$G), H=mat(f$H), vvc=mat(f$vvc),
       print=capture.output(print(f)), summary=capture.output(print(summary(f))), struct=f$struct, withG=f$withG, withH=f$withH, withS=f$withS, method=f$method, btt=num(f$btt), converged=f$converged)
}
add <- function(id, spec, fixable=TRUE, group="") {
  w <- character(0)
  res <- tryCatch(withCallingHandlers(fit_spec(spec), warning=function(x) { w <<- c(w, conditionMessage(x)); invokeRestart("muffleWarning") }),
                  error=function(e) e)
  if (inherits(res, "error")) { cases[[length(cases)+1]] <<- list(id=id, group=group, spec=spec, error=conditionMessage(res)); cat("ERROR", id, ":", conditionMessage(res), "\n"); return(invisible()) }
  cases[[length(cases)+1]] <<- c(list(id=id, group=group, spec=spec, fixable=fixable, warnings=as.list(w)), summ(res))
  cat(sprintf("%-28s ll=%.6f  %s\n", id, as.numeric(logLik(res)), paste(round(c(res$sigma2, res$tau2, res$rho, res$gamma2, res$phi), 4), collapse=",")))
}
S <- function(data, yi="yi", V="vi", random, ...) c(list(data=data, yi=yi, V=V, random=as.list(random)), list(...))

## ---------------------------------------------------------------- A. structures (repeated measures over time)
for (st_ in c("CS","HCS","UN","AR","HAR","ID","DIAG"))
  add(paste0("time-", st_), S("syn_time", random="~ time | study", struct=st_, control=list(optimizer="nlminb", rel.tol=1e-10)), group="struct")
add("time-CAR", S("syn_time", random="~ ctime | study", struct="CAR"), group="struct")
add("time-AR-ML", S("syn_time", random="~ time | study", struct="AR", method="ML"), group="struct")
add("time-UN-mods", S("syn_time", random="~ time | study", struct="UN", mods="~ x"), group="struct")
add("time-HAR-mods", S("syn_time", random="~ time | study", struct="HAR", mods="~ x + type"), group="struct")
## B. spatial
for (st_ in c("SPEXP","SPGAU","SPLIN","SPRAT","SPSPH"))
  add(paste0("sp-", st_), S("syn_sp", random="~ px + py | grp", struct=st_), group="spatial")
add("sp-SPEXP-manh", S("syn_sp", random="~ px + py | grp", struct="SPEXP", dist=list("manhattan")), group="spatial")
add("sp-SPEXP-matrix", S("syn_sp", random="~ pid | grp", struct="SPEXP", dist=list("D")), group="spatial")
add("sp-SPLIN-NM", S("syn_sp", random="~ px + py | grp", struct="SPLIN", control=list(optimizer="optim", optmethod="Nelder-Mead")), group="spatial")
add("sp-SPEXP-2groups", S("syn_sp", random="~ px + py | g2", struct="SPEXP"), group="spatial")
add("sp-SPGAU-ML", S("syn_sp", random="~ px + py | grp", struct="SPGAU", method="ML"), group="spatial")
## C. GEN / GDIAG
add("gen-GEN", S("syn_gen", random="~ x | study", struct="GEN"), group="gen")
add("gen-GDIAG", S("syn_gen", random="~ x | study", struct="GDIAG"), group="gen")
add("gen-GEN-ML", S("syn_gen", random="~ x | study", struct="GEN", method="ML"), group="gen")
## D. R matrix and Rscale
for (rs in c("none","cor","cor0","cov0")) {
  add(paste0("R-Rm-", rs), S("syn_R", random=c("~ 1 | species", "~ 1 | obs"), R=list(species="Rm"), Rscale=rs), group="R")
  add(paste0("R-Rcov-", rs), S("syn_R", random=c("~ 1 | species", "~ 1 | obs"), R=list(species="Rcov"), Rscale=rs), group="R")
}
add("R-mods", S("syn_R", random=c("~ 1 | species", "~ 1 | obs"), R=list(species="Rm"), mods="~ x"), group="R")
## E. two inner|outer terms
add("two-UN-HCS", S("syn_two", random=c("~ outc | study", "~ outc | grp"), struct=c("UN","HCS")), group="two")
add("two-CS-DIAG", S("syn_two", random=c("~ outc | study", "~ outc | grp"), struct=c("CS","DIAG")), group="two")
add("two-mixed-s", S("syn_two", random=c("~ 1 | study", "~ outc | grp"), struct=c("CS","CS")), group="two")
## F. multilevel / multivariate pilot-style cases through the spec route
add("kon-REML", S("kon", random="~ 1 | district/school", control=list(rel.tol=1e-10)), group="basic")
add("kon-ML", S("kon", random="~ 1 | district/school", method="ML"), group="basic")
add("kon-sparse", S("kon", random="~ 1 | district/school", sparse=TRUE), group="basic")
add("kon-cvvc-TRUE", S("kon", random="~ 1 | district/school", cvvc=TRUE), fixable=FALSE, group="cvvc")
add("kon-cvvc-transf", S("kon", random="~ 1 | district/school", cvvc="transf"), fixable=FALSE, group="cvvc")
add("berkey-UN-cvvc-varcov", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", cvvc="varcov"), fixable=FALSE, group="cvvc")
add("berkey-UN-cvvc-varcor", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", cvvc="varcor"), fixable=FALSE, group="cvvc")
add("berkey-CS-cvvc", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="CS", mods="~ outcome - 1", cvvc=TRUE), fixable=FALSE, group="cvvc")
for (st_ in c("UN","CS","HCS","DIAG","HAR","ID","AR"))
  add(paste0("berkey-", st_), S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct=st_, mods="~ outcome - 1"), group="berkey")
add("berkey-UN-ML", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", method="ML"), group="berkey")
add("berkey-UN-nlminb-rel6", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", control=list(optimizer="nlminb", rel.tol=1e-6)), group="optim")
add("assink-REML", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid"), group="basic")
add("assink-sparse", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", sparse=TRUE), group="basic")
add("assink-mods", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype"), group="basic")
add("bcg-REML", S("bcg", random="~ 1 | trial"), group="basic")
add("bcg-mods", S("bcg", random="~ 1 | trial", mods="~ ablat + alloc"), group="basic")
add("bcg-FE", S("bcg", random="~ 1 | trial", method="FE"), group="basic")
## G. tests, dfs, btt, intercept, level, weights
for (tt in c("z","t","knha","adhoc"))
  add(paste0("assink-test-", tt), S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype", test=tt), group="test")
add("assink-dfs-contain", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype", test="t", dfs="contain"), group="test")
add("assink-dfs-num", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype", dfs=list(10, 12, 14)), group="test")
add("assink-dfs-num1", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype", dfs=list(9)), group="test")
add("kon-test-knha", S("kon", random="~ 1 | district/school", mods="~ year", test="knha"), group="test")
add("kon-test-adhoc", S("kon", random="~ 1 | district/school", mods="~ year", test="adhoc"), group="test")
add("kon-dfs-contain-mods", S("kon", random="~ 1 | district/school", mods="~ year", dfs="contain"), group="test")
add("assink-btt", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype", btt=list(2,3)), group="test")
add("assink-nointercept", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype - 1"), group="test")
add("kon-level90", S("kon", random="~ 1 | district/school", level=90), group="test")
add("kon-W", S("kon", random="~ 1 | district/school", W="vi"), group="test")
## H. fixed variance components
add("kon-fix-sigma2-1", S("kon", random="~ 1 | district/school", sigma2=list(NULL, 0.04)), group="fixed")
add("kon-fix-sigma2-both", S("kon", random="~ 1 | district/school", sigma2=list(0.05, 0.02)), group="fixed")
add("berkey-UN-fix-rho", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", rho=list(0.5)), group="fixed")
add("berkey-UN-fix-tau2", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", tau2=list(0.02, NULL)), group="fixed")
add("berkey-CS-fix-rho", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="CS", mods="~ outcome - 1", rho=list(0.3)), group="fixed")
add("time-AR-fix-rho", S("syn_time", random="~ time | study", struct="AR", rho=list(0.5)), group="fixed")
add("time-HCS-fix", S("syn_time", random="~ time | study", struct="HCS", tau2=list(0.04, NULL, 0.1, NULL, NULL), rho=list(0.4)), group="fixed")
add("two-fix-gamma2-phi", S("syn_two", random=c("~ outc | study", "~ outc | grp"), struct=c("CS","CS"), gamma2=list(0.05), phi=list(0.2)), group="fixed")
## I. methods EE/CE with a multilevel structure, optimizers shipped in base R
add("kon-EE", S("kon", random="~ 1 | district/school", method="EE"), group="basic")
for (o in list(list("optim","Nelder-Mead"), list("optim","BFGS"), list("optim","CG"), list("optim","L-BFGS-B"), list("nlm", NULL), list("nlminb", NULL),
               list("uobyqa", NULL), list("newuoa", NULL), list("bobyqa", NULL), list("nloptr", NULL), list("hjk", NULL), list("nmk", NULL),
               list("mads", NULL), list("ucminf", NULL), list("lbfgsb3c", NULL), list("subplex", NULL), list("BBoptim", NULL), list("Rcgmin", NULL), list("Rvmmin", NULL))) {
  ctl <- list(optimizer=o[[1]]); if (!is.null(o[[2]])) ctl$optmethod <- o[[2]]
  if (o[[1]] == "nloptr") ctl$algorithm <- "NLOPT_LN_BOBYQA"
  add(paste0("kon-opt-", o[[1]], if (!is.null(o[[2]])) paste0("-", o[[2]])), S("kon", random="~ 1 | district/school", control=ctl), group="optim")
}
for (o in c("nlminb","optim","nlm","bobyqa","BFGS"))
  add(paste0("berkey-UN-opt-", o), S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", control=list(optimizer=if (o=="BFGS") "optim" else o, optmethod=if (o=="BFGS") "BFGS" else NULL)), group="optim")
## J. initial values and Cholesky off for UN
add("berkey-UN-nochol", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", control=list(cholesky=FALSE)), group="optim")
add("berkey-UN-init", S("berkey", V=NULL, Vmat="V", random="~ outcome | trial", struct="UN", mods="~ outcome - 1", control=list(tau2.init=c(0.05, 0.05), rho.init=0.2)), group="optim")
## K. error / edge cases (R's own behaviour is the oracle)
add("err-struct-bad", S("syn_time", random="~ time | study", struct="XYZ"), group="errors")
add("err-R-missing-name", S("syn_R", random="~ 1 | species", R=list(nosuch="Rm")), group="errors")
add("err-dfs-len", S("assink", V=NULL, Vmat="V", random="~ 1 | study/esid", mods="~ deltype", dfs=list(1,2)), group="errors")
add("err-sp-nocoord", S("syn_sp", random="~ 1 | grp", struct="SPEXP"), group="errors")

write_json(list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), slice="W5-mv", seed=20261126),
                datasets=DS, cases=cases), "oracle-w5-mv-exact.json", auto_unbox=TRUE, digits=I(17), na="null", pretty=FALSE)
cat("cases:", length(cases), " errors:", sum(sapply(cases, function(c) !is.null(c$error))), "\n")
