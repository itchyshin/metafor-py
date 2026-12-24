# Oracle for test_pyfix15.py (metafor 5.3-4):
# 1. 'ni' of the bundled escalc data sets after rbind() of row subsets (pandas: pd.concat) and rma() on the result,
# 2. rma() / rma.mv() / regtest() on the output of conv.delta() / conv.wald() keep attr(yi, "ni"),
# 3. rma.uni location-scale models with randhet=TRUE and a fixed omega2 <= 0,
# 4. the attributes of dat.metap$cholest$p,
# 5. conv.delta() with a transform that is infinite at a numDeriv step point (transf.rtoz at -1 and beyond),
# 6. deltamethod() (calculus 1.1.0) on vectors and on an rma.uni fit, orders 1 to 3, to the last bits.
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix15.R   (writes pyfix15.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { if (is.null(x)) return(NULL); x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}
# ---- 1. rbind of row subsets ----
dsn <- c("dat.assink2016", "dat.bangertdrowns2004", "dat.berkey1998", "dat.raudenbush1985")
rb <- list()
for (dn in dsn) {
   d <- get(dn)
   r <- rbind(d[1:3,], d[4:6,])
   f <- rma(yi, vi, data=r)
   rb[[dn]] <- list(ni=num(attr(r$yi, "ni")), fit_ni=num(f$ni), beta=num(coef(f)), tau2=num(f$tau2))
}
# ---- 2. refit conv.delta / conv.wald output ----
BK <- dat.berkey1998
cdl <- conv.delta(yi, vi, data=BK, transf=exp, var.names=c("y2", "v2"))
f1 <- rma(y2, v2, data=cdl)
f2 <- rma.mv(y2, v2, random=~1|trial, data=cdl)
rg <- regtest(y2, v2, data=cdl, predictor="ni")
bcg <- escalc("OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
attr(bcg$yi, "ni") <- with(dat.bcg, tpos + tneg + cpos + cneg)
cdb <- conv.delta(yi, vi, data=bcg, transf=exp, replace="all")
f3 <- rma(yi, vi, data=cdb)
sm <- v(selmodel(f3, type="power", prec="ninv"))
RD <- dat.raudenbush1985
cdr <- conv.delta(yi, vi, data=RD, transf=transf.rtoz, var.names=c("z", "vz"))
f4 <- rma(z, vz, data=cdr)
wd <- data.frame(out=c(.5, .8, 1.1, 1.2, .9), lb=c(.3, .5, .7, .9, .4), ub=c(.8, 1.3, 1.7, 1.6, 1.9), n=c(30, 40, 50, 60, 70))
cw <- conv.wald(out=out, ci.lb=lb, ci.ub=ub, n=n, data=wd, transf=log)
f5 <- rma(yi, vi, data=cw)
rf <- list(
   cd_rma=list(ni=num(f1$ni), beta=num(coef(f1)), tau2=num(f1$tau2), measure=f1$measure),
   cd_mv=list(ni=num(f2$ni), beta=num(coef(f2)), sigma2=num(f2$sigma2)),
   cd_regtest=list(zval=num(rg$zval), pval=num(rg$pval)),
   bcg_all=list(ni=num(f3$ni), beta=num(coef(f3)), tau2=num(f3$tau2), measure=f3$measure, data_measure=attr(cdb$yi, "measure")),
   bcg_sel=if (is.null(sm$error)) list(beta=num(coef(sm$value)$beta), delta=num(sm$value$delta), ll=num(logLik(sm$value)), warnings=sm$warnings) else sm,
   rz=list(ni=num(f4$ni), beta=num(coef(f4)), tau2=num(f4$tau2)),
   cw=list(ni=num(f5$ni), beta=num(coef(f5)), tau2=num(f5$tau2)))
# ---- 3. fixed omega2 <= 0 ----
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
lsc <- list(
   bcg_m1=quote(rma(yi, vi, scale=~ablat, randhet=TRUE, omega2=-1, data=dat)),
   bcg_m001=quote(rma(yi, vi, scale=~ablat, randhet=TRUE, omega2=-0.01, data=dat)),
   bcg_0=quote(rma(yi, vi, scale=~ablat, randhet=TRUE, omega2=0, data=dat)),
   bcg_m1_ml_mods=quote(rma(yi, vi, mods=~year, scale=~ablat, randhet=TRUE, omega2=-0.5, method="ML", data=dat)),
   bcg_m1_optbeta=quote(rma(yi, vi, scale=~ablat, randhet=TRUE, omega2=-2, optbeta=TRUE, data=dat)),
   curtis_m1=quote(rma(yi, vi, scale=~fungrp, randhet=TRUE, omega2=-0.1, data=escalc(measure="ROM", m1i=m1i, sd1i=sd1i, n1i=n1i, m2i=m2i, sd2i=sd2i, n2i=n2i, data=dat.curtis1998))))
ls <- list()
for (nm in names(lsc)) {
   r <- v(eval(lsc[[nm]]))
   if (!is.null(r$error)) { ls[[nm]] <- r; next }
   f <- r$value
   ls[[nm]] <- list(warnings=r$warnings, beta=num(f$beta), se=num(f$se), alpha=num(f$alpha), se_alpha=num(f$se.alpha),
                    omega2=num(f$omega2), se_omega2=num(f$se.omega2), tau2=num(f$tau2), ll=num(logLik(f)),
                    QM=num(f$QM), QS=num(f$QS))
}
# ---- 4. dat.metap$cholest$p ----
p <- dat.metap$cholest$p
mp <- list(ni=num(attr(p, "ni")), measure=attr(p, "measure"), attr_names=names(attributes(p)),
           ntreat=num(dat.metap$cholest$ntreat), ncontrol=num(dat.metap$cholest$ncontrol))
# ---- 5. conv.delta with transf.rtoz at and beyond +-1 ----
cdz <- list()
r <- v(conv.delta(c(-1, .5, .81, 1.2, NA), c(.1, .2, .3, .4, .5), transf=transf.rtoz))
cdz$vec <- list(yi=num(r$value$yi), vi=num(r$value$vi), warnings=r$warnings)
dz <- data.frame(yi=c(.2, -1, .99, 1, -.4), vi=c(.01, .02, .03, .04, NA), n=c(20, 30, 40, 50, 60))
r <- v(conv.delta(yi, vi, ni=n, data=dz, transf=transf.rtoz, var.names=c("z", "vz")))
cdz$frame <- list(z=num(r$value$z), vz=num(r$value$vz), z_ni=num(attr(r$value$z, "ni")), warnings=r$warnings)
# ---- 6. deltamethod ----
bA <- c(0.2, 0.7, -0.3); VA <- matrix(c(.03, .005, -.002, .005, .02, .004, -.002, .004, .05), 3)
bZ <- c(0, 1); VZ <- matrix(c(.02, .003, .003, .01), 2)
bL <- c(1e4, 3e-4); VL <- matrix(c(2500, 0.001, 0.001, 1e-8), 2)
bS <- c(2, 5); VS <- diag(c(.1, .3))
bC <- c(0.355, -0.0186, -0.021, 0.0267); VC <- matrix(c(0.0117, -0.0021, -0.0017, -0.0036, -0.0021, 0.0004, 0.00023,
   0.00058, -0.0017, 0.00023, 0.0024, 0.00086, -0.0036, 0.00058, 0.00086, 0.0278), 4)
dmv <- list(
   A=list(bA, VA, function(a, b, c) c(a/(1+b), exp(c)*a)),
   Z=list(bZ, VZ, function(a, b) a*b + sin(a)),
   L=list(bL, VL, function(a, b) c(a*b, log(a))),
   S=list(bS, VS, function(x) log(x)),
   T=list(bA[1:2], VA[1:2,1:2], function(a, b) atan2(a, b)),
   C=list(bC, VC, function(b0, b1, b2, b3) c(b2/b3, exp(b0 + b1))))
dmo <- function(r) list(coef=num(r$tab$coef), se=num(r$tab$se), ci_lb=num(r$tab$ci.lb), ci_ub=num(r$tab$ci.ub), vcov=num(vcov(r)))
dm <- list()
for (nm in names(dmv)) for (o in 1:3)
   dm[[paste0(nm, "_o", o)]] <- c(list(b=dmv[[nm]][[1]], V=c(dmv[[nm]][[2]])), dmo(deltamethod(dmv[[nm]][[1]], dmv[[nm]][[2]], fun=dmv[[nm]][[3]], order=o)))
cu <- escalc(measure="ROM", m1i=m1i, sd1i=sd1i, n1i=n1i, m2i=m2i, sd2i=sd2i, n2i=n2i, data=dat.curtis1998)
fcu <- rma(yi, vi, mods=~ fungrp, data=cu)
for (o in 1:3) dm[[paste0("fit_o", o)]] <- dmo(deltamethod(fcu, fun=function(b0, b1, b2) c(b1/b2, exp(b0 + b1)), order=o))
writeLines(toJSON(list(rbind=rb, refit=rf, ls=ls, metap=mp, cdz=cdz, dm=dm), digits=NA, auto_unbox=TRUE, null="null", na="null"), "pyfix15.json")
