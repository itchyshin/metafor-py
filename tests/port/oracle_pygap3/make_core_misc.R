# SPDX-License-Identifier: GPL-2.0-or-later
# R reference for small items of the core group: vif(sim=, seed=) run with parallel = "snow" (two processes) and
# serially, and print(influence(), infonly = TRUE).  metafor 5.3-4 (Viechtbauer).  Data: dat.bcg.
# Writes core_misc.json next to this script.   Run: Rscript make_core_misc.R   (from this directory)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 200)
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, mods = ~ ablat + year, data = dat)
vs <- vif(res, sim = 20, seed = 1234, progbar = FALSE)
vp <- vif(res, sim = 20, seed = 1234, progbar = FALSE, parallel = "snow", ncpus = 2)
vm <- vif(res, sim = 20, seed = 1234, progbar = FALSE, parallel = "multicore", ncpus = 2)
g <- function(v) list(vif = sapply(v$vif, function(z) z$vif), prop = v$prop, sim = if (is.null(v$sim)) NULL else unname(as.matrix(v$sim)))
err <- function(expr) tryCatch({ expr; "" }, error = function(e) conditionMessage(e))
r0 <- rma(yi, vi, data = dat)
inf0 <- influence(r0)
r1 <- rma(yi, vi, mods = ~ ablat, data = dat)
inf1 <- influence(r1)
dat2 <- dat; dat2$yi[4] <- dat2$yi[4] + 4
inf2 <- influence(rma(yi, vi, data = dat2))
# vif(sim=) for location-scale models (both parts), with and without reestimate, and for a fit given by matrices.
# Simulated data (k = 80, two correlated moderators that act on the mean and on the heterogeneity), so that the scale
# part is well identified; with dat.bcg (k = 13) the scale-part VIFs are dominated by the noise of the numerical Hessian.
set.seed(20261130)
k <- 80
x1 <- round(rnorm(k), 3)
x2 <- round(0.7 * x1 + sqrt(1 - 0.49) * rnorm(k), 3)
svi <- round(runif(k, 0.01, 0.05), 4)
syi <- round(0.2 + 0.3 * x1 - 0.2 * x2 + rnorm(k, 0, sqrt(svi + exp(-2 + 0.8 * x1 + 0.5 * x2))), 4)
sim <- data.frame(yi = syi, vi = svi, x1 = x1, x2 = x2)
ls1 <- rma(yi, vi, mods = ~ x1 + x2, scale = ~ x1 + x2, data = sim)
ls2 <- rma(sim$yi, sim$vi, mods = cbind(x1 = sim$x1, x2 = sim$x2), scale = cbind(x1 = sim$x1, x2 = sim$x2))
gl <- function(v) list(beta = g(v$beta), alpha = g(v$alpha), type_beta = attr(v$beta$sim, "type"), type_alpha = attr(v$alpha$sim, "type"),
                       print = capture.output(print(v)))
vls <- list(data = gl(vif(ls1, sim = 12, seed = 77, progbar = FALSE)),
            data_re = gl(vif(ls1, sim = 8, seed = 5, progbar = FALSE, reestimate = TRUE)),
            mat = gl(vif(ls2, sim = 12, seed = 77, progbar = FALSE)),
            att = { v <- vif(ls1, att = 2, sim = 10, seed = 9, progbar = FALSE); list(alpha = g(v$alpha), beta = g(v$beta)) },
            fit = list(alpha = as.numeric(ls1$alpha), se.alpha = ls1$se.alpha))
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor"))),
   data = list(yi = as.numeric(dat$yi), vi = as.numeric(dat$vi), ablat = dat$ablat, year = dat$year),
   vif = list(serial = g(vs), snow = g(vp), multicore = g(vm),
              err_parallel = err(vif(res, sim = 20, seed = 1, parallel = "fork")),
              err_ncpus = err(vif(res, sim = 20, seed = 1, parallel = "multicore", ncpus = 0))),
   vif_ls = vls, sim = as.list(sim),
   infl = list(int_all = capture.output(print(inf0)), int_infonly = capture.output(print(inf0, infonly = TRUE)),
               mods_infonly = capture.output(print(inf1, infonly = TRUE)), mods_infonly_d2 = capture.output(print(inf1, infonly = TRUE, digits = 2)),
               shifted_infonly = capture.output(print(inf2, infonly = TRUE)),
               is_infl = list(int = inf0$is.infl, mods = inf1$is.infl, shifted = inf2$is.infl)))
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null"), file.path(here, "core_misc.json"))
cat("wrote", file.path(here, "core_misc.json"), "\n")
