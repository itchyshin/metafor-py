# Live R (metafor 5.3-4) checks behind tests/test_glmm4_cmel_stops.py.
# R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript tests/make_glmm4_cmel_stops_oracle.R
suppressMessages(library(metafor)); options(na.action = "na.omit")
msg <- function(expr) tryCatch({ suppressWarnings(expr); "NO ERROR" }, error = function(e) conditionMessage(e))
# fuzz case c03712: CM.EL, ML, k = 2, intercept = FALSE.  R's nlminb meets an infinite objective at the start, takes a
# step to NaN parameters, and integrate() stops on the non-finite function value; rma.glmm() reports it as below.
cat("c03712:", msg(rma.glmm(ai = c(1, 9), bi = c(4, 41), ci = c(1, 0), di = c(4, 5), measure = "OR", model = "CM.EL",
                            method = "ML", mods = cbind(c(0, 1)), intercept = FALSE, add = 0.1, to = "none")), "\n")
# fuzz case c01851: all yi/vi are NA (x1i all 0, add = 0), so lm(yi ~ 0 + X.yi) inside rma.glmm() has no cases
cat("c01851:", msg(rma.glmm(x1i = rep(0, 11), x2i = c(4, 23, 5, 106, 116, 2, 0, 7, 2, 4, 1), t1i = c(1, 50, 50, 200, 5, 10, 10, 50, 10, 50, 5),
                            t2i = c(10, 50, 5, 200, 200, 5, 5, 10, 10, 10, 1), measure = "IRR", model = "CM.EL", method = "FE",
                            mods = cbind(rep(1, 11), rep(1, 11)), intercept = TRUE, add = 0, to = "all")), "\n")
