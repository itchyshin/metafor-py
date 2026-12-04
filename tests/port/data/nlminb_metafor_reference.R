# SPDX-License-Identifier: GPL-2.0-or-later
# R metafor 5.3-4 reference values for the optimizer-control tests in tests/port/test_nlminb.py: the control
# arguments that metafor hands to nlminb() (rel.tol, iter.max, eval.max, x.tol) in rma.uni(scale=), rma.mv()
# and selmodel(control=list(optimizer="nlminb")).
# Run:  ORACLE_LIB=<library with metafor 5.3-4> Rscript nlminb_metafor_reference.R > nlminb_metafor_reference.json
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
library(jsonlite)
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
hack <- dat.hackshaw1998
num <- function(x) unname(as.numeric(x))
run <- function(expr) { r <- tryCatch(suppressWarnings(expr), error=function(e) conditionMessage(e)); r }
ls1 <- function(ctl) { r <- run(rma(yi, vi, mods = ~ ablat, scale = ~ ablat, data=bcg, control=ctl))
  if (is.character(r)) list(error=r) else list(alpha=num(r$alpha), beta=num(r$beta), se.alpha=num(r$se.alpha), ll=num(logLik(r))) }
mv1 <- function(ctl) { r <- run(rma.mv(yi, vi, mods = ~ ablat, random = ~ 1 | alloc/trial, data=bcg, control=ctl))
  if (is.character(r)) list(error=r) else list(sigma2=num(r$sigma2), beta=num(r$beta), se=num(r$se), ll=num(logLik(r))) }
fitML <- rma(yi, vi, data=hack, method="ML")
sel1 <- function(ctl) { r <- run(selmodel(fitML, type="halfnorm", control=c(list(optimizer="nlminb"), ctl)))
  if (is.character(r)) list(error=r) else list(delta=num(r$delta), beta=num(r$beta), tau2=num(r$tau2), se.delta=num(r$se.delta), ll=num(logLik(r)), LRT.tau2=num(r$LRT.tau2)) }
ctls <- list(default=list(), "rel.tol=1e-4"=list(rel.tol=1e-4), "rel.tol=1e-13,x.tol=1e-12"=list(rel.tol=1e-13, x.tol=1e-12),
             "iter.max=2"=list(iter.max=2), "eval.max=3"=list(eval.max=3), "x.tol=1e-2"=list(x.tol=1e-2))
si <- sessionInfo()
out <- list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), BLAS=basename(si$BLAS)),
            data=list(bcg=list(yi=num(bcg$yi), vi=num(bcg$vi), ablat=num(bcg$ablat), alloc=as.character(bcg$alloc), trial=num(bcg$trial)),
                      hack=list(yi=num(hack$yi), vi=num(hack$vi))),
            controls=ctls, ls=lapply(ctls, ls1), mv=lapply(ctls, mv1), sel=lapply(ctls, sel1))
cat(toJSON(out, auto_unbox=TRUE, digits=NA, pretty=TRUE, null="null"), "\n")
