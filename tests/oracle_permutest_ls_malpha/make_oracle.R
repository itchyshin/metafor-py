# Oracle for tests/test_permutest_ls_malpha.py: permutest() of rma.ls fits in R (metafor 5.3-4, R 4.6.0, macOS arm64), the fields
# m.alpha and ddf.alpha of the result, the p-values and the printed text (width 80).
# Run from this directory:  R_LIBS_SITE= R_LIBS=<library with metafor 5.3-4> Rscript make_oracle.R   (writes oracle.json)
suppressMessages(library(metafor)); library(jsonlite)
options(width = 80)
bcg <- read.csv("../oracle_rmals_s1/bcg.csv", quote = "", stringsAsFactors = FALSE)
cfgs <- list(
  list(id = "z_default",  fit = quote(rma(yi, vi, mods = ~ablatc, scale = ~ablatc, data = bcg)), perm = list(iter = 20)),
  list(id = "knha",       fit = quote(rma(yi, vi, mods = ~ablatc, scale = ~ablatc, data = bcg, test = "knha")), perm = list(iter = 20)),
  list(id = "two_att2",   fit = quote(rma(yi, vi, mods = ~ablatc + alloc, scale = ~ablatc + alloc, data = bcg)), perm = list(iter = 20, att = 2)),
  list(id = "two_default", fit = quote(rma(yi, vi, mods = ~ablatc + alloc, scale = ~ablatc + alloc, data = bcg)), perm = list(iter = 20)),
  list(id = "t_att23",    fit = quote(rma(yi, vi, mods = ~ablatc + alloc, scale = ~ablatc + alloc, data = bcg, test = "t")), perm = list(iter = 20, att = 2:3)))
out <- list()
for (cf in cfgs) {
  fit <- eval(cf$fit)
  set.seed(1234)
  pm <- do.call(permutest, c(list(fit), cf$perm))
  out[[cf$id]] <- list(m_alpha = pm$m.alpha, ddf_alpha = pm$ddf.alpha, att = pm$att, QSdf = pm$QSdf, QSp = pm$QSp, QMp = pm$QMp,
                       pval = pm$pval, pval_alpha = pm$pval.alpha, fit_m_alpha = fit$m.alpha, fit_ddf_alpha = fit$ddf.alpha,
                       print = capture.output(print(pm)))
  cat(sprintf("%-12s m.alpha %d ddf.alpha %s\n", cf$id, pm$m.alpha, format(pm$ddf.alpha)))
}
writeLines(toJSON(out, digits = I(17), auto_unbox = FALSE, na = "string", pretty = TRUE), "oracle.json")
