# Records the values used by test_gaps_formula_22dec.py from R metafor 5.3-4 (macOS arm64):
#   R_LIBS=<library with metafor 5.3-4> Rscript test_gaps_formula_22dec_make.R
suppressMessages(library(metafor))
d <- data.frame(yi = c(0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0),
                vi = c(0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03),
                x  = c(1.5, 2.25, 3.0, 4.5, 5.25, NA, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25),
                z  = c(0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5))
fms <- c("x^2.5", "x^2L", "x^3", "1:x", "0:x", "x*1", "x*0", "1*x", "0*x", "x:1", "x + 1:z", "x + 0:z", "0 + 1:x",
         "1/x", "0/x", "x/1", "x %in% 1", "1 %in% x", "(x+1):z", "(x+0)^2", "x - 1:z", "(x-x)*z", "z*(x-x)", "x:1:z",
         "x + -z", "x - -z", "x + -1", "x - -1", "tanh(x)")
hx <- function(v) paste0("[", paste(sprintf("'%a'", v), collapse = ", "), "]")
py <- function(v) paste0("[", paste(sprintf("'%s'", v), collapse = ", "), "]")
q <- function(s) paste0("\"", gsub("\"", "\\\\\"", s), "\"")
for (fm in fms) {
  w <- character()
  r <- tryCatch(withCallingHandlers(rma(yi, vi, mods = as.formula(paste("~", fm)), data = d, method = "REML"),
                  warning = function(e) { w <<- c(w, conditionMessage(e)); invokeRestart("muffleWarning") }),
                error = function(e) conditionMessage(e))
  if (is.character(r)) cat(sprintf("    (%s, 'ERR', %s),\n", q(fm), q(r)))
  else cat(sprintf("    (%s, %s, %s, %s, %s, %s),\n", q(fm), py(rownames(r$beta)), hx(r$beta[, 1]), hx(r$se),
                   hx(as.numeric(logLik(r))), if (any(grepl("empty model matrix", w))) "True" else "False"))
}
