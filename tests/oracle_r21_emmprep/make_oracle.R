# Live R (metafor 5.3-4, emmeans 2.0.3): the reference grid that emmprep() returns for rma.mh and rma.peto fits.
# Run: R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R   (writes oracle.json beside this file)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(emmeans); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
T <- data.frame(ai = c(10, 5, 8, 12, 3, 9), bi = c(20, 30, 25, 18, 27, 21), ci = c(4, 9, 12, 7, 6, 11), di = c(26, 20, 22, 23, 24, 19))
fits <- list(mh = rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = T), peto = rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = T))
num <- function(x) lapply(as.vector(x), function(z) if (is.na(z)) "NA" else sprintf("%a", z))
out <- list(data = as.list(T))
for (nm in names(fits)) {
  g <- emmprep(fits[[nm]])
  s <- summary(emmeans(g, ~1))
  out[[nm]] <- list(bhat = num(g@bhat), bhat_names = as.list(names(g@bhat)), V_dim = as.list(dim(g@V)),
                    linfct = num(g@linfct), linfct_colnames = as.list(colnames(g@linfct)), levels_names = as.list(names(g@levels)),
                    df = num(g@dfargs$df), sigma = num(g@misc$sigma), tran = g@misc$tran,
                    emm_cols = as.list(names(s)), emm_estimate = num(s$emmean), emm_se = num(s$SE),
                    pooled_estimate = num(coef(fits[[nm]])), pooled_se = num(fits[[nm]]$se))
}
write(toJSON(out, auto_unbox = TRUE, digits = NA, pretty = TRUE), file.path(dirname(normalizePath(sub("--file=", "", grep("--file=", commandArgs(FALSE), value = TRUE)))), "oracle.json"))
