# E2 (17 Dec 2026), owner ruling of 17 December 2026 (rule R2, R fault, not copied): live R 5.3-4 rows for emmprep() of an rma.mh and an rma.peto fit (case ids emm/slots/e_mh, emm/slots/e_peto)
# and for reporter() of a model whose yi are all equal (rep/edge/const-yi/file).  Writes e2-r2-live-R.tsv (case, item, value).  No port code.
# Run: R_LIBS_SITE= R_LIBS=<Rlib-5.3-4> Rscript e2_r2_live_R.R  (from this folder; reads design-oe.json, a copy of the data design of the options and emm lane)
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite); library(emmeans)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
des <- fromJSON("design-oe.json", simplifyVector = FALSE)
fr <- function(nm) as.data.frame(lapply(des$data[[nm]], function(v) { v <- unlist(lapply(v, function(z) if (is.null(z)) NA else z)); v }), stringsAsFactors = FALSE)
rows <- list(); add <- function(case, item, value) rows[[length(rows) + 1]] <<- data.frame(case = case, item = item, value = paste(value, collapse = " "), stringsAsFactors = FALSE)
T <- fr("T")
for (k in c("mh", "peto")) {
  fit <- if (k == "mh") rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = T) else rma.peto(ai = ai, bi = bi, ci = ci, di = di, data = T)
  cid <- paste0("emm/slots/e_", k)
  g <- emmprep(fit)
  add(cid, "class of the fit", class(fit)[1])
  add(cid, "coef(fit)", format(coef(fit), digits = 17))
  add(cid, "length of emmprep(fit)@bhat", length(g@bhat))
  add(cid, "emmprep(fit)@bhat", ifelse(is.na(g@bhat), "NA", format(g@bhat, digits = 17)))
  add(cid, "length of emmprep(fit)@bhat names", length(names(g@bhat)))
  add(cid, "dim of emmprep(fit)@V", dim(g@V))
}
for (nm in c("RCONSTY", "RZEROV")) {
  d <- fr(nm); fit <- rma(yi, vi, data = d)
  cid <- if (nm == "RCONSTY") "rep/edge/const-yi/file" else "rep/edge/zero-vi/file"
  add(cid, "QE", format(fit$QE, digits = 17)); add(cid, "I2", format(fit$I2, digits = 17)); add(cid, "H2", format(fit$H2, digits = 17)); add(cid, "tau2", format(fit$tau2, digits = 17))
  tmp <- tempfile(); dir.create(tmp)
  e <- tryCatch(reporter(fit, dir = tmp, filename = "rep", open = FALSE, format = "html_document"), error = function(e) e)
  add(cid, "reporter() result", if (inherits(e, "error")) "error" else "no error")
  add(cid, "reporter() error message", if (inherits(e, "error")) conditionMessage(e) else "")
  add(cid, "reporter() error call", if (inherits(e, "error")) paste(deparse(conditionCall(e))[1], collapse = " ") else "")
}
meta <- data.frame(case = "meta", item = c("R", "metafor", "emmeans"), value = c(R.version.string, as.character(packageVersion("metafor")), as.character(packageVersion("emmeans"))), stringsAsFactors = FALSE)
out <- do.call(rbind, c(list(meta), rows)); write.table(out, "e2-r2-live-R.tsv", sep = "\t", quote = FALSE, row.names = FALSE)
cat(nrow(out), "rows\n")
