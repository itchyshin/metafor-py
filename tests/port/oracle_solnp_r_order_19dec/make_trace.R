# Every objective evaluation of the two Rsolnp::solnp() runs behind selmodel(type = "stepcon", steps = c(0.05, 1)) on the BCG data
# (log risk ratio, moderator ablat, REML): call 1 is the main fit, call 2 the tau^2 = 0 refit behind LRT.tau2.
# Each line of bcg_mod2_r_evals.txt: call number, the parameter vector and the objective value as hexadecimal doubles (exact).
# Run from this folder:  ORACLE_LIB=<R library with metafor 5.3-4 and Rsolnp 2.0.1> Rscript make_trace.R
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4", as.character(packageVersion("Rsolnp")) == "2.0.1")
bcg <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, mods = ~ ablat, data = bcg, method = "REML")
n <- 0; orig <- Rsolnp::solnp; logf <- file("bcg_mod2_r_evals.txt", "w"); outs <- list()
wrap <- function(pars, fun, ...) {
  n <<- n + 1; id <- n
  f2 <- function(par, ...) { v <- fun(par, ...); cat(id, sprintf("%a", c(par, v)), "\n", file = logf); v }
  out <- orig(pars, f2, ...); outs[[id]] <<- out; out
}
ns <- asNamespace("Rsolnp"); unlockBinding("solnp", ns); assign("solnp", wrap, envir = ns)
sel <- suppressWarnings(selmodel(res, type = "stepcon", steps = c(0.05, 1)))
close(logf)
h <- function(x) sprintf("%a", as.numeric(x))
writeLines(jsonlite::toJSON(list(
  meta = list(R = R.version.string, metafor = "5.3.4", Rsolnp = "2.0.1", BLAS = unname(extSoftVersion()["BLAS"]), LAPACK = La_library(), platform = R.version$platform),
  yi = h(res$yi), vi = h(res$vi), ablat = h(bcg$ablat),
  ll = h(sel$ll), LRT.tau2 = h(sel$LRT.tau2), beta = h(sel$beta), tau2 = h(sel$tau2), delta = h(sel$delta),
  calls = lapply(outs, function(o) list(pars = h(o$pars), values = h(o$values), convergence = o$convergence, outer.iter = o$outer.iter, nfuneval = o$nfuneval))),
  auto_unbox = TRUE, pretty = TRUE), "bcg_mod2.json")
