# SPDX-License-Identifier: GPL-2.0-or-later
# R metafor 5.3-4 exact permutation tests of 32 small location-scale fits (k = 5 or 6), for the measurements quoted in
# test_permutest.py::test_permutest_ls_observed_na.  Run once with R's default BLAS and once with the reference BLAS.
# The stored case Q19 comes from this script (seed 9119); the stored case P6 (seed 7106, k = 6, ML, mods ~x2, scale ~x1,
# default control) was made with the same data generator by an independent checker.
# Run:  ORACLE_LIB=<library with metafor 5.3-4> OUTJSON=out.json Rscript pygap4_permutest_ls_na_reference.R
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
mk <- function(seed,k){ set.seed(seed); x1<-round(rnorm(k),3); x2<-round(runif(k,0,3),3); vi<-round(runif(k,.02,.25),4)
  yi<-round(.2+.5*x1+rnorm(k,0,sqrt(vi+exp(-2+.5*x2))),4); data.frame(yi=yi,vi=vi,x1=x1,x2=x2)}
out <- list(); ctl <- list(threshold=1e-12,maxiter=1000)
for (i in 1:32) { seed <- 9100+i; k <- if (i %% 4 == 0) 6 else 5
  set.seed(seed+500); meth <- sample(c("ML","REML"),1); mo <- sample(c("~x1","~x2",NA),1,prob=c(.4,.4,.2)); sc <- sample(c("~x1","~x2"),1)
  D <- mk(seed,k)
  f <- try(suppressWarnings(if (is.na(mo)) rma(yi,vi,scale=as.formula(sc),data=D,method=meth,control=ctl) else rma(yi,vi,mods=as.formula(mo),scale=as.formula(sc),data=D,method=meth,control=ctl)), silent=TRUE)
  n <- paste0("Q",i); spec <- list(seed=seed,k=k,method=meth,mods=if(is.na(mo)) NULL else mo,scale=sc)
  if (inherits(f,"try-error")) { out[[n]] <- list(spec=spec,data=as.list(D),error=as.character(f)); next }
  p <- try(suppressWarnings(permutest(f, exact=TRUE, progbar=FALSE)), silent=TRUE)
  if (inherits(p,"try-error")) { out[[n]] <- list(spec=spec,data=as.list(D),error=as.character(p)); next }
  out[[n]] <- list(spec=spec,data=as.list(D),pval=c(p$pval),QMp=p$QMp,pval.alpha=c(p$pval.alpha),QSp=p$QSp,QM=p$QM,QS=p$QS,
     nfail=c(sum(is.na(p$QM.perm)), sum(is.na(p$QS.perm)))) }
writeLines(toJSON(out,auto_unbox=TRUE,digits=NA,null="null",na="null"), Sys.getenv("OUTJSON"))
