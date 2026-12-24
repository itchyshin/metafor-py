# E2 (17 Dec 2026): R1 evidence for the argsweep rows confint.rma.uni.selmodel/sel/*: R 5.3-4, the call of the row:
#   sel <- selmodel(rma(yi, vi, data = dat, method = "ML"), type = "beta"); confint(sel, delta = 1)     (spec of the argument sweep)
# seed 0 = the stored call; seeds 1-20: a random relative 1e-12 change U(-1,1) of every non-integer input (yi, vi).  Writes e2-selconfint-R1.tsv (one row per seed and element).
.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor); library(jsonlite)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
dat0 <- fromJSON("data.json", simplifyVector = TRUE)$bcg
rows <- list()
for (s in 0:20) {
  dat <- dat0
  if (s > 0) { set.seed(s); dat$yi <- dat$yi * (1 + 1e-12 * runif(length(dat$yi), -1, 1)); dat$vi <- dat$vi * (1 + 1e-12 * runif(length(dat$vi), -1, 1)) }
  res <- tryCatch({
    resml <- rma(yi, vi, data = dat, slab = slab, method = "ML")
    sel <- selmodel(resml, type = "beta")
    ci <- suppressWarnings(confint(sel, delta = 1))
    list(ok = TRUE, random = ci$random)
  }, error = function(e) list(ok = FALSE, msg = conditionMessage(e)))
  if (!res$ok) { rows[[length(rows) + 1]] <- data.frame(seed = s, element = "ERROR", value = NA_real_, msg = res$msg); next }
  for (nm in c("random")) {
    m <- res[[nm]]; v <- as.vector(m); en <- paste0(nm, "[", seq_along(v), "]")
    rows[[length(rows) + 1]] <- data.frame(seed = s, element = en, value = v, msg = "")
  }
}
out <- do.call(rbind, rows)
write.table(out, "e2-selconfint-R1.tsv", sep = "\t", quote = FALSE, row.names = FALSE, na = "NA")
cat("rows:", nrow(out), " seeds:", length(unique(out$seed)), "\n")
