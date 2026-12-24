# Records the values used by test_gaps_relevel_22dec.py from R metafor 5.3-4 (macOS arm64):
#   R_LIBS=<library with metafor 5.3-4> Rscript test_gaps_relevel_22dec_make.R
suppressMessages(library(metafor))
d <- data.frame(yi = c(0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0),
                vi = c(0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03))
d$g <- factor(rep(c("a", "b", "c", "d"), 3), levels = c("a", "b", "c", "d", "e"))
d$ch <- as.character(d$g)
d$og <- factor(d$ch, levels = c("a", "b", "c", "d"), ordered = TRUE)
fms <- c("droplevels(g)", "relevel(g, ref = 'c')", "relevel(g, 'c')", "relevel(g, ref = 3)", "relevel(g, ref = 'e')",
         "relevel(g, ref = 'z')", "relevel(g, ref = 9)", "relevel(ch, ref = 'c')", "relevel(og, ref = 'c')", "droplevels(ch)")
hx <- function(v) paste0("[", paste(sprintf("'%a'", v), collapse = ", "), "]")
py <- function(v) paste0("[", paste(sprintf("'%s'", v), collapse = ", "), "]")
for (fm in fms) {
  r <- tryCatch(suppressWarnings(rma(yi, vi, mods = as.formula(paste("~", fm)), data = d, method = "REML")),
                error = function(e) conditionMessage(e))
  q <- function(s) paste0("\"", gsub("\"", "\\\\\"", s), "\"")
  if (is.character(r)) cat(sprintf("    (%s, None, None, %s),\n", q(fm), q(r)))
  else cat(sprintf("    (%s, %s, %s, None),\n", q(fm), py(rownames(r$beta)), hx(r$beta[, 1])))
}
