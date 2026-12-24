# negexp (17 Dec 2026): R1 evidence for the four pd cases of plot_selmodel (sel/negexp/{wald,boot-seed}, sel/negexp1/{wald,boot-seed}), live R 5.3-4.
# The call of the pd lane (py-plot-returns-dispatch-r2 run_r.R): res <- rma(yi, vi, data = dat.hackshaw1998); s <- selmodel(res, type = t) with t = "negexp", "negexp1";
#   wald:      sav(plot(s, ci = "wald", n = 50))
#   boot-seed: sav(plot(s, ci = TRUE, n = 50, reps = 200, seed = 20261205))
# seed 0 = the stored call; seeds 1-20: a random relative 1e-12 change U(-1,1) of every non-integer input (yi, vi), as e2_selconfint_R1.R.
# Writes negexp-R1.tsv (seed, case, key, i, value): the band the rule looks at (ys.ub for wald, ys.lb for boot-seed), 50 points, one row per seed and point.
# Usage: R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 OPENBLAS_NUM_THREADS=1 Rscript negexp_R1.R   (from this folder)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages(library(metafor))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 80, warn = 1, na.action = "na.omit")
pdf(NULL)
hk0 <- dat.hackshaw1998[, c("yi", "vi")]
KEY <- c(wald = "ys.ub", `boot-seed` = "ys.lb")
rows <- list()
add <- function(seed, case, key, v, msg = "") {
  if (!length(v)) v <- NA_real_
  rows[[length(rows) + 1]] <<- data.frame(seed = seed, case = case, key = key, i = seq_along(v), value = v, msg = msg)
}
for (s in 0:20) {
  hk <- hk0
  if (s > 0) { set.seed(s); hk$yi <- hk$yi * (1 + 1e-12 * runif(nrow(hk), -1, 1)); hk$vi <- hk$vi * (1 + 1e-12 * runif(nrow(hk), -1, 1)) }
  res <- rma(yi, vi, data = hk)
  for (t in c("negexp", "negexp1")) {
    sel <- suppressWarnings(selmodel(res, type = t))
    for (m in names(KEY)) {
      case <- paste0("sel/", t, "/", m)
      out <- tryCatch(suppressWarnings(if (m == "wald") plot(sel, ci = "wald", n = 50) else plot(sel, ci = TRUE, n = 50, reps = 200, seed = 20261205)),
                      error = function(e) conditionMessage(e))
      if (is.character(out)) add(s, case, "ERROR", NA_real_, out) else add(s, case, KEY[[m]], as.vector(out[[KEY[[m]]]]))
    }
  }
  cat("seed", s, "done\n")
}
o <- do.call(rbind, rows)
write.table(o, "negexp-R1.tsv", sep = "\t", quote = FALSE, row.names = FALSE, na = "NA")
cat("rows:", nrow(o), "seeds:", length(unique(o$seed)), "\n")
