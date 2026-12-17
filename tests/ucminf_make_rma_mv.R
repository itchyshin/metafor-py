# Oracle for tests/test_rma_mv_ucminf.py: rma.mv fits with control = list(optimizer = "ucminf", ...) in R
# (metafor 5.3-4, ucminf 1.2.3), with every .ll.rma.mv call made by ucminf.  Run from the tests folder with the
# metafor 5.3-4 library (see ucminf_make_oracle.R).
suppressMessages(library(metafor)); library(jsonlite); library(ucminf)
REC <- new.env(); REC$on <- FALSE; REC$l <- list()
trace(".ll.rma.mv", where=asNamespace("metafor"), exit=quote(if (REC$on) { v <- returnValue(); REC$l[[length(REC$l)+1]] <- c(par, v) }), print=FALSE)
trace(ucminf::ucminf, tracer=quote(REC$on <- TRUE), exit=quote(REC$on <- FALSE), print=FALSE, where=asNamespace("ucminf"))
fit1 <- function(expr) {
  REC$l <- list()
  r <- tryCatch(eval(expr), error=function(e) conditionMessage(e))
  calls <- do.call(rbind, REC$l)
  if (is.character(r)) return(list(error=r, calls=calls))
  list(error=NULL, calls=calls, sigma2=r$sigma2, tau2=r$tau2, rho=r$rho, beta=as.vector(r$beta), se=r$se,
       ll=as.numeric(logLik(r)), QE=r$QE)
}
kon <- dat.konstantopoulos2011
dat <- dat.berkey1998; V <- vcalc(vi=1, cluster=author, rvars=c(v1i, v2i), data=dat)
cases <- list(
  kon_default = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="ucminf")))),
  kon_grtol = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="ucminf", optcontrol=list(grtol=1e-5))))),
  kon_ctl = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, control=list(optimizer="ucminf", grtol=1e-4, stepmax=0.5)))),
  kon_ml = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data=kon, method="ML", control=list(optimizer="ucminf")))),
  berkey_un = fit1(quote(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct="UN", data=dat, control=list(optimizer="ucminf"))))
)
cases$berkey_un$V <- unname(as.matrix(V))
writeLines(toJSON(cases, digits=I(17), auto_unbox=TRUE, null="null"), "ucminf_r_rma_mv.json")
for (nm in names(cases)) cat(nm, NROW(cases[[nm]]$calls), "calls;", if (is.null(cases[[nm]]$error)) "fit" else cases[[nm]]$error, "\n")
