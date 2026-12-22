# Live R (metafor 5.3-4) checks behind tests/test_glmm4_cmel_stops.py.
# R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript tests/make_glmm4_cmel_stops_oracle.R
suppressMessages(library(metafor)); options(na.action = "na.omit")
msg <- function(expr) tryCatch({ suppressWarnings(expr); "NO ERROR" }, error = function(e) conditionMessage(e))
# fuzz case c03712: CM.EL, ML, k = 2, intercept = FALSE.  R's nlminb meets an infinite objective at the start, takes a
# step to NaN parameters, and integrate() stops on the non-finite function value; rma.glmm() reports it as below.
cat("c03712:", msg(rma.glmm(ai = c(1, 9), bi = c(4, 41), ci = c(1, 0), di = c(4, 5), measure = "OR", model = "CM.EL",
                            method = "ML", mods = cbind(c(0, 1)), intercept = FALSE, add = 0.1, to = "none")), "\n")
