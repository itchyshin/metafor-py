# Reference values for tests/test_formula_gaps22.py: metafor 5.3-4, R on macOS arm64.
# Run: Rscript formula_gaps22.R > formula_gaps22_R.txt   (one line per formula: status, names, coefficients as hex doubles)
suppressMessages(library(metafor))
d <- read.csv("formula_gaps22_data.csv", stringsAsFactors = FALSE, check.names = FALSE)
d$b <- as.logical(d$b); d$g <- factor(d$g, levels = c("a", "b", "c", "u")); d$h <- factor(d$h)
d$droplevels <- factor(d$droplevels, levels = c("m", "n", "o", "pp"))
fs <- readLines("formula_gaps22_formulas.txt")
for (f in fs) {
  options(na.action = "na.omit")
  r <- tryCatch({
    fit <- suppressWarnings(rma(yi, vi, mods = as.formula(paste("~", f)), data = d, method = "REML"))
    paste("ok", paste(rownames(fit$beta), collapse = "|"), paste(sprintf("%a", fit$beta[, 1]), collapse = ";"))
  }, error = function(e) paste("err", conditionMessage(e)))
  cat(f, " ==> ", r, "\n", sep = "")
}
