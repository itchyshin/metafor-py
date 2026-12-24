# Oracle for tests/port/test_glmm_flat_hessian.py: the second-stage deviance function of glmer() and its
# finite-difference Hessian at the end of the search, for the saturated model that rma.glmm(model = "UM.RS") fits on
# dat.egger2001 (study 8 has no events in the first group, so one coefficient runs to minus infinity).
# R 4.6.0, metafor 5.3-4, lme4 2.0-1.  Run: Rscript make_glmm_flat_hessian_oracle.R glmm_flat_hessian_r534.json
lib <- Sys.getenv("METAFOR_RLIB", "~/metafor-work/Rlib-5.3-4")
.libPaths(c(lib, .libPaths()))
suppressMessages({library(metafor); library(lme4); library(jsonlite)})
args <- commandArgs(trailingOnly=TRUE)
OUT <- NULL
suppressMessages(trace("optwrap", where=asNamespace("lme4"), print=FALSE, exit=quote({
   if (calc.derivs && length(opt$par) == 18) {
      x <- opt$par; ev <- environment(fn); d <- 1e-4
      j <- which.min(x)                          # the coefficient that runs off (1-based)
      xa <- x; xa[j] <- x[j] + d; xs <- x; xs[j] <- x[j] - d
      v <- fn(x)
      assign("OUT", list(x=x, j=j, value=v, value_add=fn(xa), value_sub=fn(xs), hessian_diag=diag(derivs$Hessian),
         hessian_min_eigen=min(eigen(derivs$Hessian, symmetric=TRUE, only.values=TRUE)$values),
         y=ev$resp$y, n=ev$resp$weights, lp0=as.numeric(ev$lp0), X=as.matrix(ev$pp$X), nAGQ=ev$nAGQ), globalenv())
   }
})))
# first run: function values (the extra evaluations above leave the model object in another state, so the results
# of this run are not used); second run, without the trace: R's results and warnings
invisible(suppressWarnings(rma.glmm(measure="OR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=dat.egger2001, model="UM.RS")))
suppressMessages(untrace("optwrap", where=asNamespace("lme4")))
w <- character(0)
r <- withCallingHandlers(rma.glmm(measure="OR", ai=ai, n1i=n1i, ci=ci, n2i=n2i, data=dat.egger2001, model="UM.RS"),
   warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
OUT$QE.Wld <- r$QE.Wld; OUT$QEp.Wld <- r$QEp.Wld; OUT$warnings <- w
OUT$data <- lapply(as.list(dat.egger2001[, c("ai", "n1i", "ci", "n2i")]), as.numeric)
OUT$versions <- list(R=R.version.string, metafor=as.character(packageVersion("metafor")), lme4=as.character(packageVersion("lme4")))
write(toJSON(OUT, digits=I(17), auto_unbox=TRUE), args[1])
