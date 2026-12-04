# Shared set-up for the R scripts: load metafor 5.3-4 and write results as JSON.
.libPaths(c(path.expand(file.path(Sys.getenv("METAFOR_WORK", "~/metafor-work"), "Rlib-5.3-4")), .libPaths()))
suppressMessages(library(metafor))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")

num <- function(x) if (is.null(x) || length(x) == 0) NA_real_ else as.numeric(x)

# the numbers every page compares, taken from a fitted rma.uni model
grab <- function(res) {
  out <- list(b = res$beta, se = res$se, stat = res$zval, pval = res$pval,
              ci_lb = res$ci.lb, ci_ub = res$ci.ub, tau2 = res$tau2,
              se_tau2 = res$se.tau2, I2 = res$I2, H2 = res$H2, QE = res$QE,
              QEp = res$QEp, QM = res$QM, QMp = res$QMp, R2 = res$R2, k = res$k)
  lapply(out, num)
}

save_json <- function(lst, file) {
  writeLines(jsonlite::toJSON(lst, auto_unbox = TRUE, digits = NA, na = "null",
                              pretty = TRUE), file)
}
