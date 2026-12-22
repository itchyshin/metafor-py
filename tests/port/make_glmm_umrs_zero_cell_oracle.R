# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/port/test_glmm_umrs_zero_cell_r.py: rma.glmm(measure = "OR", model = "UM.RS") on four 2x2 data
# sets with cells without events.  Run on macOS arm64 with R 4.6.0, metafor 5.3-4, lme4 2.0-1:
#   Rscript tests/port/make_glmm_umrs_zero_cell_oracle.R tests/port/data/glmm_umrs_zero_cell_r534.json
# The inputs are integer counts; the results are written as C99 hexadecimal doubles (sprintf "%a"), so the test reads
# exactly the doubles R computed.
suppressMessages({library(metafor); library(lme4); library(jsonlite)})
options(warn = 1)
D <- list()
add <- function(nm, ai, bi, ci, di, drop00 = TRUE) D[[nm]] <<- list(ai = ai, bi = bi, ci = ci, di = di, drop00 = drop00)
w <- dat.nielweise2007
add("dat.nielweise2007", w$ai, w$n1i - w$ai, w$ci, w$n2i - w$ci)
# dat.bcg with both groups of study 2 set to no events, double-zero study kept
w <- dat.bcg; a <- w$tpos; cc <- w$cpos; a[2] <- 0; cc[2] <- 0
add("bcg00-keep", a, w$tpos + w$tneg - a, cc, w$cpos + w$cneg - cc, FALSE)
# two simulated data sets (tables n01 and n36-keep00 of the review of 21 December 2026)
add("n01", c(29, 2, 3, 5, 1, 0, 8, 0, 34, 25, 0, 2, 7, 45), c(29, 78, 20, 126, 101, 23, 115, 15, 16, 78, 15, 117, 121, 89),
    c(23, 3, 15, 0, 7, 4, 5, 15, 32, 6, 3, 6, 3, 17), c(49, 74, 104, 35, 98, 125, 116, 69, 27, 60, 17, 123, 51, 48))
add("n36-keep00", c(2, 0, 8, 60, 4, 1, 0, 7, 15), c(17, 68, 120, 55, 84, 127, 34, 140, 93),
    c(2, 0, 3, 14, 3, 4, 0, 8, 20), c(127, 108, 44, 103, 145, 90, 24, 142, 106), FALSE)
hx <- function(x) sprintf("%a", x)
out <- list()
for (nm in names(D)) {
  d <- D[[nm]]; ws <- character()
  res <- withCallingHandlers(rma.glmm(measure = "OR", ai = d$ai, bi = d$bi, ci = d$ci, di = d$di, model = "UM.RS", drop00 = d$drop00),
                             warning = function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  out[[nm]] <- c(d, list(k = res$k, QE.Wld = hx(res$QE.Wld), QEp.Wld = hx(res$QEp.Wld), QE.LRT = hx(res$QE.LRT), beta = hx(c(res$beta)),
                         se = hx(c(res$se)), tau2 = hx(res$tau2), QE.Wld.dec = sprintf("%.10f", res$QE.Wld), warnings = ws))
}
out[["session"]] <- list(R = R.version.string, platform = R.version$platform, metafor = as.character(packageVersion("metafor")),
                         lme4 = as.character(packageVersion("lme4")), Matrix = as.character(packageVersion("Matrix")))
write_json(out, commandArgs(TRUE)[1], auto_unbox = TRUE, pretty = TRUE)
