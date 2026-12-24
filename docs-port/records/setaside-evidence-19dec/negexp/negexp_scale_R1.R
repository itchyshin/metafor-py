# E2b (19 Dec 2026): R1 evidence for the two wald-scale cases of plot_selmodel (sel/negexp/wald-scale, sel/negexp1/wald-scale), live R 5.3-4.  Same design as negexp_R1.R.
# The call of the comparison: res <- rma(yi, vi, data = dat.hackshaw1998); s <- selmodel(res, type = t) with t = "negexp", "negexp1"; plot(s, ci = "wald", scale = TRUE, n = 50).
# seed 0 = the stored call; seeds 1-20: a random relative 1e-12 change U(-1,1) of every non-integer input (yi, vi).
# Writes negexp-scale-R1.tsv (seed, case, key, i, value) with the three compared columns ys, ys.lb, ys.ub (50 points each).
# Usage: Rscript negexp_scale_R1.R   (from this folder; R with metafor 5.3-4 on its library path)
suppressMessages(library(metafor))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
options(width = 80, warn = 1, na.action = "na.omit")
pdf(NULL)
hk0 <- dat.hackshaw1998[, c("yi", "vi")]
rows <- list()
add <- function(seed, case, key, v, msg = "") {
  if (!length(v)) v <- NA_real_
  rows[[length(rows) + 1]] <<- data.frame(seed = seed, case = case, key = key, i = seq_along(v), value = sprintf("%.17g", v), msg = msg)
}
for (s in 0:20) {
  hk <- hk0
  if (s > 0) { set.seed(s); hk$yi <- hk$yi * (1 + 1e-12 * runif(nrow(hk), -1, 1)); hk$vi <- hk$vi * (1 + 1e-12 * runif(nrow(hk), -1, 1)) }
  res <- rma(yi, vi, data = hk)
  for (t in c("negexp", "negexp1")) {
    sel <- suppressWarnings(selmodel(res, type = t))
    case <- paste0("sel/", t, "/wald-scale")
    out <- tryCatch(suppressWarnings(plot(sel, ci = "wald", scale = TRUE, n = 50)), error = function(e) conditionMessage(e))
    if (is.character(out)) add(s, case, "ERROR", NA_real_, out) else for (k in c("ys", "ys.lb", "ys.ub")) add(s, case, k, as.vector(out[[k]]))
  }
  cat("seed", s, "done\n")
}
o <- do.call(rbind, rows)
write.table(o, "negexp-scale-R1.tsv", sep = "\t", quote = FALSE, row.names = FALSE, na = "NA")
cat("rows:", nrow(o), "seeds:", length(unique(o$seed)), "\n")
