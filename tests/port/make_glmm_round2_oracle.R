# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/port/test_glmm_round2_r.py: rma.glmm() on degenerate tables (no events in a whole arm, identical
# studies, k = 1, studies without any observation), where R stops, warns or returns a fit with missing statistics.
# Run on macOS arm64 with R 4.6.0, metafor 5.3-4, lme4 2.0-1:
#   Rscript tests/port/make_glmm_round2_oracle.R tests/port/data/glmm_round2_cases.json tests/port/data/glmm_round2_r534.json
# The inputs are integer counts; the results are written as C99 hexadecimal doubles (sprintf "%a"; NA, Inf and -Inf
# as such), so the test reads exactly the doubles R computed.
suppressMessages({library(metafor); library(lme4); library(jsonlite)})
options(warn = 1)
a <- commandArgs(TRUE)
C <- fromJSON(a[1], simplifyVector = FALSE)
hx <- function(x) { x <- as.numeric(x); ifelse(is.na(x), "NA", ifelse(is.infinite(x), ifelse(x > 0, "Inf", "-Inf"), sprintf("%a", x))) }
out <- list()
for (cs in C) {
  d <- lapply(cs$d, unlist); args <- c(d, cs$a)
  if (!is.null(cs$mods)) args$mods <- cbind(unlist(cs$mods))
  ws <- character()
  res <- withCallingHandlers(tryCatch(do.call(rma.glmm, args), error = function(e) conditionMessage(e)),
                             warning = function(w) { ws <<- c(ws, conditionMessage(w)); invokeRestart("muffleWarning") })
  if (is.character(res)) {
    out[[cs$id]] <- list(error = res, warnings = ws)
  } else {
    fs <- fitstats(res)
    out[[cs$id]] <- list(r = list(beta = hx(c(res$beta)), se = hx(c(res$se)), tau2 = hx(res$tau2), sigma2 = hx(res$sigma2),
                                  QE.Wld = hx(res$QE.Wld), QEp.Wld = hx(res$QEp.Wld), QE.LRT = hx(res$QE.LRT), QEp.LRT = hx(res$QEp.LRT),
                                  I2 = hx(res$I2), H2 = hx(res$H2), ll = hx(fs[1, 1]), dev = hx(fs[2, 1])),
                         QE.df = res$QE.df, warnings = ws)
  }
}
out[["session"]] <- list(R = R.version.string, platform = R.version$platform, metafor = as.character(packageVersion("metafor")),
                         lme4 = as.character(packageVersion("lme4")), Matrix = as.character(packageVersion("Matrix")))
write_json(out, a[2], auto_unbox = FALSE, pretty = TRUE)
