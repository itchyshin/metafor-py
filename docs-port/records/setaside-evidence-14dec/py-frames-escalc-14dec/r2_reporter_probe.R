# R2 evidence for reporter(): where R's own code stops on constant yi and on a zero sampling variance (R 4.6.0, metafor 5.3-4)
suppressMessages(library(metafor))
constY <- data.frame(yi = rep(0.25, 10), vi = c(0.04, 0.025, 0.06, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036))
zeroV  <- data.frame(yi = c(0.12, -0.31, 0.45, 0.08, 0.27, -0.05, 0.62, 0.19, 0.33, 0.41),
                     vi = c(0.04, 0.025, 0.0, 0.015, 0.032, 0.048, 0.071, 0.02, 0.055, 0.036))
for (nm in c("constY", "zeroV")) {
  dat <- get(nm); res <- rma(yi, vi, data = dat)
  cat("\n=====", nm, "\nrma fit: tau2 =", res$tau2, " I2 =", res$I2, " H2 =", res$H2, " QE =", res$QE, " QEp =", res$QEp, "\n")
  d <- file.path(tempdir(), nm); dir.create(d)
  tb <- NULL; cc <- NA
  r <- tryCatch(withCallingHandlers(reporter(res, dir = d, filename = "rep", open = FALSE, verbose = FALSE),
        error = function(e) {tb <<- sapply(sys.calls(), function(z) paste(deparse(z, nlines = 1)[1], collapse = "")); cc <<- paste(deparse(conditionCall(e)), collapse = " ")}),
        error = function(e) conditionMessage(e))
  cat("reporter() result:", if (is.character(r)) r else "no error", "\n")
  cat("the failing call (conditionCall):", cc, "\n")
  if (!is.null(tb)) cat("innermost calls:\n", paste(tail(tb, 6), collapse = "\n"), "\n")
  fl <- list.files(d, pattern = "rmd$", full.names = TRUE); cat("rmd on disk:", basename(fl), " bytes:", if (length(fl)) file.size(fl) else NA, "\n")
}
