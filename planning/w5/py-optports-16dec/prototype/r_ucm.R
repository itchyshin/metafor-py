library(ucminf)
rec <- function(fn) { L <- list(); f <- function(x) { v <- fn(x); L[[length(L)+1]] <<- c(x, v); v }; list(f=f, get=function() L) }
out <- function(nm, fn, par, ...) {
  R <- rec(fn); r <- ucminf(par, R$f, ...)
  L <- R$get(); writeLines(vapply(L, function(z) paste(sprintf("%.17g", z), collapse="\t"), ""), paste0("ucm-", nm, ".tsv"))
  cat(nm, length(L), "calls; conv", r$convergence, "value", sprintf("%.17g", r$value), "info", sprintf("%.17g", r$info), "\n")
  cat("  par", sprintf("%.17g", r$par), "\n  invh", sprintf("%.17g", r$invhessian.lt), "\n")
}
rosen <- function(x) 100*(x[2]-x[1]^2)^2 + (1-x[1])^2
out("rosen", rosen, c(-1.2, 1))
wood <- function(x) 100*(x[2]-x[1]^2)^2 + (1-x[1])^2 + 90*(x[4]-x[3]^2)^2 + (1-x[3])^2 + 10.1*((x[2]-1)^2 + (x[4]-1)^2) + 19.8*(x[2]-1)*(x[4]-1)
out("wood", wood, c(-3, -1, -3, -1))
out("rosen_ctl", rosen, c(-1.2, 1), control=list(stepmax=0.5, grtol=1e-10, xtol=1e-14, maxeval=60))
