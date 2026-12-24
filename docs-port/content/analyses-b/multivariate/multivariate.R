# Multivariate model with a given sampling variance-covariance matrix (Berkey et al. 1998 data)
library(metafor, lib.loc = path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
dat <- dat.berkey1998
V <- bldiag(lapply(split(dat[, c("v1i", "v2i")], dat$trial), as.matrix))
res <- list(item = "multivariate", language = "R", version = as.character(packageVersion("metafor")), models = list())
g <- function(m) {
  o <- list(beta = I(unname(as.numeric(coef(m)))), se = I(unname(m$se)), ci_lb = I(unname(m$ci.lb)), ci_ub = I(unname(m$ci.ub)),
            QE = unname(m$QE), k = m$k, ll = as.numeric(logLik(m)), AIC = AIC(m), BIC = BIC(m),
            tau2 = I(unname(m$tau2)), rho = I(unname(m$rho)))
  o$G <- unname(m$G); o$vcov_beta <- unname(m$vb)
  o
}
res$V_diag_sum <- sum(diag(V)); res$V_dim <- I(dim(V))
res$models$un_ml   <- g(rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML"))
res$models$un_reml <- g(rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat))
res$models$cs_ml   <- g(rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "CS", data = dat, method = "ML"))
# separate year slope for each outcome, written with explicit columns
dat$yearc_AL <- (dat$year - 1983) * (dat$outcome == "AL")
dat$yearc_PD <- (dat$year - 1983) * (dat$outcome == "PD")
res$models$un_ml_year <- g(rma.mv(yi, V, mods = ~ 0 + outcome + yearc_AL + yearc_PD, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML"))
# the same kind of model with V built by vcalc from the variances and an assumed correlation of 0.5
V2 <- vcalc(vi, cluster = trial, obs = outcome, rho = 0.5, data = dat)
m2 <- rma.mv(yi, V2, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML")
res$models$un_ml_vcalc <- g(m2); res$models$un_ml_vcalc$V_sum <- sum(V2)
# LRT CS vs UN (ML)
a <- anova(rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML"),
           rma.mv(yi, V, mods = ~ 0 + outcome, random = ~ outcome | trial, struct = "CS", data = dat, method = "ML"))
res$lrt_cs_vs_un <- list(LRT = a$LRT, pval = a$pval)
write_json(res, "multivariate/results_R.json", digits = NA, na = "null", auto_unbox = TRUE, pretty = TRUE)
cat("ok\n")
