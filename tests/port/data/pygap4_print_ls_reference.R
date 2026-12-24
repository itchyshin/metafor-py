# SPDX-License-Identifier: GPL-2.0-or-later
# R metafor 5.3-4 printed output (print, summary, anova of the scale coefficients, anova with a Z matrix) of nine
# location-scale fits that no other test uses, for tests/port/test_print_rma.py::test_print_ls_new_inputs.
# Run:  ORACLE_LIB=<library with metafor 5.3-4> OUTJSON=pygap4_print_ls_reference.json Rscript pygap4_print_ls_reference.R
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
mk <- function(seed, k) { set.seed(seed); x1 <- round(rnorm(k),2); x2 <- round(runif(k,0,3),2)
  vi <- round(runif(k,0.02,0.2),3); yi <- round(0.2+0.5*x1+rnorm(k,0,sqrt(vi+exp(-2+0.6*x2))),3)
  data.frame(yi=yi, vi=vi, x1=x1, x2=x2) }
sp <- list(
 H1=list(seed=6101,k=20,method="REML",mods="~x1",scale="~x2"),
 H2=list(seed=6102,k=15,method="REML",mods=NULL,scale="~x1"),
 H3=list(seed=6103,k=25,method="ML",mods="~x1+x2",scale="~x2"),
 H4=list(seed=6104,k=12,method="REML",mods="~x2",scale="~x1"),
 H5=list(seed=6105,k=30,method="REML",mods="~x1",scale="~x1+x2"),
 H6=list(seed=6106,k=18,method="ML",mods="~x2",scale="~x2"),
 H7=list(seed=6107,k=40,method="REML",mods="~x1",scale="~x2"),
 H8=list(seed=6108,k=22,method="REML",mods="~x1",scale="~x2",test="knha"),
 H9=list(seed=6109,k=16,method="ML",mods="~x2",scale="~x1",test="t"))
ctl <- list(threshold=1e-12,maxiter=1000); out <- list()
for (n in names(sp)) { s <- sp[[n]]; D <- mk(s$seed,s$k); tst <- if (is.null(s$test)) "z" else s$test
  f <- if (is.null(s$mods)) rma(yi,vi,scale=as.formula(s$scale),data=D,method=s$method,test=tst,control=ctl) else rma(yi,vi,mods=as.formula(s$mods),scale=as.formula(s$scale),data=D,method=s$method,test=tst,control=ctl)
  an <- anova(f, att=1:f$q)
  out[[n]] <- list(data=as.list(D), spec=s, print=capture.output(print(f)), summary=capture.output(summary(f)), anova=capture.output(print(an)),
                   anova_Z=capture.output(print(anova(f, Z=rbind(c(1,rep(0,f$q-1)), c(1,rep(1,f$q-1))))))) }
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA), Sys.getenv("OUTJSON"))
