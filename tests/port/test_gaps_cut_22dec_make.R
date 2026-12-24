# Records the values used by test_gaps_cut_22dec.py from R metafor 5.3-4 (macOS arm64):
#   R_LIBS=<library with metafor 5.3-4> Rscript test_gaps_cut_22dec_make.R
suppressMessages(library(metafor))
d <- data.frame(yi = c(0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0),
                vi = c(0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03),
                x  = c(1.5, 2.25, 3.0, 4.5, 5.25, NA, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25),
                z  = c(0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5))
fms <- c("cut(x, c(0, 5, 10, 15))", "cut(x, breaks = c(0, 5, 10, 15))", "cut(x, c(0, 5, 10, 15), right = FALSE)", "cut(x, c(1.5, 5, 10, 11.25))", "cut(x, c(1.5, 5, 10, 11.25), include.lowest = TRUE)", "cut(x, c(1.5, 5, 10, 11.25), right = FALSE, include.lowest = TRUE)", "cut(x, c(1.5, 5, 10, 11.25), right = FALSE)", "cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"))", "cut(x, c(0, 5, 10, 15), labels = FALSE)", "cut(x, c(0, 5, 10, 15), labels = c(\"lo\", \"mid\", \"hi\"), ordered_result = TRUE)", "cut(x, c(-Inf, 5, Inf))", "cut(x, c(-Inf, 2.5, 5, Inf), right = FALSE)", "cut(x, c(0, 1234.5678, 20000))", "cut(x, c(0, 5.123456, 10.123457, 15))", "cut(x, c(0, 5.1234, 5.1236, 15), dig.lab = 4)", "cut(x, c(0, 5.1234, 5.1236, 15))", "cut(x, c(0, 1e5, 1e6))", "cut(x, c(0, 0.0001, 100))", "cut(x, c(-5, 0, 5, 10, 15))", "cut(x, c(15, 10, 5, 0))", "cut(x, c(0, 5, 5, 15))", "cut(x, c(0, 5))", "cut(x, 3)", "cut(z, c(-2, -0.5, 0, 0.5, 2))", "cut(z, c(-2, -0.5, 0, 0.5, 2), include.lowest = TRUE)", "cut(z, c(-2, 0, 2), dig.lab = 1)", "cut(x, c(0, 5, 10, 15)) + z", "cut(x, c(0, 5, 10, 15)):z", "cut(x, c(0, 5, 10, 15))*z", "0 + cut(x, c(0, 5, 10, 15))", "cut(x, c(0, 5, 10, 15), labels = c(\"a\", \"a\", \"b\"))", "cut(x, c(0, 5, 10, 15), labels = c(\"a\", \"b\"))", "cut(x + 1, c(0, 5, 10, 15))", "cut(x, c(0, 5, 10, 15), right = F)", "cut(x, c(0, 5, 10, 15), TRUE)", "cut(x, c(0, 100, 200))", "cut(x, c(0, 3, 6, 9, 12))", "cut(x, c(0, 12.5, 1e10))", "cut(x, c(0, 5, 10, 1e15))", "cut(x, c(0, 5, 10, 123456789))", "cut(x, c(0, 5, 10, 15), dig.lab = 2)", "cut(x, c(0, 5, 10, 15), dig.lab = 15)", "cut(x, c(0, 0.1+0.2, 10, 15), dig.lab = 17)", "cut(x, breaks = c(0, 5, 10, 15), labels = NULL)", "cut(x, c(0, 5, 10, 15), TRUE, TRUE)", "cut(x, c(0, 5, 10, NA))", "cut(x, c(0, 5, 10, 15), ordered_result = TRUE)")
hx <- function(v) paste0("[", paste(sprintf("'%a'", v), collapse = ", "), "]")
py <- function(v) paste0("[", paste(encodeString(v, quote = "\""), collapse = ", "), "]")
q <- function(s) encodeString(s, quote = "\"")
for (fm in fms) {
  options(na.action = "na.omit")
  r <- tryCatch(rma(yi, vi, mods = as.formula(paste("~", fm)), data = d, method = "REML"), error = function(e) conditionMessage(e))
  if (is.character(r)) cat(sprintf("    (%s, 'ERR', %s),\n", q(fm), q(r)))
  else cat(sprintf("    (%s, %s, %s, %d),\n", q(fm), py(rownames(r$beta)), hx(r$beta[, 1]), r$k))
}
