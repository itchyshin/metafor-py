# Records the values used by test_gaps_predict_na_22dec.py from R metafor 5.3-4 (macOS arm64):
#   R_LIBS=<library with metafor 5.3-4> Rscript test_gaps_predict_na_22dec_make.R
suppressMessages(library(metafor))
d <- data.frame(yi = c(0.2, -0.1, 0.35, 0.05, 0.4, -0.25, 0.15, 0.3, -0.05, 0.1, 0.45, 0.0),
                vi = c(0.04, 0.05, 0.03, 0.06, 0.04, 0.05, 0.03, 0.07, 0.04, 0.05, 0.06, 0.03),
                x  = c(1.5, 2.25, 3.0, 4.5, 5.25, 4.0, 6.0, 7.5, 8.25, 9.0, 10.5, 11.25))
f <- rma(yi, vi, mods = ~ x, data = d)
for (na in c("na.omit", "na.exclude", "na.pass", "na.fail")) {
  options(na.action = na)
  for (nm in list(NA_real_, c(1, NA, 3), c(NA, NA))) {
    q <- predict(f, newmods = nm)
    cat(sprintf("    (%s, %s, [%s]),\n", deparse(na), deparse(nm), paste(sprintf("'%a'", q$pred), collapse = ", ")))
  }
}
# note: after a formula error inside rma(), R leaves options(na.action = "na.pass") set for the rest of the session
