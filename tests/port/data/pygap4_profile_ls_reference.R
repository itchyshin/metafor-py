# SPDX-License-Identifier: GPL-2.0-or-later
# R metafor 5.3-4 reference profiles of location-scale models, for test_profile_ls_sel.py::test_profile_ls_new_inputs
# (six simulated data sets and six fits that no earlier test used: ML and REML, one or two moderators, one to three
# scale coefficients, profile of one coefficient on automatic, vector and xlim grids, and the profile of all of them).
# Run:  ORACLE_LIB=<library with metafor 5.3-4> OUTJSON=pygap4_profile_ls_reference.json Rscript pygap4_profile_ls_reference.R
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
out <- Sys.getenv("OUTJSON")
mk <- function(seed, k, nm2=FALSE) { set.seed(seed)
  x1 <- round(rnorm(k), 3); x2 <- round(runif(k, 0, 2), 3)
  vi <- round(runif(k, 0.02, 0.3), 4)
  yi <- round(0.3 + 0.4*x1 + rnorm(k, 0, sqrt(vi + exp(-1.5 + 0.5*x2))), 4)
  list(yi=yi, vi=vi, x1=x1, x2=x2, one=rep(1,k)) }
inp <- list(d1=mk(4101,18), d2=mk(4102,14), d3=mk(4103,22), d4=mk(4104,25), d5=mk(4105,16), d6=mk(4106,30))
ctl <- list(threshold=1e-12, maxiter=1000)
mods <- list(
 M1=list(d="d1", method="ML",   mods=NULL, scale=c("x2"),        args=list(alpha=2, steps=5)),
 M2=list(d="d2", method="REML", mods="x1", scale=c("x2"),        args=list(steps=4)),
 M3=list(d="d3", method="ML",   mods=NULL, scale=c("x1","x2"),   args=list(alpha=3, steps=5)),
 M4=list(d="d4", method="REML", mods="x2", scale=c("x1"),        args=list(alpha=1, steps=c(-1.5,-1,-0.5,0))),
 M5=list(d="d5", method="ML",   mods="x1", scale=c("x2"),        args=list(alpha=1, steps=4, xlim=c(-4,0))),
 M6=list(d="d6", method="ML",   mods=NULL, scale=c("x1"),        args=list(alpha=2, steps=3)))
res <- list()
for (n in names(mods)) { m <- mods[[n]]; D <- inp[[m$d]]; df <- as.data.frame(D)
  sc <- as.formula(paste("~", paste(m$scale, collapse="+")))
  f <- tryCatch(if (is.null(m$mods)) rma(yi, vi, scale=sc, data=df, method=m$method, control=ctl) else rma(yi, vi, mods=as.formula(paste("~", m$mods)), scale=sc, data=df, method=m$method, control=ctl), error=function(e) e)
  if (inherits(f, "error")) { res[[n]] <- list(error=conditionMessage(f)); next }
  p <- tryCatch(suppressWarnings(do.call(profile, c(list(f, plot=FALSE, progbar=FALSE), m$args))), error=function(e) e)
  if (inherits(p, "error")) { res[[n]] <- list(fit=list(alpha=c(f$alpha), ll=f$fit.stats["ll","ML"]), error=conditionMessage(p)); next }
  one <- function(q) { g <- if (!is.null(q$alpha)) q$alpha else q$tau2
     fl <- function(z) as.vector(as.matrix(z)); list(gridname=if (!is.null(q$alpha)) "alpha" else "tau2", grid=g, ll=q$ll, beta=fl(q$beta), ci.lb=fl(q$ci.lb), ci.ub=fl(q$ci.ub), vc=q$vc, maxll=q$maxll, ylim=q$ylim) }
  parts <- if (!is.null(p$ll)) list(one(p)) else unname(lapply(unclass(p)[seq_len(length(p)-1)], one))
  res[[n]] <- list(alpha.hat=c(f$alpha), se.alpha=c(f$se.alpha), parts=parts, nparts=length(parts))
}
writeLines(toJSON(list(inputs=inp, models=lapply(mods, function(m) m), results=res, blas=sessionInfo()$BLAS, R=R.version.string), auto_unbox=TRUE, digits=NA, null="null", na="null"), out)
