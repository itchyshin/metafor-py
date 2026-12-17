# Oracle for tests/test_rma_mv_nlopt.py: rma.mv fits with control = list(optimizer = "nloptr", ...) in R (metafor 5.3-4,
# nloptr 2.2.1, R 4.6.0), with every .ll.rma.mv call made by nloptr (the two calls of nloptr's own R code at x0 included).
# Run from the tests folder: R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4 and nloptr 2.2.1> Rscript nlopt_make_rma_mv.R
suppressMessages(library(metafor)); library(jsonlite)
REC <- new.env(); REC$on <- FALSE; REC$l <- list(); REC$res <- NULL
trace(".ll.rma.mv", where=asNamespace("metafor"), exit=quote(if (REC$on) { v <- returnValue(); REC$l[[length(REC$l)+1]] <- c(par, v) }), print=FALSE)
trace(nloptr::nloptr, tracer=quote(REC$on <- TRUE), exit=quote({ REC$on <- FALSE; REC$res <- returnValue() }), print=FALSE, where=asNamespace("nloptr"))
enc1 <- function(z) if (is.finite(z)) { if (z == 0 && 1/z < 0) "-0" else z } else if (is.nan(z) || is.na(z)) "NaN" else if (z > 0) "Inf" else "-Inf"
enc <- function(v) lapply(v, enc1)      # element by element: finite numbers stay numbers (17 digits), the others and -0 are strings
fit1 <- function(expr) {
  REC$l <- list(); REC$res <- NULL
  W <- character(0)
  r <- withCallingHandlers(tryCatch(eval(expr), error=function(e) conditionMessage(e)),
                           warning=function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") })
  calls <- do.call(rbind, REC$l)
  nl <- if (is.null(REC$res)) NULL else list(status=REC$res$status, iterations=REC$res$iterations, objective=enc1(REC$res$objective), solution=enc(REC$res$solution))
  cl <- if (is.null(calls)) list() else lapply(seq_len(nrow(calls)), function(i) enc(calls[i, ]))
  if (is.character(r)) return(list(error=r, calls=cl, warnings=W, nloptr=nl))
  list(error=NULL, calls=cl, warnings=W, nloptr=nl, sigma2=r$sigma2, tau2=r$tau2, rho=r$rho, beta=as.vector(r$beta), se=r$se,
       ll=as.numeric(logLik(r)), QE=r$QE)
}
kon <- dat.konstantopoulos2011
dat <- dat.berkey1998; V <- vcalc(vi=1, cluster=author, rvars=c(v1i, v2i), data=dat)
cases <- list(
  kon_default = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr")))),
  kon_ml = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, method="ML", control=list(optimizer="nloptr")))),
  kon_ftol = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", ftol_rel=1e-4)))),
  kon_xtol = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", xtol_rel=1e-6, maxeval=500)))),
  kon_maxeval = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", maxeval=20)))),
  kon_bobyqa_named = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", algorithm="NLOPT_LN_BOBYQA", ftol_rel=1e-6)))),
  kon_xtolabs = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", xtol_abs=rep(1e-5, 6), xtol_rel=0, maxeval=400)))),
  kon_stopval = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", stopval=-1e9, ftol_rel=0, xtol_rel=1e-10, maxeval=300)))),
  kon_badctl = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nloptr", foo=1)))),
  berkey_un = fit1(quote(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct="UN", data=dat, control=list(optimizer="nloptr"))))
)
cases$berkey_un$V <- unname(as.matrix(V))
writeLines(toJSON(cases, digits=I(17), auto_unbox=TRUE, null="null"), "nlopt_r_rma_mv.json")
for (nm in names(cases)) cat(sprintf("%-18s %4d calls; %s; status %s; warnings %d\n", nm, length(cases[[nm]]$calls), if (is.null(cases[[nm]]$error)) "fit" else cases[[nm]]$error,
    if (is.null(cases[[nm]]$nloptr)) NA else cases[[nm]]$nloptr$status, length(cases[[nm]]$warnings)))
