# SPDX-License-Identifier: GPL-2.0-or-later
# R 5.3-4 oracle for tests/port/test_integ_r534.py (integrator pass, 2026-11-28): subset= rules in every fitter,
# 1-based rma.mv ids, .chkviarg in the bias tests and conv.delta, selmodel labels after the ML refit, emmprep on
# rma.mv, regplot on rma.glmm, print(gosh()), print(fitstats()), bounded rma.ls warnings.  Simulated data only.
# Run from the repository root:  Rscript tests/port/oracle_integ/make_integ_r534.R
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages({library(metafor); library(jsonlite)})
set.seed(20261129)
k <- 10
n1i <- sample(40:120, k); n2i <- sample(40:120, k)
ai <- rbinom(k, n1i, 0.25); ci <- rbinom(k, n2i, 0.35)
bi <- n1i - ai; di <- n2i - ci
x  <- round(rnorm(k), 3)
cl <- rep(1:5, each = 2); es <- 1:k
dat <- escalc("OR", ai = ai, bi = bi, ci = ci, di = di, data = data.frame(ai, bi, ci, di, n1i, n2i, x, cl, es))
dat$yi <- as.numeric(dat$yi); dat$vi <- as.numeric(dat$vi); dat$sei <- sqrt(dat$vi)
dat$slab <- paste0("S", 1:k)
cap <- function(e) capture.output(e)
subsets <- list(s3 = c(1, 2, 3), s123 = c(1, 2, 3, 4, 5, 6), sneg1 = -1, sunsorted = c(7, 2, 9, 4, 1, 6), sneg24 = c(-2, -4))
fitout <- function(f) list(beta = as.vector(f$beta), se = as.vector(f$se), k = f$k, ids = as.vector(f$ids),
                           slab = as.character(f$slab), tau2 = if (is.null(f$tau2)) NULL else as.vector(f$tau2),
                           sigma2 = if (is.null(f$sigma2)) NULL else as.vector(f$sigma2))
out <- list(data = as.list(as.data.frame(dat)))
for (nm in names(subsets)) {
  s <- subsets[[nm]]
  e <- escalc("OR", ai = ai, bi = bi, ci = ci, di = di, data = dat, subset = s)
  r <- rma(yi, vi, data = dat, subset = s)
  m <- rma.mv(yi, vi, random = ~ 1 | cl/es, data = dat, subset = s)
  mh <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, subset = s)
  pt <- rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = dat, subset = s)
  g <- rma.glmm(measure = "PLO", xi = ai, ni = n1i, data = dat, subset = s, method = "EE")
  out$subset[[nm]] <- list(escalc = list(yi = as.vector(e$yi), vi = as.vector(e$vi), n = nrow(e)),
                           rma = c(fitout(r), list(print = cap(print(r)))), rma_mv = fitout(m),
                           rma_mh = c(fitout(mh), list(print = cap(print(mh)))), rma_peto = fitout(pt),
                           rma_glmm = fitout(g))
}
m0 <- rma.mv(yi, vi, random = ~ 1 | cl/es, data = dat)
m1 <- rma.mv(yi, vi, random = ~ 1 | cl/es, data = dat, subset = -1)
out$mv_ids <- list(ids0 = as.vector(m0$ids), slab0 = as.vector(m0$slab), ids1 = as.vector(m1$ids), slab1 = as.vector(m1$slab),
                   slab_null1 = m1$slab.null)
# .chkviarg (R warns once per session; the flag is reset before each call)
vw <- function(expr) {
  assign("runvicheck", TRUE, envir = metafor:::.metafor)
  w <- character(0)
  withCallingHandlers(expr, warning = function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
  w
}
out$vicheck <- list(regtest = vw(regtest(yi, sei, data = dat)), ranktest = vw(ranktest(yi, sei, data = dat)),
                    fsn = vw(fsn(yi, sei, data = dat)), tes = vw(tes(yi, sei, data = dat)),
                    hettest = vw(hettest(yi, sei, data = dat, boot = FALSE)),
                    conv_delta = vw(conv.delta(yi, sei, data = dat, transf = exp)),
                    regtest_ok = vw(regtest(yi, vi, data = dat)))
out$regtest_sei <- suppressWarnings({assign("runvicheck", TRUE, envir = metafor:::.metafor); regtest(yi, sei, data = dat)$zval})
# selmodel after the ML refit keeps the labels
r_s <- rma(yi, vi, data = dat, slab = slab)
s1 <- selmodel(r_s, type = "stepfun", steps = c(0.5, 1))
s2 <- selmodel(rma(yi, vi, data = dat, subset = -2, slab = slab), type = "stepfun", steps = c(0.5, 1))
s3 <- selmodel(rma(yi, vi, data = dat), type = "stepfun", steps = c(0.5, 1))
out$selmodel <- list(slab1 = as.vector(s1$slab), null1 = s1$slab.null, slab2 = as.vector(s2$slab), ids2 = as.vector(s2$ids),
                     slab3 = as.vector(s3$slab), null3 = s3$slab.null)
# emmprep on rma.mv
# (a plain data frame: with the escalc object itself, R's emmprep() fails in dat[x$not.na,,drop=FALSE])
dfm <- as.data.frame(dat); class(dfm) <- "data.frame"; dfm$grp <- ifelse(dfm$cl > 2, "hi", "lo")
mm <- rma.mv(yi, vi, mods = ~ grp, random = ~ 1 | cl/es, data = dfm)
em <- summary(emmeans::emmeans(emmprep(mm), "grp"))
out$emm <- list(grp = as.character(em$grp), emmean = em$emmean, SE = em$SE, lcl = em$asymp.LCL, ucl = em$asymp.UCL,
                verbose = cap(invisible(emmprep(mm, verbose = TRUE))))
# regplot on rma.glmm with a moderator
gm <- rma.glmm(measure = "PLO", xi = ai, ni = n1i, mods = ~ x, data = dat, method = "EE")
pdf(NULL); rp <- regplot(gm); dev.off()
out$regplot_glmm <- list(xi = rp$xi, yi = rp$yi, pred = attr(rp, "pred"), beta = as.vector(gm$beta))
# print(gosh()) (all 2^8 - 1 subsets of an 8-study fit, so no randomness)
r8 <- rma(yi, vi, data = dat, subset = 1:8)
out$gosh_print <- cap(print(gosh(r8, progbar = FALSE)))
# print(fitstats())
out$fitstats_print <- cap(print(fitstats(r_s)))
obj1 <- rma(yi, vi, data = dat, method = "ML"); obj2 <- rma(yi, vi, mods = ~ x, data = dat, method = "ML")
out$fitstats2_print <- cap(print(fitstats(obj1, obj2)))    # R names the columns after the arguments
# bounded rma.ls: R's warnings
lsw <- character(0)
fls <- withCallingHandlers(rma(yi, vi, mods = ~ x, scale = ~ x, data = dat, control = list(alpha.min = c(-3, -3), alpha.max = c(3, 0))),
                           warning = function(c) { lsw <<- c(lsw, conditionMessage(c)); invokeRestart("muffleWarning") })
# R's nlminb stops at an interior point here; R's own likelihood is higher at the bound (-3, 0) (see
# planning/overnight/POSSIBLE-R-ISSUES.md, INTEG-1), so the oracle also records logLik at that point
fat <- suppressWarnings(rma(yi, vi, mods = ~ x, scale = ~ x, data = dat, alpha = c(-3, 0)))
out$ls_bounded <- list(warnings = lsw, alpha = as.vector(fls$alpha), ll = as.numeric(logLik(fls)), ll_at_bound = as.numeric(logLik(fat)))
writeLines(toJSON(out, digits = NA, auto_unbox = TRUE, null = "null", na = "null"), "tests/port/oracle_integ/integ_r534.json")
