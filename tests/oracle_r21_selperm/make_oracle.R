# Live-R references for tests/test_r21_selperm.py (R 4.6.0, metafor 5.3-4 from Rlib-5.3-4).
# Usage (from this folder):  R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R <inputs.json>
# <inputs.json> is planning/w5/py-fits-r14/inputs.json (the data of the fits comparison).  Writes selperm_oracle.json:
#   data   yi, vi (and the bcg covariates) as C99 hex floats, so both sides read the same bits
#   stats  mean(), sd(), colMeans(), scale() of those vectors, as hex
#   start  beta and tau2 of rma(yi, vi, method="ML") (selmodel's starting values), as hex
#   trace  every evaluation of the selection-model log-likelihood during selmodel() (parameters and value, hex),
#          for bcg / negexp / greater and kon / truncest / less, plus se, se.delta and ll of the fit
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
inp <- fromJSON(commandArgs(TRUE)[1], simplifyVector = FALSE)
num <- function(v) vapply(v, function(z) if (is.null(z)) NA_real_ else as.numeric(z), 0)
hx <- function(x) sprintf("%a", x)
out <- list(data = list(), stats = list(), start = list(), trace = list())
for (n in c("bcg", "hackshaw", "kon", "molloy", "raudenbush")) {
  yi <- num(inp$data[[n]]$yi); vi <- num(inp$data[[n]]$vi)
  out$data[[n]] <- list(yi = hx(yi), vi = hx(vi))
  y <- yi[!is.na(yi)]
  out$stats[[n]] <- list(mean = hx(mean(y)), sd = hx(sd(y)), colMeans = hx(colMeans(cbind(y))), scale = hx(c(scale(y))))
  fit <- rma(yi, vi, method = "ML")
  out$start[[n]] <- list(beta = hx(c(fit$beta)), tau2 = hx(fit$tau2))
}
for (v in c("ablat", "year", "ablatc")) {
  a <- num(inp$data$bcg[[v]])
  out$data$bcg[[v]] <- hx(a)
  out$stats[[paste0("bcg_", v)]] <- list(mean = hx(mean(a)), sd = hx(sd(a)), colMeans = hx(colMeans(cbind(a))), scale = hx(c(scale(a))))
}
LOG <- new.env()
for (fn in c(".selmodel.ll.cont", ".selmodel.ll.trunc")) {
  orig <- get(fn, envir = asNamespace("metafor"))
  w <- function(par, ...) { v <- o(par, ...); if (is.numeric(v) && length(v) == 1) LOG$l <- c(LOG$l, paste(c(sprintf("%a", par), sprintf("%a", v)), collapse = " ")); v }
  environment(w) <- list2env(list(o = orig, LOG = LOG), parent = environment(orig))
  assignInNamespace(fn, w, "metafor")
}
for (cs in list(c("bcg", "negexp", "greater"), c("kon", "truncest", "less"))) {
  LOG$l <- character(0)
  fit <- rma(num(inp$data[[cs[1]]]$yi), num(inp$data[[cs[1]]]$vi), method = "ML")
  sel <- suppressWarnings(selmodel(fit, type = cs[2], alternative = cs[3]))
  out$trace[[paste(cs, collapse = "/")]] <- list(evals = LOG$l, se = hx(sel$se), se_delta = hx(sel$se.delta), ll = hx(sel$ll),
                                                 beta = hx(c(sel$beta)), tau2 = hx(sel$tau2), delta = hx(sel$delta))
}
out$meta <- list(R = R.version.string, metafor = as.character(packageVersion("metafor")), BLAS = sessionInfo()$BLAS, date = as.character(Sys.Date()))
writeLines(toJSON(out, auto_unbox = TRUE, pretty = FALSE), "selperm_oracle.json")
