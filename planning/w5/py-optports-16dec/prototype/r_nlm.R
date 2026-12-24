rec <- function(fn) { L <- list(); f <- function(x) { v <- fn(x); L[[length(L)+1]] <<- c(x, v); v }; list(f=f, get=function() L) }
out <- function(nm, fn, par) {
  R <- rec(fn); r <- nlm(R$f, par)
  L <- R$get(); writeLines(vapply(L, function(z) paste(sprintf("%.17g", z), collapse="\t"), ""), paste0("nlm-", nm, ".tsv"))
  cat(nm, length(L), "calls; code", r$code, "iter", r$iterations, "min", sprintf("%.17g", r$minimum), "\n")
}
rosen <- function(x) 100*(x[2]-x[1]^2)^2 + (1-x[1])^2
wood <- function(x) 100*(x[2]-x[1]^2)^2 + (1-x[1])^2 + 90*(x[4]-x[3]^2)^2 + (1-x[3])^2 + 10.1*((x[2]-1)^2 + (x[4]-1)^2) + 19.8*(x[2]-1)*(x[4]-1)
out("rosen", rosen, c(-1.2, 1)); out("wood", wood, c(-3, -1, -3, -1))
