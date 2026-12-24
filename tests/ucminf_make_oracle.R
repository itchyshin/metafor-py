# Oracle for tests/test_ucminf_r.py: every call of fn made by ucminf::ucminf (ucminf 1.2.3), with R's result.
# Run from the tests folder: R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript ucminf_make_oracle.R
library(ucminf); library(jsonlite)
sq <- function(v) v*v
rosen <- function(x) 100*sq(x[2]-sq(x[1])) + sq(1-x[1])
wood <- function(x) 100*sq(x[2]-sq(x[1])) + sq(1-x[1]) + 90*sq(x[4]-sq(x[3])) + sq(1-x[3]) + 10.1*(sq(x[2]-1) + sq(x[4]-1)) + 19.8*(x[2]-1)*(x[4]-1)
quad3 <- function(x) sq(x[1]-1) + 2*sq(x[2]+0.5) + 3*sq(x[3]) + x[1]*x[2]
run <- function(fn, par, control=list()) {
  L <- list(); f <- function(x) { v <- fn(x); L[[length(L)+1]] <<- c(x, v); v }
  r <- ucminf(par, f, control=control)
  list(par0=par, control=control, calls=do.call(rbind, L), par=unname(r$par), value=r$value, convergence=r$convergence,
       message=r$message, invhessian_lt=r$invhessian.lt, info=as.list(r$info))
}
cases <- list(
  rosen = run(rosen, c(-1.2, 1)),
  wood = run(wood, c(-3, -1, -3, -1)),
  rosen_ctl = run(rosen, c(-1.2, 1), list(stepmax=0.5, grtol=1e-10, xtol=1e-14, maxeval=60)),
  rosen_central = run(rosen, c(-1.2, 1), list(grad="central")),
  rosen_gradstep = run(rosen, c(-1.2, 1), list(gradstep=c(1e-7, 1e-9))),
  rosen_invh = run(rosen, c(-1.2, 1), list(invhessian.lt=c(0.5, 0.1, 0.3))),
  rosen_maxeval = run(rosen, c(-1.2, 1), list(maxeval=10)),
  wood_central = run(wood, c(-3, -1, -3, -1), list(grad="central", stepmax=2)),
  quad3_code1 = run(quad3, c(2, 2, 2), list(grtol=1e-4)),
  quad3_code2 = run(quad3, c(2, 2, 2), list(xtol=1e-3)),
  rosen_badinvh = run(rosen, c(-1.2, 1), list(invhessian.lt=c(1, 2, 1))),
  rosen_stepmax0 = run(rosen, c(-1.2, 1), list(stepmax=0))
)
out <- list(ucminf=as.character(packageVersion("ucminf")), R=R.version.string, blas=extSoftVersion()[["BLAS"]], cases=cases)
writeLines(toJSON(out, digits=I(17), auto_unbox=TRUE, null="null"), "ucminf_r_oracle.json")
for (nm in names(cases)) cat(nm, nrow(cases[[nm]]$calls), "calls; conv", cases[[nm]]$convergence, "\n")
