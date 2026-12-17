# Oracle for tests/test_rma_mv_dfoptim.py: rma.mv fits with control = list(optimizer = "hjk" / "nmk" / "mads", ...) in R
# (metafor 5.3-4, dfoptim 2023.1.0), with every .ll.rma.mv call the optimiser made (x and f as "%a" hex strings), the
# optimiser's return value, the error text where R stops, and the fit.  Run from the tests folder:
#   R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4>:<library with dfoptim> Rscript dfoptim_make_rma_mv.R
suppressMessages(library(metafor)); library(jsonlite); library(dfoptim)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4", as.character(packageVersion("dfoptim")) == "2023.1.0")
hx <- function(v) vapply(as.numeric(v), function(z) if (is.nan(z)) "NaN" else if (is.na(z)) "NA" else if (is.infinite(z)) (if (z > 0) "Inf" else "-Inf") else sprintf("%a", z), "")
REC <- new.env(); REC$on <- FALSE; REC$x <- list(); REC$f <- list(); REC$res <- NULL
trace(".ll.rma.mv", where = asNamespace("metafor"), exit = quote(if (REC$on) { REC$x[[length(REC$x) + 1]] <- hx(par); REC$f[[length(REC$f) + 1]] <- hx(returnValue()) }), print = FALSE)
for (a in c("hjk", "nmk", "mads"))
  trace(a, where = asNamespace("dfoptim"), tracer = quote(REC$on <- TRUE), exit = quote({ REC$on <- FALSE; REC$res <- returnValue() }), print = FALSE)
fit1 <- function(expr, seed = NULL) {
  REC$x <- list(); REC$f <- list(); REC$res <- NULL
  if (!is.null(seed)) set.seed(seed)
  warns <- character(0)
  r <- withCallingHandlers(tryCatch(eval(expr), error = function(e) conditionMessage(e)),
                           warning = function(w) { warns <<- c(warns, conditionMessage(w)); invokeRestart("muffleWarning") })
  o <- list(seed = seed, x = REC$x, f = REC$f, warnings = as.list(warns))
  if (!is.null(REC$res)) o$opt <- lapply(REC$res[setdiff(names(REC$res), "iterlog")], function(z) if (is.numeric(z)) hx(z) else z)
  if (is.character(r)) { o$error <- r; return(o) }
  c(o, list(sigma2 = r$sigma2, tau2 = r$tau2, rho = r$rho, beta = as.vector(r$beta), se = r$se, ll = as.numeric(logLik(r)), QE = r$QE))
}
kon <- dat.konstantopoulos2011
dat <- dat.berkey1998; V <- vcalc(vi = 1, cluster = author, rvars = c(v1i, v2i), data = dat)
cases <- list(
  kon_hjk = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "hjk"))), seed = 1),
  kon_hjk_s2 = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "hjk"))), seed = 2),
  kon_hjk_ml = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, method = "ML", control = list(optimizer = "hjk"))), seed = 3),
  kon_hjk_tol = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "hjk", tol = 1e-4))), seed = 4),
  kon_hjk_maxfeval = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "hjk", maxfeval = 100))), seed = 5),
  kon_hjk_badname = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "hjk", foo = 1))), seed = 6),
  kon_nmk_nested = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "nmk", optcontrol = list(tol = 1e-4))))),
  kon_nmk = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "nmk")))),
  kon_nmk_ml = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, method = "ML", control = list(optimizer = "nmk")))),
  kon_nmk_tol = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "nmk", tol = 1e-9)))),
  kon_nmk_maxfeval = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "nmk", maxfeval = 100)))),
  kon_nmk_noreg = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "nmk", regsimp = FALSE)))),
  kon_mads = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "mads")))),
  kon_mads_ml = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, method = "ML", control = list(optimizer = "mads")))),
  kon_mads_ctl = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "mads", tol = 1e-4, pollStyle = "full")))),
  kon_mads_maxfeval = fit1(quote(rma.mv(yi, vi, random = ~ 1 | district/school, data = kon, control = list(optimizer = "mads", maxfeval = 100)))),
  berkey_nmk = fit1(quote(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(optimizer = "nmk")))),
  berkey_mads = fit1(quote(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(optimizer = "mads"))))
)
cases$berkey_nmk$V <- unname(as.matrix(V))
writeLines(toJSON(cases, digits = I(17), auto_unbox = TRUE, null = "null", na = "string"), "dfoptim_r_rma_mv.json")
system("gzip -nf dfoptim_r_rma_mv.json")
for (nm in names(cases)) cat(sprintf("%-18s %5d calls; %s\n", nm, length(cases[[nm]]$x), if (is.null(cases[[nm]]$error)) paste0("fit", if (length(cases[[nm]]$warnings)) " (warn)" else "") else cases[[nm]]$error))
