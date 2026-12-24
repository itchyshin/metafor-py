# Source of the R 5.3-4 values hard-coded in test_round4_uni_22dec.py.
# R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript tests/test_round4_uni_22dec_make.R
suppressMessages(library(metafor)); options(na.action="na.omit")
h <- function(nm, v) cat(nm, ": ", paste(sprintf("%a", as.numeric(v)), collapse=" "), "\n", sep="")
# (1) k equal to p: REML BIC is -Inf, the fit is returned
d <- data.frame(yi=c(0.484375,0.125), vi=c(0.1171875,0.10546875), study=c("s01","s01"), obs=c("o001","o002"),
                grp=c("g1","g3"), z1=c(-0.875,1.5), z2=c(-0.125,1.25))
f <- rma.mv(yi, vi, data=d, random=list(~ z1 + z2 | study, ~ 1 | obs), struct="GEN", method="ML", test="t", dfs="contain", mods=~grp-1)
h("case3 ML", f$fit.stats$ML); h("case3 REML", f$fit.stats$REML)
d <- data.frame(yi=c(-1.46875,NA,-1.65625,-0.890625), vi=c(0.02734375,0.12890625,0.15234375,0.08203125),
                study=c("s01","s01","s02","s03"), grp=c("g1","g2","g4","g1"))
# (2) predict() with test="t" when a row of newmods has no non-zero entry (R: min over no ddf is Inf)
f <- rma.mv(yi, vi, data=d, random=~1|study, method="REML", test="t", dfs="residual", mods=~grp-1)
p <- predict(f)
for (n in c("pred","se","ci.lb","ci.ub","pi.lb","pi.ub")) h(paste0("pred ", n), p[[n]])
d <- data.frame(yi=c(1.359375,-2.484375,-0.390625,-0.09375), vi=c(10.75,7,14.5,27.75), study=c("s01","s02","s02","s03"),
                obs=c("o001","o002","o003","o004"), grp=c("g1","g2","g4","g3"), x=c(0,0.4375,0.1875,-0.9375))
f <- rma.mv(yi, vi, data=d, random=list(~1|study,~1|obs), method="REML", test="z", dfs="residual", mods=~x+grp)
h("case1140 ML", f$fit.stats$ML); h("case1140 REML", f$fit.stats$REML)
