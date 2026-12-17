# Oracle for tests/test_rma_mv_nlm.py: rma.mv fits with control = list(optimizer = "nlm", ...) in R
# (metafor 5.3-4, R 4.6.0), with every .ll.rma.mv call made by nlm.  Run from the tests folder with the
# metafor 5.3-4 library (see nlm_make_oracle.R).
suppressMessages(library(metafor)); library(jsonlite)
REC <- new.env(); REC$on <- FALSE; REC$l <- list(); REC$res <- NULL
trace(".ll.rma.mv", where=asNamespace("metafor"), exit=quote(if (REC$on) { v <- returnValue(); REC$l[[length(REC$l)+1]] <- c(par, v) }), print=FALSE)
trace(nlm, tracer=quote(REC$on <- TRUE), exit=quote({ REC$on <- FALSE; REC$res <- returnValue() }), print=FALSE, where=asNamespace("stats"))
fit1 <- function(expr) {
  REC$l <- list(); REC$res <- NULL
  W <- character(0)
  r <- withCallingHandlers(tryCatch(eval(expr), error=function(e) conditionMessage(e)),
                           warning=function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") })
  calls <- do.call(rbind, REC$l)
  nl <- if (is.null(REC$res)) NULL else list(code=REC$res$code, iterations=REC$res$iterations, minimum=REC$res$minimum)
  if (is.character(r)) return(list(error=r, calls=calls, warnings=W, nlm=nl))
  list(error=NULL, calls=calls, warnings=W, nlm=nl, sigma2=r$sigma2, tau2=r$tau2, rho=r$rho, beta=as.vector(r$beta), se=r$se,
       ll=as.numeric(logLik(r)), QE=r$QE)
}
kon <- dat.konstantopoulos2011
dat <- dat.berkey1998; V <- vcalc(vi=1, cluster=author, rvars=c(v1i, v2i), data=dat)
cases <- list(
  kon_default = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nlm")))),
  kon_ml = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, method="ML", control=list(optimizer="nlm")))),
  kon_iter = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nlm", iterlim=3)))),
  kon_ctl = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nlm", gradtol=1e-4, stepmax=0.5)))),
  kon_digits = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nlm", ndigit=8, steptol=1e-8)))),
  kon_badctl = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="nlm", optcontrol=list(foo=1))))),
  berkey_un = fit1(quote(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct="UN", data=dat, control=list(optimizer="nlm"))))
)
cases$berkey_un$V <- unname(as.matrix(V))
writeLines(toJSON(cases, digits=I(17), auto_unbox=TRUE, null="null"), "nlm_r_rma_mv.json")
for (nm in names(cases)) cat(sprintf("%-12s %4d calls; %s; nlm code %s; warnings %d\n", nm, NROW(cases[[nm]]$calls), if (is.null(cases[[nm]]$error)) "fit" else cases[[nm]]$error,
    if (is.null(cases[[nm]]$nlm)) NA else cases[[nm]]$nlm$code, length(cases[[nm]]$warnings)))
