# SPDX-License-Identifier: GPL-2.0-or-later
# R reference for control = list(hesspack = "pracma") (pracma::hessian in place of numDeriv::hessian) in
# location-scale models, selection models and rma.mv(cvvc = TRUE), and for hesspack = "calculus" when that package
# is not installed.  metafor 5.3-4 (Viechtbauer), pracma.  Data: dat.bcg, dat.berkey1998.
# Writes hesspack.json next to this script.   Run: Rscript make_hesspack.R   (from this directory)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
library(jsonlite)
stopifnot(as.character(packageVersion("metafor")) == "5.3.4", !requireNamespace("calculus", quietly = TRUE))
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))
num <- function(x) { x <- as.numeric(x); lapply(x, function(v) if (is.na(v)) "NA" else v) }
err <- function(expr) tryCatch({ expr; "" }, error = function(e) conditionMessage(e))
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
f <- function(x) sum(exp(x) * c(1, 2, 3)) + prod(x) + x[1]^2 * x[2]
out <- list(meta = list(R = R.version.string, metafor = as.character(packageVersion("metafor")), pracma = as.character(packageVersion("pracma"))),
   data = list(yi = as.numeric(dat$yi), vi = as.numeric(dat$vi), ablat = dat$ablat, year = dat$year),
   fun = list(H3 = num(pracma::hessian(f, c(0.3, -0.2, 0.7))), H3h = num(pracma::hessian(f, c(0.3, -0.2, 0.7), h = 1e-3)),
              H1 = num(pracma::hessian(function(x) exp(2 * x) + x^3, 0.4))))
ls1 <- rma(yi, vi, mods = ~ ablat, scale = ~ ablat, data = dat, control = list(hesspack = "pracma"))
ls2 <- rma(yi, vi, scale = ~ year, data = dat, method = "ML", control = list(hesspack = "pracma", hessianCtrl = list(h = 1e-3)))
ls3 <- rma(yi, vi, mods = ~ ablat, scale = ~ year, data = dat, optbeta = TRUE, control = list(hesspack = "pracma"))
gl <- function(r) list(alpha = num(r$alpha), se.alpha = num(r$se.alpha), va = num(r$va), QS = num(r$QS), se = num(r$se))
out$ls <- list(mods = gl(ls1), scale_h = gl(ls2), optbeta = gl(ls3),
               err_calculus = err(rma(yi, vi, scale = ~ year, data = dat, control = list(hesspack = "calculus"))),
               err_unknown = err(rma(yi, vi, scale = ~ year, data = dat, control = list(hesspack = "stats"))))
base <- rma(yi, vi, data = dat, method = "ML")
s1 <- selmodel(base, type = "beta", control = list(hesspack = "pracma"))
s2 <- selmodel(base, type = "stepfun", steps = c(0.5, 1), control = list(hesspack = "pracma", hessianCtrl = list(h = 1e-3)))
gs <- function(s) list(beta = num(s$beta), se = num(s$se), tau2 = num(s$tau2), se.tau2 = num(s$se.tau2), delta = num(s$delta), se.delta = num(s$se.delta), vb = num(s$vb))
s3 <- selmodel(base, type = "beta", control = list(optimizer = "Nelder-Mead", alpha = 1.2, gamma = 2.5, REPORT = 5, maxit = 2000))
out$sel <- list(beta = gs(s1), stepfun_h = gs(s2), nm_ctrl = gs(s3), err_calculus = err(selmodel(base, type = "beta", control = list(hesspack = "calculus"))))
db <- dat.berkey1998
V <- vcalc(vi = 1, cluster = author, rvars = c(v1i, v2i), data = db)
m1 <- rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = db, cvvc = TRUE, control = list(hesspack = "pracma"))
m2 <- rma.mv(yi, V, mods = ~ outcome - 1, random = ~ outcome | trial, struct = "UN", data = db, cvvc = "transf", control = list(hesspack = "pracma", hessianCtrl = list(h = 1e-3)))
out$berkey <- list(yi = as.numeric(db$yi), V = unname(as.matrix(V)), outcome = as.character(db$outcome), trial = db$trial)
out$mv <- list(varcor = list(vvc = num(m1$vvc), tau2 = num(m1$tau2), rho = num(m1$rho)), transf_h = list(vvc = num(m2$vvc)))
writeLines(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null"), file.path(here, "hesspack.json"))
cat("wrote", file.path(here, "hesspack.json"), "\n")
