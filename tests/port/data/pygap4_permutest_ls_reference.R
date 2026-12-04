# SPDX-License-Identifier: GPL-2.0-or-later
# R metafor 5.3-4 exact permutation tests of six location-scale fits (k = 6) that no other test uses, for
# tests/port/test_permutest.py::test_permutest_ls_new_inputs.  Run once with R's default BLAS and once with the
# reference BLAS (DYLD_LIBRARY_PATH pointing at a folder with a symlink libRblas.dylib -> libRblas.0.dylib), and
# store the two outputs as "default" and "reference" in pygap4_permutest_ls_reference.json.
# Run:  ORACLE_LIB=<library with metafor 5.3-4> OUTJSON=out.json Rscript pygap4_permutest_ls_reference.R
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
cat(sessionInfo()$BLAS, "\n")
mk <- function(seed, k) { set.seed(seed); x1 <- round(rnorm(k),2); x2 <- round(runif(k,0,3),2)
  vi <- round(runif(k,0.02,0.2),3); yi <- round(0.2+0.5*x1+rnorm(k,0,sqrt(vi+exp(-2+0.6*x2))),3)
  data.frame(yi=yi, vi=vi, x1=x1, x2=x2) }
sp <- list(
 P1=list(seed=5101,k=6,method="ML",  mods="~x1", scale="~x2"),
 P2=list(seed=5102,k=6,method="REML",mods="~x1", scale="~x1"),
 P3=list(seed=5103,k=6,method="ML",  mods=NULL,  scale="~x2"),
 P4=list(seed=5104,k=6,method="ML",  mods="~x2", scale="~x2"),
 P5=list(seed=5105,k=6,method="REML",mods="~x2", scale="~x1"),
 P6=list(seed=5106,k=6,method="ML",  mods="~x1", scale="~x2"))
ctl <- list(threshold=1e-12,maxiter=1000)
out <- list()
for (n in names(sp)) { s <- sp[[n]]; D <- mk(s$seed,s$k)
  f <- if (is.null(s$mods)) rma(yi,vi,scale=as.formula(s$scale),data=D,method=s$method,control=ctl) else rma(yi,vi,mods=as.formula(s$mods),scale=as.formula(s$scale),data=D,method=s$method,control=ctl)
  pt <- suppressWarnings(permutest(f, exact=TRUE))
  out[[n]] <- list(data=as.list(D), spec=s, alpha=c(f$alpha), beta=c(f$beta), pval=pt$pval, QMp=pt$QMp, pval.alpha=pt$pval.alpha, QSp=pt$QSp,
    QM.perm=pt$QM.perm, QS.perm=pt$QS.perm, zval.perm=c(pt$zval.perm), zval.alpha.perm=c(pt$zval.alpha.perm), beta.perm=c(pt$beta.perm), alpha.perm=c(pt$alpha.perm))
}
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA, null="null", na="null"), Sys.getenv("OUTJSON"))
