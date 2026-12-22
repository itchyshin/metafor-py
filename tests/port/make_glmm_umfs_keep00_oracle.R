# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/port/test_glmm_umfs_keep00_r.py: rma.glmm(model = "UM.FS", drop00 = FALSE) on tables where one to
# three studies have no events (or only events) in both groups, so that the study has no finite study effect.
# Run on macOS arm64 with R 4.6.0, metafor 5.3-4, lme4 2.0-1:
#   Rscript tests/port/make_glmm_umfs_keep00_oracle.R tests/port/data/glmm_umfs_keep00_r534.json
# The inputs are integer counts; the results are written as C99 hexadecimal doubles (sprintf "%a"), so the test reads
# exactly the doubles R computed.
suppressMessages({library(metafor); library(lme4); library(jsonlite)})
options(warn = 1)
D <- list()
add <- function(nm, d, a = list()) {
  D[[nm]] <<- list(d = d, a = a)
  D[[paste0(nm, "-rev")]] <<- list(d = lapply(d, rev), a = a)
}
OR <- function(ai, bi, ci, di, mods = NULL) c(list(measure = "OR", ai = ai, bi = bi, ci = ci, di = di), if (!is.null(mods)) list(mods = mods))
IRR <- function(x1i, x2i, t1i, t2i, mods = NULL) c(list(measure = "IRR", x1i = x1i, x2i = x2i, t1i = t1i, t2i = t2i), if (!is.null(mods)) list(mods = mods))
# measure OR: one study with only events, one without events, two and three such studies
add("or-k3-all-events", OR(c(9, 20, 4), c(57, 0, 29), c(21, 31, 13), c(24, 0, 23)))
add("or-k6-all-events", OR(c(9, 20, 4, 6, 4, 12), c(57, 0, 29, 51, 29, 37), c(21, 31, 13, 34, 25, 15), c(24, 0, 23, 45, 34, 31)))
add("or-k6-no-events", OR(c(9, 0, 4, 6, 4, 12), c(57, 20, 29, 51, 29, 37), c(21, 0, 13, 34, 25, 15), c(24, 31, 23, 45, 34, 31)))
add("or-k7-two", OR(c(11, 0, 5, 14, 0, 7, 22), c(60, 41, 33, 48, 25, 39, 51), c(19, 0, 12, 30, 0, 9, 17), c(52, 38, 30, 44, 27, 36, 60)))
add("or-k8-three-mixed", OR(c(11, 0, 5, 14, 30, 7, 22, 0), c(60, 41, 33, 48, 0, 39, 51, 18), c(19, 0, 12, 30, 26, 9, 17, 0), c(52, 38, 30, 44, 0, 36, 60, 22)))
add("or-k6-no-events-mod", OR(c(9, 0, 4, 6, 4, 12), c(57, 20, 29, 51, 29, 37), c(21, 0, 13, 34, 25, 15), c(24, 31, 23, 45, 34, 31), mods = c(1, 2, 3, 4, 5, 6)))
add("or-k7-two-t", OR(c(11, 0, 5, 14, 0, 7, 22), c(60, 41, 33, 48, 25, 39, 51), c(19, 0, 12, 30, 0, 9, 17), c(52, 38, 30, 44, 27, 36, 60)), list(test = "t"))
add("or-k7-two-nagq1", OR(c(11, 0, 5, 14, 0, 7, 22), c(60, 41, 33, 48, 25, 39, 51), c(19, 0, 12, 30, 0, 9, 17), c(52, 38, 30, 44, 27, 36, 60)), list(nAGQ = 1))
add("or-k7-two-fe", OR(c(11, 0, 5, 14, 0, 7, 22), c(60, 41, 33, 48, 25, 39, 51), c(19, 0, 12, 30, 0, 9, 17), c(52, 38, 30, 44, 27, 36, 60)), list(method = "FE"))
# heterogeneous tables (tau2 > 0)
add("or-k8-het-one", OR(c(30, 2, 0, 25, 3, 40, 6, 18), c(20, 48, 37, 30, 50, 12, 44, 30), c(10, 12, 0, 8, 20, 15, 22, 9), c(40, 38, 41, 45, 30, 35, 28, 42)))
# measure IRR
add("irr-k6-one", IRR(c(31, 23, 0, 33, 13, 28), c(26, 22, 0, 7, 45, 5), c(1818, 1195, 1976, 1196, 761, 1545), c(1145, 731, 1143, 375, 1575, 217)))
add("irr-k5-two-mod", IRR(c(31, 0, 0, 33, 13), c(26, 0, 0, 7, 45), c(1818, 1195, 1976, 1196, 761), c(1145, 731, 1143, 375, 1575), mods = c(1, 2, 3, 4, 5)))
add("irr-k7-three", IRR(c(12, 0, 30, 0, 8, 0, 21), c(15, 0, 22, 0, 19, 0, 9), c(900, 400, 1500, 650, 700, 320, 1100), c(1000, 380, 1300, 700, 820, 300, 640)))
add("irr-k6-one-t", IRR(c(31, 23, 0, 33, 13, 28), c(26, 22, 0, 7, 45, 5), c(1818, 1195, 1976, 1196, 761, 1545), c(1145, 731, 1143, 375, 1575, 217)), list(test = "t"))
add("irr-k6-one-fe", IRR(c(31, 23, 0, 33, 13, 28), c(26, 22, 0, 7, 45, 5), c(1818, 1195, 1976, 1196, 761, 1545), c(1145, 731, 1143, 375, 1575, 217)), list(method = "FE"))
hx <- function(x) sprintf("%a", x)
out <- list()
for (nm in names(D)) {
  d <- D[[nm]]; ws <- character()
  res <- withCallingHandlers(do.call(rma.glmm, c(d$d, d$a, list(model = "UM.FS", drop00 = FALSE))),
                             warning = function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  out[[nm]] <- list(d = d$d, a = d$a, k = res$k,
                    r = list(beta = hx(c(res$beta)), se = hx(c(res$se)), zval = hx(c(res$zval)), pval = hx(c(res$pval)),
                             ci.lb = hx(c(res$ci.lb)), ci.ub = hx(c(res$ci.ub)), tau2 = hx(res$tau2), QM = hx(res$QM), QMp = hx(res$QMp),
                             QE.Wld = hx(res$QE.Wld), QE.LRT = hx(res$QE.LRT), ll = hx(c(logLik(res)))),
                    se.dec = sprintf("%.10g", c(res$se)), warnings = ws)
}
out[["session"]] <- list(R = R.version.string, platform = R.version$platform, metafor = as.character(packageVersion("metafor")),
                         lme4 = as.character(packageVersion("lme4")), Matrix = as.character(packageVersion("Matrix")))
write_json(out, commandArgs(TRUE)[1], auto_unbox = FALSE, pretty = TRUE)
