# R 5.3-4 oracle: anova(full, reduced, refit=TRUE) for location-scale models (REML fits, different fixed effects).
# Simulated data only.  Run: Rscript make_anova_ls_refit.R  (writes anova_ls_refit.json)
.libPaths(c("~/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor, lib.loc="~/metafor-work/Rlib-5.3-4"); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
set.seed(5)
k <- 30
d <- data.frame(yi = rnorm(k, .2, .4), vi = runif(k, .02, .1), x = rnorm(k), z = rnorm(k))
f <- rma(yi, vi, mods = ~ x, scale = ~ z, data = d, method = "REML")
r <- rma(yi, vi, mods = ~ 1, scale = ~ z, data = d, method = "REML")
a <- anova(f, r, refit = TRUE)
w <- NULL
a0 <- withCallingHandlers(anova(f, r), warning = function(c) { w <<- conditionMessage(c); invokeRestart("muffleWarning") })
out <- list(data = as.list(d),
  refit = list(LRT = a$LRT, pval = a$pval, parms_f = a$parms.f, parms_r = a$parms.r,
               fit_f = as.numeric(a$fit.stats.f), fit_r = as.numeric(a$fit.stats.r), method = a$method),
  norefit = list(LRT = a0$LRT, warn = w))
write(toJSON(out, auto_unbox = TRUE, digits = NA, na = "null"), "anova_ls_refit.json")
cat("ok\n")
