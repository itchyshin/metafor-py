# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/port/test_pyfix18.py (R 4.6.0, metafor 5.3-4, Rsolnp 2.0.1, estmeansd 1.0.1).
# Run from the repository root, twice:
#   ORACLE_LIB=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript tests/port/oracle_pyfix18/make_pyfix18.R
#       (R's default BLAS on this Mac, Apple vecLib; writes pyfix18.json)
#   mkdir -p /tmp/refblas && ln -sf /Library/Frameworks/R.framework/Versions/4.6/Resources/lib/libRblas.0.dylib /tmp/refblas/libRblas.dylib
#   ORACLE_LIB=... PYFIX18_OUT=tests/port/oracle_pyfix18/pyfix18_refblas.json R_HOME=/Library/Frameworks/R.framework/Resources \
#     DYLD_LIBRARY_PATH=/tmp/refblas /Library/Frameworks/R.framework/Resources/bin/exec/R --no-echo --no-restore \
#     --file=tests/port/oracle_pyfix18/make_pyfix18.R
#       (the reference BLAS; writes pyfix18_refblas.json)
# Contents: (1) selmodel continuous-type log-likelihood values at R's own evaluation points and R's Hessian;
# (2) conv.fivenum(method="qe") tables that exercise R's skewness-test carry-over; (3) standalone Rsolnp::solnp
# problems; (4) estmeansd's log-normal quantile fit through optim(L-BFGS-B) (evaluation trace, hexadecimal);
# (5) selmodel(type="stepcon") results whose solnp path depends on the BLAS (main fit and LRT.tau2 refit);
# (6) the constrained optimum of two of them found by profiling (stepfun with delta = c(1, d, d), optimize over d);
# (7) bcg ML stepcon: the start values R passes to solnp (hexadecimal) and R's fit.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4", as.character(packageVersion("Rsolnp")) == "2.0.1")
outfile <- Sys.getenv("PYFIX18_OUT", "tests/port/oracle_pyfix18/pyfix18.json")
hx <- function(v) sprintf("%a", v)
OUT <- list(blas = sessionInfo()$BLAS)

## (1) continuous selection models ---------------------------------------------------------------------------
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
cur <- escalc(measure="ROM", m1i=m1i, sd1i=sd1i, n1i=n1i, m2i=m2i, sd2i=sd2i, n2i=n2i, data=dat.curtis1998)
mcd <- escalc(measure="ZCOR", ri=ri, ni=ni, data=dat.mcdaniel1994)
mol <- escalc(measure="ZCOR", ri=ri, ni=ni, data=dat.molloy2014)
llcases <- list(
   list(id="bcg/negexp",        res=quote(rma(yi, vi, data=bcg)),                         args=list(type="negexp")),
   list(id="hack/logistic_two", res=quote(rma(yi, vi, data=dat.hackshaw1998)),            args=list(type="logistic", alternative="two.sided")),
   list(id="cur/power",         res=quote(rma(yi, vi, data=cur)),                         args=list(type="power")),
   list(id="mcd/beta",          res=quote(rma(yi, vi, data=mcd)),                         args=list(type="beta")),
   list(id="leh/halfnorm_less", res=quote(rma(yi, vi, data=dat.lehmann2018)),             args=list(type="halfnorm", alternative="less")),
   list(id="bang/negexppow",    res=quote(rma(yi, vi, data=dat.bangertdrowns2004)),       args=list(type="negexppow")),
   list(id="mol_ml/halfnorm",   res=quote(rma(yi, vi, data=mol, method="ML")),            args=list(type="halfnorm")))
DBG <- NULL
trace(".selmodel.ll.cont", exit=quote(if (!dofit) DBG[[length(DBG)+1]] <<- list(par=hx(par), dt=delta.transf, tt=tau2.transf,
   tau2_arg=tau2.arg, beta_arg=beta.arg, delta_arg=delta.arg, value=hx(-llval))), where=asNamespace("metafor"), print=FALSE)
OUT$ll <- list()
for (cs in llcases) {
   res <- eval(cs$res)
   DBG <- list()
   s <- suppressWarnings(do.call(selmodel, c(list(res), cs$args)))
   hes <- Filter(function(d) !d$dt, DBG)
   opt <- Filter(function(d) d$dt, DBG)
   OUT$ll[[cs$id]] <- list(yi=as.numeric(res$yi), vi=as.numeric(res$vi), method=res$method, args=cs$args,
      opt=head(opt, 40), hes=hes, H=unname(s$hessian), hessian_x=hx(c(s$beta, s$tau2, s$delta)),
      ll=s$ll, se=s$se, se.delta=s$se.delta)
}
untrace(".selmodel.ll.cont", where=asNamespace("metafor"))

## (2) conv.fivenum qe: skewness-test carry-over ---------------------------------------------------------------
fv <- list(
   list(id="neg_sig_then_skewed",  min=c(-20,1,2,1), q1=c(NA,NA,NA,NA), median=c(-15,3,10,4), q3=c(NA,NA,NA,NA), max=c(0,30,18,40), n=c(30,25,40,60)),
   list(id="neg_notsig_then_skew", min=c(-10,1), q1=c(NA,NA), median=c(0,3), q3=c(NA,NA), max=c(10,30), n=c(30,25)),
   list(id="two_neg_then_s3",      min=c(NA,NA,1,2), q1=c(-8,-30,2,4), median=c(-6,-29,3,6), q3=c(5,-10,9,8), max=c(NA,NA,40,10), n=c(50,40,30,80)),
   list(id="pos_neg_pos_mix",      min=c(1,-30,NA,1,NA), q1=c(NA,NA,1,NA,2), median=c(2,-25,2,5,3), q3=c(NA,NA,9,NA,12), max=c(20,5,NA,9,NA), n=c(20,30,60,45,100)),
   list(id="neg_sig_then_s2_s1",   min=c(NA,NA,0.5), q1=c(-3,1,NA), median=c(-2.5,1.5,1), q3=c(4,6,NA), max=c(NA,NA,12), n=c(40,70,25)),
   list(id="neg_sig_then_notskew", min=c(-50,1,1), q1=c(NA,NA,NA), median=c(-45,5,4), q3=c(NA,NA,NA), max=c(-5,9,30), n=c(20,30,50)))
OUT$fivenum <- list()
for (f in fv) for (tst in c(TRUE, FALSE)) {
   r <- suppressWarnings(conv.fivenum(min=f$min, q1=f$q1, median=f$median, q3=f$q3, max=f$max, n=f$n, method="qe", test=tst))
   OUT$fivenum[[paste0(f$id, "/", tst)]] <- list(input=f[-1], test=tst, mean=r$mean, sd=r$sd)
}

## (3) standalone solnp ----------------------------------------------------------------------------------------
sp <- function(...) { o <- suppressWarnings(Rsolnp::solnp(..., control=list(trace=0)))
   list(pars=unname(o$pars), value=tail(o$values, 1), nfun=o$nfuneval, outer=o$outer.iter, conv=o$convergence) }
OUT$solnp <- list(
   ineq1   = sp(c(0.5,0.5), function(x) (x[1]-1)^2+(x[2]-2)^2, ineqfun=function(x) x[1]+x[2], ineqLB=0, ineqUB=2),
   eq1     = sp(c(1,0,0), function(x) x[1]^2+2*x[2]^2+3*x[3]^2, eqfun=function(x) sum(x), eqB=1),
   powell  = sp(c(-2,2,2,-1,-1), function(x) exp(x[1]*x[2]*x[3]*x[4]*x[5]),
                eqfun=function(x) c(sum(x^2), x[2]*x[3]-5*x[4]*x[5], x[1]^3+x[2]^3), eqB=c(10,0,-1)),
   dec     = sp(c(0, 0.9, 0.8, 0.7), function(x) (x[1]-0.3)^2 + sum((x[2:4]-c(0.5,0.9,0.95))^2) + 0.1*sum(x^4),
                ineqfun=function(x) -diff(x[2:4]), ineqLB=c(0,0), ineqUB=c(1,1)),
   bnd     = sp(c(-1.2,1), function(x) 100*(x[2]-x[1]^2)^2+(1-x[1])^2, LB=c(-2,-2), UB=c(0.8,2)),
   ineqbnd = sp(c(1,1,1), function(x) (x[1]-2)^2+(x[2]-1)^2+x[3]^2+x[1]*x[3], ineqfun=function(x) c(x[1]*x[2], x[1]+x[3]),
                ineqLB=c(0.5,-1), ineqUB=c(1.5,1), LB=c(0,0,-2), UB=c(3,3,2)))

## (4) L-BFGS-B, log-normal quantile fit (PYFIX17-VERIFY row 0) ------------------------------------------------
h <- function(s) as.numeric(s)
p <- c(1/1000,0.5,1-1/1000); q <- c(0.01,0.5,100)
EV <- list()
fq <- function(th) { v <- sum((qlnorm(p, th[1], th[2]) - q)^2); EV[[length(EV)+1]] <<- hx(c(th, v)); v }
st <- h(c("-0x1.d1b9a785a9a18p+0","0x1.1179c1cb18303p+1")); lo <- c(h("-0x1.26bb1bbb55515p+2"),0.001); up <- c(h("0x1.26bb1bbb55516p+2"),10)
o <- optim(st, fq, method="L-BFGS-B", lower=lo, upper=up)
OUT$lbfgsb_row0 <- list(start=hx(st), lower=hx(lo), upper=hx(up), par=hx(o$par), value=hx(o$value), counts=unname(o$counts),
                        message=o$message, trace=EV)

## (5) stepcon results that depend on the BLAS -----------------------------------------------------------------
sc <- list(
   list(id="hack/less", res=quote(rma(yi, vi, data=dat.hackshaw1998)), args=list(type="stepcon", steps=c(0.05,0.5,1), alternative="less")),
   list(id="leh/3",     res=quote(rma(yi, vi, data=dat.lehmann2018)), args=list(type="stepcon", steps=c(0.025,0.1,1))),
   list(id="mcd/two",   res=quote(rma(yi, vi, data=mcd)), args=list(type="stepcon", steps=c(0.1,0.5,1), alternative="two.sided")),
   list(id="raud/3",    res=quote(rma(yi, vi, data=dat.raudenbush1985)), args=list(type="stepcon", steps=c(0.025,0.25,1))),
   list(id="bang/3",    res=quote(rma(yi, vi, data=dat.bangertdrowns2004)), args=list(type="stepcon", steps=c(0.025,0.5,1))),
   list(id="cur/less",  res=quote(rma(yi, vi, data=cur)), args=list(type="stepcon", steps=c(0.05,0.5,1), alternative="less")))
OUT$stepcon <- list()
for (cs in sc) {
   res <- eval(cs$res)
   s <- suppressWarnings(do.call(selmodel, c(list(res), cs$args)))
   OUT$stepcon[[cs$id]] <- list(yi=as.numeric(res$yi), vi=as.numeric(res$vi), method=res$method, args=cs$args,
      ll=s$ll, beta=c(s$beta), tau2=s$tau2, delta=s$delta, LRT.tau2=s$LRT.tau2, LRTp.tau2=s$LRTp.tau2)
}

## (6) profile maxima ----------------------------------------------------------------------------------------
prof <- function(res, steps, alt, lo) {
   f <- function(d) -suppressWarnings(selmodel(res, type="stepfun", steps=steps, alternative=alt, delta=c(1,d,d), skiphes=TRUE, skiphet=TRUE))$ll
   o <- optimize(f, c(lo, 1), tol=1e-7); list(d=o$minimum, ll=-o$objective) }
OUT$profile <- list(
   "mcd/two"  = prof(rma(yi, vi, data=mcd), c(0.1,0.5,1), "two.sided", 0.3),
   "cur/less" = prof(rma(yi, vi, data=cur), c(0.05,0.5,1), "less", 0.05))

## (7) bcg ML stepcon from R's start values --------------------------------------------------------------------
bres <- rma(yi, vi, data=bcg, method="ML")
ST <- NULL
f0 <- metafor:::.selmodel.ll.stepfun
f1 <- function(par, ...) { if (is.null(ST)) ST <<- par; f0(par, ...) }
assignInNamespace(".selmodel.ll.stepfun", f1, "metafor")
s <- suppressWarnings(selmodel(bres, type="stepcon", steps=c(0.05,0.5,1)))
assignInNamespace(".selmodel.ll.stepfun", f0, "metafor")
OUT$bcg_ml3 <- list(yi=as.numeric(bres$yi), vi=as.numeric(bres$vi), start=hx(ST), rma_beta=hx(c(bres$beta)), rma_tau2=hx(bres$tau2),
                    ll=s$ll, delta=s$delta, beta=c(s$beta), tau2=s$tau2)

write(toJSON(OUT, digits=I(17), auto_unbox=TRUE, null="null", na="null"), outfile)
cat("wrote", outfile, "\n")
