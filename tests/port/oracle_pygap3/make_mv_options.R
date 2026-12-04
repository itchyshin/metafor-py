# SPDX-License-Identifier: GPL-2.0-or-later
# R reference for rma.mv() arguments that are passed through '...': vccon (equality constraints on variance
# components), beta (fixed coefficients), optbeta (coefficients optimised with the variance components) and the
# penalties lambda1 / lambda2.  metafor 5.3-4 (Viechtbauer).  Data: dat.berkey1998, dat.konstantopoulos2011.
# Writes mv_options.json next to this script.   Run: Rscript make_mv_options.R   (from this directory)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 200)
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))
num <- function(x) { x <- as.numeric(x); lapply(x, function(v) if (is.na(v) && !is.nan(v)) "NA" else if (is.nan(v)) "NaN" else if (is.infinite(v)) (if (v > 0) "Inf" else "-Inf") else v) }
grab <- function(r) list(beta = num(r$beta), se = num(r$se), zval = num(r$zval), pval = num(r$pval), ci.lb = num(r$ci.lb), ci.ub = num(r$ci.ub),
   vb = num(r$vb), sigma2 = num(r$sigma2), tau2 = num(r$tau2), rho = num(r$rho), gamma2 = num(r$gamma2), phi = num(r$phi),
   QE = num(r$QE), QEp = num(r$QEp), QM = num(r$QM), QMp = num(r$QMp), parms = r$parms, p = r$p, optbeta = r$optbeta,
   fit.stats = num(unlist(r$fit.stats)), print = capture.output(print(r)))
run <- function(expr) {
   w <- character(0)
   r <- withCallingHandlers(tryCatch(expr, error = function(e) list(error = conditionMessage(e))),
                            warning = function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
   if (!inherits(r, "rma")) return(list(error = r$error, warnings = w))
   c(grab(r), list(warnings = w))
}
dat <- dat.berkey1998
V <- vcalc(vi = 1, cluster = author, rvars = c(v1i, v2i), data = dat)
d2 <- dat.konstantopoulos2011
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))),
            berkey = list(yi = as.numeric(dat$yi), V = unname(as.matrix(V)), outcome = as.character(dat$outcome), trial = dat$trial),
            kon = list(yi = as.numeric(d2$yi), vi = as.numeric(d2$vi), district = d2$district, school = d2$school, year = d2$year))
cs <- list()
cs[["vccon-tau2"]]        <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, vccon = list(tau2 = c(1, 1))))
cs[["vccon-tau2-rho"]]    <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, vccon = list(tau2 = c(1, 1), rho = 1)))
cs[["vccon-tau2-ML"]]     <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "HCS", data = dat, method = "ML", vccon = list(tau2 = c(1, 1), rho = 1)))
cs[["vccon-sigma2"]]      <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, vccon = list(sigma2 = c(1, 1))))
cs[["vccon-sigma2-free"]] <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, vccon = list(sigma2 = c(1, 2))))
cs[["vccon-sigma2-fix"]]  <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, sigma2 = c(0.05, NA), vccon = list(sigma2 = c(1, 1))))
cs[["vccon-len"]]         <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, sigma2 = c(0.05, NA), vccon = list(sigma2 = c(1, 1, 1))))
cs[["vccon-diag"]]        <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "DIAG", data = dat, vccon = list(tau2 = c(1, 1))))
cs[["beta-fixed"]]        <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, beta = c(NA, 0.3)))
cs[["beta-fixed-ML"]]     <- run(rma.mv(yi, vi, mods = ~ I(year - 1990), random = ~ 1 | district/school, data = d2, method = "ML", beta = c(NA, 0.01)))
cs[["beta-fixed-uncentred"]] <- run(rma.mv(yi, vi, mods = ~ year, random = ~ 1 | district/school, data = d2, method = "ML", beta = c(NA, 0)))
cs[["beta-all-fixed"]]    <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, beta = 0.1))
cs[["beta-len"]]          <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, beta = c(0.1, 0.2)))
cs[["optbeta"]]           <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, optbeta = TRUE))
cs[["optbeta-ML"]]        <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, method = "ML", optbeta = TRUE))
cs[["optbeta-beta"]]      <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, optbeta = TRUE, beta = c(NA, 0.3)))
cs[["optbeta-weights"]]   <- run(rma.mv(yi, vi, W = 1/vi, random = ~ 1 | district/school, data = d2, optbeta = TRUE))
cs[["lambda2"]]           <- run(rma.mv(yi, V, mods = ~ outcome, random = ~ outcome | trial, struct = "UN", data = dat, lambda2 = 5))
cs[["lambda1"]]           <- run(rma.mv(yi, V, mods = ~ outcome, random = ~ outcome | trial, struct = "UN", data = dat, lambda1 = 2))
cs[["lambda12-noint"]]    <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "CS", data = dat, lambda1 = 1, lambda2 = 3, method = "ML"))
cs[["nearpd-UN"]]         <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(nearpd = TRUE)))
cs[["nearpd-multilevel"]] <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, control = list(nearpd = TRUE)))
cs[["nearpd-UN-ML-mods"]] <- run(rma.mv(yi, V, mods = ~ outcome, random = ~ outcome | trial, struct = "UN", data = dat, method = "ML", control = list(nearpd = TRUE)))
cs[["init-na"]]           <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, control = list(sigma2.init = c(0.1, NA))))
cs[["init-len-sigma2"]]   <- run(rma.mv(yi, vi, random = ~ 1 | district/school, data = d2, control = list(sigma2.init = c(0.1, 0.2, 0.3))))
cs[["init-len-tau2"]]     <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(tau2.init = c(0.1, 0.2, 0.3))))
cs[["init-len-rho"]]      <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(rho.init = c(0.1, 0.2))))
cs[["init-na-rho"]]       <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(rho.init = NA)))
cs[["init-ok"]]           <- run(rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = dat, control = list(tau2.init = c(0.1, 0.2), rho.init = 0.3)))
out$cases <- cs
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null"), file.path(here, "mv_options.json"))
cat("wrote", file.path(here, "mv_options.json"), "\n")
