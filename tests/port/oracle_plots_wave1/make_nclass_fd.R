# SPDX-License-Identifier: GPL-2.0-or-later
# R oracle for hist(breaks = "FD") (grDevices::nclass.FD) as used by plot(<vif>) and plot(<permutest>).
# Run from this folder:  Rscript make_nclass_fd.R     (writes nclass_fd.json; simulated values only)
set.seed(3)
L <- list(rnorm(120), round(rnorm(60), 1), c(rep(1, 50), 2, 3, 4.5), runif(1000)^3 * 1e4, c(rep(0, 30), 1e-3))
out <- list(x = L, nclass = sapply(L, nclass.FD),
            breaks = lapply(L, function(x) hist(x, breaks = "FD", plot = FALSE)$breaks),
            breaks_abbrev = hist(L[[1]], breaks = "Free", plot = FALSE)$breaks)
jsonlite::write_json(out, "nclass_fd.json", digits = NA, auto_unbox = TRUE)
