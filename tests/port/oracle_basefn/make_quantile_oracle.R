# SPDX-License-Identifier: GPL-2.0-or-later
# Oracle for tests/test_base_functions_r.py: R's quantile(type 7) on simulated vectors.
# Run from the repository root:  Rscript tests/port/oracle_basefn/make_quantile_oracle.R
# Block 1 uses the same seed and draws as Metafor.jl's test/port/oracle_basefn/make_oracle.R (120 vectors x 11
# probabilities = 1,320 cases).  Block 2 adds missing values and uses na.rm = TRUE (60 vectors x 11 = 660 cases).
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
set.seed(20261128)
p <- c(0, 0.025, 0.1, 0.25, 0.333, 0.5, 0.7, 0.75, 0.9, 0.975, 1)
con <- file("tests/port/oracle_basefn/quantile7.txt", "w")
writeLines(sprintf("# R %s; one case per line: block, n, x[1:n], quantile(x, p, names = FALSE[, na.rm = TRUE]) for p = %s; C99 hex floats, NA as NA",
                   getRversion(), paste(p, collapse = ",")), con)
for (r in 1:120) {
  n <- sample(c(1:60, 100), 1)
  x <- rnorm(n) * 10^runif(1, -3, 3)
  if (r %% 10 == 0) x <- round(x, 1)          # ties
  y <- x + rnorm(n)                           # drawn to keep the random stream identical to the Julia oracle
  q <- quantile(x, p, names = FALSE)
  writeLines(paste(c("1", sprintf("%a", c(n, x, q))), collapse = " "), con)
}
for (r in 1:60) {
  n <- sample(3:80, 1)
  x <- rnorm(n) * 10^runif(1, -3, 3)
  if (r %% 5 == 0) x <- round(x, 2)
  x[sample(n, sample(1:max(1, n %/% 4), 1))] <- NA
  q <- quantile(x, p, names = FALSE, na.rm = TRUE)
  xs <- ifelse(is.na(x), "NA", sprintf("%a", x))
  writeLines(paste(c("2", sprintf("%a", n), xs, sprintf("%a", q)), collapse = " "), con)
}
close(con)
