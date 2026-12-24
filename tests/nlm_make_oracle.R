# Oracle for tests/test_nlm_r.py: every call of fn made by stats::nlm (R 4.6.0), with R's result and warnings.
# Run from the tests folder: R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript nlm_make_oracle.R
library(jsonlite)
sq <- function(v) v*v
rosen <- function(x) 100*sq(x[2]-sq(x[1])) + sq(1-x[1])
wood <- function(x) 100*sq(x[2]-sq(x[1])) + sq(1-x[1]) + 90*sq(x[4]-sq(x[3])) + sq(1-x[3]) + 10.1*(sq(x[2]-1) + sq(x[4]-1)) + 19.8*(x[2]-1)*(x[4]-1)
quad3 <- function(x) sq(x[1]-1) + 2*sq(x[2]+0.5) + 3*sq(x[3]) + x[1]*x[2]
expw <- function(x) exp(sq(x[1]) + sq(x[2])/2) + sq(x[1]-2)          # steep wall: cubic backtracking from far away
logw <- function(x) -log(x[1]) - log(x[2]) + sq(x[1]) + sq(x[2]) - x[1]*x[2]  # NaN for negative arguments
noisy <- function(x) sq(x[1]-1) + sq(x[2]-2) + 1e-7*sin(1e4*x[1])*cos(1e4*x[2])   # noise: failed line search, central differences
flat <- function(x) floor(1e6*(sq(x[1]-1) + sq(x[2]-2)))/1e6               # flat steps: stagnation
oned <- function(x) sq(x[1]-3) + 1
run <- function(fn, par, ...) {
  L <- list(); W <- character(0)
  f <- function(x) { v <- fn(x); L[[length(L)+1]] <<- c(x, v); v }
  r <- withCallingHandlers(nlm(f, par, ...), warning=function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") })
  list(par0=par, args=list(...), calls=do.call(rbind, L), minimum=r$minimum, estimate=r$estimate, gradient=r$gradient,
       hessian=if (is.null(r$hessian)) NULL else as.vector(r$hessian), code=r$code, iterations=r$iterations, warnings=W)
}
cases <- list(
  rosen = run(rosen, c(-1.2, 1)),
  wood = run(wood, c(-3, -1, -3, -1)),
  rosen_hess = run(rosen, c(-1.2, 1), hessian=TRUE),
  wood_hess = run(wood, c(-3, -1, -3, -1), hessian=TRUE),
  rosen_iter3 = run(rosen, c(-1.2, 1), iterlim=3),
  rosen_stepmax = run(rosen, c(-1.2, 1), stepmax=0.3),
  rosen_typsize = run(rosen, c(-1.2, 1), typsize=c(2, 0.5), fscale=10),
  rosen_negtyp = run(rosen, c(-1.2, 1), typsize=c(-2, 0), fscale=-5),
  rosen_tol = run(rosen, c(-1.2, 1), gradtol=1e-3, steptol=1e-3),
  rosen_tight = run(rosen, c(-1.2, 1), gradtol=1e-10, steptol=1e-12, ndigit=15, iterlim=200),
  rosen_ndigit = run(rosen, c(-1.2, 1), ndigit=6),
  rosen_ndigit_neg = run(rosen, c(-1.2, 1), ndigit=-1),
  rosen_stepmax0 = run(rosen, c(-1.2, 1), stepmax=0),
  quad3 = run(quad3, c(2, 2, 2)),
  quad3_start_opt = run(function(x) sq(x[1]) + sq(x[2]), c(0, 0)),
  expw = run(expw, c(3, 3)),
  logw = run(logw, c(2, 2)),
  logw_nan = run(logw, c(0.05, 3)),
  noisy = run(noisy, c(0, 0)),
  noisy_ndigit = run(noisy, c(5, -5), ndigit=7),
  flat = run(flat, c(5, -5)),
  oned = run(oned, 10),
  big_start = run(rosen, c(1e4, -1e4)),
  stepmax_small_unbounded = run(function(x) -x[1] - x[2], c(0, 0), stepmax=1)
)
out <- list(R=R.version.string, blas=extSoftVersion()[["BLAS"]], cases=cases)
writeLines(toJSON(out, digits=I(17), auto_unbox=TRUE, null="null"), "nlm_r_oracle.json")
for (nm in names(cases)) cat(sprintf("%-26s %4d calls; code %d iter %d warn %d\n", nm, nrow(cases[[nm]]$calls), cases[[nm]]$code, cases[[nm]]$iterations, length(cases[[nm]]$warnings)))
