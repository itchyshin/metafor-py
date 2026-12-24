# SPDX-License-Identifier: GPL-2.0-or-later
# R reference values for tests/port/test_numderiv.py.
#  1. numDeriv::hessian() and numDeriv::genD() (numDeriv 2016.8-1.1, Paul Gilbert and Ravi Varadhan) on functions
#     that use only +, -, *, / and sqrt (correctly rounded on every platform), in hexadecimal: the bitwise target.
#  2. Every function value that numDeriv::hessian() asks for inside rma.uni(scale=) of metafor 5.3-4, with the
#     points and the resulting Hessian, in hexadecimal: fed back into the Python code they must give the same bits.
#  3. Fits with the control argument hessianCtrl in rma.uni(scale=), rma.mv(cvvc=TRUE) and selmodel().
# Run:  ORACLE_LIB=<library with metafor 5.3-4> Rscript numderiv_r_reference.R > numderiv_r_reference.json
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
library(jsonlite); library(numDeriv)
hx <- function(x) sprintf("%a", as.numeric(x))
num <- function(x) unname(as.numeric(x))

# ---- 1. plain functions --------------------------------------------------------------------------------------
funs <- list(
  quad   = function(x) x[1]*x[1]*x[2] + 3*x[1]/x[2] + sqrt(x[1]*x[1] + x[2]*x[2] + 1),
  rosen  = function(x) 100*(x[2] - x[1]*x[1])*(x[2] - x[1]*x[1]) + (1 - x[1])*(1 - x[1]),
  one    = function(x) x[1]*x[1]*x[1] - 2*x[1] + 1/(1 + x[1]*x[1]),
  three  = function(x) x[1]*x[2]*x[3] + sqrt(1 + x[1]*x[1] + 2*x[2]*x[2] + 3*x[3]*x[3]) - x[2]/(2 + x[3]*x[3]),
  four   = function(x) (x[1] - x[2])*(x[1] - x[2])*x[3] + x[4]*x[4]*x[4]/(1 + x[1]*x[1]) + x[2]*x[3]*x[4] + sqrt(2 + x[3]*x[3])
)
plain <- list(
  list(f="quad",  x=c(1.3, -0.7),            args=list()),
  list(f="quad",  x=c(1.3, -0.7),            args=list(r=8)),
  list(f="quad",  x=c(1e-6, 2.5),            args=list(r=6)),                      # first component below zero.tol
  list(f="quad",  x=c(0.012, 345.6),         args=list(r=8, d=0.01, eps=1e-3)),
  list(f="rosen", x=c(-1.2, 1),              args=list()),
  list(f="rosen", x=c(0, 0),                 args=list(r=8)),                      # both components zero
  list(f="rosen", x=c(1, 1),                 args=list(r=16)),
  list(f="one",   x=0.37,                    args=list(r=8)),
  list(f="one",   x=-41.5,                   args=list(r=2)),
  list(f="three", x=c(0.5, -2, 3.25),        args=list(r=8)),
  list(f="three", x=c(0.5, -2, 3.25),        args=list(r=6, zero.tol=1, eps=1e-2)), # zero.tol above |x[1]|
  list(f="three", x=c(-0.0, 1e-9, -7),       args=list(r=4, d=0.05)),
  list(f="four",  x=c(0.9, -1.1, 2.2, 0.3),  args=list(r=8)),
  list(f="four",  x=c(120, 0.004, -3, 1e-5), args=list(r=6, v=2))
)
plain <- lapply(plain, function(p) { f <- funs[[p$f]]
  H <- hessian(f, p$x, method.args=p$args); g <- genD(f, p$x, method.args=c(list(d=0.1), p$args))
  c(p, list(xhex=hx(p$x), H=hx(H), D=hx(g$D), f0=hx(g$f0))) })

# ---- 2. traces of numDeriv::hessian() inside rma.uni(scale=) ---------------------------------------------------
LOG <- NULL
orig <- numDeriv::hessian
wrap <- function(func, x, method="Richardson", method.args=list(), ...) {
  pts <- list(); n <- 0
  f2 <- function(par, ...) { v <- func(par, ...); n <<- n + 1; pts[[n]] <<- list(x=hx(par), f=hx(v)); v }
  H <- orig(f2, x, method=method, method.args=method.args, ...)
  LOG <<- list(n=length(x), x=hx(x), method.args=method.args, px=lapply(pts, `[[`, "x"), pf=sapply(pts, `[[`, "f"), H=hx(H))
  H
}
assignInNamespace("hessian", wrap, "numDeriv")
bcg <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
nor <- suppressWarnings(escalc(measure="SMD", n1i=n1i, m1i=m1i, sd1i=sd1i, n2i=n2i, m2i=m2i, sd2i=sd2i, data=dat.normand1999))
nor$grp <- rep(c("a","b","c"), 3)
hack <- dat.hackshaw1998
CTL <- list(threshold=1e-12, maxiter=1000)
lsc <- list(
  "REML"        = list(data="bcg", args=list(mods="~ ablat", scale="~ ablat", method="REML", control=CTL)),
  "scale-only"  = list(data="bcg", args=list(scale="~ ablat", method="REML", control=CTL)),
  "scale-2-ML"  = list(data="bcg", args=list(scale="~ ablat + year", method="ML", control=CTL)),
  "alloc"       = list(data="bcg", args=list(mods="~ alloc", scale="~ alloc", method="REML", control=CTL)),
  "alpha-fixed" = list(data="bcg", args=list(mods="~ ablat", scale="~ ablat", alpha=c(-1, NA), method="REML", control=CTL)),
  "norm"        = list(data="norm", args=list(mods="~ grp", scale="~ grp", method="REML", control=CTL)),
  "r4"          = list(data="bcg", args=list(mods="~ ablat", scale="~ ablat", method="REML", control=c(CTL, list(hessianCtrl=list(r=4))))),
  "r6-d-eps"    = list(data="bcg", args=list(mods="~ ablat", scale="~ ablat", method="REML", control=c(CTL, list(hessianCtrl=list(r=6, d=0.01, eps=1e-3)))))
)
dsets <- list(bcg=bcg, norm=nor)
ls <- lapply(lsc, function(sp) { LOG <<- NULL; a <- sp$args
  for (n in c("mods", "scale")) if (!is.null(a[[n]])) a[[n]] <- as.formula(a[[n]])
  r <- suppressWarnings(do.call(rma, c(list(quote(yi), quote(vi), data=dsets[[sp$data]]), a)))
  list(spec=sp, trace=LOG, alpha=num(r$alpha), se.alpha=num(r$se.alpha), va=num(r$va), QS=num(r$QS), ll=num(logLik(r))) })
assignInNamespace("hessian", orig, "numDeriv")

# ---- 3. hessianCtrl in rma.mv() and selmodel() ---------------------------------------------------------------
mv1 <- function(hc) { r <- suppressWarnings(rma.mv(yi, vi, random = ~ 1 | trial, data=bcg, cvvc=TRUE, control=list(hessianCtrl=hc)))
  list(sigma2=num(r$sigma2), vvc=num(r$vvc), hessian=num(r$hessian)) }
fitML <- rma(yi, vi, data=hack, method="ML")
sel1 <- function(hc) { r <- suppressWarnings(selmodel(fitML, type="halfnorm", control=list(optimizer="nlminb", hessianCtrl=hc)))
  list(delta=num(r$delta), se.delta=num(r$se.delta), se=num(r$se), se.tau2=num(r$se.tau2), H=num(r$H)) }
hcs <- list("default"=list(), "r=4"=list(r=4), "r=5,d=0.02,eps=1e-3"=list(r=5, d=0.02, eps=1e-3))
si <- sessionInfo()
out <- list(meta=list(R=R.version.string, metafor=as.character(packageVersion("metafor")), numDeriv=as.character(packageVersion("numDeriv")), BLAS=basename(si$BLAS)),
            data=list(bcg=list(yi=num(bcg$yi), vi=num(bcg$vi), ablat=num(bcg$ablat), year=num(bcg$year), alloc=as.character(bcg$alloc), trial=num(bcg$trial)),
                      norm=list(yi=num(nor$yi), vi=num(nor$vi), grp=nor$grp), hack=list(yi=num(hack$yi), vi=num(hack$vi))),
            plain=plain, ls=ls, hessianCtrl=hcs, mv=lapply(hcs, mv1), sel=lapply(hcs, sel1))
cat(toJSON(out, auto_unbox=TRUE, digits=NA, pretty=FALSE, null="null", na="null"), "\n")
