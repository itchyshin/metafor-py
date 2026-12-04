# SPDX-License-Identifier: GPL-2.0-or-later
# R reference for rma.uni() options that were closed on 2026-11-30: tau2 = Inf, and for location-scale models
# link = "identity" (constrOptim), optbeta = TRUE (with and without a fixed beta) and randhet = TRUE (with and
# without a fixed omega2), each with the printed text and the methods that depend on them.
# metafor 5.3-4 (Viechtbauer).  Data: dat.bcg (log risk ratios).  Writes ls_options.json next to this script.
# Run: Rscript make_ls_options.R   (from this directory)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 200)
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))

dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
num <- function(x) { x <- as.numeric(x); lapply(x, function(v) if (is.na(v) && !is.nan(v)) "NA" else if (is.nan(v)) "NaN" else if (is.infinite(v)) (if (v > 0) "Inf" else "-Inf") else v) }
txt <- function(x) capture.output(print(x))
grab <- function(r) {
   o <- list(beta = num(r$beta), se = num(r$se), zval = num(r$zval), pval = num(r$pval), ci.lb = num(r$ci.lb), ci.ub = num(r$ci.ub),
             vb = num(r$vb), tau2 = num(r$tau2), se.tau2 = num(r$se.tau2), I2 = num(r$I2), H2 = num(r$H2), QE = num(r$QE), QEp = num(r$QEp),
             QM = num(r$QM), QMp = num(r$QMp), s2w = num(r$s2w), parms = r$parms, method = r$method,
             fit.stats = num(unlist(r$fit.stats)), print = txt(r), summary = txt(summary(r)))
   if (!is.null(r$R2)) o$R2 <- num(r$R2)
   if (inherits(r, "rma.ls")) {
      o <- c(o, list(alpha = num(r$alpha), se.alpha = num(r$se.alpha), zval.alpha = num(r$zval.alpha), pval.alpha = num(r$pval.alpha),
                     ci.lb.alpha = num(r$ci.lb.alpha), ci.ub.alpha = num(r$ci.ub.alpha), va = num(r$va), QS = num(r$QS), QSp = num(r$QSp),
                     optbeta = r$optbeta, randhet = r$randhet, link = r$link, alpha.fix = r$alpha.fix))
      if (r$optbeta) o <- c(o, list(vcovmat = num(r$vcovmat), beta.fix = r$beta.fix))
      if (r$randhet) o <- c(o, list(omega2 = num(r$omega2), se.omega2 = num(r$se.omega2), ci.lb.omega2 = num(r$ci.lb.omega2),
                                    ci.ub.omega2 = num(r$ci.ub.omega2), omega2.fix = r$omega2.fix))
   }
   o
}
run <- function(expr) {
   w <- character(0)
   r <- withCallingHandlers(tryCatch(expr, error = function(e) list(error = conditionMessage(e))),
                            warning = function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
   if (is.list(r) && !is.null(r$error) && !inherits(r, "rma")) return(list(error = r$error, warnings = w))
   c(grab(r), list(warnings = w))
}
pred <- function(p) list(pred = num(p$pred), se = num(p$se), ci.lb = num(p$ci.lb), ci.ub = num(p$ci.ub),
                         pi.lb = if (is.null(p$pi.lb)) NULL else num(p$pi.lb), pi.ub = if (is.null(p$pi.ub)) NULL else num(p$pi.ub))

out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))),
            data = list(yi = as.numeric(dat$yi), vi = as.numeric(dat$vi), ablat = dat$ablat, year = dat$year))
cs <- list()
# ---- tau2 = Inf
cs[["inf-mods"]]       <- run(rma(yi, vi, mods = ~ ablat, data = dat, tau2 = Inf))
cs[["inf-mods-knha"]]  <- run(rma(yi, vi, mods = ~ ablat, data = dat, tau2 = Inf, test = "knha"))
cs[["inf-mods2-t"]]    <- run(rma(yi, vi, mods = ~ ablat + year, data = dat, tau2 = Inf, test = "t", btt = 2))
cs[["inf-unweighted"]] <- run(rma(yi, vi, mods = ~ ablat, data = dat, tau2 = Inf, weighted = FALSE))
cs[["inf-int-only"]]   <- run(rma(yi, vi, data = dat, tau2 = Inf))
# ---- identity link
cs[["id-mods"]]        <- run(rma(yi, vi, mods = ~ ablat, scale = ~ ablat, data = dat, link = "identity"))
cs[["id-scale-year"]]  <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", method = "ML"))
cs[["id-scale-only"]]  <- run(rma(yi, vi, scale = ~ 1, data = dat, link = "identity"))
cs[["id-noscaleZ"]]    <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", control = list(scaleZ = FALSE)))
cs[["id-optbeta"]]     <- run(rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, link = "identity", optbeta = TRUE))
cs[["id-maxit"]]       <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", control = list(maxit = 20)))
cs[["id-reltol"]]      <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", control = list(reltol = 1e-12)))
cs[["id-alpha-min"]]   <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", control = list(alpha.min = -1, alpha.max = 1)))
cs[["id-optim"]]       <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", control = list(optimizer = "optim")))
cs[["id-init-neg"]]    <- run(rma(yi, vi, scale = ~ year, data = dat, link = "identity", control = list(alpha.init = c(-1, 0))))
cs[["log-constrOptim"]] <- run(rma(yi, vi, scale = ~ year, data = dat, control = list(optimizer = "constrOptim")))
# ---- optbeta
cs[["ob-mods"]]        <- run(rma(yi, vi, mods = ~ ablat, scale = ~ ablat, data = dat, optbeta = TRUE))
cs[["ob-ML"]]          <- run(rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE, method = "ML"))
cs[["ob-beta-fixed"]]  <- run(rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE, beta = c(NA, -0.03)))
cs[["ob-knha"]]        <- run(rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE, test = "knha"))
cs[["ob-beta-init"]]   <- run(rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE, control = list(beta.init = c(0, 0))))
cs[["ob-unweighted"]]  <- run(rma(yi, vi, scale = ~ year, data = dat, optbeta = TRUE, weighted = FALSE))
cs[["ob-weights"]]     <- run(rma(yi, vi, scale = ~ year, data = dat, optbeta = TRUE, weights = 1/vi))
cs[["ob-beta-len"]]    <- run(rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE, beta = c(1, 2, 3)))
cs[["ob-uni"]]         <- run(rma(yi, vi, data = dat, optbeta = TRUE))
# ---- randhet
cs[["rh-scale"]]       <- run(rma(yi, vi, scale = ~ ablat, data = dat, randhet = TRUE))
cs[["rh-mods"]]        <- run(rma(yi, vi, mods = ~ ablat, scale = ~ 1, data = dat, randhet = TRUE))
cs[["rh-omega2-fixed"]] <- run(rma(yi, vi, scale = ~ ablat, data = dat, randhet = TRUE, omega2 = 0.2))
cs[["rh-omega2-init"]] <- run(rma(yi, vi, scale = ~ ablat, data = dat, randhet = TRUE, control = list(omega2.init = 0.5)))
cs[["rh-identity"]]    <- run(rma(yi, vi, scale = ~ ablat, data = dat, randhet = TRUE, link = "identity"))
cs[["rh-uni"]]         <- run(rma(yi, vi, data = dat, randhet = TRUE))
# ---- randhet on simulated data in which the residual heterogeneity really varies at random (omega2 = 0.6), so
# that omega2 is estimated away from zero.  With dat.bcg all randhet fits above end at omega2 of about 2e-7, where
# the integrals are noisy and the convergence code of nlminb is decided by the last bits (see the test file).
set.seed(20261130)
k <- 60
sx <- round(rnorm(k), 3)
svi <- round(runif(k, 0.01, 0.05), 4)
syi <- round(0.3 + 0.2 * sx + rnorm(k, 0, sqrt(svi + exp(-1.5 + 0.5 * sx + rnorm(k, 0, sqrt(0.6))))), 4)
simrh <- data.frame(yi = syi, vi = svi, x = sx)
out$simrh <- as.list(simrh)
cs[["rhs-scale"]]      <- run(rma(yi, vi, scale = ~ x, data = simrh, randhet = TRUE))
cs[["rhs-mods"]]       <- run(rma(yi, vi, mods = ~ x, scale = ~ x, data = simrh, randhet = TRUE))
cs[["rhs-omega2-fixed"]] <- run(rma(yi, vi, mods = ~ x, scale = ~ x, data = simrh, randhet = TRUE, omega2 = 0.5))
out$cases <- cs

# ---- methods on the new fits
m <- list()
rid <- rma(yi, vi, mods = ~ ablat, scale = ~ ablat, data = dat, link = "identity")
rid2 <- rma(yi, vi, scale = ~ year, data = dat, link = "identity", method = "ML")
rob <- rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE)
m$predict_id <- pred(predict(rid))
m$predict_id_newscale <- pred(suppressWarnings(predict(rid, newscale = c(10, 30, 60, 80))))
m$predict_id_newscale_warn <- tryCatch({ predict(rid, newscale = c(10, 30, 60, 80)); "" }, warning = function(w) conditionMessage(w))
m$predict_id2_newscale <- pred(predict(rid2, newscale = c(1950, 1970)))
m$predict_ob <- pred(predict(rob, newmods = c(10, 30)))
m$confint_ob_error <- tryCatch({ confint(rob); "" }, error = function(e) conditionMessage(e))
m$profile_ob_error <- tryCatch({ profile(rob, alpha = 1, progbar = FALSE, plot = FALSE); "" }, error = function(e) conditionMessage(e))
m$coef_ob <- list(beta = num(coef(rob)$beta), alpha = num(coef(rob)$alpha))
m$vcov_ob <- list(beta = num(vcov(rob)$beta), alpha = num(vcov(rob)$alpha))
m$fitstats_ob <- num(fitstats(rob))
m$fitstats_id <- num(fitstats(rid))
out$methods <- m

writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null"), file.path(here, "ls_options.json"))
cat("wrote", file.path(here, "ls_options.json"), "\n")
