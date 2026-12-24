# cumul(<rma.uni fitted with subset>)$data in R (metafor 5.3-4): evidence for the intended difference of 21 Dec 2026.
# Run from this folder:  R_LIBS_SITE= R_LIBS=<lib with metafor 5.3-4> Rscript --vanilla run_cumul_subset.R
suppressMessages({library(metafor); library(jsonlite)}); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
dat <- data.frame(yi = c(0.3, 0.2, 0.1, 0.5, -0.2, 0.4), vi = c(0.1, 0.2, 0.3, 0.1, 0.2, 0.1), yr = c(5, 3, 6, 1, 2, 4),
                  g = letters[1:6], stringsAsFactors = FALSE)
res <- rma(yi, vi, data = dat, subset = c(FALSE, TRUE, TRUE, FALSE, TRUE, TRUE))
calls <- list(default = "cumul(res)", order = "cumul(res, order = yr)", decreasing = "cumul(res, order = yr, decreasing = TRUE)")
out <- list(version = as.character(packageVersion("metafor")), date = as.character(Sys.Date()), calls = calls, cases = list())
for (nm in names(calls)) { cu <- eval(parse(text = calls[[nm]]))
  out$cases[[nm]] <- list(slab = as.list(cu$slab), estimate = as.list(as.numeric(cu$estimate)), data = lapply(as.list(cu$data), as.list)) }
out$session <- capture.output(sessionInfo())
write_json(out, "out-r.json", auto_unbox = TRUE, digits = NA, pretty = TRUE)
