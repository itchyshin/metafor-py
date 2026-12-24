# Oracle for tests/test_r21_methods13.py (R 4.6.0, metafor 5.3-4).  Run from this folder:
#   R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
err <- function(e) tryCatch({force(e); NA_character_}, error = function(c) conditionMessage(c))
dat <- escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg)
res <- rma(yi, vi, data = dat)
txt <- function(x) paste(capture.output(print(x)), collapse = "\n")
out <- list(
  err_num = err(metafor:::summary.rma(1)),
  err_list = err(metafor:::summary.rma(list(a = 1))),
  yi = as.vector(dat$yi), vi = as.vector(dat$vi),
  print_default = txt(metafor:::summary.rma(res)),
  print_d2 = txt(metafor:::summary.rma(res, digits = 2)),
  print_generic = txt(summary(res)))
write_json(out, "oracle.json", digits = NA, auto_unbox = TRUE)
