# Oracle for the class dispatch of the R-named generics (lane Py-B; metafor 5.3-4, GPL-2.0-or-later,
# W. Viechtbauer).  Simulated data only.  Run:
#   Rscript make_pyb_dispatch.R   (writes pyb_dispatch.json beside this script)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages({ library(metafor); library(jsonlite) })
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")

args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))

set.seed(20261128)
k <- 30
dat <- data.frame(study = rep(1:10, each = 3), es = 1:k)
dat$x1 <- round(rnorm(k), 3)
dat$vi <- round(runif(k, 0.02, 0.15), 5)
dat$yi <- round(0.2 + 0.1 * dat$x1 + rnorm(10, 0, 0.3)[dat$study] + rnorm(k, 0, 0.15) + rnorm(k, 0, sqrt(dat$vi)), 4)
dat$xi <- rbinom(k, 50, 0.3)
dat$ni <- rep(50L, k)

cap <- function(expr) paste(capture.output(print(expr)), collapse = "\n")
err <- function(expr) tryCatch({ force(expr); NA_character_ }, error = function(e) conditionMessage(e))
num <- function(v) unname(as.numeric(v))
mat <- function(m) unname(as.matrix(m))

uni <- rma(yi, vi, mods = ~ x1, data = dat)
mv  <- rma.mv(yi, vi, mods = ~ x1, random = ~ 1 | study/es, data = dat)
rmv <- robust(mv, cluster = study)
sel <- selmodel(rma(yi, vi, data = dat), type = "stepfun", steps = 0.05)
gl  <- rma.glmm(measure = "PLO", xi = xi, ni = ni, data = dat)

out <- list(data = dat)

## P0: confint() on a selection model (profile CIs for tau^2 and delta)
ci_sel <- confint(sel)
out$confint_sel <- list(tau2 = num(ci_sel[[1]]$random[1, ]), delta = num(ci_sel[[2]]$random[1, ]),
                        text = cap(ci_sel))
out$coef_sel <- list(beta = num(coef(sel)$beta), delta = num(coef(sel)$delta), delta_names = names(coef(sel)$delta))
out$vcov_sel_delta <- mat(vcov(sel, type = "delta"))

## P0: predict() on rma.mv with transf / digits / vcov
p1 <- predict(mv, transf = exp)
out$pred_mv_exp <- list(pred = num(p1$pred), se = num(p1$se), ci.lb = num(p1$ci.lb), ci.ub = num(p1$ci.ub),
                        pi.lb = num(p1$pi.lb), pi.ub = num(p1$pi.ub), text = cap(p1))
p2 <- predict(mv, newmods = c(-1, 0, 1), transf = exp, digits = 3)
out$pred_mv_new <- list(pred = num(p2$pred), ci.lb = num(p2$ci.lb), ci.ub = num(p2$ci.ub),
                        pi.lb = num(p2$pi.lb), pi.ub = num(p2$pi.ub), text = cap(p2))
p3 <- predict(mv, newmods = c(-1, 1), vcov = TRUE)
out$pred_mv_vcov <- list(pred = num(p3$pred$pred), vcov = mat(p3$vcov))
out$pred_mv_int_err <- err(predict(mv, newmods = 0, transf = transf.exp.int))   # R sets no default targs for rma.mv
p4 <- predict(mv, newmods = 0, transf = transf.exp.int, targs = list(tau2 = sum(mv$sigma2)))
out$pred_mv_int <- list(pred = num(p4$pred), names = names(p4))

## generics on rma.mv and robust rma.mv fits
out$mv <- list(coef = num(coef(mv)), coef_names = names(coef(mv)), vcov = mat(vcov(mv)),
               vcov_fitted = mat(vcov(mv, type = "fitted")), vcov_resid = mat(vcov(mv, type = "resid")),
               resid = num(residuals(mv)), resid_pearson = num(residuals(mv, type = "pearson")),
               weights = num(weights(mv)), ranef_study = num(ranef(mv)$study$intrcpt),
               anova_QM = anova(mv, btt = 2)$QM, anova_QMp = anova(mv, btt = 2)$QMp,
               confint_sigma2_1 = num(confint(mv, sigma2 = 1)$random[1, ]),
               logLik = as.numeric(logLik(mv)), AIC = AIC(mv), nobs = nobs(mv), model_matrix = mat(model.matrix(mv)))
out$rmv <- list(coef = num(coef(rmv)), vcov = mat(vcov(rmv)), se = num(rmv$se), anova_QM = anova(rmv, btt = 2)$QM,
                anova_QMp = anova(rmv, btt = 2)$QMp, weights = num(weights(rmv)),
                vcov_resid_err = err(vcov(rmv, type = "resid")), rstudent_err = err(rstudent(rmv)),
                blup_err = err(blup(rmv)))

## generics on rma.glmm fits
fs <- fitstats(gl)
pg <- predict(gl, transf = transf.ilogit)
out$glmm <- list(coef = num(coef(gl)), vcov = mat(vcov(gl)), fitted = num(fitted(gl)), resid = num(residuals(gl)),
                 pred = num(pg$pred), pred_ci.lb = num(pg$ci.lb), pred_pi.ub = num(pg$pi.ub),
                 logLik = as.numeric(logLik(gl)), deviance = deviance(gl), AIC = AIC(gl), BIC = BIC(gl),
                 nobs = nobs(gl), df.residual = df.residual(gl), fitstats = num(fs[, 1]),
                 weights_err = err(weights(gl)), confint_err = err(confint(gl)), ranef_err = err(ranef(gl)))
out$sel_err <- list(weights = err(weights(sel)), ranef = err(ranef(sel)), rstudent = err(rstudent(sel)))

## matreg generics (correlation-matrix route with n: test = "t"; V route: test = "z")
set.seed(4)
Xs <- matrix(rnorm(200 * 3), ncol = 3); Xs[, 1] <- Xs[, 1] + 0.5 * Xs[, 2] - 0.3 * Xs[, 3]
Rm <- cor(Xs); dimnames(Rm) <- list(c("y", "a", "b"), c("y", "a", "b"))
mt <- matreg(y = 1, x = 2:3, R = Rm, n = 200)
Vm <- diag(c(0.004, 0.005, 0.006))
mz <- matreg(y = 1, x = 2:3, R = Rm, V = Vm)
pm <- predict(mt, newmods = c(0.5, -0.5))
out$matreg <- list(R = mat(Rm), V = mat(Vm), coef = num(coef(mt)), coef_names = names(coef(mt)), vcov = mat(vcov(mt)),
                   confint = mat(confint(mt)$tab), pred = num(pm$pred), pred_ci.lb = num(pm$ci.lb),
                   logLik = as.numeric(logLik(mt)), logLik_reml = as.numeric(logLik(mt, REML = TRUE)),
                   AIC = AIC(mt), BIC = BIC(mt), sigma = sigma(mt), sigma_ml = sigma(mt, REML = FALSE),
                   z_coef = num(coef(mz)), z_confint = mat(confint(mz)$tab))

## update() and formula() on a model fitted the usual way
u2 <- update(uni, mods = ~ 1)
u3 <- update(uni, ~ . - x1)
out$update <- list(beta_u2 = num(coef(u2)), tau2_u2 = u2$tau2, beta_u3 = num(coef(u3)), formula = deparse(formula(uni)),
                   method_ml = num(coef(update(uni, method = "ML"))))

## profile() on a selection model and permutest() on a location-scale model
ps <- profile(sel, delta = 2, steps = 5, plot = FALSE, progbar = FALSE)
out$profile_sel <- list(delta = num(ps$delta), ll = num(ps$ll))
dls <- dat[19:24, ]   # rows with no failed refit among the 720 permutations in R
ls6 <- rma(yi, vi, scale = ~ x1, data = dls)
pls <- permutest(ls6, exact = TRUE, progbar = FALSE)
out$permutest_ls <- list(pval = num(pls$pval), pval_alpha = num(pls$pval.alpha))

writeLines(toJSON(out, digits = NA, auto_unbox = TRUE, na = "null", matrix = "rowmajor"),
           file.path(here, "pyb_dispatch.json"))
cat("wrote", file.path(here, "pyb_dispatch.json"), "\n")
