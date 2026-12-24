# Oracle for tests/test_uobyqa_minqa.py and tests/test_rma_ls_uobyqa.py: every point minqa::uobyqa evaluates
# (R 4.6.0, minqa 1.2.8, macOS arm64) with its value, as C99 hex doubles, and the rma.ls fit of the BCG data with
# control = list(optimizer = "uobyqa") (metafor 5.3-4).  Run from the tests folder:
#   R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript uobyqa_make_oracle.R
suppressPackageStartupMessages({library(metafor); library(jsonlite)})
hx <- function(v) sprintf("%a", v)
rec <- function(fn, par, control=list()) {
  ev <- list()
  f2 <- function(x) { v <- fn(x); ev[[length(ev)+1]] <<- c(x, v); v }
  r <- minqa::uobyqa(par, f2, control=control)
  E <- do.call(rbind, ev); n <- length(par)
  list(par0=hx(par), control=lapply(control, function(v) if (v == round(v)) v else hx(v)), x=apply(E[, 1:n, drop=FALSE], 1, hx, simplify=FALSE), f=hx(E[, n+1]),
       res_par=hx(r$par), fval=hx(r$fval), feval=r$feval, ierr=r$ierr, msg=r$msg)
}
rosen <- function(x) 100*(x[2]-x[1]^2)^2 + (1-x[1])^2
fr3 <- function(x) sum((x - c(0.3, -1.2, 2))^2 * c(1, 3, 0.5)) + 0.4*x[1]*x[2] + 0.1*sin(3*x[3]) + 0.05*x[1]^4
saddle <- function(x) x[1]^2 - x[2]^2 + 0.1*x[2]^4 + 0.3*x[1]*x[2] + 0.05*x[3]^4 - 0.2*x[3]^2 + 0.1*x[1]*x[3]
powell <- function(x) (x[1]+10*x[2])^2 + 5*(x[3]-x[4])^2 + (x[2]-2*x[3])^4 + 10*(x[1]-x[4])^4
cheb <- function(x) {  # Powell's Chebyquad test problem
  n <- length(x); y <- matrix(0, n+1, n); y[1,] <- 1; y[2,] <- 2*x - 1
  for (i in 2:n) y[i+1,] <- 2*y[2,]*y[i,] - y[i-1,]
  f <- 0; iw <- 1
  for (i in 1:(n+1)) { s <- sum(y[i,])/n; if (iw > 0) s <- s + 1/(i*i - 2*i); iw <- -iw; f <- f + s*s }
  f }
trig <- function(x) { n <- length(x); sum((n - sum(cos(x)) + (1:n)*(1 - cos(x)) - sin(x))^2) }
flat <- function(x) cos(x[1])*cos(x[2]) + 1e-3*x[1]
cases <- list(
  rosen        = rec(rosen, c(-1.2, 1)),
  rosen_rho    = rec(rosen, c(-1.2, 1), control=list(rhobeg=0.5, rhoend=1e-8)),
  rosen_maxfun = rec(rosen, c(-1.2, 1), control=list(maxfun=30)),
  three_d      = rec(fr3, c(1, 1, 1)),
  saddle       = rec(saddle, c(0.1, 0.05, 0.02)),
  powell4      = rec(powell, c(3, -1, 0, 1)),
  cheb4        = rec(cheb, (1:4)/5),
  cheb6        = rec(cheb, (1:6)/7, control=list(rhobeg=0.2/7, rhoend=1e-8)),
  trig5        = rec(trig, rep(1/5, 5)),
  flat         = rec(flat, c(0.3, -0.2), control=list(rhobeg=0.5, rhoend=1e-3))
)
b <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg); b$ablatc <- b$ablat - 33
ev <- list()
invisible(trace("uobyqa", where=asNamespace("minqa"), print=FALSE,
  tracer=quote(fn <- local({ f0 <- fn; function(x, ...) { v <- f0(x, ...); assign("ev", c(get("ev", globalenv()), list(c(x, v))), envir=globalenv()); v } }))))
fitq <- function(...) { r <- rma(yi, vi, mods = ~ ablatc, scale = ~ ablatc, data=b, method="REML", ...)
  list(alpha=hx(r$alpha), se.alpha=hx(r$se.alpha), beta=hx(r$beta), se=hx(r$se), tau2=hx(r$tau2), ll=hx(logLik(r)[1])) }
ls_uobyqa <- suppressMessages(fitq(control=list(optimizer="uobyqa")))
E <- do.call(rbind, ev)
ls_trace <- list(x=apply(E[, 1:2], 1, hx, simplify=FALSE), f=hx(E[, 3]))
ev <- list()
ls_uobyqa_rho <- suppressMessages(fitq(control=list(optimizer="uobyqa", rhobeg=0.3, rhoend=1e-7)))
invisible(untrace("uobyqa", where=asNamespace("minqa")))
ls_nlminb <- fitq()
out <- list(R=R.version.string, minqa=as.character(packageVersion("minqa")), metafor=as.character(packageVersion("metafor")),
            cases=cases, bcg=list(yi=hx(b$yi), vi=hx(b$vi), ablatc=b$ablatc),
            ls_uobyqa=ls_uobyqa, ls_trace=ls_trace, ls_uobyqa_rho=ls_uobyqa_rho, ls_nlminb=ls_nlminb)
writeLines(toJSON(out, auto_unbox=TRUE, digits=NA), "uobyqa_oracle.json")
for (nm in names(cases)) cat(nm, cases[[nm]]$feval, cases[[nm]]$ierr, "\n")
cat("ls evals", nrow(E), "\n")
