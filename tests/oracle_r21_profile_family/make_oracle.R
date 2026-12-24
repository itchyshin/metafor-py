# Oracle for tests/test_r21_profile_family.py (lane py-profile-family-13dec, 13 December 2026).
# Run from this folder:  R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
# Writes oracle.json: R's own quantiles used by profile() and confint() (hex, so the bits are exact), and, for the
# location-scale and selection-model fits whose base fit the port already reproduces, R's default profile grid.
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
hx <- function(x) sprintf("%a", x)
out <- list(
  R = R.version.string, metafor = as.character(packageVersion("metafor")),
  qnorm_0995 = hx(qnorm(0.995)),
  qnorm_upper = list(a0025 = hx(qnorm(0.025, lower.tail = FALSE)), a005 = hx(qnorm(0.05, lower.tail = FALSE)),
                     a0005 = hx(qnorm(0.005, lower.tail = FALSE)))
)
# selection model on dat.bcg (beta selection function): the base fit and the default profile grid of tau2
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, data = dat, method = "REML")
sel <- selmodel(res, type = "beta")
pr <- profile(sel, tau2 = 1, steps = 6, progbar = FALSE, plot = FALSE)
ci <- confint(sel, fixed = TRUE)
out$sel_beta <- list(tau2 = hx(sel$tau2), se_tau2 = hx(sel$se.tau2), grid = hx(pr$tau2),
                     beta = hx(c(sel$beta)), se = hx(sel$se), ci_fixed = hx(c(ci$fixed)))
writeLines(toJSON(out, auto_unbox = TRUE, pretty = TRUE), "oracle.json")
