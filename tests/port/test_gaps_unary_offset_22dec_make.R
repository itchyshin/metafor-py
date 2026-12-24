# Records the values used by test_gaps_unary_offset_22dec.py from R metafor 5.3-4 (macOS arm64):
#   R_LIBS=<library with metafor 5.3-4> Rscript test_gaps_unary_offset_22dec_make.R
suppressMessages(library(metafor))
d <- data.frame(yi = c(0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0),
                vi = c(0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03),
                x  = c(1.5, 2.25, 3.0, 4.5, 5.25, NA, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25),
                z  = c(0.5, -1.0, 0.25, 2.0, -0.75, 1.5, 0.0, 1.25, -2.0, 0.75, 1.0, -0.5),
                o  = c(0.1, 0.2, 0.0, 0.3, -0.1, 0.2, 0.1, 0.0, 0.4, 0.1, 0.2, -0.2),
                on = c(0.1, 0.2, NA, 0.3, -0.1, 0.2, 0.1, 0.0, 0.4, 0.1, 0.2, -0.2),
                g  = rep(1:4, each = 3))
hx <- function(v) paste0("[", paste(sprintf("'%a'", v), collapse = ", "), "]")
q <- function(s) paste0("\"", gsub("\"", "\\\\\"", s), "\"")
one <- function(label, expr) {
  options(na.action = "na.omit"); w <- character()
  r <- tryCatch(withCallingHandlers(expr, warning = function(e) { w <<- c(w, conditionMessage(e)); invokeRestart("muffleWarning") }),
                error = function(e) conditionMessage(e))
  if (is.character(r)) cat(sprintf("    (%s, 'ERR', %s),\n", q(label), q(r)))
  else cat(sprintf("    (%s, %s, %d, %s),\n", q(label), hx(c(r$beta[, 1], r$alpha)), r$k,
                   if (any(grepl("empty model matrix", w))) "True" else "False"))
}
cat("# mods formulas (unary sign after an operator; offset() terms)\n")
fms <- c("z*-x", "x:-z", "z:+x", "z*+x", "x + z*-x", "x/-z", "x %in% -z", "-x:z", "x*-1", "x:-1", "z*-(x+1)",
         "x*- -z", "x*- - -1", "x - z*-x", "(x + z)*-x", "x:-z:z", "x*-z*z", "x*-(z-1)", "x*+-z", "x:-z + z",
         "offset(o)", "x + offset(o)", "offset(o) + x", "x*offset(o)", "x:offset(o)", "x + offset(o):z", "offset(on) + x",
         "offset(on)", "z + offset(on)", "x + offset(2*o)", "0 + offset(o)", "0 + x + offset(o)", "offset(o) - 1",
         "x + I(offset(o))", "x/offset(o)", "(x+offset(o))*z", "x - offset(o)", "x %in% offset(o)", "(x + offset(o))^2",
         "x + offset(nonexist)", "x + offset(1)", "x + offset(o,z)", "x + offset()")
for (fm in fms) one(fm, rma(yi, vi, mods = as.formula(paste("~", fm)), data = d, method = "REML"))
cat("# scale and rma.mv\n")
one("scale: offset(o)", rma(yi, vi, scale = ~ offset(o), data = d))
one("scale: z + offset(on)", rma(yi, vi, scale = ~ z + offset(on), data = d))
one("scale: z:offset(o) + z", rma(yi, vi, scale = ~ z:offset(o) + z, data = d))
one("scale: offset(nonexist) + z", rma(yi, vi, scale = ~ offset(nonexist) + z, data = d))
one("mv: z + offset(o)", rma.mv(yi, vi, mods = ~ z + offset(o), random = ~ 1 | g, data = d))
one("mv: offset(on) + z", rma.mv(yi, vi, mods = ~ offset(on) + z, random = ~ 1 | g, data = d))
one("mv: 0 + offset(o)", rma.mv(yi, vi, mods = ~ 0 + offset(o), random = ~ 1 | g, data = d))
one("mv: z*offset(o)", rma.mv(yi, vi, mods = ~ z*offset(o), random = ~ 1 | g, data = d))
one("mv: z + offset(nonexist)", rma.mv(yi, vi, mods = ~ z + offset(nonexist), random = ~ 1 | g, data = d))
