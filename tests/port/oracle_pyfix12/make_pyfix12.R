# Oracle for test_pyfix12.py (metafor 5.3-4).  Run from this folder:
#   ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix12.R   (writes pyfix12.json)
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
num <- function(x) { x <- as.numeric(x); ifelse(is.na(x), NA, x) }
v <- function(expr) {
   w <- character(0)
   r <- tryCatch(withCallingHandlers(expr, warning=function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") }),
                 error=function(c) list(error=conditionMessage(c)))
   if (is.list(r) && !is.null(r$error)) return(r)
   list(value=r, warnings=w)
}
O <- list()

## 1. predict(newmods=) with names: matched to the model terms by name (named vector = pandas Series, matrix with
##    column names = pandas DataFrame or RArray)
dat <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
pr <- function(r) if (!is.null(r$error)) r else list(pred=num(r$value$pred), se=num(r$value$se), ci_lb=num(r$value$ci.lb),
                                                     ci_ub=num(r$value$ci.ub), warnings=r$warnings)
fits <- list(uni=rma(yi, vi, mods=~ablat+year, data=dat),
             mv=rma.mv(yi, vi, mods=~ablat+year, random=~1|trial, data=dat),
             ls=rma(yi, vi, mods=~ablat+year, scale=~ablat, data=dat))
nm <- list(mat_rev=cbind(year=c(1948,1977), ablat=c(44,13)),
           mat_ord=cbind(ablat=c(44,13), year=c(1948,1977)),
           mat_abbr=cbind(yea=c(1948,1977), abl=c(44,13)),
           mat_none=cbind(c(1948,1977), c(44,13)),
           mat_bad=cbind(year=c(1948,1977), foo=c(44,13)),
           mat_one=cbind(year=c(1948,1977)),
           mat_int=cbind(intrcpt=1, year=c(1948,1977), ablat=c(44,13)),
           row_rev=cbind(year=1948, ablat=44),
           vec_rev=c(year=1948, ablat=44),
           vec_none=c(1948, 44))
P <- list()
for (fn in names(fits)) for (n in names(nm)) {
   P[[paste(fn, n, sep="_")]] <- pr(v(predict(fits[[fn]], newmods=nm[[n]])))
   P[[paste(fn, n, "noint", sep="_")]] <- pr(v(predict(fits[[fn]], newmods=nm[[n]], intercept=FALSE)))
}
r1 <- rma(yi, vi, mods=~ablat, data=dat)
P$single_vec <- pr(v(predict(r1, newmods=c(a=10, b=50))))
P$single_mat <- pr(v(predict(r1, newmods=cbind(foo=c(10, 50)))))
Rm <- matrix(c(1,.4,.3,.4,1,.2,.3,.2,1), 3, 3)
mt <- matreg(y=1, x=2:3, R=Rm, n=200)
P$matreg_rev <- pr(v(predict(mt, newmods=cbind(x3=2, x2=1))))
P$matreg_vec_rev <- pr(v(predict(mt, newmods=c(x3=2, x2=1))))
O$pred <- P

## 2. escalc() from raw data: a missing input (NA in R; NaN or a pandas missing value in Python) gives NA for the
##    estimate it is needed for and keeps the other one (e.g. MC with a missing ri: yi computed, vi NA)
es <- list(
   bin=list(m=c("RR","OR","RD","AS","PETO","PHI","YUQ"), d=data.frame(ai=c(5,8,12), bi=c(20,17,30), ci=c(9,4,11), di=c(16,21,30))),
   inc=list(m=c("IRR","IRD","IRSD"), d=data.frame(x1i=c(5,8,12), x2i=c(9,4,11), t1i=c(100,120,90), t2i=c(110,100,95))),
   cont=list(m=c("MD","SMD","SMDH","ROM","VR","CVR"), d=data.frame(m1i=c(10,12,11), m2i=c(9,10,12), sd1i=c(2,3,2.5), sd2i=c(2.2,2.8,2.4), n1i=c(20,25,30), n2i=c(22,24,28))),
   cor=list(m=c("COR","UCOR","ZCOR"), d=data.frame(ri=c(.3,.5,-.2), ni=c(40,55,60))),
   prop=list(m=c("PR","PLN","PLO","PAS","PFT"), d=data.frame(xi=c(5,8,12), ni=c(25,30,40))),
   rate=list(m=c("IR","IRLN","IRS","IRFT"), d=data.frame(xi=c(5,8,12), ti=c(100,120,90))),
   mean=list(m=c("MN","SMN","MNLN","CVLN","SDLN"), d=data.frame(mi=c(10,12,11), sdi=c(2,3,2.5), ni=c(20,25,30))),
   chg=list(m=c("MC","SMCC","SMCR","SMCRH","ROMC","VRC","CVRC"), d=data.frame(m1i=c(10,12,11), m2i=c(9,10,12), sd1i=c(2,3,2.5), sd2i=c(2.2,2.8,2.4), ni=c(20,25,30), ri=c(.5,.4,.6))),
   alpha=list(m=c("ARAW","AHW","ABT"), d=data.frame(ai=c(.8,.7,.9), mi=c(10,12,8), ni=c(100,150,90))),
   pcor=list(m=c("PCOR","ZPCOR","SPCOR"), d=data.frame(ti=c(2.1,3.0,-1.2), ni=c(40,55,60), mi=c(2,3,2), r2i=c(.3,.4,.2))))
E <- list()
for (g in names(es)) for (m in es[[g]]$m) {
   d0 <- es[[g]]$d
   args <- names(d0)
   if (m %in% c("PCOR","ZPCOR")) args <- c("ti","ni","mi")
   for (a in c("none", args)) {
      d <- d0; if (a != "none") d[[a]][2] <- NA
      cl <- c(list(measure=m), setNames(lapply(args, function(z) d[[z]]), args))
      r <- v(do.call(escalc, cl))
      E[[paste(g, m, a, sep="_")]] <- if (!is.null(r$error)) r else list(yi=num(r$value$yi), vi=num(r$value$vi))
   }
}
O$esc_data <- lapply(es, function(z) z$d)
O$esc <- E

## 3. class guards: methods R refuses (or has no method for) for some result types, and ranktest() of an rma.glmm fit
kw <- list(ai=dat.bcg$tpos, bi=dat.bcg$tneg, ci=dat.bcg$cpos, di=dat.bcg$cneg)
mh <- do.call(rma.mh, c(list(measure="OR"), kw)); pe <- do.call(rma.peto, kw)
gl <- do.call(rma.glmm, c(list(measure="OR"), kw))
r0 <- rma(yi, vi, data=dat); rb <- robust(r0, cluster=dat$trial)
rbm <- robust(rma.mv(yi, vi, random=~1|trial, data=dat), cluster=dat$trial)
sm <- selmodel(rma(yi, vi, data=dat, method="ML"), type="stepfun", steps=0.05)
cv <- function(expr) { r <- v(expr); if (!is.null(r$error)) r else list(value=num(unlist(r$value))) }
G <- list(
   robust_mh=cv(robust(mh, cluster=1:13)), robust_pe=cv(robust(pe, cluster=1:13)), robust_gl=cv(robust(gl, cluster=1:13)),
   rb_regtest=cv(regtest(rb)$zval), rb_trimfill=cv(trimfill(rb)$k0), rb_fsn=cv(fsn(rb)$fsnum),
   rb_ranktest=cv(unlist(ranktest(rb)[c("tau", "pval")])),
   rb_res_rstandard=cv(residuals(rb, type="rstandard")), rb_res_rstudent=cv(residuals(rb, type="rstudent")),
   rb_res_pearson=cv(residuals(rb, type="pearson")), rb_vcov_resid=cv(vcov(rb, type="resid")),
   rbm_res_rstandard=cv(residuals(rbm, type="rstandard")), rbm_res_rstudent=cv(residuals(rbm, type="rstudent")),
   rbm_vcov_resid=cv(vcov(rbm, type="resid")),
   sm_res_rstandard=cv(residuals(sm, type="rstandard")), sm_res_rstudent=cv(residuals(sm, type="rstudent")),
   sm_vcov_resid=cv(vcov(sm, type="resid")), sm_res_pearson=cv(residuals(sm, type="pearson")),
   sm_regtest=cv(regtest(sm)$zval), sm_trimfill=cv(trimfill(sm)$k0), sm_fsn=cv(fsn(sm)$fsnum),
   gl_ranktest=cv(unlist(ranktest(gl)[c("tau", "pval")])), gl_regtest=cv(regtest(gl)$zval),
   gl_trimfill=cv(trimfill(gl)$k0), gl_fsn=cv(fsn(gl)$fsnum), gl_hc=cv(hc(gl)$beta))
O$guard <- G

## 4. selmodel() of a non-ML input (refitted with ML): the coefficient names of the input model are kept (PY-4) and so
##    is the sample size information, so prec="ninv" / "sqrtninv" work (PY-5)
SM <- list()
sel1 <- suppressWarnings(selmodel(rma(yi, vi, mods=~ablat+year, data=dat), type="stepfun", steps=0.05))
SM$names_bcg <- list(names=rownames(sel1$beta), beta=num(sel1$beta), delta=num(sel1$delta))
sel2 <- suppressWarnings(selmodel(rma(yi, vi, mods=~length, data=dat.bangertdrowns2004), type="power"))
SM$names_bd <- list(names=rownames(sel2$beta), beta=num(sel2$beta), delta=num(sel2$delta))
for (t in c("power", "halfnorm", "negexp", "logistic", "beta")) for (pr in c("ninv", "sqrtninv")) {
   r <- v(selmodel(rma(yi, vi, data=dat), type=t, prec=pr))
   SM[[paste("prec", t, pr, sep="_")]] <- if (!is.null(r$error)) r else list(delta=num(r$value$delta), beta=num(r$value$beta))
}
O$sel <- SM

## 5. selmodel(subset=) as in R (PY-6): for ML input a logical of length k.all, study numbers, or a variable of the data;
##    for non-ML input (refitted without data) a logical of length k or study numbers 1..k (R-5 for the asymmetry)
bd <- dat.bangertdrowns2004; bd$hi <- bd$grade > 2
r1 <- rma(yi, vi, mods=~length, data=bd); r2 <- rma(yi, vi, mods=~length, data=bd, method="ML")
sv <- function(expr) { r <- v(expr); if (!is.null(r$error)) r else list(ll=num(r$value$ll), beta=num(r$value$beta), delta=num(r$value$delta), k0=r$value$k0, k1=r$value$k1) }
SS <- list(
   ml_mask=sv(selmodel(r2, type="power", subset=bd$grade>2)),
   ml_idx=sv(selmodel(r2, type="power", subset=1:30)),
   ml_neg=sv(selmodel(r2, type="power", subset=-(1:8))),
   ml_name=sv(selmodel(r2, type="power", subset=hi)),
   ml_maskk=sv(selmodel(r2, type="power", subset=(bd$grade>2)[r2$not.na])),
   reml_mask=sv(selmodel(r1, type="power", subset=bd$grade>2)),
   reml_maskk=sv(selmodel(r1, type="power", subset=(bd$grade>2)[r1$not.na])),
   reml_idx=sv(selmodel(r1, type="power", subset=1:30)),
   reml_name=sv(selmodel(r1, type="power", subset=hi)),
   reml_big=sv(selmodel(r1, type="power", subset=c(1, 47))))
O$selsub <- SS

writeLines(toJSON(O, digits=NA, auto_unbox=TRUE, null="null", na="null"), "pyfix12.json")
