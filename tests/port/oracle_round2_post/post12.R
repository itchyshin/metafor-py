# R metafor 5.3-4: which plot calls stop, and with what message, on rma.mh fits without a usable estimate
# (tests/port/test_round2_post12_22dec.py). Run in this folder: Rscript post12.R > post12_r.out
suppressPackageStartupMessages(library(metafor)); pdf(NULL)
tb <- function(tag, expr) cat(tag, "\t", tryCatch({ expr; "OK" }, error=function(e) conditionMessage(e)), "\n", sep="")
yi <- c(0.1,0.5,0.3,0.9,-0.2); vi <- c(0.05,0.02,0.04,0.03,0.06)
tb("regplot.noint", regplot(rma(yi, vi, mods=cbind(1:5), intercept=FALSE), mod=1))
tb("regplot.noint.nomod", regplot(rma(yi, vi, mods=cbind(1:5), intercept=FALSE)))
tb("regplot.fac0", regplot(rma(yi, vi, mods=cbind(c(1,0,1,0,1), c(0,1,0,1,0)), intercept=FALSE), mod=1))
tb("regplot.int", regplot(rma(yi, vi, mods=cbind(1:5)), mod=1))
tb("regplot.int2", regplot(rma(yi, vi, mods=cbind(1:5)), mod=2))
A0 <- list(ai=c(0,0,0,0,0), bi=c(128,153,151,68,58), ci=c(46,44,50,35,49), di=c(76,99,146,87,104))
BIG <- list(ai=c(2600000,4200000,2800000,1900000,1200000), bi=c(12800000,15300000,15100000,6800000,5800000), ci=c(4600000,4400000,5000000,3500000,4900000), di=c(7600000,9900000,14600000,8700000,10400000))
K1 <- list(ai=0, bi=25, ci=3, di=30); T3 <- list(ai=8, bi=0, ci=0, di=5); T21 <- list(ai=c(5,1,2), bi=c(0,7,0), ci=c(7,5,6), di=c(0,0,0))
for (dn in c("A0","BIG","K1","T3","T21")) for (m in c("OR","RR","RD")) { f <- tryCatch(suppressWarnings(do.call(rma.mh, c(get(dn), list(measure=m)))), error=function(e) NULL); if (is.null(f)) { cat(dn, m, "\tFITERR\n"); next }
  for (op in c("radial","labbe","baujat","forest","qqnorm","funnel")) tb(paste(dn, m, op, sep="."), suppressWarnings(get(op)(f))) }
