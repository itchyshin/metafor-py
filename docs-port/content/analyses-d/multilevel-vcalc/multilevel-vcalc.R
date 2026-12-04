# Runs the display snippet and writes the numbers the page compares. Run from this folder.
library(metafor, lib.loc = path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
source("show_multilevel-vcalc.R")
g <- function(m) list(beta = I(unname(as.numeric(coef(m)))), se = I(unname(m$se)), zval = I(unname(m$zval)), pval = I(unname(m$pval)),
                      ci_lb = I(unname(m$ci.lb)), ci_ub = I(unname(m$ci.ub)), sigma2 = I(unname(m$sigma2)), QE = unname(m$QE), k = m$k,
                      ll = as.numeric(logLik(m)), deviance = -2 * as.numeric(logLik(m)), AIC = AIC(m), BIC = BIC(m))
res <- list(item = "multilevel-vcalc", language = "R", version = as.character(packageVersion("metafor")),
            V = list(diag_sum = sum(diag(VCV)), sum = sum(VCV), v11 = VCV[1, 1], v12 = VCV[1, 2], v13 = VCV[1, 3]),
            models = list(reml = g(fit), reml_remlf_false = g(fit_f)))
write_json(res, "results_R.json", digits = NA, na = "null", auto_unbox = TRUE, pretty = TRUE)
cat("ok\n")
