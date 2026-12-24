# Oracle for tests/test_r21_asdf_family.py: what R's print.vcovmat and `[.vcovmat` give for a 1 x 1 vcovmat matrix.
# In R (metafor 5.3-4) vcov(res, type = "obs" / "fitted") of a k = 1 model is a bare number of class c("vcovmat", "numeric"): `out[not.na, not.na]` drops
# the dimensions, and then print() and `[` stop with R-internal errors ("argument of length 0", "incorrect number of dimensions"), a fault of R that the package does not copy.
# The package instead treats that bare number as the 1 x 1 matrix it should be; this script gives R's own result for that 1 x 1 matrix (the same code path
# that vcov(res, type = "resid") takes, which R handles without a fault).
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
res <- rma(yi = 0.12, vi = 0.04, method = "FE")
bare <- vcov(res, type = "obs")                    # R: bare number, class c("vcovmat", "numeric")
M <- matrix(as.numeric(bare), 1, 1); class(M) <- c("vcovmat", "matrix", "array")   # the matrix it should be (no dimnames, as after the drop)
Mn <- matrix(0.04, 1, 1, dimnames = list("S1", "S1")); class(Mn) <- c("vcovmat", "matrix", "array")
txt <- function(x, ...) paste(capture.output(print(x, ...)), collapse = "\n")
try_msg <- function(e) tryCatch({ e; NULL }, error = function(err) conditionMessage(err))
out <- list(
  bare = list(class = class(bare), value = as.numeric(bare),
              print_error = try_msg(print(bare)), cell_error = try_msg(bare[1, 1])),
  print_default = txt(M), print_digits2 = txt(M, digits = 2), print_named = txt(Mn),
  cell11 = unname(unclass(M[1, 1])), row1 = unname(unclass(M[1, ])), minus1 = list(dim = dim(M[-1, -1]), class = class(M[-1, -1]), print = txt(M[-1, -1])),
  col1_nodrop = list(dim = dim(M[, 1, drop = FALSE]), class = class(M[, 1, drop = FALSE]), value = as.numeric(M[, 1, drop = FALSE])),
  block12_err = try_msg(M[1:2, 1:2]),
  named_cell = unname(unclass(Mn["S1", "S1"])), named_col_nodrop = list(dimnames = dimnames(Mn[, "S1", drop = FALSE]), class = class(Mn[, "S1", drop = FALSE])))
write(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null"), "/Users/z3437171/metafor-work/metafor-py-m2/tests/oracle_r21_asdf_family/vcovmat_1x1.json")
cat(toJSON(out, auto_unbox = TRUE, digits = NA, null = "null", pretty = TRUE))
