# Oracle for tests/test_nlopt_r.py: every call of the objective made by nloptr::nloptr(algorithm = "NLOPT_LN_BOBYQA")
# (nloptr 2.2.1, NLopt 2.10.1, R 4.6.0), with the result.  The first two entries of each trace are the calls nloptr's own R
# code makes at x0 (is.list(eval_f(x0)) and is.nloptr()).  Non-finite numbers and negative zero are written as the strings "NaN", "Inf", "-Inf", "-0".
# Run from the tests folder: R_LIBS_SITE= R_LIBS=<lib with nloptr 2.2.1> Rscript nlopt_make_oracle.R
suppressMessages(library(nloptr)); library(jsonlite)
rosen <- function(x) { n <- length(x); sum(100*(x[-1]-x[-n]^2)^2 + (1-x[-n])^2) }
wood <- function(x) 100*(x[1]^2-x[2])^2+(x[1]-1)^2+(x[3]-1)^2+90*(x[3]^2-x[4])^2+10.1*((x[2]-1)^2+(x[4]-1)^2)+19.8*(x[2]-1)*(x[4]-1)
quad <- function(x) sum((x - seq_along(x))^2)
ill <- function(x) { k <- seq_along(x); sum((10^(k-1)) * (x - 1)^2) + 0.5*prod(x) }
noisy <- function(x) sum((x-0.3)^2) + 1e-6*sin(1e4*sum(x)) + 1e-9 * (sum(x^3) %% 1)
sharp <- function(x) abs(x[1]-0.5)^0.5 + 100*abs(x[2]-x[1]^2) + 1e-3*sum(x^2)
box <- function(x) sum((x - c(5,-5,2,0.5,0))[seq_along(x)]^2) + 0.1*sum(sin(x)^2)
powell <- function(x) { (x[1]+10*x[2])^2 + 5*(x[3]-x[4])^2 + (x[2]-2*x[3])^4 + 10*(x[1]-x[4])^4 }
c5 <- c(0.337, -1.21, 0.874, 0.115, -0.642); s5 <- c(0.003, 1.7, 40, 0.2, 600)     # fixed centres and scales for the barrier cases
bar1e300 <- function(x) if (any(x < c5 - 0.5)) 1e300 else sum(s5 * (x - c5)^2)
nanreg <- function(x) if (x[1] > c5[1] + 1) NaN else sum((x - c5)^2)
infbar <- function(x) if (any(x < c5 - 0.5)) Inf else sum(s5 * (x - c5)^2)
nanbar <- function(x) if (any(x < c5 - 0.5)) NaN else sum(s5 * (x - c5)^2)
mixbar <- function(x) if (x[1] < c5[1] - 0.5) Inf else if (x[5] > c5[5] + 1) NaN else sum(s5 * (x - c5)^2)
infquad <- function(x) { v <- sum(s5 * (x - c5)^2); if (v > 50) Inf else v }
huge200 <- function(x) 1e200 * sum((x - c5)^2) + 1e-200
twoval <- function(x) if (sum(x) > sum(c5)) 1 else 0
cases <- list(
  rosen2 = list(f=rosen, x0=c(-1.2,1), opts=list(ftol_rel=1e-8, maxeval=1000)),
  rosen2_defaults = list(f=rosen, x0=c(-1.2,1), opts=list(ftol_rel=1e-8)),
  rosen2_xtol = list(f=rosen, x0=c(-1.2,1), opts=list(xtol_rel=1e-10, maxeval=2000)),
  rosen4 = list(f=rosen, x0=c(-1.2,1,-1.2,1), opts=list(ftol_rel=1e-10, maxeval=3000)),
  wood4 = list(f=wood, x0=c(-3,-1,-3,-1), opts=list(ftol_rel=1e-8, maxeval=2000)),
  n1 = list(f=function(x) (x-2)^2+cos(x)^2, x0=0.5, opts=list(ftol_rel=1e-9, maxeval=500)),
  n1_neg = list(f=function(x) (x+3)^4, x0=-1, opts=list(xtol_rel=1e-8, maxeval=500)),
  zeros3 = list(f=quad, x0=c(0,0,0), opts=list(ftol_rel=1e-8, maxeval=500)),
  mixzero = list(f=quad, x0=c(0,2,0,-1), opts=list(ftol_rel=1e-8, maxeval=500)),
  negx0 = list(f=wood, x0=c(-2,0.5,-3,2), opts=list(ftol_rel=1e-8, maxeval=2000)),
  ill5 = list(f=ill, x0=c(3,-2,1,2,-1), opts=list(ftol_rel=1e-12, maxeval=3000)),
  noisy3 = list(f=noisy, x0=c(1,-1,2), opts=list(ftol_rel=1e-8, maxeval=1000)),
  sharp2 = list(f=sharp, x0=c(2,3), opts=list(xtol_rel=1e-8, maxeval=1500)),
  bounded3 = list(f=quad, x0=c(0.5,0.5,0.5), lb=c(0,0,0), ub=c(1,1,1), opts=list(ftol_rel=1e-8, maxeval=500)),
  bounded_half = list(f=box, x0=c(1,1,1,1), lb=c(-1,-Inf,0,-2), ub=c(Inf,10,3,4), opts=list(ftol_rel=1e-10, maxeval=1000)),
  bounded_active = list(f=box, x0=c(0.5,-0.5,1,0.25,0), lb=rep(-1,5), ub=rep(1,5), opts=list(xtol_rel=1e-9, maxeval=1000)),
  lbonly = list(f=quad, x0=c(3,3), lb=c(2.5, 2.9), opts=list(ftol_rel=1e-10, maxeval=500)),
  powell4 = list(f=powell, x0=c(3,-1,0,1), opts=list(ftol_rel=1e-12, maxeval=3000)),
  maxeval20 = list(f=rosen, x0=c(-1.2,1,-1.2), opts=list(maxeval=20)),
  ftolabs = list(f=wood, x0=c(-3,-1,-3,-1), opts=list(ftol_abs=1e-4, maxeval=2000)),
  stopval = list(f=quad, x0=c(0,0,0), opts=list(stopval=0.5, xtol_rel=1e-12, maxeval=500)),
  xtolabs = list(f=rosen, x0=c(-1.2,1), opts=list(xtol_abs=c(1e-4,1e-4), xtol_rel=0, maxeval=1000)),
  hugex = list(f=function(x) sum((x-1e6)^2*1e-6), x0=c(1e5,-1e5,2e5), opts=list(ftol_rel=1e-10, maxeval=1000)),
  # non-finite and constant values (the failure modes of .ll.rma.mv), some of which reach NLopt's RESCUE
  bar1e300 = list(f=bar1e300, x0=c(1.2,0.3,-0.5,0.9,-2), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  nanreg = list(f=nanreg, x0=c(0.4,-1.1,0.8,0.1,-0.6), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  infbar = list(f=infbar, x0=c(0.9,0.2,1.5,-0.3,-0.2), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  nanbar = list(f=nanbar, x0=c(0.9,0.2,1.5,-0.3,-0.2), lb=c(-1,-1,-Inf,-2,-3), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  mixbar = list(f=mixbar, x0=c(1.1,-0.2,0.9,0,0), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  infquad = list(f=infquad, x0=c(0.8,-0.2,0.6,0.5,-1), ub=c(3,3,Inf,3,3), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  huge200 = list(f=huge200, x0=c(1.2,0.3,-0.5,0.9,-2), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  twoval = list(f=twoval, x0=c(1,0.5,-0.5,0.2,0.3), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400)),
  # unbounded linear objectives: the iterates grow (1e154 squared overflows), NaN spreads through the model, NLopt's RESCUE is
  # called and kopt becomes 0, which indexes the element before an array in the C code
  lin01 = list(f=function(x) sum(1 * x), x0=1, opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  lin02 = list(f=function(x) sum(c(1,1) * x), x0=c(1,1), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  lin03 = list(f=function(x) sum(c(1,2) * x), x0=c(0.5,-0.5), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  lin04 = list(f=function(x) sum(c(3,-1,2) * x), x0=c(1,2,3), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  lin05 = list(f=function(x) sum(c(1,1) * x), x0=c(0,0), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  lin06 = list(f=function(x) sum(c(1,-1) * x), x0=c(0,1), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  lin07 = list(f=function(x) sum(c(0.001,1000) * x), x0=c(1,1), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=1000)),
  infall = list(f=function(x) Inf, x0=c(1,1), opts=list(ftol_rel=1e-8, maxeval=30)),
  const3 = list(f=function(x) 3, x0=c(1,2,3), opts=list(ftol_rel=1e-10, xtol_rel=1e-9, maxeval=400))
)
enc1 <- function(z) if (is.finite(z)) { if (z == 0 && 1/z < 0) "-0" else z } else if (is.nan(z) || is.na(z)) "NaN" else if (z > 0) "Inf" else "-Inf"
enc <- function(v) lapply(v, enc1)      # element by element: finite numbers stay numbers (17 digits), the others and -0 are strings
encm <- function(m) lapply(seq_len(nrow(m)), function(i) enc(m[i, ]))
out <- list(R = R.version.string, nloptr = as.character(packageVersion("nloptr")), cases = list())
for (nm in names(cases)) {
  cs <- cases[[nm]]; L <- list()
  f <- function(x) { v <- cs$f(x); L[[length(L)+1]] <<- c(x, v); v }
  opts <- c(list(algorithm="NLOPT_LN_BOBYQA"), cs$opts)
  res <- try(nloptr(cs$x0, f, lb=cs$lb, ub=cs$ub, opts=opts), silent=TRUE)
  cr <- list(x0=cs$x0, lb=if (is.null(cs$lb)) NULL else enc(cs$lb), ub=if (is.null(cs$ub)) NULL else enc(cs$ub), opts=lapply(cs$opts, function(o) if (length(o) == 1) enc1(o) else enc(o)),
             calls=encm(do.call(rbind, L)))
  if (inherits(res, "try-error")) cr$error <- as.character(res) else {
    cr$status <- res$status; cr$objective <- enc1(res$objective); cr$iterations <- res$iterations; cr$solution <- enc(res$solution) }
  out$cases[[nm]] <- cr
  cat(sprintf("%-16s status %s calls %d\n", nm, if (inherits(res, "try-error")) "ERROR" else res$status, length(L)))
}
# the checks of nloptr's own R code, before NLopt starts: the error messages and the number of calls of the objective made
msg <- function(x0, f, lb=NULL, ub=NULL) { n <- 0; g <- function(x) { n <<- n + 1; f(x) }
  m <- tryCatch({ nloptr(x0, g, lb=lb, ub=ub, opts=list(algorithm="NLOPT_LN_BOBYQA", ftol_rel=1e-8)); "no error" }, error=function(e) conditionMessage(e))
  list(message=m, calls=n) }
out$errors <- list(x0_below_lb = msg(c(0,0), quad, lb=c(1,-1)), x0_above_ub = msg(c(0,0), quad, ub=c(1,-1)),
                   x0_na = msg(c(NA,0), quad), f_nan_at_x0 = msg(c(0,0), function(x) NaN), f_na_at_x0 = msg(c(1,1), function(x) NA_real_))
writeLines(toJSON(out, digits=I(17), auto_unbox=TRUE, null="null"), "nlopt_r_oracle.json")
