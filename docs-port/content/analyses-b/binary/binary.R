# Binary-data methods on a 2x2 data set (BCG vaccine trials, 13 studies)
library(metafor, lib.loc = path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
dat <- dat.bcg
grab <- function(m) {
  out <- list(beta = I(unname(as.numeric(coef(m)))), se = unname(m$se), zval = unname(m$zval),
              pval = unname(m$pval), ci_lb = unname(m$ci.lb), ci_ub = unname(m$ci.ub),
              QE = unname(m$QE), QEp = unname(m$QEp), k = m$k)
  if (!is.null(m$MH))  { out$MH <- unname(m$MH); out$MHp <- unname(m$MHp) }
  if (!is.null(m$TA))   { out$TA <- unname(m$TA); out$TAp <- unname(m$TAp) }
  out
}
res <- list(item = "binary", language = "R", version = as.character(packageVersion("metafor")), models = list())
# inverse variance (fixed effect) on the log odds ratio and log risk ratio
d_or <- escalc(measure = "OR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
d_rr <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat)
res$models$iv_or  <- grab(rma(yi, vi, data = d_or, method = "FE"))
res$models$mh_or  <- grab(rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, measure = "OR"))
res$models$peto   <- grab(rma.peto(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat))
res$models$iv_rr  <- grab(rma(yi, vi, data = d_rr, method = "FE"))
res$models$mh_rr  <- grab(rma.mh(ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat, measure = "RR"))
write_json(res, "binary/results_R.json", digits = NA, na = "null", auto_unbox = TRUE, pretty = TRUE)
cat("ok\n")
