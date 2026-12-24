# Three-level model: schools nested in districts (Konstantopoulos 2011 data)
library(metafor, lib.loc = path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
dat <- dat.konstantopoulos2011
res <- list(item = "multilevel", language = "R", version = as.character(packageVersion("metafor")), models = list())
g <- function(m, mv = TRUE) {
  o <- list(beta = I(unname(as.numeric(coef(m)))), se = I(unname(m$se)), ci_lb = I(unname(m$ci.lb)), ci_ub = I(unname(m$ci.ub)),
            QE = unname(m$QE), k = m$k)
  ll <- logLik(m); o$ll <- as.numeric(ll); o$AIC <- AIC(m); o$BIC <- BIC(m)
  if (mv) { o$sigma2 <- I(unname(m$sigma2)); o$s_nlevels <- I(unname(m$s.nlevels)) } else { o$tau2 <- m$tau2 }
  o$converged <- TRUE
  o
}
res$models$uni_reml <- g(rma(yi, vi, data = dat), FALSE)
res$models$mv_reml  <- g(rma.mv(yi, vi, random = ~ 1 | district/school, data = dat))
res$models$mv_ml    <- g(rma.mv(yi, vi, random = ~ 1 | district/school, data = dat, method = "ML"))
res$models$mv_reml_year <- g(rma.mv(yi, vi, mods = ~ I(year - 1976), random = ~ 1 | district/school, data = dat))
write_json(res, "multilevel/results_R.json", digits = NA, na = "null", auto_unbox = TRUE, pretty = TRUE)
cat("ok\n")
